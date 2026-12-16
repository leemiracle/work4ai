# Page: MemPalace Overview

# MemPalace Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [.dsh-plugin/package.json](.dsh-plugin/package.json)
- [CLAUDE.md](CLAUDE.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [integrations/openclaw/SKILL.md](integrations/openclaw/SKILL.md)
- [mempalace/README.md](mempalace/README.md)
- [mempalace/__init__.py](mempalace/__init__.py)
- [mempalace/backups.py](mempalace/backups.py)
- [mempalace/cli_write_routing.py](mempalace/cli_write_routing.py)
- [mempalace/media.py](mempalace/media.py)
- [mempalace/normalize.py](mempalace/normalize.py)
- [mempalace/onnx_graph.py](mempalace/onnx_graph.py)
- [mempalace/palace_audit.py](mempalace/palace_audit.py)
- [mempalace/source_identity.py](mempalace/source_identity.py)
- [mempalace/version.py](mempalace/version.py)
- [mempalace/wal.py](mempalace/wal.py)
- [pyproject.toml](pyproject.toml)
- [tests/test_convo_spellcheck_optin.py](tests/test_convo_spellcheck_optin.py)
- [tests/test_convo_transforms.py](tests/test_convo_transforms.py)
- [tests/test_drawers_removed.py](tests/test_drawers_removed.py)
- [tests/test_init.py](tests/test_init.py)
- [tests/test_media.py](tests/test_media.py)
- [tests/test_normalize.py](tests/test_normalize.py)
- [tests/test_palace_audit.py](tests/test_palace_audit.py)
- [tests/test_readme_claims.py](tests/test_readme_claims.py)
- [uv.lock](uv.lock)
- [website/reference/modules.md](website/reference/modules.md)

</details>



MemPalace is a high-performance, local-first AI memory system designed to provide LLMs with a persistent, searchable history of projects and conversations [README.md:28-33](). Unlike systems that rely on AI-driven summarization which can lose critical context, MemPalace emphasizes **verbatim storage** to ensure that the original reasoning and rationale behind decisions remain fully retrievable [README.md:28-32](). 

Operating entirely on-device with zero external API dependencies or cloud transmission, MemPalace provides structured memory retrieval through a spatial metaphor [README.md:7-8]().

## The Palace Metaphor

The system organizes information using a spatial metaphor derived from the "Method of Loci" (Memory Palace). This hierarchy allows for structured navigation and metadata filtering beyond simple flat vector searches [README.md:30-32]().

| Level | Code Entity / Concept | Description |
| :--- | :--- | :--- |
| **Wing** | `WING` | High-level categorization by person or project (e.g., `wing_alice`) [integrations/openclaw/SKILL.md:33](). |
| **Room** | `ROOM` | Specific topic or domain within a Wing, detected via path or content keywords [integrations/openclaw/SKILL.md:35](). |
| **Hallway** | `hallways.py` | Entity-to-entity co-occurrence links built at mine time within a wing [integrations/openclaw/SKILL.md:106-107](). |
| **Tunnel** | `palace_graph.py` | Cross-wing connections between related rooms, either discovered or declared [integrations/openclaw/SKILL.md:96-99](). |
| **Drawer** | `DRAWER` | The unit of storage containing verbatim text chunks, identified by content hashes [integrations/openclaw/SKILL.md:36](). |

For details on the data model and storage implementation, see [Core Architecture & Data Model](#1.2).

Sources: [README.md:30-38](), [integrations/openclaw/SKILL.md:33-109]()

## System Architecture

MemPalace utilizes a dual-storage design to manage both unstructured semantic data and structured relational facts [README.md:34-38]().

1. **Vector Store (ChromaDB / Pluggable Backends):** Stores raw text chunks (`Drawers`) for semantic retrieval. The default backend is `chroma` [pyproject.toml:62]().
2. **Knowledge Graph (SQLite):** Stores temporal entity-relationship triples (Subject-Predicate-Object) to track facts over time via `knowledge_graph.py` [integrations/openclaw/SKILL.md:76-81]().

### Component Interaction Architecture

This diagram illustrates how the CLI and MCP Server interface with the underlying Python modules and storage engines.

```mermaid
graph TD
    subgraph "Interface Layer"
        CLI["mempalace.cli"] --> Miner["mempalace.miner"]
        CLI --> Searcher["mempalace.searcher"]
        MCP["mempalace.mcp_server"] --> Agent["AI Agent"]
    end

    subgraph "Logic Layer"
        Miner --> Palace["mempalace.palace"]
        ConvoMiner["mempalace.convo_miner"] --> Palace
        Searcher --> Palace
    end

    subgraph "Data Layer"
        Palace --> Chroma["ChromaBackend (.sqlite3)"]
        KG["mempalace.knowledge_graph"] --> SQLite["SQLite (knowledge_graph.db)"]
    end

    MCP --> KG
    MCP --> Searcher
```
Sources: [README.md:34-38](), [pyproject.toml:58-64](), [integrations/openclaw/SKILL.md:49]()

### Natural Language Space to Code Entity Space

This diagram maps conceptual user-facing queries and raw inputs to the specific code identifiers and file locations that process them.

```mermaid
graph LR
    subgraph "Natural Language Space"
        NLQuery["User Natural Language Query"]
        ChatExport["Chat Export / Transcript"]
    end

    subgraph "Code Entity Space"
        NLQuery --> SearcherModule["mempalace.searcher.query"]
        ChatExport --> NormalizeModule["mempalace.normalize"]
        NormalizeModule --> ConvoMinerModule["mempalace.convo_miner"]
        ConvoMinerModule --> DrawerStore["Drawer (Verbatim Chunk)"]
        SearcherModule --> HybridRank["mempalace.searcher.ranking"]
    end
```
Sources: [README.md:28-32](), [mempalace/normalize.py:3-20](), [integrations/openclaw/SKILL.md:33-37]()

## Core Subsystems

### 1. Data Ingestion & Mining
The system processes local projects and conversation logs using dedicated ingestion pipelines (`mempalace.miner` and `mempalace.convo_miner`) [mempalace/normalize.py:3-20](). Transcripts from multiple vendors are normalized and chunked into drawers without API key overhead.

### 2. Model Context Protocol (MCP) Server
MemPalace exposes comprehensive toolsets via `mempalace-mcp` [.claude-plugin/plugin.json:4, 12](). These tools allow AI agents to autonomously search memories, add new drawers, and query the knowledge graph during active agent sessions [integrations/openclaw/SKILL.md:49]().

### 3. Knowledge Graph & Palace Graph
The temporal entity-relationship graph tracks facts with validity windows (`valid_from`) [integrations/openclaw/SKILL.md:82-84](). Additionally, hallways and tunnels connect related ideas across rooms and wings [integrations/openclaw/SKILL.md:96-109]().

### 4. AAAK Dialect & Hooks
The **AAAK** compression format manages context efficiently, while automated shell and Python hook scripts handle session lifecycle events and periodic auto-saving [integrations/openclaw/SKILL.md:74]().

Sources: [pyproject.toml:53-57](), [mempalace/normalize.py:3-20](), [integrations/openclaw/SKILL.md:49-109]()

## Child Sections

For detailed technical specifications, explore the child sections:
* [Getting Started & Installation](#1.1) — Installation guides, palace initialization, mining workflows, and MCP client integrations.
* [Core Architecture & Data Model](#1.2) — Palace hierarchy, hallways/tunnels, dual-storage design, metadata conventions, and ingestion-to-retrieval flows.
* [Documentation Site & Project Docs](#1.3) — VitePress documentation site layout, RFC documents, and project mission details.

Sources: [README.md:41-42]()

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [Dockerfile.gpu](Dockerfile.gpu)
- [benchmarks/README.md](benchmarks/README.md)
- [docker-compose.yml](docker-compose.yml)
- [docker-entrypoint.sh](docker-entrypoint.sh)
- [examples/gemini_cli_setup.md](examples/gemini_cli_setup.md)
- [mempalace/instructions/init.md](mempalace/instructions/init.md)
- [scripts/docker-smoke.sh](scripts/docker-smoke.sh)
- [website/guide/claude-code.md](website/guide/claude-code.md)
- [website/guide/gemini-cli.md](website/guide/gemini-cli.md)
- [website/guide/getting-started.md](website/guide/getting-started.md)
- [website/guide/mcp-integration.md](website/guide/mcp-integration.md)
- [website/guide/openclaw.md](website/guide/openclaw.md)
- [website/reference/api-reference.md](website/reference/api-reference.md)
- [website/reference/python-api.md](website/reference/python-api.md)

</details>



## Purpose & Scope
This page provides a technical guide for installing MemPalace, initializing a memory palace, executing your first data mine, running containers via Docker and Compose, and configuring Model Context Protocol (MCP) integrations across AI clients including Claude Code, Codex CLI, Cursor, Antigravity, and Gemini CLI.

MemPalace is a local-first, zero-API-key memory system that organizes structured project data and unstructured conversation histories into a hierarchical "Palace" architecture comprising **Wings** (projects/entities), **Rooms** (topics), and **Drawers** (verbatim memory chunks) [website/guide/getting-started.md:1-28](), [website/guide/mcp-integration.md:1-4]().

Sources: `website/guide/getting-started.md:1-28]`, `website/guide/mcp-integration.md:1-4]`

---

## Installation

MemPalace requires **Python 3.10+** [website/guide/getting-started.md:22-24](). It uses `chromadb` for vector search and `pyyaml` for configuration parsing [website/guide/getting-started.md:25-26]().

### Standard Installation
The recommended installation method uses [`uv`](https://docs.astral.sh/uv/) to place the `mempalace` CLI into an isolated virtual environment on your PATH [website/guide/getting-started.md:5-10]()

```bash
uv tool install mempalace
```

If you prefer standard pip:
```bash
pip install mempalace
```
[website/guide/getting-started.md:12]()

### Developer & Source Installation
To install from source for development or contribution [CONTRIBUTING.md:7-17]():
```bash
git clone https://github.com/MemPalace/mempalace.git
cd mempalace
uv sync --extra dev   # or: pip install -e ".[dev]"
```

::: danger Security Warning
The domain `mempalace.tech` is a brand-squatting site not affiliated with this project. The official MemPalace distribution is only available via the [GitHub repository](https://github.com/MemPalace/mempalace) and [PyPI](https://pypi.org/project/mempalace/). Never install binaries or scripts from unofficial domains [website/guide/getting-started.md:18-20]().
:::

Sources: `website/guide/getting-started.md:1-36]`, `CONTRIBUTING.md:1-35]`

---

## Docker & Containerized Execution

MemPalace provides a multi-stage `Dockerfile` and `docker-compose.yml` for running the MCP server or CLI without setting up a local Python environment [Dockerfile:1-102](), [docker-compose.yml:1-35]().

### Docker Compose Usage
The MCP server communicates via JSON-RPC over `stdio`, so the `mcp` service is designed for interactive execution rather than long-running background daemons [docker-compose.yml:1-12]():

```bash
docker compose build
docker compose run --rm mcp                       # Run MCP server over stdio
docker compose run --rm mcp cli search "GraphQL"  # Execute a one-off CLI command
```

### Smoke Testing
The repository includes a validation script (`scripts/docker-smoke.sh`) that verifies image compilation, Compose configuration validity (`docker compose config`), volume persistence, verbatim mining, and a full MCP stdio JSON-RPC handshake [scripts/docker-smoke.sh:1-122]().

Diagram: Docker Execution and Smoke Test Dataflow
```mermaid
graph TD
    A["UserCommand"] --> B["docker-entrypoint.sh"]
    B --> C["Dockerfile Runtime Stage"]
    C --> D["mempalace.mcp_server (stdio)"]
    C --> E["mempalace cli search"]
    D --> F["/data Volume (ChromaDB + SQLite)"]
    E --> F
    G["scripts/docker-smoke.sh"] --> H["Compose Config Check"]
    G --> I["Container Mount & Mine Test"]
    G --> J["JSON-RPC Handshake Validation"]
```
Sources: `Dockerfile:1-102]`, `docker-compose.yml:1-36]`, `scripts/docker-smoke.sh:1-122]`

---

## Initializing a Palace

The initialization process prepares configuration structures and scans target workspaces to build the local entity registry [website/guide/getting-started.md:42-58](), [mempalace/instructions/init.md:1-80]().

### Interactive Onboarding & Steps
When executing initialization via the CLI helper [mempalace/instructions/init.md:1-80]():
1. **Python Check**: Verifies Python 3.10+ execution [mempalace/instructions/init.md:6-10]().
2. **CLI Presence**: Validates whether `mempalace` is accessible on the `PATH` [mempalace/instructions/init.md:12-22]().
3. **Installation Fallbacks**: Installs via `uv tool install` or `pip` if missing [mempalace/instructions/init.md:24-47]().
4. **Workspace Scan**: Prompts for a target project directory to index [mempalace/instructions/init.md:48-52]().
5. **Palace Configuration**: Runs `mempalace init --yes <dir>` to generate `mempalace.yaml` and `.mempalace/` [mempalace/instructions/init.md:54-58]().
6. **MCP Registration**: Automatically registers the server with target harnesses [mempalace/instructions/init.md:60-71]().

Diagram: Initialization Dispatch & Execution Flow
```mermaid
graph TD
    A["mempalace init <dir>"] --> B["mempalace/instructions/init.md Step 1-3"]
    B --> C["mempalace.cli Parser Dispatch"]
    C --> D["mempalace init --yes <dir>"]
    D --> E["Scan Files & Detect Entities"]
    E --> F["Write ~/.mempalace/ and mempalace.yaml"]
    F --> G["Register MCP Server (claude/codex/gemini)"]
```
Sources: `website/guide/getting-started.md:42-58]`, `mempalace/instructions/init.md:1-80]`

---

## Mining Your First Data

Mining ingests raw project sources or chat transcripts into the underlying vector storage (ChromaDB) and SQLite knowledge graph [website/guide/getting-started.md:59-76]().

### Mining Modes
| Mode | Command | Target Data | Processing Logic |
| :--- | :--- | :--- | :--- |
| **Projects** | `mempalace mine <dir>` | Code, docs, markdown | Respects `.gitignore`, chunks documents, and auto-detects rooms [website/guide/getting-started.md:62-63]() |
| **Convos** | `mempalace mine <dir> --mode convos` | Claude, ChatGPT, Slack transcripts | Parses multi-vendor JSON/JSONL exports into exchange pairs [website/guide/getting-started.md:65-66]() |
| **General** | `... --extract general` | Conversational context | Classifies segments into decisions, preferences, milestones, problems, and emotional context [website/guide/getting-started.md:68-75]() |

Sources: `website/guide/getting-started.md:59-76]`

---

## Configuring MCP Integration with AI Clients

MemPalace exposes tools over the Model Context Protocol (MCP). After initializing your palace, configure your preferred AI client to launch the MCP server [website/guide/mcp-integration.md:1-28]().

### 1. Claude Code
Install via the native marketplace plugin or manual MCP configuration [website/guide/claude-code.md:1-32]():
```bash
claude plugin marketplace add MemPalace/mempalace
claude plugin install --scope user mempalace
```
Alternatively, configure manually:
```bash
claude mcp add mempalace -- python -m mempalace.mcp_server
```

### 2. Codex CLI
Register the server directly with the Codex CLI [website/guide/mcp-integration.md:18-26]():
```bash
codex mcp add mempalace -- python -m mempalace.mcp_server
```

### 3. Cursor & Antigravity
Add the MCP server command to your local Cursor or Antigravity MCP settings configuration file (`.cursor/mcp.json` or equivalent client configuration) [website/guide/mcp-integration.md:35-44]():
```json
{
  "mcpServers": {
    "mempalace": {
      "command": "python",
      "args": ["-m", "mempalace.mcp_server"]
    }
  }
}
```

### 4. Gemini CLI
Register the server using the absolute path to the virtual environment's Python binary to ensure it functions across any working directory [examples/gemini_cli_setup.md:48-54]():
```bash
gemini mcp add --scope user mempalace \
  -- /absolute/path/to/mempalace/.venv/bin/python3 -m mempalace.mcp_server
```

Diagram: MCP Client Integration & Protocol Dispatch
```mermaid
graph TD
    A["Claude Code / Codex / Cursor / Antigravity / Gemini CLI"] --> B["mcp_server/protocol.py JSON-RPC"]
    B --> C["mempalace.mcp_server Entrypoint"]
    C --> D["mempalace_search / mempalace_status Tools"]
    D --> E["ChromaDB + SQLite Knowledge Graph"]
```
Sources: `website/guide/mcp-integration.md:1-45]`, `website/guide/claude-code.md:1-35]`, `examples/gemini_cli_setup.md:40-55]`

---

# Page: Core Architecture & Data Model

# Core Architecture & Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mempalace/backends/_magic.py](mempalace/backends/_magic.py)
- [mempalace/collision_scan.py](mempalace/collision_scan.py)
- [mempalace/diary_ingest.py](mempalace/diary_ingest.py)
- [mempalace/hallways.py](mempalace/hallways.py)
- [mempalace/metadata_types.py](mempalace/metadata_types.py)
- [mempalace/palace/__init__.py](mempalace/palace/__init__.py)
- [mempalace/palace/backend.py](mempalace/palace/backend.py)
- [mempalace/palace/closets.py](mempalace/palace/closets.py)
- [mempalace/palace/collection.py](mempalace/palace/collection.py)
- [mempalace/palace/mined.py](mempalace/palace/mined.py)
- [mempalace/palace/palace_lock.py](mempalace/palace/palace_lock.py)
- [mempalace/palace/writes.py](mempalace/palace/writes.py)
- [mempalace/palace_graph.py](mempalace/palace_graph.py)
- [mempalace/sync.py](mempalace/sync.py)
- [tests/test_bookkeeping_rows.py](tests/test_bookkeeping_rows.py)
- [tests/test_collision_scan.py](tests/test_collision_scan.py)
- [tests/test_diary_write_path.py](tests/test_diary_write_path.py)
- [tests/test_file_drawer_writes.py](tests/test_file_drawer_writes.py)
- [tests/test_hallways.py](tests/test_hallways.py)
- [tests/test_hallways_pagination.py](tests/test_hallways_pagination.py)
- [tests/test_hallways_palace_scoped.py](tests/test_hallways_palace_scoped.py)
- [tests/test_hallways_store.py](tests/test_hallways_store.py)
- [tests/test_mcp_hallways_paging.py](tests/test_mcp_hallways_paging.py)
- [tests/test_mine_file_errors.py](tests/test_mine_file_errors.py)
- [tests/test_palace_graph_tunnels.py](tests/test_palace_graph_tunnels.py)
- [tests/test_palace_package.py](tests/test_palace_package.py)
- [tests/test_remine_reuses_vectors.py](tests/test_remine_reuses_vectors.py)
- [tests/test_sync.py](tests/test_sync.py)

</details>



## Purpose & Scope

This page covers the core architectural blueprint of MemPalace, detailing how natural language inputs are parsed, structured, and stored. It explains the physical metaphor of the Palace hierarchy (`Wing` $\rightarrow$ `Room` $\rightarrow$ `Drawer` $\rightarrow$ `Closet`), the cross-wing navigation via hallways and tunnels, the dual-storage design (vector database + SQLite knowledge graph), drawer metadata conventions, and the end-to-end data flow from ingestion to retrieval.

**Sources:** `[mempalace/palace_graph.py:1-16](), [mempalace/hallways.py:1-34]()`

---

## The Palace Hierarchy

MemPalace utilizes a hierarchical organizational metaphor combined with a dual-engine storage backend to transform flat AI conversation logs and project files into a navigable, persistent memory structure. Data within a Palace is partitioned into a hierarchy that mirrors physical space to facilitate structured retrieval and context isolation.

| Level | Name | Description | Code Entity / Metadata |
| :--- | :--- | :--- | :--- |
| **L1** | **Wing** | High-level partitions representing a specific Person or Project. | `metadatas["wing"]` `[mempalace/hallways.py:93-93]()` |
| **L2** | **Room** | Middle-level topics or categories within a wing (e.g., `backend`, `general`). | `metadatas["room"]` `[mempalace/hallways.py:105-105]()` |
| **L3** | **Closet** | Compact topic pointers and quotes for rapid L1-layer indexing. | `mempalace_closets` collection `[mempalace/diary_ingest.py:127-127]()` |
| **L4** | **Drawer** | The atomic unit of storage. Contains raw verbatim text chunks. | `mempalace_drawers` collection `[mempalace/diary_ingest.py:126-126]()` |

**Sources:** `[mempalace/miner.py:5-8](), [mempalace/palace.py:72-75](), [mempalace/hallways.py:1-13]()`

---

## Hallways & Tunnels

MemPalace bridges entities and rooms across the palace using two graph structures: **hallways** (within-wing entity co-occurrence) and **tunnels** (cross-wing room connections).

### Hallways (`hallways.sqlite3`)
A **hallway** represents a structural connection between two entities (people, projects, concepts) inside a single wing, materialized from their co-occurrence across that wing's drawers. 
*   **Storage**: Stored in a dedicated SQLite database (`hallways.sqlite3`) beside the palace to survive palace rebuilds `[mempalace/hallways.py:28-34]()`.
*   **Computation**: Computed via `compute_hallways_for_wing()` using paginated collection scans to prevent SQLite variable limit overflows `[mempalace/hallways.py:70-70](), [tests/test_hallways_pagination.py:3-17]()`.

### Tunnels (`palace_graph.py`)
Tunnels connect distinct rooms across different wings, enabling graph-based navigation without an external graph database.
*   **Structure**: Nodes represent rooms, and edges represent shared topics or explicit tunnels (`palace_graph.py`) `[mempalace/palace_graph.py:5-15]()`.
*   **Caching**: Uses a module-level graph cache with TTL and write-invalidation via `invalidate_graph_cache()` `[mempalace/palace_graph.py:66-73](), [mempalace/palace_graph.py:179-184]()`.

```mermaid
graph TD
    subgraph "Wing Level (hallways.sqlite3)"
        W1["wing_code"] --> H1["hallways.sqlite3"]
        H1 --> EA["Entity A: Aya"]
        H1 --> EB["Entity B: Lumi"]
        EA -- "co-occur in drawers" --> EB
    end

    subgraph "Cross-Wing Level (palace_graph.py)"
        R1["Room: auth (wing_code)"] ===| "Tunnel" | R2["Room: users (wing_people)"]
    end
```
**Sources:** `[mempalace/palace_graph.py:1-16](), [mempalace/hallways.py:1-48](), [tests/test_palace_graph_tunnels.py:1-34]()`

---

## Dual-Storage Design

MemPalace operates two distinct database engines in parallel to provide both fuzzy semantic recall and strict factual tracking.

### 1. Vector Store (ChromaDB / Backends)
The primary store for "Drawers" and "Closets." It stores raw verbatim exchanges to ensure high recall.
*   **Implementation**: Managed via `ChromaBackend` and `ChromaCollection` adapters `[mempalace/backends/chroma.py:22-23]()`.
*   **Idempotency & Pruning**: Handled by `file_already_mined()` and `sync_palace()` to prune gitignored or missing source files `[mempalace/palace/mined.py:153-158](), [mempalace/sync.py:10-12]()`.
*   **Vector Reuse**: Reuses stored vectors for unchanged text chunks via `_split_unchanged()` to speed up re-mining `[mempalace/palace/writes.py:62-82]()`.

### 2. Knowledge Graph (SQLite)
A temporal entity-relationship graph that tracks facts over time with temporal validity windows.
*   **Implementation**: `KnowledgeGraph` class managing a SQLite instance with `journal_mode=WAL` for concurrent access.
*   **Integrity**: Validates integrity post-mine using `_validate_palace_fts5_after_mine()` and auto-heals FTS5 indexes `[mempalace/palace/palace_lock.py:67-90]()`.

**Sources:** `[mempalace/palace/mined.py:153-170](), [mempalace/palace/writes.py:62-120](), [mempalace/palace/palace_lock.py:67-123](), [mempalace/sync.py:1-12]()`

---

## End-to-End Flow: Ingestion to Retrieval

The system bridges natural language inputs to structured code entities through a multi-stage pipeline, ensuring safe concurrency via `mine_lock`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NLP["ProjectFilesAndMarkdown"] --> MINER["miner.py:scan_project()"]
        CONVO["ChatJSONLTranscripts"] --> CONVOMINER["convo_miner.py:normalize_conversations()"]
    end

    subgraph "CodeEntitySpace"
        MINER --> CHECK["palace.mined:file_already_mined()"]
        CONVOMINER --> CHECK
        CHECK --> LOCK["palace.palace_lock:mine_lock()"]
        LOCK --> WRITE["palace.writes:write_file_drawers()"]
        WRITE --> VEC[("VectorStore:ChromaCollection")]
        WRITE --> KG[("KnowledgeGraph:SQLite")]
    end
```
**Sources:** `[mempalace/miner.py:19-25](), [mempalace/convo_miner.py:31-38](), [mempalace/palace/mined.py:153-170](), [mempalace/palace/writes.py:150-175]()`

### Retrieval & Memory Stack
Retrieval uses the 4-layer memory stack (`layers.py`) combined with vector similarity search (`searcher.py`) and graph traversal (`palace_graph.py`).

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        QUERY["UserQueryPrompt"] --> LAYERS["layers.py:render_memory_stack()"]
    end

    subgraph "CodeEntitySpace"
        LAYERS --> L0["L0:IdentityLayer"]
        LAYERS --> L1["L1:EssentialStoryLayer"]
        LAYERS --> L3["L3:SearcherModule"]
        L3 --> VSEARCH["searcher.py:search_drawers()"]
        VSEARCH --> RES[("RankedDrawersAndClosets")]
    end
```
**Sources:** `[mempalace/layers.py:1-20](), [mempalace/palace_graph.py:1-15]()`

---

## Implementation Details & Concurrency Control

*   **Mine Locks**: Concurrency between concurrent CLI commands or MCP daemons is strictly serialized using file locks via `mine_lock` and `mine_palace_lock` `[mempalace/palace.py:36-37](), [mempalace/diary_ingest.py:173-173]()`.
*   **Sanitization**: Input strings are sanitized using configuration validators to strip lone surrogates and control characters before database insertion `[mempalace/config.py:37-56]()`.
*   **Version Tracking**: `NORMALIZE_VERSION` and chunker version maps ensure schema upgrades trigger transparent re-mining of stale drawers `[mempalace/palace/mined.py:29-43]()`.

**Sources:** `[mempalace/palace.py:35-40](), [mempalace/palace/mined.py:29-43](), [mempalace/diary_ingest.py:170-175](), [mempalace/config.py:35-60]()`

---

# Page: Documentation Site & Project Docs

# Documentation Site & Project Docs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy-docs.yml](.github/workflows/deploy-docs.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/release-native.yml](.github/workflows/release-native.yml)
- [.github/workflows/version-guard.yml](.github/workflows/version-guard.yml)
- [SECURITY.md](SECURITY.md)
- [docs/RELEASING.md](docs/RELEASING.md)
- [docs/rfcs/001-storage-backend-plugin-spec.md](docs/rfcs/001-storage-backend-plugin-spec.md)
- [scripts/check_versions.py](scripts/check_versions.py)
- [tests/test_version_guard.py](tests/test_version_guard.py)
- [website/.vitepress/config.mts](website/.vitepress/config.mts)
- [website/.vitepress/theme/Landing.vue](website/.vitepress/theme/Landing.vue)
- [website/.vitepress/theme/landing/AnatomySection.vue](website/.vitepress/theme/landing/AnatomySection.vue)
- [website/.vitepress/theme/landing/CatalogFooter.vue](website/.vitepress/theme/landing/CatalogFooter.vue)
- [website/.vitepress/theme/landing/DialectSection.vue](website/.vitepress/theme/landing/DialectSection.vue)
- [website/.vitepress/theme/landing/FolioHeader.vue](website/.vitepress/theme/landing/FolioHeader.vue)
- [website/.vitepress/theme/landing/ForgettingSection.vue](website/.vitepress/theme/landing/ForgettingSection.vue)
- [website/.vitepress/theme/landing/HeroSection.vue](website/.vitepress/theme/landing/HeroSection.vue)
- [website/.vitepress/theme/landing/InstallSection.vue](website/.vitepress/theme/landing/InstallSection.vue)
- [website/.vitepress/theme/landing/MechanicsSection.vue](website/.vitepress/theme/landing/MechanicsSection.vue)
- [website/.vitepress/theme/landing/landing.css](website/.vitepress/theme/landing/landing.css)
- [website/.vitepress/theme/landing/useLandingEffects.js](website/.vitepress/theme/landing/useLandingEffects.js)
- [website/index.md](website/index.md)
- [website/public/hero_video.mp4](website/public/hero_video.mp4)
- [website/reference/benchmarks.md](website/reference/benchmarks.md)
- [website/reference/contributing.md](website/reference/contributing.md)

</details>



## Purpose and Scope

This page covers the technical architecture and deployment of MemPalace's documentation infrastructure, project-level RFC specifications, security policies, and core philosophy documents. It details the VitePress-powered website [website/.vitepress/config.mts:1-126](), the custom landing theme [website/.vitepress/theme/Landing.vue:1-29](), architectural Request for Comments (RFCs) such as `001-storage-backend-plugin-spec.md` [docs/rfcs/001-storage-backend-plugin-spec.md:1-159](), the security policy (`SECURITY.md`) [SECURITY.md:1-48](), and the automated documentation deployment and version-gating CI pipelines [ .github/workflows/deploy-docs.yml:1-68]().

---

## 1. VitePress Documentation Site (`website/`)

The MemPalace documentation site is built with VitePress and enhanced with the `vitepress-plugin-mermaid` package [website/.vitepress/config.mts:1-2](). The site structure is configured centrally in `website/.vitepress/config.mts`, defining navigation links, sidebars for Guides, Concepts, and Reference, social links, and local search providers [website/.vitepress/config.mts:38-110]().

### Configuration & Base Paths
The configuration handles dynamic base path resolution (`DOCS_BASE`), edit branch tracking (`DOCS_EDIT_BRANCH`), and optional Google Analytics integration (`MEMPALACE_DOCS_GA_ID`) [website/.vitepress/config.mts:4-15](). Head meta tags configure custom font preconnections (Neue Machina, Satoshi, Onest, JetBrains Mono) and OpenGraph properties [website/.vitepress/config.mts:22-36]().

### Landing Theme & Custom Styles
The landing page bypasses standard VitePress documentation layouts by mounting a dedicated Vue component (`Landing.vue`) [website/.vitepress/theme/Landing.vue:1-29]() that injects the `.mempalace-landing` CSS scope [website/.vitepress/theme/landing/landing.css:1-61](). It dynamically hides standard VitePress navigation chrome when active via `body.mempalace-active` selectors [website/.vitepress/theme/landing/landing.css:10-24]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Documentation & Content Space"]
    MD["Markdown Files (.md)"]
    LandingVue["Landing.vue Component"]
    end

    subgraph CodeEntitySpace ["VitePress Configuration & Build Space"]
    Config["website/.vitepress/config.mts"]
    Css["website/.vitepress/theme/landing/landing.css"]
    DeployWorkflow[".github/workflows/deploy-docs.yml"]
    end

    MD -->|Compiled via| Config
    LandingVue -->|Styled via| Css
    Config -->|Built by Bun & Deployed via| DeployWorkflow

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [website/.vitepress/config.mts:1-126](), [website/.vitepress/theme/Landing.vue:1-29](), [website/.vitepress/theme/landing/landing.css:1-61](), [.github/workflows/deploy-docs.yml:1-67]()

---

## 2. Project Documentation & RFCs (`docs/`)

The `docs/` directory contains deep technical specifications, release procedures, and design proposals. Key files include:

*   **`docs/rfcs/001-storage-backend-plugin-spec.md`**: Defines the formal contract for MemPalace storage backends, including the `BaseCollection` abstract base class, typed result dataclasses (`QueryResult`, `GetResult`), capability tokens, and registration via Python entry points [docs/rfcs/001-storage-backend-plugin-spec.md:47-159]().
*   **`docs/RELEASING.md`**: Outlines the strict pre-release checklist, ensuring `mempalace-mcp` and `mempalace-light-mcp` entry point alignments across `pyproject.toml` and various plugin manifests before publishing via OIDC Trusted Publishing [docs/RELEASING.md:1-119]().

Sources: [docs/rfcs/001-storage-backend-plugin-spec.md:1-159](), [docs/RELEASING.md:1-119]()

---

## 3. Security Policy (`SECURITY.md`)

MemPalace follows semantic versioning, providing security patches exclusively on the current major version line (`3.x`) [SECURITY.md:1-11](). Vulnerabilities are handled privately via GitHub Private Vulnerability Reporting rather than public issues [SECURITY.md:12-21]().

### Deployment Guidance
The security policy explicitly cautions against exposing separate Chroma HTTP servers (`chroma run`) over the public internet due to unauthenticated code injection and tenant-authorization vulnerabilities (such as CVE-2026-45829 and CVE-2026-45833) [SECURITY.md:35-48](). By default, MemPalace utilizes an embedded `PersistentClient` running entirely in-process, bypassing network-based vector database vectors entirely [SECURITY.md:37-40]().

Sources: [SECURITY.md:1-48]()

---

## 4. Documentation Deployment & Version Gating CI

Documentation deployment and version synchronization are enforced through GitHub Actions workflows.

### Documentation Deployment Workflow
The `deploy-docs.yml` workflow triggers on pushes to the `develop` branch affecting website files or workflow definitions [.github/workflows/deploy-docs.yml:1-9](). It configures GitHub Pages, installs dependencies using `bun`, builds the VitePress site with environment variables (`DOCS_BASE`, `DOCS_EDIT_BRANCH`, `MEMPALACE_DOCS_GA_ID`), and uploads the compiled static assets for deployment [.github/workflows/deploy-docs.yml:30-67]().

### Version Guard Workflow
The `version-guard.yml` workflow ensures version alignment across the codebase using `scripts/check_versions.py` [.github/workflows/version-guard.yml:1-39](). It verifies that `mempalace/version.py` matches `pyproject.toml`, plugin manifests (`.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`, `.dsh-plugin/package.json`), and Openclaw skill documents [.github/workflows/version-guard.yml:1-19]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Project Documentation & Manifests"]
    VersionPy["mempalace/version.py"]
    PluginManifests["Plugin Manifests (.json)"]
    DocFiles["website/ & docs/ Files"]
    end

    subgraph CodeEntitySpace ["CI Pipeline Execution Entities"]
    CheckVersions["scripts/check_versions.py"]
    VersionGuard[".github/workflows/version-guard.yml"]
    DeployDocs[".github/workflows/deploy-docs.yml"]
    GitHubPages["GitHub Pages Target"]
    end

    VersionPy -->|Checked by| CheckVersions
    PluginManifests -->|Verified by| VersionGuard
    DocFiles -->|Built by Bun & Published via| DeployDocs
    DeployDocs -->|Deploys to| GitHubPages

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [.github/workflows/deploy-docs.yml:1-67](), [.github/workflows/version-guard.yml:1-68](), [scripts/check_versions.py:1-40]()

---

# Page: MCP Server

# MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integrations/shared/coordination-protocol.md](integrations/shared/coordination-protocol.md)
- [mempalace/instructions/shared_brain_rules.md](mempalace/instructions/shared_brain_rules.md)
- [mempalace/mcp_server/__init__.py](mempalace/mcp_server/__init__.py)
- [mempalace/mcp_server/schemas.py](mempalace/mcp_server/schemas.py)
- [mempalace/mcp_server/tools_read.py](mempalace/mcp_server/tools_read.py)
- [mempalace/mcp_server/tools_write.py](mempalace/mcp_server/tools_write.py)
- [tests/mcp/test_read_tools.py](tests/mcp/test_read_tools.py)
- [tests/mcp/test_write_tools.py](tests/mcp/test_write_tools.py)
- [tests/test_mcp_logstream.py](tests/test_mcp_logstream.py)
- [website/concepts/agent-logstream.md](website/concepts/agent-logstream.md)
- [website/guide/shared-brain.md](website/guide/shared-brain.md)
- [website/reference/cli.md](website/reference/cli.md)
- [website/reference/mcp-tools.md](website/reference/mcp-tools.md)

</details>



The MemPalace MCP (Model Context Protocol) server provides a standardized interface for AI agents to interact with the Palace memory system. By exposing specialized tools, it allows agents to perform semantic searches, manage a temporal knowledge graph, and persist session summaries directly into the long-term storage backend.

### Purpose and Integration
The server acts as a bridge between the AI client (e.g., Claude Code, Codex CLI) and the underlying data stores (ChromaDB and SQLite). It enforces the `PALACE_PROTOCOL`, a set of behavioral guidelines that instruct the AI on how to use memory effectively—such as verifying facts before speaking and recording a "diary" entry after each session [mempalace/mcp_server/__init__.py:3-22](), [website/guide/shared-brain.md:117-148]().

### MCP Architecture Overview
The server implements the JSON-RPC 2.0 based Model Context Protocol. It handles lifecycle methods while dispatching tool calls to specific Python handlers. A critical feature is the **Stdio Protection** layer, which redirects `stdout` to `stderr` at the file-descriptor level using `os.dup2(2, 1)` to prevent transitive dependencies (like `onnxruntime` or `posthog`) from corrupting the JSON-RPC stream [mempalace/mcp_server/__init__.py:37-64]().

**System Component Interaction**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["AI Agent (Claude/Codex)"]
        B[".claude-plugin/plugin.json"]
    end

    subgraph "Code Entity Space"
        C["mempalace.mcp_server"]
        D["handle_request()"]
        E["Logstream (_wal_log)"]
        H["_collection_cache"]
    end

    subgraph "Storage Backend Space"
        F["ChromaCollection (Vector Store)"]
        G["KnowledgeGraph (SQLite)"]
    end

    A -->|"JSON-RPC"| C
    C --> D
    D -->|"Coordination"| E
    D -->|"search_memories()"| F
    D -->|"query_entity()"| G
    D -->|"Connection Management"| H
    B -.->|"Configures"| C
```
Sources: [mempalace/mcp_server/__init__.py:37-64](), [mempalace/mcp_server/__init__.py:167-176](), [mempalace/searcher.py:150-156]()

---

## Tool Categories
The tools provided by the MCP server are organized into functional categories to help the agent navigate the Palace hierarchy.

| Category | Key Tools | Description |
| :--- | :--- | :--- |
| **System & Metadata** | `mempalace_status`, `mempalace_get_taxonomy` | Provides the total drawer count and the wing/room structure [website/reference/mcp-tools.md:7-59](). |
| **Search & Retrieval** | `mempalace_search`, `mempalace_check_duplicate` | Semantic search across all wings or filtered by specific rooms [website/reference/mcp-tools.md:61-107](). |
| **Write Operations** | `mempalace_add_drawer`, `mempalace_checkpoint` | Allows agents to file verbatim content or batch session check-ins [website/reference/mcp-tools.md:124-148](). |
| **Knowledge Graph** | `mempalace_kg_add`, `mempalace_kg_query` | Manages temporal triples (Subject-Predicate-Object) in SQLite [mempalace/knowledge_graph.py:1-134](). |
| **Palace Graph** | `mempalace_traverse_graph` | Explores connections between rooms via "tunnels" and "halls" [mempalace/palace_graph.py:136-146](). |
| **Coordination** | `mempalace_event_append`, `mempalace_event_wait` | Agent-to-agent coordination via the Logstream [tests/test_mcp_logstream.py:17-38](). |

For details, parameters, return values, and examples of all tools, see **[MCP Tool Reference](#2.1)**.

Sources: [website/reference/mcp-tools.md:1-148](), [mempalace/knowledge_graph.py:1-134](), [mempalace/palace_graph.py:136-146](), [tests/test_mcp_logstream.py:17-38]()

---

## The PALACE_PROTOCOL
The `PALACE_PROTOCOL` is delivered to the agent during initialization or status calls. It mandates a "Verify-then-Speak" workflow, requiring agents to search the palace before answering about past work or decisions [website/guide/shared-brain.md:117-150]().

**Memory Protocol Workflow**
```mermaid
sequenceDiagram
    participant Agent as "AI Agent"
    participant MCP as "mempalace.mcp_server"
    participant KG as "KnowledgeGraph"
    
    Note over Agent: "Wake-up"
    Agent->>MCP: tool_status()
    MCP-->>Agent: Returns PALACE_PROTOCOL & AAAK_SPEC
    
    Note over Agent: "User asks about Project X"
    Agent->>MCP: tool_kg_query(entity="Project X")
    MCP->>KG: query_entity()
    KG-->>MCP: Entity Triples (valid_from/to)
    MCP-->>Agent: Facts
    
    Agent->>User: "Project X is currently..."
```
Sources: [website/guide/shared-brain.md:117-150](), [mempalace/knowledge_graph.py:1-134]()

---

## Operational Safety
The MCP server includes several features to ensure data integrity and prevent "memory poisoning":

*   **Idempotency:** Drawer IDs are generated using `make_drawer_id_from_content`, providing natural idempotency by hashing content and metadata [mempalace/ids.py:106]().
*   **Query Sanitization:** Incoming search queries are processed by `sanitize_query` to prevent prompt injection or system-prompt leakage [mempalace/query_sanitizer.py:83]().
*   **Write-Ahead Log (WAL):** Every write operation is logged to a JSONL file via `_wal_log` before execution, providing an audit trail and enabling review or replay [mempalace/mcp_server/__init__.py:167-176]().
*   **Read-Only Mode:** Supports operating against immutable or shared palaces safely without acquiring write leases [tests/mcp/test_read_tools.py:89-145]().

For deep dives into JSON-RPC dispatch, guards, safety gates, WAL, idempotency, session state, and connection caching, see **[MCP Server Internals](#2.2)**.

Sources: [mempalace/mcp_server/__init__.py:167-176](), [mempalace/ids.py:106](), [mempalace/query_sanitizer.py:83](), [tests/mcp/test_read_tools.py:89-145]()

---

## Transports & Lightweight Server
The MCP server supports multiple transport mechanisms and deployment topologies:
*   **Stdio Transport:** Standard input/output for local process invocation by AI harnesses like Claude Code [mempalace/mcp_server/__init__.py:3-14]().
*   **HTTP/SSE Transport:** Exposes the MCP server over HTTP using `mempalace_server/http.py` and `mempalace serve` [website/guide/shared-brain.md:34-45]().
*   **Proxy / Hub Architecture:** The `mempalace_proxy` auto-forwards requests to a central hub, enabling a shared brain across multiple agent environments [website/guide/shared-brain.md:10-18]().
*   **Lightweight Server:** A resource-constrained server variant with a streamlined query parser for minimal footprint [website/guide/shared-brain.md:121-124]().

For full details on the HTTP transport, server command, proxy forwarding, and lightweight server implementation, see **[HTTP Transport, Proxy & Lightweight Server](#2.4)**.

Sources: [mempalace/mcp_server/__init__.py:3-14](), [website/guide/shared-brain.md:10-45]()

---

## Client Integration & Plugin Manifests
MemPalace integrates out of the box with popular AI clients through manifest files and plugins:
*   **Client Manifests:** Configurations for Claude Code, Codex CLI, Cursor, Antigravity, and DSH plugin systems [website/guide/shared-brain.md:48-70]().
*   **Skills & Commands:** Pre-packaged prompt directories and skill files (such as `openclaw SKILL.md`) that instruct agents on protocol discipline [website/guide/shared-brain.md:114-124]().
*   **Launch Configurations:** Per-client MCP launch settings and update-awareness protocols [website/reference/cli.md:7-20]().

For detailed instructions on configuring each client and deploying plugin manifests, see **[Plugin Manifests & AI Client Integration](#2.3)**.

Sources: [website/guide/shared-brain.md:48-124](), [website/reference/cli.md:7-20]()

---

# Page: MCP Tool Reference

# MCP Tool Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integrations/shared/coordination-protocol.md](integrations/shared/coordination-protocol.md)
- [mempalace/backends/chroma_sqlite.py](mempalace/backends/chroma_sqlite.py)
- [mempalace/instructions/shared_brain_rules.md](mempalace/instructions/shared_brain_rules.md)
- [mempalace/mcp_server/__init__.py](mempalace/mcp_server/__init__.py)
- [mempalace/mcp_server/schemas.py](mempalace/mcp_server/schemas.py)
- [mempalace/mcp_server/tools_diary.py](mempalace/mcp_server/tools_diary.py)
- [mempalace/mcp_server/tools_kg.py](mempalace/mcp_server/tools_kg.py)
- [mempalace/mcp_server/tools_read.py](mempalace/mcp_server/tools_read.py)
- [mempalace/mcp_server/tools_write.py](mempalace/mcp_server/tools_write.py)
- [mempalace/timeutil.py](mempalace/timeutil.py)
- [tests/_mcp_server_helpers.py](tests/_mcp_server_helpers.py)
- [tests/mcp/test_kg.py](tests/mcp/test_kg.py)
- [tests/mcp/test_read_tools.py](tests/mcp/test_read_tools.py)
- [tests/mcp/test_write_tools.py](tests/mcp/test_write_tools.py)
- [tests/test_mcp_logstream.py](tests/test_mcp_logstream.py)
- [tests/test_mcp_server_package.py](tests/test_mcp_server_package.py)
- [tests/test_sqlite_diary_rows.py](tests/test_sqlite_diary_rows.py)
- [tests/test_timeutil.py](tests/test_timeutil.py)
- [website/concepts/agent-logstream.md](website/concepts/agent-logstream.md)
- [website/guide/shared-brain.md](website/guide/shared-brain.md)
- [website/reference/cli.md](website/reference/cli.md)
- [website/reference/mcp-tools.md](website/reference/mcp-tools.md)

</details>



The MemPalace Model Context Protocol (MCP) server provides a standardized interface for AI agents (such as Claude Code, Cursor, or Codex) to interact with the local memory palace. It exposes a comprehensive tool surface grouped into categories: system/metadata, search, write, knowledge graph, palace graph/tunnels, diary, and logstream coordination tools [website/reference/mcp-tools.md:3-5](). 

The server is implemented across fragment files loaded into a shared namespace (`mempalace/mcp_server/__init__.py`) and uses a Write-Ahead Log (`mempalace/wal.py`) to ensure all modifications are auditable and recoverable [mempalace/mempalace/mcp_server/__init__.py:7-13](). It includes a robust stdio protection layer to prevent transitive dependency logs (e.g., from ChromaDB or ONNX) from corrupting the JSON-RPC stream [mempalace/mempalace/mcp_server/__init__.py:37-64]().

## System and Metadata Tools

These tools allow the agent to understand the current state of the memory palace, its taxonomy, and the protocols required for effective interaction.

| Tool Name | Purpose | Key Return Values |
| :--- | :--- | :--- |
| `mempalace_status` | Returns a high-level overview of the palace. | `total_drawers`, `wings`, `rooms`, `protocol`, `aaak_dialect`, `library_versions` [website/reference/mcp-tools.md:7-13]() |
| `mempalace_list_wings` | Lists all top-level wings with drawer counts. | `{ wings: { "wing_name": count } }` [website/reference/mcp-tools.md:29-35]() |
| `mempalace_list_rooms` | Lists rooms within a specific wing. | `{ wing, rooms: { "room_name": count } }` [website/reference/mcp-tools.md:39-47]() |
| `mempalace_get_taxonomy` | Provides the full hierarchical tree. | `{ taxonomy: { "wing": { "room": count } } }` [website/reference/mcp-tools.md:51-57]() |
| `mempalace_get_aaak_spec`| Returns the AAAK compression dialect rules. | String containing formatting rules for entity codes and emotions [website/reference/mcp-tools.md:110-116](). |
| `mempalace_reconnect` | Forces cache invalidation and database reconnection. | `{ success: true, palace_path }` [mempalace/mcp_server/__init__.py:31-32]() |

### The Palace Protocol
Upon initialization via `mempalace_status`, agents are provided with the `PALACE_PROTOCOL`. This is a set of operational constraints that ensures the agent uses the tools correctly to maintain memory integrity. The `library_versions` field specifically tracks if the running server is stale relative to the disk installation, which may gate write access [website/reference/mcp-tools.md:13-16]().

Sources: [mempalace/mcp_server/__init__.py:34-177](), [website/reference/mcp-tools.md:7-118]()

## Search and Verification Tools

Search tools are the primary mechanism for retrieval. They utilize semantic search via vector embeddings and BM25 keyword matching to find relevant verbatim "drawers".

### `mempalace_search`
The core retrieval tool. It performs a hybrid semantic vector and keyword search across the palace [mempalace/mcp_server.py:147-156]().
*   **Parameters:**
    *   `query` (string, **Required**): Natural language string (sanitized via `sanitize_query` [mempalace/mcp_server.py:147]()).
    *   `limit` (integer, optional): Max results (default: 5) [website/reference/mcp-tools.md:68]().
    *   `wing` (string, optional): Filter results to a specific wing [website/reference/mcp-tools.md:69]().
    *   `room` (string, optional): Filter results to a specific room [website/reference/mcp-tools.md:70]().
    *   `since` / `before` (string, optional): ISO date/datetime bounds [website/reference/mcp-tools.md:71-72]().
    *   `max_distance` (number, optional): Distance cutoff on the cosine scale [website/reference/mcp-tools.md:73]().

### `mempalace_check_duplicate`
Used before write operations to prevent redundant storage by comparing content similarities.
*   **Parameters:** `content` (string, **Required**), `threshold` (number, 0–1 default: 0.85–0.87) [website/reference/mcp-tools.md:99-105]().

### Data Flow: Natural Language to Vector Space
This diagram illustrates how a natural language query from an AI Agent is processed by the MCP server to retrieve data from the underlying storage.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["AI Agent Query"] -- "JSON-RPC Request" --> B["mempalace_search"]
    end

    subgraph "MCP Server Logic (mempalace/mcp_server.py)"
        B --> C["sanitize_query()"]
        C --> D["search_memories()"]
    end

    subgraph "Code Entity Space"
        D -- "Hybrid Search" --> E["searcher.py: search_memories()"]
        D -- "Vector Query" --> F["ChromaCollection.query()"]
        E --> G["Reranked Results"]
        F --> G
        G -- "Metadata/Verbatim" --> H["Drawer Objects"]
    end

    H -- "JSON-RPC Response" --> A
```
Sources: [mempalace/mcp_server.py:147-156](), [website/reference/mcp-tools.md:61-94]()

## Write Tools

Write tools allow the agent to persist new information. Modifications are guarded against staleness and locked securely.

### `mempalace_add_drawer`
Stores verbatim text into the specified taxonomy. Identical content is silently skipped.
*   **Parameters:** `wing` (string, **Required**), `room` (string, **Required**), `content` (string, **Required**), `source_file` (string, optional), `added_by` (string, optional) [website/reference/mcp-tools.md:128-135]().
*   **Validation:** Uses sanitizers for names and content [mempalace/mcp_server.py:112-115]().

### `mempalace_checkpoint`
Saves a whole session in one call by semantic-deduping each item, filing non-duplicates as drawers, and writing a diary entry [website/reference/mcp-tools.md:142-147]().

Sources: [mempalace/mcp_server.py:109-119](), [website/reference/mcp-tools.md:120-147]()

## Knowledge Graph Tools

The Knowledge Graph (KG) tools interact with a SQLite-backed temporal graph (`mempalace/knowledge_graph.py`). Unlike the vector store, which handles fuzzy semantic search, the KG handles discrete, time-bound facts.

| Tool Name | Parameters | Description |
| :--- | :--- | :--- |
| `mempalace_kg_query` | `entity` (**Yes**), `as_of`, `direction` | Queries triples (subject-predicate-object) related to an entity at a specific point in time [mempalace/mcp_server.py:133](), [website/reference/mcp-tools.md:39-60]. |
| `mempalace_kg_add` | `subject` (**Yes**), `predicate` (**Yes**), `object` (**Yes**), `valid_from`, `valid_to`, etc. | Adds a fact with a temporal validity window [website/reference/mcp-tools.md:61-96]. |
| `mempalace_kg_invalidate`| `subject` (**Yes**), `predicate` (**Yes**), `object` (**Yes**), `ended` | Marks a fact as no longer true as of a certain date [website/reference/mcp-tools.md:97-113]. |
| `mempalace_kg_supersede` | `subject` (**Yes**), `predicate` (**Yes**), `old_object` (**Yes**), `new_object` (**Yes**), `at` | Atomically replaces a fact with its successor at a shared boundary [website/reference/mcp-tools.md:114-134]. |
| `mempalace_kg_timeline` | `entity`, `limit`, `offset` | Chronological timeline of facts with pagination [website/reference/mcp-tools.md:135-143]. |

### Knowledge Graph Data Flow
```mermaid
graph LR
    subgraph "Natural Language Space"
        A["New Fact: 'Riley moved to Berlin'"] -- "JSON-RPC Call" --> B["mempalace_kg_add"]
    end

    subgraph "MCP Server (mempalace/mcp_server.py)"
        B --> C["KnowledgeGraph.add_triple()"]
    end

    subgraph "Code Entity Space"
        C --> D["KnowledgeGraph SQLite Tx"]
        D --> E[("knowledge_graph.sqlite3")]
    end
```
Sources: [mempalace/mcp_server.py:133](), [mempalace/knowledge_graph.py:1-43](), [website/reference/mcp-tools.md:39-143]()

## Palace Graph and Tunnels Tools

These tools explore the topology of rooms, wings, and semantic tunnels (`mempalace/palace_graph.py` and `mempalace/hallways.py`).

*   **`mempalace_traverse`**: BFS traversal starting from a specific room to find connected components up to a certain depth [mempalace/mcp_server.py:136-146]().
*   **`mempalace_create_tunnel` / `mempalace_delete_tunnel` / `mempalace_list_tunnels`**: Explicit or topic-based tunnel management across wings [mempalace/mcp_server.py:139-144]().
*   **`mempalace_graph_stats`**: Structural metrics on room connectivity, edge density, and hall crossings [mempalace/mcp_server.py:143]().

Sources: [mempalace/mcp_server.py:127-146](), [mempalace/palace_graph.py:1-50]()

## Agent Diary Tools

Agents maintain chronological operational journals using diary tools.

*   **`mempalace_diary_write`**: Writes a timestamped diary entry normalized under an agent name and topic [mempalace/mcp_server.py:133](), [mempalace/mcp_server/tools_diary.py:9-20]().
*   **`mempalace_diary_read`**: Retrieves the last $N$ entries for catch-up or continuity context [mempalace/mcp_server/tools_diary.py:155-166]().

Sources: [mempalace/mcp_server.py:133](), [mempalace/mcp_server/tools_diary.py:9-166]()

## Logstream Coordination Tools (RFC 003)

The logstream provides structured agent-to-agent coordination over an append-only SQLite log (`logstream.sqlite3`) [mempalace/logstream.py:1-15]().

| Tool Name | Purpose |
| :--- | :--- |
| `mempalace_task_create` | High-level generator for delegation task requests [tests/test_mcp_logstream.py:104-122]. |
| `mempalace_event_append` | Appends immutable coordination events (e.g., `task.request`, `patch.ready`) [tests/test_mcp_logstream.py:159-164]. |
| `mempalace_event_list` | Filters and lists events using the `since_event_id` cursor rule [tests/test_mcp_logstream.py:165-174]. |
| `mempalace_event_wait` | Long-polling synchronization primitive for task replies and timeouts [website/concepts/agent-logstream.md:109-111]. |
| `mempalace_event_ack` | Closes workflow loops with statuses such as `applied`, `claimed`, or `failed` [integrations/shared/coordination-protocol.md:83-84]. |
| `mempalace_artifact_put` / `mempalace_artifact_get` | Stores and retrieves exact byte-for-byte artifacts (diffs, patches) with SHA-256 validation [website/concepts/agent-logstream.md:59-64]. |
| `mempalace_patch_submit` | Bundles an artifact upload and a `patch.ready` event in a single atomic action [website/concepts/agent-logstream.md:101-103]. |

Sources: [mempalace/logstream.py:1-40](), [tests/test_mcp_logstream.py:17-38](), [website/concepts/agent-logstream.md:1-120]()

---

# Page: MCP Server Internals

# MCP Server Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mempalace/_env.py](mempalace/_env.py)
- [mempalace/cli/cmd_init.py](mempalace/cli/cmd_init.py)
- [mempalace/mcp_server/__init__.py](mempalace/mcp_server/__init__.py)
- [mempalace/mcp_server/_guards.py](mempalace/mcp_server/_guards.py)
- [mempalace/mcp_server/_logging.py](mempalace/mcp_server/_logging.py)
- [mempalace/mcp_server/_session.py](mempalace/mcp_server/_session.py)
- [mempalace/mcp_server/protocol.py](mempalace/mcp_server/protocol.py)
- [mempalace/mcp_server/tools_read.py](mempalace/mcp_server/tools_read.py)
- [mempalace/mcp_server/tools_write.py](mempalace/mcp_server/tools_write.py)
- [mempalace/query_sanitizer.py](mempalace/query_sanitizer.py)
- [tests/mcp/test_guards.py](tests/mcp/test_guards.py)
- [tests/mcp/test_read_tools.py](tests/mcp/test_read_tools.py)
- [tests/mcp/test_write_tools.py](tests/mcp/test_write_tools.py)
- [tests/test_env.py](tests/test_env.py)
- [tests/test_graph_unavailable.py](tests/test_graph_unavailable.py)
- [tests/test_mcp_writer_diagnostics.py](tests/test_mcp_writer_diagnostics.py)
- [tests/test_metadata_types.py](tests/test_metadata_types.py)
- [tests/test_query_sanitizer.py](tests/test_query_sanitizer.py)
- [tests/test_wal_status_cache_regressions.py](tests/test_wal_status_cache_regressions.py)

</details>



This page provides a deep dive into the internal architecture of the MemPalace Model Context Protocol (MCP) server (`mempalace.mcp_server`). It covers JSON-RPC dispatch mechanisms, safety guards and gates, query sanitization, stdio protocol protection, Write-Ahead Logging (WAL), idempotency enforcement, and session connection caching.

---

## JSON-RPC Request Handling & Protocol Dispatch

The MCP server communicates via JSON-RPC 2.0 over standard input and output. Incoming requests are parsed and routed by `handle_request` inside `protocol.py` and package-level routing logic [mempalace/mcp_server/protocol.py:1-25](), [mempalace/mcp_server/__init__.py:7-13]().

### Request Dispatch Flow
When an AI host calls a tool (e.g., via `tools/call`), the server intercepts the payload, validates protocol headers, runs safety gates, and executes the bound Python handler function.

```mermaid
sequenceDiagram
    participant Host as "AI Host"
    participant Protocol as "mempalace.mcp_server.protocol"
    participant Guard as "_mcp_read_only_refusal()"
    participant Handler as "tool_search() / tool_add_drawer()"

    Host->>Protocol: JSON-RPC {"method": "tools/call", "params": {...}}
    Protocol->>Guard: Check read-only / peer writer / index divergence
    Guard-->>Protocol: Pass or Error (-32001 / -32003)
    Protocol->>Handler: Dispatch to Python function handler
    Handler-->>Protocol: Return operation result dict
    Protocol-->>Host: JSON-RPC response payload
```
Sources: [mempalace/mcp_server/protocol.py:1-51](), [mempalace/mcp_server/_guards.py:81-121]()

---

## Guards and Safety Gates

To protect data integrity across multi-agent environments and concurrent processes, the server implements multiple evaluation gates before dispatching mutating operations.

### Read-Only Mode Gate
When the server is started with `--read-only` or via `MEMPALACE_MCP_READ_ONLY=1`, state-changing tools are blocked at dispatch via `_mcp_read_only_refusal`, returning error code `-32003` [mempalace/mcp_server/protocol.py:27-51](), [mempalace/mcp_server/_guards.py:115-121]().

### Diverged Index Protection
If the vector index (HNSW capacity) is detected to be diverged, vector write tools trigger `_mcp_diverged_index_refusal`, refusing writes until the palace index is explicitly rebuilt via `mempalace repair rebuild-index` [mempalace/mcp_server/protocol.py:54-102]().

### SQLite Integrity Validation
On startup, the server performs a read-only SQLite `quick_check` to prevent serving corrupted FTS5 or vector indices resulting from prior unclean exits or process crashes [mempalace/mcp_server/_guards.py:144-160]().

Sources: [mempalace/mcp_server/protocol.py:27-102](), [mempalace/mcp_server/_guards.py:113-161]()

---

## Query Sanitization Pipeline

To mitigate **System Prompt Contamination** (where AI agents prepend multi-thousand-character system instructions to search queries, causing near-total retrieval vector collapse), incoming queries pass through a 4-stage mitigation pipeline implemented in `query_sanitizer.py` [mempalace/query_sanitizer.py:1-19]().

### Sanitization Stages

| Stage | Method Name | Trigger Condition | Output / Fallback Strategy |
| :--- | :--- | :--- | :--- |
| **1** | `passthrough` | Query length $\le 200$ chars | Returns raw query unchanged [mempalace/query_sanitizer.py:140-142]() |
| **2** | `question_extraction` | Contains `?` or `？` | Extracts the final question sentence [mempalace/query_sanitizer.py:144-174]() |
| **3** | `tail_sentence` | No question marker found | Extracts the last meaningful clause or segment [mempalace/query_sanitizer.py:176-185]() |
| **4** | `tail_truncation` | Fallback condition | Truncates to the last `MAX_QUERY_LENGTH` (250 chars) [mempalace/query_sanitizer.py:97-98]() |

### Code Entity Mapping for Sanitizer
The diagram below maps natural language ingestion to internal sanitizer code entities (`sanitize_query()`, `_QUESTION_MARK`, `_SENTENCE_SPLIT`).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    A["Raw Contaminated Query Input"]
    end

    subgraph "CodeEntitySpace"
    B["mempalace.query_sanitizer.sanitize_query()"]
    C["mempalace.query_sanitizer._QUESTION_MARK"]
    D["mempalace.query_sanitizer._SENTENCE_SPLIT"]
    E["mempalace.config.strip_lone_surrogates()"]
    end

    A --> B
    B --> E
    B --> D
    D --> C
    C -->|Extract Intent| F["Sanitized clean_query Dict"]
```
Sources: [mempalace/query_sanitizer.py:35-185](), [tests/test_query_sanitizer.py:20-144]()

---

## Stdio Protection and UTF-8 Reconfiguration

Because the MCP protocol relies exclusively on multiplexing JSON-RPC over `stdio`, transitive dependencies (such as ONNX Runtime or telemetry loggers) that write banners or logs to standard output will corrupt the transport layer and cause AI host JSON parsers to crash [mempalace/mcp_server/__init__.py:37-44]().

### Redirection Mechanism
1. **File Descriptor Duping**: Prior to importing heavy libraries, file descriptor `1` (`stdout`) is duplicated, and descriptor `1` is redirected to descriptor `2` (`stderr`) [mempalace/mcp_server/__init__.py:50-63]().
2. **Python-Level Assignment**: `sys.stdout` is reassigned to `sys.stderr` to capture any high-level prints [mempalace/mcp_server/__init__.py:63]().
3. **Restoration**: The original `stdout` handle (`_REAL_STDOUT`) is preserved and only restored during main protocol loop transmissions.

Sources: [mempalace/mcp_server/__init__.py:34-64](), [mempalace/_stdio.py:1-71]()

---

## Write-Ahead Log (WAL) and Idempotency

Every write operation performed through the MCP server is recorded to a JSONL append-only audit log before execution, supporting forensic rollback and verification of external writes [mempalace/mcp_server/__init__.py:167-176]().

### Deterministic Drawer IDs for Idempotency
To prevent accidental duplicate entries when AI agents re-emit storage calls, drawers are assigned deterministic IDs generated via hashing [mempalace/ids.py:106-110]() inside `tool_add_drawer` [mempalace/mcp_server/tools_write.py:45-64]():
- Content and metadata are normalized using `sanitize_content` and `sanitize_name` [mempalace/config.py:112-115]()
- A content hash is computed via `make_drawer_id_from_content` [mempalace/ids.py:106]().
- Re-filing identical content updates the existing vector/SQLite record rather than creating a duplicate row.

Sources: [mempalace/mcp_server/__init__.py:167-176](), [tests/mcp/test_write_tools.py:44-110]()

---

## Connection Caching and SQLite Safety

The server minimizes disk I/O and connection overhead by maintaining thread-safe caches for backend collections and `KnowledgeGraph` handles [mempalace/mcp_server/_guards.py:122-126]().

### Concurrency and Retry Safety
To protect against database contention when external background processes (such as `mempalace mine`) mutate SQLite data files concurrently, database operations are wrapped to catch `sqlite3.ProgrammingError`, triggering immediate single-shot recovery and connection re-initialization.

### Connection Architecture Mapping
This diagram maps database connection management between runtime objects and storage files.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    A["External CLI Write or MCP Mutation"]
    end

    subgraph "CodeEntitySpace"
    B["mempalace.mcp_server.KnowledgeGraph"]
    C["mempalace.mcp_server._kg_by_path"]
    D["mempalace.wal._wal_log"]
    E["SQLite Storage File (chroma.sqlite3)"]
    end

    A --> D
    D --> B
    B --> C
    C --> E
```
Sources: [mempalace/mcp_server/__init__.py:167-176](), [mempalace/mcp_server/_guards.py:122-130]()

---

# Page: Plugin Manifests & AI Client Integration

# Plugin Manifests & AI Client Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/plugins/marketplace.json](.agents/plugins/marketplace.json)
- [.antigravity-plugin/skills/mempalace-recall/SKILL.md](.antigravity-plugin/skills/mempalace-recall/SKILL.md)
- [.antigravity-plugin/skills/mempalace/SKILL.md](.antigravity-plugin/skills/mempalace/SKILL.md)
- [.claude-plugin/.mcp.json](.claude-plugin/.mcp.json)
- [.claude-plugin/README.md](.claude-plugin/README.md)
- [.claude-plugin/hooks/hooks.json](.claude-plugin/hooks/hooks.json)
- [.claude-plugin/skills/mempalace-recall/SKILL.md](.claude-plugin/skills/mempalace-recall/SKILL.md)
- [.claude-plugin/skills/mempalace-task/SKILL.md](.claude-plugin/skills/mempalace-task/SKILL.md)
- [.claude-plugin/skills/mempalace/SKILL.md](.claude-plugin/skills/mempalace/SKILL.md)
- [.codex-plugin/README.md](.codex-plugin/README.md)
- [.codex-plugin/hooks.json](.codex-plugin/hooks.json)
- [.cursor-plugin/README.md](.cursor-plugin/README.md)
- [.cursor-plugin/marketplace.json](.cursor-plugin/marketplace.json)
- [.cursor-plugin/plugin.json](.cursor-plugin/plugin.json)
- [.mcp.json](.mcp.json)
- [examples/mcp_setup.md](examples/mcp_setup.md)
- [integrations/shared/recall-protocol.md](integrations/shared/recall-protocol.md)
- [mempalace/instructions/search.md](mempalace/instructions/search.md)
- [mempalace/update_awareness.py](mempalace/update_awareness.py)
- [skills/mempalace-recall/SKILL.md](skills/mempalace-recall/SKILL.md)
- [skills/mempalace-task/SKILL.md](skills/mempalace-task/SKILL.md)
- [skills/mempalace/SKILL.md](skills/mempalace/SKILL.md)
- [tests/test_claude_marketplace_skills.py](tests/test_claude_marketplace_skills.py)
- [tests/test_claude_plugin_hook_config.py](tests/test_claude_plugin_hook_config.py)
- [tests/test_codex_plugin_manifest.py](tests/test_codex_plugin_manifest.py)
- [tests/test_update_awareness.py](tests/test_update_awareness.py)
- [website/concepts/the-palace.md](website/concepts/the-palace.md)
- [website/guide/antigravity.md](website/guide/antigravity.md)
- [website/guide/searching.md](website/guide/searching.md)

</details>



## Purpose & Scope

This page details how MemPalace integrates with various AI clients (Claude Code, Codex CLI, Cursor, Antigravity, and OpenClaw) through dedicated plugin manifests, marketplace metadata, bundled skills, update awareness systems, and per-client Model Context Protocol (MCP) launch configurations.

Sources: [[.claude-plugin/README.md:1-60]](), [[.codex-plugin/README.md:1-63]](), [[.cursor-plugin/README.md:1-146]](), [[website/guide/antigravity.md:1-35]]()

---

## Plugin Manifests & Marketplace Metadata

MemPalace ships structured plugin manifests that allow AI client harnesses to discover metadata, register MCP servers, and mount agent skills.

### Claude Code Plugin
*   **Manifest**: `.claude-plugin/plugin.json` specifies the plugin identity and registers the MCP server entry point via the `mempalace-mcp` command [[.claude-plugin/plugin.json:1-14]]().
*   **Marketplace**: `.claude-plugin/marketplace.json` defines project metadata, repository source, and versioning [[.claude-plugin/marketplace.json:1-18]]().
*   **Hooks**: Configured in `.claude-plugin/hooks/hooks.json` to execute Stop, SessionEnd, and PreCompact shell wrappers with strict timeout bounds tested in `tests/test_claude_plugin_hook_config.py` [[.claude-plugin/hooks/hooks.json:1-38]](), [[tests/test_claude_plugin_hook_config.py:1-31]]().

### Codex CLI Plugin
*   **Manifest**: `.codex-plugin/plugin.json` declares execution capabilities (`Interactive`, `Read`, `Write`), branding colors (`#7C3AED`), prompt suggestions, and links to `./skills/` [[.codex-plugin/README.md:1-43]]().
*   **Marketplace**: Integrates into Codex marketplaces via `codex plugin marketplace add` [[.codex-plugin/README.md:13-17]]().

### Cursor IDE Plugin
*   **Manifest**: `.cursor-plugin/plugin.json` and `.cursor-plugin/marketplace.json` configure Cursor-specific extension bindings [.cursor-plugin/plugin.json](), [.cursor-plugin/marketplace.json]().
*   **MCP Wiring**: Ships with `mcp.json` at the plugin root, instructing Cursor to auto-load the `mempalace` MCP server [[.cursor-plugin/README.md:77-89]]().

### Antigravity IDE Plugin
*   **Manifest & Install**: Managed through `hooks/antigravity/install.sh`, registering the stdio MCP server, the `mempalace` skill, and lifecycle hooks (`mempalace-save` and `mempalace-wake`) [[website/guide/antigravity.md:1-35]]().

Sources: [[.claude-plugin/plugin.json:1-25]](), [[.claude-plugin/marketplace.json:1-18]](), [[.codex-plugin/README.md:1-43]](), [.cursor-plugin/plugin.json](), [.cursor-plugin/marketplace.json](), [[website/guide/antigravity.md:1-35]](), [[.claude-plugin/hooks/hooks.json:1-38]](), [[tests/test_claude_plugin_hook_config.py:1-31]]()

---

## Skills, Commands Directories & Integrations

Each plugin bundles structured skills and slash commands to guide agent behavior during initialization, memory recall, and task coordination.

*   **`mempalace` Skill**: Guided first-time setup, topology selection (local private palace vs. shared-brain hub), MCP wiring, and version-correct instructions via `mempalace instructions <command>` [[.claude-plugin/skills/mempalace/SKILL.md:1-145]]().
*   **`mempalace-recall` Skill**: Enforces the canonical search-before-answer recall protocol from `integrations/shared/recall-protocol.md`, requiring verbatim quotes and preventing model guessing [[.claude-plugin/skills/mempalace-recall/SKILL.md:1-73]](), [[integrations/shared/recall-protocol.md:1-50]]().
*   **`mempalace-task` Skill**: Manages active task delegation, claims, logstream event appending, patch submission, and headless process launching [[.claude-plugin/skills/mempalace-task/SKILL.md:1-138]]().

### Natural Language Space to Code Entity Space (Recall & Task Routing)

```mermaid
graph TD
    subgraph "Natural Language Space (Agent Prompt)"
        A["'What did we decide about the database?'"]
        B["'Assign this task to Codex'"]
    end

    subgraph "Code Entity Space (Skills & MCP Tools)"
        direction LR
        A1["mempalace-recall SKILL.md"]
        A2["mempalace_search"]
        A3["searcher.py / KnowledgeGraph"]
        B1["mempalace-task SKILL.md"]
        B2["mempalace_task_create"]
        B3["logstream.sqlite3"]
    end

    A --> A1
    A1 --> A2
    A2 --> A3
    B --> B1
    B1 --> B2
    B2 --> B3
```

Sources: [[.claude-plugin/skills/mempalace/SKILL.md:1-145]](), [[.claude-plugin/skills/mempalace-recall/SKILL.md:1-73]](), [[.claude-plugin/skills/mempalace-task/SKILL.md:1-138]](), [[integrations/shared/recall-protocol.md:1-50]]()

---

## Update Awareness

MemPalace implements opt-in, cached release awareness via `mempalace/update_awareness.py` without forcing automatic installations or background network calls unless explicitly enabled.

*   **Policy Configuration**: `configure_updates()` persists user consent, check intervals, and installer type (`uv-tool`, `pipx`, `pip`) to `updates.json` [[mempalace/update_awareness.py:62-78]]().
*   **Stable Version Checks**: `fetch_latest_stable()` queries `https://pypi.org/pypi/mempalace/json` over HTTPS with bounded timeouts [[mempalace/update_awareness.py:81-92]]().
*   **Caching & Throttling**: `check_updates()` evaluates intervals from `updates-cache.json`, preventing redundant network requests on every session start [[mempalace/update_awareness.py:130-165]]().
*   **Upgrade Planning**: `prepare_upgrade()` generates safe command descriptions for agent display, requiring explicit user authorization before execution [[mempalace/update_awareness.py:176-207]](), [[tests/test_update_awareness.py:177-207]]().

Sources: [[mempalace/update_awareness.py:1-240]](), [[tests/test_update_awareness.py:1-293]]()

---

## Per-Client MCP Launch Configuration

All AI clients launch the underlying Model Context Protocol server over standard I/O (`stdio`) or HTTP transports, exposing the complete suite of MCP tools.

### Client Launch Matrix

| Client Harness | Configuration Mechanism | Entry Point / Command |
| :--- | :--- | :--- |
| **Claude Code** | `.claude-plugin/plugin.json` | `mempalace-mcp` [[.claude-plugin/plugin.json:10-14]]() |
| **Codex CLI** | `.mcp.json` / plugin config | `mempalace-mcp` [[.codex-plugin/README.md:77-89]]() |
| **Cursor IDE** | Plugin `mcp.json` | `mempalace-mcp` [[.cursor-plugin/README.md:77-89]]() |
| **Antigravity** | Generated `hooks.json` | `mempalace-mcp` via stdio [[website/guide/antigravity.md:9-17]]() |

### Client Integration Data Flow

```mermaid
graph LR
    subgraph "AI Client Space"
        H1["Claude Code"]
        H2["Codex CLI"]
        H3["Cursor / Antigravity"]
    end

    subgraph "MCP Transport & Protocol"
        T1["stdio / JSON-RPC"]
        P1["protocol.py Dispatcher"]
    end

    subgraph "Execution Layer"
        E1["mempalace-mcp EntryPoint"]
        E2["Palace Database & Storage"]
    end

    H1 --> T1
    H2 --> T1
    H3 --> T1
    T1 --> E1
    E1 --> P1
    P1 --> E2
```

Sources: [[.claude-plugin/plugin.json:1-14]](), [[.cursor-plugin/README.md:77-89]](), [[website/guide/antigravity.md:9-17]](), [[pyproject.toml:57-60]]()

---

# Page: HTTP Transport, Proxy & Lightweight Server

# HTTP Transport, Proxy & Lightweight Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mempalace/cli/_hub.py](mempalace/cli/_hub.py)
- [mempalace/cli/cmd_repair.py](mempalace/cli/cmd_repair.py)
- [mempalace/cli/cmd_serve.py](mempalace/cli/cmd_serve.py)
- [mempalace/cli/parser.py](mempalace/cli/parser.py)
- [mempalace/hub_client.py](mempalace/hub_client.py)
- [mempalace/mcp_light_server.py](mempalace/mcp_light_server.py)
- [mempalace/mcp_proxy.py](mempalace/mcp_proxy.py)
- [mempalace/mcp_server/http.py](mempalace/mcp_server/http.py)
- [mempalace/mcp_server/runtime.py](mempalace/mcp_server/runtime.py)
- [mempalace/query_parser.py](mempalace/query_parser.py)
- [mempalace/server_registry.py](mempalace/server_registry.py)
- [mempalace/transport.py](mempalace/transport.py)
- [tests/test_hub_client.py](tests/test_hub_client.py)
- [tests/test_hub_forward.py](tests/test_hub_forward.py)
- [tests/test_mcp_http_transport.py](tests/test_mcp_http_transport.py)
- [tests/test_mcp_light_server.py](tests/test_mcp_light_server.py)
- [tests/test_mcp_proxy.py](tests/test_mcp_proxy.py)
- [tests/test_query_parser.py](tests/test_query_parser.py)
- [tests/test_serve.py](tests/test_serve.py)
- [tests/test_stray_byte_consumers.py](tests/test_stray_byte_consumers.py)
- [website/guide/lightweight-mcp.md](website/guide/lightweight-mcp.md)
- [website/guide/remote-server.md](website/guide/remote-server.md)

</details>



## Purpose and Scope

This page covers the infrastructure enabling distributed and lightweight access to MemPalace: the native HTTP and Server-Sent Events (SSE) transport (`mempalace/mcp_server/http.py`) [mempalace/mcp_server/http.py:1](), the turnkey remote server runner `mempalace serve` (`mempalace/cli/cmd_serve.py`) [mempalace/cli/cmd_serve.py:72](), the per-palace server registry (`mempalace/server_registry.py`) [mempalace/server_registry.py:1](), the low-overhead stdio-to-hub auto-forwarding proxy (`mempalace/mcp_proxy.py`) [mempalace/mcp_proxy.py:1](), and the Lightweight MCP Server (`mempalace/mcp_light_server.py`) powered by the Palace Query Language parser (`mempalace/query_parser.py`) [mempalace/query_parser.py:1]().

---

## 1. HTTP/SSE Transport & Concurrency Control

The optional HTTP transport exposes the Model Context Protocol (MCP) over standard HTTP POST endpoints (typically `/mcp`) and real-time Server-Sent Events streams (for logstream coordination via `/logstream/stream`). 

### Readers-Writer Locking (`_RWLock`)
To prevent long-running palace operations (like vector indexing or heavy search queries) from starving incoming protocol handshakes (`initialize`, `tools/list`), the transport implements a writer-preferring readers-writer lock (`_RWLock`) [mempalace/mcp_server/http.py:14-123](). 
* **Protocol and independent methods** bypass the request lock entirely [mempalace/mcp_server/http.py:10-13]().
* **Palace reads** acquire read locks, permitting parallel concurrency [mempalace/mcp_server/http.py:10-13]().
* **Palace writes** acquire exclusive write locks [mempalace/mcp_server/http.py:10-13]().
* **Yielding writers** (`yield_write`) temporarily release the lock between individual ingested files during a large `mempalace mine` batch, allowing queued readers and protocol handshakes to proceed without blocking the connection for hours [mempalace/mcp_server/http.py:73-110]().

### Diagram: Natural Language Space to Code Entity Space (HTTP Transport)

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Shared HTTP Hub Service"] --> B["Concurrent Reader Requests"]
        A --> C["Exclusive Writing Session"]
        A --> D["Real-time SSE Stream"]
    end

    subgraph "Code Entity Space"
        B --> E["mempalace.mcp_server.http._RWLock.acquire_read"]
        C --> F["mempalace.mcp_server.http._RWLock.acquire_write"]
        D --> G["mempalace.mcp_server.http.ThreadingHTTPServer"]
        F --> H["mempalace.mcp_server.http._HTTP_MINE_LOCK"]
    end
```
Sources: [mempalace/mcp_server/http.py:14-140]()

---

## 2. Turnkey Remote Serving & Server Registry

The `mempalace serve` CLI command provides a secure runner for teams sharing a single centralized palace [mempalace/cli/cmd_serve.py:72-82]().

### Token Resolution and Security
* **Bearer Tokens**: Networked binds require a bearer token. Unless explicitly provided via `--token` or environment variables (`MEMPALACE_MCP_HTTP_TOKEN`), the server reuses or auto-generates a high-entropy secret, storing it securely with `0600` permissions at `~/.mempalace/server/<palace_key>/token` [website/guide/remote-server.md:122-130](), [mempalace/server_registry.py:60-104]().
* **Process Registry (`serverinfo.json`)**: When running, the server publishes its live state (`pid`, `host`, `port`, `scheme`, `read_only`, capabilities) to `~/.mempalace/server/<palace_key>/serverinfo.json` [mempalace/server_registry.py:64-138](). Local commands (like `mempalace mine`) consult this file via `server_registry.read_live_serverinfo()` to transparently forward write operations to the running hub instead of colliding over write locks [tests/test_hub_forward.py:1-12](). Dead PIDs recorded in stale files are automatically pruned by liveness checks (`_pid_alive`) [mempalace/server_registry.py:19-22]().

Sources: [mempalace/cli/cmd_serve.py:72-166](), [mempalace/server_registry.py:51-138](), [tests/test_hub_forward.py:1-150]()

---

## 3. Stdio Proxy & Auto-Forwarding

When agents launch an MCP session via stdio (`mempalace-mcp`), loading the full memory stack (including ChromaDB, embeddings, and telemetry) incurs a heavy memory footprint (~77 MB) [mempalace/mcp_proxy.py:1-10](). 

### Low-Overhead Proxy Architecture
The `mempalace.mcp_proxy` entry point imports only standard library modules alongside `config` and `server_registry`, operating at ~22 MB [mempalace/mcp_proxy.py:11-14](). 
1. **Hub Discovery**: `_hub_proxy_target()` checks for an active hub via `HubClient.discover(_config.palace_path)` [mempalace/mcp_server/runtime.py:48-57]().
2. **Transparent Forwarding**: If a live hub is detected, incoming JSON-RPC payloads are forwarded verbatim over HTTP with the palace bearer token [mempalace/mcp_server/runtime.py:74-103]().
3. **Degraded Fallback**: If the hub is unreachable during a read-only request, the proxy falls back to handling the request locally, logging a warning and injecting a degraded state notice into the tool output [mempalace/mcp_proxy.py:42-48](), [mempalace/mcp_server/runtime.py:74-103]().

### Diagram: Natural Language Space to Code Entity Space (Stdio Proxy)

```mermaid
graph TD
    subgraph "Natural Language Space"
        W["AI Agent Stdio Session"] --> X["Lightweight Proxy Launcher"]
        X --> Y["Live Hub Discovery"]
        X --> Z["Fallback Local Processing"]
    end

    subgraph "Code Entity Space"
        X --> P["mempalace.mcp_proxy"]
        Y --> H["mempalace.hub_client.HubClient.discover"]
        Y --> R["mempalace.server_registry.read_live_serverinfo"]
        Z --> S["mempalace.mcp_server.handle_request"]
    end
```
Sources: [mempalace/mcp_proxy.py:1-87](), [mempalace/mcp_server/runtime.py:48-103]()

---

## 4. Lightweight MCP Server & Query Parser

To mitigate schema token consumption caused by exposing 47 discrete MemPalace tools to AI agents, the lightweight server (`mempalace/mcp_light_server.py`) consolidates the surface down to 3 high-performance tools: `palace_query`, `palace_exec`, and `palace_coordinate` [mempalace/mcp_light_server.py:3-8]().

### Palace Query Language (PQL)
Input passed to the lightweight server is parsed using a specialized DSL tokenizer and parser (`mempalace/query_parser.py`) [mempalace/query_parser.py:1-6](). 

* **`tokenize_dsl()`**: Tokenizes single-line or multi-line queries while preserving quoted strings, escape sequences, and arrows (`->`, `=>`) [mempalace/query_parser.py:131-214]().
* **`parse_query_input()`**: Translates PQL statements (e.g., `FIND auth tokens IN backend/auth LIMIT 5`) into structured retrieval parameters [tests/test_query_parser.py:45-56]().
* **`parse_exec_input()`**: Translates mutating statements (e.g., `ADD IN backend/auth "content"`) into execution directives [tests/test_query_parser.py:155-166]().

### Summary of Light Tool Surface

| Tool Name | Purpose | Underlying Mechanism |
| :--- | :--- | :--- |
| `palace_query` | Read-only search, taxonomy, status, and graph traversal | Parsed via `parse_query_input()`, dispatches to standard handlers |
| `palace_exec` | Mutating writes, updates, KG insertions, and maintenance | Parsed via `parse_exec_input()`, routes through safety gates |
| `palace_coordinate` | Logstream event coordination, task tracking, and peer sync | Parsed via `parse_coordinate_input()`, manages agent sync states |

Sources: [mempalace/mcp_light_server.py:1-120](), [mempalace/query_parser.py:1-129](), [tests/test_query_parser.py:1-177]()

---

# Page: CLI Reference

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mempalace/cli/__init__.py](mempalace/cli/__init__.py)
- [mempalace/cli/_common.py](mempalace/cli/_common.py)
- [mempalace/cli/cmd_rooms.py](mempalace/cli/cmd_rooms.py)
- [mempalace/entity_detector.py](mempalace/entity_detector.py)
- [mempalace/migrate.py](mempalace/migrate.py)
- [mempalace/project_config.py](mempalace/project_config.py)
- [mempalace/project_scanner.py](mempalace/project_scanner.py)
- [mempalace/repair.py](mempalace/repair.py)
- [mempalace/room_detector_local.py](mempalace/room_detector_local.py)
- [tests/test_backups.py](tests/test_backups.py)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/test_entity_detector.py](tests/test_entity_detector.py)
- [tests/test_migrate.py](tests/test_migrate.py)
- [tests/test_palace.py](tests/test_palace.py)
- [tests/test_project_scanner.py](tests/test_project_scanner.py)
- [tests/test_repair.py](tests/test_repair.py)
- [tests/test_room_detector_local.py](tests/test_room_detector_local.py)
- [tests/test_rooms.py](tests/test_rooms.py)
- [tests/test_rooms_pending_snapshot_contract.py](tests/test_rooms_pending_snapshot_contract.py)

</details>



The `mempalace` command-line interface is the primary entry point for managing your local memory palace. It serves as an orchestrator that coordinates data ingestion (mining), semantic retrieval, and database health. The CLI is designed to work without external API keys, utilizing local resources for both vector storage and knowledge graph management.

For details on package structure (`parser.py`, `cmd_*` modules), command dispatching, and environment sanitation, see `tests/test_cli.py` [tests/test_cli.py:41-95]().

### Command Overview

The CLI follows a standard sub-command pattern: `mempalace <command> [options]`.

| Command | Purpose | Primary Module |
| :--- | :--- | :--- |
| `init` | Scans directory for entities and sets up room taxonomy. | `entity_detector.py`, `room_detector_local.py` |
| `mine` | Ingests project files, conversations, or binary documents. | `miner.py`, `convo_miner.py`, `general_extractor.py` |
| `search` | Performs semantic search across wings and rooms. | `searcher.py` |
| `wake-up` | Generates a "context injection" string for AI session starts. | `layers.py` |
| `status` | Displays palace statistics and ingestion history. | `miner.py` |
| `repair` | Rebuilds the HNSW vector index and prunes corrupt IDs. | `repair.py` |
| `split` | Splits concatenated mega-files into per-session files. | `split_mega_files.py` |
| `mcp` | Displays the setup command for the MCP server. | `mcp_server.py` |
| `logstream` | Coordination layer for multi-agent event tailing (RFC 003). | `logstream.py` |

**Sources:** [tests/test_cli.py:18-32](), [mempalace/repair.py:11-25]()

---

### Orchestration Architecture & Code Space Mapping

The CLI acts as the bridge between the user's "Natural Language Space" (queries and files) and the "Code Entity Space" (vector collections and relational triples).

**CLI to Engine Mapping (Natural Language Space to Code Entity Space)**
```mermaid
graph TD
    User["User Natural Language Query / Files"] -- "mempalace mine" --> CLI_Mine["mempalace.cli:cmd_mine"]
    User -- "mempalace search" --> CLI_Search["mempalace.cli:cmd_search"]
    User -- "mempalace repair" --> CLI_Repair["mempalace.cli:cmd_repair"]
    
    CLI_Mine -- "invokes" --> Miner["mempalace.miner:mine"]
    CLI_Search -- "invokes" --> Searcher["mempalace.searcher:search"]
    CLI_Repair -- "invokes" --> Repair["mempalace.repair:rebuild_from_sqlite"]
    
    Miner -- "upserts into" --> Chroma["ChromaBackend / ChromaCollection"]
    Miner -- "adds triples to" --> KG["mempalace.knowledge_graph:KnowledgeGraph"]
    
    Searcher -- "queries" --> Chroma
    Searcher -- "applies filters" --> Metadata["Metadata (wing, room)"]

    Repair -- "reads ground truth" --> SQLite["chroma.sqlite3"]
    Repair -- "rebuilds index" --> Chroma
```
**Sources:** [tests/test_cli.py:100-170](), [mempalace/repair.py:14-18](), [mempalace/repair.py:53-60]()

---

### Core Operations

#### Data Ingestion: Mining
The `mine` command is the workhorse for populating the palace. It supports project source mining via `miner.py` [tests/test_cli.py:25-25](), conversation transcription via `convo_miner.py`, and general extractions. Entity and room detection during initialization rely on `entity_detector.py` [mempalace/entity_detector.py:1-31]() and `room_detector_local.py` [mempalace/room_detector_local.py:1-10](), while codebases and repositories are scanned via `project_scanner.py` [mempalace/project_scanner.py:1-16]().

For details on file discovery, gitignore rules, chunking, locking, and idempotency, see [Data Ingestion: Mining Projects & Conversations](#3.1).

#### Search & Memory Retrieval
The `search` command allows for high-precision retrieval by leveraging the Palace hierarchy, supporting wing/room filters and date windows (`since`, `before`) [tests/test_cli.py:147-170](). The `wake-up` command queries the memory stack to inject context.

For details on the searcher package, closet boosting, the 4-layer Memory Stack (`layers.py`), and hybrid BM25+vector ranking, see [Search & Memory Retrieval](#3.2).

#### Database Maintenance
Because MemPalace relies on local storage (ChromaDB and SQLite), it includes robust utilities to handle data corruption, version migration, and performance bloat:
*   **Repair:** Scans for corrupt IDs and rebuilds HNSW indices from `chroma.sqlite3` [mempalace/repair.py:11-18]().
*   **Migrate:** Recovers palaces created with different ChromaDB versions [mempalace/migrate.py:3-13]().
*   **Dedup & Sync:** Cleans duplicate drawers and synchronizes with gitignore state.

For details on repair, dedup, sync, migrate, audit, and backup commands, see [Database Maintenance: Dedup, Repair, Sync & Migration](#3.3).

---

### Execution Flow: Initialization to Search

The following diagram illustrates the lifecycle coordination across CLI modules.

**Palace Lifecycle Flow**
```mermaid
sequenceDiagram
    participant U as User
    participant C as mempalace.cli
    participant ED as mempalace.entity_detector
    participant M as mempalace.miner
    participant S as mempalace.searcher
    participant R as mempalace.repair

    U->>C: mempalace init
    C->>ED: detect_entities() / scan()
    ED-->>C: Entity Candidates & Taxonomy
    Note over C: Sets up Wing/Room structure

    U->>C: mempalace mine
    C->>M: mine(project_dir)
    M->>M: check idempotency & file locks
    Note over M: Ingests into vector & KG storage

    U->>C: mempalace search "query"
    C->>S: search(query, wing, room, since)
    S-->>U: Ranked Memory Drawers

    U->>C: mempalace repair
    C->>R: rebuild_from_sqlite()
    Note over R: Rebuilds HNSW index from chroma.sqlite3
```
**Sources:** [tests/test_cli.py:20-32](), [mempalace/repair.py:11-18](), [mempalace/entity_detector.py:26-31]()

---

# Page: Data Ingestion: Mining Projects & Conversations

# Data Ingestion: Mining Projects & Conversations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [mempalace/README.md](mempalace/README.md)
- [mempalace/collision_scan.py](mempalace/collision_scan.py)
- [mempalace/convo_miner.py](mempalace/convo_miner.py)
- [mempalace/diary_ingest.py](mempalace/diary_ingest.py)
- [mempalace/format_miner.py](mempalace/format_miner.py)
- [mempalace/ids.py](mempalace/ids.py)
- [mempalace/miner.py](mempalace/miner.py)
- [mempalace/normalize.py](mempalace/normalize.py)
- [mempalace/palace/writes.py](mempalace/palace/writes.py)
- [mempalace/split_mega_files.py](mempalace/split_mega_files.py)
- [mempalace/sweeper.py](mempalace/sweeper.py)
- [tests/test_codex_fallback.py](tests/test_codex_fallback.py)
- [tests/test_collision_scan.py](tests/test_collision_scan.py)
- [tests/test_convo_miner.py](tests/test_convo_miner.py)
- [tests/test_convo_miner_unit.py](tests/test_convo_miner_unit.py)
- [tests/test_convo_spellcheck_optin.py](tests/test_convo_spellcheck_optin.py)
- [tests/test_convo_transforms.py](tests/test_convo_transforms.py)
- [tests/test_diary_write_path.py](tests/test_diary_write_path.py)
- [tests/test_drawers_removed.py](tests/test_drawers_removed.py)
- [tests/test_file_drawer_writes.py](tests/test_file_drawer_writes.py)
- [tests/test_format_miner.py](tests/test_format_miner.py)
- [tests/test_ids.py](tests/test_ids.py)
- [tests/test_miner.py](tests/test_miner.py)
- [tests/test_miner_jsonl_visibility.py](tests/test_miner_jsonl_visibility.py)
- [tests/test_non_regular_file_guards.py](tests/test_non_regular_file_guards.py)
- [tests/test_normalize.py](tests/test_normalize.py)
- [tests/test_palace_package.py](tests/test_palace_package.py)
- [tests/test_readme_claims.py](tests/test_readme_claims.py)
- [tests/test_remine_reuses_vectors.py](tests/test_remine_reuses_vectors.py)
- [tests/test_split_mega_files.py](tests/test_split_mega_files.py)
- [tests/test_sweeper.py](tests/test_sweeper.py)
- [website/reference/modules.md](website/reference/modules.md)

</details>



The MemPalace ingestion system transforms raw project source code, documentation, binary documents, and chat transcripts into a structured, searchable "Palace." It relies on specialized ingestion pipelines—primarily `miner.py` for codebases and project files [mempalace/miner.py:3-8](), `convo_miner.py` for chat transcripts [mempalace/convo_miner.py:3-9](), and `format_miner.py` for office-format documents [mempalace/format_miner.py:3-17]()—coordinated through the core CLI and storage primitives.

Sources: [mempalace/miner.py:3-8](), [mempalace/convo_miner.py:3-9](), [mempalace/format_miner.py:3-17]()

---

## 1. The Ingestion Command

The `mempalace mine` command serves as the primary entry point for all data ingestion. It parses arguments, resolves configuration, and dispatches to the appropriate miner based on the `--mode` flag.

| Command | Pipeline Module | Primary Use Case |
| :--- | :--- | :--- |
| `mempalace mine <dir>` | `mempalace.miner` | Project source code, documentation, and config files [mempalace/miner.py:3-8]() |
| `mempalace mine <dir> --mode convos` | `mempalace.convo_miner` | Chat exports from Claude, ChatGPT, Slack, or JSONL transcripts [mempalace/convo_miner.py:3-9]() |
| `mempalace mine <dir> --mode extract` | `mempalace.format_miner` | Binary office documents (PDF, DOCX, PPTX, XLSX, RTF, EPUB) via MarkItDown / striprtf [mempalace/format_miner.py:3-17]() |

Sources: [mempalace/miner.py:3-8](), [mempalace/convo_miner.py:3-9](), [mempalace/format_miner.py:3-17]()

---

## 2. Project File Mining (`miner.py`)

The project miner treats a target directory as a "Wing" and organizes files into "Rooms" based on folder structure and content analysis [mempalace/miner.py:3-8]().

### File Discovery & Extension Handling
The miner recursively walks the project tree while respecting exclusion rules:
- **Readable Extensions**: Covers standard programming languages, web templates (including PHP ecosystem extensions like `.blade.php`, `.twig`, `.ctp`, and `.module`), and documentation formats (`READABLE_EXTENSIONS`, `PHP_EXTENSIONS`) [mempalace/miner.py:96-169]().
- **Skip Files**: Automatically ignores project metadata files and lockfiles such as `package-lock.json`, `pnpm-lock.yaml`, `yarn.lock`, and mempalace project files (`SKIP_FILENAMES`) [mempalace/miner.py:171-177]().
- **Skip Directories**: Standard noise directories like `.git`, `node_modules`, and `__pycache__` are excluded via `SKIP_DIRS` [mempalace/palace.py:37-40]().

### Chunking Strategy & Safety Rails
To maintain semantic context for vector search, files are split into overlapping segments ("drawers"):
- **Chunk Size & Overlap**: Default chunk size is set to `DEFAULT_CHUNK_SIZE` (800 characters) with an overlap of `DEFAULT_CHUNK_OVERLAP` (100 characters) [mempalace/config.py:1-187]().
- **Size Caps**: Files larger than `MAX_FILE_SIZE` (500 MB) are skipped [mempalace/miner.py:189](). A per-file chunk cap (`MAX_CHUNKS_PER_FILE = 50_000`) prevents pathological artifacts or giant lockfiles from bloating the vector store [mempalace/miner.py:203]().

### Project Ingestion Data Flow

**Title: Project Ingestion Data Flow Bridge**
```mermaid
graph TD
    subgraph "CLI_Space"
        CLI["cmd_mine()"]
    end

    subgraph "Natural_Language_Space"
        SF["Source_Files (.py/.md/.js)"]
    end

    subgraph "Miner_Space (mempalace/miner.py)"
        M["mine()"]
        SP["scan_project()"]
        RD["detect_room()"]
        CT["chunk_text()"]
    end

    subgraph "Code_Entity_Space (mempalace/palace.py)"
        FAM["file_already_mined()"]
        WFD["write_file_drawers()"]
        COL[("mempalace_drawers (ChromaCollection)")]
    end

    CLI -->|project_dir| M
    SF --> SP
    SP --> M
    M --> FAM
    M --> RD
    RD --> CT
    CT --> WFD
    WFD --> COL
```
Sources: [mempalace/miner.py:1-219](), [mempalace/palace.py:33-58]()

---

## 3. Conversation Mining (`convo_miner.py`) & Multi-Vendor Normalization (`normalize.py`)

Chat transcripts and AI session logs are ingested via `convo_miner.py`, which normalizes vendor-specific formats and chunks interactions by conversational turn [mempalace/convo_miner.py:3-9]().

### Normalization & RFC 002 Transform Stamps (`normalize.py`)
Before chunking, `normalize.py` inspects and converts various export formats (Claude.ai JSON, ChatGPT `conversations.json`, Claude Code JSONL, Codex CLI JSONL, Gemini CLI JSONL, Slack exports) into standard MemPalace transcript format utilizing `>` markers for user prompts [mempalace/normalize.py:5-20]().
- **Noise Stripping**: `strip_noise()` removes system reminders, tool outputs, hook executions, and UI chrome like `(ctrl+o to expand)` while preserving user prose [mempalace/normalize.py:64-147]().
- **RFC 002 Transforms**: Parsing operations track applied transformations using `recording_transforms()` and ContextVars (`_NORMALIZE_RUN`), stamping metadata with `NORMALIZE_VERSION` [mempalace/normalize.py:43-54]().

### Exchange-Pair Chunking (`chunk_exchanges`)
`convo_miner.py` groups conversational turns into atomic units:
- **Exchange Unit**: One user turn (`>`) and the subsequent AI response form a single drawer [mempalace/convo_miner.py:6-8]().
- **Verbatim Principle**: Responses are stored in full without summarization to ensure 100% recall [mempalace/miner.py:3-8]().
- **Fallback**: If no dialogue markers are present, it falls back to paragraph chunking or line groups, respecting `CHUNK_SIZE` [tests/test_convo_miner_unit.py:34-58]().

### Conversation Ingestion Data Flow

**Title: Conversation Ingestion Pipeline Bridge**
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        CE["Chat_Transcript (JSONL/JSON)"]
    end

    subgraph "Normalization_Space (mempalace/normalize.py)"
        N["normalize()"]
        SN["strip_noise()"]
        RT["recording_transforms()"]
    end

    subgraph "Mining_Space (mempalace/convo_miner.py)"
        MC["mine_convos()"]
        CH["chunk_exchanges()"]
        DH["_detect_hall_cached()"]
    end

    subgraph "Code_Entity_Space (mempalace/palace.py)"
        WFD["write_file_drawers()"]
        DB[("mempalace_drawers (ChromaCollection)")]
    end

    CE --> N
    N --> SN
    SN --> RT
    RT --> MC
    MC --> CH
    CH --> DH
    DH --> WFD
    WFD --> DB
```
Sources: [mempalace/normalize.py:5-147](), [mempalace/convo_miner.py:3-137]()

---

## 4. Specialized Ingestion Pipelines

MemPalace features several purpose-built ingestion modules for non-standard formats and real-time streams:

- **Format Miner (`format_miner.py`)**: Handles binary office documents (`.pdf`, `.docx`, `.pptx`, `.xlsx`, `.epub`) via Microsoft's `MarkItDown` library and `.rtf` files via `striprtf` [mempalace/format_miner.py:3-34](). Conversions happen entirely in-memory at read-time with extensive fringe-case handling (`ExtractionStatus`) [mempalace/format_miner.py:14-17, 156-178]().
- **Diary Ingest (`diary_ingest.py`)**: Manages daily Markdown summaries, producing one drawer per date and organizing closets atomically [mempalace/diary_ingest.py:5-10](). Incremental updates are tracked via content hashing in state files under `~/.mempalace/state/` [mempalace/diary_ingest.py:48-60]().
- **Mega-File Splitting (`split_mega_files.py`)**: Scans directories for concatenated Claude Code logs (`Claude Code v` headers), separating true session boundaries from context restores and generating descriptive filenames based on timestamps and initial prompts [mempalace/split_mega_files.py:6-12, 86-179]().
- **Sweeper (`sweeper.py`)**: Message-granular miner that captures recent messages from active session logs using deterministic IDs to prevent duplication.
- **General Extractor (`general_extractor.py`)**: Heuristic extractor that identifies semantic memory types (decisions, facts, tasks) during ingestion and populates `extract_mode` metadata [mempalace/convo_miner.py:143]().

Sources: [mempalace/format_miner.py:3-17](), [mempalace/diary_ingest.py:5-60](), [mempalace/split_mega_files.py:6-179]()

---

## 5. Idempotency, Schema Versioning & Mine Locks

To ensure consistency and prevent data corruption during concurrent operations:

- **Mine Locks**: The `mine_lock` context manager (and `mine_palace_lock`) serializes write access per source file or palace, preventing terminal or multi-agent race conditions [mempalace/miner.py:47-48](), [mempalace/diary_ingest.py:11, 173]().
- **Idempotency Checks**: The `file_already_mined()` helper inspects stored metadata and content hashes, skipping unchanged files on subsequent runs [mempalace/miner.py:44](), [mempalace/convo_miner.py:41]().
- **Schema Versioning & Stale Purging**: Drawers are stamped with version identifiers (`NORMALIZE_VERSION`, `CONVO_CHUNKER_VERSION`, `GENERAL_EXTRACTOR_VERSION`) [mempalace/convo_miner.py:35-38](). When schema versions bump, the next mine pass automatically purges stale drawers and refiles files without requiring manual database resets [tests/test_convo_miner.py:135-142]().

Sources: [mempalace/miner.py:44-48](), [mempalace/convo_miner.py:35-41](), [mempalace/palace/writes.py:11-45]()

---

# Page: Search & Memory Retrieval

# Search & Memory Retrieval

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/CLOSETS.md](docs/CLOSETS.md)
- [mempalace/cli/cmd_query.py](mempalace/cli/cmd_query.py)
- [mempalace/date_window.py](mempalace/date_window.py)
- [mempalace/integrations/hermes/__init__.py](mempalace/integrations/hermes/__init__.py)
- [mempalace/layers.py](mempalace/layers.py)
- [mempalace/search_util.py](mempalace/search_util.py)
- [mempalace/searcher/__init__.py](mempalace/searcher/__init__.py)
- [mempalace/searcher/candidates.py](mempalace/searcher/candidates.py)
- [mempalace/searcher/cli_search.py](mempalace/searcher/cli_search.py)
- [mempalace/searcher/filters.py](mempalace/searcher/filters.py)
- [mempalace/searcher/query.py](mempalace/searcher/query.py)
- [mempalace/searcher/ranking.py](mempalace/searcher/ranking.py)
- [mempalace/searcher/sqlite_bm25.py](mempalace/searcher/sqlite_bm25.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/mcp/test_argument_validation.py](tests/mcp/test_argument_validation.py)
- [tests/mcp/test_search.py](tests/mcp/test_search.py)
- [tests/test_closet_boost_ranking.py](tests/test_closet_boost_ranking.py)
- [tests/test_closets.py](tests/test_closets.py)
- [tests/test_date_window.py](tests/test_date_window.py)
- [tests/test_dialect.py](tests/test_dialect.py)
- [tests/test_hermes_integration.py](tests/test_hermes_integration.py)
- [tests/test_hybrid_search.py](tests/test_hybrid_search.py)
- [tests/test_layers.py](tests/test_layers.py)
- [tests/test_miner_fts5_validation.py](tests/test_miner_fts5_validation.py)
- [tests/test_search_distance_cutoff.py](tests/test_search_distance_cutoff.py)
- [tests/test_search_distinct_closet_results.py](tests/test_search_distinct_closet_results.py)
- [tests/test_searcher.py](tests/test_searcher.py)

</details>



This page details the technical architecture and mechanisms MemPalace uses to locate, rank, and retrieve information. It covers the modular `searcher` package (`query.py`, `candidates.py`, `ranking.py`, `filters.py`, `sqlite_bm25.py`, `cli_search.py`), closet structures and closet boosting, the 4-layer Memory Stack (`layers.py`), wake-up protocols, date window filtering, palace graph traversal, and hybrid BM25+vector ranking.

---

## 1. Searcher Package Architecture & Hybrid Retrieval

The search subsystem resides in the `mempalace/searcher/` package [mempalace/searcher/__init__.py:12-14](). Rather than a monolithic module, it is split into execution fragments that dynamically exec into the package's global namespace on import [mempalace/searcher/__init__.py:76-98]().

### Fragment Catalog
*   `ranking.py`: Implements vector distance calculations (`_vector_distance`), stop-word resolution (`_resolve_stop_words`), and the core hybrid re-ranking function (`_hybrid_rank`) [mempalace/searcher/ranking.py:32-171]().
*   `filters.py`: Composes metadata query clauses (wing, room, source file) for storage backends [tests/test_searcher.py:28-68]().
*   `sqlite_bm25.py`: Handles pure SQLite-based BM25 fallback searches via FTS5 trigram indexes (`_bm25_only_via_sqlite`) when HNSW vector segments are diverged [mempalace/searcher/sqlite_bm25.py:128-144]().
*   `candidates.py`: Expands and merges candidate pools across disparate search backends.
*   `query.py`: Orchestrates collection openings, error handling, and fallback execution between vector queries and post-filters [mempalace/searcher/query.py:6-95]().
*   `cli_search.py`: Formats search results for terminal output.

### Hybrid BM25 + Vector Ranking
MemPalace executes a hybrid search where direct drawer semantic search serves as the non-negotiable floor, while keyword scoring and closet hits provide dynamic rank boosts [mempalace/searcher/__init__.py:5-10]().

The weighting between vector similarity and lexical score is resolved via `_resolve_hybrid_rank_weights()`, which checks environment variables (`MEMPALACE_HYBRID_VECTOR_WEIGHT` / `MEMPALACE_HYBRID_BM25_WEIGHT`), project config (`config.json`), and falls back to default weights of `0.6` (vector) and `0.4` (BM25) [mempalace/searcher/ranking.py:85-105]().

**Diagram: Hybrid Search & Retrieval Flow (Natural Language to Code Entity Space)**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["UserNaturalLanguageQuery"]
    end

    subgraph "searcher.py Package"
        B["sanitize_query()"]
        C["search_memories()"]
        D["_bm25_only_via_sqlite()"]
        E["_hybrid_rank()"]
    end

    subgraph "Code Entity Space (Storage Backends)"
        F[("ChromaCollection.query()")]
        G[("ChromaDB HNSW Index")]
        H[("SQLite FTS5 Table")]
        I["DrawerRecord (Document + Metadata)"]
    end

    A --> B
    B -- "CleanedQuery" --> C
    C --> D
    C --> E
    C --> F
    D --> H
    F --> G
    G --> I
    H --> I
    I -- "CandidatePool" --> E
    E -- "SortedResults" --> C
```
**Sources:** [mempalace/searcher/__init__.py:5-10](), [mempalace/searcher/ranking.py:85-105](), [mempalace/searcher/sqlite_bm25.py:128-144](), [tests/test_searcher.py:28-68]()

---

## 2. Closets & Closet Boosting

Closets represent compressed pointer indexes that map topic headings and entities to specific source drawers [tests/test_closets.py:2-23]().

### Closet Line Format and Persistence
Closet lines are compiled using `build_closet_lines()`, formatting entries into a strict pointer shape (`topic|entities|→refs`) [tests/test_closets.py:150-170](). These lines are packed up to `CLOSET_CHAR_LIMIT` and upserted into the closets collection via `upsert_closet_lines()` [tests/test_closets.py:11-12]().

### Closet Boosting Mechanics
When `search_memories()` executes, `_closet_boosts()` queries the closets collection to locate best-per-source pointer hits [mempalace/searcher/query.py:106-156](). 
*   **Rank Signal, Never a Gate**: Closets act strictly as a ranking boost. If a closet agrees with a direct drawer hit, its source file receives a boost score [tests/test_hybrid_search.py:104-150]().
*   **Safety Invariant**: Weak or misleading closets (e.g., regex extractions pointing to incorrect drawers) can promote a drawer but *never* hide a drawer that direct vector/lexical search would have surfaced [tests/test_hybrid_search.py:114-132]().
*   **AAAK Filtering**: AAAK summaries from legacy compression passes are automatically stripped during closet ranking calculations [mempalace/searcher/query.py:114-116]().

**Sources:** [tests/test_closets.py:2-50](), [mempalace/searcher/query.py:106-156](), [tests/test_hybrid_search.py:104-150]()

---

## 3. The 4-Layer Memory Stack

To optimize context window efficiency, MemPalace structures agent memory into four distinct tiers (`layers.py`) [mempalace/layers.py:3-17]().

| Layer | Name | Size (Tokens) | Loading Trigger | Implementation Source |
| :--- | :--- | :--- | :--- | :--- |
| **L0** | **Identity** | ~100 | Always | Reads from `~/.mempalace/identity.txt` [mempalace/layers.py:8](). |
| **L1** | **Essential Story** | ~500-800 | Always | Auto-generated from recent/high-weight drawers [mempalace/layers.py:9](). |
| **L2** | **On-Demand** | ~200-500 | Contextual | Loaded when a specific wing or room is requested [mempalace/layers.py:10](). |
| **L3** | **Deep Search** | Unlimited | Explicit | Full semantic search via `search_memories()` [mempalace/layers.py:11](). |

### L1 Generation & Read-Window Budgeting
`Layer1` fetches recent windows via `fetch_recent_window()`, scoring candidate records by `importance`, `emotional_weight`, or `weight` metadata attributes [mempalace/layers.py:164-172](). To prevent hangs within hooks (which enforce a 500 ms budget), reads run with strict wall-clock timeout guards (`_RECENT_READ_BUDGET = 0.3s`) across daemon-threaded execution workers [mempalace/layers.py:85-143]().

**Diagram: Memory Stack & Wake-Up Flow**
```mermaid
graph TD
    subgraph "Agent Wake-Up Call"
        A["mempalace wake-up"]
    end

    subgraph "mempalace/layers.py Stack"
        B["Layer0: Identity (~100 tokens)"]
        C["Layer1: Essential Story (~600 tokens)"]
        D["Layer2: On-Demand Wing/Room"]
        E["Layer3: Deep Search (Searcher API)"]
    end

    subgraph "Storage & File System"
        F["~/.mempalace/identity.txt"]
        G[("fetch_recent_window()")]
        H[("search_memories()")]
    end

    A --> B
    A --> C
    B --> F
    C --> G
    D --> E
    E --> H
```
**Sources:** [mempalace/layers.py:3-17](), [mempalace/layers.py:85-172]()

---

## 4. Date Windows & Filtering

MemPalace supports temporal scoping via date window parsing (`date_window.py`) and metadata filtering (`filters.py`) [mempalace/searcher/__init__.py:42-43]().

### Date Window Parsing & SQL Prefilters
*   `parse_window()` interprets natural or ISO date boundaries (e.g., `since:2026-01-01 before:today`).
*   `_window_sql_prefilters()` constructs SQL-side narrowing bounds on the ISO `filed_at` string at whole-day granularity [mempalace/searcher/sqlite_bm25.py:33-66](). This ensures bounds remain wider than every ISO-8601 offset variant while letting Python perform exact instant-level re-filtering.

### Metadata Where-Clauses
`build_where_filter()` constructs backend-specific query dictionaries (such as ChromaDB `$and` operator clauses) combining `wing`, `room`, and `source_file` constraints [tests/test_searcher.py:28-68](). When filtered queries fail due to HNSW segment inconsistencies, `_query_drawers_with_filter_fallback()` catches the exception, executes an unfiltered over-fetched query, and applies Python-side post-filtering [mempalace/searcher/query.py:41-95]().

**Sources:** [mempalace/search_util.py:1-40](), [mempalace/searcher/sqlite_bm25.py:33-66](), [mempalace/searcher/query.py:41-95](), [tests/test_searcher.py:28-68]()

---

## 5. Palace Graph Traversal & Tunnels

The structural navigation graph (`palace_graph.py`) treats rooms as nodes and shared metadata relationships as edges, allowing agents to traverse context across wing boundaries.

*   **Halls**: Corridors connecting rooms sharing the same wing namespace.
*   **Tunnels**: Explicit or topic-driven links connecting identical rooms across distinct wings.
*   **Graph Operations**: Functions like `traverse()`, `create_tunnel()`, and `follow_tunnels()` manage path creation and adjacency lookups inside the `hallways.sqlite3` graph store [tests/test_closets.py:51-56]().

**Sources:** [tests/test_closets.py:51-56](), [mempalace/palace_graph.py:1-40]()

---

## 6. Query Sanitizer (Anti-Contamination)

AI agents frequently inject extensive system instructions into user prompts. Unsanitized queries overwhelm local embedding spaces. The `sanitize_query` pipeline protects retrieval integrity through four structured steps [mempalace/query_sanitizer.py:4-19]().

1.  **Passthrough**: Queries under `SAFE_QUERY_LENGTH` (200 chars) pass unmodified [mempalace/query_sanitizer.py:106-113]().
2.  **Question Extraction**: Scans for terminal punctuation (`?`, `？`), prioritizing the final question clause [mempalace/query_sanitizer.py:115-156]().
3.  **Tail Sentence Extraction**: Extracts the final meaningful sentence meeting `MIN_QUERY_LENGTH` (10 chars) [mempalace/query_sanitizer.py:158-178]().
4.  **Tail Truncation**: Fallback truncation taking the last `MAX_QUERY_LENGTH` (250 chars) [mempalace/query_sanitizer.py:180-183]().

**Sources:** [mempalace/query_sanitizer.py:4-38](), [mempalace/query_sanitizer.py:106-183]()

---

# Page: Database Maintenance: Dedup, Repair, Sync & Migration

# Database Maintenance: Dedup, Repair, Sync & Migration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mempalace/encoding_repair.py](mempalace/encoding_repair.py)
- [mempalace/exporter.py](mempalace/exporter.py)
- [mempalace/metadata_types.py](mempalace/metadata_types.py)
- [mempalace/migrate.py](mempalace/migrate.py)
- [mempalace/repair.py](mempalace/repair.py)
- [mempalace/stored_text.py](mempalace/stored_text.py)
- [mempalace/sync.py](mempalace/sync.py)
- [scripts/mempalace_repair_encoding.py](scripts/mempalace_repair_encoding.py)
- [tests/test_backups.py](tests/test_backups.py)
- [tests/test_bookkeeping_rows.py](tests/test_bookkeeping_rows.py)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/test_encoding_repair.py](tests/test_encoding_repair.py)
- [tests/test_exporter.py](tests/test_exporter.py)
- [tests/test_hnsw_capacity.py](tests/test_hnsw_capacity.py)
- [tests/test_hnsw_payload_health.py](tests/test_hnsw_payload_health.py)
- [tests/test_migrate.py](tests/test_migrate.py)
- [tests/test_repair.py](tests/test_repair.py)
- [tests/test_repair_encoding_cli.py](tests/test_repair_encoding_cli.py)
- [tests/test_stored_text.py](tests/test_stored_text.py)
- [tests/test_sync.py](tests/test_sync.py)

</details>



This page documents the maintenance subsystem of MemPalace, which ensures the integrity, performance, and version compatibility of the Palace storage. These operations are critical for managing long-term memory growth, resolving file-system drift, repairing vector database index corruption, and maintaining text encoding health.

## Overview of Maintenance Commands

The maintenance suite consists of several CLI commands and modules targeting specific failure modes, data redundancy, environment synchronization, and format normalization.

| Command | Module | Purpose |
| :--- | :--- | :--- |
| `mempalace dedup` | `mempalace/dedup.py` | Removes near-duplicate drawers using cosine distance. |
| `mempalace repair` | `mempalace/repair.py` | Fixes HNSW index bloat, payload health, and corrupt embedding IDs. |
| `mempalace sync` | `mempalace/sync.py` | Prunes drawers for files that are gitignored or deleted. |
| `mempalace migrate` | `mempalace/migrate.py` | Recovers data from incompatible ChromaDB versions via raw SQL. |
| `mempalace export` | `mempalace/exporter.py` | Dumps the palace to a browsable Markdown folder structure. |

Sources: [mempalace/cli.py:11-28](), [mempalace/dedup.py:1-23](), [mempalace/repair.py:1-30](), [mempalace/sync.py:1-20](), [mempalace/exporter.py:1-12]()

---

## Deduplication: The Greedy Algorithm

When files are mined multiple times or across different wings, near-identical "drawers" (vector chunks) accumulate. The `dedup` command identifies these using the configured storage backend's similarity search [mempalace/dedup.py:5-12]().

### Data Flow: Source Grouping and Comparison

1.  **Grouping**: `get_source_groups()` clusters drawers by their `source_file` metadata, preflighting HNSW divergence to avoid process crashes on corrupted indexes [mempalace/dedup.py:53-74](), [mempalace/dedup.py:88-92]().
2.  **Sorting**: `dedup_source_group()` sorts drawers by document length (longest first) to ensure the most informative version is kept [mempalace/dedup.py:98-106]().
3.  **Greedy Comparison**: For each drawer, the system calls `col.query()` to find the nearest neighbors already in the "kept" set [mempalace/dedup.py:121-125]().
4.  **Thresholding**: If the cosine distance is below `DEFAULT_THRESHOLD` (0.15), it is marked as a duplicate and queued for `col.delete()` [mempalace/dedup.py:39-39](), [mempalace/dedup.py:129-136]().

### Natural Language Space to Code Entity Space: Deduplication

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["Redundant Files"] --> B["Similar Memories"]
        B --> C["Keep Richest Version"]
    end

    subgraph "Code_Entity_Space"
        D["get_source_groups()"] --> E["dedup_source_group()"]
        E --> F["col.query(include=['distances'])"]
        F --> G["col.delete(ids=to_delete)"]
    end

    B -.-> D
    C -.-> E
```
Sources: [mempalace/dedup.py:53-146](), [tests/test_dedup.py:12-182]()

---

## Gitignore-Aware Sync

The `sync` command (and `mempalace_sync` MCP tool) aligns the palace with the current state of the local filesystem. It is specifically designed to handle "stale" memories that should no longer be in the AI's context because the source files were deleted or added to `.gitignore` [mempalace/sync.py:1-12]().

### Sync Classification Logic
The `sync_palace` function iterates through drawers and classifies them into buckets using `_matcher_under_current_identity` and ancestor chain matchers [mempalace/sync.py:66-116]():
*   **`gitignored`**: The `source_file` exists but is now ignored by the project's `.gitignore` rules [mempalace/sync.py:39-39]().
*   **`missing`**: The `source_file` path in metadata no longer exists on disk [mempalace/sync.py:40-40]().
*   **`out_of_scope`**: The drawer belongs to a wing that doesn't match the current project directory being synced [mempalace/sync.py:43-43]().
*   **`no_source`**: Drawers created by `convo_miner` or manual MCP adds which lack a `source_file` (these are always kept) [mempalace/sync.py:42-42]().
*   **`registry` sentinels**: Convo miner sentinels (`_reg_*` or `room == "_registry"` without chunk index) are preserved to prevent re-mining unmodified transcripts [mempalace/sync.py:119-135]().

Sources: [mempalace/sync.py:36-135](), [tests/test_sync.py:128-169]()

---

## HNSW Index Repair & Payload Health

ChromaDB's HNSW (Hierarchical Navigable Small World) index can suffer from `link_lists.bin` bloat if IDs are repeatedly added, leading to multi-terabyte files, segfaults, or payload ratio anomalies [mempalace/repair.py:5-7](), [tests/test_hnsw_payload_health.py:36-46]().

### Operations and Functions
*   **`status`**: Compares SQLite row counts against HNSW element counts read from `index_metadata.pickle` to verify health without loading the index into memory [mempalace/repair.py:11-11](), [tests/test_hnsw_capacity.py:169-180]().
*   **`scan`**: Probes IDs in batches via `_paginate_ids` to locate corrupt or unfetchable entries across collections [mempalace/repair.py:12-12](), [tests/test_repair.py:94-180]().
*   **`prune`**: Surgically removes corrupt IDs using `col.delete()` [mempalace/repair.py:13-13]().
*   **`rebuild`**: Extracts drawers from SQLite via `extract_via_sqlite`, drops the vector collection, recreates it with proper HNSW settings, and upserts all records back [mempalace/repair.py:14-18](), [mempalace/repair.py:158-180]().
*   **`quarantine_stale_hnsw`**: Checks payload ratios via `_hnsw_link_to_data_ratio` against `_HNSW_LINK_TO_DATA_MAX_RATIO`, quarantining indexes with exploded link lists while safely preserving valid all-layer-0 empty link list configurations [tests/test_hnsw_payload_health.py:29-178]().

### Natural Language Space to Code Entity Space: HNSW Repair Pipeline

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["Bloated HNSW Index / Segfaults"] --> B["Detect Divergence / Blob Size"]
        B --> C["Surgical Prune or Full Rebuild"]
    end

    subgraph "Code_Entity_Space"
        D["_hnsw_element_count()"] --> E["quarantine_stale_hnsw()"]
        E --> F["extract_via_sqlite()"]
        F --> G["rebuild_from_sqlite()"]
    end

    B -.-> D
    C -.-> E
```
Sources: [mempalace/repair.py:1-180](), [tests/test_hnsw_payload_health.py:29-178]()

---

## Raw-SQL Migration Path & Version Compatibility

When ChromaDB version mismatches prevent the `PersistentClient` from opening a palace, `mempalace migrate` provides a recovery path by reading the SQLite file directly [mempalace/migrate.py:5-13]().

### SQLite Extraction and Rollback
*   **`detect_chromadb_version`**: Inspects collection table schemas (`schema_str` columns for 1.x or `embeddings_queue` tables for 0.6.x) to determine the creating version [mempalace/migrate.py:135-154]().
*   **`extract_drawers_from_sqlite`**: Queries `embeddings` and `embedding_metadata` tables directly, bypassing the ChromaDB API layer [mempalace/migrate.py:52-67]().
*   **`_restore_stale_palace`**: Implements robust rollback semantics. If a migration swap fails, it clears partial destination remnants before restoring the original backup from `stale_path` [mempalace/migrate.py:34-49](), [tests/test_migrate.py:62-114]().

Sources: [mempalace/migrate.py:34-154](), [tests/test_migrate.py:20-114]()

---

## Palace Export, Stored Text & Encoding Repair

The maintenance suite also covers text export, storage representation safety, and mojibake repair.

### Markdown Export (`mempalace/exporter.py`)
*   **Streaming**: Processes drawers in batches of 1000 to maintain bounded memory consumption [mempalace/exporter.py:10-11](), [mempalace/exporter.py:107-108]().
*   **Security Gates**: Employs `_reject_symlink` and `_safe_open_for_write` with `O_NOFOLLOW` support (on POSIX) to prevent symlink redirection attacks during export [mempalace/exporter.py:31-69]().

### Stored Text & Encoding (`mempalace/stored_text.py` & `mempalace/encoding_repair.py`)
*   **Reversible Escape**: `encode_record` and `decode_record` handle raw NUL bytes and lone surrogates using an escape prefix (`\x01mpesc:`) and a `_mempalace_escaped` flag to ensure compatibility across SQLite, PostgreSQL, and ChromaDB [mempalace/stored_text.py:1-33](), [mempalace/stored_text.py:102-177]().
*   **Mojibake Repair**: `repair_mojibake` corrects damaged UTF-8 sequences (e.g. `cafÃ©` → `café`) while preserving clean multilingual prose, uppercase leads, and ambiguous sequences [mempalace/encoding_repair.py:1-154]().

Sources: [mempalace/exporter.py:31-112](), [mempalace/stored_text.py:1-177](), [mempalace/encoding_repair.py:1-154]()

---

# Page: Knowledge Graph

# Knowledge Graph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mempalace/cli/cmd_audit.py](mempalace/cli/cmd_audit.py)
- [mempalace/cli/cmd_kg.py](mempalace/cli/cmd_kg.py)
- [mempalace/knowledge_graph.py](mempalace/knowledge_graph.py)
- [mempalace/revisions.py](mempalace/revisions.py)
- [tests/test_kg_import.py](tests/test_kg_import.py)
- [tests/test_kg_normalize.py](tests/test_kg_normalize.py)
- [tests/test_knowledge_graph.py](tests/test_knowledge_graph.py)
- [tests/test_knowledge_graph_extra.py](tests/test_knowledge_graph_extra.py)
- [tests/test_revision_write_failures.py](tests/test_revision_write_failures.py)

</details>



The MemPalace Knowledge Graph (KG) is a temporal entity-relationship store implemented in SQLite [mempalace/knowledge_graph.py:2-15](). It provides a structured relational layer that complements the semantic vector store (ChromaDB). While the vector store excels at similarity search and fuzzy retrieval, the KG tracks precise entities, typed relationships, and exact temporal validity windows [mempalace/knowledge_graph.py:5-9]().

### Core Concepts

*   **Entities**: Nodes representing people, projects, tools, or concepts. Each entity is normalized to ensure consistent keys while preserving display names and metadata [tests/test_knowledge_graph.py:16-50]().
*   **Triples**: Directed edges structured as `Subject -> Predicate -> Object` (e.g., `Max -> does -> swimming`) [mempalace/knowledge_graph.py:21-24]().
*   **Temporal Validity**: Triples support `valid_from` and `valid_to` bounds, enabling point-in-time historical queries via the `as_of` parameter [mempalace/knowledge_graph.py:8-9](), [mempalace/knowledge_graph.py:25-30]().
*   **Source Linking**: Triples record provenance references (`source_file`, `source_drawer_id`, `source_closet`) linking facts back to verbatim memory chunks [tests/test_kg_normalize.py:101-120]().

### System Architecture & Data Flow

The Knowledge Graph runs on a local SQLite database utilizing Write-Ahead Logging (WAL) for concurrency [mempalace/knowledge_graph.py:11-15](). The architecture bridges natural language extractions into relational rows.

**Entity and Triple Resolution Flow**

This diagram maps how natural language inputs are processed through the codebase into the `KnowledgeGraph` storage layer.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A[""Alice""]
        B[""works at""]
        C[""Acme Corp""]
    end

    subgraph "Code Entity Space (mempalace/knowledge_graph.py)"
        KG[""KnowledgeGraph Class""]
        AT[""add_triple() method""]
    end

    subgraph "SQLite Storage (knowledge_graph.sqlite3)"
        T_ENT[""Table: entities""]
        T_TRIP[""Table: triples""]
    end

    A --> AT
    C --> AT
    B --> AT
    
    AT -->|"INSERT OR REPLACE"| T_ENT
    AT -->|"INSERT (with t_... ID)"| T_TRIP
```
Sources: [mempalace/knowledge_graph.py:20-36](), [tests/test_knowledge_graph.py:100-110]()

### Comparison with Vector Store

The KG and Vector Store work in tandem to support comprehensive memory retrieval.

| Feature | Vector Store (ChromaDB) | Knowledge Graph (SQLite) |
| :--- | :--- | :--- |
| **Data Type** | Unstructured text chunks (Drawers) | Structured Triples (S-P-O) |
| **Search Method** | Semantic similarity (Cosine) | Relational joins & Time filtering |
| **Temporal Logic** | Implicit (metadata timestamps) | Explicit (`valid_from` / `valid_to`) |
| **Best For** | "Find conversations about X" | "Who is the lead on project Y?" |

Sources: [mempalace/knowledge_graph.py:5-15]()

### Ingestion, Revisions & Coordination Bridge

During ingestion, source adapters populate both the vector store and the knowledge graph. When drawers are updated, prior versions are safely preserved via append-only drawer revisions (`drawer_revisions.jsonl`) managed in `mempalace/revisions.py` [mempalace/revisions.py:1-7]().

**Ingestion & Knowledge Graph Bridge**

```mermaid
graph LR
    subgraph "Ingestion & Code Space"
        SA[""SourceAdapter / CLI""]
        REV[""append_drawer_revision()""]
    end

    subgraph "Persistence Layer"
        DB_VEC[("ChromaDB / Vector Store")]
        DB_KG[("knowledge_graph.sqlite3")]
        DB_REV[("drawer_revisions.jsonl")]
    end

    SA -->|"upsert_drawer()"| DB_VEC
    SA -->|"add_triple()"| DB_KG
    SA -->|"supersede / update"| REV
    REV --> DB_REV
    
    DB_KG -.->|"provenance links"| DB_VEC
```
Sources: [mempalace/revisions.py:1-35](), [mempalace/cli/cmd_kg.py:5-25]()

### Child Pages

For detailed implementation and query mechanics, refer to the following sub-pages:

*   **[Schema & Data Model](#4.1)** — SQLite schema (`entities`, `triples`, attributes), index design, temporal validity fields, confidence scores, and canonicalization (`kg_normalize`).
*   **[KnowledgeGraph API & Temporal Queries](#4.2)** — The `KnowledgeGraph` class methods (`add_triple`, `query_entity` with `as_of`, `invalidate`, timeline, stats), revisions, and contradiction detection.
*   **[Palace Graph: Hallways & Tunnels](#4.3)** — `palace_graph.py` and `hallways.py`: graph construction from drawer metadata, BFS traversal, explicit/topic/entity tunnels, and L7 dynamics.

Sources: [mempalace/knowledge_graph.py:1-45](), [mempalace/revisions.py:1-35](), [mempalace/cli/cmd_kg.py:1-35]()

---

# Page: Schema & Data Model

# Schema & Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [MISSION.md](MISSION.md)
- [docs/schema.sql](docs/schema.sql)
- [mempalace/cli/cmd_audit.py](mempalace/cli/cmd_audit.py)
- [mempalace/cli/cmd_kg.py](mempalace/cli/cmd_kg.py)
- [mempalace/knowledge_graph.py](mempalace/knowledge_graph.py)
- [mempalace/revisions.py](mempalace/revisions.py)
- [tests/test_cli_source_adapters.py](tests/test_cli_source_adapters.py)
- [tests/test_kg_import.py](tests/test_kg_import.py)
- [tests/test_kg_normalize.py](tests/test_kg_normalize.py)
- [tests/test_knowledge_graph.py](tests/test_knowledge_graph.py)
- [tests/test_knowledge_graph_extra.py](tests/test_knowledge_graph_extra.py)
- [tests/test_revision_write_failures.py](tests/test_revision_write_failures.py)

</details>



This page details the SQLite-based temporal knowledge graph schema, index design, temporal validity mechanisms, confidence scoring, provenance tracking, and canonicalization routines used in MemPalace.

Sources: [mempalace/knowledge_graph.py:1-36](), [docs/schema.sql:1-36]()

## Database Overview & Schema Initialization

MemPalace maintains its temporal entity-relationship graph in a local SQLite database, defaulting to `~/.mempalace/knowledge_graph.sqlite3` [mempalace/knowledge_graph.py:48-52](). It uses Write-Ahead Logging (WAL) mode for concurrent read/write safety across processes. The canonical schema is defined in `docs/schema.sql` and initialized automatically by `KnowledgeGraph._init_db()`.

**Diagram: Natural Language to Knowledge Graph Code Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A[""User Statement or Transcript""]
    end

    subgraph "CodeEntitySpace (mempalace/knowledge_graph.py)"
        B["KnowledgeGraph.add_entity()"]
        C["KnowledgeGraph.add_triple()"]
        D["KnowledgeGraph.invalidate()"]
    end

    subgraph "StorageSpace (SQLite DB)"
        E[("Table: entities")]
        F[("Table: triples")]
    end

    A -->|"Extract entities & facts"| C
    C --> B
    C --> F
    B --> E
    D -->|"Close valid_to"| F
```
Sources: [mempalace/knowledge_graph.py:210-310](), [docs/schema.sql:1-36]()

---

## Entities, Triples & Attributes

The schema centers on two core tables: `entities` and `triples`.

### 1. Entities Table
Stores unique entity nodes. Identifiers are normalized (e.g., lowercasing, punctuation handling) to enforce canonical references [tests/test_knowledge_graph.py:18-50]().

- `id` (TEXT, PK): Normalized primary identifier.
- `name` (TEXT): Display name.
- `type` (TEXT): Entity category (e.g., 'person', 'project').
- `properties` (TEXT): JSON-serialized key-value attributes.
- `created_at` (TEXT): ISO-8601 creation timestamp.

Sources: [mempalace/knowledge_graph.py:155-165](), [tests/test_knowledge_graph.py:18-42]()

### 2. Triples Table
Represents directed relationships between subjects and objects with complete provenance and validity bounds.

- `id` (TEXT, PK): Deterministic triple ID (`make_triple_id`).
- `subject` (TEXT, FK): Source entity ID.
- `predicate` (TEXT): Relationship type.
- `object` (TEXT): Target entity ID or literal.
- `valid_from` (TEXT): Temporal validity start.
- `valid_to` (TEXT): Temporal validity end (NULL if current).
- `confidence` (REAL): Extraction confidence score (0.0 to 1.0).
- `source_closet` (TEXT): Reference back to the originating memory closet.
- `source_file` (TEXT): Origin file path or URI.
- `source_drawer_id` (TEXT): Verbatim drawer reference.
- `adapter_name` (TEXT): Ingestion source adapter identifier.

Sources: [mempalace/knowledge_graph.py:163-200](), [mempalace/ids.py:1-20]()

**Diagram: Schema Relationship Model**
```mermaid
erDiagram
    ENTITIES {
        TEXT id PK "Normalized identifier"
        TEXT name "Display name"
        TEXT type "Entity category"
        TEXT properties "JSON attributes"
        TEXT created_at "Timestamp"
    }

    TRIPLES {
        TEXT id PK "Deterministic triple hash"
        TEXT subject FK "References entities(id)"
        TEXT predicate "Edge relationship"
        TEXT object "Target entity or value"
        TEXT valid_from "Validity start ISO-8601"
        TEXT valid_to "Validity end ISO-8601"
        REAL confidence "Extraction score"
        TEXT source_closet "Closet reference"
        TEXT source_file "Source URI"
        TEXT source_drawer_id "Drawer ID"
        TEXT adapter_name "Adapter identifier"
    }

    ENTITIES ||--o{ TRIPLES : "subject / object"
```
Sources: [mempalace/knowledge_graph.py:155-200](), [docs/schema.sql:1-36]()

---

## Temporal Validity & Versioning

Facts are treated as temporal intervals (`valid_from` to `valid_to`). A fact is active when `valid_to` is NULL or encompasses the query's `as_of` timestamp [mempalace/knowledge_graph.py:106-135](). Date strings are normalized via `sanitize_iso_temporal()` [mempalace/config.py:123-158](). When facts are updated or corrected, `invalidate()` closes the interval rather than deleting history [mempalace/knowledge_graph.py:342-358]().

Sources: [mempalace/knowledge_graph.py:106-135](), [mempalace/knowledge_graph.py:342-358](), [mempalace/config.py:123-158]()

---

## Source Provenance, Confidence & Closet References

Every triple retains full traceability to its origin:
- `source_closet`: Links facts to specific Wing/Room/Drawer index structures.
- `source_file` and `source_drawer_id`: Points directly to the verbatim storage chunk.
- `confidence`: Supports weighting confidence of fact extraction.

Sources: [mempalace/knowledge_graph.py:165-200](), [tests/test_kg_normalize.py:101-121]()

---

## Indexing Strategy

To keep queries fast, SQLite indexes are built on key relational and temporal columns:
1. `idx_triples_subject`: Optimizes outgoing entity lookups [mempalace/knowledge_graph.py:180-185]().
2. `idx_triples_object`: Optimizes incoming entity lookups [mempalace/knowledge_graph.py:180-185]().
3. `idx_triples_predicate`: Optimizes relationship filtering [mempalace/knowledge_graph.py:180-185]().
4. `idx_triples_valid`: Optimizes temporal window queries [mempalace/knowledge_graph.py:180-185]().

Sources: [mempalace/knowledge_graph.py:180-185]()

---

## Canonicalization & Predicate Normalization

MemPalace provides a canonicalization pipeline (`mempalace/kg_normalize.py` invoked via `mempalace kg normalize`) to map off-vocabulary predicates into a closed vocabulary using LLM assistance while preserving historical facts [mempalace/cli/cmd_kg.py:5-78](). The `rewrite()` method supersedes old predicates within a single transaction while retaining confidence scores and provenance pointers [tests/test_kg_normalize.py:60-121]().

Sources: [mempalace/cli/cmd_kg.py:5-78](), [tests/test_kg_normalize.py:60-121](), [mempalace/kg_normalize.py:1-100]()

---

# Page: KnowledgeGraph API & Temporal Queries

# KnowledgeGraph API & Temporal Queries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mempalace/cli/cmd_audit.py](mempalace/cli/cmd_audit.py)
- [mempalace/cli/cmd_kg.py](mempalace/cli/cmd_kg.py)
- [mempalace/fact_checker.py](mempalace/fact_checker.py)
- [mempalace/knowledge_graph.py](mempalace/knowledge_graph.py)
- [mempalace/revisions.py](mempalace/revisions.py)
- [tests/mcp/test_protocol.py](tests/mcp/test_protocol.py)
- [tests/test_fact_checker.py](tests/test_fact_checker.py)
- [tests/test_kg_import.py](tests/test_kg_import.py)
- [tests/test_kg_normalize.py](tests/test_kg_normalize.py)
- [tests/test_kg_path.py](tests/test_kg_path.py)
- [tests/test_knowledge_graph.py](tests/test_knowledge_graph.py)
- [tests/test_knowledge_graph_extra.py](tests/test_knowledge_graph_extra.py)
- [tests/test_revision_write_failures.py](tests/test_revision_write_failures.py)

</details>



The KnowledgeGraph API and temporal query subsystem provide a local, SQLite-backed entity-relationship graph that tracks facts alongside their temporal validity windows `[mempalace/knowledge_graph.py:5-15]()`. This page details the `KnowledgeGraph` class interface, point-in-time querying mechanics, the drawer revisions log `[mempalace/revisions.py:1-7]()`, and the offline contradiction and stale-fact detector `[mempalace/fact_checker.py:2-17]()`.

---

## Core Data Model & Implementation

The knowledge graph is stored in a local SQLite database with Write-Ahead Logging (WAL) enabled `[mempalace/knowledge_graph.py:11-15]()`. It centers around two primary tables: `entities` and `triples` `[tests/test_knowledge_graph.py:37-64]()`.

*   **Entities**: Nodes representing people, projects, tools, or concepts, identified by a normalized primary key `id` `[mempalace/knowledge_graph.py:5-7]()`.
*   **Triples**: Directed edges representing relationships (`subject -> predicate -> object`), tagged with temporal validity and provenance metadata `[mempalace/knowledge_graph.py:7-10]()`.

**Entity and Triple Schema**
```mermaid
erDiagram
    "entities" ||--o{ "triples" : "subject"
    "entities" ||--o{ "triples" : "object"
    "entities" {
        string id PK "Normalized entity ID"
        string name "Display name"
        string type "Entity category"
        string properties "JSON metadata"
        string created_at "Timestamp"
    }
    "triples" {
        string id PK "Deterministic hash ID"
        string subject FK "Subject entity ID"
        string predicate "Relationship type"
        string object FK "Object entity ID"
        string valid_from "ISO-8601 start bound"
        string valid_to "ISO-8601 end bound (NULL if current)"
        float confidence "Confidence score"
        string source_closet "Verbatim memory reference"
        string source_drawer_id "Source drawer ID"
        string adapter_name "Origin adapter"
    }
```
Sources: [mempalace/knowledge_graph.py:5-10](), [tests/test_knowledge_graph.py:37-64]()

---

## The KnowledgeGraph API & Lifecycle Management

The `KnowledgeGraph` class in `[mempalace/knowledge_graph.py]()` exposes methods for graph construction, point-in-time traversal, and graph maintenance.

### Key Class Methods
*   `add_entity(name, entity_type, properties)`: Upserts entity nodes and merges property dictionaries `[tests/test_knowledge_graph.py:17-41]()`.
*   `add_triple(subject, predicate, object, ...)`: Inserts a directed edge, auto-creating missing entity nodes and generating a deterministic identifier via `make_triple_id` `[tests/test_knowledge_graph.py:100-114]()`. It rejects inverted validity intervals (`valid_to` before `valid_from`) `[tests/test_knowledge_graph.py:121-132]()`.
*   `query_entity(name, as_of, direction)`: Retrieves relationships for an entity (`outgoing`, `incoming`, or `both`) filtered optionally by an `as_of` temporal constraint `[tests/test_knowledge_graph.py:155-167]()`.
*   `invalidate(subject, predicate, object, ended)`: Closes an active relationship by setting its `valid_to` boundary `[tests/test_knowledge_graph.py:115-119]()`.
*   `timeline(entity_name, limit)`: Returns a chronological sequence of triples involving an entity `[mempalace/knowledge_graph.py:472-505]()`.
*   `stats()`: Reports total entity counts, active current facts, and historical expired facts `[mempalace/knowledge_graph.py:519-537]`.
*   `import_graph_rows(source_path, target_path, apply)`: Safely imports external or legacy graph files into a target palace graph with conflict detection and preview simulations `[mempalace/knowledge_graph.py:94-106]()`.

**Data Flow: Fact Insertion and Temporal Query**
```mermaid
sequenceDiagram
    participant Code as "Client Code / MCP Tool"
    participant KG as "KnowledgeGraph [mempalace/knowledge_graph.py]"
    participant DB as "SQLite DB [knowledge_graph.sqlite3]"

    Code->>KG: add_triple("Max", "does", "swimming", valid_from="2025-01-01")
    KG->>DB: INSERT OR IGNORE entities / INSERT INTO triples
    DB-->>KG: Commit success
    KG-->>Code: Return deterministic triple_id

    Code->>KG: query_entity("Max", as_of="2026-01-15")
    KG->>DB: SELECT * FROM triples WHERE subject='max' AND valid_from <= :as_of AND (valid_to > :as_of OR valid_to IS NULL)
    DB-->>KG: Matching rows
    KG-->>Code: List[Dict] (active temporal snapshot)
```
Sources: [mempalace/knowledge_graph.py:21-35](), [mempalace/knowledge_graph.py:94-110]()

---

## Drawer Revisions Module (`revisions.py`)

The revisions module (`[mempalace/revisions.py]()`) manages an append-only log (`drawer_revisions.jsonl`) that preserves verbatim drawer text immediately before an update or overwrite operation `[mempalace/revisions.py:1-6]`.

*   `append_drawer_revision(palace_path, drawer_id, content, metadata)`: Writes prior drawer contents to disk atomically under a cross-process lock `[mempalace/revisions.py:28-53]()`. It handles truncated or torn lines from abrupt crashes via `_ends_mid_line` checks `[mempalace/revisions.py:54-55]()`.
*   `load_drawer_revisions(palace_path, drawer_id)`: Loads stored historical revisions chronologically, skipping corrupted records `[mempalace/revisions.py:91-108]()`.
*   `purge_drawer_revisions(palace_path, drawer_ids, source_file)`: Rewrites the revisions log via `atomic_write_bytes` to drop pruned drawer entries `[mempalace/revisions.py:111-160]()`.

Sources: [mempalace/revisions.py:1-160]()

---

## Fact Checking & Contradiction Detection (`fact_checker.py`)

The `fact_checker` module (`[mempalace/fact_checker.py]()`) cross-references natural language text or AI responses against registered entities and knowledge graph triples without network calls `[mempalace/fact_checker.py:2-17]()`.

### Detection Categories
1.  **similar_name**: Flags names in text that are within an edit distance of $\le 2$ from another registered entity name not explicitly mentioned, preventing mix-ups or typos `[mempalace/fact_checker.py:97-149]()`.
2.  **relationship_mismatch**: Extracts surface claims using regular expressions (`_RELATIONSHIP_PATTERNS`) and flags assertions that conflict with current KG relationship records `[mempalace/fact_checker.py:47-52]()`, `[mempalace/fact_checker.py:182-224]()`.
3.  **stale_fact**: Detects assertions matching triples whose `valid_to` interval falls in the past `[mempalace/fact_checker.py:226-248]()`.

**Fact Checker Verification Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Text Input ('Bob is Alice's brother')"]
    end

    subgraph "Code Entity Space"
        FC["check_text() [mempalace/fact_checker.py]"]
        Ext["_extract_claims()"]
        Reg["_check_entity_confusion()"]
        KG["KnowledgeGraph.query_entity()"]
    end

    Input --> FC
    FC --> Ext
    FC --> Reg
    Ext -->|Extracted Claim Triple| KG
    KG -->|Current/Expired Facts| FC
    FC -->|Issue List| Report["Contradiction Report"]
```
Sources: [mempalace/fact_checker.py:55-79](), [mempalace/fact_checker.py:97-179]()

---

## Temporal Query Logic

Temporal filtering relies on SQLite string comparisons, normalizing date formats to ensure accurate interval evaluation `[mempalace/knowledge_graph.py:84-135]()`.

| Bound Type | SQL Expression | Evaluated Condition |
| :--- | :--- | :--- |
| **Start Filter** | `valid_from <= :as_of` | Fact must have become active on or before the target date. |
| **End Filter** | `valid_to > :as_of OR valid_to IS NULL` | Fact must not have expired before the target date. |
| **Normalization** | `column || 'T00:00:00Z'` | Casts date-only strings (`YYYY-MM-DD`) for lexicographic safety. |

Sources: [mempalace/knowledge_graph.py:106-135](), [tests/test_knowledge_graph.py:179-191]()

---

# Page: Palace Graph: Hallways & Tunnels

# Palace Graph: Hallways & Tunnels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mempalace/dynamics.py](mempalace/dynamics.py)
- [mempalace/entity_registry.py](mempalace/entity_registry.py)
- [mempalace/general_extractor.py](mempalace/general_extractor.py)
- [mempalace/hallways.py](mempalace/hallways.py)
- [mempalace/palace_graph.py](mempalace/palace_graph.py)
- [mempalace/spellcheck.py](mempalace/spellcheck.py)
- [tests/test_dynamics.py](tests/test_dynamics.py)
- [tests/test_entity_registry.py](tests/test_entity_registry.py)
- [tests/test_general_extractor.py](tests/test_general_extractor.py)
- [tests/test_hallways.py](tests/test_hallways.py)
- [tests/test_hallways_pagination.py](tests/test_hallways_pagination.py)
- [tests/test_hallways_palace_scoped.py](tests/test_hallways_palace_scoped.py)
- [tests/test_hallways_store.py](tests/test_hallways_store.py)
- [tests/test_mcp_hallways_paging.py](tests/test_mcp_hallways_paging.py)
- [tests/test_palace_graph.py](tests/test_palace_graph.py)
- [tests/test_palace_graph_tunnels.py](tests/test_palace_graph_tunnels.py)
- [tests/test_spellcheck.py](tests/test_spellcheck.py)

</details>



The Palace Graph subsystem provides a navigable, in-memory and SQLite-backed graph structure built directly from drawer metadata without requiring an external graph database engine [mempalace/palace_graph.py:1-16](). It connects ideas across the palace hierarchy using two primary constructs: **tunnels** (cross-wing room connections) [mempalace/palace_graph.py:5-8]() and **hallways** (within-wing entity-to-entity co-occurrence connectors) [mempalace/hallways.py:1-12](). Additionally, it implements L7 cognitive dynamics (Hebbian potentiation, spacing effects, and exponential decay) to simulate human memory salience [mempalace/dynamics.py:1-35]().

---

## 1. Graph Architecture & Conceptual Metaphor

The graph abstracts the physical storage hierarchy into a graph topology where nodes represent rooms (named ideas) and edges represent categorical bridges or co-occurrences [mempalace/palace_graph.py:5-8](). 

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserQuery"] --> B["RoomIdea"]
        B --> C["CrossWingConnection"]
    end

    subgraph "CodeEntitySpace"
        D["palace_graph.py:build_graph"] --> E["palace_graph.py:traverse"]
        E --> F["hallways.py:compute_hallways_for_wing"]
        F --> G["dynamics.py:potentiate"]
    end

    C -.->|MaterializedBy| D
    B -.->|RepresentedAsNode| E
```
*Diagram 1: Bridging Natural Language Space concepts to `palace_graph.py` and `hallways.py` execution modules.*

Sources: `mempalace/palace_graph.py:1-16`, `mempalace/hallways.py:1-18`, `mempalace/dynamics.py:1-35`

---

## 2. Graph Construction & SQLite Persistence

### Palace Graph (`palace_graph.py`)
Graph construction aggregates drawer metadata to map rooms, wings, and dates. To avoid repeated high-cost scans over vector indexes, `build_graph()` utilizes a module-level cache guarded by a thread lock with a 60-second Time-To-Live (TTL) (`_GRAPH_CACHE_TTL`) [mempalace/palace_graph.py:66-73]().

Writes to the palace trigger cache invalidation via `invalidate_graph_cache()` [mempalace/palace_graph.py:179-184](). For SQLite-backed palettes, `sqlite_grouped_counts_reader()` bypasses HNSW index traversal entirely by querying pre-aggregated grouped counts directly from the underlying database [mempalace/palace_graph.py:75-110]().

### Hallways Store (`hallways.sqlite3`)
Within-wing entity-to-entity relationships are stored in `hallways.sqlite3`, a dedicated SQLite database located adjacent to the palace [mempalace/hallways.py:28-34](). This architecture replaced the legacy `hallways.json` file to ensure records survive palace re-indexing and handle concurrent access securely [mempalace/hallways.py:28-34]().

The store uses an idempotent upsert pattern based on a cryptographic BLAKE2b signature of derived record properties:

```sql
CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS hallways (
    id TEXT PRIMARY KEY,
    wing TEXT,
    entity_a TEXT,
    entity_b TEXT,
    co_occurrence_count,
    signature TEXT NOT NULL,
    record TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_hallways_wing ON hallways(wing);
```
[mempalace/hallways.py:89-101]()

Sources: `mempalace/palace_graph.py:66-184`, `mempalace/hallways.py:28-116`

---

## 3. Traversal & Tunnel Mechanics

The subsystem supports three types of tunnels:
1. **Explicit Tunnels**: Hand-curated or agent-created links between specific rooms across wings, stored in `tunnels.json` with strict POSIX permissions (`0600` for files, `0700` for parent directories) [tests/test_palace_graph_tunnels.py:36-85]().
2. **Topic Tunnels**: Automatically derived bridges created when distinct wings share common room names or categorical tags.
3. **Entity Tunnels**: Bridges formed when distinct entities co-occur across drawer boundaries within a wing [mempalace/hallways.py:1-18]().

```mermaid
graph TD
    subgraph "NavigationPathways"
        H["hallways.sqlite3"] -->|WithinWing| I["compute_hallways_for_wing"]
        J["tunnels.json"] -->|CrossWing| K["create_tunnel"]
        K --> L["follow_tunnels"]
        L --> M["palace_graph.py:traverse"]
    end
```
*Diagram 2: Traversal paths from local entity hallways to cross-wing graph traversal.*

Traversal is executed via Breadth-First Search (BFS) starting from a root room identifier, collecting adjacent edges, previewing drawer content via collection fetches (`col.get`), and returning directional metadata (`incoming` vs `outgoing`) [tests/test_palace_graph_tunnels.py:141-170]().

Sources: `mempalace/palace_graph.py:180-184`, `mempalace/hallways.py:1-35`, `tests/test_palace_graph_tunnels.py:36-170`

---

## 4. Canonical Entity Spellings & Normalization

Entity resolution bridges raw text strings to canonical entities via `EntityRegistry` and normalization routines [mempalace/entity_registry.py:1-16](). Wing name lookups employ `_normalize_wing()` to replace hyphens and spaces with underscores, ensuring consistency between runtime queries and stored metadata [mempalace/palace_graph.py:46-64]().

To prevent common English words (e.g., *ever*, *will*, *may*, *grace*) from polluting entity graphs, `EntityRegistry` flags ambiguous tokens using `COMMON_ENGLISH_WORDS` and evaluates contextual patterns (`PERSON_CONTEXT_PATTERNS` vs `CONCEPT_CONTEXT_PATTERNS`) [mempalace/entity_registry.py:35-130]().

Sources: `mempalace/palace_graph.py:46-64`, `mempalace/entity_registry.py:35-160`

---

## 5. L7 Dynamics: Strength, Stability, and Decay

Connection weights in both hallways and tunnels evolve over time according to cognitive psychology models implemented in `mempalace/dynamics.py` [mempalace/dynamics.py:1-35]().

| Parameter / Function | Mathematical / Algorithmic Rule | Source Reference |
| :--- | :--- | :--- |
| `STRENGTH_FLOOR` | Lower bound fixed at `0.05`; connections dim but remain queryable. | [mempalace/dynamics.py:50-53]() |
| `MAX_STRENGTH` | Upper bound fixed at `5.0`; prevents frequent connections from dominating ranking. | [mempalace/dynamics.py:55-58]() |
| `potentiate()` | Increments strength by `0.05` per co-access event, capped at `MAX_STRENGTH`. | [mempalace/dynamics.py:68-71, 119-154]() |
| Spacing Effect | Increases `stability` by `0.1` only if the gap between activations $\ge 1.0$ hour (`SPACED_INTERVAL_HOURS`). | [mempalace/dynamics.py:72-80, 155-159]() |

```python
# Conceptual flow of Hebbian potentiation with Cepeda spacing effect
def potentiate(connection, *, increment=0.05, now=None):
    initialize_dynamics_fields(connection, now=now)
    # ... calculates hours_since last activation ...
    connection["strength"] = min(MAX_STRENGTH, current_strength + increment)
    if hours_since >= SPACED_INTERVAL_HOURS:
        connection["stability"] += STABILITY_INCREMENT
    return connection
```
[mempalace/dynamics.py:88-160]()

Sources: `mempalace/dynamics.py:1-160`

---

# Page: AAAK Dialect & Compression

# AAAK Dialect & Compression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mempalace/dialect.py](mempalace/dialect.py)
- [mempalace/i18n/be.json](mempalace/i18n/be.json)
- [mempalace/i18n/id.json](mempalace/i18n/id.json)
- [mempalace/i18n/it.json](mempalace/i18n/it.json)
- [tests/benchmarks/benchmark_dialect.py](tests/benchmarks/benchmark_dialect.py)
- [tests/test_encoding_hardening.py](tests/test_encoding_hardening.py)
- [tests/test_i18n.py](tests/test_i18n.py)

</details>



The **AAAK (Abbreviation/Acronym/Asynchronous/K-structure)** dialect is a structured, lossy symbolic summary format designed to pack high-density information into a compact, human-readable representation [mempalace/dialect.py:3-8](). While MemPalace defaults to **raw verbatim storage** to achieve its high recall benchmarks, AAAK serves as an optional compression layer (the "Closet" layer) that trades full fidelity for token efficiency [mempalace/dialect.py:12-15]().

AAAK is specifically designed for **repeated entities at scale** and is natively readable by any Large Language Model (LLM) without a dedicated decoder [mempalace/dialect.py:8-10]().

### Core Concepts & Role in L1

In the MemPalace architecture, AAAK occupies the **L1 (Closet)** memory layer. While the **L0 (Drawer)** layer stores raw text, the AAAK dialect extracts the "soul" of a memory—its participants, emotional weight, technical decisions, and core topics—into a structured string [mempalace/dialect.py:20-25]().

*   **Lossy by Design**: AAAK cannot be used to reconstruct original text. It is a structured summary layer that points to the original verbatim content (drawers) [mempalace/dialect.py:12-14]().
*   **Token Density**: It uses 3-character entity codes (e.g., `ALC` for Alice) and universal emotion codes (e.g., `vul` for vulnerability) to reduce the footprint of recurring context [mempalace/dialect.py:26-33](), [mempalace/dialect.py:53-94]().
*   **Heuristic Extraction**: The system uses keyword signals to detect technical architecture details, explicit decisions, and emotional turning points [mempalace/dialect.py:97-158]().
*   **Onboarding Integration**: The system seeds these entity codes during the initial `mempalace init` flow, creating a bootstrap for the dialect before mining begins [mempalace/onboarding.py:145-192](), [tests/test_onboarding.py:142-198]().

Sources: [mempalace/dialect.py:1-42](), [mempalace/onboarding.py:145-192]()

### From Natural Language to AAAK Symbols

The following diagram illustrates how raw conversation or code comments are transformed into the AAAK symbolic format by the `Dialect` class.

**Diagram: Natural Language to AAAK Transformation**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'We decided to use GraphQL instead of REST for the API layer.'"]
        B["'Alice felt really excited about the breakthrough.'"]
    end

    subgraph "Code Entity Space: Dialect Class"
        D["Dialect._detect_entities_in_text()"]
        E["Dialect._detect_emotions()"]
        F["Dialect._extract_topics()"]
        G["Dialect._extract_key_sentence()"]
    end

    subgraph "AAAK Symbolic Space"
        H["ZID:ALC|graphql_api|'chose GraphQL over REST'|0.9|excite|DECISION,TECHNICAL"]
    end

    A --> F
    A --> G
    B --> D
    B --> E
    D --> H
    E --> H
    F --> H
    G --> H
```
Sources: [mempalace/dialect.py:300-311](), [tests/test_dialect.py:12-105]()

### Format Components & Child Pages

The AAAK format consists of four primary structural elements defined in the `Dialect` class [mempalace/dialect.py:20-25]():

| Component | Format String | Purpose |
| :--- | :--- | :--- |
| **Header** | `FILE_NUM|PRIMARY_ENTITY|DATE|TITLE` | Global context for a collection of memories [mempalace/dialect.py:21](). |
| **Zettel** | `ZID:ENTITIES|topic_keywords|"key_quote"|WEIGHT|EMOTIONS|FLAGS` | The atomic unit of memory (the "note") [mempalace/dialect.py:22](). |
| **Tunnel** | `T:ZID<->ZID|label` | Cross-wing connections or asynchronous links [mempalace/dialect.py:23](). |
| **Arc** | `ARC:emotion->emotion->emotion` | The emotional trajectory or "story arc" of a session [mempalace/dialect.py:24](). |

*   For the complete header structure, Zettel encoding rules, and flag definitions, see **[AAAK Format Specification](#5.1)**.
*   For method signatures, compression pipelines, and multilingual i18n support, see **[Dialect Class API & Compression Pipeline](#5.2)**.

Sources: [mempalace/dialect.py:20-42](), [tests/test_i18n.py:1-46]()

### The Compression Pipeline

Compression is handled by the `Dialect` class in `mempalace/dialect.py`. The pipeline bridges natural text input to structured symbol outputs through discrete analytical phases.

**Diagram: Dialect Compression Pipeline**
```mermaid
graph LR
    Input["Raw Text Input"] --> Detect["Dialect._detect_entities_in_text()"]
    Detect --> Emote["Dialect._detect_emotions()"]
    Emote --> Topics["Dialect._extract_topics()"]
    Topics --> KeySent["Dialect._extract_key_sentence()"]
    KeySent --> Encode["Dialect.encode_zettel()"]
    Encode --> Output["AAAK Symbolic Output"]

    subgraph "Code Entity Space: mempalace/dialect.py"
        Detect
        Emote
        Topics
        KeySent
        Encode
    end
```
Sources: [mempalace/dialect.py:40-158](), [tests/test_dialect.py:133-161]()

1.  **Entity Detection**: Maps names to 3-letter codes using the provided entity dictionary or auto-generation [mempalace/dialect.py:40-56]().
2.  **Emotion & Flag Scoring**: Uses `_EMOTION_SIGNALS` and `_FLAG_SIGNALS` to tag the entry with metadata like `DECISION`, `PIVOT`, or `TECHNICAL` [mempalace/dialect.py:97-158]().
3.  **Topic Extraction**: Strips `_STOP_WORDS` and boosts technical terms to find the most relevant keywords [mempalace/dialect.py:161-297]().
4.  **Key Sentence Truncation**: Selects and truncates the most representative sentence to maintain compact size [tests/test_dialect.py:89-105]().

Sources: [mempalace/dialect.py:40-297](), [tests/test_dialect.py:89-131]()

### Performance & Trade-offs

*   **Size Reduction**: The `compression_stats()` method tracks the `size_ratio` between original text and the AAAK summary [tests/test_dialect.py:107-131]().
*   **Lossy Retrieval**: AAAK is intended for long-term archival where token costs for massive context windows become prohibitive. It acts as a structured "map" to the raw "territory" stored in drawers [mempalace/dialect.py:12-15]().
*   **LLM Native**: Because it uses pipe-separated values and clear headers, LLMs can parse and generate this format without custom code, making it ideal for LLM-enhanced workflows [mempalace/dialect.py:8-10]().
*   **Encoding Hardening**: The dialect system is hardened against non-UTF-8 locales, ensuring that symbolic summaries containing non-ASCII characters (e.g., umlauts or CJK) round-trip correctly even on systems with legacy default encodings [tests/test_encoding_hardening.py:1-17]().

Sources: [mempalace/dialect.py:1-42](), [tests/test_dialect.py:107-131](), [tests/test_encoding_hardening.py:55-83]()

---

# Page: AAAK Format Specification

# AAAK Format Specification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/CLOSETS.md](docs/CLOSETS.md)
- [mempalace/dialect.py](mempalace/dialect.py)
- [mempalace/i18n/be.json](mempalace/i18n/be.json)
- [mempalace/i18n/id.json](mempalace/i18n/id.json)
- [mempalace/i18n/it.json](mempalace/i18n/it.json)
- [mempalace/search_util.py](mempalace/search_util.py)
- [mempalace/searcher/__init__.py](mempalace/searcher/__init__.py)
- [mempalace/searcher/cli_search.py](mempalace/searcher/cli_search.py)
- [mempalace/searcher/filters.py](mempalace/searcher/filters.py)
- [mempalace/searcher/query.py](mempalace/searcher/query.py)
- [mempalace/searcher/ranking.py](mempalace/searcher/ranking.py)
- [mempalace/searcher/sqlite_bm25.py](mempalace/searcher/sqlite_bm25.py)
- [tests/benchmarks/benchmark_dialect.py](tests/benchmarks/benchmark_dialect.py)
- [tests/test_closet_boost_ranking.py](tests/test_closet_boost_ranking.py)
- [tests/test_closets.py](tests/test_closets.py)
- [tests/test_encoding_hardening.py](tests/test_encoding_hardening.py)
- [tests/test_i18n.py](tests/test_i18n.py)

</details>



## Purpose and Scope
This page defines the technical specification for the **AAAK (Abbreviation/Acronym/Asynchronous/K-structure)** format, a lossy structured symbolic summary dialect designed for efficient memory storage and high-density information retrieval within MemPalace [mempalace/dialect.py:6-15](). It details the header structure, Zettel encoding rules, tunnel and arc syntax, universal emotion codes, semantic flag definitions, and the programmatic pipeline implemented in `mempalace/dialect.py` [mempalace/dialect.py:20-42]().

---

## Format Structure

An AAAK document consists of four primary syntactic components: the Header, Zettels, Tunnels, and Arcs [mempalace/dialect.py:20-24]().

### 1. Header Structure
The header provides global context for the memory block.
`FILE_NUM|PRIMARY_ENTITY|DATE|TITLE` [mempalace/dialect.py:21-21]()

*   **FILE_NUM**: A unique identifier or index for the memory source.
*   **PRIMARY_ENTITY**: The central subject (typically a 3-letter entity code).
*   **DATE**: ISO format timestamp (`YYYY-MM-DD`).
*   **TITLE**: A brief slug or descriptive title.

### 2. Zettel Encoding
A "Zettel" represents a single atomic unit of memory extracted from a text chunk [mempalace/dialect.py:22-22]().
`ZID:ENTITIES|topic_keywords|"key_quote"|WEIGHT|EMOTIONS|FLAGS` [mempalace/dialect.py:22-22]()

| Field | Description | Example |
| :--- | :--- | :--- |
| **ZID** | Zettel ID, typically derived from the source drawer ID. | `001` |
| **ENTITIES** | Plus-separated list of 3-letter entity codes. | `ALC+BOB` |
| **Topics** | Underscore-separated keywords representing core subjects. | `auth_jwt_security` |
| **Key Quote** | The most significant sentence or phrase, wrapped in double quotes. | `"use JWT for sessions"` |
| **Weight** | Importance score from 0.0 to 1.0. | `0.9` |
| **Emotions** | Comma-separated 3-letter emotion codes. | `joy,trust` |
| **Flags** | Uppercase markers for specific semantic types. | `DECISION,TECHNICAL` |

### 3. Tunnel Encoding
Tunnels define explicit relationships or transitions between Zettels [mempalace/dialect.py:23-23]().
`T:ZID<->ZID|label` [mempalace/dialect.py:23-23]()

*   **`<->`**: Indicates a bidirectional relationship [mempalace/dialect.py:23-23]().
*   **`->`**: Indicates a directional relationship (e.g., temporal sequence).
*   **Label**: A short descriptor of the link (e.g., `follows`, `refutes`, `caused`).

### 4. Arc Encoding
Arcs describe the emotional or thematic progression across the entire memory block [mempalace/dialect.py:24-24]().
`ARC:emotion->emotion->emotion` [mempalace/dialect.py:24-24]()

Sources: [mempalace/dialect.py:20-42]()

---

## Data Flow: Natural Language to AAAK

The `Dialect` class manages the parsing and transformation of natural language text into compressed symbolic representations [mempalace/dialect.py:300-315]().

Title: "Natural Language to AAAK Encoding Flow"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        RAW["RAW_TEXT_CHUNK"]
    end

    subgraph "Code_Entity_Space_mempalace_dialect"
        DC["Dialect.compress"]
        DET["detect_entities_in_text"]
        DEM["detect_emotions"]
        ET["extract_topics"]
        EKS["extract_key_sentence"]
        EZ["encode_zettel"]
    end

    RAW --> DC
    DC --> DET
    DC --> DEM
    DC --> ET
    DC --> EKS
    
    DET --> EZ
    DEM --> EZ
    ET --> EZ
    EKS --> EZ
    
    EZ --> OUT["AAAK_Formatted_String"]
```

Sources: [mempalace/dialect.py:298-315]()

---

## Emotion Codes and Flags

### Emotion Codes (Universal 3-Letter)
The system maps natural language emotional signals to standardized 3-letter codes [mempalace/dialect.py:53-94]().

| Code | Emotion | Signal Keywords |
| :--- | :--- | :--- |
| `vul` | Vulnerability | `"exposed"`, `"raw"` |
| `joy` | Joy | `"happy"`, `"breakthrough"` |
| `anx` | Anxiety | `"worried"`, `"concern"` |
| `determ`| Determination | `"decided"`, `"fixed"` |
| `convict`| Conviction | `"prefer"`, `"believe"` |
| `raw` | Raw Honesty | `"brutal"`, `"truth"` |

### Flag Definitions
Flags categorize the semantic nature of the memory unit [mempalace/dialect.py:123-158]().

*   **`DECISION`**: Marks an explicit choice or architectural pivot (Keywords: `"chose"`, `"instead of"`, `"migrated"`) [mempalace/dialect.py:124-130]().
*   **`ORIGIN`**: The birth or founding of a concept/project (Keywords: `"created"`, `"founded"`, `"launched"`) [mempalace/dialect.py:131-136]().
*   **`CORE`**: Fundamental identity pillars or beliefs (Keywords: `"essential"`, `"principle"`, `"always"`) [mempalace/dialect.py:137-143]().
*   **`TECHNICAL`**: Implementation details, code, or architecture (Keywords: `"api"`, `"database"`, `"config"`) [mempalace/dialect.py:148-158]().
*   **`PIVOT`**: A significant emotional or logical turning point (Keywords: `"turning point"`, `"breakthrough"`, `"epiphany"`) [mempalace/dialect.py:144-148]().

Sources: [mempalace/dialect.py:51-158]()

---

## Implementation Details

### Entity Detection and Encoding Hardening
The `Dialect` class maps entity names to standardized codes. To prevent data corruption on non-UTF-8 host environments (such as Windows default code pages), all AAAK serialization and configuration files enforce explicit `UTF-8` encoding checks on read and write paths [tests/test_encoding_hardening.py:7-17]().

### Topic Extraction
Topics are extracted by cleaning raw text tokens through filtering stop-word sets (`_STOP_WORDS`) and non-alphabetic character removal (`_ALPHA_RE`) [mempalace/dialect.py:160-297]().

### Storage and Retrieval Pipeline

Title: "AAAK Storage and Retrieval Data Flow"
```mermaid
graph LR
    subgraph "Client_LLM_Space"
        AG["AI_Agent"]
    end

    subgraph "Code_Entity_Space_mempalace"
        TS["mcp_server.tool_status"]
        SRCH["mempalace.searcher"]
        DIA["mempalace.dialect.Dialect"]
    end

    subgraph "Storage_Backend_Space"
        KG["SQLite KnowledgeGraph"]
        COL["ChromaCollection_Drawers"]
    end

    AG -- "Read AAAK" --> TS
    TS -- "AAAK_SPEC" --> AG
    SRCH -- "Returns Summaries" --> AG
    COL -- "Raw Text" --> SRCH
    SRCH -- "Compress Pipeline" --> DIA
    DIA -- "Zettels & Tunnels" --> AG
```

Sources: [mempalace/dialect.py:300-315](), [tests/test_encoding_hardening.py:19-51]()

---

# Page: Dialect Class API & Compression Pipeline

# Dialect Class API & Compression Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mempalace/closet_llm.py](mempalace/closet_llm.py)
- [mempalace/corpus_origin.py](mempalace/corpus_origin.py)
- [mempalace/dialect.py](mempalace/dialect.py)
- [mempalace/embeddinggemma2.py](mempalace/embeddinggemma2.py)
- [mempalace/i18n/__init__.py](mempalace/i18n/__init__.py)
- [mempalace/i18n/be.json](mempalace/i18n/be.json)
- [mempalace/i18n/de.json](mempalace/i18n/de.json)
- [mempalace/i18n/en.json](mempalace/i18n/en.json)
- [mempalace/i18n/es.json](mempalace/i18n/es.json)
- [mempalace/i18n/fr.json](mempalace/i18n/fr.json)
- [mempalace/i18n/id.json](mempalace/i18n/id.json)
- [mempalace/i18n/it.json](mempalace/i18n/it.json)
- [mempalace/i18n/ja.json](mempalace/i18n/ja.json)
- [mempalace/i18n/ko.json](mempalace/i18n/ko.json)
- [mempalace/i18n/zh-CN.json](mempalace/i18n/zh-CN.json)
- [mempalace/i18n/zh-TW.json](mempalace/i18n/zh-TW.json)
- [mempalace/llm_client.py](mempalace/llm_client.py)
- [mempalace/llm_refine.py](mempalace/llm_refine.py)
- [tests/benchmarks/benchmark_dialect.py](tests/benchmarks/benchmark_dialect.py)
- [tests/test_closet_llm.py](tests/test_closet_llm.py)
- [tests/test_embedding_api.py](tests/test_embedding_api.py)
- [tests/test_embedding_guards.py](tests/test_embedding_guards.py)
- [tests/test_encoding_hardening.py](tests/test_encoding_hardening.py)
- [tests/test_i18n.py](tests/test_i18n.py)
- [tests/test_i18n_lang_case.py](tests/test_i18n_lang_case.py)
- [tests/test_llm_client.py](tests/test_llm_client.py)
- [tests/test_llm_refine.py](tests/test_llm_refine.py)

</details>



## Purpose and Scope
This page details the implementation of the AAAK compression dialect, the `Dialect` class API (`compress`, `encode_zettel`, `encode_tunnel`, `decode`, and `compression_stats`), the multi-stage text transformation pipeline (entity, emotion, topic, and key-sentence extraction), optional LLM-enhanced closets via `closet_llm.py`, and multilingual resource handling through the `mempalace.i18n` package [mempalace/dialect.py:1-42](), [mempalace/closet_llm.py:1-12](), [mempalace/i18n/__init__.py:1-14]().

---

## 1. Dialect Class API

The `Dialect` class provides the foundational methods for translating raw natural language or structured records into the AAAK symbolic summary format [mempalace/dialect.py:1-15](). It operates independently of the core palace database architecture [mempalace/dialect.py:17-18]().

### Core Methods

| Method | Description | Source Reference |
| :--- | :--- | :--- |
| `compress(text, metadata=None)` | Executes the multi-stage extraction pipeline on raw text input. | `[mempalace/dialect.py:304-306]()` |
| `encode_zettel(zettel)` | Converts a structured dictionary representation into an AAAK Zettel line. | `[mempalace/dialect.py:134-149]()` |
| `encode_tunnel(tunnel)` | Serializes a directional or bi-directional relationship between two Zettel IDs. | `[mempalace/dialect.py:153-160]()` |
| `decode(encoded_text)` | Parses an AAAK string back into structured components (Header, Arc, Zettels). | `[mempalace/dialect.py:163-172]()` |
| `compression_stats(orig, comp)` | Computes size compression ratios and estimated token savings. | `[mempalace/dialect.py:107-114]()` |

### Initialization & Configuration
The `Dialect` class can accept explicit entity mappings or load configuration profiles from persistent disk storage (`config.json` or `dialect.json`) [tests/test_encoding_hardening.py:55-64](). All text configuration file reads explicitly enforce UTF-8 decoding to prevent mojibake on systems using non-UTF-8 default codepages (e.g., Windows cp1252) [tests/test_encoding_hardening.py:30-52]().

```python
from mempalace.dialect import Dialect
# Initialize with custom entity codes and language profile
dialect = Dialect(entities={"Alice": "ALC", "Bob": "BOB"}, lang="en")
```

Sources: `[mempalace/dialect.py:1-42](), [tests/test_encoding_hardening.py:55-64]()`

---

## 2. The Compression Pipeline

The `compress()` method coordinates a sequence of heuristic and rule-based extraction steps to distil plain text into symbolic tokens.

### Pipeline Architecture

**Title: "Dialect Compression Pipeline Data Flow"**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RAW["RawTextContent"]
    end

    subgraph "CodeEntitySpace:DialectClass"
        PIPE["Dialect.compress()"]
        ENT["_detect_entities_in_text()"]
        EMO["_detect_emotions()"]
        TOP["_extract_topics()"]
        KEY["_extract_key_sentence()"]
    end

    subgraph "AAAKSymbolicSpace"
        ZET["ZettelLine (ZID:ENT|TOP|QUO|W|EMO|FLG)"]
        HDR["HeaderLine (FILE|ENT|DATE|TITLE)"]
    end

    RAW --> PIPE
    PIPE --> ENT
    PIPE --> EMO
    PIPE --> TOP
    PIPE --> KEY
    
    ENT --> ZET
    EMO --> ZET
    TOP --> ZET
    KEY --> ZET
    ZET --> HDR
```
Sources: `[mempalace/dialect.py:43-158](), [mempalace/dialect.py:301-315]()`

### Pipeline Stages
1. **Entity Detection:** Identifies known entities or generates 3-letter uppercase codes for capitalized words, filtering generic noise terms via integrated stopword lists `[mempalace/dialect.py:162-288]()`.
2. **Emotion Mapping:** Scans input strings against `_EMOTION_SIGNALS` to map psychological markers to universal 3-4 letter codes (e.g., `worried` $\rightarrow$ `anx`, `decided` $\rightarrow$ `determ`) `[mempalace/dialect.py:96-120]()`.
3. **Topic & Key Sentence Extraction:** Strips common stop words (`_STOP_WORDS`) and prioritizes technical terminology and architectural nouns via `_FLAG_SIGNALS` `[mempalace/dialect.py:122-158]()`.

Sources: `[mempalace/dialect.py:53-158](), [mempalace/dialect.py:163-297]()`

---

## 3. LLM-Enhanced Closet Generation (`closet_llm.py`)

While regex extraction provides high-speed local baseline summaries, `closet_llm.py` provides an optional, opt-in pipeline step that utilizes an external LLM to capture implicit topics, foreign-language phrasing, and contextual references `[mempalace/closet_llm.py:1-11]()`.

### LLM Closet Generation Flow

**Title: "LLM Closet Regeneration Sequence"**
```mermaid
graph LR
    subgraph "LocalCodeSpace"
        M_LOCK["mine_palace_lock()"]
        REGEN["regenerate_closets()"]
        PARSE["_parsed_to_closet_lines()"]
        UPSERT["upsert_closet_lines()"]
    end

    subgraph "ExternalLLMAPI"
        CALL["_call_llm()"]
        COMP["/chat/completions"]
    end

    REGEN --> M_LOCK
    REGEN --> CALL
    CALL --> COMP
    COMP --> CALL
    CALL --> PARSE
    PARSE --> UPSERT
```
Sources: `[mempalace/closet_llm.py:126-192](), [mempalace/closet_llm.py:208-220]()`

### Configuration and Safety Gates (`LLMConfig`)
The module reads connection parameters through `LLMConfig`, prioritizing CLI arguments over environment variables (`MEMPALACE_LLM_ENDPOINT`, `MEMPALACE_LLM_KEY`, `MEMPALACE_LLM_MODEL`) `[mempalace/closet_llm.py:102-117]()`.
- **Protocol Enforcement:** Rejects non-HTTP schemes (`file://`, etc.) to prevent local file exfiltration `[mempalace/closet_llm.py:119-125]()`.
- **Egress Consent:** Non-local endpoints trigger an explicit refusal unless `--accept-external-llm` or `MEMPALACE_ACCEPT_EXTERNAL_LLM=1` is provided `[mempalace/closet_llm.py:136-145]()`.

Sources: `[mempalace/closet_llm.py:95-145](), [tests/test_closet_llm.py:30-66]()`

---

## 4. AAAK Format Specification

The structured format serialized by the pipeline adheres to specific line-oriented conventions `[mempalace/dialect.py:20-42]()`.

### Line Format Table

| Component | Syntax | Example Output |
| :--- | :--- | :--- |
| **Header** | `FILE_NUM\|PRIMARY_ENTITY\|DATE\|TITLE` | `001\|ALC+BOB\|2025-01-01\|Auth_Design` |
| **Zettel** | `ZID:ENT\|topics\|"quote"\|WEIGHT\|EMO\|FLAGS` | `001:ALC\|auth_jwt\|"use tokens"\|0.9\|joy\|TECHNICAL` |
| **Tunnel** | `T:ZID<->ZID\|label` | `T:001<->002\|refines` |
| **Arc** | `ARC:emo->emo->emo` | `ARC:anx->determ->joy` |

### Flag Definitions
Flags are automatically derived from text patterns (`_FLAG_SIGNALS`):
- `DECISION`: Explicit choices or migrations (`chose`, `switched`, `migrated`) `[mempalace/dialect.py:123-130]()`.
- `ORIGIN`: Foundational moments (`founded`, `launched`, `created`) `[mempalace/dialect.py:130-136]()`.
- `TECHNICAL`: Implementation details (`api`, `database`, `architecture`) `[mempalace/dialect.py:148-158]()`.
- `PIVOT`: Emotional or architectural turning points (`realized`, `breakthrough`) `[mempalace/dialect.py:143-148]().

Sources: `[mempalace/dialect.py:20-42](), [mempalace/dialect.py:123-158]()`

---

## 5. Multilingual Resources & i18n Integration

The `mempalace.i18n` package manages localization resources across supported languages (including English, French, German, Spanish, Korean, Japanese, Chinese, Indonesian, and Belarusian) `[mempalace/i18n/__init__.py:1-48](), [tests/test_i18n.py:12-14]()`.

### Localization Architecture

**Title: "Multilingual Resource Resolution Flow"**
```mermaid
graph TD
    subgraph "LocalizationPackage:mempalace.i18n"
        CAN["_canonical_lang()"]
        LOAD["load_lang()"]
        TRANS["t()"]
        SW["get_stopwords()"]
        PAT["_load_entity_section()"]
    end

    subgraph "DiskStorage"
        JSON["LocaleJSONFiles (*.json)"]
    end

    CAN --> JSON
    JSON --> LOAD
    LOAD --> TRANS
    LOAD --> SW
    LOAD --> PAT
```
Sources: `[mempalace/i18n/__init__.py:28-140]()`

### Key i18n Functions
- `load_lang(lang)`: Loads and caches language dictionaries with BCP 47 case-insensitive canonicalization (`_canonical_lang`) `[mempalace/i18n/__init__.py:28-59]()`.
- `t(key, **kwargs)`: Retrieves translated strings by dotted paths with `{var}` interpolation support `[mempalace/i18n/__init__.py:62-82]()`.
- `get_stopwords(lang)`: Extracts language-specific BM25 stop words stored as space-separated strings in locale dictionaries `[mempalace/i18n/__init__.py:100-127]()`.
- Script Boundary Handling: `_script_boundary(chars)` provides script-aware word boundary regex compilation for non-ASCII writing systems (e.g., Devanagari, Arabic, Hebrew) where standard `\b` word transitions fail due to combining marks `[mempalace/i18n/__init__.py:142-176]()`.

Sources: `[mempalace/i18n/__init__.py:1-191](), [tests/test_i18n.py:7-46]()`

---

# Page: Auto-Save Hooks

# Auto-Save Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hooks/README.md](hooks/README.md)
- [hooks/mempal_precompact_hook.sh](hooks/mempal_precompact_hook.sh)
- [hooks/mempal_save_hook.sh](hooks/mempal_save_hook.sh)
- [mempalace/hooks_cli.py](mempalace/hooks_cli.py)
- [tests/test_hooks_cli.py](tests/test_hooks_cli.py)

</details>



The MemPalace Auto-Save Hook system provides a mechanism for automated memory persistence during active AI sessions. By intercepting session events—such as reaching a message threshold or approaching context limits—the system triggers "checkpoints" where the AI is instructed to summarize and store key topics, decisions, and code snippets into the Palace [mempalace/hooks_cli.py:1-7]().

This system ensures that long-running conversations are incrementally "mined" into permanent storage before they are lost to context window rotation or session termination [mempalace/hooks_cli.py:1-7]().

Sources: [mempalace/hooks_cli.py:1-7](), [hooks/README.md:1-4]()

---

### Hook Architecture & Two-Layer Capture

The hook system operates by reading JSON event data from `stdin` and returning a decision JSON to `stdout`. This follows the hook protocol used by AI harnesses like Claude Code, Codex CLI, and Antigravity [mempalace/hooks_cli.py:4-7](), [hooks/README.md:78-87]().

A key feature of the modern hook system is **Two-Layer Capture**: hooks not only block the AI to request a manual save, but also execute a background `mempalace mine` command to capture raw tool output (bash results, search findings, build errors) directly from the JSONL transcript [hooks/README.md:24-33]().

Diagram: Session Event Interception Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Message / Turn"] --> Assistant["AI Response"]
        Assistant --> StopEvent["Session Stop Event"]
    end

    subgraph "Code Entity Space"
        StopEvent --> RunHook["hooks_cli.py: hook_stop()"]
        RunHook --> Count["hooks_cli.py: _count_human_messages()"]
        Count --> Threshold{"SAVE_INTERVAL (15) Met?"}
        Threshold -- "Yes" --> Ingest["hooks_cli.py: _maybe_auto_ingest()"]
        Threshold -- "No" --> Pass["Pass-through {}"]
        Ingest --> Block["Return STOP_BLOCK_REASON"]
    end

    Block --> AI["AI Receives Checkpoint Instruction"]
    AI --> Tools["Execute MCP Save Tools"]
```
Sources: [mempalace/hooks_cli.py:43-43](), [mempalace/hooks_cli.py:113-165](), [hooks/README.md:26-33]()

---

### Core Hook Types

MemPalace implements primary hooks to manage memory lifecycle during a session:
- **Stop Hook**: Fires periodically (every 15 human messages by default) to perform incremental persistence of session state [mempalace/hooks_cli.py:43-45](), [hooks/README.md:26-29]().
- **PreCompact Hook**: Fires right before context window compaction to force an emergency save of all current context before history is truncated [hooks/README.md:26-31]().
- **SessionEnd Hook**: Fires on clean session exit, backgrounding a final transcript mine so short sessions are not lost without delaying teardown [hooks/README.md:26-31]().

Sources: [mempalace/hooks_cli.py:43-45](), [hooks/README.md:26-31]()

---

### State Management and Loop Prevention

To prevent infinite loops (where the save action itself triggers another save) and manage concurrent writes, the hook system maintains robust state tracking in `STATE_DIR` (`~/.mempalace/hook_state/`) [mempalace/hooks_cli.py:44]().

Diagram: Hook State and Loop Prevention Architecture
```mermaid
graph LR
    subgraph "State Management"
        StateDir["hooks_cli.py: STATE_DIR"] --> PidGuard["hooks_cli.py: _claim_mine_slot()"]
        StateDir --> LastSave["{session_id}_last_save"]
    end

    subgraph "Loop Prevention"
        HarnessInput["Harness JSON Input"] --> ActiveFlag{"stop_hook_active == true?"}
        ActiveFlag -- "Yes" --> ReturnPass["Return Pass-through {}"]
        ActiveFlag -- "No" --> CheckInterval["Evaluate Message Count"]
    end
```
Sources: [mempalace/hooks_cli.py:44-47](), [tests/test_hooks_cli.py:17-40]()

---

### Implementations

The auto-save hook system is implemented across shell scripts and Python modules:

- **Shell Hook Scripts**: For details on the bash hook scripts in `hooks/`, `.claude-plugin/hooks/`, `.codex-plugin/hooks/`, Antigravity and Cursor variants, transcript message counting, and `mempal_hook_run.sh` dispatch, see [Shell Hook Scripts](#6.1).
- **Python Hook CLI (`hooks_cli.py`)**: For details on the Python handlers (`session-start`, `stop`, `precompact`, `session-end`), `hook_state/` management, detached process spawning (`_detached_popen_kwargs`), PID mine slots, and write routing, see [Python Hook CLI (hooks_cli.py)](#6.2).

Sources: [mempalace/hooks_cli.py:1-67](), [hooks/README.md:1-166]()

---

# Page: Shell Hook Scripts

# Shell Hook Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/hooks/mempal-precompact-hook.sh](.claude-plugin/hooks/mempal-precompact-hook.sh)
- [.claude-plugin/hooks/mempal-session-end-hook.sh](.claude-plugin/hooks/mempal-session-end-hook.sh)
- [.claude-plugin/hooks/mempal-stop-hook.sh](.claude-plugin/hooks/mempal-stop-hook.sh)
- [.claude-plugin/hooks/mempal_hook_run.sh](.claude-plugin/hooks/mempal_hook_run.sh)
- [.codex-plugin/hooks/mempal-hook.sh](.codex-plugin/hooks/mempal-hook.sh)
- [.codex-plugin/hooks/mempal_hook_run.sh](.codex-plugin/hooks/mempal_hook_run.sh)
- [examples/HOOKS_TUTORIAL.md](examples/HOOKS_TUTORIAL.md)
- [hooks/antigravity/README.md](hooks/antigravity/README.md)
- [hooks/antigravity/STDIN_SHAPE.md](hooks/antigravity/STDIN_SHAPE.md)
- [hooks/antigravity/lib/common.sh](hooks/antigravity/lib/common.sh)
- [hooks/antigravity/mempal_save_hook_antigravity.sh](hooks/antigravity/mempal_save_hook_antigravity.sh)
- [hooks/antigravity/mempal_wake_hook_antigravity.sh](hooks/antigravity/mempal_wake_hook_antigravity.sh)
- [hooks/cursor/README.md](hooks/cursor/README.md)
- [hooks/cursor/lib/common.sh](hooks/cursor/lib/common.sh)
- [hooks/cursor/mempal_precompact_hook_cursor.sh](hooks/cursor/mempal_precompact_hook_cursor.sh)
- [hooks/cursor/mempal_save_hook_cursor.sh](hooks/cursor/mempal_save_hook_cursor.sh)
- [hooks/mempal_hook_run.sh](hooks/mempal_hook_run.sh)
- [tests/test_antigravity_hooks_shell.py](tests/test_antigravity_hooks_shell.py)
- [tests/test_claude_plugin_hook_wrappers.py](tests/test_claude_plugin_hook_wrappers.py)
- [tests/test_cursor_hooks_shell.py](tests/test_cursor_hooks_shell.py)
- [tests/test_hook_resolver.py](tests/test_hook_resolver.py)
- [tests/test_hooks_bash_compat.py](tests/test_hooks_bash_compat.py)
- [tests/test_hooks_shell.py](tests/test_hooks_shell.py)

</details>



Shell hook scripts provide an automated "Auto-Save" mechanism for MemPalace, intercepting terminal AI session events to persist conversation context and project changes into the memory palace without manual intervention. These scripts integrate with terminal-based and IDE-embedded AI harnesses including **Claude Code**, **Codex CLI**, **Antigravity**, and **Cursor**.

### Overview of Hook Types

The system utilizes specialized hooks across different harnesses. All hooks implement a two-layer capture strategy: they auto-mine the raw JSONL transcript (capturing tool outputs like Bash results or search findings) and then trigger structured extraction [examples/HOOKS_TUTORIAL.md:46-51]().

| Hook Script / Variant | Event Trigger | Logic | Purpose |
|:---|:---|:---|:---|
| **Save Hook** (`mempal_save_hook.sh`) | `Stop` (Claude Code / Codex) | Counts human messages; blocks if `SAVE_INTERVAL` is reached [examples/HOOKS_TUTORIAL.md:5-6](). | Periodic background persistence during long sessions. |
| **PreCompact Hook** (`mempal_precompact_hook.sh`) | `PreCompact` | Runs synchronously before context compaction [examples/HOOKS_TUTORIAL.md:7-7](). | Emergency save to prevent data loss when the AI's context window is pruned. |
| **SessionEnd Hook** (`mempal_session_end_hook.sh`) | Clean session exit | Backgrounds a final mine operation [tests/test_hooks_bash_compat.py:3-6](). | Ensures short sessions or final turns are not lost. |
| **Antigravity Save Hook** (`mempal_save_hook_antigravity.sh`) | Stop event (Antigravity) | Validates `fullyIdle=True` and modulates via `executionNum` [hooks/antigravity/mempal_save_hook_antigravity.sh:4-7](). | Captures background-idle sessions under Antigravity without forcing infinite loops. |
| **Cursor Save Hook** (`mempal_save_hook_cursor.sh`) | Stop / PreCompact / SessionStart | Parses Cursor camelCase/snake_case JSON via shared helpers [hooks/cursor/lib/common.sh:4-14](). | IDE-native integration sharing `~/.mempalace/hook_state/` [hooks/cursor/lib/common.sh:31-37](). |

Sources: [examples/HOOKS_TUTORIAL.md:5-8](), [tests/test_hooks_bash_compat.py:3-6](), [hooks/antigravity/mempal_save_hook_antigravity.sh:4-7](), [hooks/cursor/lib/common.sh:4-14]()

---

### Interpreter Dispatch & `mempal_hook_run.sh`

The core delegation logic for wrapper scripts in `.claude-plugin/hooks/`, `.codex-plugin/hooks/`, and the root `hooks/` directory is handled by `mempal_hook_run.sh` [hooks/mempal_hook_run.sh:1-10](). Because GUI-launched developer harnesses pass a minimal `PATH`, the dispatcher tests potential Python environments sequentially to find one capable of importing `mempalace` [hooks/mempal_hook_run.sh:37-48]().

#### Resolution Order
1. **`$MEMPAL_PYTHON`**: Explicit operator override path [hooks/mempal_hook_run.sh:37-39]().
2. **`mempalace` on PATH**: Console scripts installed via `uv` or `pipx` [hooks/mempal_hook_run.sh:40-42]().
3. **`python3` / `python`**: System or venv interpreters verified via an import probe [hooks/mempal_hook_run.sh:43-48]().

To protect against untrusted project directories containing local `mempalace.py` modules or packages that could hijack the import, the dispatcher enforces `PYTHONSAFEPATH=1` (on Python 3.11+) and dynamically prunes the empty working directory entry (`sys.path[0]`) from `sys.path` during probes and execution [hooks/mempal_hook_run.sh:22-35]().

Title: Hook Dispatch to Python CLI Flow
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["AI_Client_Harness"] -- "stdin_json" --> B["mempal_hook_run.sh"]
    end

    subgraph "Code_Entity_Space_Dispatcher"
        B -- "Check_MEMPAL_PYTHON" --> C{{"Valid_Interpreter?"}}
        C -- "Yes" --> D["exec_MEMPAL_PYTHON"]
        C -- "No" --> E{"command_-v_mempalace?"}
        E -- "Yes" --> F["exec_mempalace_cli"]
        E -- "No" --> G["Probe_python3_python"]
    end

    subgraph "Code_Entity_Space_Python"
        D --> H["mempalace.hooks_cli.run_hook()"]
        F --> H
        G --> H
    end

    subgraph "Persistence_Layer"
        H --> I["_maybe_auto_ingest()"]
        I --> J[("Palace_Storage_Backend")]
    end
```
Sources: [hooks/mempal_hook_run.sh:1-54](), [tests/test_hook_resolver.py:1-32]()

---

### Bash 3.2 Compatibility & Parsing

To maintain native support on macOS (which defaults to Bash 3.2.57), all legacy shell wrappers and library helpers strictly avoid modern bash features such as `mapfile`, `readarray`, associative arrays (`declare -A`), and case-folding parameter expansions (`${var^^}`) [tests/test_hooks_bash_compat.py:5-6](), [hooks/antigravity/lib/common.sh:36-39]().

Input payloads are parsed by invoking Python via `-c` with a sentinel-delimited output format, allowing line extraction via `sed -n 'Np'` safely within POSIX limits [hooks/antigravity/lib/common.sh:14-15](), [hooks/antigravity/lib/common.sh:132-146]().

Title: Transcript Mining and State Flow
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        T["JSONL_Transcript"] -- "read" --> P["_count_human_messages()"]
    end

    subgraph "Code_Entity_Space"
        P --> M["_maybe_auto_ingest()"]
        M --> C["mempalace.miner.convo_miner"]
        C --> D[("ChromaDB_SQLite")]
        M -- "PID_Guard" --> E["_claim_mine_slot()"]
    end
```
Sources: [tests/test_hooks_bash_compat.py:99-120](), [hooks/antigravity/lib/common.sh:132-146]()

---

### Antigravity and Cursor Variant Mechanics

#### Antigravity Integration
Antigravity injects camelCase properties into hook stdin (`transcriptPath`, `conversationId`, `workspacePaths`, `fullyIdle`, `executionNum`) [hooks/antigravity/lib/common.sh:18-24](). Its stop hook (`mempal_save_hook_antigravity.sh`) enforces strict safety constraints:
- **Infinite Loop Prevention**: Stdout must always be `{}` on success paths because returning a decision like `continue` would force the agent into an endless execution loop [hooks/antigravity/lib/common.sh:24-27]().
- **Idle Guard**: If `fullyIdle` is `False`, the hook defers execution until the agent finishes its asynchronous tasks [hooks/antigravity/mempal_save_hook_antigravity.sh:106-110]().

#### Cursor Integration
Cursor hooks leverage a shared helper library (`hooks/cursor/lib/common.sh`) that manages state persistence in `~/.mempalace/hook_state/` using `conversation_id` identifiers and `loop_count` as the loop-prevention signal [hooks/cursor/lib/common.sh:9-24]().

Sources: [hooks/antigravity/lib/common.sh:18-31](), [hooks/antigravity/mempal_save_hook_antigravity.sh:106-110](), [hooks/cursor/lib/common.sh:9-24]()

---

### Installation and Configuration

#### Claude Code Setup Configuration
To wire the hooks into Claude Code, register them under the settings file (`~/.claude/settings.local.json` or project-scoped `.claude/settings.local.json`) with bounded timeouts [examples/HOOKS_TUTORIAL.md:10-36](), [tests/test_claude_plugin_hook_config.py:27-31]().

```json
{
  "hooks": {
    "Stop": [
      {
        "matcher": "*", 
        "hooks": [{
          "type": "command",
          "command": "/absolute/path/to/hooks/mempal_save_hook.sh",
          "timeout": 30
        }]
      }
    ],
    "PreCompact": [
      {
        "hooks": [{
          "type": "command",
          "command": "/absolute/path/to/hooks/mempal_precompact_hook.sh",
          "timeout": 30
        }]
      }
    ]
  }
}
```
Sources: [examples/HOOKS_TUTORIAL.md:10-36](), [tests/test_claude_plugin_hook_config.py:27-31]()

#### Kill-Switches and Environment Variables
- **`MEMPAL_DISABLE_HOOK`**: When set to a truthy string (`1`, `true`, `yes`, `on`), hooks bypass execution entirely [hooks/antigravity/lib/common.sh:148-150](), [hooks/cursor/lib/common.sh:85-87]().
- **`MEMPALACE_HOOKS_AUTO_SAVE`**: Setting this to `false`, `0`, or `no` disables automatic persistence globally or via `~/.mempalace/config.json` [hooks/antigravity/lib/common.sh:149-151](), [hooks/cursor/lib/common.sh:88-90]().
- **`SAVE_INTERVAL`**: Controls the threshold of human messages between saves (default: `15`) [examples/HOOKS_TUTORIAL.md:64-64]().
- **`MEMPAL_PYTHON`**: Explicit override path for locating the target Python interpreter containing `mempalace` [hooks/antigravity/lib/common.sh:63-63](), [examples/HOOKS_TUTORIAL.md:65-65]().

Sources: [examples/HOOKS_TUTORIAL.md:62-66](), [hooks/antigravity/lib/common.sh:145-152](), [hooks/cursor/lib/common.sh:85-91]()

---

# Page: Python Hook CLI (hooks_cli.py)

# Python Hook CLI (hooks_cli.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/hook-write-routing.md](docs/hook-write-routing.md)
- [docs/write-routing-policy.md](docs/write-routing-policy.md)
- [hooks/README.md](hooks/README.md)
- [hooks/mempal_precompact_hook.sh](hooks/mempal_precompact_hook.sh)
- [hooks/mempal_save_hook.sh](hooks/mempal_save_hook.sh)
- [mempalace/_proc.py](mempalace/_proc.py)
- [mempalace/hooks_cli.py](mempalace/hooks_cli.py)
- [tests/test_hook_write_routing.py](tests/test_hook_write_routing.py)
- [tests/test_hooks_cli.py](tests/test_hooks_cli.py)
- [tests/test_pid_alive.py](tests/test_pid_alive.py)

</details>



The Python Hook CLI provides the backend logic for automated memory persistence during AI sessions. It implements handlers for session lifecycle events (`session-start`, `stop`, `session-end`, `precompact`) [mempalace/hooks_cli.py:5](), calculates human message thresholds from transcript logs [mempalace/hooks_cli.py:153-200](), manages persistent state under `STATE_DIR` [mempalace/hooks_cli.py:44](), handles detached background process spawning with Windows mitigations [mempalace/hooks_cli.py:48-66](), manages PID mine slots, derives palace wings from transcript paths [mempalace/hooks_cli.py:33-34](), and routes write operations using configurable policies (`direct`, `prefer`, `require`) [mempalace/hooks_cli.py:35-41]().

## Purpose and Scope

The `hooks_cli.py` module acts as the core dispatcher for AI harness integration hooks [mempalace/hooks_cli.py:1-7](). Its key responsibilities include:
*   **Transcript Parsing & Counting**: Reading JSONL session records to count user-initiated exchanges while ignoring system prompts and command messages [mempalace/hooks_cli.py:153-200]().
*   **State & Threshold Tracking**: Tracking save checkpoints within `STATE_DIR` to enforce auto-saving every `SAVE_INTERVAL` (default 15 messages) [mempalace/hooks_cli.py:32, 44, 158]().
*   **Process Isolation & Windows Mitigation**: Spawning detached subprocesses with hidden consoles and clean process boundaries via `_detached_popen_kwargs()` to prevent teardown hangs on Windows [mempalace/hooks_cli.py:48-66]().
*   **Shared Process Liveness**: Utilizing the unified `pid_alive()` probe from `mempalace/_proc.py` for mine slots and concurrency checks [mempalace/_proc.py:64-81]().
*   **Write Routing Policy Enforcement**: Integrating with `choose_write_route()` to determine whether writes execute directly or via an active daemon [mempalace/hooks_cli.py:35-41]().

Sources: [mempalace/hooks_cli.py:1-41](), [mempalace/_proc.py:64-81]()

## Hook Architecture and Data Flow

The hook system receives JSON input from standard input (`stdin`) and writes structured JSON decisions back to standard output (`stdout`) [mempalace/hooks_cli.py:4](). 

### Hook Decision and Execution Flow
The diagram below maps natural-language hook lifecycle concepts to specific entities within `hooks_cli.py` and supporting modules.

**Diagram: Hook Decision Logic and Code Mapping**
```mermaid
graph TD
    subgraph "Harness Space (Claude Code / Codex / DSH)"
        H["Harness Event"] -->|"JSON via stdin"| HC["hooks_cli.py"]
    end

    subgraph "Code Entity Space (hooks_cli.py & _proc.py)"
        HC --> P["_parse_harness_input()"]
        P --> S["_sanitize_session_id()"]
        S --> HS["hook_stop()"]
        
        HS --> AC["_count_human_messages()"]
        AC --> V["_validate_transcript_path()"]
        V -->|"Read JSONL"| T["Transcript File"]
        
        HS --> WR["_compute_hook_write_routing()"]
        WR -->|"Context Local"| CR["_hook_write_routing_context()"]
        
        HS --> LC["Check STATE_DIR"]
        HS --> DEC{{"Decision Logic"}}
        
        DEC -->|"since_last >= SAVE_INTERVAL"| BLK["Block & STOP_BLOCK_REASON"]
        DEC -->|"otherwise"| PAS["Pass-through {}"]
        
        BLK --> BG["_maybe_auto_ingest()"]
        BG --> PG["_mine_already_running()"]
        PG -->|"pid_alive()"| PROC["mempalace/_proc.py"]
        PG -->|"subprocess.Popen"| M["_detached_popen_kwargs()"]
    end

    subgraph "Output"
        BLK -->|"_output()"| OUT["JSON Decision"]
        PAS -->|"_output()"| OUT
    end
```
Sources: [mempalace/hooks_cli.py:4](), [mempalace/hooks_cli.py:48-66](), [mempalace/hooks_cli.py:153-200](), [mempalace/hooks_cli.py:312-362](), [mempalace/_proc.py:64-81]()

## Key Components and Handlers

### Supported Hook Types
| Hook Name | Function Handler | Description & Behavior |
| :--- | :--- | :--- |
| `session-start` | `hook_session_start` | Initializes `STATE_DIR`, logs session startup, and performs fast health checks under `require` policies. Returns `{}` [mempalace/hooks_cli.py:364-376](). |
| `stop` | `hook_stop` | Counts human messages against `SAVE_INTERVAL`. Blocks the turn every 15 messages using `STOP_BLOCK_REASON` to force memory capture [mempalace/hooks_cli.py:158-165, 312-362](). |
| `precompact` | `hook_precompact` | Invoked immediately before context truncation. Forces an emergency auto-mine and blocks with a precompaction preservation message [mempalace/hooks_cli.py:378-395](). |
| `session-end` | `hook_session_end` | Final transcript mine and diary checkpoint. Backgrounds execution to ensure session teardown remains instant and unblocked [mempalace/hooks_cli.py:397-414](). |

Sources: [mempalace/hooks_cli.py:158-165](), [mempalace/hooks_cli.py:312-414]()

### Transcript Counting and Wing Derivation
*   **Message Counting**: `_count_human_messages()` parses JSONL transcripts, skipping command-message wrappers, tool outputs without human attribution, and harness boilerplate [mempalace/hooks_cli.py:153-200]().
*   **Wing Derivation**: `_wing_from_transcript_path()` inspects file paths or workspace context to determine the appropriate palace wing for ingested transcripts, ensuring namespace isolation [mempalace/hooks_cli.py:33-34]().

Sources: [mempalace/hooks_cli.py:33-34](), [mempalace/hooks_cli.py:153-200]()

## Security, Concurrency & Process Guards

### Transcript Path Validation
`_validate_transcript_path()` rejects relative path traversal components (`..`) and non-JSON extensions to prevent arbitrary file reading vulnerability vectors [mempalace/hooks_cli.py:134-151]().

### Concurrency and PID Mine Slots
*   **PID Guards**: `_mine_already_running()` checks for active `.mine.pid` files within the state directories [mempalace/hooks_cli.py:266-283]().
*   **Shared Liveness Probe**: Both hook slots and daemon processes delegate process liveness checks to `pid_alive()` in `mempalace/_proc.py` [mempalace/_proc.py:64-81](). On POSIX, it utilizes `os.kill(pid, 0)` with `PermissionError` mapping to active state; on Windows, it invokes `WaitForSingleObject` on a `SYNCHRONIZE` process handle without triggering console control side-effects [mempalace/_proc.py:9-15, 40-81]().

### Detached Spawning & Windows Mitigations
`_detached_popen_kwargs()` configures background processes with `subprocess.DEVNULL`, `close_fds=True`, and `start_new_session=True` on POSIX [mempalace/hooks_cli.py:48-66](). On Windows (`os.name == "nt"`), it applies `CREATE_NO_WINDOW`, `CREATE_NEW_PROCESS_GROUP`, and `CREATE_BREAKAWAY_FROM_JOB` creation flags to prevent parent hangs when stdio/stderr handles close during session termination [mempalace/hooks_cli.py:48-66]().

Sources: [mempalace/hooks_cli.py:48-66](), [mempalace/hooks_cli.py:134-151](), [mempalace/hooks_cli.py:266-283](), [mempalace/_proc.py:9-81]()

## Write Routing Integration

Hook-triggered writes integrate with the unified write-routing policy architecture (`direct`, `prefer`, `require`) [mempalace/hooks_cli.py:35-41]().

### Policy Modes
*   **`direct`**: Always executes through direct local paths without probing or starting a background daemon [docs/hook-write-routing.md:27-32]().
*   **`prefer`**: Attempts to route writes through an active, healthy daemon. If the daemon is unavailable, it gracefully falls back to direct execution [docs/hook-write-routing.md:33-38]().
*   **`require`**: Requires a running daemon. If unavailable, writes are blocked, direct fallback is strictly prohibited, and no daemon is cold-started from the hook due to strict latency budgets [docs/hook-write-routing.md:39-63]().

### Context-Local Routing Cache
To prevent repeated health checks and ensure uniform routing during a single hook fire (which may perform diary checkpoints, transcript ingestion, and project auto-mining), the policy decision is resolved once per invocation and stored in a context-local variable managed by `_hook_write_routing_context()` [docs/hook-write-routing.md:65-76]().

Sources: [mempalace/hooks_cli.py:35-41](), [docs/hook-write-routing.md:1-118](), [tests/test_hook_write_routing.py:1-233]()

---

# Page: Storage Backends & Palace Operations

# Storage Backends & Palace Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mempalace/backends/__init__.py](mempalace/backends/__init__.py)
- [mempalace/backends/_magic.py](mempalace/backends/_magic.py)
- [mempalace/backends/base.py](mempalace/backends/base.py)
- [mempalace/backends/embedding_wrapper.py](mempalace/backends/embedding_wrapper.py)
- [mempalace/backends/milvus.py](mempalace/backends/milvus.py)
- [mempalace/backends/pgvector.py](mempalace/backends/pgvector.py)
- [mempalace/backends/qdrant.py](mempalace/backends/qdrant.py)
- [mempalace/backends/registry.py](mempalace/backends/registry.py)
- [mempalace/palace/__init__.py](mempalace/palace/__init__.py)
- [mempalace/palace/backend.py](mempalace/palace/backend.py)
- [mempalace/palace/closets.py](mempalace/palace/closets.py)
- [mempalace/palace/collection.py](mempalace/palace/collection.py)
- [mempalace/palace/mined.py](mempalace/palace/mined.py)
- [mempalace/palace/palace_lock.py](mempalace/palace/palace_lock.py)
- [tests/_backend_conformance.py](tests/_backend_conformance.py)
- [tests/test_backend_conformance.py](tests/test_backend_conformance.py)
- [tests/test_embedding_wrapper.py](tests/test_embedding_wrapper.py)
- [tests/test_milvus_backend.py](tests/test_milvus_backend.py)
- [tests/test_mine_file_errors.py](tests/test_mine_file_errors.py)
- [tests/test_pgvector_backend.py](tests/test_pgvector_backend.py)
- [tests/test_qdrant_backend.py](tests/test_qdrant_backend.py)
- [tests/test_qdrant_bulk_metadata_scroll.py](tests/test_qdrant_bulk_metadata_scroll.py)

</details>



This parent page provides an overview of the pluggable storage backend abstraction, the backend registry, and the shared palace operation logic contained within `mempalace/palace/`. MemPalace separates high-level domain operations (such as mining, search, and graph traversal) from the underlying storage mechanism via a clean abstract interface [mempalace/backends/base.py:1-14](). 

For deep technical dives into specific backends, configuration, embeddings, and adapters, refer to the child pages:
- **[ChromaDB Backend](#7.1)** — ChromaBackend/ChromaCollection internals, preflight validation, and HNSW quarantine checks.
- **[Alternative Backends: SQLite-Exact, pgvector, Qdrant, Milvus, Rust](#7.2)** — Non-Chroma backends, remote adapters, embedding wrappers, and the conformance test suite.
- **[Configuration System](#7.3)** — `MempalaceConfig` resolution order, XDG paths, validation, and project configuration files.
- **[Embeddings & Model Loading](#7.4)** — Local model selection, pinning, ONNX/CoreML paths, and embedder identity sidecars.
- **[Source Adapter Plugin Framework](#7.5)** — RFC 002 source adapters, entry-point discovery, and transform tracking.

---

## Pluggable Storage Backends

MemPalace defines its storage contract in `mempalace/backends/base.py`, establishing `BaseBackend` as the per-palace factory and `BaseCollection` as the per-collection read/write interface [mempalace/backends/base.py:3-14](). Backends are selected via an environment variable, configuration file, or explicit CLI/MCP flag, resolved through the backend registry [mempalace/backends/registry.py:1-13]().

Typed result dataclasses such as `QueryResult` and `GetResult` decouple backend data fetching from application logic, replacing raw dictionary returns with strongly-typed structures [mempalace/backends/base.py:7-14](). Backends can either manage their own embeddings or use the `EmbeddingCollection` wrapper to compute vectors locally prior to writes [mempalace/backends/embedding_wrapper.py:1-14]().

For details on ChromaDB implementation, see **[ChromaDB Backend](#7.1)**. For alternative vector stores and the conformance suite, see **[Alternative Backends: SQLite-Exact, pgvector, Qdrant, Milvus, Rust](#7.2)**.

Sources:
* [mempalace/backends/base.py:1-214]()
* [mempalace/backends/registry.py:1-172]()
* [mempalace/backends/embedding_wrapper.py:1-150]()

---

## Palace Operations Package (`mempalace/palace/`)

The `mempalace/palace/` package groups shared utilities for writing, locking, collection initialization, and closet index maintenance [mempalace/palace/__init__.py](). It coordinates safe concurrent access across miners, searchers, and MCP tools.

Concurrency control is managed via file-based locking (`mine_palace_lock`) using `fcntl` on POSIX systems and `msvcrt` on Windows to prevent race conditions during HNSW updates or bulk writes [mempalace/palace/palace_lock.py:1-145](). The package also handles SQLite integrity checks, FTS5 auto-healing, and duplicate detection during project mining [mempalace/palace/mined.py:1-140]().

Sources:
* [mempalace/palace/palace_lock.py:1-145]()
* [mempalace/palace/mined.py:1-140]()

---

## Configuration & Model Loading

Storage behavior, paths, and model parameters are controlled by `MempalaceConfig`, which implements a strict configuration resolution order (environment variables > project-level `mempalace.yaml` > user settings > built-in defaults) [mempalace/config.py](). 

Embedding generation and model pinning are managed via `embedding.py` and dedicated ONNX graph runtimes, ensuring that vector dimensions remain synchronized across database opens [mempalace/embedding.py]().

For details on configuration rules, see **[Configuration System](#7.3)**. For embedding pipelines, see **[Embeddings & Model Loading](#7.4)**.

Sources:
* [mempalace/config.py]()
* [mempalace/embedding.py]()

---

## Source Adapters

To ingest heterogeneous data sources (git repositories, chat transcripts, documents), MemPalace implements an extensible RFC 002 source adapter plugin architecture [mempalace/sources/base.py](). Adapters register via entry points, translating external formats into normalized text chunks and structured metadata records.

For details on building and invoking source adapters, see **[Source Adapter Plugin Framework](#7.5)**.

Sources:
* [mempalace/sources/base.py]()

---

## Architecture: Natural Language to Code Mapping

### Backend Resolution Flow
Mapping user intent and configuration states to concrete backend collections.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq[""Initialize Palace with Chroma""]
        EnvSetting[""Configure External Qdrant/PgVector""]
    end

    subgraph "Code Entity Space"
        Resolver["registry.py: resolve_backend_for_palace()"]
        GetBackend["registry.py: get_backend()"]
        ChromaFactory["ChromaBackend: get_collection()"]
        RemoteFactory["QdrantBackend / PgVectorBackend: get_collection()"]
        Wrapper["EmbeddingCollection: wrapper"]
    end

    UserReq --> Resolver
    EnvSetting --> Resolver
    Resolver --> GetBackend
    GetBackend -- ""if chroma"" --> ChromaFactory
    GetBackend -- ""if remote/explicit"" --> RemoteFactory
    RemoteFactory --> Wrapper
```
Sources:
* [mempalace/backends/registry.py:1-172]()
* [mempalace/backends/base.py:1-100]()
* [mempalace/backends/embedding_wrapper.py:144-183]()

### Concurrency and Locking Flow
Preventing data corruption and runaway write collisions during ingestion.

```mermaid
graph LR
    subgraph "Natural Language Space"
        MineAction[""Run mempalace mine""]
        ConcurrentWrite[""Concurrent MCP Tool Write""]
    end

    subgraph "Code Entity Space"
        LockModule["palace_lock.py: mine_palace_lock()"]
        LockError["palace_lock.py: MineAlreadyRunning"]
        CollectionUpsert["BaseCollection: upsert()"]
    end

    MineAction --> LockModule
    ConcurrentWrite --> LockModule
    LockModule -- ""If locked by another process"" --> LockError
    LockModule -- ""If lock acquired or re-entrant"" --> CollectionUpsert
```
Sources:
* [mempalace/palace/palace_lock.py:1-145]()
* [mempalace/backends/base.py:170-200]()

---

# Page: ChromaDB Backend

# ChromaDB Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mempalace/backends/chroma.py](mempalace/backends/chroma.py)
- [mempalace/backends/sqlite_exact.py](mempalace/backends/sqlite_exact.py)
- [mempalace/stored_text.py](mempalace/stored_text.py)
- [tests/test_backends.py](tests/test_backends.py)
- [tests/test_chroma_collection_lock.py](tests/test_chroma_collection_lock.py)
- [tests/test_hnsw_capacity.py](tests/test_hnsw_capacity.py)
- [tests/test_hnsw_payload_health.py](tests/test_hnsw_payload_health.py)
- [tests/test_palace_locks.py](tests/test_palace_locks.py)
- [tests/test_sqlite_exact_backend.py](tests/test_sqlite_exact_backend.py)
- [tests/test_stored_text.py](tests/test_stored_text.py)

</details>



The ChromaDB backend serves as the primary vector storage engine for MemPalace, providing semantic search capabilities and persistence for "drawers" (text chunks). It is implemented via a provider-agnostic adapter pattern, allowing the rest of the system to interact with a unified collection interface while ChromaDB handles embedding persistence, HNSW indexing, and similarity queries.

## Purpose & Scope
`ChromaBackend` manages local ChromaDB instances (`chromadb.PersistentClient`) within individual palaces (`palace_path`). It wraps collections in `ChromaCollection`, which enforces strict metadata invariants, write locking, safe binary serialization, and blob sequence ID migrations.

Sources: `[mempalace/backends/chroma.py:1-100]()`, `[tests/test_backends.py:1-40]()`

## Architecture & Initialization Flow
MemPalace abstracts storage through a factory pattern located in `mempalace.backends`. This ensures that high-level operations like mining and searching are decoupled from the specific implementation details of the vector database.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Palace Directory (palace_path)"]
        B["Drawer Ingestion Payload"]
    end

    subgraph "Code Entity Space"
        C["ChromaBackend._client()"]
        D["ChromaBackend.get_collection()"]
        E["_fix_blob_seq_ids()"]
        F["_fix_missing_collection_type()"]
        G["ChromaCollection.upsert()"]
    end

    subgraph "Storage Backends"
        H["chromadb.PersistentClient"]
        I["chroma.sqlite3 (Metadata/Embeddings)"]
        J["HNSW Segment Directory"]
    end

    A --> C
    C --> H
    H --> I
    H --> J
    D --> E
    D --> F
    E --> I
    F --> I
    B --> G
    G --> H
```
Sources: `[mempalace/backends/chroma.py:1-150]()`, `[tests/test_backends.py:150-180]()`

## Preflight Fixes & Schema Integrity
When opening or inspecting a collection, the backend executes critical preflight migrations to fix historical database inconsistencies:
*   **Blob Sequence IDs**: ChromaDB requires binary BLOB sequence IDs. `_fix_blob_seq_ids` scans the `embeddings` table and converts legacy string `seq_id` values to binary blobs `[tests/test_backends.py:23-33]()`.
*   **Missing Collection Type**: Ensures collection classification metadata is present in `chroma.sqlite3` (`_fix_missing_collection_type`) `[tests/test_backends.py:28]()`.
*   **Telemetry Opt-Out**: Explicitly configures `anonymized_telemetry=False` on every `PersistentClient` initialization to prevent data leakage and telemetry noise `[mempalace/backends/chroma.py:93-100]()`, `[tests/test_backends.py:159-180]()`.

Sources: `[mempalace/backends/chroma.py:50-67]()`, `[tests/test_backends.py:23-34]()`

## HNSW Quarantine, Capacity, and Bloat Checks
MemPalace implements several safety mechanisms to prevent common ChromaDB/HNSW failure modes, particularly the "link_lists.bin bloat" where the index file grows disproportionately to the data.

### Integrity Probes and Ratio Checks
*   **Link-to-Data Ratio**: `_hnsw_link_to_data_ratio` measures `link_lists.bin` relative to `data_level0.bin`. If the ratio exceeds `_HNSW_LINK_TO_DATA_MAX_RATIO` (10.0), the segment is flagged as bloated or corrupt `[mempalace/backends/chroma.py:102-110]()`, `[mempalace/backends/chroma.py:164-189]()`.
*   **Binary Header Parsing**: `_read_hnsw_binary_header` inspects `header.bin` for version markers, element counts, and impossible element counts (`_hnsw_binary_header_has_impossible_counts`) `[mempalace/backends/chroma.py:118-162]()`.
*   **Capacity & Quarantine**: `quarantine_stale_hnsw` detects corrupted or dangerously desynchronized HNSW segments and safely renames them to `.drift-` or `.invalid-` prefixed directories, allowing clean fallback or automatic rebuilding `[tests/test_hnsw_payload_health.py:60-90]()`.

```mermaid
graph TD
    subgraph "HNSW Segment Validation"
        S1["Segment Directory Found"]
        S2["_hnsw_link_to_data_ratio()"]
        S3["Ratio > 10.0x?"]
        S4["_hnsw_metadata_marker_intact()"]
        S5["Quarantine Segment (.drift / .invalid)"]
        S6["Segment Loaded Successfully"]
    end

    S1 --> S2
    S2 --> S3
    S3 -- "Yes" --> S5
    S3 -- "No" --> S4
    S4 -- "Missing/Truncated" --> S5
    S4 -- "Intact" --> S6
```
Sources: `[mempalace/backends/chroma.py:102-193]()`, `[tests/test_hnsw_payload_health.py:29-115]()`

## Locking & Concurrency Protection
To prevent multi-threaded HNSW corruption during concurrent ingestion and MCP write sessions, mutations are strictly serialized using `mine_palace_lock` `[tests/test_palace_locks.py:1-28]()`, `[tests/test_chroma_collection_lock.py:1-24]()`.

*   **ChromaCollection Mutating Wrapper**: Methods like `add()`, `upsert()`, `update()`, and `delete()` in `ChromaCollection` wrap all operations with `mine_palace_lock(palace_path)` `[tests/test_chroma_collection_lock.py:136-179]()`.
*   **Process-Wide Reentrancy**: Locks are reentrant across threads in the same process (supporting multi-threaded servers like `ThreadingHTTPServer`) while safely raising `MineAlreadyRunning` across different operating system processes `[tests/test_palace_locks.py:81-118]`, `[tests/test_chroma_collection_lock.py:136-179]()`.

Sources: `[tests/test_palace_locks.py:1-186]()`, `[tests/test_chroma_collection_lock.py:1-186]()`

## Lexical Search & Stored Text Encoding
The backend handles arbitrary text safely through `mempalace.stored_text` to prevent PostgreSQL or SQLite NUL-byte and surrogate corruption issues `[mempalace/stored_text.py:1-45]()`.

*   **Reversible Encoding**: `encode_record()` and `decode_record()` escape NUL bytes and lone surrogates using a special prefix (`\x01mpesc:`) and track them with a metadata flag (`_mempalace_escaped`) `[mempalace/stored_text.py:102-120]()`, `[mempalace/stored_text.py:169-176]()`.
*   **Lexical Search**: Combines Chroma's underlying SQLite FTS5 table with BM25 score calculations (`bm25_scores`) to provide hybrid ranking `[mempalace/backends/chroma.py:23]()`, `[tests/test_stored_text.py:111-112]()`.

Sources: `[mempalace/stored_text.py:1-191]`, `[tests/test_stored_text.py:1-177]()`

## Known Issues & Operational Considerations
1.  **HNSW Link-List Bloat**: Frequent small upserts can cause `link_lists.bin` to expand excessively. The backend's ratio checks automatically detect this and prompt repairs `[mempalace/backends/chroma.py:102-110]()`.
2.  **Telemetry Suppression**: Posthog and Chroma telemetry are explicitly disabled to guarantee local-first operation and prevent stderr log noise `[mempalace/backends/chroma.py:93-100]()`.
3.  **Cross-Platform File Locks**: File locking relies on `fcntl` (Unix) and `msvcrt` (Windows), requiring appropriate environment isolation during parallel test suites `[tests/test_palace_locks.py:21-23]()`.

Sources: `[mempalace/backends/chroma.py:1-100]()`, `[tests/test_palace_locks.py:1-30]()`

---

# Page: Alternative Backends: SQLite-Exact, pgvector, Qdrant, Milvus, Rust

# Alternative Backends: SQLite-Exact, pgvector, Qdrant, Milvus, Rust

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/mempalace-cli/Cargo.toml](crates/mempalace-cli/Cargo.toml)
- [crates/mempalace-cli/src/main.rs](crates/mempalace-cli/src/main.rs)
- [crates/mempalace-core/Cargo.toml](crates/mempalace-core/Cargo.toml)
- [crates/mempalace-core/src/lib.rs](crates/mempalace-core/src/lib.rs)
- [crates/mempalace-py/src/lib.rs](crates/mempalace-py/src/lib.rs)
- [mempalace/backends/_inproc_sqlite.py](mempalace/backends/_inproc_sqlite.py)
- [mempalace/backends/_sidecar.py](mempalace/backends/_sidecar.py)
- [mempalace/backends/base.py](mempalace/backends/base.py)
- [mempalace/backends/chroma.py](mempalace/backends/chroma.py)
- [mempalace/backends/embedding_wrapper.py](mempalace/backends/embedding_wrapper.py)
- [mempalace/backends/milvus.py](mempalace/backends/milvus.py)
- [mempalace/backends/pgvector.py](mempalace/backends/pgvector.py)
- [mempalace/backends/qdrant.py](mempalace/backends/qdrant.py)
- [mempalace/backends/rust_exact.py](mempalace/backends/rust_exact.py)
- [mempalace/backends/sqlite_exact.py](mempalace/backends/sqlite_exact.py)
- [tests/_backend_conformance.py](tests/_backend_conformance.py)
- [tests/test_backend_conformance.py](tests/test_backend_conformance.py)
- [tests/test_backends.py](tests/test_backends.py)
- [tests/test_corrupt_state.py](tests/test_corrupt_state.py)
- [tests/test_embedder_identity.py](tests/test_embedder_identity.py)
- [tests/test_embedding_wrapper.py](tests/test_embedding_wrapper.py)
- [tests/test_inproc_sqlite_locks.py](tests/test_inproc_sqlite_locks.py)
- [tests/test_milvus_backend.py](tests/test_milvus_backend.py)
- [tests/test_new_palace_identity.py](tests/test_new_palace_identity.py)
- [tests/test_pgvector_backend.py](tests/test_pgvector_backend.py)
- [tests/test_qdrant_backend.py](tests/test_qdrant_backend.py)
- [tests/test_qdrant_bulk_metadata_scroll.py](tests/test_qdrant_bulk_metadata_scroll.py)
- [tests/test_rust_exact_backend.py](tests/test_rust_exact_backend.py)
- [tests/test_sqlite_exact_backend.py](tests/test_sqlite_exact_backend.py)
- [tests/test_wal_helper_snapshot_regressions.py](tests/test_wal_helper_snapshot_regressions.py)

</details>



This page covers the non-Chroma storage backends supported by MemPalace, including the local correctness backend (`SQLiteExactBackend`), remote service adapters (`PgVectorBackend`, `QdrantBackend`, `MilvusBackend`), the native Rust-backed exact store (`RustExactBackend`), the `EmbeddingCollection` adapter wrapper, and the backend conformance test suite.

---

## 1. SQLiteExactBackend: Local Correctness & FTS5

The `SQLiteExactBackend` implementation (`[mempalace/backends/sqlite_exact.py:1-2139]()`) is a local-first correctness backend optimized for precise cosine similarity and integrated lexical search via SQLite FTS5. Unlike ANN backends that approximate neighbor search, this backend stores vectors as raw `float32` blobs and computes exact cosine distance over matching collection rows.

### Architecture & Data Flow

When executing an unfiltered query, the backend computes exact scores using vectorized NumPy operations over the embedding column, hydrates the top-$k$ documents, and caches the score matrix on the open handle to avoid redundant blob reads across consecutive searches (`[mempalace/backends/sqlite_exact.py:1-10]()`). 

To support concurrent readers and immutable snapshots (such as when running daemon services or hub clients), the SQLite database maintains an internal write generation counter inside the `meta` table (`[mempalace/backends/sqlite_exact.py:58-75]()`).

```mermaid
graph TD
    A["QueryText / Vector"] --> B["SQLiteExactBackend.query"]
    B --> C["_as_vector_array"]
    C --> D["SqliteExactCollection"]
    D --> E["Exact Cosine Distance (NumPy)"]
    D --> F["FTS5 Lexical Search"]
    E --> G["QueryResult / LexicalResult"]
    F --> G

    sub5["Sources: mempalace/backends/sqlite_exact.py"]
```
Sources: `mempalace/backends/sqlite_exact.py`

---

## 2. EmbeddingCollection Wrapper

MemPalace's explicit-vector backends (`pgvector`, `milvus`, `sqlite_exact`, `rust_exact`) rely on the `EmbeddingCollection` wrapper class (`[mempalace/backends/embedding_wrapper.py:144-183]()`). 

### Role and Implementation

`EmbeddingCollection` intercepts write and query calls on backends opting into the `requires_explicit_embeddings` capability. Core callers continue passing text strings (`documents=` and `query_texts=`), and the wrapper automatically invokes local embedding functions (`[mempalace/backends/embedding_wrapper.py:59-102]()`) to compute vector representations before delegating the batch down to the underlying backend collection.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        N1["User Query Texts"]
        N2["Raw Documents & Metadatas"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        W1["EmbeddingCollection (embedding_wrapper.py:144)"]
        W2["_embed_texts (embedding_wrapper.py:59)"]
        W3["BaseCollection (base.py)"]
        B1["PgVectorBackend (pgvector.py)"]
        B2["SQLiteExactBackend (sqlite_exact.py)"]
    end

    N1 --> W1
    N2 --> W1
    W1 --> W2
    W2 --> W3
    W3 --> B1
    W3 --> B2

    subSources["Sources: mempalace/backends/embedding_wrapper.py, mempalace/backends/base.py"]
```
Sources: `mempalace/backends/embedding_wrapper.py`, `mempalace/backends/base.py`

---

## 3. Remote Adapters: pgvector, Qdrant, Milvus

Remote and external-service backends share common conventions including marker files, namespace isolation, and filter pushdown engines.

### PgVectorBackend
The PostgreSQL adapter (`[mempalace/backends/pgvector.py:1-1763]()`) utilizes `psycopg` and the `pgvector` extension. It implements table-per-namespace/palace isolation and pushes equality, `$in`, and `$nin` operators into JSONB containment expressions while falling back to Python-side evaluation for complex operations (`[mempalace/backends/pgvector.py:105-163]()`). It drops a marker file named `pgvector_backend.json` into the palace directory.

### QdrantBackend
The Qdrant adapter (`[mempalace/backends/qdrant.py:1-1233]()`) interfaces with Qdrant REST APIs. It maps document IDs to UUIDv5 points (`[mempalace/backends/qdrant.py:78-80]()`), implements scroll paging (`[mempalace/backends/qdrant.py:63-75]()`), and writes a `qdrant_backend.json` marker file.

### MilvusBackend
The Milvus adapter (`[mempalace/backends/milvus.py:1-1187]()`) uses the modern `pymilvus.MilvusClient` API. By default, local palaces spin up a Milvus Lite database at `<palace>/milvus.db` (`[mempalace/backends/milvus.py:55-56]()`) and record a `milvus_backend.json` marker file upon initialization. It translates portable metadata filters into Milvus expression strings (`[mempalace/backends/milvus.py:167-172]()`).

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Filter & Search Requests"]
        Req["Metadata Where Clause & Vector"]
    end

    subgraph CodeEntitySpace ["Backend Adapters & Pushdown"]
        Req --> PG["PgVectorBackend (pgvector.py:133)"]
        Req --> QD["QdrantBackend (qdrant.py)"]
        Req --> MV["MilvusBackend (milvus.py:167)"]
        
        PG --> SQL["JSONB Containment / <=> Operator"]
        QD --> REST["Qdrant REST /points/search"]
        MV --> MFilter["Milvus Expression Parser"]
    end

    subSources["Sources: mempalace/backends/pgvector.py, mempalace/backends/qdrant.py, mempalace/backends/milvus.py"]
```
Sources: `mempalace/backends/pgvector.py`, `mempalace/backends/qdrant.py`, `mempalace/backends/milvus.py`

---

## 4. Rust-Exact Backend (`rust_exact`)

The `RustExactBackend` (`[mempalace/backends/rust_exact.py]`) delegates high-performance exact vector distance calculations and memory index operations to the PyO3 native Rust extensions located in the workspace (`[crates/mempalace-core/src/lib.rs]()`, `[crates/mempalace-py/src/lib.rs]()`). It adheres to the same storage and isolation contracts as `SQLiteExactBackend` while leveraging compiled native loops for vector similarity metrics.

Sources: `mempalace/backends/rust_exact.py`, `crates/mempalace-core/src/lib.rs`, `crates/mempalace-py/src/lib.rs`

---

## 5. Backend Conformance Suite

MemPalace maintains a backend conformance suite (`[tests/_backend_conformance.py]()`, `[tests/test_backend_conformance.py]()`) to guarantee that all storage backends enforce uniform isolation, write validation, and filtering behavior.

### Conformance Assertions
Every compliant backend (local or remote) must pass tests covering:
1. **Cross-Palace Partition Isolation**: Records written to one `PalaceRef.id` must never bleed into another palace handled by the same backend instance (`[tests/test_backend_conformance.py:29-43]()`).
2. **Missing ID Updates**: `update` operations must skip missing document IDs rather than inadvertently creating records (`[tests/test_backend_conformance.py:45-55]()`).
3. **Where Filter Compliance**: Standardized query filters (`$and`, `$in`, `$gte`, etc.) must return identical result sets across backends (`[tests/test_backend_conformance.py:57-67]()`).
4. **Batch Write Validation**: Discrepant column lengths in write batches must raise validation errors and roll back entirely (`[tests/test_backend_conformance.py:69-79]()`).

Sources: `tests/_backend_conformance.py`, `tests/test_backend_conformance.py`

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/rfcs/002-source-adapter-plugin-spec.md](docs/rfcs/002-source-adapter-plugin-spec.md)
- [landing/index.html](landing/index.html)
- [landing/mempalace_logo.png](landing/mempalace_logo.png)
- [mempalace/config.py](mempalace/config.py)
- [mempalace/fsio.py](mempalace/fsio.py)
- [tests/test_config.py](tests/test_config.py)
- [tests/test_config_palace_path.py](tests/test_config_palace_path.py)
- [tests/test_config_unreadable_rewrite.py](tests/test_config_unreadable_rewrite.py)
- [tests/test_fsio.py](tests/test_fsio.py)
- [tests/test_known_entities_registry.py](tests/test_known_entities_registry.py)
- [tests/test_source_decode.py](tests/test_source_decode.py)
- [website/.vitepress/theme/index.ts](website/.vitepress/theme/index.ts)
- [website/.vitepress/theme/style.css](website/.vitepress/theme/style.css)
- [website/bun.lock](website/bun.lock)
- [website/concepts/agents.md](website/concepts/agents.md)
- [website/concepts/contradiction-detection.md](website/concepts/contradiction-detection.md)
- [website/guide/configuration.md](website/guide/configuration.md)

</details>



The MemPalace configuration system manages environment variables, persistent configuration files, XDG-compliant path resolution, and system defaults to provide a consistent execution environment for the MCP server and CLI. It includes strict input validation, sanitization validators, wing name normalization, and compatibility rules tracked across upgrades.

## MempalaceConfig & Resolution Order

The `MempalaceConfig` class (defined in `mempalace/config.py`) serves as the central authority for system settings. It enforces a strict priority order when resolving configuration values:

$$\text{Environment Variables} > \text{Config File } (\sim/\text{.mempalace/config.json}) > \text{Hardcoded Defaults}$$

- **Environment Variables**: Overrule file-based settings for dynamic overrides (e.g., `MEMPALACE_PALACE_PATH`, `MEMPALACE_BACKEND`, `MEMPALACE_EMBEDDING_DEVICE`).
- **Config File**: Located at `~/.mempalace/config.json` (or resolved via XDG configuration paths), storing user preferences such as `collection_name`, `people_map`, and backend credentials.
- **Defaults**: Fallback constants defined in core modules (`DEFAULT_PALACE_PATH`, `DEFAULT_COLLECTION_NAME`).

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        ENV_VAR["Environment Variables"]
        CFG_FILE["Configuration File (~/.mempalace/config.json)"]
        DEF_VAL["System Defaults"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        INIT["MempalaceConfig.__init__()"]
        PROP_PALACE["MempalaceConfig.palace_path"]
        PROP_BACKEND["MempalaceConfig.backend"]
        PROP_EMBED["MempalaceConfig.embedding_device"]
    end

    ENV_VAR -->|Priority 1| PROP_PALACE
    ENV_VAR -->|Priority 1| PROP_BACKEND
    ENV_VAR -->|Priority 1| PROP_EMBED
    CFG_FILE -->|Priority 2| INIT
    DEF_VAL -->|Priority 3| PROP_PALACE
    DEF_VAL -->|Priority 3| PROP_EMBED

    INIT --> PROP_PALACE
    INIT --> PROP_BACKEND
    INIT --> PROP_EMBED
```
Sources: [mempalace/config.py:4-18](), [tests/test_config.py:28-89]()

## Wing Name Normalization & Aliases

MemPalace enforces a single slug rule for project wings across all tools (`init`, miners, hooks, and diaries) so that a project lands in one wing regardless of which harness filed it [CHANGELOG.md:82-88]().

- **`normalize_wing_name(name)`**: Lower-cases the input, replaces spaces and hyphens with underscores `_`, strips characters rejected by `sanitize_name`, collapses consecutive dots, and trims edge separators [mempalace/config.py:51-67]().
- **`wing_aliases(wing, known)`**: Generates historical variants and spellings for backward compatibility with older miners and hooks (e.g., Cursor slug rules, hyphenated forms, and `wing_<user>` workstation wings) [mempalace/config.py:81-121]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        RAW_NAME["Project Name / Folder ('Cafe Notes')"]
    end

    subgraph CodeEntitySpace ["Slug & Alias Engine"]
        NORM["normalize_wing_name()"]
        CUR["_cursor_wing_slug()"]
        ALIASES["wing_aliases()"]
    end

    RAW_NAME -->|Input| NORM
    NORM -->|Slug ('café_notes')| ALIASES
    NORM -->|Base slug| CUR
    CUR -->|Legacy variant| ALIASES
    ALIASES -->|Expanded spellings list| STORAGE[(Palace Search Filter)]
```
Sources: [CHANGELOG.md:82-105](), [mempalace/config.py:51-121]()

## Input Validation & Sanitization

MemPalace enforces strict validation on names (wings, rooms, entities), temporal data, and content to prevent path traversal and database corruption [mempalace/config.py:31-172]().

### Name and Value Sanitizers
- **`sanitize_name()`**: Validates wing, room, or entity names. Blocks path traversal (`..`, `/`, `\`), null bytes (`\x00`), checks against `_SAFE_NAME_RE`, and enforces a length cap of `MAX_NAME_LENGTH` (128 characters) [mempalace/config.py:36-38](), [mempalace/config.py:124-149]().
- **`sanitize_kg_value()`**: Permissive validator for knowledge-graph subject/object values, allowing punctuation common in natural text while blocking null bytes and over-length strings [mempalace/config.py:152-172]().
- **`strip_lone_surrogates()`**: Replaces lone UTF-16 surrogates (`U+D800`–`U+DFFF`) with `U+FFFD` so incoming Unicode strings remain legal UTF-8 and avoid crashes in ChromaDB or SQLite operations [mempalace/config.py:39-48]().

Sources: [mempalace/config.py:31-172]()

## Storage Backends & Project Configuration

Global configuration interacts with pluggable backend selection and project-level overrides [website/guide/configuration.md:31-62]().

| Backend | Mode | Install Requirements | Namespaces | Configure With |
| :--- | :--- | :--- | :--- | :--- |
| `chroma` _(default)_ | Local (embedded) | Bundled | – | _(none)_ [website/guide/configuration.md:41]() |
| `sqlite_exact` | Local (exact) | Bundled | – | _(none)_ [website/guide/configuration.md:42]() |
| `milvus` | Local Lite / Server | `mempalace[milvus]` | ✓ | `MEMPALACE_MILVUS_URI` [website/guide/configuration.md:43]() |
| `qdrant` | Server (REST) | Bundled | ✓ | `MEMPALACE_QDRANT_URL` [website/guide/configuration.md:44]() |
| `pgvector` | Server (Postgres) | `mempalace[pgvector]` | ✓ | `MEMPALACE_PGVECTOR_DSN` [website/guide/configuration.md:45]() |

### Project Configuration (`mempalace.yaml`)
Projects can override global defaults using a local `mempalace.yaml` file, specifying local wing bindings, custom room definitions, and Palace path pointers [website/guide/configuration.md:108-121](). When sharing a remote database across multiple developer machines using `pgvector`, setting `MEMPALACE_PGVECTOR_SHARED_NAMESPACE` ensures all nodes resolve identical table names [website/guide/configuration.md:112-128]().

Sources: [website/guide/configuration.md:31-143]()

## Upgrade Notes & Version Compatibility

Tracked via `CHANGELOG.md`, recent architectural enhancements impose specific compatibility constraints:
- **Python Version**: MemPalace requires Python 3.10 or newer [CHANGELOG.md:23-27]().
- **Timestamp Standardization**: Drawer `filed_at` and stored timestamps are strictly UTC with explicit offsets (`+00:00`) [CHANGELOG.md:35-37]().
- **Interpreter Selection**: Hook wrappers honor `MEMPAL_PYTHON`, falling back systematically to `mempalace`, `python3`, and `python` [CHANGELOG.md:107-113]().

Sources: [CHANGELOG.md:13-113]()

---

# Page: Embeddings & Model Loading

# Embeddings & Model Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mempalace/closet_llm.py](mempalace/closet_llm.py)
- [mempalace/corpus_origin.py](mempalace/corpus_origin.py)
- [mempalace/embedding.py](mempalace/embedding.py)
- [mempalace/embeddinggemma2.py](mempalace/embeddinggemma2.py)
- [mempalace/llm_client.py](mempalace/llm_client.py)
- [mempalace/llm_refine.py](mempalace/llm_refine.py)
- [mempalace/stored_text.py](mempalace/stored_text.py)
- [tests/test_closet_llm.py](tests/test_closet_llm.py)
- [tests/test_embedding.py](tests/test_embedding.py)
- [tests/test_embedding_api.py](tests/test_embedding_api.py)
- [tests/test_embedding_guards.py](tests/test_embedding_guards.py)
- [tests/test_embeddinggemma.py](tests/test_embeddinggemma.py)
- [tests/test_hnsw_capacity.py](tests/test_hnsw_capacity.py)
- [tests/test_hnsw_payload_health.py](tests/test_hnsw_payload_health.py)
- [tests/test_llm_client.py](tests/test_llm_client.py)
- [tests/test_llm_refine.py](tests/test_llm_refine.py)
- [tests/test_stored_text.py](tests/test_stored_text.py)

</details>



## Purpose and Scope

This page documents the embedding subsystem and model loading architecture in MemPalace (`mempalace/embedding.py`, `mempalace/embeddinggemma2.py`, and `mempalace/stored_text.py`). MemPalace provides a pluggable, hardware-accelerated embedding function factory that yields either local ONNX/PyTorch models or OpenAI-compatible remote endpoints. It ensures strict embedding model pinning, hardware accelerator safety guards, embedder identity tracking, and robust string serialization via `stored_text.py` to prevent vector corruption, NUL injection, and surrogate encoding errors across heterogeneous storage backends.

Sources: `mempalace/embedding.py:1-55](), [mempalace/stored_text.py:1-33]()`

---

## 1. Local Embedding Model Selection & Hardware Acceleration

The embedding function factory resolves model selection via `MEMPALACE_EMBEDDING_MODEL` or `embedding_model` configuration keys. Three primary local configurations exist alongside remote API options:

*   `minilm`: `all-MiniLM-L6-v2` (384-dim, English-only, ChromaDB default).
*   `embeddinggemma`: `onnx-community/embeddinggemma-300m-ONNX` (q8), 384-dim via Matryoshka representation learning, multilingual (100+ languages). Lazy-downloaded from Hugging Face.
*   `embeddinggemma2`: Runs on PyTorch rather than ONNX Runtime, supporting custom dimensions and multimodal inputs.
*   `openai-compat`: Delegates to any OpenAI-compatible `/v1/embeddings` endpoint.

Hardware acceleration is resolved via `MEMPALACE_EMBEDDING_DEVICE` or `embedding_device` configuration keys (`auto`, `cpu`, `cuda`, `coreml`, `dml`).

### Accelerator Safety Guards and Denylists

The module implements strict provider denylists and serialization rules to prevent hardware bugs from silently corrupting vector indexes:

*   `_AUTO_PROVIDER_DENYLIST`: Prevents `auto` device selection from picking `CoreMLExecutionProvider` for `embeddinggemma`, as CoreML produces NaN or zero vectors on quantized Gemma graphs without raising errors [mempalace/embedding.py:147-149]().
*   `_SERIAL_RUN_PROVIDERS`: Serializes concurrent `run()` calls for providers like `DmlExecutionProvider` that do not support concurrent execution on a single session [mempalace/embedding.py:157-157]().

```mermaid
Title: "Embedding Model Resolution & Hardware Pipeline"
graph TD
    A["User Config: MEMPALACE_EMBEDDING_MODEL"] --> B{"Model Type?"}
    B -->|"minilm"| C["MiniLM ONNX Runtime"]
    B -->|"embeddinggemma"| D["EmbeddinggemmaONNX (ONNX)"]
    B -->|"embeddinggemma2"| E["Embeddinggemma2 (PyTorch)"]
    B -->|"openai-compat"| F["OpenAICompatEmbeddingFunction"]
    
    C --> G["Device Resolution: MEMPALACE_EMBEDDING_DEVICE"]
    D --> G
    
    G --> H{"Device == auto?"}
    H -->|Yes| I["Check _AUTO_PROVIDER_DENYLIST"]
    I --> J["Select CUDA ▸ CoreML ▸ DML ▸ CPU"]
    H -->|No| K["Force Requested Provider"]
    
    J --> L["Return ChromaDB-compatible EmbeddingFunction"]
    K --> L
```
Sources: `mempalace/embedding.py:1-159](), [tests/test_embedding.py:14-34]()`

---

## 2. Embedding API Guards & Remote Backends

When `MEMPALACE_EMBEDDING_MODEL` is set to `openai-compat`, MemPalace uses `OpenAICompatEmbeddingFunction` to communicate with local or remote `/v1/embeddings` endpoints [tests/test_embedding_api.py:1-160]().

*   **Batching**: Inputs are chunked into batches (bounded by `_EF_API_BATCH = 64`) to prevent payload size rejections [tests/test_embedding_api.py:136-143]().
*   **L2 Normalization**: Vectors returned by the remote endpoint are L2-normalized so cosine similarity searches function correctly across backends.
*   **Response Alignment**: Responses are re-sorted by their returned `index` field to handle out-of-order server responses [tests/test_embedding_api.py:110-118]().
*   **Privacy & Egress Safeguards**: Endpoint URLs are validated against `endpoint_is_local()` from `llm_client.py`. Egress of embeddings to non-local endpoints logs an explicit privacy warning [tests/test_embedding_api.py:71-81]().

Sources: `mempalace/embedding.py:24-33](), [tests/test_embedding_api.py:1-172]()`

---

## 3. Embedder Identity Sidecars & Model Pinning

Changing embedding models invalidates an existing vector space because dimensions and vector topologies differ. MemPalace implements strict model pinning and identity checks via `get_embedder_identity()` [tests/test_embedding.py:14-34]().

| Method / Property | Role |
| :--- | :--- |
| `get_embedder_identity()` | Returns a data structure containing `model_name`, `dimension`, and `modalities`. |
| `current_model_name()` | Evaluates active configuration to catch un-migrated workspace mismatches. |
| `UnknownEmbeddingModelError` | Raised on model name typos (e.g., `embeddinggemma2` vs `embeddinggemm2`) with edit-distance suggestions, preventing accidental fallback to `minilm` which would corrupt vector spaces [tests/test_embedding.py:91-127](). |

Sources: `mempalace/embedding.py:1-55](), [tests/test_embedding.py:14-127]()`

---

## 4. Stored Text Handling (`stored_text.py`)

Different database backends (ChromaDB, Postgres/pgvector, SQLite) impose strict constraints on string contents: Postgres rejects NUL bytes (`\x00`), lone Unicode surrogates cannot be UTF-8 encoded, and raw NUL bytes corrupt Chroma's internal FTS5 index [mempalace/stored_text.py:1-33]().

`stored_text.py` implements a unified reversible encoding policy:

*   **Escape Prefix**: Strings containing NUL bytes, lone surrogates, or strings already starting with `\x01mpesc:` are escaped using backslash notation and prepended with `\x01mpesc:` [mempalace/stored_text.py:40-79]().
*   **Metadata Flagging**: Encoded records carry an internal metadata marker `_mempalace_escaped` (`FLAG = "_mempalace_escaped"`). Read paths decode only flagged records [mempalace/stored_text.py:40-45]().
*   **API Boundary Sanitization**: Internal inter-process serialization (`dumps_internal`) preserves lone surrogates, whereas client-facing responses (`dumps_client`) replace them with replacement characters (`U+FFFD`) to satisfy strict JSON parsers [mempalace/stored_text.py:24-33]().

```mermaid
Title: "Stored Text Encoding/Decoding Pipeline"
graph TD
    A["Raw Document & Metadata"] --> B{"Contains NUL or Lone Surrogate?"}
    B -->|Yes| C["Prepend _PREFIX (\x01mpesc:)"]
    C --> D["Escape Special Chars via _ESCAPE.sub"]
    D --> E["Inject Metadata Flag: _mempalace_escaped = 1"]
    B -->|No| F["Pass-through Raw String"]
    
    E --> G["Backend Storage (Chroma / SQLite / Postgres)"]
    F --> G
    
    G --> H["Read Request"]
    H --> I{"Metadata carries _mempalace_escaped?"}
    I -->|Yes| J["Unescape via _UNESCAPE.sub"]
    I -->|No| K["Return Raw String"]
    J --> L["Strip Flag from Metadata & Return Clean Data"]
    K --> L
```
Sources: `mempalace/stored_text.py:1-191](), [tests/test_stored_text.py:1-50]()`

---

# Page: Source Adapter Plugin Framework

# Source Adapter Plugin Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [MISSION.md](MISSION.md)
- [docs/rfcs/002-source-adapter-plugin-spec.md](docs/rfcs/002-source-adapter-plugin-spec.md)
- [docs/schema.sql](docs/schema.sql)
- [mempalace/fsio.py](mempalace/fsio.py)
- [mempalace/sources/__init__.py](mempalace/sources/__init__.py)
- [mempalace/sources/base.py](mempalace/sources/base.py)
- [mempalace/sources/context.py](mempalace/sources/context.py)
- [mempalace/sources/registry.py](mempalace/sources/registry.py)
- [mempalace/sources/transforms.py](mempalace/sources/transforms.py)
- [tests/test_cli_source_adapters.py](tests/test_cli_source_adapters.py)
- [tests/test_config_unreadable_rewrite.py](tests/test_config_unreadable_rewrite.py)
- [tests/test_fsio.py](tests/test_fsio.py)
- [tests/test_known_entities_registry.py](tests/test_known_entities_registry.py)
- [tests/test_source_decode.py](tests/test_source_decode.py)
- [tests/test_sources.py](tests/test_sources.py)

</details>



## Purpose and Scope

The Source Adapter Plugin Framework (specified in RFC 002) establishes a formal contract for ingesting data into MemPalace from external sources—such as conversation transcripts, code repositories, document vaults, and communication channels—without coupling core mining logic to specific vendor formats [docs/rfcs/002-source-adapter-plugin-spec.md:1-11](). 

This architecture decouples the **read side** (where content comes from) from the **write side** (storage backends managed by RFC 001). Third-party developers can package and distribute adapters via entry points (e.g., `pip install mempalace-source-<name>`), enabling `mempalace mine --source <name>` to discover and execute them uniformly [docs/rfcs/002-source-adapter-plugin-spec.md:11-12]().

Sources: [docs/rfcs/002-source-adapter-plugin-spec.md:1-70]()

---

## 1. Core Abstractions: `BaseSourceAdapter` and Typed Records

The foundation of the framework resides in `mempalace/sources/base.py`, defining the abstract base class `BaseSourceAdapter` and structured data classes that represent items, metadata, and schema specifications [tests/test_sources.py:71-92]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    BSA["BaseSourceAdapter\n(mempalace.sources.base.BaseSourceAdapter)"] --> SR["SourceRef\n(mempalace.sources.base.SourceRef)"]
    BSA --> SIM["SourceItemMetadata\n(mempalace.sources.base.SourceItemMetadata)"]
    BSA --> DR["DrawerRecord\n(mempalace.sources.base.DrawerRecord)"]
    BSA --> AS["AdapterSchema\n(mempalace.sources.base.AdapterSchema)"]
    
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NL1["Abstract Adapter Contract"] --> BSA
        NL2["Source URI & Options"] --> SR
        NL3["Incremental Sync Item"] --> SIM
        NL4["Chunk Content & Metadata"] --> DR
        NL5["Declared Schema Spec"] --> AS
    end
```

### Key Classes
* `BaseSourceAdapter`: The abstract base class that concrete adapters must inherit [tests/test_sources.py:43-60](). Required methods include `ingest(self, *, source, palace)` and `describe_schema(self)`.
* `SourceRef`: Encapsulates the target URI, options, and credentials for a mining target [tests/test_sources.py:107-113]().
* `SourceItemMetadata`: Yielded by adapters during incremental sync to declare item versioning and skip unchanged assets [tests/test_sources.py:52-53]().
* `DrawerRecord`: Represents a discrete chunk of content emitted for storage into a drawer, carrying payload text, source file references, and chunk indices [tests/test_sources.py:53-53]().
* `AdapterSchema`: Declares structural fields and types supported by the adapter for enterprise filtering [tests/test_sources.py:56-59]().

Sources: [tests/test_sources.py:38-114](), [mempalace/sources/base.py:1-100]()

---

## 2. The Palace Context Facade (`PalaceContext`)

To prevent adapters from directly importing internal storage modules [mempalace/sources/context.py:1-14](), core provides a `PalaceContext` instance during execution of `BaseSourceAdapter.ingest(...)`.

```mermaid
graph TD
    subcode["Code Entity Space"]
    PC["PalaceContext\n(mempalace.sources.context.PalaceContext)"] --> UD["upsert_drawer()\n(mempalace.sources.context.PalaceContext.upsert_drawer)"]
    PC --> SCI["skip_current_item()\n(mempalace.sources.context.PalaceContext.skip_current_item)"]
    PC --> EM["emit()\n(mempalace.sources.context.PalaceContext.emit)"]
    PC --> DC["drawer_collection\n(_CollectionLike)"]
    PC --> KG["knowledge_graph\n(_KnowledgeGraphLike)"]

    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NL1["Mine Invocation Facade"] --> PC
        NL2["Store Drawer Content"] --> UD
        NL3["Skip Unchanged Items"] --> SCI
        NL4["Progress Callbacks"] --> EM
    end
```

### Key Functions and Protocols
* `PalaceContext`: A dataclass bundling access to `drawer_collection`, `knowledge_graph`, `palace_path`, and progress hooks [mempalace/sources/context.py:49-81]().
* `upsert_drawer(record: DrawerRecord)`: Normalizes metadata, attaches `adapter_name`, `adapter_version`, and computes source directory inode identity (`source_dir_ino`) via `source_directory_identity` before upserting into the backend collection [mempalace/sources/context.py:92-136]().
* `skip_current_item()`: Sets `_skip_requested` to signal the core mine loop that the current item is up-to-date [mempalace/sources/context.py:137-142]().
* `_CollectionLike` & `_KnowledgeGraphLike`: Structural protocols defining minimum required methods (`upsert`, `query`, `add_triple`, etc.) without strict concrete coupling [mempalace/sources/context.py:25-44]().

Sources: [mempalace/sources/context.py:1-153]()

---

## 3. Registry and Entry-Point Discovery

Adapters are discovered and managed through `mempalace/sources/registry.py`, supporting both explicit programmatic registration and Python entry-point mechanisms.

### Key Functions
* `register(name: str, adapter_cls)`: Registers a `BaseSourceAdapter` subclass under a unique namespace key [tests/test_sources.py:182-189]().
* `get_adapter(name: str)`: Resolves and caches an instantiated adapter instance [tests/test_sources.py:182-189]().
* `available_adapters()`: Scans registered adapters and setuptools entry points under the `mempalace.sources` group.
* `reset_adapters()`: Clears the internal registry and cached adapter instances for test isolation [tests/test_sources.py:63-68]().

Sources: [tests/test_sources.py:178-212](), [mempalace/sources/registry.py:1-100]()

---

## 4. Declared Transformations & Lossy Transform Recording

RFC 002 requires adapters to explicitly declare content transformations applied to raw source bytes [docs/rfcs/002-source-adapter-plugin-spec.md:58-60](). `mempalace/sources/transforms.py` supplies reference implementations for reserved transformations [mempalace/sources/transforms.py:1-22]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    T1["utf8_replace_invalid()\n(mempalace.sources.transforms.utf8_replace_invalid)"] --> T2["newline_normalize()\n(mempalace.sources.transforms.newline_normalize)"]
    T2 --> T3["whitespace_trim()\n(mempalace.sources.transforms.whitespace_trim)"]
    T3 --> T4["whitespace_collapse_internal()\n(mempalace.sources.transforms.whitespace_collapse_internal)"]

    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NL1["Raw Source Bytes"] --> T1
        NL2["Decoded Text (U+FFFD fallback)"] --> T2
        NL3["Normalized Endings (LF)"] --> T3
        NL4["Boundary & Internal Cleanup"] --> T4
    end
```

### Reserved Transformations
* `utf8_replace_invalid`: Decodes raw bytes to UTF-8, substituting malformed sequences with `U+FFFD` [mempalace/sources/transforms.py:47-53]().
* `newline_normalize`: Converts CRLF (`\r\n`) and bare CR (`\r`) line endings to LF (`\n`) [mempalace/sources/transforms.py:56-58]().
* `whitespace_trim`: Strips leading and trailing boundary whitespace [mempalace/sources/transforms.py:61-63]().
* `whitespace_collapse_internal`: Collapses runs of 3+ blank lines down to two [mempalace/sources/transforms.py:69-80]().
* Adapter-specific transforms (`strip_tool_chrome`, `tool_result_truncate`, `spellcheck_user`, etc.) act as identity shims unless overridden [mempalace/sources/transforms.py:115-154]().

Sources: [mempalace/sources/transforms.py:1-220](), [tests/test_sources.py:116-176]()

---

## 5. Media & Source Identity Handling

MemPalace preserves non-UTF-8 source encodings and tracks file modification times through robust utilities in `mempalace/fsio.py` [tests/test_source_decode.py:1-8]().

### Key Functions & Mechanisms
* `decode_source(raw: bytes)`: Determines text encoding (UTF-8, UTF-8-BOM, UTF-8 with surrogateescape for stray bytes, or legacy Windows-1252) and returns `(text, encoding_name)` [tests/test_source_decode.py:31-55]().
* `encode_source(text: str, encoding: str)`: Reverses the decoding process to achieve byte-for-byte round-trip fidelity [tests/test_source_decode.py:84-88]().
* `encoding_metadata(encoding: str)`: Appends `source_encoding` keys to drawer metadata when non-standard encodings are detected [tests/test_source_decode.py:116-118]().

Sources: [tests/test_source_decode.py:1-187](), [mempalace/fsio.py:1-200]()

---

## 6. CLI Surface and Execution Flow

The CLI integrates source adapters into the `mempalace mine` command [tests/test_cli_source_adapters.py:1-2](). Users select adapters via `--source <adapter_name>` [tests/test_cli_source_adapters.py:181-202]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    CM["cmd_mine()\n(mempalace.cli.cmd_mine)"] --> GA["get_adapter()\n(mempalace.sources.registry.get_adapter)"]
    GA --> PC["PalaceContext\n(mempalace.sources.context.PalaceContext)"]
    PC --> ING["adapter.ingest()\n(BaseSourceAdapter.ingest)"]
    ING --> UD["context.upsert_drawer()\n(PalaceContext.upsert_drawer)"]
    UD --> BC["drawer_collection.upsert()\n(BaseCollection.upsert)"]

    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NL1["CLI Mine Invocation"] --> CM
        NL2["Resolve Adapter"] --> GA
        NL3["Initialize Palace Facade"] --> PC
        NL4["Execute Ingest Generator"] --> ING
        NL5["Persist Drawers & Metadata"] --> UD
    end
```

### Execution Behavior
* **Adapter Resolution**: If `--source` is specified, the CLI fetches the registered adapter [tests/test_cli_source_adapters.py:181-202](). Unknown adapters trigger a clean `SystemExit(2)` [tests/test_cli_source_adapters.py:204-210]().
* **Palace Context Injection**: The core runner wraps the target collection and knowledge graph into a `PalaceContext`, executing the adapter generator and ensuring proper resource cleanup [tests/test_cli_source_adapters.py:181-202]().
* **Writer Lease Contention**: Concurrent writer locks are handled gracefully, converting resource contention exceptions into clean CLI outputs without traceback dumps [tests/test_cli_source_adapters.py:215-220]().

Sources: [tests/test_cli_source_adapters.py:1-220]()

---

# Page: Entity Detection & Onboarding

# Entity Detection & Onboarding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mempalace/cli/__init__.py](mempalace/cli/__init__.py)
- [mempalace/cli/_common.py](mempalace/cli/_common.py)
- [mempalace/entity_detector.py](mempalace/entity_detector.py)
- [mempalace/entity_registry.py](mempalace/entity_registry.py)
- [mempalace/general_extractor.py](mempalace/general_extractor.py)
- [mempalace/project_config.py](mempalace/project_config.py)
- [mempalace/project_scanner.py](mempalace/project_scanner.py)
- [mempalace/room_detector_local.py](mempalace/room_detector_local.py)
- [mempalace/spellcheck.py](mempalace/spellcheck.py)
- [tests/test_entity_detector.py](tests/test_entity_detector.py)
- [tests/test_entity_registry.py](tests/test_entity_registry.py)
- [tests/test_general_extractor.py](tests/test_general_extractor.py)
- [tests/test_palace.py](tests/test_palace.py)
- [tests/test_palace_graph.py](tests/test_palace_graph.py)
- [tests/test_project_scanner.py](tests/test_project_scanner.py)
- [tests/test_room_detector_local.py](tests/test_room_detector_local.py)
- [tests/test_spellcheck.py](tests/test_spellcheck.py)

</details>



## Purpose and Scope

This section provides an overview of entity and project discovery systems used during `mempalace init` and active mining. The subsystem scans project structures, extracts entity candidates through a two-pass scoring process, maintains a persistent entity registry for disambiguation, and routes content to appropriate rooms.

For deep technical details, see the child pages:
- [Onboarding Flow](#8.1)
- [Room Detection & Routing](#8.2)

---

## 1. Onboarding & Project Discovery Overview

During palace initialization (`mempalace init`), MemPalace discovers projects and people using build manifests and git history via `mempalace/project_scanner.py` [mempalace/project_scanner.py:1-16](). When manifest or git signals are unavailable, it falls back to prose-based entity extraction via `mempalace/entity_detector.py` [mempalace/entity_detector.py:8-12](). 

For full details on interactive first-run workflows, use-case selection, and LLM refinement, see [Onboarding Flow](#8.1).

Sources: [mempalace/project_scanner.py:1-16](), [mempalace/entity_detector.py:8-12]()

---

## 2. Two-Pass Entity Detection Pipeline

The entity detector uses a language-aware, two-pass heuristic approach defined in `mempalace/entity_detector.py` [mempalace/entity_detector.py:8-11](). 

1. **Pass 1 (Candidate Extraction)**: Scans text files, extracting capitalized words and multi-word phrases appearing multiple times [mempalace/entity_detector.py:8-9](). It applies the COCA content-word filter (`_get_coca_filter`) to drop common English words like "Code" or "Phase" [mempalace/entity_detector.py:62-79](), while preserving atomic multi-word compounds via the known-systems lexicon (`_get_known_systems`) [mempalace/entity_detector.py:95-136]().
2. **Pass 2 (Scoring & Classification)**: Evaluates candidates against specific signal patterns to classify them as person, project, or uncertain [mempalace/entity_detector.py:8-11]().

### Natural Language to Code Entity: Detection Pipeline

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Riley said hello...'"]
        B["'Building Claude Code...'"]
        C["'package.json name = my-pkg'"]
    end

    subgraph "Code Entity Space"
        D["mempalace.entity_detector.extract_candidates"]
        E["mempalace.project_scanner.scan"]
        F["mempalace.entity_detector._get_coca_filter"]
        G["mempalace.entity_detector._get_known_systems"]
        H["EntityRegistry"]
    end

    A --> D
    B --> D
    C --> E
    D -- "Filters via" --> F
    D -- "Preserves compound via" --> G
    D --> H
    E --> H
```
Sources: [mempalace/entity_detector.py:8-137](), [mempalace/project_scanner.py:1-16]()

---

## 3. Entity Registry & Disambiguation

The `EntityRegistry` class managed in `mempalace/entity_registry.py` provides persistent tracking of actors, distinguishing between personal names and common English homographs (e.g., "Ever", "Grace", "Will") [mempalace/entity_registry.py:3-16]().

| Registry Source | Priority / Description | File Reference |
|:---|:---|:---|
| **Onboarding** | Explicitly provided user inputs during `mempalace init`. | [mempalace/entity_registry.py:6-7]() |
| **Learned** | Inferred with high confidence from session history. | [mempalace/entity_registry.py:8]() |
| **Researched** | Legacy wiki cache entries (read-only). | [mempalace/entity_registry.py:9]() |

Disambiguation relies on `COMMON_ENGLISH_WORDS` checks combined with `PERSON_CONTEXT_PATTERNS` and `CONCEPT_CONTEXT_PATTERNS` [mempalace/entity_registry.py:35-128]().

### Natural Language to Code Entity: Disambiguation

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'I went with Grace'"]
        B["'The grace of God'"]
    end

    subgraph "Code Entity Space"
        C["mempalace.entity_registry.EntityRegistry"]
        D["mempalace.entity_registry.PERSON_CONTEXT_PATTERNS"]
        E["mempalace.entity_registry.CONCEPT_CONTEXT_PATTERNS"]
        F["EntityRegistry.lookup"]
    end

    A --> F
    B --> F
    F -- "Matches" --> D
    F -- "Matches" --> E
    D --> C
    E --> C
```
Sources: [mempalace/entity_registry.py:3-128]()

---

## 4. Room Detection & Routing

Rooms represent logical organizational boundaries within a palace. Files and conversation chunks are routed using path structures, filename patterns, and content keywords via `mempalace/room_detector_local.py` [mempalace/room_detector_local.py:3-10]().

For detailed multi-stage fallback chains, configuration syntax in `mempalace.yaml`, and multilingual support, see [Room Detection & Routing](#8.2).

Sources: [mempalace/room_detector_local.py:3-10]()

---

## Child Pages

- [Onboarding Flow](#8.1) — Detailed walkthrough of `mempalace init`, scanner logic, and LLM-assisted refinement.
- [Room Detection & Routing](#8.2) — In-depth breakdown of local room detection, keyword matching, and routing rules.

Sources: [mempalace/entity_detector.py:1-31](), [mempalace/room_detector_local.py:1-24]()

---

# Page: Onboarding Flow

# Onboarding Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/results_ollama_ornith_routine.json](benchmarks/results_ollama_ornith_routine.json)
- [benchmarks/test_ninfer_qwen27b.py](benchmarks/test_ninfer_qwen27b.py)
- [benchmarks/test_ollama_ornith_routine.py](benchmarks/test_ollama_ornith_routine.py)
- [mempalace/cli/__init__.py](mempalace/cli/__init__.py)
- [mempalace/cli/_common.py](mempalace/cli/_common.py)
- [mempalace/closet_llm.py](mempalace/closet_llm.py)
- [mempalace/corpus_origin.py](mempalace/corpus_origin.py)
- [mempalace/embeddinggemma2.py](mempalace/embeddinggemma2.py)
- [mempalace/entity_detector.py](mempalace/entity_detector.py)
- [mempalace/instructions_cli.py](mempalace/instructions_cli.py)
- [mempalace/llm_client.py](mempalace/llm_client.py)
- [mempalace/llm_refine.py](mempalace/llm_refine.py)
- [mempalace/project_config.py](mempalace/project_config.py)
- [mempalace/project_scanner.py](mempalace/project_scanner.py)
- [mempalace/room_detector_local.py](mempalace/room_detector_local.py)
- [tests/benchmarks/test_mcp_light_bench.py](tests/benchmarks/test_mcp_light_bench.py)
- [tests/test_cli_rules.py](tests/test_cli_rules.py)
- [tests/test_closet_llm.py](tests/test_closet_llm.py)
- [tests/test_corpus_origin.py](tests/test_corpus_origin.py)
- [tests/test_corpus_origin_integration.py](tests/test_corpus_origin_integration.py)
- [tests/test_embedding_api.py](tests/test_embedding_api.py)
- [tests/test_embedding_guards.py](tests/test_embedding_guards.py)
- [tests/test_entity_detector.py](tests/test_entity_detector.py)
- [tests/test_instructions_cli.py](tests/test_instructions_cli.py)
- [tests/test_llm_client.py](tests/test_llm_client.py)
- [tests/test_llm_refine.py](tests/test_llm_refine.py)
- [tests/test_palace.py](tests/test_palace.py)
- [tests/test_project_scanner.py](tests/test_project_scanner.py)
- [tests/test_room_detector_local.py](tests/test_room_detector_local.py)

</details>



The onboarding flow provides the interactive first-run experience of MemPalace via the `mempalace init` command [`mempalace/cli.py:39-66`](). Its primary purpose is to bootstrap the system's "Natural Language Space" and "Code Entity Space" by discovering projects, identifying people from version control history, establishing a default wing taxonomy, optionally refining entities using local or remote LLMs, detecting corpus origins, and populating the persistent entity registry.

---

## 1. Interactive First-Run & Use-Case Selection

The onboarding entry point initiates an interactive sequence that prompts the user for their primary use case (Work, Personal, or Combo) to configure default taxonomies and organisational structures [`mempalace/room_detector_local.py:7-10`](). 

### Default Wing Taxonomies
The selected use case dictates the initial set of topic wings generated for the palace [`mempalace/project_config.py:1-25`]().

| Use-Case Mode | Default Wings |
| :--- | :--- |
| **Work** | `projects`, `clients`, `team`, `decisions`, `research` |
| **Personal** | `family`, `health`, `creative`, `reflections`, `relationships` |
| **Combo** | `family`, `work`, `health`, `creative`, `projects`, `reflections` |

Sources: [`mempalace/room_detector_local.py:7-10`](), [`mempalace/project_config.py:1-25`]()

---

## 2. Entity and Project Discovery Pipeline

MemPalace employs a two-pronged discovery strategy combining manifest analysis and version-control extraction (`project_scanner.py`) with linguistic regex scanning (`entity_detector.py`) for prose directories [`mempalace/project_scanner.py:2-16`]().

### Manifest and Git Discovery (`project_scanner.py`)
The `scan(root)` function iterates through project directories up to `MAX_DEPTH = 6`, parsing build manifests to identify project names without heuristics:
- JavaScript/TypeScript: `package.json` [`mempalace/project_scanner.py:124-130`]() via `_parse_package_json()`
- Python: `pyproject.toml` (PEP 621 or Poetry) via `_parse_pyproject()` [`mempalace/project_scanner.py:143-150`]()
- Rust: `Cargo.toml` via `_parse_cargo()` [`mempalace/project_scanner.py:152-156`]()
- Go: `go.mod` via `_parse_gomod()` [`mempalace/project_scanner.py:158-167`]()
- Java (Maven/Gradle): `pom.xml`, `build.gradle`, `settings.gradle` via `_parse_pom()` and `_parse_gradle()` [`mempalace/project_scanner.py:174-220`]()

People are discovered via `git log` execution, filtering out bots and system accounts (`_is_bot`), and canonicalising contributor names using a Union-Find data structure (`_UnionFind`) across shared email addresses [`mempalace/project_scanner.py:200-340`]().

### Prose and Corpus Discovery (`entity_detector.py`)
For non-code directories or supplementary notes, `entity_detector.py` executes a two-pass extraction:
1. **Pass 1:** Scans text files for capitalized entity candidates while applying the COCA content-word filter (`_get_coca_filter()`) to drop common English words (e.g., "Code", "Phase", "Note") that appear capitalized at sentence boundaries [`mempalace/entity_detector.py:62-79`].
2. **Pass 2:** Uses the known-systems compound lexicon (`_get_known_systems()`) to match multi-word product names (e.g., "Claude Code", "Visual Studio Code") atomically before single-word evaluation [`mempalace/entity_detector.py:95-136`]().

Sources: [`mempalace/project_scanner.py:2-340`](), [`mempalace/entity_detector.py:3-136`]()

---

## Diagram: Natural Language Space to Code Entity Space (Discovery & Taxonomy)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CLI["cli.py (mempalace init)"] --> USE["_ask_mode()"]
        USE --> WINGS["DEFAULT_TOPIC_WINGS"]
    end

    subgraph "CodeEntitySpace"
        ROOT["Project Root Directory"] --> PS["project_scanner.scan()"]
        PS --> MANIFEST["Manifest Parsers (_parse_package_json, _parse_pyproject, _parse_cargo)"]
        PS --> GIT["git log Contributor Extraction (_dedupe_people)"]
        
        ROOT --> ED["entity_detector.detect_entities()"]
        ED --> COCA["COCA Filter (_get_coca_filter)"]
        ED --> SYSTEMS["Known Systems Lexicon (_get_known_systems)"]
    end

    WINGS --> REG["EntityRegistry / mempalace.yaml"]
    MANIFEST --> REG
    GIT --> REG
    SYSTEMS --> REG
```
Sources: [`mempalace/cli.py:39-66`](), [`mempalace/project_scanner.py:2-16`](), [`mempalace/entity_detector.py:62-136`]()

---

## 3. Corpus Origin and Room Detection

Before committing discovered entities, the system evaluates the origin of the corpus and establishes room routing configurations [`mempalace/room_detector_local.py:3-10`]().

- **Corpus Origin Detection:** Analyzes transcripts or documents to detect whether the corpus is derived from AI dialogues (e.g., Claude/ChatGPT transcripts), adjusting entity extraction weights accordingly.
- **Room Detection (`room_detector_local.py`):** Automatically maps subdirectory structures to room schemas without requiring external APIs [`mempalace/room_detector_local.py:104-196`](). Folders like `frontend`, `backend`, `docs`, `tests`, and `config` are mapped via `FOLDER_ROOM_MAP` [`mempalace/room_detector_local.py:27-101`](). If folder structures lack signal, `detect_rooms_from_files()` analyzes recurring filename keywords as a fallback [`mempalace/room_detector_local.py:199-210`]().

Sources: [`mempalace/room_detector_local.py:3-210`]()

---

## 4. LLM-Assisted Refinement & Client Abstraction

When users opt in to LLM-assisted entity classification, `llm_refine.py` processes the candidate sets discovered during the initial scan [`mempalace/llm_refine.py:2-19`]().

### Refinement Pipeline (`llm_refine.py`)
- Candidates are batched (`BATCH_SIZE = 25`) along with sampled context lines extracted from the corpus (`_collect_contexts`) to keep token usage within bounds [`mempalace/llm_refine.py:29-91`]().
- The model classifies each candidate into one of five strict labels: `PERSON`, `PROJECT`, `TOPIC`, `COMMON_WORD`, or `AMBIGUOUS` [`mempalace/llm_refine.py:35-56`]().
- Responses are parsed robustly via `parse_json_reply()` in `llm_client.py`, accommodating markdown fences and stray text [`mempalace/llm_client.py:18-22`]().

### Provider Abstraction (`llm_client.py`)
`llm_client.py` supplies a zero-dependency provider abstraction (`urllib` only) supporting three target environments:
1. **`ollama`:** Local inference via `http://localhost:11434` (default, offline-first) [`mempalace/llm_client.py:6-7`]().
2. **`openai-compat`:** Any OpenAI-compatible endpoint supporting `/v1/chat/completions` [`mempalace/llm_client.py:8-10`]().
3. **`anthropic`:** Official Messages API integration [`mempalace/llm_client.py:11-12`]().

Security gates in `endpoint_is_local()` prevent accidental exfiltration of drawer content to external endpoints unless explicit consent flags (`MEMPALACE_ACCEPT_EXTERNAL_LLM=1`) are provided [`mempalace/llm_client.py:86-143`]().

Sources: [`mempalace/llm_refine.py:2-140`](), [`mempalace/llm_client.py:4-143`]()

---

## Diagram: LLM Refinement & Client Architecture

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CLI_RUN["mempalace init --refine"] --> REFINE["llm_refine.refine_entities()"]
        REFINE --> CONTEXT["_collect_contexts()"]
    end

    subgraph "CodeEntitySpace"
        CONTEXT --> PROMPT["_build_user_prompt()"]
        PROMPT --> CLIENT["llm_client.get_provider()"]
        
        CLIENT --> OLLAMA["OllamaProvider (Local /v1)"]
        CLIENT --> OAI["OpenAICompatProvider (/v1/chat/completions)"]
        CLIENT --> ANT["AnthropicProvider (Messages API)"]
        
        OLLAMA & OAI & ANT --> PARSE["parse_json_reply()"]
        PARSE --> APPLY["_apply_classifications()"]
        APPLY --> REG_STORE["EntityRegistry Population"]
    end
```
Sources: [`mempalace/llm_refine.py:18-181`](), [`mempalace/llm_client.py:14-37`]()

---

## 5. Entity Registry Population

Once entities are gathered, filtered, and optionally refined, they are committed to the persistence layer. 

- **Entity Registry Persistence:** Confirmed people, projects, and topics are serialized to disk (e.g., `entity_registry.json`) complete with confidence scores derived from git commit volume, manifest presence, or LLM classification weights [`mempalace/project_scanner.py:80-115`]().
- **Integration with Mining:** During subsequent execution of `mempalace mine`, the populated entity registry acts as the authoritative vocabulary to resolve ambiguous token references, assign weights to memory drawers, and route facts correctly into the SQLite knowledge graph and vector collections.

Sources: [`mempalace/project_scanner.py:80-115`](), [`mempalace/entity_detector.py:12-13`]()

---

# Page: Room Detection & Routing

# Room Detection & Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mempalace/cli/__init__.py](mempalace/cli/__init__.py)
- [mempalace/cli/_common.py](mempalace/cli/_common.py)
- [mempalace/cli/cmd_rooms.py](mempalace/cli/cmd_rooms.py)
- [mempalace/entity_detector.py](mempalace/entity_detector.py)
- [mempalace/i18n/__init__.py](mempalace/i18n/__init__.py)
- [mempalace/i18n/de.json](mempalace/i18n/de.json)
- [mempalace/i18n/en.json](mempalace/i18n/en.json)
- [mempalace/i18n/es.json](mempalace/i18n/es.json)
- [mempalace/i18n/fr.json](mempalace/i18n/fr.json)
- [mempalace/i18n/ja.json](mempalace/i18n/ja.json)
- [mempalace/i18n/ko.json](mempalace/i18n/ko.json)
- [mempalace/i18n/zh-CN.json](mempalace/i18n/zh-CN.json)
- [mempalace/i18n/zh-TW.json](mempalace/i18n/zh-TW.json)
- [mempalace/kg_normalize.py](mempalace/kg_normalize.py)
- [mempalace/logstream.py](mempalace/logstream.py)
- [mempalace/project_config.py](mempalace/project_config.py)
- [mempalace/project_scanner.py](mempalace/project_scanner.py)
- [mempalace/replica.py](mempalace/replica.py)
- [mempalace/room_detector_local.py](mempalace/room_detector_local.py)
- [mempalace/rooms.py](mempalace/rooms.py)
- [mempalace/tunnels_tool.py](mempalace/tunnels_tool.py)
- [mempalace/wing_split.py](mempalace/wing_split.py)
- [tests/test_cli_logstream.py](tests/test_cli_logstream.py)
- [tests/test_entity_detector.py](tests/test_entity_detector.py)
- [tests/test_fsio_writers.py](tests/test_fsio_writers.py)
- [tests/test_i18n_lang_case.py](tests/test_i18n_lang_case.py)
- [tests/test_logstream.py](tests/test_logstream.py)
- [tests/test_palace.py](tests/test_palace.py)
- [tests/test_project_scanner.py](tests/test_project_scanner.py)
- [tests/test_room_detector_local.py](tests/test_room_detector_local.py)
- [tests/test_rooms.py](tests/test_rooms.py)
- [tests/test_rooms_pending_snapshot_contract.py](tests/test_rooms_pending_snapshot_contract.py)

</details>



Room Detection & Routing governs how MemPalace maps files, conversation transcripts, and agent logs into specific Rooms and Wings. During initialization and ingestion, the system evaluates directory structures, filename patterns, content keywords, and project metadata to route items correctly, ensuring semantic search remains scoped and precise.

## Routing Logic & Fallback Chain

When files or conversation chunks are ingested, MemPalace executes a multi-stage fallback chain to determine the target Room:

1. **Path Match**: Checks if a file's directory structure matches configured keywords or known development directories `[mempalace/room_detector_local.py:126-144]()`.
2. **Filename Match**: Falls back to recurring filename patterns if directory signals are absent `[mempalace/room_detector_local.py:199-210]()`.
3. **Content Keyword Scoring**: Analyzes text payloads using keyword scoring against `hall_keywords` or room definitions `[mempalace/convo_miner.py:35-48]()`.
4. **General Fallback**: Assigns un-matched items to the `general` catch-all room `[mempalace/room_detector_local.py:186-194]()`.

**Content Routing Pipeline**
```mermaid
graph TD
    subgraph "Code Entity Space"
        CM["convo_miner.py:mine_convos()"] --> CHC["_detect_hall_cached()"]
        M["miner.py:mine()"] --> RP["route_file_to_room()"]
        RP --> RDL["room_detector_local.py"]
        CHC --> MC["MempalaceConfig().hall_keywords"]
        RDL --> FRM["FOLDER_ROOM_MAP"]
    end

    subgraph "Natural Language Space"
        File["Project File or Convo Chunk"] --> Match{"Match Logic"}
        Match -- "Folder Match" --> RoomB["'backend' Room"]
        Match -- "Keyword Score" --> RoomT["'technical' Room"]
        Match -- "No Match" --> RoomG["'general' Room"]
    end

    MC -.-> Match
    FRM -.-> Match
```
Sources: `[mempalace/convo_miner.py:35-48]`, `[mempalace/room_detector_local.py:23-101]()`

## Local Room Detection (`room_detector_local.py`)

The `room_detector_local` module handles zero-configuration room discovery locally without API calls or external LLMs `[mempalace/room_detector_local.py:3-10]()`.

### Key Functions
* `detect_rooms_from_folders(project_dir)`: Iterates through top-level and nested directories, comparing normalized folder names against `FOLDER_ROOM_MAP`. It incorporates safety checks for Windows reparse points (`WinError 448`) by catching `OSError` `[mempalace/room_detector_local.py:104-196]()`.
* `detect_rooms_from_files(project_dir)`: Walks the project file tree to tally recurring filename patterns if folder structure yields insufficient signal `[mempalace/room_detector_local.py:199-210]()`.

### FOLDER_ROOM_MAP Reference
| Directory Keywords | Target Room Name |
| :--- | :--- |
| `frontend`, `ui`, `pages`, `components`, `client` | `frontend` |
| `backend`, `api`, `server`, `routes`, `db` | `backend` |
| `docs`, `wiki`, `readme`, `notes` | `documentation` |
| `tests`, `qa`, `test` | `testing` |
| `infra`, `deploy`, `config`, `settings` | `configuration` |
| `costs`, `budget`, `finance` | `costs` |

Sources: `[mempalace/room_detector_local.py:27-101]`, `[mempalace/room_detector_local.py:127-168]()`

## Closed Room Sets & Application (`rooms.py`)

To prevent generic keyword rooms from degrading search precision on large palaces, `mempalace/rooms.py` provides closed room set management via two decoupled operations:

1. **Propose**: Samples drawers from a wing and queries an LLM to generate a closed room set (slug, description, keywords, and exemplars) saved to `<palace>/rooms/<wing>.json` `[mempalace/rooms.py:8-13]()`, `[mempalace/rooms.py:151-160]()`.
2. **Apply**: Uses a vector similarity decider (`RoomDecider`) to assign drawers to the nearest room prototype based on stored embeddings, without re-embedding content or invoking per-drawer LLM calls `[mempalace/rooms.py:16-20]()`.

`slugify_room()` normalizes room names into kebab-case slugs while preserving internal version dots (e.g., `release-3.6.0`) `[mempalace/rooms.py:138-148]()`.

Sources: `[mempalace/rooms.py:1-26]`, `[mempalace/rooms.py:63-148]()`

## Wing Splitting (`wing_split.py`)

When bulk transcript miners ingest sessions without an explicit wing parameter, thousands of projects land under a single mega-wing. `mempalace/wing_split.py` re-keys these drawers by their source project:

* `project_key(source_file)`: Extracts the project identifier from Claude Code transcript paths (`.claude/projects/...`) or reads `cwd` from Codex rollout files `[mempalace/wing_split.py:72-91]()`.
* `resolve_target(key, existing_wings)`: Maps the project key to an existing or derived wing name `[mempalace/wing_split.py:99-145]()`.
* `plan_split(col, wing, existing_wings)`: Generates a JSON plan under `<palace>/wings/split-<wing>.json` to batch-rewrite wing metadata under palace locks `[mempalace/wing_split.py:11-22]`, `[mempalace/wing_split.py:170-183]()`.

Sources: `[mempalace/wing_split.py:1-22]`, `[mempalace/wing_split.py:51-145]()`

## i18n & Multilingual Entity Detection

MemPalace integrates multilingual pattern matching during entity discovery and room assignment.

### Linguistics Tiers
1. **Tier 1 (Lexical Patterns)**: Locale-specific verbs and pronouns defined in `mempalace/i18n/<lang>.json` `[mempalace/entity_detector.py:15-24]()`.
2. **Tier 2 (COCA Content-Word Filter)**: Filters common English content words (e.g., "Code", "Phase") loaded from `mempalace/data/coca_content_words.json` to eliminate false-positive entity candidates `[mempalace/entity_detector.py:48-79]()`.
3. **Tier 3 (Known-Systems Lexicon)**: Matches multi-word product names atomically (e.g., "Claude Code") via `mempalace/data/known_systems.json` `[mempalace/entity_detector.py:81-136]()`.

**Multilingual Detection Flow**
```mermaid
graph TD
    subgraph "Code Entity Space"
        ED["entity_detector.py:detect_entities()"] --> EC["extract_candidates()"]
        EC --> I18N["i18n:get_entity_patterns()"]
        EC --> COCA["_get_coca_filter()"]
        EC --> KS["_apply_known_systems_prepass()"]
        I18N --> JSON["Locale JSON (en.json, zh-CN.json, etc.)"]
    end

    subgraph "Natural Language Space"
        Text["'Riley said...' or 'Claude Code works'"] --> Match["Pattern Match"]
        Match -- "Tier 3 Compound" --> KS_Match["Atomic Count"]
        Match -- "Tier 2 Common Word" --> Filter["Drop Candidate"]
        Match -- "Tier 1 Pattern" --> Score["Increase Score"]
    end

    JSON -.-> Match
    COCA -.-> Filter
```
Sources: `[mempalace/entity_detector.py:15-31]`, `[mempalace/entity_detector.py:62-136]`, `[mempalace/i18n/__init__.py:1-30]()`

---

# Page: Daemon, Hub & Multi-Agent Coordination

# Daemon, Hub & Multi-Agent Coordination

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cli-write-routing.md](docs/cli-write-routing.md)
- [mempalace/cli/_hub.py](mempalace/cli/_hub.py)
- [mempalace/cli/cmd_mine.py](mempalace/cli/cmd_mine.py)
- [mempalace/daemon.py](mempalace/daemon.py)
- [mempalace/hub_client.py](mempalace/hub_client.py)
- [mempalace/kg_normalize.py](mempalace/kg_normalize.py)
- [mempalace/logstream.py](mempalace/logstream.py)
- [mempalace/mcp_proxy.py](mempalace/mcp_proxy.py)
- [mempalace/mcp_server/runtime.py](mempalace/mcp_server/runtime.py)
- [mempalace/replica.py](mempalace/replica.py)
- [mempalace/rooms.py](mempalace/rooms.py)
- [mempalace/server_registry.py](mempalace/server_registry.py)
- [mempalace/service.py](mempalace/service.py)
- [mempalace/tunnels_tool.py](mempalace/tunnels_tool.py)
- [mempalace/wing_split.py](mempalace/wing_split.py)
- [tests/test_cli_logstream.py](tests/test_cli_logstream.py)
- [tests/test_cli_write_routing.py](tests/test_cli_write_routing.py)
- [tests/test_daemon.py](tests/test_daemon.py)
- [tests/test_fsio_writers.py](tests/test_fsio_writers.py)
- [tests/test_hub_client.py](tests/test_hub_client.py)
- [tests/test_hub_forward.py](tests/test_hub_forward.py)
- [tests/test_logstream.py](tests/test_logstream.py)
- [tests/test_mcp_mine.py](tests/test_mcp_mine.py)
- [tests/test_mcp_proxy.py](tests/test_mcp_proxy.py)
- [tests/test_stray_byte_consumers.py](tests/test_stray_byte_consumers.py)

</details>



## Purpose and Scope

MemPalace provides robust infrastructure for long-running services, multi-agent fleet synchronization, and concurrent background operations. When multiple AI coding agents operate simultaneously on the same project palace, coordination primitives are required to prevent SQLite write lock contentions, split-brain vector index updates, and missed transcript capture [tests/test_hub_forward.py:1-12](). 

This parent page surveys the long-running daemon architecture, the shared HTTP hub transport, exact-content agent coordination via append-only logstreams, and remote server deployments.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace: Agent Fleet"
        A1["AI Agent A (stdio)"]
        A2["AI Agent B (stdio)"]
        A3["Save Hooks / CLI"]
    end

    subgraph "CodeEntitySpace: Coordination Services"
        P["mempalace/mcp_proxy.py"]
        H["mempalace/server_registry.py"]
        D["mempalace/daemon.py"]
        S["mempalace/service.py"]
        L["logstream.sqlite3"]
    end

    A1 -->|"JSON-RPC proxy"| P
    A2 -->|"JSON-RPC proxy"| P
    P -->|"HTTP forwarding"| H
    A3 -->|"Write routing"| D
    D -->|"Executes jobs"| S
    A1 -.->|"Event exchange"| L
    A2 -.->|"Event exchange"| L

    classDef default stroke:#000,fill:none;
```
*Diagram 1: Fleet-wide coordination linking agent harnesses to internal daemon, proxy, and logstream code entities.*
Sources: `mempalace/mcp_proxy.py:1-20`, `mempalace/server_registry.py:1-23`, `mempalace/daemon.py:1-10`, `mempalace/service.py:1-10`, `mempalace/logstream.py:1-31`

---

## 9.1. Daemon & Write Routing

For details, see [Daemon & Write Routing](#9.1).

To avoid blocking interactive agent sessions with heavy vector embedding computations or project mining operations, MemPalace includes an optional local daemon service [mempalace/daemon.py:1-6](). Managed via `mempalace daemon`, the service listens on a local loopback port, maintaining a durable job queue in `queue.sqlite3` and enforcing per-palace writer leases.

The companion `mempalace/service.py` module exposes a transport-neutral execution surface (`execute_job`) that safely handles background `mine`, `sync`, `sweep`, `diary_write`, and `mcp_tool` tasks without polluting interactive terminal buffers [mempalace/service.py:1-118](). Clients can select write routing policies (`direct`, `prefer`, or `require`) to govern whether tasks run inline or dispatch to the background daemon.

```mermaid
graph LR
    subgraph "CodeEntitySpace: Write Routing"
        CLI["cmd_mine() mempalace/cli/cmd_mine.py"]
        Routing["_resolve_cli_write_routing_or_exit()"]
        Direct["Direct Execution (Local Locks)"]
        Daemon["daemon.py QueueStore / Submit"]
    end

    CLI --> Routing
    Routing -->|"use_daemon=False"| Direct
    Routing -->|"use_daemon=True"| Daemon

    classDef default stroke:#000,fill:none;
```
*Diagram 2: CLI write routing decision path between direct execution and background daemon queuing.*
Sources: `mempalace/cli/cmd_mine.py:45-57`, `mempalace/daemon.py:189-210`

Sources: `mempalace/daemon.py:1-50`, `mempalace/service.py:1-118`, `mempalace/cli/cmd_mine.py:45-57`

---

## 9.2. Agent Logstream & Task Coordination

For details, see [Agent Logstream & Task Coordination](#9.2).

When multiple agents cooperate on a shared codebase, they exchange structured instructions, delegation requests, and patch artifacts via an append-only event store located at `logstream.sqlite3` within the active palace directory [mempalace/logstream.py:1-15](). Implemented according to RFC 003, the logstream operates independently of Chroma vector collections, relying purely on SQLite WAL mode and robust concurrency primitives.

Agents use event append, list, wait, and ack semantics to pass tasks back and forth without human intervention [mempalace/logstream.py:20-31](). Cursors (`since_event_id`), structured metadata validation, and artifact attachments (such as git patches or JSON payloads) provide an exact, immutable communication backbone for multi-agent workflows [tests/test_cli_logstream.py:1-15]().

```mermaid
graph TD
    subgraph "CodeEntitySpace: Logstream Operations"
        LS["Logstream mempalace/logstream.py"]
        Append["append_event()"]
        Wait["wait_events()"]
        Ack["ack_event()"]
        DB["logstream.sqlite3"]
    end

    LS --> Append
    LS --> Wait
    LS --> Ack
    Append --> DB
    Wait --> DB
    Ack --> DB

    classDef default stroke:#000,fill:none;
```
*Diagram 3: Logstream event coordination API interacting with the append-only SQLite backend.*
Sources: `mempalace/logstream.py:1-31`, `tests/test_logstream.py:25-35`

Sources: `mempalace/logstream.py:1-45`, `tests/test_cli_logstream.py:1-20`, `tests/test_logstream.py:1-35`

---

## 9.3. Remote Server & Deployment

For details, see [Remote Server & Deployment](#9.3).

To support shared team palaces and centralized agent memory servers, MemPalace provides an HTTP transport via `mempalace serve` [tests/test_hub_forward.py:3-12](). The HTTP hub holds the primary writer lease for the palace, automatically registering its live endpoint and auth token in `serverinfo.json` under `~/.mempalace/server/` [mempalace/server_registry.py:1-23]().

Lightweight stdio MCP proxies (`mempalace/mcp_proxy.py` and `mempalace/mcp_server/runtime.py`) detect the running hub and transparently forward JSON-RPC tool calls over HTTP [mempalace/mcp_proxy.py:1-20](). This eliminates redundant memory overhead across dozens of concurrent agent sessions while supporting robust containerized deployments via systemd unit files, Docker images, and docker-compose configurations.

```mermaid
graph LR
    subgraph "CodeEntitySpace: Remote Serving"
        Proxy["_dispatch_stdio_request() mempalace/mcp_server/runtime.py"]
        Hub["HubClient.discover() mempalace/hub_client.py"]
        Reg["server_registry.py serverinfo.json"]
        Server["mempalace serve HTTP Transport"]
    end

    Proxy --> Hub
    Hub --> Reg
    Reg --> Server

    classDef default stroke:#000,fill:none;
```
*Diagram 4: Stdio proxy forwarding request flow targeting the remote HTTP hub.*
Sources: `mempalace/mcp_server/runtime.py:74-88`, `mempalace/hub_client.py:1-35`, `mempalace/server_registry.py:1-23`

Sources: `mempalace/server_registry.py:1-35`, `mempalace/mcp_proxy.py:1-20`, `mempalace/mcp_server/runtime.py:38-105`, `tests/test_hub_forward.py:1-25`

---

# Page: Daemon & Write Routing

# Daemon & Write Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cli-write-routing.md](docs/cli-write-routing.md)
- [docs/hook-write-routing.md](docs/hook-write-routing.md)
- [docs/write-routing-policy.md](docs/write-routing-policy.md)
- [mempalace/__init__.py](mempalace/__init__.py)
- [mempalace/backups.py](mempalace/backups.py)
- [mempalace/cli/cmd_mine.py](mempalace/cli/cmd_mine.py)
- [mempalace/cli_write_routing.py](mempalace/cli_write_routing.py)
- [mempalace/daemon.py](mempalace/daemon.py)
- [mempalace/media.py](mempalace/media.py)
- [mempalace/onnx_graph.py](mempalace/onnx_graph.py)
- [mempalace/palace_audit.py](mempalace/palace_audit.py)
- [mempalace/service.py](mempalace/service.py)
- [mempalace/source_identity.py](mempalace/source_identity.py)
- [mempalace/wal.py](mempalace/wal.py)
- [tests/test_cli_write_routing.py](tests/test_cli_write_routing.py)
- [tests/test_daemon.py](tests/test_daemon.py)
- [tests/test_hook_write_routing.py](tests/test_hook_write_routing.py)
- [tests/test_init.py](tests/test_init.py)
- [tests/test_mcp_mine.py](tests/test_mcp_mine.py)
- [tests/test_media.py](tests/test_media.py)
- [tests/test_palace_audit.py](tests/test_palace_audit.py)

</details>



## Purpose & Scope

This page covers the long-lived background service architecture and write routing policies in MemPalace, implemented primarily in `mempalace/daemon.py` and `mempalace/service.py`, along with the policy resolution logic in `mempalace/cli_write_routing.py` and `mempalace/wal.py`. Daemon mode is strictly opt-in; default CLI, hooks, and MCP paths execute synchronously unless explicit write routing policies or flags request daemon-backed or routed execution.

Sources: `[mempalace/daemon.py:1-6](), [mempalace/service.py:1-7]()`

---

## 1. Background Mining Service (`daemon.py` & `service.py`)

The MemPalace background daemon provides a persistent local execution model for long-running ingestion pipelines, synchronization routines, and heavy write operations without blocking interactive user sessions.

### Daemon State & Queue Persistence
The daemon maintains its runtime state under an isolated directory structure resolved by `state_root()` and `state_dir(palace_path)`:

```
~/.mempalace/state/daemon/
  ├── <palace_key>/
  │     ├── token           # Secret token for HTTP auth (mode 0o600)
  │     ├── endpoint.json   # Active host/port and PID metadata
  │     ├── pid             # Process ID file
  │     └── queue.sqlite3   # Persistent SQLite queue store for jobs
```

The `QueueStore` class manages queued, running, and terminal jobs inside `queue.sqlite3`. It provides transactional job enqueueing, payload deduplication via `dedupe_key`, crash recovery of orphaned running jobs (`recover_running()`), and retention-based pruning of terminal jobs (`prune_terminal()`) to keep the queue database bounded over long service lifespans.

Sources: `[mempalace/daemon.py:111-195](), [tests/test_daemon.py:70-121]()`

### Service Execution Layer (`service.py`)
While `daemon.py` manages transport and worker scheduling, `mempalace/service.py` provides the transport-neutral execution surface (`execute_job`) that maps job kinds (`mine`, `sync`, `sweep`, `diary_write`, `mempalace_mine`) to internal functions like `run_mine`. 

To prevent environment variable contamination between successive jobs in a long-lived daemon process, `execute_job` snapshots and restores per-job environment variables (`MEMPALACE_PALACE_PATH`, `MEMPALACE_BACKEND`, `MEMPALACE_BACKEND_EXPLICIT`) before and after execution.

Sources: `[mempalace/service.py:80-118]()`

```mermaid
graph TD
    Client["Client Request"] -->|HTTP POST /jobs| DaemonHTTP["daemon.py ThreadingHTTPServer"]
    DaemonHTTP -->|Claim Next Job| QueueStore["QueueStore (queue.sqlite3)"]
    QueueStore -->|Payload & Kind| ServiceExec["service.py execute_job()"]
    ServiceExec -->|Snapshot Per-Job Env| EnvIso["_PER_JOB_ENV Isolation"]
    EnvIso -->|Dispatch| RunMine["service.py run_mine()"]
    RunMine -->|Write Mutate| PalaceStorage["Palace Backend Storage"]

    style Client fill:#fff,stroke:#000,stroke-width:1px
    style DaemonHTTP fill:#fff,stroke:#000,stroke-width:1px
    style QueueStore fill:#fff,stroke:#000,stroke-width:1px
    style ServiceExec fill:#fff,stroke:#000,stroke-width:1px
    style EnvIso fill:#fff,stroke:#000,stroke-width:1px
    style RunMine fill:#fff,stroke:#000,stroke-width:1px
    style PalaceStorage fill:#fff,stroke:#000,stroke-width:1px
```
Sources: `[mempalace/daemon.py:173-195](), [mempalace/service.py:53-118]()`

---

## 2. Client/Server Protocol & Writer Leases

### HTTP Protocol & Token Authentication
The daemon runs a local `ThreadingHTTPServer` bound to `127.0.0.1`. Communication between clients (`DaemonClient`) and the daemon is authenticated via a secret token generated via `ensure_token()` and stored in the palace state directory with restricted permissions (`0o600`). Liveness prechecks use `HOOK_PROBE_TIMEOUT` (0.15s) to fit within strict hook execution latency budgets.

### Writer Leases & Single-Writer Safety
File-backed vector and knowledge graph backends (`chroma`, `sqlite_exact`, and Milvus Lite) support exactly one writable process per palace. 
- A running daemon acquires and holds the palace write lock (`mine_palace_lock`) for its entire lifetime.
- If a job refuses the per-palace write lock, it yields a `LOCK_REFUSAL_ERROR_CLASS` ("LockHeldByOtherProcess") and enters a backoff cooldown period (`_lock_defer_backoff_seconds()`) before re-claiming.
- Direct CLI or hook writes executed beside a live daemon or MCP HTTP owner are intercepted and routed through the daemon according to write routing policies.

```mermaid
graph TD
    HookOrCLI["CLI or Hook Entrypoint"] -->|Resolve Policy| ChooseRoute["write_routing.choose_write_route()"]
    ChooseRoute -->|Target: DAEMON| DaemonClient["daemon.py DaemonClient"]
    DaemonClient -->|HTTP /submit| DaemonServer["daemon.py ThreadingHTTPServer"]
    DaemonServer -->|Acquire Palace Lock| PalaceLock["palace.mine_palace_lock()"]
    PalaceLock -->|Granted| Worker["daemon.py Worker Thread"]
    PalaceLock -->|Refused| LockRefusal["LOCK_REFUSAL_ERROR_CLASS & Deferral"]

    style HookOrCLI fill:#fff,stroke:#000,stroke-width:1px
    style ChooseRoute fill:#fff,stroke:#000,stroke-width:1px
    style DaemonClient fill:#fff,stroke:#000,stroke-width:1px
    style DaemonServer fill:#fff,stroke:#000,stroke-width:1px
    style PalaceLock fill:#fff,stroke:#000,stroke-width:1px
    style Worker fill:#fff,stroke:#000,stroke-width:1px
    style LockRefusal fill:#fff,stroke:#000,stroke-width:1px
```
Sources: `[mempalace/daemon.py:34-72](), [mempalace/palace.py:34-39](), [docs/write-routing-policy.md:112-147]()`

---

## 3. Write Routing Policies (`direct`, `prefer`, `require`)

Mempalace standardizes write routing across CLI commands and automation hooks using three explicit policy modes defined in `docs/write-routing-policy.md` and implemented via `mempalace.write_routing`:

- `direct`: Always execute through the existing direct local code path. Bypasses background queuing.
- `prefer`: Use an available daemon if running or startable. Otherwise, fall back gracefully to the direct path.
- `require`: Use an available daemon. If unavailable or unable to start, block the operation rather than falling back to a direct local writer.

### Precedence and Resolution
Policy resolution checks configuration variables and environment overrides in a strict order:
1. Scope-specific environment variables (`MEMPALACE_CLI_WRITE_ROUTING` or `MEMPALACE_HOOK_WRITE_ROUTING`)
2. Global environment variable (`MEMPALACE_WRITE_ROUTING`)
3. Legacy variables (`MEMPALACE_HOOKS_DAEMON`)
4. Configuration file keys (`write_routing.cli`, `write_routing.hooks`, `write_routing.default`)
5. Fallback default (`direct`)

Invalid policy values fail immediately with a `WriteRoutingError` rather than silently defaulting, ensuring security and locking constraints are never accidentally bypassed.

Sources: `[docs/write-routing-policy.md:10-111](), [tests/test_cli_write_routing.py:111-193]()`

---

## 4. Diagnostics, WAL Audit, & Error Handling

To maintain auditability and crash resilience without importing heavyweight MCP modules, MemPalace uses a side-effect-free write-ahead log located at `~/.mempalace/wal/write_log.jsonl`.

### Write-Ahead Log (`wal.py`)
The `_wal_log` function records write intents *before* backend mutations execute, while `_wal_result` appends outcome entries following completion. 

To protect sensitive user transcripts and prompt data, `wal.py` redacts specific keys (`content`, `content_preview`, `document`, `entry`, `entry_preview`, `query`, `text`) prior to serialization:

```python
_WAL_REDACT_KEYS = frozenset(
    {"content", "content_preview", "document", "entry", "entry_preview", "query", "text"}
)
```

Any logging or I/O failures in the WAL machinery are caught and logged non-fatally, ensuring auditing errors never crash primary tool execution or daemon workers.

Sources: `[mempalace/wal.py:1-140]()`

---

# Page: Agent Logstream & Task Coordination

# Agent Logstream & Task Coordination

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/rfcs/003-agent-logstream-coordination.md](docs/rfcs/003-agent-logstream-coordination.md)
- [docs/rfcs/004-replicated-palace.md](docs/rfcs/004-replicated-palace.md)
- [integrations/shared/coordination-protocol.md](integrations/shared/coordination-protocol.md)
- [mempalace/instructions/shared_brain_rules.md](mempalace/instructions/shared_brain_rules.md)
- [mempalace/kg_normalize.py](mempalace/kg_normalize.py)
- [mempalace/logstream.py](mempalace/logstream.py)
- [mempalace/logsync.py](mempalace/logsync.py)
- [mempalace/mcp_server/schemas.py](mempalace/mcp_server/schemas.py)
- [mempalace/replica.py](mempalace/replica.py)
- [mempalace/rooms.py](mempalace/rooms.py)
- [mempalace/tunnels_tool.py](mempalace/tunnels_tool.py)
- [mempalace/wing_split.py](mempalace/wing_split.py)
- [tests/test_cli_logstream.py](tests/test_cli_logstream.py)
- [tests/test_fsio_writers.py](tests/test_fsio_writers.py)
- [tests/test_logstream.py](tests/test_logstream.py)
- [tests/test_logstream_sse.py](tests/test_logstream_sse.py)
- [tests/test_logstream_sync.py](tests/test_logstream_sync.py)
- [tests/test_mcp_logstream.py](tests/test_mcp_logstream.py)
- [tests/test_transport.py](tests/test_transport.py)
- [website/concepts/agent-logstream.md](website/concepts/agent-logstream.md)
- [website/guide/shared-brain.md](website/guide/shared-brain.md)
- [website/reference/cli.md](website/reference/cli.md)
- [website/reference/mcp-tools.md](website/reference/mcp-tools.md)

</details>



## Purpose and Scope

This page documents the internal architecture, data structures, and concurrency semantics of the MemPalace agent logstream and task coordination subsystem, implemented in `mempalace/logstream.py` and specified in RFC 003 and RFC 004. The logstream provides an append-only event store (`logstream.sqlite3`) enabling multi-agent delegation, artifact/patch exchange, synchronous waiting, and decentralized replication without relying on external message brokers or cloud queues.

Sources: `mempalace/logstream.py:1-31()`, `docs/rfcs/003-agent-logstream-coordination.md:1-50()`, `docs/rfcs/004-replicated-palace.md:1-50()`

---

## 1. Storage Architecture & `logstream.sqlite3`

The logstream resides within the active palace directory as `logstream.sqlite3`. Operating independently from vector embedding indexes or ChromaDB instances, it relies purely on SQLite configured with Write-Ahead Logging (WAL) to support concurrent read and write operations across multiple agent processes.

The underlying SQLite schema consists of three core tables:
- `events`: Stores immutable coordination messages, routing properties, and status fields.
- `artifacts`: Stores raw, verbatim content payloads (such as patches, logs, or files) keyed by SHA-256 digests and size limits.
- `event_artifacts`: Relational mapping table linking events to one or more stored artifacts.

```mermaid
graph TD
    subcode["Code Entity Space: mempalace/logstream.py"]
        LS[Logstream] --> DB["logstream.sqlite3"]
        DB --> T1["events Table"]
        DB --> T2["artifacts Table"]
        DB --> T3["event_artifacts Table"]
    end
    subnl["Natural Language Space"]
        LS --> |"Append & Query"| EVT["Immutable Events"]
        DB --> |"WAL Concurrency"| FLEET["Agent Fleet Coordination"]
    end
```
Sources: `mempalace/logstream.py:1-45()`, `tests/test_logstream.py:51-68()`

---

## 2. Event Semantics, Statuses, & Data Model

Every event inside the logstream is an immutable structure containing routing parameters, timestamps, and an optional body payload. 

### Event Fields and Constraints
- `id`: Server-generated unique identifier produced by `_new_id(prefix)` [mempalace/logstream.py:95-104()], combining a readable UTC filename timestamp and a cryptographic random hex suffix.
- `type`: Dotted lowercase ASCII identifiers (e.g., `task.request`, `patch.ready`, `event.ack`), validated via `_sanitize_event_type` [mempalace/logstream.py:127-136()].
- `stream` & `room`: Hierarchical categorization strings (e.g., stream `project/mempalace`, room `delegation`).
- `topic`: Optional sub-lane grouping for parallel tracks.
- `correlation_id`: Identifier linking requests, replies, and acknowledgements across sessions.
- `from_agent` & `to_agent`: Structured agent identities following the `host:harness:project` convention.
- `status`: Lifecycle state restricted to the frozen set: `open`, `claimed`, `ready`, `applied`, `blocked`, `failed`, `superseded` [mempalace/logstream.py:70-72()].

```mermaid
sequenceDiagram
    participant Requester as "mac-claude"
    participant LS as "Logstream.append_event()"
    participant Store as "logstream.sqlite3"
    participant Worker as "windows-codex"

    Requester->>LS: "append_event(type='task.request', correlation_id='task_123')"
    LS->>Store: "INSERT INTO events (id, type, status, ...)"
    Store-->>LS: "Row committed (seq, created_at)"
    LS-->>Requester: "Event dict returned"
    Worker->>LS: "wait_events(correlation_id='task_123')"
    LS-->>Worker: "Matching event delivered"
```
Sources: `mempalace/logstream.py:70-136()`, `website/concepts/agent-logstream.md:22-58()`

---

## 3. Coordination Primitives: Append, List, Wait, and Ack

The core `Logstream` class exposes four primary operations for inter-agent communication:

- `append_event(...)`: Validates routing parameters, checks size thresholds (`DEFAULT_MAX_BODY_BYTES`, `MAX_METADATA_BYTES`), serializes optional metadata dictionaries to canonical JSON, and commits a new immutable record [mempalace/logstream.py:24-28()].
- `list_events(...)`: Queries events with optional filters (`stream`, `room`, `type`, `to_agent`, `from_agent`, `correlation_id`, `status`), bounded by `limit` and ordered via `since_event_id` or `before_event_id`.
- `wait_events(...)`: Implements a polling long-poll loop using exponential backoff with jitter (`_POLL_BASE_S` to `_POLL_MAX_S`), blocking up to `timeout_ms` (capped at `MAX_WAIT_TIMEOUT_MS`) until matching events appear [mempalace/logstream.py:62-65()].
- `ack_event(...)`: Appends an explicit `event.ack` record referencing a prior event ID to update status or record completion without mutating historical records.

Sources: `mempalace/logstream.py:180-350()`, `tests/test_logstream.py:94-159()`

---

## 4. The Cursor Rule & Watch Mechanics

To guarantee reliable stream consumption across distributed or multi-master replicas, MemPalace enforces the **Cursor Rule**: consumers must resume processing exclusively using `since_event_id` rather than wall-clock timestamps (`since_created_at`).

```mermaid
flowchart TD
    A["Incoming Stream Request"] --> B{"Has since_event_id?"}
    B -->|Yes| C["Query WHERE rowid > anchor (ORDER BY rowid ASC)"]
    B -->|No| D["Query latest events (ORDER BY rowid DESC)"]
    C --> E["Deterministic Append Order Preserved"]
    D --> E
```
Sources: `integrations/shared/coordination-protocol.md:112-135()`, `website/concepts/agent-logstream.md:148-163()`

---

## 5. Task & Artifact / Patch Submission

Tasks and artifacts abstract raw logstream events into developer-friendly workflows:
- **Tasks**: Encapsulate goals, base commits, branch names, and definitions of done (`mempalace task create`). They post a structured `task.request` event to the logstream.
- **Artifacts**: Store exact payloads (such as unified diffs or test logs) into the `artifacts` table via `put_artifact`, generating a SHA-256 hash and associating them with events via `event_artifacts` [tests/test_cli_logstream.py:77-90()].
- **Patches**: The `mempalace_patch_submit` workflow bundles artifact creation and event posting (`patch.ready`) into a single atomic action, allowing worker agents to deliver code diffs securely.

Sources: `tests/test_cli_logstream.py:92-126()`, `website/concepts/agent-logstream.md:59-108()`

---

## 6. Real-Time Streaming (SSE) & Multi-Master Logsync

For dashboard consumers and real-time watchers, the hub serves logstream events over Server-Sent Events (SSE) via `GET /logstream/stream`. 

Under RFC 004, multi-master replication is coordinated through `mempalace/logsync.py` and `mempalace/hlc.py`:
- **Hybrid Logical Clocks (HLC)**: Maintain causal ordering across independent machine clocks using `HybridLogicalClock`, bounding future drift via `MAX_FUTURE_DRIFT_MS`.
- **Anti-Entropy Engine**: Replicas exchange version vectors (`/sync/version_vector`) and missing operations (`/sync/ops`) to achieve deterministic convergence across disconnected partitions.

```mermaid
graph TD
    subcode["Code Entity Space: mempalace/logsync.py & hlc.py"]
        HLC["HybridLogicalClock.tick()"] --> OP["Logsync Op-Log Entry"]
        SYNC["sync_with_peer()"] --> NET["HTTP /sync/* Endpoints"]
        NET --> APPLY["Idempotent Apply to Logstream"]
    end
    subnl["Natural Language Space"]
        HLC --> |"Causal Ordering"| CONVERGE["Multi-Master Convergence"]
        SYNC --> |"Anti-Entropy"| FLEET_SYNC["Decentralized Replica Synchronization"]
    end
```
Sources: `mempalace/logsync.py:1-90()`, `tests/test_logsync.py:95-141()`, `docs/rfcs/004-replicated-palace.md:85-112()`

---

## 7. The Shared Coordination Protocol

Agents operating within a MemPalace hub adhere to the coordination protocol defined in `integrations/shared/coordination-protocol.md`:
1. **Identity Setup**: Every agent uses a stable `host:harness:project` identifier for `from_agent` fields.
2. **Delegation Loop**: Requesters post `task.request` events, wait on `correlation_id` matches, retrieve patches via SHA-256-verified artifacts, and close the loop with an explicit `ack`.
3. **Worker Protocol**: Workers claim tasks (`status=claimed`), perform work on designated branches, submit patches via `patch.ready`, and report completion or blocks without leaving requesters hanging.

Sources: `integrations/shared/coordination-protocol.md:25-108()`, `mempalace/instructions/shared_brain_rules.md:1-50()`

---

# Page: Remote Server & Deployment

# Remote Server & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [Dockerfile](Dockerfile)
- [Dockerfile.gpu](Dockerfile.gpu)
- [benchmarks/search_benchmark.py](benchmarks/search_benchmark.py)
- [deploy/docker-compose.server.yml](deploy/docker-compose.server.yml)
- [deploy/mempalace-server.service](deploy/mempalace-server.service)
- [deploy/server.env.example](deploy/server.env.example)
- [docker-compose.yml](docker-compose.yml)
- [docker-entrypoint.sh](docker-entrypoint.sh)
- [mempalace/cli/cmd_serve.py](mempalace/cli/cmd_serve.py)
- [mempalace/cli/parser.py](mempalace/cli/parser.py)
- [mempalace/mcp_server/http.py](mempalace/mcp_server/http.py)
- [scripts/docker-smoke.sh](scripts/docker-smoke.sh)
- [tests/test_hub_token_selection.py](tests/test_hub_token_selection.py)
- [tests/test_idle_watchdog_exit.py](tests/test_idle_watchdog_exit.py)
- [tests/test_mcp_http_transport.py](tests/test_mcp_http_transport.py)
- [tests/test_search_benchmark.py](tests/test_search_benchmark.py)
- [tests/test_serve.py](tests/test_serve.py)
- [website/guide/remote-server.md](website/guide/remote-server.md)

</details>



## Purpose and Scope
This page covers running MemPalace as a shared remote server for multi-agent and team coordination. It details the HTTP/SSE transport implementation in the MCP server, the concurrency readers-writer locking model, hub token security and selection (`mempalace serve`), production systemd deployment, and containerization via Docker images and automated GitHub Actions publishing.

Sources: `website/guide/remote-server.md:1-25`[], `mempalace/cli/cmd_serve.py:72-82`[]

---

## 1. HTTP Transport & Concurrency Model

MemPalace exposes its Model Context Protocol (MCP) server over an optional HTTP transport layer [tests/test_mcp_http_transport.py:2-3](). To prevent slow vector/palace searches from starving concurrent protocol handshakes and independent readers, `mempalace/mcp_server/http.py` implements a custom readers-writer lock (`_RWLock`) [mempalace/mcp_server/http.py:10-15]().

```mermaid
graph TD
    ClientReq["HTTP POST /mcp"] --> Dispatch["_http_dispatch"]
    Dispatch --> CheckMethod{"Method Type?"}
    CheckMethod -->|Protocol Method| Protocol["initialize / ping / tools/list (Lock-Free)"]
    CheckMethod -->|Palace Read| ReadLock["_HTTP_REQUEST_LOCK.acquire_read()"]
    CheckMethod -->|Palace Write| WriteLock["_HTTP_REQUEST_LOCK.acquire_write()"]
    ReadLock --> RunRead["Execute Read Tool (e.g. mempalace_search)"]
    WriteLock --> RunWrite["Execute Write Tool (e.g. mine/store)"]

    style ClientReq fill:#fff,stroke:#333,stroke-width:2px
    style Dispatch fill:#fff,stroke:#333,stroke-width:2px
    style Protocol fill:#fff,stroke:#333,stroke-width:2px
    style ReadLock fill:#fff,stroke:#333,stroke-width:2px
    style WriteLock fill:#fff,stroke:#333,stroke-width:2px
```
*Diagram 1: HTTP transport request dispatch and concurrency control mapping natural language request types to `_RWLock` and `_HTTP_REQUEST_LOCK` methods.*

Sources: `mempalace/mcp_server/http.py:10-161`[], `tests/test_mcp_http_transport.py:88-181`[]

---

## 2. Turnkey Remote Server (`mempalace serve`) & Token Security

The `mempalace serve` CLI command wraps the HTTP MCP server with security defaults [mempalace/cli/cmd_serve.py:72-82](). When binding to network interfaces (`0.0.0.0`), a bearer token is mandatory and resolved via `load_or_create_server_token()` [mempalace/cli/cmd_serve.py:120-127]().

```mermaid
graph TD
    Init["cmd_serve(args)"] --> CheckHost{"Is Loopback Host?"}
    CheckHost -->|Yes & No Proxy| Tokenless["Allow Tokenless Execution"]
    CheckHost -->|No / Proxied| ResolveToken["server_registry.load_or_create_server_token()"]
    ResolveToken --> FileCheck["Check ~/.mempalace/server/<key>/token (0600 perms)"]
    FileCheck -->|Missing/Corrupt| GenToken["Generate Strong Token & Atomically Write"]
    FileCheck -->|Exists| ReadToken["Read Stored Token"]
    GenToken --> InjectEnv["Inject MEMPALACE_MCP_HTTP_TOKEN into Subprocess Env"]
    ReadToken --> InjectEnv
    InjectEnv --> ExecServer["os.execve('mempalace.mcp_server')"]

    style Init fill:#fff,stroke:#333,stroke-width:2px
    style ResolveToken fill:#fff,stroke:#333,stroke-width:2px
    style GenToken fill:#fff,stroke:#333,stroke-width:2px
    style InjectEnv fill:#fff,stroke:#333,stroke-width:2px
```
*Diagram 2: Credential resolution flow inside `cmd_serve` showing secure token generation, strict permission checks, and environment-only credential passing.*

### Client Token Selection & 401 Retry
Local clients interacting with a palace hub use `HubClient` [tests/test_hub_token_selection.py:1-10]() to discover credentials. Tokens are loaded with priority given to the palace-specific token file over ambient environment variables [tests/test_hub_token_selection.py:27-36](). If an HTTP request fails with a `401 Unauthorized`, `HubClient` automatically rotates to the next available token candidate and retries [tests/test_hub_token_selection.py:68-95]().

Sources: `mempalace/cli/cmd_serve.py:72-166`[], `tests/test_serve.py:75-126`[], `tests/test_hub_token_selection.py:1-126`[]

---

## 3. Production Deployment & Systemd Integration

For enterprise or multi-agent team deployments, MemPalace ships with a production-ready `systemd` service unit template (`deploy/mempalace-server.service`) [deploy/mempalace-server.service:1-12]().

### Hardening & Lifecycle Rules
The systemd unit enforces strict sandboxing and security restrictions [deploy/mempalace-server.service:46-61]() and configures restart parameters to handle startup write-lock refusals cleanly:
* `NoNewPrivileges=true` and `ProtectSystem=strict` [deploy/mempalace-server.service:47-48]()
* `ReadWritePaths=/var/lib/mempalace` [deploy/mempalace-server.service:60]()
* `RestartPreventExitStatus=2` — prevents infinite restart loops when another process holds the palace writer lease [deploy/mempalace-server.service:32-44]().

Sources: `deploy/mempalace-server.service:1-65`[], `website/guide/remote-server.md:1-151`[]

---

## 4. Docker Images, Publishing & Smoke Testing

MemPalace provides multi-architecture container images (`linux/amd64` and `linux/arm64`) published via GitHub Actions [-.github/workflows/docker-publish.yml:1-117]().

### CI Smoke Test Pipeline
Before any image is published to the GitHub Container Registry (`ghcr.io`), the CI workflow executes `./scripts/docker-smoke.sh` [-.github/workflows/docker-publish.yml:25-57]() which validates:
1. `docker-compose.yml` and `deploy/docker-compose.server.yml` configuration parsing [scripts/docker-smoke.sh:59-71]().
2. CLI entrypoint dispatch (`cli --version` and bare flag passthrough) [scripts/docker-smoke.sh:73-80]().
3. Project directory mining (`mine /work`) [scripts/docker-smoke.sh:82-98]().
4. Verbatim search recall across container boundaries [scripts/docker-smoke.sh:100-108]().
5. Interactive JSON-RPC handshake and MCP tool invocation over stdio [scripts/docker-smoke.sh:110-166]().

Sources: `-.github/workflows/docker-publish.yml:1-139`[], `scripts/docker-smoke.sh:1-172`[], `docker-compose.yml:1-36`[]

---

# Page: Testing & Benchmarks

# Testing & Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/benchmarks/conftest.py](tests/benchmarks/conftest.py)
- [tests/benchmarks/data_generator.py](tests/benchmarks/data_generator.py)
- [tests/benchmarks/report.py](tests/benchmarks/report.py)
- [tests/benchmarks/test_chromadb_stress.py](tests/benchmarks/test_chromadb_stress.py)
- [tests/benchmarks/test_ingest_bench.py](tests/benchmarks/test_ingest_bench.py)
- [tests/benchmarks/test_knowledge_graph_bench.py](tests/benchmarks/test_knowledge_graph_bench.py)
- [tests/benchmarks/test_layers_bench.py](tests/benchmarks/test_layers_bench.py)
- [tests/benchmarks/test_mcp_bench.py](tests/benchmarks/test_mcp_bench.py)
- [tests/benchmarks/test_memory_profile.py](tests/benchmarks/test_memory_profile.py)
- [tests/benchmarks/test_palace_boost.py](tests/benchmarks/test_palace_boost.py)
- [tests/benchmarks/test_recall_threshold.py](tests/benchmarks/test_recall_threshold.py)
- [tests/benchmarks/test_search_bench.py](tests/benchmarks/test_search_bench.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_dialect.py](tests/test_dialect.py)
- [tests/test_searcher.py](tests/test_searcher.py)

</details>



The MemPalace test suite ensures the reliability of memory ingestion, retrieval, and the integrity of the dual-storage backend (ChromaDB and SQLite). It encompasses unit tests for core logic, integration tests for the MCP server and CLI, in-repo performance gates (`tests/benchmarks/`) [tests/benchmarks/data_generator.py:1-15](), and a specialized model evaluation framework.

For details on infrastructure and fixtures, see [Unit & Integration Tests](#10.1). For benchmark suites and recall evaluation, see [Benchmarks & Recall Evaluation](#10.2). For model evaluation, see [Model Evaluation Framework](#10.3).

---

### Testing Strategy & Infrastructure Overview

MemPalace employs a multi-layered testing strategy that prioritizes environment isolation and deterministic behavior. To prevent tests from corrupting a developer's local palace, the suite uses a global redirection of `HOME` and `USERPROFILE` environment variables to temporary directories during the test session [tests/conftest.py:20-31](). This redirection occurs at module load time to capture initializations in the `mcp_server` and `KnowledgeGraph` [tests/conftest.py:7-11]().

To maintain test speed and stability, the suite uses a deterministic `_StableTestEmbeddingFunction` for standard unit tests, bypassing the native ONNX embedding path unless specifically testing embedding models [tests/conftest.py:48-96](), [tests/conftest.py:117-148]().

#### System Testing Architecture
The following diagram illustrates how the test infrastructure bridges natural language configuration space to code entities during test execution.

**Test Isolation & Data Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["TestEnvironmentIsolation"] --> B["TempHomeDirectory"]
    end

    subgraph "CodeEntitySpace"
        B -- "Initializes" --> C["mempalace.config.MempalaceConfig"]
        C --> D["mempalace.knowledge_graph.KnowledgeGraph"]
        C --> E["mempalace.backends.chroma.ChromaBackend"]
        E --> F["chromadb.PersistentClient"]
    end

    subgraph "TestFixtures"
        G["_StableTestEmbeddingFunction"] -- "Mocks" --> E
        H["_reset_loaded_mcp_writer_state"] -- "Cleans" --> D
    end
```
Sources: [tests/conftest.py:1-193]()

---

### Unit & Integration Tests

The core test suite is located in the `tests/` directory and mirrors the package structure. It utilizes `pytest` and relies heavily on shared fixtures to provide pre-populated data structures.

*   **Backend Conformance**: Tests in `tests/test_searcher.py` and backend test suites verify that storage queries correctly construct `where` filters and handle exact vs fallback search paths [tests/test_searcher.py:28-68]().
*   **Dialect & Compression**: Tests in `tests/test_dialect.py` verify the AAAK compression logic, ensuring entity detection, emotion extraction, and zettel encoding function correctly [tests/test_dialect.py:11-38]().
*   **MCP Server Isolation**: The cleanup fixtures ensure that process-global MCP writer states and database connections are released between tests [tests/conftest.py:151-193]().

For detailed coverage of conftest fixtures, HOME isolation, MCP cache reset, backend conformance helpers, and surrogate hardening tests, see [Unit & Integration Tests](#10.1).

Sources: [tests/conftest.py:1-193](), [tests/test_searcher.py:28-68](), [tests/test_dialect.py:11-38]()

---

### Benchmarks & Performance Gates

The `tests/benchmarks/` suite provides in-repo performance and regression gates. It uses `PalaceDataGenerator` to construct deterministic projects and measures query latency, recall@k, ingestion throughput, and memory profile scaling [tests/benchmarks/data_generator.py:234-248](), [tests/benchmarks/report.py:34-45]().

| Benchmark Module | Target Subsystem | Key Metrics Tracked |
| :--- | :--- | :--- |
| `test_search_bench.py` | Searcher & Retrieval | `avg_latency_ms`, `p50_ms`, `p95_ms`, `recall_at_k` [tests/benchmarks/test_search_bench.py:18-100]() |
| `test_memory_profile.py` | RSS & Heap Allocations | `rss_start_mb`, `rss_growth_mb`, `top_10_growth_kb` [tests/benchmarks/test_memory_profile.py:35-181]() |
| `test_ingest_bench.py` | Miner & Chunking | `files_per_sec`, `drawers_per_sec`, `peak_rss_mb` [tests/benchmarks/test_ingest_bench.py:36-132]() |
| `test_knowledge_graph_bench.py` | Temporal KG SQLite | `triples_per_sec`, `avg_ms_with_rels` [tests/benchmarks/test_knowledge_graph_bench.py:18-81]() |

**Benchmark & Performance Architecture**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        A["BenchmarkConfiguration"] --> B["ScaleLevels"]
    end

    subgraph "CodeEntitySpace"
        B --> C["tests.benchmarks.data_generator.PalaceDataGenerator"]
        C -- "Populates" --> D["mempalace.searcher.search_memories"]
        C -- "Populates" --> E["mempalace.knowledge_graph.KnowledgeGraph"]
        D --> F["tests.benchmarks.report.record_metric"]
        E --> F
    end

    subgraph "RegressionGates"
        F -- "Writes JSON" --> G["mempalace_bench_results.json"]
        G -- "Checked By" --> H["tests.benchmarks.report.check_regression"]
    end
```
Sources: [tests/benchmarks/data_generator.py:234-248](), [tests/benchmarks/report.py:16-117](), [tests/benchmarks/test_search_bench.py:18-56]()

For details on LongMemEval, LoCoMo, ConvoMem, and data generator parameters, see [Benchmarks & Recall Evaluation](#10.2). For model evaluation candidates and runner tasks, see [Model Evaluation Framework](#10.3).

Sources: [tests/benchmarks/data_generator.py:1-568](), [tests/benchmarks/report.py:1-117](), [tests/benchmarks/test_search_bench.py:1-178]()

---

# Page: Unit & Integration Tests

# Unit & Integration Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mempalace/mcp_server/tools_kg.py](mempalace/mcp_server/tools_kg.py)
- [mempalace/palace/mine_lock.py](mempalace/palace/mine_lock.py)
- [tests/_mcp_server_helpers.py](tests/_mcp_server_helpers.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/mcp/test_kg.py](tests/mcp/test_kg.py)
- [tests/test_chroma_collection_lock.py](tests/test_chroma_collection_lock.py)
- [tests/test_clean_lone_surrogates.py](tests/test_clean_lone_surrogates.py)
- [tests/test_clean_nul_bytes.py](tests/test_clean_nul_bytes.py)
- [tests/test_dialect.py](tests/test_dialect.py)
- [tests/test_mcp_server_package.py](tests/test_mcp_server_package.py)
- [tests/test_mine_lock_lifecycle.py](tests/test_mine_lock_lifecycle.py)
- [tests/test_palace_locks.py](tests/test_palace_locks.py)
- [tests/test_revisions.py](tests/test_revisions.py)
- [tests/test_searcher.py](tests/test_searcher.py)

</details>



The MemPalace test suite is designed for speed and reliability by enforcing strict environment isolation and utilizing a mock-heavy architecture. This allows for comprehensive testing of the Model Context Protocol (MCP) server, CLI commands, database locks, and complex data processing pipelines (mining, deduplication, repair, surrogate hardening) without requiring a live ChromaDB instance or persistent disk state.

Sources: [tests/conftest.py:1-12]()

---

## Test Infrastructure & Environment Isolation

MemPalace uses `pytest` as its primary test runner. To prevent tests from accidentally reading or writing to the user's real memory palace (typically located in `~/.mempalace`), the suite implements a global environment redirection strategy in `tests/conftest.py`.

### HOME Redirection
Upon module load, `conftest.py` intercepts and redirects standard home directory environment variables (`HOME`, `USERPROFILE`, `HOMEDRIVE`, `HOMEPATH`) to a session-scoped temporary directory [tests/conftest.py:20-31](). This ensures that any module-level initialisations—such as the instantiation of the `KnowledgeGraph` or `MempalaceConfig`—are confined to a throwaway location.

### MCP Cache & Backend Reset
The MCP server caches its ChromaDB client and collection for performance. To ensure test independence, helper functions reset process-global MCP writer states, releasing locks and clearing read-only/error flags between tests [tests/conftest.py:151-178](). Additionally, `_release_palace_anchors` closes anchor connections on `chroma.sqlite3` after each test to prevent descriptor leaks across temporary palaces [tests/conftest.py:179-194]().

### Core Fixtures
The following fixtures provide the building blocks for most tests:

| Fixture / Helper | Purpose | Implementation |
|:---|:---|:---|
| `_stable_embedding_function_for_tests` | Replaces native ONNX embedding with a deterministic in-process function (`_StableTestEmbeddingFunction`) to prevent native session crashes on Windows/Linux [tests/conftest.py:117-149]() | [tests/conftest.py:52-96]() |
| `_release_palace_anchors` | Closes SQLite anchors on `chroma.sqlite3` post-test to protect file descriptors [tests/conftest.py:179-194]() | [tests/conftest.py:179-194]() |
| `_reset_loaded_mcp_writer_state` | Releases process-global MCP writer state and normalizes locks [tests/conftest.py:151-178]() | [tests/conftest.py:151-178]() |

Sources: [tests/conftest.py:20-194]()

---

## Natural Language Space to Code Entity Space: Lock & Concurrency Architecture

The following diagram bridges conceptual system operations (Natural Language Space) to exact code entities (Code Entity Space) for concurrency, process locking, and write safety.

```mermaid
graph TD
    subgraph "Natural Language Space"
        N_LOCK["Concurrent Palace Mine Protection"]
        N_COL["ChromaCollection Write Serialization"]
        N_STALE["Stale Inode Re-try on Unlink"]
    end

    subgraph "Code Entity Space"
        E_MINE_LOCK["mempalace.palace.mine_palace_lock"]
        E_CHROMA_COL["mempalace.backends.chroma.ChromaCollection"]
        E_ACQUIRE["mempalace.palace.mine_lock._acquire_open_mine_lock_file"]
        E_CLEAN["mempalace.palace.mine_lock._cleanup_mine_lock_file"]
    end

    N_LOCK -->|"invokes context manager"| E_MINE_LOCK
    N_COL -->|"wraps upsert / add / delete"| E_CHROMA_COL
    E_CHROMA_COL -->|"triggers guard"| E_MINE_LOCK
    N_STALE -->|"detects mismatch via"| E_ACQUIRE
    E_ACQUIRE -->|"reaps via"| E_CLEAN
```

Sources: [tests/test_palace_locks.py:20-28](), [tests/test_chroma_collection_lock.py:34-36](), [mempalace/palace/mine_lock.py:6-28](), [mempalace/palace/mine_lock.py:137-146]()

---

## Lock & Concurrency Testing

A critical part of the test suite covers the prevention of HNSW index corruption, runaway mining fan-out, and cross-process deadlocks.

### Palace-Level Locking
`tests/test_palace_locks.py` verifies the behavior of `mine_palace_lock`. It uses a `multiprocessing` context with the `spawn` method to ensure true cross-process locking semantics [tests/test_palace_locks.py:31-42]().
* **Serialization:** Validates that two processes contending for the same palace result in the second process receiving a `MineAlreadyRunning` exception [tests/test_palace_locks.py:136-162]().
* **Cross-Thread Re-entrancy:** Confirms that process-wide re-entrancy allows different threads in the same process (e.g., MCP worker threads using `ThreadingHTTPServer`) to pass through the lock without self-conflicting [tests/test_palace_locks.py:81-118]().

### ChromaCollection Integration
`tests/test_chroma_collection_lock.py` ensures that direct MCP/backend writers calling `ChromaCollection.add`, `upsert`, `update`, or `delete` automatically serialize against `mine_palace_lock` [tests/test_chroma_collection_lock.py:1-169](). If a mine is in flight, writes raise `MineAlreadyRunning` rather than corrupting HNSW files concurrently [tests/test_chroma_collection_lock.py:136-179]().

### Mine Lock Lifecycle & Stale Inode Handling
`tests/test_mine_lock_lifecycle.py` exercises lock file cleanup, Windows sharing violations, and POSIX unlinked inode retry logic (`_stale_waiter_target`) where a waiter waking on an unlinked lock inode detects the stale handle and retries on the current pathname [tests/test_mine_lock_lifecycle.py:151-206]().

Sources: [tests/test_palace_locks.py:31-162](), [tests/test_chroma_collection_lock.py:1-179](), [tests/test_mine_lock_lifecycle.py:151-206]()

---

## Natural Language Space to Code Entity Space: Surrogate Sanitization Architecture

The following diagram bridges conceptual string sanitization and protocol safety (Natural Language Space) to exact code functions and MCP tool handlers (Code Entity Space).

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_SURR["Malformed UTF-16 Surrogate Injection"]
        NL_CLEAN["Unicode Sanitized Payload"]
        NL_TOOL["MCP Tool Execution Gateway"]
    end

    subgraph "Code Entity Space"
        CE_STRIP["mempalace.config.strip_lone_surrogates"]
        CE_CONTENT["mempalace.config.sanitize_content"]
        CE_KGVAL["mempalace.config.sanitize_kg_value"]
        CE_ADD_DRAWER["mempalace.mcp_server.tools_write.tool_add_drawer"]
        CE_KG_ADD["mempalace.mcp_server.tools_kg.tool_kg_add"]
    end

    NL_SURR --> CE_STRIP
    CE_STRIP --> CE_CONTENT
    CE_STRIP --> CE_KGVAL
    NL_TOOL --> CE_ADD_DRAWER
    NL_TOOL --> CE_KG_ADD
    CE_ADD_DRAWER --> CE_CONTENT
    CE_KG_ADD --> CE_KGVAL
```

Sources: [tests/test_clean_lone_surrogates.py:20-100](), [mempalace/mcp_server/tools_kg.py:105-110]()

---

## Encoding & Surrogate Hardening Tests

`tests/test_clean_lone_surrogates.py` validates protection against lone UTF-16 surrogates (`U+D800`–`U+DFFF`) that MCP clients (such as Claude Desktop or WorkBuddy) occasionally inject [tests/test_clean_lone_surrogates.py:9-18]().

### Unit & Sanitizer Tests
* **`strip_lone_surrogates()`:** Verifies that unpaired high/low surrogates are replaced with `` while valid astral code points (like emojis written with `\U0001f600`) and standard multi-byte characters pass through cleanly [tests/test_clean_lone_surrogates.py:27-56]().
* **Sanitizer Integration:** Ensures `sanitize_content` [tests/test_clean_lone_surrogates.py:83-86]() and `sanitize_kg_value` [tests/test_clean_lone_surrogates.py:88-91]() strip surrogates inline, allowing downstream hashing and database operations (`sha256`, ChromaDB upserts) to execute without raising `UnicodeEncodeError` [tests/test_clean_lone_surrogates.py:61-74]().

### End-to-End MCP Tool Integration
Tests confirm that tools like `tool_add_drawer`, `tool_check_duplicate`, `tool_search`, `tool_update_drawer`, and knowledge graph operations safely sanitize payloads containing surrogate sequences without returning internal errors [tests/test_clean_lone_surrogates.py:111-169]().

Sources: [tests/test_clean_lone_surrogates.py:1-169]()

---

## Storage, Revision, & Searcher Testing

### Drawer Revisions
`tests/test_revisions.py` covers revision history tracking in `mempalace.revisions`:
* **Append & Load:** Verifies that `append_drawer_revision` creates missing palace directories and writes line-delimited JSON records that `load_drawer_revisions` retrieves [tests/test_revisions.py:12-22]().
* **Torn Line Resilience:** Confirms that incomplete or corrupted JSON lines are safely skipped during load operations [tests/test_revisions.py:24-34]().
* **Purging & Concurrency:** Tests `purge_drawer_revisions` for filtering stale revisions and handling concurrent appends mid-purge [tests/test_revisions.py:36-87]().

### Searcher & Query Filtering
`tests/test_searcher.py` exercises `search_memories` and `build_where_filter`:
* **Where Clause Composition:** Asserts that `build_where_filter` correctly nests `$and` operators when multiple constraints (wing, room, source_file) are provided, or returns single filters bare [tests/test_searcher.py:28-68]().
* **Source File & BM25 Fallback:** Verifies exact full-path matching on `source_file` and ensures filtering holds even when falling back to BM25-only SQLite search [tests/test_searcher.py:113-153]().

Sources: [tests/test_revisions.py:1-130](), [tests/test_searcher.py:28-153]()

---

## MCP Server Package & Protocol Suite

`tests/test_mcp_server_package.py` and `tests/mcp/` test the modularized MCP server package structure:
* **Fragment Encapsulation:** Asserts that implementation fragments (such as `_guards`, `_session`, `tools_read`, `tools_write`, `protocol`, `http`) raise an `ImportError` when imported directly, enforcing public entry points [tests/test_mcp_server_package.py:12-43]().
* **CLI & Import Independence:** Verifies that importing `mempalace.mcp_server` parses no command-line flags from the importing program's `sys.argv`, preventing host application conflicts [tests/test_mcp_server_package.py:115-141]().
* **Stdio Protection:** Confirms that standard I/O redirection handles and standard streams are properly managed and re-protected across package reloads [tests/test_mcp_server_package.py:64-94]().

Sources: [tests/test_mcp_server_package.py:1-209]()

---

# Page: Benchmarks & Recall Evaluation

# Benchmarks & Recall Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.python-version](.python-version)
- [benchmarks/BENCHMARKS.md](benchmarks/BENCHMARKS.md)
- [benchmarks/HYBRID_MODE.md](benchmarks/HYBRID_MODE.md)
- [benchmarks/convomem_bench.py](benchmarks/convomem_bench.py)
- [benchmarks/locomo_bench.py](benchmarks/locomo_bench.py)
- [benchmarks/longmemeval_bench.py](benchmarks/longmemeval_bench.py)
- [benchmarks/membench_bench.py](benchmarks/membench_bench.py)
- [benchmarks/model_eval/tasks/room_classification/score.py](benchmarks/model_eval/tasks/room_classification/score.py)
- [benchmarks/search_benchmark.py](benchmarks/search_benchmark.py)
- [tests/benchmarks/conftest.py](tests/benchmarks/conftest.py)
- [tests/benchmarks/data_generator.py](tests/benchmarks/data_generator.py)
- [tests/benchmarks/report.py](tests/benchmarks/report.py)
- [tests/benchmarks/test_chromadb_stress.py](tests/benchmarks/test_chromadb_stress.py)
- [tests/benchmarks/test_ingest_bench.py](tests/benchmarks/test_ingest_bench.py)
- [tests/benchmarks/test_knowledge_graph_bench.py](tests/benchmarks/test_knowledge_graph_bench.py)
- [tests/benchmarks/test_layers_bench.py](tests/benchmarks/test_layers_bench.py)
- [tests/benchmarks/test_mcp_bench.py](tests/benchmarks/test_mcp_bench.py)
- [tests/benchmarks/test_memory_profile.py](tests/benchmarks/test_memory_profile.py)
- [tests/benchmarks/test_palace_boost.py](tests/benchmarks/test_palace_boost.py)
- [tests/benchmarks/test_recall_threshold.py](tests/benchmarks/test_recall_threshold.py)
- [tests/benchmarks/test_search_bench.py](tests/benchmarks/test_search_bench.py)
- [tests/test_hub_token_selection.py](tests/test_hub_token_selection.py)
- [tests/test_search_benchmark.py](tests/test_search_benchmark.py)

</details>



The `benchmarks/` suite and `tests/benchmarks/` in-repo performance gates provide quantitative validation of system performance across academic recall benchmarks, real-world scale thresholds, memory profiling, and private search algorithm evaluations.

## Benchmark Suite Overview

The evaluation suite spans external academic memory benchmarks (`longmemeval_bench.py`, `locomo_bench.py`, `convomem_bench.py`), controlled search primitive harnesses (`search_benchmark.py`), and in-repo pytest performance gates (`tests/benchmarks/`).

| Benchmark Script | Target Dataset | Core Metrics | Key Functions / Classes |
| :--- | :--- | :--- | :--- |
| `longmemeval_bench.py` | LongMemEval (500 questions) | Recall@k, NDCG@k, Session/Turn level | `build_palace_and_retrieve()`, `_fresh_collection()` [benchmarks/longmemeval_bench.py:146-163]() |
| `locomo_bench.py` | LoCoMo (10 conversations) | Retrieval recall, categories (1-5) | `load_conversation_sessions()`, `build_corpus_from_sessions()` [benchmarks/locomo_bench.py:98-132]() |
| `convomem_bench.py` | ConvoMem (75k+ QA pairs) | Message-level evidence match | `retrieve_for_item()`, `load_evidence_items()` [benchmarks/convomem_bench.py:111-150]() |
| `search_benchmark.py` | Private benchmark cases | Hit rate, MRR, NDCG, RRF, latency p95 | `LocalPalaceSearchSource`, `reciprocal_rank_fusion()` [benchmarks/search_benchmark.py:108-134]() |

Sources: [benchmarks/longmemeval_bench.py:1-163](), [benchmarks/locomo_bench.py:98-132](), [benchmarks/convomem_bench.py:111-150](), [benchmarks/search_benchmark.py:108-134]()

---

## Natural Language Space to Code Entity Space: Benchmark Harness Architecture

The following diagram bridges conceptual benchmark runner titles to their exact Python modules and function call hierarchies in `benchmarks/`.

Title: Benchmark Execution Pipeline Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        LME["LongMemEval Harness"] -->| "500 Haystack Questions" | LME_RUN["longmemeval_bench.py"]
        LOC["LoCoMo Multi-Hop Eval"] -->| "10 Conversations" | LOC_RUN["locomo_bench.py"]
        CON["ConvoMem QA Suite"] -->| "Sampled Evidence Items" | CON_RUN["convomem_bench.py"]
        PRV["Private Search Bench"] -->| "Text-Free Judgments" | SRV_RUN["search_benchmark.py"]
    end

    subgraph "Code Entity Space"
        LME_RUN -->|"calls"| BP["build_palace_and_retrieve() in longmemeval_bench.py"]
        BP -->|"calls"| FC["_fresh_collection() in longmemeval_bench.py"]
        LOC_RUN -->|"calls"| LCS["load_conversation_sessions() in locomo_bench.py"]
        LCS -->|"calls"| BCS["build_corpus_from_sessions() in locomo_bench.py"]
        CON_RUN -->|"calls"| LEI["load_evidence_items() in convomem_bench.py"]
        LEI -->|"calls"| RTI["retrieve_for_item() in convomem_bench.py"]
        SRV_RUN -->|"instantiates"| LPS["LocalPalaceSearchSource in search_benchmark.py"]
        SRV_RUN -->|"invokes"| RRF["reciprocal_rank_fusion() in search_benchmark.py"]
    end
```
Sources: [benchmarks/longmemeval_bench.py:146-163](), [benchmarks/locomo_bench.py:98-132](), [benchmarks/convomem_bench.py:111-150](), [benchmarks/search_benchmark.py:108-159]()

---

## Hybrid Retrieval Mode & Search Benchmarking

As detailed in `benchmarks/HYBRID_MODE.md`, raw semantic vector search achieves 96.6% R@5 on LongMemEval, but specific noun matches and temporal references benefit from hybrid re-ranking [benchmarks/HYBRID_MODE.md:14-30]().

### Hybrid Fused Scoring Pipeline
1. **Semantic Stage**: Query `ChromaDB` for the top 50 candidates using vector embeddings [benchmarks/HYBRID_MODE.md:37-38]().
2. **Keyword Overlap Stage**: Extract question keywords (stripping stop words) and calculate overlap fraction. Reduce distance via `fused_dist = dist * (1.0 - 0.30 * overlap)` [benchmarks/HYBRID_MODE.md:40-50]().
3. **Temporal Date Boost**: Parse time offsets (e.g., "four weeks ago") and apply proximity boosts relative to question timestamps [benchmarks/HYBRID_MODE.md:79-93]().
4. **Assistant-Reference Pass**: For prompts mentioning assistant utterances, execute a second-pass full-text index on top candidate sessions [benchmarks/HYBRID_MODE.md:98-113]().

Sources: [benchmarks/HYBRID_MODE.md:14-113]()

---

## Natural Language Space to Code Entity Space: Hybrid & Search Ranking

Title: Search Fusion and Ranking Architecture Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        H1["Hybrid v1 Keyword Boost"] --> H1_MOD["longmemeval_bench.py hybrid logic"]
        H2["Temporal Date Proximity"] --> H2_MOD["longmemeval_bench.py temporal parsing"]
        SRCH["Private Search Source"] --> SRCH_MOD["LocalPalaceSearchSource"]
        FUSION["Reciprocal Rank Fusion"] --> RRF_MOD["reciprocal_rank_fusion()"]
    end

    subgraph "Code Entity Space"
        H1_MOD -->|"computes"| OV["overlap calculation in longmemeval_bench.py"]
        H2_MOD -->|"computes"| TD["target_date & days_diff in longmemeval_bench.py"]
        SRCH_MOD -->|"calls"| OPEN["_open_collection() in search_benchmark.py"]
        OPEN -->|"returns"| GET_COL["get_collection() in mempalace.palace"]
        RRF_MOD -->|"combines"| S_HIT["SearchHit objects in search_benchmark.py"]
    end
```
Sources: [benchmarks/HYBRID_MODE.md:33-122](), [benchmarks/longmemeval_bench.py:163-200](), [benchmarks/search_benchmark.py:135-180]()

---

## In-Repo Performance Gates & Profiling (`tests/benchmarks/`)

The in-repo performance suite (`tests/benchmarks/`) uses pytest markers (`@pytest.mark.benchmark`) to enforce latency bounds, memory growth limits, and scale stability.

### Key Test Modules
*   **Data Generation (`data_generator.py`)**: `PalaceDataGenerator` generates deterministic project hierarchies, drawers, and Knowledge Graph triples for scale testing [tests/benchmarks/data_generator.py:15-20]().
*   **Memory Profiling (`test_memory_profile.py`)**: Uses `tracemalloc` and `psutil` to track RSS growth across repeated `search_memories()` and `tool_status()` calls [tests/benchmarks/test_memory_profile.py:35-111]().
*   **Layer Latency (`test_layers_bench.py`)**: Benchmarks `MemoryStack.wake_up()` and `Layer1.generate()` latency across drawer counts (500 to 5,000) [tests/benchmarks/test_layers_bench.py:32-93]().
*   **Recall Thresholds (`test_recall_threshold.py`)**: Concentrates drawers into a single room to evaluate embedding retrieval limits without hierarchical room filtering [tests/benchmarks/test_recall_threshold.py:104-152]().
*   **Reporting (`report.py`)**: Records metrics into structured JSON summaries (`/tmp/mempalace_bench_results.json`) [tests/benchmarks/report.py:1-20]().

Title: Performance Gates and Profiling Pipeline

```mermaid
graph TD
    subgraph "Performance Test Execution"
        DG["PalaceDataGenerator (data_generator.py)"] -->|"populate_palace_directly()"| PAL[("ChromaDB Palace")]
        PAL --> T_MEM["TestSearchMemoryProfile (test_memory_profile.py)"]
        PAL --> T_LAY["TestWakeUpCost (test_layers_bench.py)"]
        PAL --> T_THR["TestRecallThresholdSingleRoom (test_recall_threshold.py)"]
    end

    subgraph "Metric Collection"
        T_MEM & T_LAY & T_THR -->|"record_metric()"| REP["record_metric() (report.py)"]
        REP -->|"JSON Export"| JSON["Benchmark JSON Report"]
    end
```
Sources: [tests/benchmarks/data_generator.py:1-20](), [tests/benchmarks/test_memory_profile.py:35-111](), [tests/benchmarks/test_layers_bench.py:32-93](), [tests/benchmarks/test_recall_threshold.py:104-152](), [tests/benchmarks/report.py:1-20]()

---

## Reproduction & CLI Commands

To execute benchmarks and performance gates locally:

```bash
# Run LongMemEval benchmark
python benchmarks/longmemeval_bench.py data/longmemeval_s_cleaned.json --mode hybrid

# Run private search benchmark
python benchmarks/search_benchmark.py --dataset benchmarks/datasets/private.jsonl

# Run in-repo performance gates via pytest
uv run pytest tests/benchmarks/ -m benchmark
```

Sources: [benchmarks/longmemeval_bench.py:25-30](), [benchmarks/search_benchmark.py:1-20](), [tests/benchmarks/test_memory_profile.py:34-35]()

---

# Page: Model Evaluation Framework

# Model Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/model_eval/candidates.yaml](benchmarks/model_eval/candidates.yaml)
- [benchmarks/model_eval/datasets/README.md](benchmarks/model_eval/datasets/README.md)
- [benchmarks/model_eval/datasets/calibration/dataset.de.jsonl](benchmarks/model_eval/datasets/calibration/dataset.de.jsonl)
- [benchmarks/model_eval/datasets/calibration/dataset.jsonl](benchmarks/model_eval/datasets/calibration/dataset.jsonl)
- [benchmarks/model_eval/datasets/calibration/labels.jsonl](benchmarks/model_eval/datasets/calibration/labels.jsonl)
- [benchmarks/model_eval/datasets/entity_extraction/dataset.hi.jsonl](benchmarks/model_eval/datasets/entity_extraction/dataset.hi.jsonl)
- [benchmarks/model_eval/datasets/entity_extraction/dataset.jsonl](benchmarks/model_eval/datasets/entity_extraction/dataset.jsonl)
- [benchmarks/model_eval/datasets/entity_extraction/labels.jsonl](benchmarks/model_eval/datasets/entity_extraction/labels.jsonl)
- [benchmarks/model_eval/datasets/memory_extraction/dataset.jsonl](benchmarks/model_eval/datasets/memory_extraction/dataset.jsonl)
- [benchmarks/model_eval/datasets/memory_extraction/labels.jsonl](benchmarks/model_eval/datasets/memory_extraction/labels.jsonl)
- [benchmarks/model_eval/datasets/memory_extraction/labels.ko.jsonl](benchmarks/model_eval/datasets/memory_extraction/labels.ko.jsonl)
- [benchmarks/model_eval/datasets/room_classification/dataset.hi.jsonl](benchmarks/model_eval/datasets/room_classification/dataset.hi.jsonl)
- [benchmarks/model_eval/datasets/room_classification/dataset.it.jsonl](benchmarks/model_eval/datasets/room_classification/dataset.it.jsonl)
- [benchmarks/model_eval/datasets/room_classification/dataset.jsonl](benchmarks/model_eval/datasets/room_classification/dataset.jsonl)
- [benchmarks/model_eval/datasets/room_classification/dataset.ko.jsonl](benchmarks/model_eval/datasets/room_classification/dataset.ko.jsonl)
- [benchmarks/model_eval/datasets/room_classification/labels.jsonl](benchmarks/model_eval/datasets/room_classification/labels.jsonl)
- [benchmarks/model_eval/datasets/room_classification/room_lists.jsonl](benchmarks/model_eval/datasets/room_classification/room_lists.jsonl)
- [benchmarks/model_eval/metrics.py](benchmarks/model_eval/metrics.py)
- [benchmarks/model_eval/orchestrator.py](benchmarks/model_eval/orchestrator.py)
- [benchmarks/model_eval/reports/2026-05-10-analysis.md](benchmarks/model_eval/reports/2026-05-10-analysis.md)
- [benchmarks/model_eval/reports/2026-05-10-z690-ex-glacial.md](benchmarks/model_eval/reports/2026-05-10-z690-ex-glacial.md)
- [benchmarks/model_eval/reports/2026-05-13-multilingual.md](benchmarks/model_eval/reports/2026-05-13-multilingual.md)
- [benchmarks/model_eval/results/.gitignore](benchmarks/model_eval/results/.gitignore)
- [benchmarks/model_eval/results/2026-05-10-cloud-z690-ex-glacial.csv](benchmarks/model_eval/results/2026-05-10-cloud-z690-ex-glacial.csv)
- [benchmarks/model_eval/results/2026-05-10-spotcheck-qwen3.csv](benchmarks/model_eval/results/2026-05-10-spotcheck-qwen3.csv)
- [benchmarks/model_eval/results/2026-05-10-z690-ex-glacial.csv](benchmarks/model_eval/results/2026-05-10-z690-ex-glacial.csv)
- [benchmarks/model_eval/results/2026-05-11-cloud-z690-ex-glacial.csv](benchmarks/model_eval/results/2026-05-11-cloud-z690-ex-glacial.csv)
- [benchmarks/model_eval/results/2026-05-11-modern-z690-ex-glacial.csv](benchmarks/model_eval/results/2026-05-11-modern-z690-ex-glacial.csv)
- [benchmarks/model_eval/runner.py](benchmarks/model_eval/runner.py)
- [benchmarks/model_eval/summarize.py](benchmarks/model_eval/summarize.py)
- [benchmarks/model_eval/tasks/entity_extraction/score.py](benchmarks/model_eval/tasks/entity_extraction/score.py)
- [benchmarks/model_eval/tasks/memory_extraction/score.py](benchmarks/model_eval/tasks/memory_extraction/score.py)
- [benchmarks/model_eval/tasks/room_classification/prompts.py](benchmarks/model_eval/tasks/room_classification/prompts.py)
- [benchmarks/model_eval/translate_datasets.py](benchmarks/model_eval/translate_datasets.py)

</details>



### Purpose and Scope
The model evaluation framework (`benchmarks/model_eval/`) provides an automated benchmarking pipeline designed to assess the performance, accuracy, latency, and hardware utilization of local and cloud LLMs when executing core MemPalace cognitive tasks [benchmarks/model_eval/orchestrator.py:1-14](). It tests models across structured classification, entity extraction, memory synthesis, and calibration workloads in multiple languages to maintain rigorous quality gates for production model selection.

---

## 1. Orchestrator & Candidate Matrix (`orchestrator.py`, `candidates.yaml`)

The orchestrator manages the evaluation matrix across model candidates, tasks, and execution modes, persisting results to structured CSV files [benchmarks/model_eval/orchestrator.py:1-14](). 

Candidate definitions are specified in `benchmarks/model_eval/candidates.yaml`, which categorizes models into tiers (`tier1`, `tier2`, `tier3`, `modern`, `community`, and `cloud`) based on parameter size, quantization format (`q4_K_M`, `q8_0`, `fp16`, `qat`), and deployment target [benchmarks/model_eval/candidates.yaml:1-15]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ModelEvaluationRequest"] --> B["CandidateSelectionTier"]
        B --> C["TaskAndModeSelection"]
    end
    subgraph "CodeEntitySpace"
        C --> D["orchestrator.load_candidates()"]
        D --> E["orchestrator.parse_tasks()"]
        E --> F["orchestrator.main()"]
        F --> G["runner.run()"]
    end
    style A stroke:#333,stroke-width:2px
    style G stroke:#333,stroke-width:2px

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 1: Orchestration Flow from CLI Arguments to Matrix Execution.*

**Sources:** `benchmarks/model_eval/orchestrator.py:1-114`, `benchmarks/model_eval/candidates.yaml:1-22`

---

## 2. Runner & Execution Pipeline (`runner.py`)

The runner executes a single `(model, task, mode)` triple, coordinating prompt construction, LLM inference via `mempalace.llm_client`, thinking-token filtering, timing extraction, and scoring [benchmarks/model_eval/runner.py:1-45]().

To maintain consistency across diverse model families, MemPalace classification tasks enforce thinking-token disabled execution (`think=False`) via `_classify_with_timing` [benchmarks/model_eval/runner.py:127-145](). This keeps hybrid reasoning models in fast-instruct mode and ensures benchmarks measure production code paths [benchmarks/model_eval/runner.py:132-136]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["RawDatasetSample"] --> B["PromptConstruction"]
        B --> C["LLMInferenceExecution"]
    end
    subgraph "CodeEntitySpace"
        C --> D["runner._build_prompt()"]
        D --> E["runner._classify_with_timing()"]
        E --> F["metrics.strip_thinking_tokens()"]
        F --> G["runner._score_one()"]
        G --> H["runner.Result"]
    end
    style A stroke:#333,stroke-width:2px
    style H stroke:#333,stroke-width:2px

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 2: Single-Triple Execution Pipeline.*

**Sources:** `benchmarks/model_eval/runner.py:1-45`, `benchmarks/model_eval/runner.py:127-182`

---

## 3. Task Suites & Scoring Modules (`tasks/`)

The evaluation framework includes four primary task suites implemented under `benchmarks/model_eval/tasks/`:

1. **Room Classification (`room_classification`)**: Evaluates closed-set categorical routing and open-set semantic routing using embedding similarity against target room lists [benchmarks/model_eval/runner.py:151-176]().
2. **Entity Extraction (`entity_extraction`)**: Measures Precision, Recall, and F1 score on JSON-structured entity recognition from conversation fragments [benchmarks/model_eval/runner.py:163-178]().
3. **Memory Extraction (`memory_extraction`)**: Evaluates memory coverage, hallucination rate, and type accuracy against gold-standard memory objects [benchmarks/model_eval/runner.py:165-180]().
4. **Calibration (`calibration`)**: Tests sentence classification and behavioral calibration across exact-match categories [benchmarks/model_eval/runner.py:149-172]().

**Sources:** `benchmarks/model_eval/runner.py:41-45`, `benchmarks/model_eval/runner.py:149-182`

---

## 4. Metrics, VRAM Polling & Timing (`metrics.py`)

The `metrics.py` module handles hardware telemetry and statistical aggregation [benchmarks/model_eval/metrics.py:1-15](). Key functions and classes include:

* **`TimingSample` & `TimingAggregate`**: Extracts end-to-end latency (`e2e_ms`), time-to-first-token (`ttft_ms`), and generation speed (`tps`), computing p50 and p95 percentiles [benchmarks/model_eval/metrics.py:56-124]().
* **`VRAMPoller`**: Samples GPU memory usage periodically via `nvidia-smi` to capture peak residency during inference blocks [benchmarks/model_eval/metrics.py:164-190]().
* **`vram_resident_mb`**: Queries Ollama's `/api/ps` HTTP endpoint to determine active VRAM residency [benchmarks/model_eval/metrics.py:140-162]().
* **`strip_thinking_tokens`**: Removes `` tags from model generations and inspects raw response structures for reasoning fields [benchmarks/model_eval/metrics.py:32-50]().

**Sources:** `benchmarks/model_eval/metrics.py:1-191`

---

## 5. Summarization & Analysis Reports (`summarize.py`, `reports/`)

Raw CSV outputs generated by the orchestrator are rendered into markdown analysis reports using `summarize.py` [benchmarks/model_eval/summarize.py:1-16](). The summarizer builds:
* Per-task accuracy rankings and speed tables [benchmarks/model_eval/summarize.py:46-86]().
* VRAM consumption comparisons (resident vs peak memory) [benchmarks/model_eval/summarize.py:89-118]().
* Production qualification filters (e.g., models meeting $\text{accuracy} \ge 0.80$ and $\text{e2e p50} \le 500\text{ms}$) [benchmarks/model_eval/summarize.py:121-166]().

Human-authored reports, such as `reports/2026-05-10-analysis.md` and multilingual evaluations (`reports/2026-05-13-multilingual.md`), interpret these metrics to establish recommended production tier lists and evaluate cloud-tier performance ceilings [benchmarks/model_eval/reports/2026-05-10-analysis.md:1-32]().

**Sources:** `benchmarks/model_eval/summarize.py:1-169`, `benchmarks/model_eval/reports/2026-05-10-analysis.md:1-32`

---

## 6. Multilingual Datasets & Evaluation Scope

Task datasets reside in `benchmarks/model_eval/datasets/`, organized by task and localized into multiple languages (`en`, `de`, `fr`, `hi`, `it`, `ko`, `ru`) [benchmarks/model_eval/reports/2026-05-13-multilingual.md:1-10](). Multilingual evaluations assess cross-lingual degradation across memory extraction and room classification, verifying that local models maintain robust entity recognition and semantic routing in non-English execution contexts [benchmarks/model_eval/reports/2026-05-13-multilingual.md:81-98]().

**Sources:** `benchmarks/model_eval/reports/2026-05-13-multilingual.md:1-120`

---

# Page: CI/CD & Contributing

# CI/CD & Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/deploy-docs.yml](.github/workflows/deploy-docs.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/release-native.yml](.github/workflows/release-native.yml)
- [.github/workflows/version-guard.yml](.github/workflows/version-guard.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [crates/mempalace-py/Cargo.toml](crates/mempalace-py/Cargo.toml)
- [crates/mempalace-py/pyproject.toml](crates/mempalace-py/pyproject.toml)
- [docs/RELEASING.md](docs/RELEASING.md)
- [scripts/check_versions.py](scripts/check_versions.py)
- [tests/test_version_consistency.py](tests/test_version_consistency.py)
- [tests/test_version_guard.py](tests/test_version_guard.py)
- [website/.vitepress/config.mts](website/.vitepress/config.mts)

</details>



This page provides an overview of release engineering, automated testing workflows, and project contribution standards for MemPalace. The codebase relies on a multi-OS GitHub Actions pipeline, strict version guards across Python and Rust components, and automated publishing pipelines to maintain reliability across diverse developer environments and AI execution harnesses.

For deep technical details, see the child pages:
- **[CI Pipeline & Quality Gates](#11.1)**
- **[Developer Guide & Project Conventions](#11.2)**
- **[Rust Workspace (crates/)](#11.3)**

---

### CI/CD Architecture Overview

The MemPalace automation ecosystem coordinates Python linting, multi-platform test matrices, Rust workspace checks, documentation generation, and OIDC-based PyPI publishing. 

#### System Workflow: CI/CD Execution Pipeline
The following diagram maps the high-level CI/CD stages to their respective configuration files and execution scripts in the codebase:

```mermaid
graph TD
    subgraph "Trigger_Stage" ["Triggers & Version Guard"]
        "Push_PR"[".github/workflows/ci.yml"] --> "Version_Check"[".github/workflows/version-guard.yml"]
        "Version_Check" --> "Scripts_Verify"["scripts/check_versions.py"]
    end

    subgraph "Test_Matrix" ["Multi-OS Testing"]
        "Push_PR" --> "Linux_Job"["ubuntu-latest (Python 3.10-3.13)"]
        "Push_PR" --> "Win_Job"["windows-latest (HNSW Retry)"]
        "Push_PR" --> "Mac_Job"["macos-latest"]
        "Push_PR" --> "Rust_Job"[".github/workflows/release-native.yml"]
    end

    subgraph "Deployment" ["Publishing & Docs"]
        "Tag_Push"[".github/workflows/publish.yml"] --> "PyPI_OIDC"["Trusted Publishing (PyPI)"]
        "Dev_Push"[".github/workflows/deploy-docs.yml"] --> "VitePress_Build"["website/.vitepress/config.mts"]
    end

    "Linux_Job" & "Win_Job" & "Mac_Job" & "Rust_Job" --> "Merge_Gate"["Quality Gates Passed"]
```
Sources: [.github/workflows/ci.yml:1-131](), [.github/workflows/version-guard.yml:1-68](), [scripts/check_versions.py:1-39](), [.github/workflows/publish.yml:1-124](), [.github/workflows/deploy-docs.yml:1-53]()

---

### 11.1 CI Pipeline & Quality Gates

The CI pipeline executes comprehensive validation across Linux, Windows, and macOS environments [.github/workflows/ci.yml:10-107](). It enforces linting parity using exact tool version pins [.github/workflows/ci.yml:98-100](), [tests/test_version_consistency.py:65-97](), monitors code coverage thresholds, and cross-checks version manifests across the repository [.github/workflows/version-guard.yml:33-39]().

For detailed information on the test matrix, error retry workarounds for Windows HNSW segments, version guards, and documentation deployments, see **[CI Pipeline & Quality Gates](#11.1)**.

Sources: [.github/workflows/ci.yml:1-131](), [.github/workflows/version-guard.yml:1-68](), [tests/test_version_consistency.py:65-97](), [.github/workflows/deploy-docs.yml:1-67]()

---

### 11.2 Developer Guide & Project Conventions

Contributing to MemPalace requires adherence to established project conventions regarding code organization, styling, dependency management, and commit formatting. 

#### Entity Mapping: Contribution Touchpoints
The following diagram connects common contribution workflows to their respective target files and modules within the codebase:

```mermaid
graph LR
    subgraph "Contributor_Actions" ["Contribution Workflows"]
        "Action_Version"[["Bump Package Version"]]
        "Action_MCP"[["Add MCP Tool"]]
        "Action_Native"[["Build Rust Extension"]]
    end

    subgraph "Code_Entities" ["Target Code Entities"]
        "Entity_Version"["mempalace/version.py"]
        "Entity_Manifest"[".github/workflows/version-guard.yml"]
        "Entity_Server"["mempalace/mcp_server.py"]
        "Entity_Cargo"["crates/mempalace-py/Cargo.toml"]
        "Entity_Maturin"["crates/mempalace-py/pyproject.toml"]
    end

    "Action_Version" --> "Entity_Version"
    "Action_Version" --> "Entity_Manifest"
    "Action_MCP" --> "Entity_Server"
    "Action_Native" --> "Entity_Cargo"
    "Action_Native" --> "Entity_Maturin"
```
Sources: [.github/workflows/version-guard.yml:8-21](), [crates/mempalace-py/Cargo.toml:1-20](), [crates/mempalace-py/pyproject.toml:1-14]()

For comprehensive instructions on setting up a local development environment (`pip install -e '.[dev]'`), code style rules, and commit guidelines, see **[Developer Guide & Project Conventions](#11.2)**.

Sources: [CONTRIBUTING.md:1-138](), [docs/RELEASING.md:1-119](), [tests/test_version_consistency.py:1-97]()

---

### 11.3 Rust Workspace (crates/)

MemPalace incorporates a high-performance Rust core workspace located under `crates/`. This workspace houses `mempalace-core` for vector and storage primitives, `mempalace-py` which exposes PyO3 Python bindings, and `mempalace-cli` for standalone binary packaging.

For details on the Cargo workspace layout, PyO3 extension integration, and native wheel compilation via Maturin, see **[Rust Workspace (crates/)](#11.3)**.

Sources: [crates/mempalace-py/Cargo.toml:1-20](), [crates/mempalace-py/pyproject.toml:1-14](), [.github/workflows/release-native.yml:1-106]()

---

# Page: CI Pipeline & Quality Gates

# CI Pipeline & Quality Gates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/deploy-docs.yml](.github/workflows/deploy-docs.yml)
- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/release-native.yml](.github/workflows/release-native.yml)
- [.github/workflows/version-guard.yml](.github/workflows/version-guard.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Dockerfile](Dockerfile)
- [Dockerfile.gpu](Dockerfile.gpu)
- [crates/mempalace-py/Cargo.toml](crates/mempalace-py/Cargo.toml)
- [crates/mempalace-py/pyproject.toml](crates/mempalace-py/pyproject.toml)
- [docker-compose.yml](docker-compose.yml)
- [docker-entrypoint.sh](docker-entrypoint.sh)
- [docs/RELEASING.md](docs/RELEASING.md)
- [scripts/check_versions.py](scripts/check_versions.py)
- [scripts/docker-smoke.sh](scripts/docker-smoke.sh)
- [tests/test_version_consistency.py](tests/test_version_consistency.py)
- [tests/test_version_guard.py](tests/test_version_guard.py)
- [website/.vitepress/config.mts](website/.vitepress/config.mts)

</details>



The CI pipeline ensures cross-platform compatibility, static code guarantees, and secure artifact releases for MemPalace. It validates stateful vector stores (ChromaDB), SQLite knowledge graphs, Rust workspace bindings (`mempalace-core`, `mempalace-py`), and multi-harness plugin manifests across Linux, Windows, and macOS.

Sources: `[.github/workflows/ci.yml:1-131]()`, `[.github/workflows/version-guard.yml:1-68]()`

---

## CI Workflow Architecture & Matrix

The continuous integration architecture runs on GitHub Actions, triggering on pushes and pull requests to `main` and `develop` [/.github/workflows/ci.yml:3-7](). It uses a parallel matrix configuration across operating systems and Python versions to catch environment-specific bugs, particularly with filesystem locks, SQLite drivers, and ChromaDB vector indexes.

### CI Execution Pipeline

```mermaid
graph TD
    subgraph "Triggers"
        A["git push / PR"] --> B["GitHub Actions Trigger"]
    end

    subgraph "Job Matrix"
        B --> J1["test-linux (Python 3.10, 3.11, 3.13)"]
        B --> J2["test-windows (Python 3.13)"]
        B --> J3["test-macos (Python 3.13)"]
        B --> J4["test-milvus (milvus-lite extra)"]
        B --> J5["lint (ruff check / format)"]
        B --> J6["test-rust (cargo test / clippy)"]
    end

    subgraph "Quality Checks & Enforcement"
        J1 --> P1["pytest --cov=mempalace"]
        J2 --> P2["pytest --reruns 2 (HNSW mitigation)"]
        J3 --> P3["pytest --cov=mempalace"]
        J4 --> P4["pytest test_milvus_backend.py"]
        J5 --> R1["ruff check . && ruff format --check ."]
        J6 --> C1["cargo clippy -- -D warnings"]
    end

    subgraph "Outcomes"
        P1 --> S["CI Success"]
        P2 --> S
        P3 --> S
        P4 --> S
        R1 --> S
        C1 --> S
    end
```
**Sources:** `[.github/workflows/ci.yml:9-130]()`

### Test Matrix Overview

| Job Name | Target OS | Python / Runtime | Scope & Purpose |
| :--- | :--- | :--- | :--- |
| `test-linux` | `ubuntu-latest` | Python 3.10, 3.11, 3.13 | Primary coverage gate across multiple interpreter versions [[.github/workflows/ci.yml:10-14]](). |
| `test-windows` | `windows-latest` | Python 3.13 | Validates Windows filesystem paths and applies HNSW retry mitigations [[.github/workflows/ci.yml:26-49]](). |
| `test-macos` | `macos-latest` | Python 3.13 | Validates Unix-like path normalization on macOS [[.github/workflows/ci.yml:50-60]](). |
| `test-milvus` | `ubuntu-latest` | Python 3.12 | Measures code coverage for `mempalace/backends/milvus.py` using `milvus-lite` [[.github/workflows/ci.yml:61-81]](). |
| `lint` | `ubuntu-latest` | Python 3.11 | Enforces static formatting and lint constraints via strict `ruff` pinning [[.github/workflows/ci.yml:82-101]](). |
| `test-rust` | Matrix (OS) | Stable Rust + Py3.12 | Runs `cargo test`, `cargo clippy`, and native PyO3 wheel binding tests [[.github/workflows/ci.yml:102-130]](). |

Sources: `[.github/workflows/ci.yml:10-130]()`

---

## Ruff Lint/Format & Version Consistency

Static analysis is enforced through `ruff` and custom repository consistency checks.

### Lint Job Implementation
The `lint` job installs a strictly pinned version of `ruff==0.16.6` [[.github/workflows/ci.yml:98]()], matching `pyproject.toml` and `.pre-commit-config.yaml` [[.pre-commit-config.yaml:7]()]. It executes:
```bash
ruff check .
ruff format --check .
```
Sources: `[.github/workflows/ci.yml:99-100]()`, `[.pre-commit-config.yaml:1-11]()`

### Pin Drift Prevention (`test_ruff_pins_match`)
To prevent invisible drift between CI linting rules and local developer environments, `tests/test_version_consistency.py` defines `test_ruff_pins_match()` [/[tests/test_version_consistency.py:65-97]()]. This test reads `pyproject.toml`, `.github/workflows/ci.yml`, and `.pre-commit-config.yaml`, asserting that all three reference the exact same `ruff` revision string.

Sources: `[tests/test_version_consistency.py:25-97]()`

---

## Version Guard & check_versions.py

MemPalace maintains version consistency across multiple configuration and metadata files using `scripts/check_versions.py` [/[scripts/check_versions.py:1]()], driven by `.github/workflows/version-guard.yml` [/[.github/workflows/version-guard.yml:1-68]()].

### Version Manifest Sources
The single source of truth is `mempalace/version.py`, which must match:
1. `pyproject.toml`
2. `.claude-plugin/marketplace.json`
3. `.claude-plugin/plugin.json`
4. `.codex-plugin/plugin.json`
5. `.dsh-plugin/package.json`
6. `integrations/openclaw/SKILL.md`

Sources: `[.github/workflows/version-guard.yml:8-14]()`, `[docs/RELEASING.md:95-99]()`

---

## Publish, Release-Native & Docs Deploy Workflows

### PyPI Publishing (`publish.yml`)
Releases are published automatically to PyPI via OIDC Trusted Publishing [/[.github/workflows/publish.yml:1-124]()]. 
* **Trigger**: Fired on GitHub `release: [published]` or manual `workflow_dispatch` input [[.github/workflows/publish.yml:27-36]]().
* **Safety Checks**: Validates that the release tag matches `mempalace/version.py` [[.github/workflows/publish.yml:99-112]()], and that the checked-out commit is a direct ancestor of `main` [[.github/workflows/publish.yml:84-97]]().
* **Environment Gate**: Pauses on the `pypi` GitHub Environment awaiting required reviewer approval before executing `pypa/gh-action-pypi-publish` [[.github/workflows/publish.yml:45-48, 123-124]]().

Sources: `[.github/workflows/publish.yml:1-124]()`

### Native Wheels & Binaries (`release-native.yml`)
The `release-native.yml` workflow builds multi-architecture PyO3 wheels (`mempalace-py`) and standalone binaries (`mempalace-native`) across Linux, macOS, and Windows via `maturin` and Rust toolchains [/[.github/workflows/release-native.yml:1-106]()]. Built artifacts are attached directly to GitHub releases upon tagging [[.github/workflows/release-native.yml:90-106]]().

Sources: `[.github/workflows/release-native.yml:1-106]()`

### Documentation Deployment (`deploy-docs.yml`)
Documentation is built with VitePress using `bun` (version `1.1.38`) and deployed to GitHub Pages when changes land on `develop` [/[.github/workflows/deploy-docs.yml:1-67]()].

Sources: `[.github/workflows/deploy-docs.yml:1-67]()`

---

## Docker Smoke Test

Before publishing images to GHCR, `.github/workflows/docker-publish.yml` executes a mandatory `smoke` job [/[.github/workflows/docker-publish.yml:25-57]()].

### Smoke Test Procedure (`scripts/docker-smoke.sh`)
1. **Compose Configuration Check**: Runs `docker compose config` against default and server Compose files [/[scripts/docker-smoke.sh]()].
2. **Container CLI Execution**: Exercises `mempalace mine` and text ingestion inside an isolated container instance.
3. **Verbatim Retrieval Verification**: Asserts that indexed needles can be successfully retrieved via search queries [/[.github/workflows/docker-publish.yml:21-24]()].
4. **MCP Stdio Handshake**: Sends a JSON-RPC `initialize` payload and invokes tools over standard input/output.

Sources: `[.github/workflows/docker-publish.yml:18-57]()`, `[docker-compose.yml:1-35]()`

---

## Known Windows Limitations

### ChromaDB HNSW Segment Reader Flakes
On Windows runners, ChromaDB's underlying Rust HNSW implementation intermittently encounters compaction or reader initialization errors:
* `"Failed to apply logs to the hnsw segment writer"`
* `"Error creating hnsw segment reader: Nothing found on disk"`

These errors are non-deterministic platform-specific concurrency artifacts. To prevent false negatives while maintaining rigorous gating, `.github/workflows/ci.yml` targets Windows with selective retries (`--reruns 2 --only-rerun`) specifically matching these transient errors, while Unix-based jobs run without retry flags [/[.github/workflows/ci.yml:26-49]()].

Sources: `[.github/workflows/ci.yml:26-49]()`

---

## Code Entity & Infrastructure Mapping

The following diagrams map workflow orchestrations and validation harnesses directly to their underlying code entities and source files.

### Workflow-to-Module Mapping

```mermaid
graph LR
    subgraph "CI & Release Workflows"
        CI[".github/workflows/ci.yml"]
        VG[".github/workflows/version-guard.yml"]
        PUB[".github/workflows/publish.yml"]
    end

    subgraph "Code Entity Space"
        VER["mempalace/version.py"]
        PROX["mempalace/mcp_proxy:main"]
        CLI_MOD["mempalace/cli/parser.py"]
        TST_VC["tests/test_version_consistency.py"]
        CHK_V["scripts/check_versions.py"]
    end

    CI --> |"Executes pytest"| CLI_MOD
    VG --> |"Invokes"| CHK_V
    CHK_V --> |"Parses"| VER
    TST_VC --> |"Asserts sync"| VER
    PUB --> |"Publishes entry point"| PROX
```
**Sources:** `[.github/workflows/ci.yml:1-131]()`, `[.github/workflows/version-guard.yml:1-68]()`, `[scripts/check_versions.py:1]()`, `[tests/test_version_consistency.py:1-97]()`

### Quality Gate to Test Runner Mapping

```mermaid
graph TD
    subgraph "Quality Gate Orchestrators"
        LINT_JOB["lint job (.github/workflows/ci.yml)"]
        SMOKE_JOB["smoke job (.github/workflows/docker-publish.yml)"]
        RUST_JOB["test-rust job (.github/workflows/ci.yml)"]
    end

    subgraph "Code Validation Entities"
        RUFF_CFG["ruff check & format"]
        SMK_SH["scripts/docker-smoke.sh"]
        PY_CONFORM["tests/test_backend_conformance.py"]
        RS_CORE["crates/mempalace-core"]
        PYO3_MOD["mempalace_core_rs (NativeVectorIndex)"]
    end

    LINT_JOB --> RUFF_CFG
    SMOKE_JOB --> SMK_SH
    RUST_JOB --> RS_CORE
    RUST_JOB --> PYO3_MOD
    RUST_JOB --> PY_CONFORM
```
**Sources:** `[.github/workflows/ci.yml:82-130]()`, `[.github/workflows/docker-publish.yml:25-57]()`, `[scripts/docker-smoke.sh:1-100]()`

---

# Page: Developer Guide & Project Conventions

# Developer Guide & Project Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [MISSION.md](MISSION.md)
- [benchmarks/README.md](benchmarks/README.md)
- [docs/schema.sql](docs/schema.sql)
- [examples/gemini_cli_setup.md](examples/gemini_cli_setup.md)
- [mempalace/instructions/init.md](mempalace/instructions/init.md)
- [tests/test_cli_source_adapters.py](tests/test_cli_source_adapters.py)
- [tools/render_jsonl.py](tools/render_jsonl.py)
- [website/guide/gemini-cli.md](website/guide/gemini-cli.md)
- [website/guide/getting-started.md](website/guide/getting-started.md)
- [website/index.md](website/index.md)
- [website/reference/benchmarks.md](website/reference/benchmarks.md)
- [website/reference/contributing.md](website/reference/contributing.md)

</details>



This page provides the technical specifications, procedural requirements, and architectural philosophies for contributing to the MemPalace codebase. It covers local environment setup, linting and formatting standards, extension workflows (MCP tools, CLI commands, source adapters), project utility scripts, and governance configurations.

## 1. Development Environment & Setup

MemPalace supports standard Python virtual environment workflows managed through either `uv` or `pip`.

### 1.1. Installation & Dependency Management
To set up a local development environment with all testing, linting, and property-based verification tools, use the `dev` extra [CONTRIBUTING.md:7-18]():

```bash
# Using uv (recommended)
uv sync --extra dev

# Using pip in a virtual environment
pip install -e ".[dev]"
```

It is critical to install pre-commit hooks immediately after cloning the repository to ensure that code changes adhere to the repository's formatting requirements before push [CONTRIBUTING.md:19-29]():
```bash
pre-commit install
```
The `.pre-commit-config.yaml` pins `ruff` to the exact version used in the continuous integration (CI) pipeline, preventing local and remote formatting discrepancies [CONTRIBUTING.md:23-29]().

### 1.2. Devcontainer Setup
For containerized development, the repository provides a complete `.devcontainer/` specification. The post-create script automatically executes the environment synchronization and hook installation steps inside the container environment [.devcontainer/devcontainer.json:1-15](), [.devcontainer/post-create.sh:1-5]().

### 1.3. Continuous Integration & Quality Gates
The CI test matrix runs across multiple Python versions and operating systems, enforcing strict test coverage thresholds (85% on Linux/macOS, 80% on Windows due to file-lock limitations) [CLAUDE.md:105-105]().

Sources: [CONTRIBUTING.md:7-29](), [.pre-commit-config.yaml:1-11](), [CLAUDE.md:105-105]()

---

## 2. Project Style & Conventions

### 2.1. Code Style & Formatting
*   **Formatting & Linting**: Managed via [Ruff](https://docs.astral.sh/ruff/) with a 100-character line length limit and double-quote string preferences, configured in `pyproject.toml` [CONTRIBUTING.md:124-124]().
*   **Naming Conventions**: `snake_case` is used for functions, methods, and variables; `PascalCase` is used for classes and adapters [CONTRIBUTING.md:125-125]().
*   **Docstrings & Type Hints**: Docstrings are required on all modules and public functions. Type hints should be applied wherever they improve readability [CONTRIBUTING.md:126-127]().
*   **Dependency Minimization**: Core functionality depends primarily on `ChromaDB` and `PyYAML`. New dependencies must not be introduced without prior discussion and consensus [CONTRIBUTING.md:128-128]().

### 2.2. Conventional Commits
All commit messages must follow the [Conventional Commits](https://www.conventionalcommits.org/) specification [CONTRIBUTING.md:84-89](). Supported prefixes include:
*   `feat:` — Add a new feature or capability
*   `fix:` — Correct a bug or failure
*   `docs:` — Update documentation or MCP definitions
*   `test:` — Add or update test coverage
*   `bench:` — Modify or add performance benchmarks

### 2.3. Test-Mirroring Convention
The repository enforces a strict test-mirroring pattern under the `tests/` directory. For every source module in `mempalace/`, a corresponding test module prefixed with `test_` must exist:
*   Source: `mempalace/miner.py`
*   Test: `tests/test_miner.py`

All tests must execute successfully without requiring external API keys, network access, or cloud credentials [CONTRIBUTING.md:36-36](). Shared test fixtures and Home-directory isolation helpers are maintained in `tests/conftest.py`.

Sources: [CONTRIBUTING.md:36-128](), [CLAUDE.md:100-133]()

---

## 3. Extending MemPalace

### 3.1. Adding a New MCP Tool
The Model Context Protocol (MCP) server exposes MemPalace capabilities to connected AI agents through `mempalace/mcp_server.py`.
1.  **Define the Handler**: Implement the execution function within the MCP server module.
2.  **Register the Tool**: Add the tool signature, description, and JSON schema to the tool registry dictionary.
3.  **Documentation & Claims Verification**: Update the tool reference documentation to ensure compliance with automated documentation tests (`test_readme_claims.py`).

### 3.2. Adding a New CLI Command
The command-line interface uses a command-dispatcher architecture routed through `mempalace/cli.py`.
1.  **Implement Logic**: Write the core functionality within a dedicated module (e.g., `miner.py`, `searcher.py`).
2.  **Register Command**: Define a new argument parser sub-command and hook it to the main CLI dispatcher.
3.  **Sanitize Input**: Utilize sanitization utilities such as `sanitize_name()` and `sanitize_content()` from `mempalace/config.py` on any untrusted user inputs [CLAUDE.md:132-132]().

### 3.3. Source Adapters (RFC 002)
To ingest data from external sources (e.g., Slack, Notion), implement a subclass of `BaseSourceAdapter` and register it using `register()` within `mempalace/sources.py` [tests/test_cli_source_adapters.py:13-41](). Adapters must yield structured `DrawerRecord` or `SourceItemMetadata` items [tests/test_cli_source_adapters.py:34-37](), [tests/test_cli_source_adapters.py:117-120]().

Sources: [tests/test_cli_source_adapters.py:13-41](), [tests/test_readme_claims.py:86-134]()

---

## 4. Project Utilities & Automation

### 4.1. Utilities in `scripts/` and `tools/`
*   **Version Guard (`scripts/check_versions.py`)**: Validates thirteen version declarations across eleven project files (referencing `mempalace/version.py`) to prevent release skew [CONTRIBUTING.md:97-120]().
*   **Transcript Rendering (`tools/render_jsonl.py`)**: A zero-dependency utility that converts Claude Code JSONL transcripts into readable text logs for archiving or debugging [tools/render_jsonl.py:1-43]().

### 4.2. Governance & Ownership
*   **CODEOWNERS (`.github/CODEOWNERS`)**: Defines review boundaries, establishing domain ownership for core modules, plugins (`.claude-plugin/`, `.codex-plugin/`, `.cursor-plugin/`), and CI workflows [.github/CODEOWNERS:1-19]().
*   **Dependabot (`.github/dependabot.yml`)**: Automatically tracks and proposes dependency updates for GitHub Actions and Python dependencies.

Sources: [CONTRIBUTING.md:97-120](), [tools/render_jsonl.py:1-43](), [.github/CODEOWNERS:1-19]()

---

## 5. System Data Flow & Code Entity Mapping

### 5.1. Logic to Storage Flow
The following diagram illustrates how user interfaces dispatch execution flows through core logic components down to persistence layers.

**System Data Flow: Logic to Storage**
```mermaid
graph TD
    subgraph "Interface_Layer"
        CLI["cli.py (CLI_Dispatcher)"]
        MCP["mcp_server.py (MCP_Server)"]
        HOOKS["hooks_cli.py (Auto-Save_Hooks)"]
    end

    subgraph "Logic_Layer"
        MINER["miner.py (Project_Miner)"]
        CONVO["convo_miner.py (Transcript_Miner)"]
        SEARCH["searcher.py (Semantic_Search)"]
        DIALECT["dialect.py (AAAK_Compression)"]
        LLM_CLOSET["closet_llm.py (LLM_Closet_Gen)"]
    end

    subgraph "Persistence_Layer"
        PALACE["palace.py (Shared_Ops)"]
        BACKEND["backends/chroma.py (ChromaBackend)"]
        KG["knowledge_graph.py (SQLite_KG)"]
    end

    CLI --> MINER
    CLI --> SEARCH
    CLI --> DIALECT
    CLI --> HOOKS
    MCP --> PALACE
    MCP --> KG
    MINER --> PALACE
    CONVO --> PALACE
    CONVO --> KG
    SEARCH --> PALACE
    LLM_CLOSET --> PALACE
    PALACE --> BACKEND
```
Sources: [CLAUDE.md:63-91](), [CLAUDE.md:107-124](), [mempalace/closet_llm.py:50-58]()

### 5.2. Metaphor to Code Entity Mapping
This diagram maps the conceptual "Palace" metadata hierarchy to underlying Python classes and database structures.

**Metaphor to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Palace_Metaphor"
        M_Wing["Wing (Person/Project)"]
        M_Room["Room (Topic/Session)"]
        M_Drawer["Drawer (Verbatim_Chunk)"]
        M_Closet["Closet (Index_Pointers)"]
    end

    subgraph "Code_Entity_Space"
        C_Config["mempalace.config.MempalaceConfig"]
        C_Detector["mempalace.entity_detector.EntityDetector"]
        C_Palace["mempalace.palace.PalaceOperations"]
        C_Dialect["mempalace.dialect.Dialect"]
        C_LLM["mempalace.closet_llm.LLMConfig"]
    end

    subgraph "Storage_Entity_Space"
        S_Chroma["ChromaCollection (Vector_Store)"]
        S_SQLite["knowledge_graph.db (SQLite)"]
        S_Triples["triples_table (Temporal_Facts)"]
    end

    M_Wing -- "Defined_in" --> C_Config
    M_Wing -- "Detected_by" --> C_Detector
    M_Room -- "Routed_by" --> C_Palace
    M_Drawer -- "Stored_via" --> S_Chroma
    M_Closet -- "Encoded_by" --> C_Dialect
    M_Closet -- "Enriched_by" --> C_LLM
    S_SQLite -- "Contains" --> S_Triples
```
Sources: [CLAUDE.md:11-28](), [CLAUDE.md:107-124](), [mempalace/closet_llm.py:95-125]()

---

## 6. Project Philosophy (`AGENTS.md` & `MISSION.md`)

MemPalace operates under strict architectural philosophies defined in `AGENTS.md` and `MISSION.md`:
*   **Verbatim First**: Never summarize or alter user text during ingestion. Store exact words to guarantee auditability [CONTRIBUTING.md:143-143]().
*   **Local-First Design**: All operations execute locally without mandatory cloud services, telemetry, or external API dependencies [CONTRIBUTING.md:144-144]().
*   **Zero API by Default**: Core functionality functions completely offline without requiring API keys [CONTRIBUTING.md:145-145]().
*   **Scoping, Not Magic**: Palace structures (wings, rooms, hallways) serve as metadata scoping mechanisms for underlying vector retrieval rather than opaque proprietary indexing heuristics [CONTRIBUTING.md:146-148]().

Sources: [CONTRIBUTING.md:141-148]()

---

# Page: Rust Workspace (crates/)

# Rust Workspace (crates/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [.dsh-plugin/package.json](.dsh-plugin/package.json)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [crates/mempalace-cli/Cargo.toml](crates/mempalace-cli/Cargo.toml)
- [crates/mempalace-cli/src/main.rs](crates/mempalace-cli/src/main.rs)
- [crates/mempalace-core/Cargo.toml](crates/mempalace-core/Cargo.toml)
- [crates/mempalace-core/src/lib.rs](crates/mempalace-core/src/lib.rs)
- [crates/mempalace-py/Cargo.toml](crates/mempalace-py/Cargo.toml)
- [crates/mempalace-py/pyproject.toml](crates/mempalace-py/pyproject.toml)
- [crates/mempalace-py/src/lib.rs](crates/mempalace-py/src/lib.rs)
- [integrations/openclaw/SKILL.md](integrations/openclaw/SKILL.md)
- [mempalace/backends/rust_exact.py](mempalace/backends/rust_exact.py)
- [mempalace/version.py](mempalace/version.py)
- [pyproject.toml](pyproject.toml)
- [tests/test_rust_exact_backend.py](tests/test_rust_exact_backend.py)
- [tests/test_version_consistency.py](tests/test_version_consistency.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

The MemPalace Rust workspace (`crates/`) houses performance-critical native components that accelerate vector operations, provide high-throughput CLI utilities, and expose a PyO3 bridge (`mempalace-py`) for zero-copy or efficient data transfer between Python and Rust. The workspace is managed via a top-level `Cargo.toml` workspace configuration and coordinates three primary crates alongside the `rust_exact` Python backend integration.

Sources: [Cargo.toml:1-8](), [mempalace/backends/rust_exact.py:1-8]()

---

## 1. Cargo Workspace Architecture & Member Crates

The MemPalace Cargo workspace defines three principal members sharing common package settings, edition rules (`edition = "2021"`, `rust-version = "1.88"`), and release profiles.

```mermaid
title "Workspace Layout to Code Entity Space"
graph TD
    WS["Cargo.toml Workspace"] --> Core["crates/mempalace-core"]
    WS --> Py["crates/mempalace-py"]
    WS --> Cli["crates/mempalace-cli"]
    
    subgraph "Natural Language Space"
        NC1["Core Vector Math & Indexing"]
        NC2["Python Foreign Function Interface"]
        NC3["Native Command Line Tools"]
    end
    
    NC1 -.-> Core
    NC2 -.-> Py
    NC3 -.-> Cli

    Py -->|depends on| Core
    Cli -->|depends on| Core
```

### Member Breakdown
* **`mempalace-core`**: The foundational library housing vector data structures, cosine similarity routines, parallel query workers, and SQLite loading logic for exact vector indices.
* **`mempalace-py`**: The PyO3 extension crate (`mempalace_core_rs`) that wraps `mempalace-core` data types and exposes classes like `NativeVectorIndex` to the Python interpreter.
* **`mempalace-cli`**: A native binary crate implementing high-speed utility commands and processing routines.

Sources: [Cargo.toml:1-16](), [.github/workflows/ci.yml:118-120]()

---

## 2. PyO3 Bindings & Native Vector Index (`mempalace-py`)

The `mempalace-py` crate builds a shared library loaded by Python via PyO3. It exposes `NativeVectorIndex`, which loads vector segments directly from the underlying SQLite database file (`sqlite_exact.sqlite3`) and executes parallelized cosine similarity search using Rust threading primitives.

```mermaid
title "Query Data Flow: Python to Rust Native Index"
sequenceDiagram
    participant Py as "RustExactCollection (rust_exact.py)"
    participant Rs as "NativeVectorIndex (mempalace_py)"
    participant Core as "mempalace-core"
    participant DB as "sqlite_exact.sqlite3"

    Py->>Rs: _ensure_native_index(cur)
    Rs->>DB: load_from_sqlite(db_file, collection_name)
    DB-->>Rs: Contiguous vector buffer
    Rs-->>Py: Cached _NativeVectorIndex instance
    Py->>Rs: query_parallel(q_vector, n_results, wing)
    Rs->>Core: Parallel ray/thread scan over vectors
    Core-->>Rs: Sorted top-k hits (id, distance)
    Rs-->>Py: Hits array [id, dist, ...]
```

### Key Integration Points
* **Lazy Loading & Version Caching**: `RustExactCollection._ensure_native_index` checks the SQLite index version and loads or refreshes the native index object lazily [mempalace/backends/rust_exact.py:72-88]().
* **Parallel Query Dispatch**: `native.query_parallel()` executes distance calculations across available CPU cores for the specified wing filter [mempalace/backends/rust_exact.py:165-173]().

Sources: [mempalace/backends/rust_exact.py:31-88](), [mempalace/backends/rust_exact.py:136-173]()

---

## 3. Python Consumption via the `rust_exact` Backend

The Python package interacts with the Rust workspace through the `rust_exact` backend entry point. If the native module (`mempalace_core_rs`) is absent, fails to load, or encounters an unsupported query filter, it falls back gracefully to the pure-Python / SQLite `SQLiteExactCollection` implementation.

```mermaid
title "Backend Resolution & Fallback to Code Entities"
graph TD
    Q[Query Execution] --> Check{_NativeVectorIndex available?}
    Check -->|Yes| FilterCheck{Compatible query & wing filter?}
    Check -->|No| Fallback[SQLiteExactCollection._query_once]
    FilterCheck -->|Yes| Native[RustExactCollection._query_native]
    FilterCheck -->|No| Fallback
    Native -->|Exception _NativeUnavailable| Fallback
    
    subgraph "Code Entities"
        Native -->|calls| P1["NativeVectorIndex.query_parallel"]
        Fallback -->|calls| P2["SQLiteExactCollection._query_once"]
    end
```

### Fallback Handling
* **Incompatibility triggers**: Queries containing `where_document` filters, requested embedding returns in `include`, or complex non-wing metadata filters bypass the native index and trigger `_NativeUnavailable`, falling back to `SQLiteExactCollection._query_once` [mempalace/backends/rust_exact.py:109-134]().
* **Dimension validation**: Ensures input query vector dimensions match the collection dimension stored in SQLite, raising `DimensionMismatchError` otherwise [mempalace/backends/rust_exact.py:154-158]().

Sources: [pyproject.toml:64](), [mempalace/backends/rust_exact.py:16-38](), [mempalace/backends/rust_exact.py:109-134]()

---

## 4. Native Release Pipeline & CI Quality Gates

Rust crates and PyO3 wheels are validated, tested, and built across multiple platforms in the CI workflow. Release profiles in the workspace root configure aggressive optimizations and binary stripping.

### Release Profile Settings
* **Optimization level**: `opt-level = 3` with Link-Time Optimization (`lto = true`).
* **Codegen Units**: Set to `1` for maximal optimization scope.
* **Panic strategy**: `panic = "abort"` to reduce binary footprint.
* **Stripping**: `strip = true` removes debug symbols from release artifacts.

### CI Testing & Verification Matrix
The `test-rust` CI job runs format checks (`cargo fmt`), strict clippy linting (`cargo clippy --workspace --all-targets --all-features --locked -- -D warnings`), workspace tests (`cargo test`), and compiles the wheel using `maturin`. It then enforces test suites with `MEMPALACE_REQUIRE_NATIVE=1` to guarantee that the native Rust backend passes conformance testing [.github/workflows/ci.yml:102-130]().

Sources: [Cargo.toml:17-22](), [.github/workflows/ci.yml:102-130]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [.dsh-plugin/package.json](.dsh-plugin/package.json)
- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [integrations/openclaw/SKILL.md](integrations/openclaw/SKILL.md)
- [integrations/shared/coordination-protocol.md](integrations/shared/coordination-protocol.md)
- [mempalace/config.py](mempalace/config.py)
- [mempalace/hallways.py](mempalace/hallways.py)
- [mempalace/instructions/shared_brain_rules.md](mempalace/instructions/shared_brain_rules.md)
- [mempalace/mcp_server/schemas.py](mempalace/mcp_server/schemas.py)
- [mempalace/palace_graph.py](mempalace/palace_graph.py)
- [mempalace/version.py](mempalace/version.py)
- [pyproject.toml](pyproject.toml)
- [tests/test_config.py](tests/test_config.py)
- [tests/test_hallways.py](tests/test_hallways.py)
- [tests/test_hallways_pagination.py](tests/test_hallways_pagination.py)
- [tests/test_hallways_palace_scoped.py](tests/test_hallways_palace_scoped.py)
- [tests/test_hallways_store.py](tests/test_hallways_store.py)
- [tests/test_mcp_hallways_paging.py](tests/test_mcp_hallways_paging.py)
- [tests/test_mcp_logstream.py](tests/test_mcp_logstream.py)
- [tests/test_palace_graph_tunnels.py](tests/test_palace_graph_tunnels.py)
- [uv.lock](uv.lock)
- [website/concepts/agent-logstream.md](website/concepts/agent-logstream.md)
- [website/guide/shared-brain.md](website/guide/shared-brain.md)
- [website/reference/cli.md](website/reference/cli.md)
- [website/reference/mcp-tools.md](website/reference/mcp-tools.md)

</details>



This page defines the technical terms, jargon, and domain concepts used within the MemPalace codebase. MemPalace uses a "Palace" metaphor to organize AI memory into a structured, navigable hierarchy rather than a flat search index.

## Core Concepts & Metaphors

### Palace
The top-level directory containing all persistent memory state. It includes the vector store (defaulting to ChromaDB), the SQLite knowledge graph (`knowledge_graph.sqlite3`), and the metadata registry (`.mempalace/`).
*   **Default Path:** `~/.mempalace/palace` [mempalace/config.py:284-288]()
*   **Code Entity:** `MempalaceConfig.palace_path` [mempalace/config.py:284-288]()

### Wing
The first level of the palace hierarchy. Wings categorize memory by broad context, such as a specific project (e.g., `wing_code`) or a user profile. Wing names are normalized to slugs (lowercase, underscores) to ensure consistency across different OS environments.
*   **Normalization:** Lowercases, converts spaces and hyphens to underscores, collapses dots and trims edge separators via `normalize_wing_name` [mempalace/config.py:51-66]().
*   **Code Entity:** `wing` parameter in `mine()` [mempalace/miner.py:270]() and `search_memories()` [mempalace/searcher.py:241]().

### Room
The second level of the hierarchy, representing specific topics or directories within a Wing. Files and conversation chunks are routed to rooms based on path matching or content heuristics.
*   **Detection:** Handled by room detection routines using keyword scoring and path analysis [mempalace/miner.py:349-389]().
*   **Code Entity:** `room` metadata field in collections [mempalace/miner.py:536]().

### Drawer
The fundamental unit of storage in the vector database. A drawer represents a single verbatim chunk of text (typically 800 characters) along with its metadata (wing, room, source file, chunk index).
*   **Storage:** Stored in the `mempalace_drawers` collection [mempalace/palace.py:35]().
*   **Code Entity:** `upsert_drawer_batch` [mempalace/miner.py:521-551]().

### Closet
A specialized collection (`mempalace_closets`) used for high-level indexing and AAAK dialect storage. Closets act as a "ranking signal" that boosts the relevance of specific drawers during hybrid search.
*   **Code Entity:** `get_closets_collection` [mempalace/palace.py:34]().
*   **Search Integration:** Closet-derived drawer ID extraction [mempalace/searcher.py:179-190]().

### Hallway & Tunnel
Navigational structures constructed from drawer metadata. Hallways represent common thematic corridors, while tunnels link disparate wings via shared rooms or entities.
*   **Code Entity:** `palace_graph.py` and `hallways.py` [mempalace/palace_graph.py:1-16]().

Sources: [mempalace/config.py:51-66](), [mempalace/miner.py:270](), [mempalace/palace.py:34-35](), [mempalace/palace_graph.py:1-16]()

---

## Technical Components & Jargon

### AAAK (Abbreviation/Acronym/Asynchronous/K-structure)
A compression dialect used in the L1 memory layer. It packs entities, topics, and emotional context into dense, token-efficient strings (e.g., "Zettel" format).
*   **Code Entity:** `Dialect` class [mempalace/dialect.py:10]().
*   **Key Functions:** `compress()`, `encode_zettel()` [mempalace/dialect.py:116-140]().

### Knowledge Graph (KG)
A temporal entity-relationship graph stored in SQLite. It tracks facts about entities using triples (subject, predicate, object) with temporal validity windows.
*   **Storage:** `knowledge_graph.sqlite3` [mempalace/knowledge_graph.py:103]().
*   **Code Entity:** `KnowledgeGraph` class [mempalace/knowledge_graph.py:129]().

### L0–L7 Memory Stack
The multi-layered memory hierarchy ranging from raw verbatim chunks (L0) through compressed Zettel representations, closets, hallways, and deep relational knowledge graphs (L7).
*   **Code Entity:** `layers.py` [mempalace/layers.py:1-30]().

### Logstream & Artifacts
An append-only event layer for multi-agent coordination, stored in `logstream.sqlite3`. It facilitates task packets, handoffs, and artifact submission between agents.
*   **Code Entity:** `Logstream` event store [mempalace/mcp_server.py:104]().

### Harness & PalaceRef
Client harnesses (Claude Code, Codex CLI, Cursor, Antigravity) that integrate MemPalace via MCP or hooks. `PalaceRef` handles isolated palace directory references.
*   **Code Entity:** `PalaceRef` configuration and harness dispatch modules.

### HNSW Flush-Lag & Quarantine
Measures handling ChromaDB index consistency. HNSW flush-lag monitors segment compaction state, and quarantine isolates corrupt index segments to prevent process crashes.
*   **Code Entity:** `quarantine_stale_hnsw` [mempalace/backends/chroma.py:30]().

### Sentinel & Write Routing
Mechanisms ensuring safe concurrent access. Sentinels and write routing policies (`direct`, `prefer`, `require`) manage daemon coordination and lease management.
*   **Code Entity:** `cli_write_routing` [mempalace/write_routing.py:1-40]().

### Hub & Daemon
Long-running services providing multi-agent coordination, append-only logstream synchronization, and HTTP transport serving.
*   **Code Entity:** `daemon.py` and service routing modules.

### Mine Lock
A file-based locking mechanism preventing concurrent write collisions during intensive project mining or checkpoint operations.
*   **Code Entity:** `mine_lock` [mempalace/palace.py:40]().

### RFC 001 / 002 / 003 / 004
Design documents defining core protocols: RFC 001 (Palace core architecture), RFC 002 (Source adapter plugin framework), RFC 003 (Write routing & hubs), and RFC 004 (Temporal knowledge graph schema).
*   **Code Entity:** Located under `docs/` and referenced across migration and ingestion modules.

Sources: [mempalace/dialect.py:10-140](), [mempalace/knowledge_graph.py:103-129](), [mempalace/backends/chroma.py:30](), [mempalace/write_routing.py:1-40](), [mempalace/palace.py:40]()

---

## System Architecture Diagrams

### Natural Language to Code Entity Mapping: Mining Pipeline
This diagram bridges the conceptual "Mining" process to the specific Python classes and functions responsible for data ingestion.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["\"Mine my project files\""]
        B["\"Ingest my chat history\""]
    end

    subgraph "Code Entity Space"
        A --> CMDR_M["mempalace mine (CLI)"]
        B --> CMDR_C["mempalace mine --mode convos"]
        
        CMDR_M --> MINER_PY["mempalace/miner.py: mine()"]
        CMDR_C --> CONVO_PY["mempalace/convo_miner.py: mine_convos()"]
        
        MINER_PY --> READ_F["_read_text_no_follow()"]
        CONVO_PY --> NORM_C["normalize_conversations()"]
        
        MINER_PY --> CHUNK_V["DEFAULT_CHUNK_SIZE: 800"]
        CONVO_PY --> EXCH_F["file_conversation_exchange()"]
    end
    
    subgraph "Storage Entities"
        CHUNK_V --> CHROMA["ChromaCollection: \"mempalace_drawers\""]
        EXCH_F --> CHROMA
    end
```
Sources: [mempalace/miner.py:61-99](), [mempalace/miner.py:190-193](), [mempalace/miner.py:270](), [mempalace/convo_miner.py:31](), [mempalace/convo_miner.py:69-101]()

### Natural Language to Code Entity Mapping: Retrieval & Search
This diagram shows how a user's semantic search query is processed through sanitization and retrieval layers.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Q["\"What did we decide about the API?\""]
    end

    subgraph "Code Entity Space"
        Q --> MCP["mempalace_search (MCP Tool)"]
        MCP --> SAN["sanitize_query()"]
        
        subgraph "mempalace/query_sanitizer.py"
            SAN --> P1["passthrough"]
            SAN --> P2["question_extraction"]
        end
        
        SAN --> SRCH["search_memories()"]
        SRCH --> DIST["_distance_to_similarity()"]
        SRCH --> WIN["filed_at_in_window()"]
    end

    subgraph "Data Storage"
        SRCH --> DB[("chroma.sqlite3")]
    end
```
Sources: [mempalace/mcp_server.py:84-88](), [mempalace/searcher.py:84-88](), [mempalace/date_window.py:82](), [mempalace/query_sanitizer.py:83]()

---

## Glossary Reference Table

| Term | Definition | Relevant File/Class |
| :--- | :--- | :--- |
| **Embedder Identity** | A contract ensuring the embedding model used for search matches storage. | `_enforce_embedder_identity` [mempalace/palace.py:101-201]() |
| **HNSW Ratio** | Size ratio between index files used to detect corruption. | `_hnsw_link_to_data_ratio` [mempalace/backends/chroma.py:58-83]() |
| **Normalize Version** | Schema version for drawer text; triggers re-mining if cleaning logic changes. | `NORMALIZE_VERSION` [mempalace/palace.py:75]() |
| **O_NONBLOCK Ingest** | Safety mechanism preventing `mine` from hanging on named pipes. | `_read_text_no_follow` [mempalace/miner.py:78-92]() |
| **Quarantine** | Isolating a corrupt HNSW segment to prevent crashes. | `quarantine_stale_hnsw` [mempalace/backends/chroma.py:30]() |
| **Stdio Protection** | Redirection of `stdout` to `stderr` to protect the JSON-RPC stream. | `_REAL_STDOUT` [mempalace/mcp_server.py:27-45]() |
| **Temporal Validity** | Time window (`valid_from` to `valid_to`) for KG facts. | `sanitize_iso_temporal` [mempalace/config.py:162-196]() |
| **Mine Lock** | File-based lock preventing concurrent write collisions. | `mine_lock` [mempalace/palace.py:40]() |

Sources: [mempalace/palace.py:75-201](), [mempalace/miner.py:61-92](), [mempalace/backends/chroma.py:30-83](), [mempalace/mcp_server.py:27-45](), [mempalace/config.py:162-196]()
<!-- source: DeepWiki mcp.deepwiki.com · repo MemPalace/mempalace · page 1 MemPalace Overview · fetched 2026-11-19 -->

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


<!-- source: DeepWiki mcp.deepwiki.com · repo VectifyAI/PageIndex · page 2 System Architecture · fetched 2026-11-19 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pageindex/__init__.py](pageindex/__init__.py)
- [pageindex/chat_stream.py](pageindex/chat_stream.py)
- [pageindex/client.py](pageindex/client.py)
- [pageindex/cloud_api.py](pageindex/cloud_api.py)

</details>



This page describes the structural organization of the PageIndex system: how the indexing engines, local/cloud storage, API adapters, client SDK, and chat/agent layers fit together. It serves as an orientation map before diving into the detailed child pages.

- For module-level internals and exported surfaces, see [Core Components](#2.1)
- For the step-by-step document ingestion flow, see [Document Processing Pipeline](#2.2)
- For JSON schemas and TypedDict definitions, see [Data Model & Tree Structure](#2.3)
- For config options and backend resolution, see [Configuration System](#2.4)
- For self-hosted vs. managed cloud deployment, see [Cloud vs Self-Hosted Deployment](#2.5)

Sources: [pageindex/__init__.py:1-25](), [pageindex/client.py:1-15]()

---

## Architecture Overview

The PageIndex framework is designed around a vectorless, reasoning-based RAG architecture where documents are transformed into hierarchical tree indices rather than split into fixed-size chunks. The system bridges high-level user queries directly to precise document nodes via the client SDK, storage layers, and agent tools.

**Diagram: Indexing & Storage Engine Bridge**
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space: Indexing & Storage"]
        PDFDoc["Raw PDF Document"]
        FlashEngine["Flash Heuristic Indexer"]
        ClassicEngine["Standard LLM Indexer"]
        MarkdownEngine["Markdown Tree Converter"]
        DocStore["Local Document Store"]
    end

    subgraph CodeEntitySpace ["Code Entity Space: Modules & Functions"]
        PDFDoc -->|"submit_document()"| LocalAPI["LocalAPI in local_api.py"]
        FlashEngine -->|"page_index_flash()"| FlashMod["pageindex.flash"]
        ClassicEngine -->|"page_index()"| ClassicMod["pageindex.page_index_classic"]
        MarkdownEngine -->|"md_to_tree()"| MdMod["pageindex.page_index_md"]
        LocalAPI -->|"DocStore"| StoreMod["LocalStore in local_store.py"]
        StoreMod -->|"writes manifest/tree"| Persistence["manifest.json & tree.json"]
    end
```
Sources: [pageindex/local_api.py:1-40](), [pageindex/local_store.py:1-30](), [pageindex/__init__.py:10-15]()

---

## Client SDK & Agent Retrieval Layer

Clients interact with PageIndex via `PageIndexClient` [pageindex/client.py:1-15]() and its pinned subclasses (`PageIndexCloudClient`, `PageIndexLocalClient`), which abstract away whether operations target a local SQLite/JSON workspace (`LocalAPI`) or the managed cloud service (`CloudAPI` in [pageindex/cloud_api.py:20-28]()).

**Diagram: Client & Retrieval Layer Bridge**
```mermaid
graph TD
    subgraph NLSpace ["Natural Language Space: Client & Retrieval"]
        UserQuery["User Chat or Query"]
        AgentTools["Agent Navigation Tools"]
        CloudBackend["Managed Cloud Service"]
    end

    subgraph CodeSpace ["Code Entity Space: Classes & Handlers"]
        UserQuery -->|"client.chat()"| ClientClass["PageIndexClient in client.py"]
        ClientClass -->|"local mode"| LocalAPIClass["LocalAPI in local_api.py"]
        ClientClass -->|"cloud mode"| CloudAPIClass["CloudAPI in cloud_api.py"]
        AgentTools -->|"TOOL_CONTRACT"| ToolsMod["agent_tools.py"]
        ToolsMod -->|"browse_documents / get_page_content"| StoreAccess["DocStore"]
        CloudAPIClass -->|"HTTP requests"| CloudBackend
    end
```
Sources: [pageindex/client.py:1-15](), [pageindex/cloud_api.py:20-28]()

---

## Summary of Sub-Modules and Child Pages

The core components of the `pageindex` package are distributed across specialized modules. Below is a high-level mapping to the detailed child pages:

| Sub-Topic | Primary Modules | Child Page Reference |
|---|---|---|
| **Core Modules & Surface** | `client.py`, `local_api.py`, `cloud_api.py`, `local_store.py`, `agent_tools.py`, `mcp_bridge.py`, `__init__.py` | [Core Components](#2.1) |
| **Ingestion Pipelines** | `flash/`, `page_index_classic.py`, `page_index_md.py`, `tree_optimize.py` | [Document Processing Pipeline](#2.2) |
| **Data Structures** | `types.py`, `naming.py`, `docs/naming-rules.md` | [Data Model & Tree Structure](#2.3) |
| **Configuration & Runtime** | `utils.py` (ConfigLoader, LiteLLM backend), `config.yaml` | [Configuration System](#2.4) |
| **Deployment Modes** | `LocalAPI`, `CloudAPI`, `PageIndexClient` pinned subclasses | [Cloud vs Self-Hosted Deployment](#2.5) |

Sources: [pageindex/__init__.py:32-35](), [pageindex/client.py:1-10]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo AgriciDaniel/claude-obsidian · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [CITATION.cff](CITATION.cff)
- [README.md](README.md)
- [RELEASE_MANIFEST.json](RELEASE_MANIFEST.json)
- [SHA256SUMS](SHA256SUMS)
- [claude_obsidian/__init__.py](claude_obsidian/__init__.py)

</details>



`claude-obsidian` v2.x is a local-first knowledge engine that transforms a standard Obsidian vault into a persistent, compounding "AI Second Brain." Unlike traditional RAG (Retrieval-Augmented Generation) systems that perform transient lookups, this project implements a **compounding knowledge loop** where an AI agent (Claude) autonomously writes, organizes, and maintains a structured knowledge base [README.md:27-31]().

The system is built on a two-part architecture: a **product package** containing the Python core and skills, and a **user vault** where the knowledge resides [README.md:95-97](). The v2.x release introduces a robust Python core designed for transaction safety, deterministic linting, and content-addressed storage [claude_obsidian/__init__.py:1-6]().

## The Compounding Knowledge Loop

The system is organized around a repeatable cycle: capture sources, ground claims, connect knowledge, and retrieve it for future use [README.md:39-43]().

| Phase | Description | Code Entry Point |
| :--- | :--- | :--- |
| **Capture** | Offline-first ingestion of sources into `.raw/` with durable queues [claude_obsidian/capture.py:1-15](). | `/wiki-ingest` |
| **Synthesis** | Transforming sources into linked notes using the provenance-aware ledger system [claude_obsidian/ledgers.py:10-25](). | `/save` |
| **Connection** | Building hierarchical indexes and Maps of Content (MOCs) [WIKI.md:137-168](). | `/wiki` |
| **Retrieval** | Grounded querying using a BM25 pipeline and Nomic v2 MoE reranking [bin/setup-retrieve.sh:1-10](). | `/wiki-query` |

**Sources:** [README.md:37-52](), [claude_obsidian/capture.py:1-15](), [claude_obsidian/ledgers.py:1-30](), [WIKI.md:137-168]()

## System Architecture

The v2.x architecture strictly separates the **Python Core** (logic) from the **Skills** (orchestration) and the **Vault** (data).

### High-Level Components

The diagram below bridges the natural language space of agent commands to the code entities and filesystem locations that implement them.

**Diagram: System Entity Mapping**
```mermaid
graph TD
    subgraph "Product Package (Logic Space)"
        CORE["claude_obsidian/ core"]
        TRANS["transaction.py"]
        LINT["lint_engine.py"]
        CAPT["capture.py"]
        CORE --> TRANS
        CORE --> LINT
        CORE --> CAPT
    end

    subgraph "Skills & Commands (Orchestration)"
        CMD["commands/"] -- "dispatches to" --> SKILL["skills/"]
        SKILL -- "calls" --> CORE
    end

    subgraph "User Vault (Data Space)"
        TRANS -- "mutates" --> WIKI["wiki/ (Markdown)"]
        CAPT -- "writes" --> RAW[".raw/ (Sources)"]
        LINT -- "reads" --> META[".vault-meta/ (State)"]
        WIKI --> INDEX["index.md"]
        WIKI --> LOG["log.md"]
    end
```
**Sources:** [claude_obsidian/__init__.py:1-6](), [claude_obsidian/transaction.py:1-20](), [claude_obsidian/capture.py:1-10](), [README.md:152-166]()

## Safety and Portability

`claude-obsidian` implements a **fail-closed design philosophy**. All mutations are handled by a transaction engine that uses a `MutationLock` and a five-step lifecycle (lock → expand → prepare → journal → apply) to ensure vault integrity [claude_obsidian/transaction.py:25-45](). The system is also designed for multi-agent support, allowing environments like Gemini, Cursor, and Windsurf to share the same knowledge core [README.md:140-150]().

**Diagram: Transaction Safety Flow**
```mermaid
sequenceDiagram
    participant S as Skill (e.g., wiki-ingest)
    participant T as transaction.py (MutationLock)
    participant V as Vault Filesystem

    S->>T: apply_bundle(bundle)
    T->>T: _prepare_bundle() (Validation)
    T->>V: _write_journal() (Atomic Log)
    T->>V: _apply_mutations() (Final Write)
    Note over T,V: If failure, _restore_journal() triggers
    T-->>S: Result (Success/Fail)
```
**Sources:** [claude_obsidian/transaction.py:1-100](), [README.md:76-77](), [claude_obsidian/checkpoint.py:1-15]()

## Navigation

For detailed technical documentation, refer to the following sections:

*   **[Getting Started & Installation](#1.1)**: Guide for `setup-vault.sh`, vault initialization vs. adoption, and environment verification [README.md:84-118]().
*   **[Core Concepts & Philosophy](#1.2)**: Foundations of the compounding loop, transaction safety, and honest capability boundaries [README.md:68-82]().
*   **Architecture**: Structural layers including the plugin manifest, slash commands, and lifecycle hooks [RELEASE_MANIFEST.json:1-15]().
*   **Python Core**: Deep dive into `transaction.py`, `capture.py`, `lint_engine.py`, and the source/claim ledgers [claude_obsidian/__init__.py:1-11]().
*   **Skills Reference**: Detailed workflows for `/wiki`, `/wiki-ingest`, `/wiki-query`, and the autonomous research loop [README.md:152-180]().
*   **Methodology Modes**: Configuration for PARA, LYT, and Zettelkasten workflows via `wiki-mode` [bin/setup-mode.sh:1-10]().
*   **DragonScale Memory**: Advanced extensions for log folding, deterministic addresses, and semantic tiling [bin/setup-dragonscale.sh:1-15]().
*   **Multi-Agent Support**: Setup for Gemini CLI, Cursor, and cross-project referencing [bin/setup-multi-agent.sh:1-20]().

**Sources:** [README.md:1-200](), [RELEASE_MANIFEST.json:1-50](), [claude_obsidian/transaction.py:1-50]()

---


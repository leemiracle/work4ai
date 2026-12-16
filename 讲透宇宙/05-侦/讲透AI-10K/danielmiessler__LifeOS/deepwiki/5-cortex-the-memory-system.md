<!-- source: DeepWiki mcp.deepwiki.com · repo danielmiessler/LifeOS · page 5 Cortex — The Memory System · fetched 2026-11-19 -->

# Cortex — The Memory System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LifeOS/Tools/SystemTrees.ts](LifeOS/Tools/SystemTrees.ts)

</details>



Cortex (formerly the "Memory System", renamed 2026-08-01) is the comprehensive knowledge system of LifeOS [LifeOS/install/LIFEOS/DOCUMENTATION/Memory/MemorySystem.md:9-15](). It represents the shared memory between the principal and the Digital Assistant (DA), serving as the repository for the system's "current state" [LifeOS/install/LIFEOS/DOCUMENTATION/Memory/MemorySystem.md:9-15](). Cortex captures every fact about work, people, and research through an autonomic loop of hooks and harvesters, ensuring that the hill-climb toward the "ideal state" is measured against reality rather than guesses [LifeOS/install/LIFEOS/DOCUMENTATION/Memory/MemorySystem.md:11-13]().

### High-Level Architecture

Cortex operates as a tiered storage system where memories are formed in the "hippocampus" (hooks and session transcripts) and consolidated into the "cortex" (durable storage) [LifeOS/install/LIFEOS/DOCUMENTATION/Memory/MemorySystem.md:13-14](). It uses a file-system-based approach, keeping all data in human-readable Markdown and JSONL within `~/.claude/LIFEOS/MEMORY/` [LifeOS/install/LIFEOS/DOCUMENTATION/Memory/MemorySystem.md:20-25]().

Title: Cortex Data Flow & Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt"]
        DAResponse["DA Response"]
    end

    subgraph "Code Entity Space (The Hippocampus)"
        MemoryTurnStart["MemoryTurnStart.hook.ts"]
        MemoryReviewer["MemoryReviewer.ts"]
        SessionHarvester["SessionHarvester.ts"]
        ISASync["ISASync.hook.ts"]
        CortexAdapter["CortexAdapter.ts"]
    end

    subgraph "FileSystem Storage (The Cortex)"
        WORK_DIR["MEMORY/WORK/ (ISA.md)"]
        LEARNING_DIR["MEMORY/LEARNING/"]
        KNOWLEDGE_DIR["MEMORY/KNOWLEDGE/"]
        STATE_JSON["MEMORY/STATE/work.json"]
        RELATIONSHIP["MEMORY/RELATIONSHIP/"]
    end

    UserPrompt --> MemoryTurnStart
    DAResponse --> SessionHarvester
    MemoryReviewer --> KNOWLEDGE_DIR
    MemoryReviewer --> LEARNING_DIR
    ISASync --> WORK_DIR
    ISASync --> STATE_JSON
    SessionHarvester --> RELATIONSHIP
    CortexAdapter --> KNOWLEDGE_DIR
```
Sources: [LifeOS/install/LIFEOS/DOCUMENTATION/Memory/MemorySystem.md:33-61](), [LifeOS/install/LIFEOS/DOCUMENTATION/Memory/CortexContract.md:16-18]()

---

## 1. The Cortex Contract (v1)

Cortex v1 introduces a portable, agent-neutral local Bun CLI via `LIFEOS/TOOLS/Cortex.ts` [LifeOS/install/LIFEOS/DOCUMENTATION/Memory/CortexContract.md:11-15](). It acts as a read-only interface (by default) over the existing file-backed memory system, providing structured access to the Markdown/JSONL archive without requiring a standing daemon or vector database [LifeOS/install/LIFEOS/DOCUMENTATION/Memory/CortexContract.md:15-18]().

### Core Commands
*   **`status`**: Reports the canonical root, record count, and confirms `no-index-v1` status [LifeOS/install/LIFEOS/DOCUMENTATION/Memory/CortexContract.md:53-60]().
*   **`search`**: Local BM25 over lexical terms with optional recency weighting and graph expansion [LifeOS/install/LIFEOS/DOCUMENTATION/Memory/CortexContract.md:63-74]().
*   **`remember` / `propose`**: The only mutating commands; require an explicit `--adapter` and `--allow-write` flag to delegate to `MemorySystem.add()` [LifeOS/install/LIFEOS/DOCUMENTATION/Memory/CortexContract.md:110-120]().
*   **`rebuild`**: A read-only proof of rebuildability that verifies deterministic SHA-256 digests of the record view [LifeOS/install/LIFEOS/DOCUMENTATION/Memory/CortexContract.md:102-108]().

Sources: [LifeOS/install/LIFEOS/DOCUMENTATION/Memory/CortexContract.md:49-120](), [LifeOS/install/LIFEOS/CORTEX_INDEX_POLICY.json:1-4]()

---

## 2. Storage Layers & Mutation Tiers

Cortex organizes data into functional subdirectories, governed by a **Mutation Tier** system. This ensures different content types (from hot-layer memory to identity doctrine) have appropriate SLAs and write boundaries [LifeOS/install/LIFEOS/DOCUMENTATION/Memory/MemorySystem.md:19-26]().

| Tier | Behavior | Primary Path |
| :--- | :--- | :--- |
| **Tier A** | Auto, set-overwrite | `USER/PRINCIPAL/PRINCIPAL_MEMORY.md` |
| **Tier B** | Logged append + audit | `MEMORY/KNOWLEDGE/`, `MEMORY/IDEAS/` |
| **Tier C** | Propose-only (Approval) | `USER/PRINCIPAL/PRINCIPAL_IDENTITY.md` |
| **Tier D** | Untouchable | `LIFEOS/DOCUMENTATION/`, `.env` |

For a deep dive into the directory hierarchy and the Work System, see **[Memory Directory Structure & Work Tracking](#5.1)**.

Sources: [LifeOS/install/LIFEOS/DOCUMENTATION/Memory/MemorySystem.md:19-26]()

---

## 3. The Autonomic Loop (Reviewer)

Cortex is actively maintained by an autonomic mutation loop. A background `MemoryReviewer.ts` reads recent conversation turns and emits typed items (memory, idea, knowledge, or proposal) [LifeOS/install/LIFEOS/DOCUMENTATION/Memory/MemorySystem.md:67-70]().

*   **Ingestion Safety**: The `CaptureEnvelope.ts` utility provides the `ingestCaptureEnvelope` helper to sanitize inputs before they are persisted, ensuring source/channel provenance is maintained [LifeOS/install/LIFEOS/DOCUMENTATION/Memory/MemorySystem.md:73-77]().
*   **Memory Health Gate**: The `MemoryHealthCheck.ts` utility performs a scan to verify hook registration and state file integrity [LifeOS/install/LIFEOS/DOCUMENTATION/Memory/MemorySystem.md:83-84]().
*   **Change-Only Emitters**: The `MemoryDeltaSurface.hook.ts` emits a `🧠 MEMORY` line only when changes occur to minimize context bloat [LifeOS/install/LIFEOS/DOCUMENTATION/Memory/MemorySystem.md:85-86]().

Sources: [LifeOS/install/LIFEOS/DOCUMENTATION/Memory/MemorySystem.md:67-86](), [LifeOS/install/LIFEOS/DOCUMENTATION/Memory/CortexContract.md:73-78]()

---

## 4. Retrieval & Synapse Integration

Cortex is fed by **Synapse** (the input router), which grades signals via TELOS and routes them into the memory store [LifeOS/install/LIFEOS/DOCUMENTATION/Memory/MemorySystem.md:13-15](). Retrieval is then handled by specialized modules:

*   **MemoryRetriever.ts**: Performs BM25 keyword searches across the Markdown archive to find relevant past context [LifeOS/install/LIFEOS/DOCUMENTATION/Memory/MemorySystem.md:58]().
*   **KnowledgeGraph.ts**: Facilitates associative traversal using wikilinks and "related" fields within the knowledge archive [LifeOS/install/LIFEOS/DOCUMENTATION/Memory/MemorySystem.md:59]().

Title: Retrieval & Routing Entity Mapping
```mermaid
graph LR
    subgraph "Input Routing"
        Synapse["Synapse (Amber Ledger)"]
        Conduit["Conduit (Internal Sense)"]
        Feed["Feed (External Sense)"]
    end

    subgraph "Retrieval Code Entities"
        CortexTS["Cortex.ts (CLI)"]
        MR["MemoryRetriever.ts"]
        KG["KnowledgeGraph.ts"]
    end

    subgraph "Cortex Storage"
        KB["KNOWLEDGE/ (.md)"]
        WORK["WORK/ (ISA.md)"]
    end

    Conduit --> Synapse
    Feed --> Synapse
    Synapse --> KB
    CortexTS --> KB
    MR --> KB
    KG --> KB
    MR --> WORK
```
Sources: [LifeOS/install/LIFEOS/DOCUMENTATION/Memory/MemorySystem.md:13-15](), [LifeOS/install/LIFEOS/DOCUMENTATION/Memory/MemorySystem.md:58-60](), [LifeOS/install/LIFEOS/DOCUMENTATION/Memory/CortexContract.md:63-70]()

For technical details on the retrieval engine and the typed archive, see **[Knowledge Archive & Retrieval](#5.2)**. For information on the input routing layer, see **[Synapse — Input Router & Amber Ledger](#5.3)**.

---

## 5. Child Pages

*   **[Memory Directory Structure & Work Tracking](#5.1)**: Full `MEMORY/` layout, session registries, and the ISA-based task tracking system.
*   **[Knowledge Archive & Retrieval](#5.2)**: BM25 retrieval, Knowledge Graph traversal, and the Harvester toolset.
*   **[Synapse — Input Router & Amber Ledger](#5.3)**: The sensory stack (Conduit/Feed) and the write-ahead ledger for all incoming signals.

Sources: [LifeOS/install/LIFEOS/DOCUMENTATION/Memory/MemorySystem.md:1-1075]()

---


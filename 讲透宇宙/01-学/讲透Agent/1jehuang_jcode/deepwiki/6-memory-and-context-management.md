<!-- source: DeepWiki mcp.deepwiki.com · repo 1jehuang/jcode · page 6 Memory and Context Management · fetched 2026-11-13 -->

# Memory and Context Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-base/src/memory.rs](crates/jcode-base/src/memory.rs)
- [crates/jcode-base/src/memory/pending.rs](crates/jcode-base/src/memory/pending.rs)
- [crates/jcode-base/src/memory_agent.rs](crates/jcode-base/src/memory_agent.rs)
- [crates/jcode-base/src/memory_agent_tests.rs](crates/jcode-base/src/memory_agent_tests.rs)
- [crates/jcode-base/src/memory_judge_metrics.rs](crates/jcode-base/src/memory_judge_metrics.rs)
- [crates/jcode-base/src/memory_log.rs](crates/jcode-base/src/memory_log.rs)
- [crates/jcode-base/src/memory_rerank.rs](crates/jcode-base/src/memory_rerank.rs)
- [crates/jcode-base/src/memory_tests.rs](crates/jcode-base/src/memory_tests.rs)
- [crates/jcode-base/src/sidecar.rs](crates/jcode-base/src/sidecar.rs)
- [docs/AMBIENT_MODE.md](docs/AMBIENT_MODE.md)
- [docs/MEMORY_ARCHITECTURE.md](docs/MEMORY_ARCHITECTURE.md)
- [docs/MEMORY_BUDGET.md](docs/MEMORY_BUDGET.md)
- [docs/MEMORY_INCIDENT_RUNBOOK.md](docs/MEMORY_INCIDENT_RUNBOOK.md)
- [docs/SAFETY_SYSTEM.md](docs/SAFETY_SYSTEM.md)
- [scripts/analyze_runtime_memory_log.py](scripts/analyze_runtime_memory_log.py)
- [scripts/test_analyze_runtime_memory_log.py](scripts/test_analyze_runtime_memory_log.py)

</details>



The `jcode` system employs a sophisticated two-layer memory architecture designed to handle both the immediate constraints of LLM context windows and the long-term requirement for cross-session learning. This system ensures that the agent remains efficient during long conversations while retaining critical facts and preferences indefinitely.

## Architecture Overview

The memory system is divided into **Short-Term Context Management** (Compaction) and **Long-Term Persistent Memory** (Memory Agent).

### 1. Short-Term: Context Compaction
As a conversation progresses, the token count eventually nears the model's limits. The compaction manager monitors this budget and triggers background summarization to "compact" older parts of the history into a concise summary, freeing up space for new turns without losing high-level context [crates/jcode-base/src/memory_agent.rs:1-12]().

### 2. Long-Term: Persistent Memory
Cross-session memory is managed by a dedicated, asynchronous `MemoryAgent` [crates/jcode-base/src/memory_agent.rs:107-146](). This agent uses Jev typed relevance decisions [docs/MEMORY_ARCHITECTURE.md:5-10]() and graph-based structures (`MemoryGraph`) to surface relevant past information [crates/jcode-base/src/memory.rs:10-15](). It operates in the background, injecting relevant memories into the main agent's prompt via the `PENDING_MEMORY` pipeline only when semantically triggered by the current conversation [crates/jcode-base/src/memory/pending.rs:8-19]().

Title: "MemorySubsystemInteraction"
```mermaid
graph TB
    subgraph "Context Layer (Short-Term)"
        CompactionManager["CompactionManager"] --> MessageHistory["MessageHistory"]
        CompactionManager --> Summary["Summary"]
    end

    subgraph "Memory Layer (Long-Term)"
        MemoryAgent["MemoryAgent"] --> MemoryGraph["MemoryGraph"]
        MemoryAgent --> JevClient["JevClient"]
        Sidecar["Sidecar"] -->|"RelevanceJudge"| MemoryAgent
    end

    MessageHistory -->|"Threshold"| CompactionManager
    CompactionManager -->|"Summarize"| Summary
    
    MessageHistory -->|"mpscChannel"| MemoryAgent
    MemoryAgent -->|"DecisionsAPI"| JevClient
    JevClient -->|"RelevanceProbabilities"| MemoryGraph
    MemoryGraph -->|"PENDING_MEMORY"| MessageHistory
```
Sources: [crates/jcode-base/src/memory_agent.rs:1-12](), [crates/jcode-base/src/memory/pending.rs:8-19](), [docs/MEMORY_ARCHITECTURE.md:5-10]()

---

## Compaction Manager

The compaction manager ensures conversation length respects model token budgets through multiple modes: reactive, proactive (using EWMA growth prediction), and semantic (topic-shift detection) [crates/jcode-app-core/src/agent/prompting.rs:1-10](). When critical limits are hit, hard compaction or emergency truncation is invoked.

For details on token budget tracking, modes, and process memory accounting, see **[Compaction and Context Budget](#6.1)**.

Sources: [crates/jcode-app-core/src/agent/prompting.rs:1-15]()

---

## Memory Manager and Memory Agent

Long-term memory is organized into connected nodes using `MemoryGraph` [crates/jcode-base/src/memory.rs:10-15](). The `MemoryAgent` and `Sidecar` clients handle relevance verification and listwise LLM reranking to maintain high precision before injection [crates/jcode-base/src/memory_agent.rs:1-10](), [crates/jcode-base/src/memory_rerank.rs:1-17]().

Title: "MemoryObjectModel"
```mermaid
graph LR
    subgraph "Code Entities (crates/jcode-base/src/memory_types.rs)"
        MemoryEntry["MemoryEntry"]
        MemoryGraph["MemoryGraph"]
        EdgeKind["EdgeKind"]
        MemoryCategory["MemoryCategory"]
    end

    M1["M1:MemoryEntry"] -->|"EdgeKind::RelatesTo"| M2["M2:MemoryEntry"]
    M1 -->|"EdgeKind::InCluster"| C1["C1:ClusterEntry"]
    M2 -->|"EdgeKind::InCluster"| C1
    
    MemoryGraph -.->|"contains"| MemoryNode["MemoryNode"]
    MemoryNode -- "is a" --> MemoryEntry
    MemoryEntry -.->|"typed by"| MemoryCategory
```
Sources: [crates/jcode-base/src/memory.rs:33-36](), [crates/jcode-base/src/memory_agent.rs:22-27]()

For details on `MemoryEntry` lifecycles, embeddings (`jcode-embedding`), similarity cascade retrieval via `MemoryGraph`, sidecar verification, reranking, confidence decay, and judge metrics, see **[Memory Manager and Memory Agent](#6.2)**.

---

## Child Pages
*   **[Compaction and Context Budget](#6.1)**: `jcode-compaction-core` and compaction manager token budget tracking, reactive/proactive/semantic modes, hard compaction, and emergency truncation.
*   **[Memory Manager and Memory Agent](#6.2)**: Technical details on `MemoryEntry` lifecycle, embeddings, `MemoryGraph` retrieval, sidecar verification, `memory_rerank`, and confidence decay.

---


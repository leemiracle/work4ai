<!-- source: DeepWiki mcp.deepwiki.com · repo llnl/OGhidra · page 3 AI Features · fetched 2026-11-16 -->

# AI Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)
- [src/cag/__init__.py](src/cag/__init__.py)
- [src/cag/manager.py](src/cag/manager.py)
- [src/session_utils.py](src/session_utils.py)

</details>



This page summarizes OGhidra's AI-specific subsystems: the three-phase agentic loop, Cache-Augmented Generation (CAG), session memory with vector search (RAG), LLM provider configuration, and supporting orchestration-safety systems. The `Bridge` class in `src/bridge.py` is the central coordinator of all of these.

For implementation details of the `Bridge` class itself, see [Bridge and Agentic Loop](#2.1). For `OllamaClient` internals, see [OllamaClient](#2.2). For the Ghidra HTTP endpoints the AI calls at runtime, see [HTTP API Reference](#4.2).

Child pages cover each AI feature in depth:
- [Multi-Phase Processing Pipeline](#3.1) — Detail the three-phase AI architecture: Planning, Execution, and Review.
- [Cache-Augmented Generation (CAG)](#3.2) — Explain the CAG system: Knowledge Cache, Session Cache, and token limits.
- [Session Memory and RAG](#3.3) — Document session history storage and vector embeddings via `OllamaClient.embed()`.
- [LLM Provider Configuration](#3.4) — Explain configuring local Ollama models and external providers like Google Gemini.
- [Malware Analysis and Security Workplans](#3.5) — Document specialized security analysis capabilities and malware pattern detection.

---

## Feature Overview

| Feature | Primary Code Entities | Key Config Flags | Detail |
|---|---|---|---|
| Multi-Phase Pipeline | `Bridge`, `OllamaClient.generate_with_phase()`, `ExecutionPhaseResults` | `agentic_loop_enabled`, `max_agentic_cycles` | [Multi-Phase Processing Pipeline](#3.1) |
| CAG | `CAGManager`, `GhidraKnowledgeCache` | `CAG_ENABLED`, `CAG_KNOWLEDGE_CACHE_ENABLED` | [Cache-Augmented Generation (CAG)](#3.2) |
| Session Memory / RAG | `MemoryManager`, `OllamaClient.embed()`, `SessionEmbedder` | `SESSION_HISTORY_ENABLED`, `SESSION_HISTORY_USE_VECTOR_EMBEDDINGS` | [Session Memory and RAG](#3.3) |
| LLM Providers | `OllamaClient`, `ExternalClient` | `LLM_PROVIDER`, `EXTERNAL_API_KEY`, `OLLAMA_MODEL` | [LLM Provider Configuration](#3.4) |
| Security Analysis | `CoverageTracker`, `LeadTracker`, `malware_patterns.py` | (Internal/Workplans) | [Malware Analysis and Security Workplans](#3.5) |
| Execution Gating | `ExecutionGatekeeper`, `ExecutionGate` | `execution_gate_enabled`, `gate_on_artifact` | §below |
| Context Management | `ContextManager` | `CONTEXT_BUDGET`, `tiered_context_enabled` | §below |
| Session Compaction | `SessionCompactor` | `compaction_enabled`, `compaction_threshold` | §below |

---

## AI Component Architecture

The diagram below maps high-level AI feature names to the specific Python classes and files that implement them.

**Diagram: AI Feature Components — Natural Language Concepts to Code Entities**

```mermaid
graph TD
    Bridge["Bridge (src/bridge.py)"]
    OllamaClient["OllamaClient (src/ollama_client.py)"]
    CAGManager["CAGManager (src/cag/manager.py)"]
    ContextManager["ContextManager (src/context_manager.py)"]
    SessionCompactor["SessionCompactor (src/session_compactor.py)"]
    MemoryManager["MemoryManager (src/memory_manager.py)"]
    ExecutionGatekeeper["ExecutionGatekeeper (src/execution_gate.py)"]
    LeadTracker["LeadTracker (src/lead_tracker.py)"]
    CoverageTracker["CoverageTracker (src/coverage_tracker.py)"]
    SessionEmbedder["SessionEmbedder (src/session_utils.py)"]

    Bridge -->|"LLM calls"| OllamaClient
    Bridge -->|"prompt augmentation"| CAGManager
    Bridge -->|"result sizing"| ContextManager
    Bridge -->|"context pruning"| SessionCompactor
    Bridge -->|"state management"| MemoryManager
    Bridge -->|"loop safety"| ExecutionGatekeeper
    Bridge -->|"investigation queue"| LeadTracker
    Bridge -->|"security checklist"| CoverageTracker
    CAGManager -->|"embeddings"| SessionEmbedder
    MemoryManager -->|"vector search"| SessionEmbedder
```

Sources: [src/bridge.py:16-16](), [src/cag/manager.py:18-24](), [src/session_utils.py:19-25](), [src/execution_gate.py:1-10](), [src/lead_tracker.py:1-10](), [src/coverage_tracker.py:1-10]()

---

## Multi-Phase Processing Pipeline

Each user query is processed in three sequential AI phases. This separation prevents hallucination: the LLM plans *what* to do, tools execute deterministically, and the LLM then synthesizes *only* verified results.

| Phase | LLM Call | Produces |
|---|---|---|
| Planning | `generate_with_phase(..., phase='planning')` | Ordered list of tool calls |
| Execution | `execute_command()` (no LLM) | `ExecutionPhaseResults` with tool results |
| Review | `generate_with_phase(..., phase='review')` | Final synthesized response |

Phase-specific behavior is driven by `Bridge._build_structured_prompt()` and passed to `OllamaClient.generate_with_phase()`.

**Diagram: Three-Phase Pipeline — Method-Level Data Flow**

```mermaid
sequenceDiagram
    participant UI as "OGhidraUI or CLI"
    participant Bridge as "Bridge"
    participant LLM as "OllamaClient"
    participant CAGMgr as "CAGManager"
    participant Ghidra as "GhidraMCPClient"

    UI->>Bridge: process_query(user_query)
    Bridge->>CAGMgr: enhance_prompt(query)
    CAGMgr-->>Bridge: Augmented Context
    Note over Bridge,LLM: Phase 1 — Planning
    Bridge->>LLM: generate_with_phase(phase='planning')
    LLM-->>Bridge: Tool List
    loop execute_command()
        Bridge->>Ghidra: HTTP call (decompile, etc.)
        Ghidra-->>Bridge: tool result
    end
    Note over Bridge,LLM: Phase 3 — Review
    Bridge->>LLM: generate_with_phase(phase='review')
    LLM-->>Bridge: synthesized final response
    Bridge-->>UI: response + CoT trace
```

For details, see [Multi-Phase Processing Pipeline](#3.1).

Sources: [main.py:25-30](), [src/cag/manager.py:80-91](), [src/ollama_client.py:407-431]()

---

## Cache-Augmented Generation (CAG)

CAG injects structured context directly into LLM prompts before each query. The `CAGManager` (in `src/cag/manager.py`) orchestrates this by selecting relevant snippets from the knowledge base and malware pattern library.

| Cache Type | Contents | Source |
|---|---|---|
| Knowledge Cache | Pre-loaded signatures, patterns, rules | `GhidraKnowledgeCache` |
| Pattern Alerts | Malware evasion/injection detections | `malware_patterns.py` |

The `CAGManager.enhance_prompt()` method [src/cag/manager.py:80-166]() handles token allocation per phase (e.g., 40% for planning, 50% for analysis).

For details, see [Cache-Augmented Generation (CAG)](#3.2).

Sources: [src/cag/manager.py:112-119](), [src/cag/manager.py:13-13](), [src/cag/__init__.py:8-12]()

---

## Session Memory and RAG

OGhidra uses `MemoryManager` and `SessionEmbedder` to maintain a searchable history of analysis.

- **Vector Search**: When `SESSION_HISTORY_USE_VECTOR_EMBEDDINGS` is enabled, `SessionEmbedder.embed_session()` [src/session_utils.py:75-110]() generates embeddings for `SessionRecord` objects using models like `nomic-embed-text`.
- **Semantic Retrieval**: Past tool results and summaries are retrieved based on cosine similarity to the current query.
- **Health Monitoring**: Vector store status (vector count, dimension) can be inspected via the `health` or `vector-store` commands in the CLI [main.py:75-116]().

For details, see [Session Memory and RAG](#3.3).

Sources: [src/session_utils.py:27-36](), [src/session_utils.py:75-110](), [main.py:118-150]()

---

## LLM Provider Configuration

The active LLM provider is selected at `Bridge` initialization.

| Provider | Configuration | Key Class |
|---|---|---|
| Local Ollama | `LLM_PROVIDER=ollama` | `OllamaClient` |
| External (Gemini) | `LLM_PROVIDER=external` | `ExternalClient` |

Users can pull specific models via the CLI (e.g., `ollama pull gemma3:27b`) as noted in the [README.md:152-161]().

For details, see [LLM Provider Configuration](#3.4).

Sources: [README.md:182-209](), [src/ollama_client.py:261-284]()

---

## Orchestration and Safety Systems

### Execution Gating
`ExecutionGatekeeper` is checked after tool calls to prevent infinite loops or redundant operations. It returns an `ExecutionGate` with signals like `CONTINUE`, `PAUSE`, or `ABORT`.
Sources: [src/execution_gate.py:1-10]()

### Context Manager and Session Compaction
`ContextManager` controls how tool results are presented to the LLM. When the `CONTEXT_BUDGET` is reached, `SessionCompactor` prunes or summarizes history to maintain performance.
Sources: [src/context_manager.py:1-10](), [src/session_compactor.py:1-10]()

### Malware Analysis and Security Workplans
OGhidra includes specialized logic for detecting PEB Walking, API Hashing, and Process Injection via the `malware_patterns` library.
Sources: [src/cag/manager.py:13-13](), [README.md:25-25]()

For details, see [Malware Analysis and Security Workplans](#3.5).

---


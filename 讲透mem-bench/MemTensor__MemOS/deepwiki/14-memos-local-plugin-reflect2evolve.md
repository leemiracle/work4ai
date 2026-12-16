<!-- source: DeepWiki mcp.deepwiki.com · repo MemTensor/MemOS · page 14 memos-local-plugin (Reflect2Evolve) · fetched 2026-11-18 -->

# memos-local-plugin (Reflect2Evolve)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/memos-local-plugin/.gitignore](apps/memos-local-plugin/.gitignore)
- [apps/memos-local-plugin/adapters/hermes/memos_provider/__init__.py](apps/memos-local-plugin/adapters/hermes/memos_provider/__init__.py)
- [apps/memos-local-plugin/adapters/hermes/memos_provider/bridge_client.py](apps/memos-local-plugin/adapters/hermes/memos_provider/bridge_client.py)
- [apps/memos-local-plugin/adapters/hermes/memos_provider/daemon_manager.py](apps/memos-local-plugin/adapters/hermes/memos_provider/daemon_manager.py)
- [apps/memos-local-plugin/agent-contract/dto.ts](apps/memos-local-plugin/agent-contract/dto.ts)
- [apps/memos-local-plugin/agent-contract/memory-core.ts](apps/memos-local-plugin/agent-contract/memory-core.ts)
- [apps/memos-local-plugin/bridge.cts](apps/memos-local-plugin/bridge.cts)
- [apps/memos-local-plugin/core/pipeline/memory-core.ts](apps/memos-local-plugin/core/pipeline/memory-core.ts)
- [apps/memos-local-plugin/core/pipeline/orchestrator.ts](apps/memos-local-plugin/core/pipeline/orchestrator.ts)
- [apps/memos-local-plugin/core/pipeline/recovery-constants.ts](apps/memos-local-plugin/core/pipeline/recovery-constants.ts)
- [apps/memos-local-plugin/core/pipeline/types.ts](apps/memos-local-plugin/core/pipeline/types.ts)
- [apps/memos-local-plugin/core/retrieval/retrieve.ts](apps/memos-local-plugin/core/retrieval/retrieve.ts)
- [apps/memos-local-plugin/server/routes/auth.ts](apps/memos-local-plugin/server/routes/auth.ts)
- [apps/memos-local-plugin/server/routes/health.ts](apps/memos-local-plugin/server/routes/health.ts)
- [apps/memos-local-plugin/tests/python/test_bridge_client.py](apps/memos-local-plugin/tests/python/test_bridge_client.py)
- [apps/memos-local-plugin/tests/python/test_hermes_provider_pipeline.py](apps/memos-local-plugin/tests/python/test_hermes_provider_pipeline.py)
- [apps/memos-local-plugin/tests/unit/bridge/methods.test.ts](apps/memos-local-plugin/tests/unit/bridge/methods.test.ts)
- [apps/memos-local-plugin/tests/unit/bridge/package-version.test.ts](apps/memos-local-plugin/tests/unit/bridge/package-version.test.ts)
- [apps/memos-local-plugin/tests/unit/pipeline/memory-core.test.ts](apps/memos-local-plugin/tests/unit/pipeline/memory-core.test.ts)
- [apps/memos-local-plugin/tests/unit/pipeline/orchestrator.test.ts](apps/memos-local-plugin/tests/unit/pipeline/orchestrator.test.ts)

</details>



The `memos-local-plugin` (codenamed **Reflect2Evolve**) is the high-performance, local-first memory engine for MemOS. It implements a multi-tier memory architecture (L1/L2/L3) designed to transform raw agent interactions into structured skills and world knowledge. Unlike the standard `GeneralMemCube`, this plugin focuses on the **Reflect2Evolve** algorithm—a pipeline that captures agent traces, evaluates them via reflection, and "crystallizes" successful patterns into a permanent skill library. [apps/memos-local-plugin/package.json:4-4]()

It serves as the backend for both the **OpenClaw** and **Hermes** agent frameworks, providing a unified memory interface via a JSON-RPC bridge. [apps/memos-local-plugin/core/pipeline/memory-core.ts:13-14]()

### Core Architecture Overview

The system is built around the `MemoryCore` facade, which abstracts a complex pipeline of session management, retrieval, and algorithmic induction. [apps/memos-local-plugin/core/pipeline/memory-core.ts:1-15]()

Title: System Architecture and Code Entity Mapping
```mermaid
graph TD
    subgraph "Agent Framework Space (Python/TS)"
        [OpenClawAdapter] -- "Direct TS Call" --> [MemoryCore]
        [HermesAdapter] -- "JSON-RPC (stdio)" --> [MemosBridgeClient]
    end

    subgraph "memos-local-plugin Core (Code Entity Space)"
        [MemosBridgeClient] -- "JSON-RPC" --> [bridge_cts]
        [bridge_cts] -- "bootstrap" --> [MemoryCore]
        [MemoryCore] -- "façade" --> [PipelineHandle]
        
        subgraph "Memory Pipeline (Reflect2Evolve)"
            [PipelineHandle] --> [L1_Trace_Capture]
            [L1_Trace_Capture] --> [L2_Policy_Induction]
            [L2_Policy_Induction] --> [L3_World_Model]
            [L3_World_Model] --> [Skill_Crystallization]
        end

        [PipelineHandle] --> [StorageRepos]
        [PipelineHandle] --> [LlmClient]
        [PipelineHandle] --> [Embedder]
    end

    [StorageRepos] -- "repos/traces.ts" --> [TraceRow]
    [StorageRepos] -- "repos/skills.ts" --> [SkillRow]
    [StorageRepos] -- "repos/episodes.ts" --> [EpisodeRow]
```
**Sources:** [apps/memos-local-plugin/core/pipeline/memory-core.ts:1-24](), [apps/memos-local-plugin/core/pipeline/orchestrator.ts:4-27](), [apps/memos-local-plugin/adapters/hermes/memos_provider/bridge_client.py:131-142]()

---

## L1/L2/L3 Memory Architecture (#14.1)

The Reflect2Evolve algorithm organizes memory into three distinct tiers of abstraction, managed by the `MemoryCore` pipeline:

*   **L1 (Trace):** Grounded, step-level records of every interaction. Each "turn" is captured as a `TraceDTO` containing user input, agent text, tool execution results, and reflection data. [apps/memos-local-plugin/agent-contract/dto.ts:165-210]()
*   **L2 (Policy):** Induced strategies and procedures. The system analyzes successful L1 traces to derive policies (`PolicyDTO`) that guide future agent behavior. [apps/memos-local-plugin/agent-contract/dto.ts:272-290]()
*   **L3 (World Model):** Compressed cognition and environmental facts derived from L1 and L2 interactions. [apps/memos-local-plugin/agent-contract/dto.ts:292-310]()

The `createPipeline` orchestrator maintains the lifecycle of these tiers, triggering the "capture → reward → L2 → L3 → skill" chain. [apps/memos-local-plugin/core/pipeline/orchestrator.ts:4-11]()

For details, see [L1/L2/L3 Memory Architecture](#14.1).

---

## Retrieval and Skill Crystallization (#14.2)

Retrieval in Reflect2Evolve is multi-path, occurring at various triggers such as `turn_start`, `tool_driven`, and `skill_invoke`. [apps/memos-local-plugin/core/retrieval/retrieve.ts:1-18]()

*   **Three-Tier Retriever:** The system picks the right mix of tiers (Skill, Trace, World Model) based on the trigger context to construct an `InjectionPacket`. [apps/memos-local-plugin/core/retrieval/retrieve.ts:5-13]()
*   **Skill Crystallization:** This is the terminal stage of the evolution pipeline. High-value patterns from L1/L2 are "crystallized" into reusable `SkillDTO` objects that the agent can invoke directly. [apps/memos-local-plugin/agent-contract/dto.ts:246-270]()

The system uses a `skillEvolver` model (configured via `ReasoningConfig`) to perform reflection-weighted reward backpropagation and skill packaging. [apps/memos-local-plugin/agent-contract/memory-core.ts:60-67](), [apps/memos-local-plugin/core/pipeline/memory-core.ts:134-145]()

For details, see [Retrieval and Skill Crystallization](#14.2).

---

## Adapters and Integration (#14.3)

MemOS Local Plugin provides first-class support for two major agent ecosystems through specialized adapters.

| Component | Integration Method | Key Code Entity |
| :--- | :--- | :--- |
| **OpenClaw** | Direct TypeScript Plugin | `createMemoryCore` [apps/memos-local-plugin/core/pipeline/memory-core.ts:18-19]() |
| **Hermes** | Python JSON-RPC Bridge | `MemosBridgeClient` [apps/memos-local-plugin/adapters/hermes/memos_provider/bridge_client.py:131-132]() |

### The JSON-RPC Bridge
For Python-based agents (like Hermes), the plugin provides a `bridge.cts` daemon that communicates over JSON-RPC. [apps/memos-local-plugin/bridge.cts:4-7]() The bridge maps the `MemoryCore` interface to RPC methods, allowing remote agents to manage sessions and turns. [apps/memos-local-plugin/core/pipeline/memory-core.ts:8-15]()

Title: Bridge Communication Flow
```mermaid
sequenceDiagram
    participant A as MemosBridgeClient (Python)
    participant B as bridge.cts (Node Daemon)
    participant C as MemoryCore (TS Façade)
    participant P as PipelineHandle (Orchestrator)

    A->>B: JSON-RPC: onTurnStart(TurnInputDTO)
    B->>C: core.onTurnStart()
    C->>P: pipeline.onTurnStart()
    P-->>C: RetrievalResult
    C-->>B: RetrievalResultDTO
    B-->>A: JSON-RPC Response (Context)
```
**Sources:** [apps/memos-local-plugin/core/pipeline/orchestrator.ts:100-111](), [apps/memos-local-plugin/core/pipeline/memory-core.ts:211-213](), [apps/memos-local-plugin/adapters/hermes/memos_provider/bridge_client.py:1-11]()

For details, see [Adapters and Integration](#14.3).

---

### Key System Components
*   **MemoryCore:** The primary interface façade for all memory operations, handling lifecycle transitions from `init` to `shutdown`. [apps/memos-local-plugin/core/pipeline/memory-core.ts:1-24]()
*   **Orchestrator:** The internal engine (`createPipeline`) managing the session/episode lifecycle and event buses. [apps/memos-local-plugin/core/pipeline/orchestrator.ts:4-27]()
*   **Storage Layer:** Uses `openDb` to manage persistence for traces, skills, and episodes via SQLite. [apps/memos-local-plugin/core/pipeline/memory-core.ts:80-87]()
*   **Bridge Daemon:** A CommonJS trampoline (`bridge.cts`) that manages the Node process lifecycle and PID files for the stdio bridge. [apps/memos-local-plugin/bridge.cts:83-92]()

**Sources:**
*   `apps/memos-local-plugin/core/pipeline/memory-core.ts`
*   `apps/memos-local-plugin/core/pipeline/orchestrator.ts`
*   `apps/memos-local-plugin/core/retrieval/retrieve.ts`
*   `apps/memos-local-plugin/bridge.cts`
*   `apps/memos-local-plugin/adapters/hermes/memos_provider/bridge_client.py`

---


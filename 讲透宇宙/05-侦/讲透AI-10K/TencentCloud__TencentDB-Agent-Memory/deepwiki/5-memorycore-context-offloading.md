<!-- source: DeepWiki mcp.deepwiki.com · repo TencentCloud/TencentDB-Agent-Memory · page 5 MemoryCore: Context Offloading · fetched 2026-11-19 -->

# MemoryCore: Context Offloading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MemoryCore/index.ts](MemoryCore/index.ts)

</details>



The **Context Offloading** subsystem is a specialized memory track designed to manage the "context window inflation" caused by verbose agentic workflows. In complex tasks, tool outputs (such as large file reads or long shell executions) can quickly consume the LLM's context window, leading to high costs and degraded reasoning performance.

This subsystem automatically intercepts tool interactions, summarizes them into structured "Offload Entries," and replaces the raw, verbose messages in the conversation history with lightweight **Mermaid.js task graphs**. This process preserves the symbolic state of the agent's work while freeing up thousands of tokens for active reasoning.

## Subsystem Architecture

The offloading process operates as a pipeline that bridges raw tool outputs and the final prompt construction.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Agent Turn"] -- "Tool Call/Result" --> B["OffloadContextEngine"]
        E["LLM Prompt"] -- "Injects" --> F["Mermaid Canvas"]
    end

    subgraph "CodeEntitySpace"
        B["OffloadContextEngine"] -- "summarize()" --> C["OffloadEntry"]
        C -- "persist" --> D["offload-session.jsonl"]
        D -- "l2-mermaid pipeline" --> F["mmd-injector"]
        G["OffloadStateManager"] -- "tracks" --> C
    end

    B -- "refs/*.md" --> I["Symbolic Storage"]
    F -- "links to" --> I
```
*Sources: [MemoryCore/index.ts:32-33](), [MemoryCore/src/config.ts:161-175]()*

### Key Components

| Component | Responsibility | Code Reference |
| :--- | :--- | :--- |
| **OffloadContextEngine** | The central orchestrator for the offload lifecycle, managing assembly and compression. | `OffloadContextEngine` |
| **OffloadStateManager** | Manages in-memory buffers and session-specific state persistence. | `OffloadStateManager` |
| **StorageContext** | Provides isolated file paths for multi-agent and multi-session safety. | `StorageContext` |
| **L3 Handler** | Intercepts the final prompt building to apply compression tiers. | `createLlmInputL3Handler` |

## Data Lifecycle

1.  **Capture**: Tool calls and results are intercepted via hooks and buffered in the state manager.
2.  **L1 Extraction**: Verbose outputs are summarized into `OffloadEntry` objects. Raw data is offloaded to `refs/*.md` files to maintain a full audit trail.
3.  **L2 Synthesis**: Summarized entries are organized into a Mermaid task graph representing the agent's progress.
4.  **L3 Injection**: During the prompt building phase, the engine replaces offloaded messages with summaries and injects the Mermaid canvas into the system prompt.

## Child Pages

### [Offload Engine and Compression Tiers](#5.1)
Details the `OffloadContextEngine` and its three-tier compression strategy:
*   **Tier 1 (Mild)**: Score-based replacement of old tool results with summaries.
*   **Tier 2 (Aggressive)**: Deletion of the oldest message prefixes once thresholds are met.
*   **Tier 3 (Emergency)**: In-place truncation of oversized messages to prevent API errors.
*   For details, see [Offload Engine and Compression Tiers](#5.1).

### [Mermaid Task Canvas (Symbolic Memory)](#5.2)
Explains how the `l2-mermaid` pipeline converts tool history into a visual task graph. This allows the agent to see a high-level "map" of its actions, where each node links to specific offloaded data via `node_id`.
*   For details, see [Mermaid Task Canvas (Symbolic Memory)](#5.2).

### [Token Tracking and Fast Estimation](#5.3)
Documents the dual-mode token management system. It uses a high-performance character-based estimator for rapid decisions (~5ms) and `tiktoken` for precise final calculations before sending requests to the LLM.
*   For details, see [Token Tracking and Fast Estimation](#5.3).

### [Local LLM Runner and Offload Server](#5.4)
Covers the optional use of a local LLM (via `offload.mode: 'local'`) to handle summarization and task boundary judgment, ensuring that the main agent's context management doesn't consume expensive API credits. It also details the remote `offload_server` and `offload-client` backend mode.
*   For details, see [Local LLM Runner and Offload Server](#5.4).

## Storage Layout
The system maintains strict isolation between agents and sessions to prevent context leakage.

```mermaid
graph LR
    Root[".openclaw/context-offload/"] --> Agent["{agentName}/"]
    Agent --> Refs["refs/ (Raw tool outputs as .md)"]
    Agent --> MMDs["mmds/ (Mermaid graph versions)"]
    Agent --> State["state.json (MMD counters & metadata)"]
    Agent --> JSONL["offload-{sessionId}.jsonl (Summaries)"]
```
*Sources: [MemoryCore/src/config.ts:27-34]()*

## Safety and Protection
The offloading engine implements several safeguards to maintain agent stability:
*   **User Message Protection**: User messages are prioritized and protected from deletion or truncation by the L3 compression tiers.
*   **Tool-Pairing Integrity**: The engine ensures that a `tool_use` and its corresponding `tool_result` are offloaded as a single unit to avoid "orphan" tool calls.
*   **Heartbeat Filtering**: Internal "heartbeat" messages or `INTERNAL_KEYS` used by some hosts are automatically stripped to keep the context clean.

*Sources: [MemoryCore/src/config.ts:18-100](), [MemoryCore/index.ts:32-33]()*

---


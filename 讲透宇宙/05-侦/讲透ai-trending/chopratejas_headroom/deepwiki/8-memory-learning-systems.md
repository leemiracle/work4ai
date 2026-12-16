<!-- source: DeepWiki mcp.deepwiki.com · repo chopratejas/headroom · page 8 Memory & Learning Systems · fetched 2026-11-19 -->

# Memory & Learning Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [headroom/cli.py](headroom/cli.py)
- [headroom/cli/learn.py](headroom/cli/learn.py)
- [headroom/evals/memory/runner.py](headroom/evals/memory/runner.py)
- [headroom/evals/memory/runner_v2.py](headroom/evals/memory/runner_v2.py)
- [headroom/evals/memory/runner_v3.py](headroom/evals/memory/runner_v3.py)
- [headroom/learn/__init__.py](headroom/learn/__init__.py)
- [headroom/learn/_shared.py](headroom/learn/_shared.py)
- [headroom/learn/analyzer.py](headroom/learn/analyzer.py)
- [headroom/learn/base.py](headroom/learn/base.py)
- [headroom/learn/models.py](headroom/learn/models.py)
- [headroom/learn/plugins/__init__.py](headroom/learn/plugins/__init__.py)
- [headroom/learn/plugins/claude.py](headroom/learn/plugins/claude.py)
- [headroom/learn/plugins/codex.py](headroom/learn/plugins/codex.py)
- [headroom/learn/plugins/gemini.py](headroom/learn/plugins/gemini.py)
- [headroom/learn/registry.py](headroom/learn/registry.py)
- [headroom/learn/scanner.py](headroom/learn/scanner.py)
- [headroom/learn/writer.py](headroom/learn/writer.py)
- [headroom/memory/__init__.py](headroom/memory/__init__.py)
- [headroom/memory/adapters/sqlite.py](headroom/memory/adapters/sqlite.py)
- [headroom/memory/backends/direct_mem0.py](headroom/memory/backends/direct_mem0.py)
- [headroom/memory/backends/mem0.py](headroom/memory/backends/mem0.py)
- [headroom/memory/easy.py](headroom/memory/easy.py)
- [headroom/memory/ports.py](headroom/memory/ports.py)
- [headroom/memory/sync_adapters/claude_code.py](headroom/memory/sync_adapters/claude_code.py)
- [headroom/memory/sync_adapters/codex_agent.py](headroom/memory/sync_adapters/codex_agent.py)
- [headroom/memory/system.py](headroom/memory/system.py)
- [headroom/memory/traffic_learner.py](headroom/memory/traffic_learner.py)
- [headroom/memory/wrapper_tools.py](headroom/memory/wrapper_tools.py)
- [headroom/memory/writers/base.py](headroom/memory/writers/base.py)
- [headroom/memory/writers/claude_writer.py](headroom/memory/writers/claude_writer.py)
- [headroom/memory/writers/cursor_writer.py](headroom/memory/writers/cursor_writer.py)
- [headroom/prediction/feature_extractor.py](headroom/prediction/feature_extractor.py)
- [tests/test_cli_learn.py](tests/test_cli_learn.py)
- [tests/test_learn/test_analyzer.py](tests/test_learn/test_analyzer.py)
- [tests/test_learn/test_claude_config_dir.py](tests/test_learn/test_claude_config_dir.py)
- [tests/test_learn/test_integration.py](tests/test_learn/test_integration.py)
- [tests/test_learn/test_plugin_encoding.py](tests/test_learn/test_plugin_encoding.py)
- [tests/test_learn/test_scanner.py](tests/test_learn/test_scanner.py)
- [tests/test_learn/test_subagent_scanning.py](tests/test_learn/test_subagent_scanning.py)
- [tests/test_learn/test_writer.py](tests/test_learn/test_writer.py)
- [tests/test_memory/test_budget.py](tests/test_memory/test_budget.py)
- [tests/test_memory/test_learn_flag.py](tests/test_memory/test_learn_flag.py)
- [tests/test_memory/test_traffic_learner.py](tests/test_memory/test_traffic_learner.py)
- [tests/test_memory/test_writers.py](tests/test_memory/test_writers.py)
- [tests/test_memory_system.py](tests/test_memory_system.py)

</details>



Headroom features a multi-layered memory and learning system designed to optimize large language model (LLM) interactions through persistent state and automated pattern extraction. This system spans from real-time traffic observation and rule extraction to deep offline session analysis, enabling agents to retain knowledge across sessions and improve context management.

## Memory System Architecture

Headroom implements a hierarchical persistent memory system that supports multiple interchangeable backends for storage, vector similarity search, and full-text indexing. These components combine to provide cross-agent memory sharing and content retrieval optimized for relevance and latency.

The system is centrally orchestrated through a factory function, which assembles all components from a unified configuration object (`MemoryConfig`). This factory handles initialization and wiring of storage layers including SQLite stores, vector indexes via HNSW or `sqlite-vec`, full-text indices using FTS5, and text embedding providers.

### Core Components

- **MemoryFactory**: Provides the `create_memory_system()` async factory function that returns a tuple of memory store, vector index, text index, embedder, and optionally a cache. It abstracts various backend implementations behind a unified interface [headroom/memory/factory.py:66-113]().
- **LocalBackend**: A fully local implementation using embedded databases:
  - SQLite for base persistence (`SQLiteMemoryStore`) [headroom/memory/adapters/sqlite.py:25-30]()
  - `sqlite-vec` (recommended) or HNSW (fallback) for vector similarity [headroom/memory/config.py:28-34]()
  - FTS5 for full-text search [headroom/memory/config.py:37-41]()
- **Embedder Adapters**: Supports multiple embedding approaches:
  - `LocalEmbedder`: `sentence-transformers` local models [headroom/memory/adapters/embedders.py:83-105]()
  - `OnnxLocalEmbedder`: ONNX runtime based local embeddings [headroom/memory/factory.py:188-191]()
  - `OpenAIEmbedder`: Embeddings via OpenAI API [headroom/memory/adapters/embedders.py:5-6]()
- **Cross-Agent Synchronization Adapters**: Specialized adapters like `ClaudeCodeAdapter` and `CodexAdapter` enable synchronizing learned memories bidirectionally between the central persistent memory and agent-native files (e.g., `MEMORY.md`, `AGENTS.md`) [headroom/memory/sync_adapters/claude_code.py:87-94](), [headroom/memory/sync_adapters/codex_agent.py:35-41]().

### Memory System Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt"]
        AgentResponse["Agent Response"]
    end

    subgraph "Code Entity Space"
        MF["MemoryFactory"]
        LB["LocalBackend"]
        SQLiteStore["SQLiteMemoryStore"]
        VecIndex["HNSWVectorIndex / sqlite-vec"]
        TextIndex["FTS5TextIndex"]
        Embedder["EmbedderAdapter"]
    end

    UserPrompt --> MF
    AgentResponse --> MF
    MF --> LB
    LB --> SQLiteStore
    LB --> VecIndex
    LB --> TextIndex
    LB --> Embedder
```
Sources: [headroom/memory/factory.py:66-113](), [headroom/memory/backends/local.py:68-107](), [headroom/memory/config.py:54-96]()

For details, refer to [Memory System Architecture](#8.1).

---

## Traffic Learner & headroom learn

Headroom implements dual learning mechanisms: a zero-latency real-time traffic analyzer and an offline session analyzer.

### TrafficLearner (Real-time)

The `TrafficLearner` monitors live proxy traffic to identify patterns without LLM calls. It hooks into the request/response pipeline to extract rules based on observed behaviors [headroom/memory/traffic_learner.py:1-17]().

- **Pattern Categories**: `ERROR_RECOVERY` (failed tool followed by success), `ENVIRONMENT` (working paths/commands), `PREFERENCE` (repeated choices), and `ARCHITECTURE` (dependencies/conventions) [headroom/memory/traffic_learner.py:70-77]().
- **Heuristics**: Uses Levenshtein distance and regex-based classification in `_classify_error` to identify typos in paths or retried commands [headroom/memory/traffic_learner.py:166-187](), [headroom/memory/traffic_learner.py:27-31]().
- **Persistence**: Periodically flushes patterns to files using a debounced worker to prevent disk thrash [headroom/memory/traffic_learner.py:41-44]().

### headroom learn (Offline)

The `headroom learn` CLI performs batch analysis over recorded tool call sessions using an LLM to extract actionable recommendations [headroom/cli/learn.py:143-161]().

- **SessionAnalyzer**: The core logic that builds a session digest and calls an LLM (via LiteLLM or CLI backends like `claude-cli`) to produce `Recommendation` objects [headroom/learn/analyzer.py:141-161]().
- **Agent Writers**: Specialized writers like `ClaudeCodeWriter` format and inject recommendations into agent-specific files using marker delimiters (`<!-- headroom:learn:start -->`) [headroom/learn/writer.py:21-27](), [headroom/learn/plugins/claude.py:56-57]().

### Learning Architecture Diagram

```mermaid
graph LR
    subgraph "Traffic & Session Space"
        Traffic["Live Proxy Traffic"]
        Sessions["JSONL Session Logs"]
    end

    subgraph "Code Entity Space"
        TL["TrafficLearner"]
        SA["SessionAnalyzer"]
        CCW["ClaudeCodeWriter"]
        CMW["CodexWriter"]
        MP["LearnPlugin Registry"]
    end

    subgraph "Agent Persistence"
        ClaudeMD["CLAUDE.local.md"]
        MemoryMD["MEMORY.md"]
    end

    Traffic --> TL
    TL -- "flush_to_file()" --> ClaudeMD
    Sessions --> SA
    SA --> MP
    MP --> CCW
    MP --> CMW
    CCW -- "_merge_into_file()" --> ClaudeMD
    CCW -- "write()" --> MemoryMD
```
Sources: [headroom/memory/traffic_learner.py:1-17](), [headroom/learn/analyzer.py:141-181](), [headroom/learn/writer.py:184-194](), [headroom/learn/plugins/claude.py:27-58]()

For details, see [Traffic Learner & headroom learn](#8.2).

---

## SharedContext & Multi-Agent Workflows

`SharedContext` facilitates compressed and efficient inter-agent coordination by enabling agents to exchange context objects while staying within token limits.

- **CCR Context Tracking**: The `ContextTracker` maintains awareness of what has been compressed across turns. It analyzes new queries to detect if they need expanded context based on relevance scores.
- **Shared Storage**: Agents can `put` and `get` context snippets from a shared pool, allowing a "planner" agent to pass a compressed summary of a large codebase to an "executor" agent.
- **Universal Sync**: The system allows bidirectional movement of memories between backends and agent adapters, enabling one agent to find what another saved [headroom/memory/sync_adapters/claude_code.py:1-19]().

For detailed usage and implementation, see [SharedContext & Multi-Agent Workflows](#8.3).

---

## Summary Table: Memory & Learning Layers

| Aspect | TrafficLearner | headroom learn | Memory System |
| :--- | :--- | :--- | :--- |
| **Latency** | Zero (Background) | Offline (Batch) | Low (<50ms) |
| **Logic** | Heuristics/Rules [headroom/memory/traffic_learner.py:166-180]() | LLM-driven analysis [headroom/learn/analyzer.py:179-181]() | Vector/Text indexing [headroom/memory/config.py:28-41]() |
| **Goal** | Immediate error recovery | Long-term pattern extraction | Cross-session knowledge |
| **Persistence** | Agent files & SQLite | Agent context files (CLAUDE.md) | SQLite & Vector indices |

Sources: [headroom/memory/traffic_learner.py:15-17](), [headroom/memory/factory.py:66-113](), [headroom/learn/analyzer.py:1-13](), [headroom/learn/writer.py:1-5]()

---

This page serves as a high-level overview. For detailed technical documentation, refer to:

- [Memory System Architecture](#8.1) — Detailed architecture of backends, embedders, and cross-agent sharing.
- [Traffic Learner & headroom learn](#8.2) — In-depth coverage of real-time and offline analysis workflows.
- [SharedContext & Multi-Agent Workflows](#8.3) — Explanation of SharedContext and inter-agent context handoff patterns.

---


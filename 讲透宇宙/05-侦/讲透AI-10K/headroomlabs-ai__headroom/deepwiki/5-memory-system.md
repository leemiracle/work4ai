<!-- source: DeepWiki mcp.deepwiki.com · repo headroomlabs-ai/headroom · page 5 Memory System · fetched 2026-11-19 -->

# Memory System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [headroom/evals/memory/runner_v2.py](headroom/evals/memory/runner_v2.py)
- [headroom/memory/adapters/embedders.py](headroom/memory/adapters/embedders.py)
- [headroom/memory/backends/local.py](headroom/memory/backends/local.py)
- [headroom/memory/config.py](headroom/memory/config.py)
- [headroom/memory/core.py](headroom/memory/core.py)
- [headroom/memory/extraction.py](headroom/memory/extraction.py)
- [headroom/memory/factory.py](headroom/memory/factory.py)
- [tests/test_local_backend_init_race.py](tests/test_local_backend_init_race.py)
- [tests/test_memory/test_core_operations.py](tests/test_memory/test_core_operations.py)
- [tests/test_memory/test_easy.py](tests/test_memory/test_easy.py)
- [tests/test_memory/test_embedder_mps_serialization.py](tests/test_memory/test_embedder_mps_serialization.py)
- [tests/test_memory/test_embedder_thread_cap.py](tests/test_memory/test_embedder_thread_cap.py)
- [tests/test_memory/test_extraction.py](tests/test_memory/test_extraction.py)
- [tests/test_memory/test_factory.py](tests/test_memory/test_factory.py)
- [tests/test_memory/test_factory_embedder_cache.py](tests/test_memory/test_factory_embedder_cache.py)
- [tests/test_memory/test_factory_external.py](tests/test_memory/test_factory_external.py)
- [tests/test_memory/test_local_backend_search.py](tests/test_memory/test_local_backend_search.py)
- [tests/test_memory_integration.py](tests/test_memory_integration.py)

</details>



This page provides an overview of Headroom's hierarchical persistent memory system for LLM applications. The memory system enables applications to maintain long-term context across sessions, manage project-specific knowledge, and implement proactive context retrieval without disrupting provider-side KV caches (Frozen Prefix).

## System Overview

Headroom's memory architecture is centered around the `MemoryHandler` [headroom/proxy/memory_handler.py:166-183](), which bridges proxy traffic with various storage backends. The following diagram illustrates how natural language interactions translate into code-level memory management entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["User Prompt (e.g., 'How do I use the auth module?')"]
        AgentResponse["LLM Response (with memory tool calls)"]
    end

    subgraph "Code Entity Space"
        MemoryHandler["MemoryHandler (headroom/proxy/memory_handler.py)"]
        MemoryConfig["MemoryConfig (headroom/memory/config.py)"]
        HierarchicalMemory["HierarchicalMemory (headroom/memory/core.py)"]
        LocalBackend["LocalBackend (headroom/memory/backends/local.py)"]
        SQLiteMemoryStore["SQLiteMemoryStore (headroom/memory/adapters/sqlite.py)"]
    end

    UserRequest -->|"intercepted by"| MemoryHandler
    MemoryHandler -->|"uses"| MemoryConfig
    MemoryHandler -->|"orchestrates via"| HierarchicalMemory
    HierarchicalMemory -->|"persists via"| LocalBackend
    LocalBackend -->|"writes to"| SQLiteMemoryStore
    
    AgentResponse -->|"parsed by"| MemoryHandler
```
Sources: [headroom/proxy/memory_handler.py:166-183](), [headroom/memory/config.py:1-10](), [headroom/memory/core.py:34-72](), [headroom/memory/backends/local.py:1-12]()

## Key Components

### MemoryHandler
The `MemoryHandler` coordinates memory operations during proxy request handling. It manages tool injection, context retrieval, and response parsing. For details on proxy integration, see [Memory Proxy Integration and Traffic Learner](#5.2).
Sources: [headroom/proxy/memory_handler.py:1-25]()

### Hierarchical Storage and Backends
Headroom supports modular storage strategies through `HierarchicalMemory` and pluggable backends. 
* **Local Backend**: `LocalBackend` provides zero-network embedded persistence using SQLite, SQLite-vec, HNSW, and FTS5 [headroom/memory/backends/local.py:1-12]().
* **Mem0 Integration**: `Mem0Backend` and `DirectMem0Adapter` integrate with Mem0 graph and vector memory systems [headroom/memory/backends/mem0.py:1-10](), [headroom/memory/backends/direct_mem0.py:1-10]().
* **Factory and Configuration**: Components are instantiated via `create_memory_system` in `headroom/memory/factory.py` using configuration defined in `MemoryConfig` [headroom/memory/config.py:1-10](), [headroom/memory/factory.py:66-114]().

For detailed specifications on storage backends, embedder adapters, and per-project partitioning, see [Memory Architecture and Backends](#5.1).
Sources: [headroom/memory/core.py:34-72](), [headroom/memory/config.py:1-10](), [headroom/memory/factory.py:66-114]()

### Injection Modes
The memory system operates under strict caching rules, injecting memories exclusively into the mutable Live Zone. It supports two primary operational modes:
1. `AUTO_TAIL`: Automatically retrieves relevant memories and appends them to the latest user message.
2. `TOOL`: Relies on explicit LLM tool calls (`memory_search` / `memory_save`) to query or store memories.

Sources: [headroom/proxy/memory_handler.py:53-70]()

## Memory MCP Server

Headroom includes a Model Context Protocol (MCP) server in `headroom/memory/mcp_server.py` that exposes memory tools directly to compatible coding agents and IDE extensions. The server handles warm-up initialization, embedder loading, and backend routing.

```mermaid
graph LR
    subgraph "Natural Language Space"
        ClientPrompt["Agent Tool Call (memory_search)"]
    end

    subgraph "Code Entity Space"
        MCPServer["MCPServer (headroom/memory/mcp_server.py)"]
        LocalBackend["LocalBackend (headroom/memory/backends/local.py)"]
        LocalEmbedder["LocalEmbedder (headroom/memory/adapters/embedders.py)"]
    end

    ClientPrompt -->|"invokes"| MCPServer
    MCPServer -->|"encodes query"| LocalEmbedder
    MCPServer -->|"queries index"| LocalBackend
```
Sources: [headroom/memory/mcp_server.py:1-25](), [headroom/memory/backends/local.py:1-12](), [headroom/memory/adapters/embedders.py:1-10]()

## Child Pages

For deeper technical details, refer to the following sub-pages:

* **[Memory Architecture and Backends](#5.1)** — HierarchicalMemory design, storage backends (SQLite-vec, HNSW, FTS5, Qdrant, Neo4j, Mem0), the MemoryFactory, embedder adapters, and per-project partitioning. Covers the memory MCP server and CLI commands.
* **[Memory Proxy Integration and Traffic Learner](#5.2)** — How MemoryHandler integrates with the proxy (auto_tail and tool modes), memory injection into the Live Zone, the TrafficLearner for passive extraction, sync adapters, memory writers, storage router, and memory query policy.

Sources:
* [headroom/proxy/memory_handler.py:1-183]()
* [headroom/memory/core.py:34-72]()
* [headroom/memory/config.py:1-10]()
* [headroom/memory/factory.py:66-114]()
* [headroom/memory/backends/local.py:1-12]()
* [headroom/memory/mcp_server.py:1-25]()

---


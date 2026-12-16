<!-- source: DeepWiki mcp.deepwiki.com · repo tinyhumansai/openhuman · page 6 Memory & the Brain · fetched 2026-11-19 -->

# Memory & the Brain

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [build.rs](build.rs)
- [crates/openhuman-core/src/agent/harness/session/transcript/jsonl.rs](crates/openhuman-core/src/agent/harness/session/transcript/jsonl.rs)
- [crates/openhuman-core/src/agent/tinyagents/turn_runner.rs](crates/openhuman-core/src/agent/tinyagents/turn_runner.rs)
- [crates/openhuman-core/src/integrations/composio/catalog_tests.rs](crates/openhuman-core/src/integrations/composio/catalog_tests.rs)
- [crates/openhuman-core/src/integrations/composio/tools_tests.rs](crates/openhuman-core/src/integrations/composio/tools_tests.rs)
- [crates/openhuman-core/src/mcp/registry/schemas/setup_handlers.rs](crates/openhuman-core/src/mcp/registry/schemas/setup_handlers.rs)
- [crates/openhuman-core/src/memory/guard/families/types.rs](crates/openhuman-core/src/memory/guard/families/types.rs)
- [crates/openhuman-core/src/memory/guard/test_support/fixtures.rs](crates/openhuman-core/src/memory/guard/test_support/fixtures.rs)
- [crates/openhuman-core/src/memory/sources/rpc_tests.rs](crates/openhuman-core/src/memory/sources/rpc_tests.rs)
- [crates/openhuman-core/src/memory/sync/composio/bus_tests.rs](crates/openhuman-core/src/memory/sync/composio/bus_tests.rs)
- [crates/openhuman-core/src/modules/memory/provider.rs](crates/openhuman-core/src/modules/memory/provider.rs)
- [crates/openhuman-core/src/search/tools/tavily/extract_tool.rs](crates/openhuman-core/src/search/tools/tavily/extract_tool.rs)
- [crates/openhuman-core/src/search/tools/tavily/search_tool.rs](crates/openhuman-core/src/search/tools/tavily/search_tool.rs)
- [crates/openhuman-core/src/security/policy/policy_command/classification.rs](crates/openhuman-core/src/security/policy/policy_command/classification.rs)
- [crates/openhuman-core/src/voice/realtime_harness/agent.rs](crates/openhuman-core/src/voice/realtime_harness/agent.rs)
- [docs/README.de.md](docs/README.de.md)
- [docs/README.ja-JP.md](docs/README.ja-JP.md)
- [docs/README.ko.md](docs/README.ko.md)
- [docs/README.ur-pk.md](docs/README.ur-pk.md)
- [docs/README.zh-CN.md](docs/README.zh-CN.md)
- [tests/agent_turn_overrides_e2e.rs](tests/agent_turn_overrides_e2e.rs)
- [tests/raw_coverage/app_credentials_threads_memory_sources_raw_coverage_e2e.rs](tests/raw_coverage/app_credentials_threads_memory_sources_raw_coverage_e2e.rs)
- [tests/raw_coverage/app_state_credentials_raw_coverage_e2e.rs](tests/raw_coverage/app_state_credentials_raw_coverage_e2e.rs)
- [tests/raw_coverage/memory_sources_closure_round23_raw_coverage_e2e.rs](tests/raw_coverage/memory_sources_closure_round23_raw_coverage_e2e.rs)
- [tests/raw_coverage/memory_sync_providers_raw_coverage_e2e.rs](tests/raw_coverage/memory_sync_providers_raw_coverage_e2e.rs)
- [tests/raw_coverage/memory_sync_round23_raw_coverage_e2e.rs](tests/raw_coverage/memory_sync_round23_raw_coverage_e2e.rs)
- [tests/raw_coverage/memory_sync_slack_bus_raw_coverage_e2e.rs](tests/raw_coverage/memory_sync_slack_bus_raw_coverage_e2e.rs)
- [tests/raw_coverage/memory_sync_sources_raw_coverage_e2e.rs](tests/raw_coverage/memory_sync_sources_raw_coverage_e2e.rs)
- [tests/raw_coverage/near90_closure_raw_coverage_e2e.rs](tests/raw_coverage/near90_closure_raw_coverage_e2e.rs)
- [tests/support/noop_memory.rs](tests/support/noop_memory.rs)
- [tests/worker_c_modules_e2e.rs](tests/worker_c_modules_e2e.rs)

</details>



The memory subsystem in OpenHuman provides a persistent, local knowledge engine. It bridges unstructured data (chat transcripts, documents, emails) with structured relational reasoning and semantic vector retrieval. The subsystem is structured around a hierarchical Markdown Memory Tree, an auto-sync ingestion pipeline, module-backed storage via `tinymemory`, embedding backends, and safety/privacy guards.

OpenHuman delegates core memory storage and vector operations to the `tinymemory` module architecture, while maintaining host-side integration adapters, sync pipelines, and UI surfaces within `crates/openhuman-core/src/modules/memory/provider.rs` [crates/openhuman-core/src/modules/memory/provider.rs:1-4]().

## System Architecture

The memory and brain subsystem comprises four core pillars that transform raw inputs into structured knowledge:

### 1. Memory Sources, Sync & Ingestion
The ingestion pipeline handles auto-fetching and syncing of connected data sources (such as Slack, Gmail, Notion, and local file trees). It canonicalizes raw payloads into staged chunks and records sync metrics and cost accounting.
* **For details, see [Memory Sources, Sync & Ingestion](#6.1)**.

### 2. Memory Tree, Obsidian Vault & Safety Guards
The hierarchical Markdown memory tree organizes data into source-specific buffers, rolls them up into global recaps, and maintains an active live mirror as an Obsidian vault on the local filesystem. Safety guards enforce PII normalization and privacy filtering.
* **For details, see [Memory Tree, Obsidian Vault & Safety Guards](#6.2)**.

### 3. Embeddings, Scoring & Retrieval
Embeddings bridge text inputs to vector space using configurable backends (Ollama, OpenAI, or local runtimes). The retrieval engine scores hybrid signals (vector similarity, keyword overlap, graph relations) to inject relevant context into agent prompts.
* **For details, see [Embeddings, Scoring & Retrieval](#6.3)**.

### 4. Brain & Intelligence UI
The frontend memory surfaces render the Brain page, MemoryWorkspace, interactive knowledge graphs (using PixiGraph), MemoryInsights, heatmaps, and sync audit panels.
* **For details, see [Brain & Intelligence UI](#6.4)**.

---

## Diagram: Memory Subsystem Data Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["External Sources / Chat / Documents"]
    end

    subgraph "openhuman-core (Rust)"
        SyncAdapter["Memory Sources & Sync Pipeline"]
        ModuleProv["ModuleMemoryProvider (provider.rs)"]
        GuardFam["Memory Guard & PII Normalizer"]
        
        Input --> SyncAdapter
        SyncAdapter --> GuardFam
        GuardFam --> ModuleProv
    end

    subgraph "Code Entity Space (tinymemory & SQLite)"
        TinyMem["tinymemory Module ABI"]
        MemTree["Markdown Memory Tree / Vault Mirror"]
        VectorStore["Embeddings & Chunk Store"]
        
        ModuleProv -- "RPC / Bus Dispatch" --> TinyMem
        TinyMem --> MemTree
        TinyMem --> VectorStore
    end
```
**Sources:** [crates/openhuman-core/src/modules/memory/provider.rs:1-12](), [tests/raw_coverage/memory_sync_round23_raw_coverage_e2e.rs:57-68]()

---

## Subsystem Integration & RPC Surface

The host interacts with the memory subsystem through defined Rust traits and JSON-RPC dispatch channels, delegating high-throughput vector and tree operations to the `tinymemory` module broker [crates/openhuman-core/src/modules/memory/provider.rs:19-52]().

| Subsystem Component | Role / Target | Primary Code Reference |
| :--- | :--- | :--- |
| **Module Memory Provider** | Driver construction, module policy bookkeeping, and bus proxying | `crates/openhuman-core/src/modules/memory/provider.rs` [crates/openhuman-core/src/modules/memory/provider.rs:1-15]() |
| **Composio Identity Store** | Connecting provider profiles and user identities | `crates/openhuman-core/src/integrations/composio/identity_store.rs` [tests/raw_coverage/memory_sync_round23_raw_coverage_e2e.rs:60-63]() |
| **Memory Sync Bus** | Event subscribers for connection creation and configuration changes | `crates/openhuman-core/src/memory/sync/composio/bus.rs` [tests/raw_coverage/memory_sync_slack_bus_raw_coverage_e2e.rs:54-56]() |
| **Memory Guards** | PII normalization, safety filters, and family rules | `crates/openhuman-core/src/memory/guard/` [tests/raw_coverage/near90_closure_raw_coverage_e2e.rs:23-31]() |

**Sources:** [crates/openhuman-core/src/modules/memory/provider.rs:1-52](), [tests/raw_coverage/memory_sync_round23_raw_coverage_e2e.rs:60-63](), [tests/raw_coverage/memory_sync_slack_bus_raw_coverage_e2e.rs:54-56]()

---


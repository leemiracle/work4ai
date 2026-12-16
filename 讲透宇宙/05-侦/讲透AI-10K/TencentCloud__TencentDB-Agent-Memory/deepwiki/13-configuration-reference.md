<!-- source: DeepWiki mcp.deepwiki.com · repo TencentCloud/TencentDB-Agent-Memory · page 13 Configuration Reference · fetched 2026-11-19 -->

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL.md](INSTALL.md)

</details>





This page provides a comprehensive reference for the configuration options available in the TencentDB Agent Memory system. Configuration is typically managed via `openclaw.plugin.json` for OpenClaw users, `.env` files for Docker deployments, or `tdai-gateway.json` for standalone Hermes deployments [MemoryCore/src/config.ts:1-8]().

The configuration is organized into functional groups, allowing for granular control over the memory lifecycle, storage backends, and context optimization [MemoryCore/src/config.ts:4-7](). For multi-tenant or service-mode deployments, the system also supports instance-level configuration resolution via the `InstanceConfigProvider` [MemoryCore/src/core/instance-config-provider.ts:2-18]().

### Configuration Overview

The system uses a schema-based configuration where most fields have sensible defaults, allowing for a "zero-config" startup in local SQLite mode. In Docker-based deployments, environment variables in the `.env` file are mapped to these internal structures [deploy/global-images/INSTALL.md:25-30]().

#### High-Level Configuration Groups

| Group | Description | Detail Link |
| :--- | :--- | :--- |
| **MemoryCore** | Controls L0 recording, L1 extraction, persona synthesis, and scheduling. | [MemoryCore Configuration](#13.1) |
| **Context Offload** | Manages the compression of tool outputs and Mermaid task graph generation. | [Context Offload Configuration](#13.2) |
| **MemoryProxy** | Configures upstream LLMs, cost guards, and agent-specific routing. | [MemoryProxy Configuration](#13.3) |

---

### Configuration Architecture

The diagram below illustrates how configuration blocks map to internal code entities and their respective responsibilities.

**Configuration to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Capture Settings"]
        B["Extraction Settings"]
        C["Recall Strategy"]
        D["Offload Mode"]
        E["Proxy Upstream"]
        F["Instance Provisioning"]
    end

    subgraph "Code Entity Space"
        A --> G["CaptureConfig"]
        B --> H["ExtractionConfig"]
        C --> I["RecallConfig"]
        D --> J["OffloadConfig"]
        E --> K["ProxyUpstreamConfig"]
        F --> L["InstanceConfigProvider"]

        G -.-> M["MemoryPipelineManager"]
        H -.-> N["CleanContextRunner"]
        I -.-> O["performAutoRecall"]
        J -.-> P["OffloadContextEngine"]
        K -.-> Q["InjectionPipeline"]
        L -.-> R["IConfigSource"]
    end

    style G font-family:monospace
    style H font-family:monospace
    style I font-family:monospace
    style J font-family:monospace
    style K font-family:monospace
    style L font-family:monospace
    style M font-family:monospace
    style N font-family:monospace
    style O font-family:monospace
    style P font-family:monospace
    style Q font-family:monospace
    style R font-family:monospace
```
**Sources:** [MemoryCore/src/config.ts:18-100](), [MemoryCore/src/core/instance-config-provider.ts:127-155]()

---

### MemoryCore Configuration
The MemoryCore configuration defines how raw data flows through the four-layer memory pyramid. It includes retention policies for local shards, extraction frequency, and the "warm-up" logic that accelerates memory formation for new sessions [MemoryCore/src/config.ts:67-82]().

*   **Capture (L0):** Manages `excludeAgents` patterns and the `l0l1RetentionDays` TTL for local JSONL files [MemoryCore/src/config.ts:18-34]().
*   **Extraction (L1):** Defines the `maxMemoriesPerSession` and whether `enableDedup` is active to prevent redundant records [MemoryCore/src/config.ts:37-48]().
*   **Persona (L2/L3):** Controls the `triggerEveryN` memory threshold for updating user profiles and the `maxScenes` capacity [MemoryCore/src/config.ts:51-64]().
*   **Scheduling:** Uses `everyNConversations` and `l1IdleTimeoutSeconds` to determine when background LLM tasks should run [MemoryCore/src/config.ts:67-82]().
*   **Storage & Search:** Governs the `storeBackend` (sqlite/tcvdb/mongodb) and `EmbeddingConfig` for vector search, including Matryoshka `dimensions` support [MemoryCore/src/config.ts:103-139](). The `MEMORY_CORE_STORE_MODE` environment variable controls the storage backend, with `sqlite` as the default and `mongodb` as an experimental option [deploy/global-images/INSTALL.md:67-71]().

For detailed parameter definitions, see [MemoryCore Configuration](#13.1).

---

### Context Offload Configuration
Context offloading is a specialized subsystem designed to reduce LLM input costs and prevent context window overflow by moving large tool outputs to external storage.

*   **Compression Ratios:** Parameters like `mildOffloadRatio` and `aggressiveCompressRatio` determine the aggressiveness of the `OffloadContextEngine` when stripping tool outputs.
*   **Visual Summarization:** The `mmdMaxTokenRatio` controls the size of the Mermaid task graph injected back into the prompt.
*   **Execution Mode:** Selection between `local` (using a sidecar LLM), `backend` (remote service), or `collect` modes.

For instructions on configuring the offload engine and local LLM overrides, see [Context Offload Configuration](#13.2).

---

### MemoryProxy Configuration
MemoryProxy acts as the entry point for coding agents (Claude Code, CodeBuddy, etc.), handling request interception and context injection [INSTALL.md:59]().

*   **Upstream Routing:** Configures `PROXY_UPSTREAM_URL` and `PROXY_UPSTREAM_API_KEY` for the destination LLM [INSTALL.md:29]().
*   **Cost Guard:** Enables per-agent model routing and usage markers to prevent runaway costs.
*   **Observability:** Integrates with Opik or Langfuse for tracing LLM calls and memory injections.

For details on proxy routing and rate limiting, see [MemoryProxy Configuration](#13.3).

---

### Instance and Multi-Tenancy Configuration
For large-scale deployments, the `InstanceConfigProvider` manages dynamic configuration for multiple users or teams [MemoryCore/src/core/instance-config-provider.ts:2-18]().

*   **VDB Configuration:** Per-instance Tencent Cloud VectorDB (TCVDB) connections, including `url`, `apiKey`, and `database` [MemoryCore/src/core/instance-config-provider.ts:27-32]().
*   **COS Configuration:** Global Cloud Object Storage (COS) settings for long-term memory persistence, isolated by `pathPrefix` [MemoryCore/src/core/instance-config-provider.ts:34-42]().
*   **Config Sources:** Supports `LocalConfigSource` (reading from environment variables like `VDB_ENDPOINT`) or remote service-based sources for enterprise integration [MemoryCore/src/core/instance-config-provider.ts:74-97]().

---

### System Data Flow and Config Influence

The following diagram shows how different configuration blocks influence the data lifecycle across the services.

**System Data Flow and Config Influence**
```mermaid
graph LR
    subgraph "Input Processing (MemoryProxy)"
        Request["Agent Request"] -- "ProxyUpstreamConfig" --> Proxy["InjectionPipeline"]
        Proxy -- "RecallConfig" --> Recall["Auto-Recall Hook"]
    end

    subgraph "Memory Lifecycle (MemoryCore)"
        Capture["L0 Capture"] -- "CaptureConfig" --> Pipeline["Pipeline Scheduler"]
        Pipeline -- "ExtractionConfig" --> L1["L1 Extraction"]
        L1 -- "PersonaConfig" --> L3["L3 Persona"]
    end

    subgraph "Storage Layer"
        L1 -- "EmbeddingConfig" --> Store["IMemoryStore"]
        Store -- "TcvdbConfig" --> VDB[("TCVDB")]
        Store -- "SQLite" --> LocalDB[("SQLite-Vec")]
        Store -- "MongoDB" --> Mongo[("MongoDB")]
        VDB -.-> ICP["InstanceConfigProvider"]
        Mongo -.-> ICP
    end

    subgraph "Context Optimization"
        Response["Agent Response"] -- "OffloadConfig" --> Engine["OffloadContextEngine"]
    end

    Request -.-> Capture
    Engine -.-> Request
```
**Sources:** [MemoryCore/src/config.ts:1-170](), [MemoryCore/src/core/instance-config-provider.ts:164-170](), [INSTALL.md:54-60](), [deploy/global-images/INSTALL.md:67-71]()

---


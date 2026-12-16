<!-- source: DeepWiki mcp.deepwiki.com · repo headroomlabs-ai/headroom · page 8 Realignment Architecture Plan · fetched 2026-11-19 -->

# Realignment Architecture Plan

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/headroom-core/Cargo.toml](crates/headroom-core/Cargo.toml)
- [crates/headroom-core/src/transforms/mod.rs](crates/headroom-core/src/transforms/mod.rs)
- [crates/headroom-proxy/Cargo.toml](crates/headroom-proxy/Cargo.toml)
- [crates/headroom-proxy/src/bedrock/invoke.rs](crates/headroom-proxy/src/bedrock/invoke.rs)
- [crates/headroom-proxy/src/bedrock/invoke_streaming.rs](crates/headroom-proxy/src/bedrock/invoke_streaming.rs)
- [crates/headroom-proxy/src/bedrock/mod.rs](crates/headroom-proxy/src/bedrock/mod.rs)
- [crates/headroom-proxy/src/bedrock/vendor.rs](crates/headroom-proxy/src/bedrock/vendor.rs)
- [crates/headroom-proxy/src/config.rs](crates/headroom-proxy/src/config.rs)
- [crates/headroom-proxy/src/error.rs](crates/headroom-proxy/src/error.rs)
- [crates/headroom-proxy/src/lib.rs](crates/headroom-proxy/src/lib.rs)
- [crates/headroom-proxy/src/main.rs](crates/headroom-proxy/src/main.rs)
- [crates/headroom-proxy/src/proxy.rs](crates/headroom-proxy/src/proxy.rs)
- [crates/headroom-proxy/src/tls.rs](crates/headroom-proxy/src/tls.rs)
- [crates/headroom-proxy/src/websocket.rs](crates/headroom-proxy/src/websocket.rs)
- [crates/headroom-proxy/tests/integration_metrics_loopback.rs](crates/headroom-proxy/tests/integration_metrics_loopback.rs)

</details>



The **Realignment Architecture Plan** documents the 9-phase strategic migration of the Headroom proxy from a Python-based FastAPI implementation to a high-performance, pure Rust implementation. This plan addresses critical architectural goals: fixing provider-side cache-busting bugs, implementing the "Live Zone" invariant for compression, and unifying the observability stack under Rust.

## Overview and Objectives

The realignment was motivated by the discovery that aggressive compression of historical conversation turns (the "Frozen Prefix") was frequently causing cache misses on provider side (e.g., Anthropic Prompt Caching), leading to higher costs despite lower token counts. The Python proxy's `IntelligentContextManager` was responsible for this behavior, which has since been removed [crates/headroom-proxy/src/proxy.rs:37-43]().

The new architecture enforces the **Live Zone Invariant**: compression and memory injection are restricted to the latest user message and the current model response, leaving the system prompt and historical turns byte-faithful to maximize cache hits.

### Core Components
*   **`headroom-proxy` Crate**: The new Axum-based Rust proxy core [crates/headroom-proxy/src/proxy.rs:1-12]().
*   **Live Zone Dispatchers**: Specialized Rust logic for Anthropic, OpenAI, and Bedrock that identifies the "hot" part of the request [crates/headroom-core/src/transforms/live_zone.rs:55-60](), [crates/headroom-proxy/src/bedrock/invoke.rs:1-12]().
*   **Drift Detector**: A structural-hash LRU that monitors if client SDKs are mutating history, which would otherwise bust the cache [crates/headroom-proxy/src/proxy.rs:65-70]().
*   **Cache Stabilization**: Normalization passes to ensure byte-fidelity for cache keys [crates/headroom-proxy/src/cache_stabilization/mod.rs:1-17]().

Sources: [crates/headroom-proxy/src/proxy.rs:1-43](), [crates/headroom-core/src/transforms/live_zone.rs:55-60](), [crates/headroom-proxy/src/bedrock/invoke.rs:1-12]()

---

## Realignment Phases

The plan is divided into nine logical phases, grouped into two major execution blocks.

### Phase A–D: Lockdown, Live Zone, Rust Port, and Bedrock/Vertex
These phases focus on locking down the current Python implementation and building the high-performance Rust core, including disabling prefix compression, introducing block dispatchers, porting HTTP/SSE pipelines, and implementing native AWS Bedrock SigV4 and Vertex ADC wrappers.

For details, see [Phase A–D: Lockdown, Live Zone, Rust Port, and Bedrock/Vertex](#8.1).

Sources: [crates/headroom-proxy/src/proxy.rs:44-90](), [crates/headroom-proxy/src/config.rs:23-35]()

### Phase E–I: Cache Stabilization, Auth Policy, RTK, and Python Retirement
These phases focus on production-grade features, stabilizing prompt cache keys against dynamic values, enforcing authentication-mode compression gates, integrating Rust Token Killer (RTK) observability, retiring the Python proxy core, and solidifying the parity test harness.

For details, see [Phase E–I: Cache Stabilization, Auth Policy, RTK, and Python Retirement](#8.2).

Sources: [crates/headroom-proxy/src/config.rs:145-169](), [Cargo.toml:1-20]()

---

## System Architecture Transition

The following diagram illustrates the transition from the Python-centric architecture to the Rust-centric Realignment architecture.

### Proxy Request Flow (Post-Realignment)

```mermaid
graph TD
    Client["Client"] -->|"HTTP POST"| Axum["AxumRouter crates/headroom-proxy/src/proxy.rs"]
    Axum --> Auth["AuthClassifier headroom_core::auth_mode::classify"]
    Auth --> Dispatcher["LiveZoneDispatcher crates/headroom-core/src/transforms/live_zone.rs"]
    
    subgraph "Rust Core"
        Dispatcher --> Drift["DriftState crates/headroom-proxy/src/proxy.rs"]
        Dispatcher --> Compressor["SmartCrusher headroom_core::transforms::smart_crusher"]
        Dispatcher --> ToolNormalize["ToolNormalize crates/headroom-proxy/src/cache_stabilization/tool_def_normalize.rs"]
        Dispatcher --> CacheControl["CacheControlAutoFrozen crates/headroom-proxy/src/config.rs"]
    end
    
    Drift --> Cache["ProviderPrefixCache"]
    Compressor --> Forwarder["HTTPForwarder crates/headroom-proxy/src/proxy.rs"]
    ToolNormalize --> Forwarder
    CacheControl --> Forwarder
    
    Forwarder --> Provider["ProviderUpstream"]
```

Sources: [crates/headroom-proxy/src/proxy.rs:1-150](), [crates/headroom-core/src/transforms/live_zone.rs:55-60](), [crates/headroom-proxy/src/config.rs:90-125]()

---

## Code Entity Mapping

This table maps high-level realignment concepts to their specific implementation entities in the codebase.

| Concept | Python Entity (Legacy) | Rust Entity (Realignment) |
| :--- | :--- | :--- |
| **Proxy Server** | `headroom.proxy.server.FastAPI` | `crates/headroom-proxy/src/proxy.rs:build_app` |
| **Auth Mode** | `headroom.proxy.auth_mode.classify_auth_mode` | `headroom_core::auth_mode::classify` |
| **Live Zone (Anthropic)** | `headroom.proxy.handlers.anthropic` | `crates/headroom-core/src/transforms/live_zone.rs:compress_anthropic_live_zone` |
| **Drift Detection** | N/A | `crates/headroom-proxy/src/proxy.rs:AppState::drift_state` |
| **AWS Bedrock Invoke** | `headroom.providers.bedrock` | `crates/headroom-proxy/src/bedrock/invoke.rs:handle_invoke` |
| **AWS Bedrock Streaming** | `headroom.providers.bedrock` | `crates/headroom-proxy/src/bedrock/invoke_streaming.rs:handle_invoke_streaming` |
| **Vertex AI Invoke** | `headroom.providers.vertex` | `crates/headroom-proxy/src/vertex/` |
| **Metrics** | `headroom.proxy.prometheus_metrics` | `crates/headroom-proxy/src/observability/` |

### Code Entity Space Bridge

```mermaid
graph LR
    subgraph "Python Space"
        PY_SVR["headroom.proxy.server"]
        PY_HND["headroom.proxy.handlers"]
        PY_AUTH["headroom.proxy.auth_mode"]
        PY_BEDROCK["headroom.providers.bedrock"]
    end

    subgraph "Rust Space"
        RS_SVR["crates/headroom-proxy/src/proxy.rs::build_app"]
        RS_LZ["crates/headroom-core/src/transforms/live_zone.rs::compress_anthropic_live_zone"]
        RS_AUTH["headroom_core::auth_mode::classify"]
        RS_BEDROCK["crates/headroom-proxy/src/bedrock/invoke.rs::handle_invoke"]
    end

    PY_SVR -->|"Migrates to"| RS_SVR
    PY_HND -->|"Migrates to"| RS_LZ
    PY_AUTH -->|"Migrates to"| RS_AUTH
    PY_BEDROCK -->|"Migrates to"| RS_BEDROCK
```

Sources: [crates/headroom-proxy/src/proxy.rs:30-90](), [crates/headroom-core/src/transforms/live_zone.rs:55-60](), [crates/headroom-proxy/src/bedrock/invoke.rs:133-145]()

---


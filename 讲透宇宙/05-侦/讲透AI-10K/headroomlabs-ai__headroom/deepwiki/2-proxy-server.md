<!-- source: DeepWiki mcp.deepwiki.com · repo headroomlabs-ai/headroom · page 2 Proxy Server · fetched 2026-11-19 -->

# Proxy Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/content/docs/proxy.mdx](docs/content/docs/proxy.mdx)
- [headroom/cli/proxy.py](headroom/cli/proxy.py)
- [headroom/proxy/debug_introspection.py](headroom/proxy/debug_introspection.py)
- [headroom/proxy/handlers/anthropic.py](headroom/proxy/handlers/anthropic.py)
- [headroom/proxy/handlers/gemini.py](headroom/proxy/handlers/gemini.py)
- [headroom/proxy/handlers/openai.py](headroom/proxy/handlers/openai.py)
- [headroom/proxy/handlers/streaming.py](headroom/proxy/handlers/streaming.py)
- [headroom/proxy/helpers.py](headroom/proxy/helpers.py)
- [headroom/proxy/loopback_guard.py](headroom/proxy/loopback_guard.py)
- [headroom/proxy/models.py](headroom/proxy/models.py)
- [headroom/proxy/server.py](headroom/proxy/server.py)
- [headroom/proxy/stage_timer.py](headroom/proxy/stage_timer.py)
- [headroom/proxy/warmup.py](headroom/proxy/warmup.py)
- [headroom/proxy/ws_session_registry.py](headroom/proxy/ws_session_registry.py)
- [scripts/repro_codex_replay.py](scripts/repro_codex_replay.py)
- [tests/test_anthropic_pre_upstream_backpressure.py](tests/test_anthropic_pre_upstream_backpressure.py)
- [tests/test_backend_nonstreaming_cache_metrics.py](tests/test_backend_nonstreaming_cache_metrics.py)
- [tests/test_backend_streaming_cache_metrics.py](tests/test_backend_streaming_cache_metrics.py)
- [tests/test_cli_proxy_env.py](tests/test_cli_proxy_env.py)
- [tests/test_gemini_ccr_continuation_usage.py](tests/test_gemini_ccr_continuation_usage.py)
- [tests/test_perf_per_port_logs.py](tests/test_perf_per_port_logs.py)
- [tests/test_proxy/test_gemini_savings_profile.py](tests/test_proxy/test_gemini_savings_profile.py)
- [tests/test_proxy_debug_endpoints.py](tests/test_proxy_debug_endpoints.py)
- [tests/test_proxy_eager_preload_bind.py](tests/test_proxy_eager_preload_bind.py)
- [tests/test_proxy_health.py](tests/test_proxy_health.py)
- [tests/test_scripts/test_repro_codex_replay_smoke.py](tests/test_scripts/test_repro_codex_replay_smoke.py)

</details>



The `HeadroomProxy` is a high-performance LLM interceptor built on FastAPI and Uvicorn. It acts as a transparent gateway between LLM clients (like coding agents, SDKs, or CLI tools) and model providers (Anthropic, OpenAI, Gemini, etc.). Its primary role is to intercept outgoing requests, apply the compression pipeline to reduce token counts, and manage memory injection before forwarding traffic to the upstream API.

As a PARENT page, this document provides a high-level overview of the proxy architecture, startup lifecycle, and interception mechanisms. For detailed technical specifications, refer to the child pages:
- [Provider Routing and Request Lifecycle](#2.1) — Route registration, byte-faithful passthrough/streaming, Codex WebSockets, and Responses API aliasing.
- [Authentication and Client Classification](#2.2) — `AuthMode` definitions (`PAYG`, `OAuth`, `Subscription`), client identification, and compression policy drivers.
- [Rust Proxy Core (headroom-proxy crate)](#2.3) — High-performance Rust axum-based proxy components (`AppState`, `build_app`, `forward_http`, Bedrock SigV4).
- [Observability: Dashboard, Metrics, and Perf Analyzer](#2.4) — `SavingsTracker`, Prometheus export, stats endpoints, web dashboard, and CLI log analysis.

---

### High-Level Architecture

The proxy is designed for "byte-faithful" passthrough, ensuring that unless a compression transform is explicitly applied, the request and response remain identical to a direct provider connection. It utilizes a mixin-based architecture where specific provider logic is isolated into handler classes.

#### Core Components
*   **`HeadroomProxy`**: The central FastAPI application that manages the server lifecycle, shared state (cache, metrics, rate limiters), and route registration [headroom/proxy/server.py:1-22]().
*   **Provider Mixins**: Dedicated logic for protocol-specific handling (e.g., `AnthropicHandlerMixin`, `OpenAIHandlerMixin`, `GeminiHandlerMixin`) [headroom/proxy/handlers/anthropic.py:1-4](), [headroom/proxy/handlers/openai.py:1-4](), [headroom/proxy/handlers/gemini.py:1-4]().
*   **Outcome Engine**: A unified reporting system that standardizes metrics across different provider response formats using the `RequestOutcome` model [headroom/proxy/outcome.py:37-46]().

#### System Entity Mapping (Natural Language to Code)

**Diagram: Proxy Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Proxy Server"]
        B["Request Outcome"]
        C["Compression Pipeline"]
        D["Metrics & Observability"]
    end

    subgraph "Code Entity Space"
        A_C["class HeadroomProxy"]
        B_C["class RequestOutcome"]
        C_C["class TransformPipeline"]
        D_C["class PrometheusMetrics"]
        
        A_F["headroom/proxy/server.py"]
        B_F["headroom/proxy/outcome.py"]
        C_F["headroom/pipeline.py"]
        D_F["headroom/proxy/prometheus_metrics.py"]
    end

    A --- A_C
    A_C --- A_F
    
    B --- B_C
    B_C --- B_F
    
    C --- C_C
    C_C --- C_F
    
    D --- D_C
    D_C --- D_F
```
Sources: [headroom/proxy/server.py:1-22](), [headroom/proxy/outcome.py:37-46](), [headroom/pipeline.py:101-107]()

---

### Startup and Lifecycle

The proxy is typically launched via the CLI command `headroom proxy` [headroom/cli/proxy.py:1-25](). During startup, it validates proxy dependencies, parses configuration, registers provider routes, and spawns worker processes via Uvicorn.

#### Startup Sequence Mapping (Natural Language to Code)

**Diagram: Proxy Startup Sequence**
```mermaid
sequenceDiagram
    participant CLI as "headroom proxy <headroom/cli/proxy.py>"
    participant PC as "ProxyConfig <headroom/proxy/models.py>"
    participant HP as "HeadroomProxy <headroom/proxy/server.py>"
    participant PR as "register_provider_routes() <headroom/providers/proxy_routes.py>"
    participant UV as "Uvicorn <uvicorn>"

    CLI->>PC: "Parse flags/env"
    PC->>HP: "Initialize AppState"
    HP->>PR: "register_provider_routes(app, proxy)"
    PR->>HP: "Mount FastAPI Routes"
    HP->>UV: "run_server()"
    UV->>HP: "Lifecycle: startup"
```
Sources: [headroom/cli/proxy.py:1-25](), [headroom/proxy/models.py:147-177](), [headroom/proxy/server.py:1-22](), [headroom/providers/proxy_routes.py:101-119]()

---

### Request Interception Logic

When a request hits a provider endpoint (e.g., `/v1/messages`), the proxy executes a standardized pipeline:
1.  **Classification**: Identifies the client and project context [headroom/proxy/handlers/anthropic.py:35-57]().
2.  **Optimization**: Dispatches the request body to the transform pipeline [headroom/proxy/server.py:1-22]().
3.  **Forwarding**: Sends the optimized request upstream using `httpx` [headroom/proxy/handlers/anthropic.py:189-200]().
4.  **Outcome Recording**: Captures token counts, latency, and cache hits into a `RequestOutcome` [headroom/proxy/outcome.py:37-46]().

For complete implementation details, see [Provider Routing and Request Lifecycle](#2.1).

---

### Key Subsystems

#### Authentication and Client Classification
The proxy uses `classify_auth_mode` and `classify_client` to detect driving tools and apply appropriate optimization profiles [headroom/proxy/handlers/openai.py:103-107]().
For details, see [Authentication and Client Classification](#2.2).

#### Rust Proxy Core
Performance-critical components such as upstream routing, live-zone compression dispatch, and Bedrock SigV4 signing are implemented in Rust within the `crates/headroom-proxy` crate [headroom/proxy/server.py:150-194]().
For details, see [Rust Proxy Core (headroom-proxy crate)](#2.3).

#### Observability
The proxy exports real-time metrics and tracks savings statistics via `SavingsTracker` and `PrometheusMetrics` [headroom/proxy/server.py:180]().
For details, see [Observability: Dashboard, Metrics, and Perf Analyzer](#2.4).

Sources: [headroom/proxy/server.py:1-22](), [headroom/proxy/handlers/anthropic.py:35-57](), [headroom/proxy/handlers/openai.py:103-107](), [headroom/proxy/outcome.py:37-46]()

---


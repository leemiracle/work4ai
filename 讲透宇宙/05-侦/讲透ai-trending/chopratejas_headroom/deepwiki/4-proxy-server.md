<!-- source: DeepWiki mcp.deepwiki.com · repo chopratejas/headroom · page 4 Proxy Server · fetched 2026-11-19 -->

# Proxy Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/content/docs/configuration.mdx](docs/content/docs/configuration.mdx)
- [headroom/cli/proxy.py](headroom/cli/proxy.py)
- [headroom/providers/proxy_routes.py](headroom/providers/proxy_routes.py)
- [headroom/proxy/handlers/anthropic.py](headroom/proxy/handlers/anthropic.py)
- [headroom/proxy/handlers/gemini.py](headroom/proxy/handlers/gemini.py)
- [headroom/proxy/handlers/openai.py](headroom/proxy/handlers/openai.py)
- [headroom/proxy/handlers/streaming.py](headroom/proxy/handlers/streaming.py)
- [headroom/proxy/helpers.py](headroom/proxy/helpers.py)
- [headroom/proxy/models.py](headroom/proxy/models.py)
- [headroom/proxy/outcome.py](headroom/proxy/outcome.py)
- [headroom/proxy/server.py](headroom/proxy/server.py)
- [tests/e2e_ws_codex_usage_headers.py](tests/e2e_ws_codex_usage_headers.py)
- [tests/parity/fixtures/codex_openai_contracts/codex-openai-interaction.schema.json](tests/parity/fixtures/codex_openai_contracts/codex-openai-interaction.schema.json)
- [tests/test_cli_proxy_env.py](tests/test_cli_proxy_env.py)
- [tests/test_codex_openai_contract_parity.py](tests/test_codex_openai_contract_parity.py)
- [tests/test_openai_codex_ws_timings.py](tests/test_openai_codex_ws_timings.py)
- [tests/test_provider_proxy_routes.py](tests/test_provider_proxy_routes.py)
- [tests/test_proxy_codex_route_aliases.py](tests/test_proxy_codex_route_aliases.py)
- [tests/test_proxy_google_cloudcode_route_aliases.py](tests/test_proxy_google_cloudcode_route_aliases.py)
- [tests/test_proxy_streaming_ratelimit_headers.py](tests/test_proxy_streaming_ratelimit_headers.py)
- [tests/test_request_outcome.py](tests/test_request_outcome.py)
- [tests/test_ws_http_fallback.py](tests/test_ws_http_fallback.py)
- [wiki/cli.md](wiki/cli.md)
- [wiki/configuration.md](wiki/configuration.md)
- [wiki/macos-deployment.md](wiki/macos-deployment.md)
- [wiki/metrics.md](wiki/metrics.md)
- [wiki/proxy.md](wiki/proxy.md)

</details>



The Proxy Server provides a production-ready, transparent optimization layer that sits between LLM clients and provider APIs. It enables zero-code-change integration by acting as a drop-in replacement for Anthropic, OpenAI, and Gemini API endpoints, automatically applying context optimization transforms to all requests.

**Scope**: This document covers proxy server deployment, configuration, middleware components, and production features. For details on configuration settings, see [Proxy Configuration & Deployment](#4.1). For details on internal middleware, see [Proxy Features & Middleware](#4.2). For proxy-specific CCR features, see [CCR Endpoints & Tool Injection](#4.3). For protocol-specific implementation details, see [Provider Protocol Handlers](#4.4). For authentication and subscription management, see [Auth Mode & Subscription Tracking](#4.5).

---

## Architecture Overview

The proxy server is built on FastAPI and orchestrates multiple optimization and observability components through the `HeadroomProxy` class [headroom/proxy/server.py:204-212](). It uses a mixin-based architecture to handle multiple provider protocols simultaneously, including specialized support for Google Cloud Code and Vertex AI [headroom/proxy/handlers/gemini.py:34-44]().

### Component Hierarchy

```mermaid
graph TB
    CLI["CLI Entry Point<br/>'headroom proxy'"]
    RunServer["run_server()<br/>server.py"]
    
    FastAPI["FastAPI Application<br/>'app'"]
    HeadroomProxy["HeadroomProxy<br/>server.py:204"]
    
    subgraph "Transform Layer"
        TransformPipeline["TransformPipeline<br/>headroom/pipeline.py"]
        ContentRouter["ContentRouter<br/>headroom/transforms.py"]
        SmartCrusher["SmartCrusher<br/>headroom/transforms.py"]
    end
    
    subgraph "Middleware & State"
        SemanticCache["SemanticCache<br/>headroom/proxy/semantic_cache.py"]
        TokenBucketRateLimiter["TokenBucketRateLimiter<br/>headroom/proxy/rate_limiter.py"]
        CostTracker["CostTracker<br/>headroom/proxy/cost.py"]
        PrometheusMetrics["PrometheusMetrics<br/>headroom/proxy/prometheus_metrics.py"]
        RequestLogger["RequestLogger<br/>headroom/proxy/request_logger.py"]
        SavingsTracker["SavingsTracker<br/>headroom/proxy/cost.py"]
    end
    
    subgraph "CCR Components"
        CCRToolInjector["CCRToolInjector<br/>headroom/ccr.py"]
        CCRResponseHandler["CCRResponseHandler<br/>headroom/ccr.py"]
        ContextTracker["ContextTracker<br/>headroom/ccr.py"]
    end
    
    subgraph "Provider Handlers"
        AnthropicHandler["AnthropicHandlerMixin<br/>headroom/proxy/handlers/anthropic.py"]
        OpenAIHandler["OpenAIHandlerMixin<br/>headroom/proxy/handlers/openai.py"]
        GeminiHandler["GeminiHandlerMixin<br/>headroom/proxy/handlers/gemini.py"]
        StreamingMixin["StreamingMixin<br/>headroom/proxy/handlers/streaming.py"]
    end
    
    CLI --> RunServer
    RunServer --> FastAPI
    FastAPI --> HeadroomProxy
    
    HeadroomProxy --> TransformPipeline
    TransformPipeline --> ContentRouter
    
    HeadroomProxy --> SemanticCache
    HeadroomProxy --> TokenBucketRateLimiter
    HeadroomProxy --> CostTracker
    HeadroomProxy --> PrometheusMetrics
    HeadroomProxy --> RequestLogger
    HeadroomProxy --> SavingsTracker
    
    HeadroomProxy --> CCRToolInjector
    HeadroomProxy --> CCRResponseHandler
    HeadroomProxy --> ContextTracker
    
    HeadroomProxy -.-> AnthropicHandler
    HeadroomProxy -.-> OpenAIHandler
    HeadroomProxy -.-> GeminiHandler
    HeadroomProxy -.-> StreamingMixin
```

**Sources**: [headroom/proxy/server.py:204-220](), [headroom/proxy/server.py:107-164](), [headroom/cli/proxy.py:143-213]()

---

## Request Flow

The proxy processes requests through a multi-stage pipeline. A key distinction is the **Optimization Mode** defined in `ProxyConfig.mode` [headroom/proxy/models.py:122]():
- `token`: Prioritize maximum compression; prior turns may be rewritten for max savings [headroom/cli/proxy.py:13]().
- `cache`: Freeze prior turns to maximize provider prefix-cache stability [headroom/proxy/models.py:121]().

```mermaid
sequenceDiagram
    participant Client as "LLM Client<br/>(Claude Code, Cursor)"
    participant Proxy as "HeadroomProxy<br/>handle_openai_chat"
    participant Cache as "SemanticCache"
    participant Pipeline as "TransformPipeline"
    participant Provider as "Upstream Provider<br/>(Anthropic/OpenAI)"
    participant CostTracker as "CostTracker"
    
    Client->>Proxy: POST /v1/chat/completions
    Proxy->>Proxy: Check Rate Limits & Budget
    Proxy->>Cache: get(messages, model)
    alt Cache Hit
        Cache-->>Proxy: CacheEntry
        Proxy-->>Client: Cached Response
    end
    
    Proxy->>Pipeline: apply(messages)
    Note over Pipeline: SmartCrusher, CodeAware,<br/>IntelligentContextManager
    Pipeline-->>Proxy: TransformResult
    
    Proxy->>Provider: Forward Optimized Request
    Provider-->>Proxy: SSE Stream / JSON Response
    
    Proxy->>CostTracker: record_request_outcome()
    Proxy->>Proxy: Log RequestLog
    Proxy-->>Client: Final Response
```

**Sources**: [headroom/proxy/handlers/openai.py:85-110](), [headroom/proxy/handlers/anthropic.py:68-112](), [headroom/proxy/models.py:22-71]()

---

## Configuration System

### ProxyConfig Dataclass
The `ProxyConfig` class consolidates server, optimization, and observability settings [headroom/proxy/models.py:94-218]().

| Category | Parameter | Type | Default | Description |
|----------|-----------|------|---------|-------------|
| **Server** | `port` | `int` | `8787` | Bind port [headroom/proxy/models.py:99]() |
| **Mode** | `mode` | `str` | `"token"` | `token` (compression) or `cache` (stability) [headroom/proxy/models.py:122]() |
| **Optimization**| `optimize`| `bool` | `True` | Enable compression pipeline [headroom/proxy/models.py:125]() |
| **Memory** | `memory_enabled` | `bool` | `False` | Enable persistent user memory [headroom/proxy/models.py:210]() |
| **CCR** | `ccr_inject_tool` | `bool` | `True` | Inject `headroom_retrieve` tool [headroom/proxy/models.py:133]() |
| **Savings** | `savings_profile` | `str` | `None` | Named savings policy (e.g., `agent-90`) [headroom/proxy/models.py:172]() |

### CLI Interface
The `headroom proxy` command exposes these settings via flags [headroom/cli/proxy.py:143-213](). It supports advanced options like `--intercept-tool-results` to opt-in to experimental AST-based outliners [headroom/cli/proxy.py:168-174]().

For details on all available configuration options and deployment patterns, see [Proxy Configuration & Deployment](#4.1).

**Sources**: [headroom/proxy/models.py:94-218](), [headroom/cli/proxy.py:143-213]()

---

## Key Middleware Components

### Durable Savings Tracking
The `CostTracker` persists cumulative proxy compression savings to `proxy_savings.json` [headroom/proxy/server.py:117-124](). It computes savings based on the difference between `input_tokens_original` and `input_tokens_optimized` [headroom/proxy/models.py:31-35]().

### Semantic Caching
`SemanticCache` provides an LRU-based response cache [headroom/proxy/server.py:164](). It compute keys using hashes of normalized request payloads. For details, see [Proxy Features & Middleware](#4.2).

### Memory Integration
`MemoryHandler` provides persistent memory capabilities [headroom/proxy/server.py:144](). It supports different injection modes, notably `live_zone_tail`, which appends retrieved context to the latest user message to preserve provider prefix-cache stability [headroom/proxy/helpers.py:214-224]().

For a comprehensive overview of all proxy features and middleware, see [Proxy Features & Middleware](#4.2).

**Sources**: [headroom/proxy/cost.py:117-124](), [headroom/proxy/helpers.py:214-224](), [headroom/proxy/models.py:22-62]()

---

## CCR Endpoints & Tool Injection

The proxy integrates with the Compress-Cache-Retrieve (CCR) system:
- **Tool Injection**: `CCRToolInjector` adds the `headroom_retrieve` tool to requests [headroom/proxy/server.py:72]().
- **Response Handling**: `CCRResponseHandler` automatically expands retrieval markers in model outputs [headroom/proxy/server.py:72]().
- **Context Tracking**: `ContextTracker` maintains multi-turn awareness for proactive expansion [headroom/proxy/server.py:74]().

For detailed information on these components, see [CCR Endpoints & Tool Injection](#4.3).

**Sources**: [headroom/proxy/server.py:67-78]()

---

## Provider Protocol Handlers

`HeadroomProxy` uses a mixin-based architecture to handle diverse provider protocols:
- **OpenAI**: `OpenAIHandlerMixin` manages Chat Completions and Responses API [headroom/proxy/handlers/openai.py:1-4](). It includes specialized handling for Codex ChatGPT-subscription auth, synthesizing OpenAI-compatible responses for `/v1/models` [headroom/providers/proxy_routes.py:76-88]().
- **Anthropic**: `AnthropicHandlerMixin` handles Messages API and deterministic tool sorting to preserve cache stability [headroom/proxy/handlers/anthropic.py:172-175]().
- **Gemini**: `GeminiHandlerMixin` manages Google Gemini API, including conversion from Gemini's `contents[]` format to internal OpenAI-style `messages[]` [headroom/proxy/handlers/gemini.py:110-136]().
- **Streaming**: `StreamingMixin` provides SSE parsing and online usage tracking for all providers [headroom/proxy/handlers/streaming.py:63-68]().

For a detailed explanation of each provider's handler, see [Provider Protocol Handlers](#4.4).

**Sources**: [headroom/proxy/handlers/openai.py:1-4](), [headroom/proxy/handlers/anthropic.py:1-4](), [headroom/proxy/handlers/gemini.py:1-4](), [headroom/proxy/handlers/streaming.py:63-68]()

---

## Auth Mode & Subscription Tracking

The proxy implements a tiered authentication system handled via `AuthMode` [headroom/proxy/handlers/openai.py:54-58]().
- **Copilot Auth**: Supports GitHub Copilot API auth and upstream URL building [headroom/proxy/handlers/openai.py:47-51]().
- **Codex Auth**: Handles ChatGPT-subscription OAuth, specifically intercepting `/v1/models` to avoid 403 errors from upstream [headroom/providers/proxy_routes.py:76-88]().
- **Subscription Tracking**: Tracks quota management for GitHub Copilot and Anthropic OAuth accounts [headroom/proxy/server.py:168-174]().

For a detailed explanation of the authentication modes, see [Auth Mode & Subscription Tracking](#4.5).

**Sources**: [headroom/proxy/server.py:168-174](), [headroom/providers/proxy_routes.py:76-88](), [headroom/proxy/handlers/openai.py:47-58]()

---

## Observability & Dashboard

The proxy includes a built-in dashboard [headroom/proxy/server.py:84](). It provides real-time visualization of:
- **Compression Savings**: Tracks tokens saved per request and cumulative session totals [headroom/proxy/models.py:34-35]().
- **Latency**: Measures `optimization_latency_ms` and `total_latency_ms` [headroom/proxy/models.py:38-39]().
- **Prometheus**: Exports counters and histograms for monitoring [headroom/proxy/server.py:160]().

**Sources**: [headroom/proxy/server.py:84](), [headroom/proxy/models.py:22-71](), [headroom/proxy/prometheus_metrics.py:1-10]()

---

## Production Considerations

### Performance & Limits
The proxy enforces strict safety limits to ensure stability [headroom/proxy/server.py:125-132]():
- `MAX_REQUEST_BODY_SIZE`: Limits incoming payload size [headroom/proxy/server.py:130]().
- `MAX_SSE_BUFFER_SIZE`: Caps memory usage for streaming response parsing [headroom/proxy/server.py:131]().
- `COMPRESSION_TIMEOUT_SECONDS`: Prevents optimization from blocking the request indefinitely [headroom/proxy/server.py:126]().

### Backpressure
The CLI supports `--limit-concurrency` and `--max-connections` to manage upstream load [headroom/cli/proxy.py:166-181](). For Anthropic, it can enforce pre-upstream backpressure to prevent cold-start storms [headroom/cli/proxy.py:202-210]().

**Sources**: [headroom/proxy/server.py:125-132](), [headroom/cli/proxy.py:166-210]()

---


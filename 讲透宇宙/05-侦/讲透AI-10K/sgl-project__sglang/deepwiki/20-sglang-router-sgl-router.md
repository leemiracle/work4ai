<!-- source: DeepWiki mcp.deepwiki.com · repo sgl-project/sglang · page 20 SGLang Router (sgl-router) · fetched 2026-11-19 -->

# SGLang Router (sgl-router)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/sglang/srt/entrypoints/anthropic/protocol.py](python/sglang/srt/entrypoints/anthropic/protocol.py)
- [python/sglang/srt/entrypoints/anthropic/serving.py](python/sglang/srt/entrypoints/anthropic/serving.py)
- [sgl-router/REFERENCE.md](sgl-router/REFERENCE.md)
- [sgl-router/monitoring/README.md](sgl-router/monitoring/README.md)
- [sgl-router/src/buckets_reorg.rs](sgl-router/src/buckets_reorg.rs)
- [sgl-router/src/config/cli.rs](sgl-router/src/config/cli.rs)
- [sgl-router/src/config/types.rs](sgl-router/src/config/types.rs)
- [sgl-router/src/main.rs](sgl-router/src/main.rs)
- [sgl-router/src/policies/dp_rank.rs](sgl-router/src/policies/dp_rank.rs)
- [sgl-router/src/protocol/anthropic/request.rs](sgl-router/src/protocol/anthropic/request.rs)
- [sgl-router/src/proxy/grpc.rs](sgl-router/src/proxy/grpc.rs)
- [sgl-router/src/proxy/sse.rs](sgl-router/src/proxy/sse.rs)
- [sgl-router/src/server/app.rs](sgl-router/src/server/app.rs)
- [sgl-router/src/server/error.rs](sgl-router/src/server/error.rs)
- [sgl-router/src/server/grpc.rs](sgl-router/src/server/grpc.rs)
- [sgl-router/src/server/routes/cache.rs](sgl-router/src/server/routes/cache.rs)
- [sgl-router/src/server/routes/chat.rs](sgl-router/src/server/routes/chat.rs)
- [sgl-router/src/server/routes/chat/forward.rs](sgl-router/src/server/routes/chat/forward.rs)
- [sgl-router/src/server/routes/chat/preparation.rs](sgl-router/src/server/routes/chat/preparation.rs)
- [sgl-router/src/server/routes/messages.rs](sgl-router/src/server/routes/messages.rs)
- [sgl-router/src/server/routes/mod.rs](sgl-router/src/server/routes/mod.rs)
- [sgl-router/src/server/routes/tokenize.rs](sgl-router/src/server/routes/tokenize.rs)
- [sgl-router/src/server/routes/unsupported.rs](sgl-router/src/server/routes/unsupported.rs)
- [sgl-router/src/server/routes/worker_info.rs](sgl-router/src/server/routes/worker_info.rs)
- [sgl-router/src/workers/introspect.rs](sgl-router/src/workers/introspect.rs)
- [sgl-router/src/workers/manager.rs](sgl-router/src/workers/manager.rs)
- [sgl-router/src/workers/worker.rs](sgl-router/src/workers/worker.rs)
- [sgl-router/tests/proxy/bucket_routing.rs](sgl-router/tests/proxy/bucket_routing.rs)
- [sgl-router/tests/proxy/chat_routing.rs](sgl-router/tests/proxy/chat_routing.rs)
- [sgl-router/tests/proxy/chat_routing/reorg.rs](sgl-router/tests/proxy/chat_routing/reorg.rs)
- [sgl-router/tests/proxy/dp_rank_routing.rs](sgl-router/tests/proxy/dp_rank_routing.rs)
- [sgl-router/tests/proxy/grpc_routing.rs](sgl-router/tests/proxy/grpc_routing.rs)
- [sgl-router/tests/proxy/messages_api.rs](sgl-router/tests/proxy/messages_api.rs)
- [sgl-router/tests/proxy/pd_bootstrap_injection/reliability.rs](sgl-router/tests/proxy/pd_bootstrap_injection/reliability.rs)
- [test/registered/unit/entrypoints/anthropic/test_serving.py](test/registered/unit/entrypoints/anthropic/test_serving.py)

</details>



## Purpose and Scope

This parent page provides a high-level overview of the Rust-based router ecosystem for SGLang (`sgl-router`), which operates as a slim, KV-aware proxy layer managing worker discovery, state synchronization, and request routing across distributed inference workers [sgl-router/src/server/app.rs:1-50](), [sgl-router/src/main.rs:1-40](). Detailed technical specifications for cache-aware routing policies, Kubernetes discovery, and the gRPC/tool pipeline are covered in the child pages [sgl-router/REFERENCE.md:1-20]().

Sources: [sgl-router/src/server/app.rs:1-50](), [sgl-router/src/main.rs:1-40](), [sgl-router/REFERENCE.md:1-20]()

---

## System Overview and Architecture

The `sgl-router` crate is designed as an independent HTTP and gRPC proxy that accepts client inference requests (such as OpenAI-compatible chat completions or native `/generate` calls) and dispatches them to backend SGLang worker nodes [sgl-router/src/server/routes/chat.rs:129-155](), [sgl-router/src/proxy/grpc.rs:1-30](). It coordinates state via `AppContext` and manages worker registries, health checks, and load distribution policies [sgl-router/src/server/app_context.rs:1-40](), [sgl-router/src/workers/manager.rs:1-30]().

### 1. Client Request to Router Route Handlers

```mermaid
graph LR
    Client["ClientRequest"]
    ChatRoute["chat_completions"]
    MessagesRoute["messages"]
    GenerateRoute["generate"]
    ProxyLayer["proxy::forward_request"]

    Client --> ChatRoute
    Client --> MessagesRoute
    Client --> GenerateRoute
    ChatRoute --> ProxyLayer
    MessagesRoute --> ProxyLayer
    GenerateRoute --> ProxyLayer
```

Sources: [sgl-router/src/server/routes/chat.rs:129-155](), [sgl-router/src/server/routes/messages.rs:37-58]()

### 2. Core Server and State Components

The router runtime relies on centralized state containers to track worker endpoints, policies, and tokenizers [sgl-router/src/server/app_context.rs:1-50](), [sgl-router/src/workers/worker.rs:1-40]().

```mermaid
graph LR
    Ctx["AppContext"]
    Registry["WorkerRegistry"]
    Config["Config"]
    Tokenizers["TokenizerRegistry"]
    Proxy["Proxy"]

    Ctx --> Registry
    Ctx --> Config
    Ctx --> Tokenizers
    Ctx --> Proxy
```

Sources: [sgl-router/src/server/app_context.rs:1-50](), [sgl-router/src/workers/worker.rs:1-40]()

---

## Core Runtime Components

- **HTTP/gRPC Proxy Layer**: Exposes standard endpoints (`/v1/chat/completions`, `/v1/messages`, `/generate`) using Axum and Tonic frameworks, translating incoming payloads into internal representations [sgl-router/src/server/routes/chat.rs:129-175](), [sgl-router/src/server/routes/messages.rs:37-60]().
- **Worker Management**: Tracks backend engine instances via `WorkerRegistry`, monitoring health, active requests, and reported loads [sgl-router/src/workers/manager.rs:1-40](), [sgl-router/src/workers/worker.rs:1-30]().
- **KV-Aware Routing**: Evaluates prefix matching and cache states to route requests to workers with matching prefix segments, minimizing prefill overhead [sgl-router/src/policies/selection.rs:1-30]().

Sources: [sgl-router/src/server/routes/chat.rs:129-175](), [sgl-router/src/workers/manager.rs:1-40](), [sgl-router/src/policies/selection.rs:1-30]()

---

## Child Pages and Detailed Topics

- **sgl-router: Slim KV-Aware Router** — For details on the slim Rust router crate, KV-event-driven cache-aware routing (`sgl-kv-indexer`), Kubernetes `EndpointSlice` discovery, static worker pools, and PD disaggregation support, see [sgl-router: Slim KV-Aware Router](#20.1).
- **Router gRPC Pipeline and Tool Parsing** — For details on the gRPC router pipeline, chat/messages route handlers, Rust tool-call parsing, and streaming response handling, see [Router gRPC Pipeline and Tool Parsing](#20.2).

Sources: [sgl-router/REFERENCE.md:1-20]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo farion1231/cc-switch · page 4 Local Proxy Service · fetched 2026-11-13 -->

# Local Proxy Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/measure-renderer.mjs](scripts/measure-renderer.mjs)
- [src-tauri/src/proxy/forwarder.rs](src-tauri/src/proxy/forwarder.rs)
- [src-tauri/src/proxy/handlers.rs](src-tauri/src/proxy/handlers.rs)
- [src-tauri/src/proxy/loopback_probe.rs](src-tauri/src/proxy/loopback_probe.rs)
- [src-tauri/src/proxy/mod.rs](src-tauri/src/proxy/mod.rs)
- [src-tauri/src/proxy/providers/codex_chat_history.rs](src-tauri/src/proxy/providers/codex_chat_history.rs)
- [src-tauri/src/proxy/providers/transform_codex_responses_xai_sanitize.rs](src-tauri/src/proxy/providers/transform_codex_responses_xai_sanitize.rs)
- [src-tauri/src/proxy/providers/transform_gemini.rs](src-tauri/src/proxy/providers/transform_gemini.rs)
- [src-tauri/src/proxy/usage/logger.rs](src-tauri/src/proxy/usage/logger.rs)
- [src/App.tsx](src/App.tsx)
- [tests/integration/App.test.tsx](tests/integration/App.test.tsx)

</details>



The Local Proxy Service is a high-performance HTTP proxy server written in Rust that runs on the loopback interface (`127.0.0.1`) [src-tauri/src/proxy/mod.rs:1-4](). It intercepts requests from AI CLI tools (such as Claude Code, Codex, and Gemini CLI) to enable advanced features including automatic failover, protocol format conversion, request modification, provider hot-switching, and usage telemetry logging [src-tauri/src/proxy/mod.rs:1-4](), [src-tauri/src/proxy/usage/logger.rs:75-101]().

**Related Child Pages:**
- [Proxy Architecture and Request Routing](#4.1) — Details on server initialization, loopback self-probes, browser/classifier guards, live config takeover, header casing preservation, routing logic, and cache injection.
- [Failover and Circuit Breaker](#4.2) — Documenting the failover queue system, circuit breaker pattern, provider health monitoring, error mapping, automatic switching, and the switch lock mechanism.
- [Request Processing Pipeline](#4.3) — Technical details on authentication processing, protocol format conversion (Anthropic ↔ OpenAI Chat/Responses ↔ Gemini Native), rectifiers, media sanitizing, compaction, and SSE streaming.

---

## Core Concepts and Takeover Mode

The proxy service operates in two distinct operational states to manage client traffic:

* **Normal Mode**: The local proxy server is inactive, and AI CLI tools communicate directly with their standard upstream endpoints using native configuration files [src-tauri/src/proxy/mod.rs:1-4]().
* **Takeover Mode**: The proxy rewrites live configuration files to route all tool traffic through the local proxy listener. Original configurations are backed up safely, and authentication fields are populated with a managed placeholder (`PROXY_MANAGED`) to prevent CLI tools from triggering interactive login prompts while routing credentials securely via backend store configurations [src-tauri/src/proxy/forwarder.rs:48-50]().

This architecture enables **hot-switching**: changing providers in the frontend updates the internal routing tables managed by `ProviderRouter` instantly without requiring restarts of the underlying CLI processes [src-tauri/src/proxy/mod.rs:29]().

Sources: [src-tauri/src/proxy/mod.rs:1-29](), [src-tauri/src/proxy/forwarder.rs:48-50]()

---

## Service Architecture

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserApp["AI CLI Tools"]
    end

    subgraph "CodeEntitySpace"
        Server["ProxyServer<br/>(src-tauri/src/proxy/server.rs)"]
        Handlers["handlers<br/>(src-tauri/src/proxy/handlers.rs)"]
        Forwarder["forwarder<br/>(src-tauri/src/proxy/forwarder.rs)"]
        Router["ProviderRouter<br/>(src-tauri/src/proxy/provider_router.rs)"]
        Probe["loopback_probe<br/>(src-tauri/src/proxy/loopback_probe.rs)"]
    end

    UserApp -->|"HTTP Request"| Server
    Server --> Handlers
    Handlers --> Forwarder
    Forwarder --> Router
    Probe -->|"x-cc-switch-loopback-probe"| Handlers
```

**Diagram: Local Proxy Component Bridge**

The `ProxyServer` module initializes the networking layer, while `handlers` processes incoming HTTP methods such as health checks and model listings [src-tauri/src/proxy/handlers.rs:63-135](). The `forwarder` module inspects requests, manages session fingerprints, and dispatches them through `ProviderRouter` [src-tauri/src/proxy/forwarder.rs:1-38](). Additionally, `loopback_probe` verifies that local traffic is not improperly intercepted by system-level proxies [src-tauri/src/proxy/loopback_probe.rs:11-29]().

Sources: [src-tauri/src/proxy/handlers.rs:63-135](), [src-tauri/src/proxy/forwarder.rs:1-38](), [src-tauri/src/proxy/loopback_probe.rs:11-29]()

---

## Proxy Architecture and Request Routing

The proxy server initializes by binding to a local port, configuring Axum routing tables, and setting up Hyper clients with header-case preservation [src-tauri/src/proxy/mod.rs:21-32](). It incorporates specialized guards (`browser_guard`, `classifier_guard`, `upstream_guard`) to validate traffic characteristics and ensure robust loopback reachability via `loopback_probe` [src-tauri/src/proxy/loopback_probe.rs:11-29]().

For complete details on server initialization, live config takeover, backup and restore mechanisms, routing logic, body filtering, and cache injection, see [Proxy Architecture and Request Routing](#4.1).

Sources: [src-tauri/src/proxy/mod.rs:21-32](), [src-tauri/src/proxy/loopback_probe.rs:11-29]()

---

## Failover and Circuit Breaker

To maintain high availability against unstable or rate-limited AI endpoints, the proxy integrates a circuit breaker and failover queue mechanism [src-tauri/src/proxy/mod.rs:8-15](). When error thresholds or timeouts are exceeded, the circuit trips and `ProviderRouter` automatically promotes the next eligible upstream provider [src-tauri/src/proxy/mod.rs:8-15](), [src-tauri/src/proxy/mod.rs:29]().

For details on the failover queue, circuit breaker states, provider health monitoring, error classification, Codex quota protection, and the switch lock mechanism, see [Failover and Circuit Breaker](#4.2).

Sources: [src-tauri/src/proxy/mod.rs:8-15](), [src-tauri/src/proxy/mod.rs:29]()

---

## Request Processing Pipeline

The request pipeline acts as a bidirectional translation layer between different client and upstream schemas [src-tauri/src/proxy/mod.rs:11-38](). It supports multi-format conversion (Anthropic, OpenAI Chat/Responses, and Gemini Native APIs), media sanitization, thinking budget optimization, context compaction, and SSE stream logging via `UsageLogger` [src-tauri/src/proxy/mod.rs:11-38](), [src-tauri/src/proxy/usage/logger.rs:75-101]().

For details on authentication processing, format transformers, rectifiers, and streaming semantics, see [Request Processing Pipeline](#4.3).

Sources: [src-tauri/src/proxy/mod.rs:11-38](), [src-tauri/src/proxy/usage/logger.rs:75-101]()

---

## Configuration and State Integration

```mermaid
classDiagram
    class ProxyState {
        +Arc~Database~ db
        +Arc~RwLock~ProxyConfig~~ config
        +Arc~ProviderRouter~ provider_router
        +Arc~FailoverSwitchManager~ failover_manager
    }
    class RequestLog {
        +String request_id
        +String provider_id
        +String model
        +TokenUsage usage
        +u16 status_code
    }
    class CircuitBreaker {
        +CircuitState state
        +u32 failure_count
    }
    ProxyState --> CircuitBreaker : "Monitors health"
    ProxyState --> RequestLog : "Records usage"
```

**Diagram: Proxy State and Observability Entities**

`ProxyState` acts as the central shared state container for the proxy backend, holding references to the database, configuration parameters, routing tables, and failover managers [src-tauri/src/proxy/mod.rs:1-64](). It coordinates request execution and passes telemetry data to components like `UsageLogger` for persistent tracking [src-tauri/src/proxy/usage/logger.rs:104-111]().

Sources: [src-tauri/src/proxy/mod.rs:1-64](), [src-tauri/src/proxy/usage/logger.rs:104-111]()

---


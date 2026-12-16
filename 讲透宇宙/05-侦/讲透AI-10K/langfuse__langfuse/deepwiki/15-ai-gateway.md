<!-- source: DeepWiki mcp.deepwiki.com · repo langfuse/langfuse · page 15 AI Gateway · fetched 2026-11-19 -->

# AI Gateway

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai-gateway/Cargo.lock](ai-gateway/Cargo.lock)
- [ai-gateway/Cargo.toml](ai-gateway/Cargo.toml)
- [ai-gateway/README.md](ai-gateway/README.md)
- [ai-gateway/src/capture/anthropic_messages.rs](ai-gateway/src/capture/anthropic_messages.rs)
- [ai-gateway/src/capture/anthropic_messages/tests.rs](ai-gateway/src/capture/anthropic_messages/tests.rs)
- [ai-gateway/src/capture/facts.rs](ai-gateway/src/capture/facts.rs)
- [ai-gateway/src/capture/mod.rs](ai-gateway/src/capture/mod.rs)
- [ai-gateway/src/capture/openai_responses.rs](ai-gateway/src/capture/openai_responses.rs)
- [ai-gateway/src/capture/openai_responses/tests.rs](ai-gateway/src/capture/openai_responses/tests.rs)
- [ai-gateway/src/config.rs](ai-gateway/src/config.rs)
- [ai-gateway/src/http.rs](ai-gateway/src/http.rs)
- [ai-gateway/src/http/tests.rs](ai-gateway/src/http/tests.rs)
- [ai-gateway/src/inference.rs](ai-gateway/src/inference.rs)
- [ai-gateway/src/main.rs](ai-gateway/src/main.rs)
- [ai-gateway/src/observability/http/tests.rs](ai-gateway/src/observability/http/tests.rs)
- [ai-gateway/src/providers/mod.rs](ai-gateway/src/providers/mod.rs)
- [ai-gateway/src/providers/tests.rs](ai-gateway/src/providers/tests.rs)
- [ai-gateway/src/resolution/mod.rs](ai-gateway/src/resolution/mod.rs)
- [ai-gateway/src/telemetry/context.rs](ai-gateway/src/telemetry/context.rs)
- [ai-gateway/src/telemetry/context/tests.rs](ai-gateway/src/telemetry/context/tests.rs)
- [ai-gateway/src/telemetry/mapping.rs](ai-gateway/src/telemetry/mapping.rs)
- [ai-gateway/src/telemetry/mod.rs](ai-gateway/src/telemetry/mod.rs)
- [ai-gateway/src/telemetry/otlp.rs](ai-gateway/src/telemetry/otlp.rs)
- [ai-gateway/src/telemetry/tests.rs](ai-gateway/src/telemetry/tests.rs)
- [ai-gateway/src/telemetry/worker.rs](ai-gateway/src/telemetry/worker.rs)
- [ai-gateway/src/test_support.rs](ai-gateway/src/test_support.rs)
- [ai-gateway/src/transport/mod.rs](ai-gateway/src/transport/mod.rs)
- [ai-gateway/tests/startup.rs](ai-gateway/tests/startup.rs)

</details>



## Purpose and Scope

The AI Gateway combines a standalone Rust proxy service with a Langfuse-side control plane. The Rust service accepts provider-native API requests, asks Web to resolve the caller’s gateway key to a trusted provider connection, and relays requests to the provider. It also captures finalized generation facts for ingestion into Langfuse. This page gives the subsystem overview; implementation details are covered in [Gateway Service (Rust)](#15.1) and [Gateway Control Plane](#15.2). [ai-gateway/README.md:3-17]()

Sources: [ai-gateway/README.md:3-17]()

---

## Subsystem Architecture Overview

The subsystem separates request execution from configuration and credential resolution. The Rust service handles client traffic and provider relaying; Langfuse Web resolves the gateway key and connection for the requested API format. For service startup, resolution details, and Web-side control-plane behavior, see [Gateway Service (Rust)](#15.1) and [Gateway Control Plane](#15.2). [ai-gateway/README.md:10-17]()

### AI Gateway Request and Control-Plane Flow

```mermaid
flowchart LR
    Client["Client application"] -->|"Provider-native request"| Gateway["ai-gateway Rust service"]
    Gateway -->|"Resolve gateway key and provider connection"| Web["Langfuse Web control plane"]
    Gateway -->|"Relay request and response"| Provider["OpenAI or Anthropic provider"]
    Gateway -->|"Upload finalized generations through OTLP"| Web
```

Sources: [ai-gateway/README.md:3-17]()

### Natural Language to Code Entity Map: Request Handling

A client request is initialized in `ai_gateway::main` and managed via `InferenceService`. Inference requests are prepared and routed through the resolution and provider transport layers. [ai-gateway/src/main.rs:18-74](), [ai-gateway/src/inference.rs:22-150]()

```mermaid
flowchart LR
    Main["ai_gateway::main"] -- "Initialize gateway config" --> Config["ai_gateway::config::GatewayConfig"]
    Config -- "Build InferenceService" --> Inference["ai_gateway::inference::InferenceService"]
    Inference -- "Use ControlPlaneClient" --> ControlClient["ai_gateway::resolution::ControlPlaneClient"]
    ControlClient -- "Resolve credentials" --> Web["Langfuse Web control plane"]
```

Sources: [ai-gateway/src/main.rs:18-74](), [ai-gateway/src/inference.rs:22-150]()

### Natural Language to Code Entity Map: Generation Ingestion

Finalized execution facts are mapped to generation spans via `mapping::span` and queued into the `Telemetry` pipeline for batch upload to Langfuse via OTLP. [ai-gateway/src/telemetry/mapping.rs:13-30](), [ai-gateway/src/telemetry/mod.rs:197-211]()

```mermaid
flowchart LR
    Facts["ai_gateway::capture::InferenceFacts"] -->|"Map generation attributes"| Mapping["ai_gateway::telemetry::mapping::span"]
    Mapping -->|"Record execution facts"| Telemetry["ai_gateway::telemetry::Telemetry"]
    Telemetry -->|"Batch and upload via OTLP"| Uploader["ai_gateway::telemetry::otlp::Uploader"]
```

Sources: [ai-gateway/src/telemetry/mapping.rs:13-30](), [ai-gateway/src/telemetry/mod.rs:197-211]()

---

## Gateway Service (Rust)

The `ai-gateway` crate exposes OpenAI-compatible routes for Responses, compact Responses, Chat Completions, and model catalogs, alongside Anthropic routes for Messages, token counting, and model catalogs. The service relays native provider JSON or SSE without rewriting provider bytes, with a bounded capture layer for generation facts. Model listings and token counting are not ingested as generations. [ai-gateway/README.md:5-8](), [ai-gateway/README.md:10-17]()

Finalized generations are uploaded to Langfuse through OTLP, batched per project. The capture code selects protocol-specific adapters, while telemetry mapping turns finalized facts into generation span attributes. For startup, configuration, provider transport, resolution, capture, telemetry, tests, and packaging, see [Gateway Service (Rust)](#15.1). [ai-gateway/src/capture/mod.rs:40-95](), [ai-gateway/src/telemetry/mapping.rs:13-30](), [ai-gateway/README.md:14-17]()

| Area | Responsibility |
|---|---|
| Provider-native routes | Accept supported OpenAI and Anthropic API formats. [ai-gateway/README.md:5-8]() |
| Resolution | Web resolves the gateway key to a trusted provider connection for the requested API format. [ai-gateway/README.md:10-12]() |
| Relay and capture | Forward provider traffic and capture bounded request/response facts. [ai-gateway/README.md:10-16]() |
| Generation ingestion | Upload finalized generations through OTLP, batched per project. [ai-gateway/README.md:14-17]() |

Sources: [ai-gateway/README.md:5-8](), [ai-gateway/README.md:10-17](), [ai-gateway/src/capture/mod.rs:40-95](), [ai-gateway/src/telemetry/mapping.rs:13-30]()

---

## Gateway Control Plane

Langfuse Web provides the resolution side of the gateway: it resolves a gateway key to a trusted provider connection appropriate for the API format. The gateway also uses the configured Web URL for model catalogs and trace uploads. [ai-gateway/README.md:10-17]()

The control-plane feature covers gateway key issuance and verification, provider connections, model discovery, resolution, internal routes, and settings UI. Those Web-side responsibilities are documented in [Gateway Control Plane](#15.2); this parent page focuses on how they connect to the Rust service. [ai-gateway/README.md:10-17]()

Sources: [ai-gateway/README.md:10-17]()

---


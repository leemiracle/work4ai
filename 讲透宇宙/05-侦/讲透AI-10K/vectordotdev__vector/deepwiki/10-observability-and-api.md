<!-- source: DeepWiki mcp.deepwiki.com · repo vectordotdev/vector · page 10 Observability and API · fetched 2026-11-19 -->

# Observability and API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/vector-api-client/build.rs](lib/vector-api-client/build.rs)
- [lib/vector-api-client/src/client.rs](lib/vector-api-client/src/client.rs)
- [lib/vector-api-client/src/error.rs](lib/vector-api-client/src/error.rs)
- [lib/vector-api-client/src/lib.rs](lib/vector-api-client/src/lib.rs)
- [lib/vector-tap/src/controller.rs](lib/vector-tap/src/controller.rs)
- [lib/vector-top/Cargo.toml](lib/vector-top/Cargo.toml)
- [lib/vector-top/src/dashboard.rs](lib/vector-top/src/dashboard.rs)
- [lib/vector-top/src/events.rs](lib/vector-top/src/events.rs)
- [lib/vector-top/src/input.rs](lib/vector-top/src/input.rs)
- [lib/vector-top/src/lib.rs](lib/vector-top/src/lib.rs)
- [lib/vector-top/src/metrics.rs](lib/vector-top/src/metrics.rs)
- [lib/vector-top/src/state.rs](lib/vector-top/src/state.rs)
- [proto/vector/observability.proto](proto/vector/observability.proto)
- [src/api/grpc/service.rs](src/api/grpc/service.rs)
- [src/api/grpc_server.rs](src/api/grpc_server.rs)
- [src/api/mod.rs](src/api/mod.rs)
- [tests/vector_api/health.rs](tests/vector_api/health.rs)

</details>



Vector’s observability and API features expose runtime information and live events to monitoring tools. This page gives a high-level map of the gRPC API, the `tap` and `top` tools, allocation tracing, and the documentation system; detailed coverage is in the child pages. [src/api/grpc_server.rs:29-42](), [proto/vector/observability.proto:7-42]()

**Sources:** [src/api/grpc_server.rs:29-42](), [proto/vector/observability.proto:7-42]()

## Self-Observability Architecture

The observability API provides queries about a Vector instance and its configured components, along with streams for metrics, uptime, allocation data, and tapped events. Its server also exposes health checks and reflection. [proto/vector/observability.proto:7-42](), [src/api/grpc_server.rs:75-110]()

On Unix systems, `vector top` can display per-component allocated bytes when allocation tracing is available. The dashboard’s allocation-tracing column is conditional, and its state model tracks whether allocation data has been received. [lib/vector-top/src/dashboard.rs:36-39](), [lib/vector-top/src/dashboard.rs:151-173](), [lib/vector-top/src/state.rs:133-139]()

**Sources:** [proto/vector/observability.proto:7-42](), [src/api/grpc_server.rs:75-110](), [lib/vector-top/src/dashboard.rs:36-39](), [lib/vector-top/src/state.rs:133-139]()

### API and Runtime Inspection Flow

```mermaid
graph LR
    subgraph "VectorRuntime"
        ["WatchRx"] --> ["ObservabilityService"]
        ["ObservabilityService"] --> ["ObservabilityServer"]
        ["GrpcServer"] --> ["ObservabilityServer"]
    end
    subgraph "APIContract"
        ["ObservabilityServiceProto"] --> ["GetComponents"]
        ["ObservabilityServiceProto"] --> ["StreamComponentMetrics"]
        ["ObservabilityServiceProto"] --> ["StreamOutputEvents"]
        ["ObservabilityServiceProto"] --> ["GetCapabilities"]
    end
    ["ObservabilityServer"] --> ["ObservabilityServiceProto"]
    ["vector_api_client::Client"] --> ["ObservabilityServiceProto"]
    ["vector top"] --> ["vector_api_client::Client"]
```

**Sources:** [src/api/grpc_server.rs:20-23](), [src/api/grpc_server.rs:75-110](), [proto/vector/observability.proto:7-42](), [lib/vector-api-client/src/client.rs:15-38](), [lib/vector-top/src/metrics.rs:10-20]()

## Vector API and CLI Tools

`GrpcServer` starts the observability service on the configured API address. The service includes standard gRPC health reporting and reflection; the server also merges an HTTP `/health` route onto the same listener. [src/api/grpc_server.rs:29-42](), [src/api/grpc_server.rs:75-110](), [src/api/grpc_server.rs:158-168]()

The `vector-api-client` crate provides the Rust `Client` used to connect to the API and query instance metadata, components, and capabilities. The `vector top` dashboard consumes API data to present component metrics, while the tap subsystem captures matching log, metric, and trace events for inspection. For details, see [Vector API and Tap/Top](#10.1). [lib/vector-api-client/src/client.rs:29-38](), [lib/vector-top/src/metrics.rs:10-20](), [lib/vector-tap/src/controller.rs:105-113]()

**Sources:** [src/api/grpc_server.rs:29-42](), [src/api/grpc_server.rs:75-110](), [src/api/grpc_server.rs:158-168](), [lib/vector-api-client/src/client.rs:29-38](), [lib/vector-top/src/metrics.rs:10-20](), [lib/vector-tap/src/controller.rs:105-113]()

### Runtime Metrics and the `top` Dashboard

The API defines component queries and metric streams, including received and sent event and byte totals, throughput, errors, and allocation data. The `vector top` metrics task polls component information and processes streamed metrics into dashboard state; the dashboard renders component rows and conditionally includes a memory column on Unix. [proto/vector/observability.proto:83-119](), [proto/vector/observability.proto:121-190](), [lib/vector-top/src/metrics.rs:40-96](), [lib/vector-top/src/state.rs:39-62](), [lib/vector-top/src/dashboard.rs:151-187]()

**Sources:** [proto/vector/observability.proto:83-119](), [proto/vector/observability.proto:121-190](), [lib/vector-top/src/metrics.rs:40-96](), [lib/vector-top/src/state.rs:39-62](), [lib/vector-top/src/dashboard.rs:151-187]()

### `top` Metrics Path

```mermaid
graph LR
    ["ObservabilityService"] --> ["vector_api_client::Client"]
    ["vector_api_client::Client"] --> ["poll_components"]
    ["vector_api_client::Client"] --> ["received_bytes_totals"]
    ["vector_api_client::Client"] --> ["allocated_bytes"]
    ["poll_components"] --> ["state::EventType"]
    ["received_bytes_totals"] --> ["state::EventType"]
    ["allocated_bytes"] --> ["state::EventType"]
    ["state::EventType"] --> ["ComponentRow"]
    ["ComponentRow"] --> ["dashboard::Widgets"]
```

**Sources:** [lib/vector-top/src/metrics.rs:40-46](), [lib/vector-top/src/metrics.rs:143-169](), [lib/vector-top/src/metrics.rs:177-204](), [lib/vector-top/src/state.rs:39-62](), [lib/vector-top/src/dashboard.rs:189-213]()

## Website and Documentation System

The website and documentation system is a separate part of Vector’s broader observability and API documentation story. Its Hugo website, CUE schemas, search, VRL documentation builder, and generated component documentation are covered in [Website and Documentation System](#10.2). **Sources:** No documentation-system implementation files were included in the supplied file contents.

## Internal Libraries

The `vector-api-client` crate contains the Rust gRPC client, and `vector-top` contains dashboard state, metric polling, and terminal rendering. The tap controller lives in `vector-tap` and defines payloads for tapped logs, metrics, traces, and notifications. [lib/vector-api-client/src/lib.rs:29-33](), [lib/vector-top/Cargo.toml:1-24](), [lib/vector-top/src/state.rs:39-62](), [lib/vector-tap/src/controller.rs:105-113]()

**Sources:** [lib/vector-api-client/src/lib.rs:29-33](), [lib/vector-top/Cargo.toml:1-24](), [lib/vector-top/src/state.rs:39-62](), [lib/vector-tap/src/controller.rs:105-113]()

---


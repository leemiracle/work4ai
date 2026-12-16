<!-- source: DeepWiki mcp.deepwiki.com · repo chroma-core/chroma · page 12 Observability and Telemetry · fetched 2026-11-19 -->

# Observability and Telemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chromadb/telemetry/opentelemetry/__init__.py](chromadb/telemetry/opentelemetry/__init__.py)
- [chromadb/telemetry/opentelemetry/fastapi.py](chromadb/telemetry/opentelemetry/fastapi.py)
- [rust/log/Cargo.toml](rust/log/Cargo.toml)
- [rust/log/src/lib.rs](rust/log/src/lib.rs)
- [rust/sysdb/Cargo.toml](rust/sysdb/Cargo.toml)
- [rust/tracing/Cargo.toml](rust/tracing/Cargo.toml)
- [rust/tracing/src/init_tracer.rs](rust/tracing/src/init_tracer.rs)
- [rust/tracing/src/lib.rs](rust/tracing/src/lib.rs)

</details>



Chroma utilizes a distributed observability stack to provide visibility into system performance, resource utilization, and request lifecycles across its polyglot architecture (Rust, Python, and Go). The system is built on two primary pillars: **OpenTelemetry** for distributed tracing and infrastructure metrics, and a custom **Metering** system for granular usage tracking and billing.

### Architecture Overview

The observability infrastructure is integrated into the core request paths of all services. Tracing headers are propagated across process boundaries via gRPC metadata and HTTP headers, allowing for end-to-end request reconstruction.

#### Observability Component Mapping
The following diagram bridges the conceptual observability roles to the specific code entities responsible for them:

```mermaid
graph TD
    subgraph "Python (FastAPI / Client)"
        A["otel_init()"] --> B["OpenTelemetryClient"]
        B --> C["trace_method decorator"]
        D["instrument_fastapi()"] --> E["chromadb.telemetry.opentelemetry"]
    end

    subgraph "Rust (Services)"
        F["init_otel_layer()"] --> G["chroma-tracing crate"]
        H["initialize_metering!"] --> I["chroma-metering crate"]
        G --> J["TokioMetricsInstruments"]
    end

    subgraph "Go (Coordinator)"
        K["InitTracing()"] --> L["ServerGrpcInterceptor"]
        L --> M["go/shared/otel"]
    end

    E -- "Propagation" --> G
    G -- "Propagation" --> M
```
**Sources:** [chromadb/telemetry/opentelemetry/__init__.py:47-60](), [rust/tracing/src/init_tracer.rs:130-140](), [chromadb/telemetry/opentelemetry/fastapi.py:6-10](), [rust/tracing/src/init_tracer.rs:27-39]()

---

### OpenTelemetry Integration

Chroma supports OpenTelemetry (OTel) for distributed tracing and metrics. The implementation is unified across Rust, Python, and Go components, typically exporting to an OTLP-compliant collector.

- **Rust Services:** Use the `chroma-tracing` crate, which configures `tracing-subscriber` with OTLP exporters [rust/tracing/Cargo.toml:2-22](). It includes specialized instrumentation for `tokio` runtime metrics such as `active_tasks_gauge`, `worker_busy_duration_gauge`, and queue depths [rust/tracing/src/init_tracer.rs:27-39](). It also integrates `fastrace` for high-performance span reporting [rust/tracing/src/init_tracer.rs:160-173]().
- **Python Components:** Utilize the `chromadb.telemetry.opentelemetry` module. It provides a `trace_method` decorator for manual instrumentation and supports different granularity levels (`NONE`, `OPERATION`, `OPERATION_AND_SEGMENT`, `ALL`) to control span volume [chromadb/telemetry/opentelemetry/__init__.py:19-44](). FastAPI applications are instrumented via `instrument_fastapi` [chromadb/telemetry/opentelemetry/fastapi.py:6-10]().
- **Go Services:** The coordinator and related Go utilities use `go/shared/otel` to initialize providers and intercept gRPC calls.

**Service Filtering:** In Rust, the `init_global_filter_layer` function defines a default set of filters for internal crates (e.g., `chroma_blockstore`, `chroma_segment`, `chroma_sysdb`) to ensure relevant logs and spans are captured at appropriate levels [rust/tracing/src/init_tracer.rs:69-128]().

For implementation details on OTLP setup and exporters, see **[OpenTelemetry Integration](#12.1)**.

**Sources:** [rust/tracing/src/init_tracer.rs:130-199](), [chromadb/telemetry/opentelemetry/__init__.py:106-161](), [rust/tracing/src/init_tracer.rs:75-106]()

---

### Metering and Usage Tracking

While OpenTelemetry focuses on system health, the **Metering** system (implemented in the `chroma-metering` crate) is designed for high-fidelity usage tracking. This system captures events relevant to billing, quotas, and product analytics.

The metering system defines specific **Capabilities** (traits) and **Contexts** (structs) to track different types of resource consumption:
- **Read/Write Actions:** Tracks operations like `Query`, `Get`, `Add`, and `Update`.
- **Data Volume:** Measures metrics such as log sizes and bytes returned to the user.
- **Query Complexity:** Captures full-text search query lengths and metadata predicate counts.

#### Data Flow for Telemetry & Metering
```mermaid
sequenceDiagram
    participant C as Client (Python/JS)
    participant F as FrontendServer (Rust)
    participant S as SysDB / Log (Go/Rust)
    
    C->>F: Request (Injects trace context)
    Note over F: StartRequest context initialized
    F->>S: gRPC Call (Propagates Context via grpc_client_trace_layer)
    S-->>F: Response + Metrics
    Note over F: FinishRequest context recorded
    F->>F: Emit MeterEvent (chroma-metering)
    F-->>C: Response
```
**Sources:** [rust/tracing/src/lib.rs:1-17](), [rust/tracing/src/init_tracer.rs:130-199](), [rust/sysdb/Cargo.toml:33-33](), [rust/log/Cargo.toml:23-23]()

For details on `MeterEvent` types, the `initialize_metering` macro, and how usage data is aggregated for multi-dimensional admission control (mdac), see **[Metering and Usage Tracking](#12.2)**.

**Sources:** [rust/tracing/src/init_tracer.rs:1-199](), [chromadb/telemetry/opentelemetry/__init__.py:47-59]()

---


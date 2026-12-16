<!-- source: DeepWiki mcp.deepwiki.com · repo tensorzero/tensorzero · page 9 Observability and Monitoring · fetched 2026-11-19 -->

# Observability and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tensorzero-core/src/cache.rs](crates/tensorzero-core/src/cache.rs)
- [crates/tensorzero-core/src/embeddings.rs](crates/tensorzero-core/src/embeddings.rs)
- [crates/tensorzero-core/src/model.rs](crates/tensorzero-core/src/model.rs)
- [crates/tensorzero-core/src/observability/genai_conventions.rs](crates/tensorzero-core/src/observability/genai_conventions.rs)
- [crates/tensorzero-core/src/observability/mod.rs](crates/tensorzero-core/src/observability/mod.rs)
- [crates/tensorzero-core/src/observability/openinference_conventions.rs](crates/tensorzero-core/src/observability/openinference_conventions.rs)
- [crates/tensorzero-core/src/providers/dummy.rs](crates/tensorzero-core/src/providers/dummy.rs)
- [crates/tensorzero-core/src/variant/best_of_n_sampling.rs](crates/tensorzero-core/src/variant/best_of_n_sampling.rs)
- [crates/tensorzero-core/src/variant/chat_completion/mod.rs](crates/tensorzero-core/src/variant/chat_completion/mod.rs)
- [crates/tensorzero-core/src/variant/dicl.rs](crates/tensorzero-core/src/variant/dicl.rs)
- [crates/tensorzero-core/src/variant/mixture_of_n.rs](crates/tensorzero-core/src/variant/mixture_of_n.rs)
- [crates/tensorzero-core/src/variant/mod.rs](crates/tensorzero-core/src/variant/mod.rs)
- [crates/tensorzero-core/tests/e2e/db/cache_queries.rs](crates/tensorzero-core/tests/e2e/db/cache_queries.rs)
- [crates/tensorzero-core/tests/e2e/otel.rs](crates/tensorzero-core/tests/e2e/otel.rs)
- [docs/operations/centralize-auth-rate-limits-and-more.mdx](docs/operations/centralize-auth-rate-limits-and-more.mdx)
- [docs/operations/enforce-custom-rate-limits.mdx](docs/operations/enforce-custom-rate-limits.mdx)
- [docs/operations/export-opentelemetry-traces.mdx](docs/operations/export-opentelemetry-traces.mdx)
- [docs/operations/set-up-auth-for-tensorzero.mdx](docs/operations/set-up-auth-for-tensorzero.mdx)
- [examples/docs/guides/operations/centralize-auth-rate-limits-and-more/auth/inference.sh](examples/docs/guides/operations/centralize-auth-rate-limits-and-more/auth/inference.sh)
- [examples/docs/guides/operations/centralize-auth-rate-limits-and-more/dynamic-credentials/inference.sh](examples/docs/guides/operations/centralize-auth-rate-limits-and-more/dynamic-credentials/inference.sh)
- [examples/docs/guides/operations/centralize-auth-rate-limits-and-more/simple/inference.sh](examples/docs/guides/operations/centralize-auth-rate-limits-and-more/simple/inference.sh)
- [examples/docs/guides/operations/organize-your-configuration/README.md](examples/docs/guides/operations/organize-your-configuration/README.md)
- [examples/docs/guides/operations/track-usage-and-cost/openai_sdk.py](examples/docs/guides/operations/track-usage-and-cost/openai_sdk.py)
- [examples/guides/opentelemetry-otlp/README.md](examples/guides/opentelemetry-otlp/README.md)
- [examples/guides/opentelemetry-otlp/config/tensorzero.toml](examples/guides/opentelemetry-otlp/config/tensorzero.toml)
- [examples/guides/opentelemetry-otlp/docker-compose.yml](examples/guides/opentelemetry-otlp/docker-compose.yml)
- [examples/guides/opentelemetry-otlp/jaeger-config.yaml](examples/guides/opentelemetry-otlp/jaeger-config.yaml)

</details>



## Purpose and Scope

This document describes TensorZero's observability and monitoring infrastructure, which provides visibility into system behavior, performance, and usage. The system includes distributed tracing via OpenTelemetry, Prometheus metrics, structured logging, data persistence with batch writes, and pseudonymous usage analytics.

For details on the distributed tracing implementation, see [Distributed Tracing](#9.1). For details on metric types and configuration, see [Metrics and Prometheus](#9.2). For details on logging and overhead tracking, see [Request Logging and Overhead Tracking](#9.3).

## Observability Architecture Overview

```mermaid
graph TB
    subgraph "Request Processing"
        GatewayRequest["Gateway Request<br/>/inference, /feedback"]
        InFlightTracker["InFlightRequestsData<br/>Per-route counters"]
        OtelSpan["OpenTelemetry Span<br/>Trace context"]
    end
    
    subgraph "Logging Layer"
        StructuredLogs["Structured Logs<br/>tracing framework"]
        LogFormat["Log Format<br/>JSON or Text"]
        DebugMode["Debug Mode<br/>gateway.debug config"]
    end
    
    subgraph "Metrics Collection"
        PrometheusMetrics["Prometheus Metrics<br/>/metrics endpoint"]
        MetricsConfig["gateway.metrics config<br/>MetricsConfig struct"]
        UsageTracking["Usage Tracking<br/>Tokens, costs, counts"]
    end
    
    subgraph "Distributed Tracing"
        OtlpExporter["OTLP Exporter<br/>gRPC via Tonic"]
        TraceConfig["OtlpTracesConfig<br/>Endpoint & headers"]
        SpanLifecycle["Span Lifecycle<br/>Creation → Export → Shutdown"]
    end
    
    subgraph "Data Persistence"
        BatchWriter["Batch Writer<br/>ClickHouse/Postgres"]
        AsyncWrites["Async Writes<br/>gateway.observability.async_writes"]
        BatchConfig["BatchWritesConfig<br/>flush_interval_ms, max_rows"]
        SnapshotHash["Snapshot Hash<br/>Config versioning"]
    end
    
    subgraph "Usage Analytics"
        HowdyService["Howdy Service<br/>howdy_loop in howdy.rs"]
        DeploymentID["Deployment ID<br/>64-char hex hash"]
        UsageReport["HowdyReportBody<br/>Every 6 hours"]
    end
    
    GatewayRequest --> InFlightTracker
    GatewayRequest --> OtelSpan
    GatewayRequest --> StructuredLogs
    
    OtelSpan --> OtlpExporter
    TraceConfig --> OtlpExporter
    OtlpExporter --> SpanLifecycle
    
    StructuredLogs --> LogFormat
    DebugMode --> StructuredLogs
    
    GatewayRequest --> PrometheusMetrics
    MetricsConfig --> PrometheusMetrics
    UsageTracking --> PrometheusMetrics
    
    GatewayRequest --> BatchWriter
    BatchConfig --> BatchWriter
    AsyncWrites --> BatchWriter
    BatchWriter --> SnapshotHash
    
    UsageTracking --> HowdyService
    DeploymentID --> HowdyService
    HowdyService --> UsageReport
```

**Sources:** [crates/tensorzero-core/src/observability/mod.rs:8-15](), [crates/tensorzero-core/src/howdy.rs:74-128](), [crates/tensorzero-core/src/config/gateway.rs:59-63]()

## Configuration-Driven Observability

TensorZero's observability features are configured through the `tensorzero.toml` file under the `[gateway]` section. The system supports multiple backends and can be enabled/disabled without code changes.

### Observability Configuration Structure

| Configuration Section | Purpose | Key Options |
|----------------------|---------|-------------|
| `gateway.observability.enabled` | Enable/disable observability data collection | `true`, `false`, or unset (auto-detect) |
| `gateway.observability.backend` | Primary datastore for observability | `"clickhouse"`, `"postgres"`, or unset (auto-detect) |
| `gateway.observability.batch_writes` | Batch write configuration | `enabled`, `flush_interval_ms`, `max_rows` |
| `gateway.observability.async_writes` | Asynchronous write behavior | `true` or `false` |
| `gateway.export.otlp.traces` | OpenTelemetry trace export | `enabled`, `extra_headers` |
| `gateway.metrics` | Prometheus metrics endpoint | `tensorzero_inference_latency_overhead_seconds_buckets` |
| `gateway.debug` | Debug logging mode | `true` or `false` |
| `gateway.disable_pseudonymous_usage_analytics` | Howdy analytics | `true` or `false` |

**Sources:** [crates/tensorzero-core/src/config/gateway.rs:163-183](), [crates/tensorzero-core/src/config/gateway.rs:59-63](), [crates/tensorzero-core/src/howdy.rs:64-69]()

## Distributed Tracing with OpenTelemetry

TensorZero integrates OpenTelemetry Protocol (OTLP) for distributed tracing, enabling end-to-end request visibility across the inference pipeline.

### OTLP Initialization Flow

The `setup_observability` function registers a global `tracing` subscriber. If OTLP is enabled in the configuration, an OpenTelemetry layer is attached to export spans to an external collector.

**Key Implementation Details:**
- **Endpoint Support:** TensorZero currently only supports gRPC endpoints for OTLP trace export via `tonic` [docs/operations/export-opentelemetry-traces.mdx:49-52]().
- **Delayed Configuration:** Because `tracing` must be set up before config parsing to capture startup logs, TensorZero uses an `ObservabilityHandle` to apply OTLP settings after the config is loaded [crates/tensorzero-core/src/observability/mod.rs:11-14]().
- **Custom Headers:** Users can attach custom HTTP headers to OTLP export requests using the `extra_headers` configuration or per-request via `tensorzero-otlp-traces-extra-header-` [crates/tensorzero-core/src/observability/mod.rs:17-22]().

For details, see [Distributed Tracing](#9.1).

**Sources:** [crates/tensorzero-core/src/observability/mod.rs:8-16](), [docs/operations/export-opentelemetry-traces.mdx:94-108]()

## Metrics and Prometheus

TensorZero exposes Prometheus-compatible metrics via a dedicated HTTP endpoint. This includes counters for requests, inferences, and token usage, as well as histograms for overhead tracking.

### Metrics and Internal Tracking

```mermaid
graph TD
    subgraph "Internal Metrics [internal_metrics.rs]"
        T0_INF_TOTAL["TENSORZERO_INFERENCES_TOTAL"]
        T0_IN_TOKENS["TENSORZERO_INPUT_TOKENS_TOTAL"]
        T0_OUT_TOKENS["TENSORZERO_OUTPUT_TOKENS_TOTAL"]
    end
    
    subgraph "Prometheus Export"
        PROM_REQ["tensorzero_requests_total"]
        PROM_LAT["tensorzero_inference_latency_overhead_seconds"]
    end
    
    Inference["/inference endpoint"] -->|Increment| T0_INF_TOTAL
    Inference -->|Record| PROM_REQ
    Inference -->|Measure| PROM_LAT
```

**Sources:** [crates/tensorzero-core/src/endpoints/embeddings.rs:104-118](), [crates/tensorzero-core/src/config/gateway.rs:52-63](), [crates/tensorzero-core/tests/e2e/prometheus.rs:14-20]()

### Overhead Tracking

TensorZero measures its own internal processing time (overhead) separately from model latency. This is exposed via the `tensorzero_inference_latency_overhead_seconds` histogram, which has configurable buckets [crates/tensorzero-core/src/config/gateway.rs:52-63]().

For details, see [Metrics and Prometheus](#9.2).

## Request Logging and Data Persistence

TensorZero uses the `tracing` framework for structured logging and persists observability data to ClickHouse or Postgres with configurable batch writing.

### Batch Write Architecture

The system uses `BatchSender` to buffer inference and feedback records. Flushing is triggered by a `flush_interval_ms` timer, a `max_rows` threshold, or during gateway shutdown [crates/tensorzero-core/src/config/gateway.rs:16-23]().

### Snapshot Hash Tracking

To ensure that inference results can be correlated with the exact configuration active at the time, TensorZero computes a deterministic `SnapshotHash` for every config version. This hash is stored in the `ConfigSnapshot` table along with the raw TOML and templates [crates/tensorzero-core/src/config/snapshot/config_snapshot.rs:14-22]().

For details, see [Request Logging and Overhead Tracking](#9.3).

**Sources:** [crates/tensorzero-core/src/config/snapshot/config_snapshot.rs:59-78](), [crates/tensorzero-core/tests/e2e/db/config_queries.rs:41-75]()

## Pseudonymous Usage Analytics (Howdy)

TensorZero includes an opt-out pseudonymous usage analytics system called "Howdy" that reports aggregate usage statistics to the TensorZero team every 6 hours [crates/tensorzero-core/src/howdy.rs:1-10]().

- **Deployment ID:** A 64-character hex hash identifying the deployment. It is synchronized between ClickHouse and Postgres to ensure consistency [crates/tensorzero-core/src/howdy.rs:156-180]().
- **Data Collected:** Opaque counts of inferences and feedbacks, gateway version, and token totals [crates/tensorzero-core/src/howdy.rs:11-21]().
- **Opt-out:** Can be disabled via `TENSORZERO_DISABLE_PSEUDONYMOUS_USAGE_ANALYTICS=1` [crates/tensorzero-core/src/howdy.rs:64-69]().

**Sources:** [crates/tensorzero-core/src/howdy.rs:57-72](), [crates/tensorzero-core/src/howdy.rs:184-198]()

---


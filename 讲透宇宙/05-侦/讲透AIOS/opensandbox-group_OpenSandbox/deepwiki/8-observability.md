<!-- source: DeepWiki mcp.deepwiki.com · repo opensandbox-group/OpenSandbox · page 8 Observability · fetched 2026-11-16 -->

# Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/egress/telemetry_allow.go](components/egress/telemetry_allow.go)
- [components/egress/telemetry_allow_test.go](components/egress/telemetry_allow_test.go)
- [components/ingress/docs/opentelemetry.md](components/ingress/docs/opentelemetry.md)
- [components/ingress/pkg/telemetry/hostmetrics_linux.go](components/ingress/pkg/telemetry/hostmetrics_linux.go)
- [components/ingress/pkg/telemetry/hostmetrics_stub.go](components/ingress/pkg/telemetry/hostmetrics_stub.go)
- [components/ingress/pkg/telemetry/init.go](components/ingress/pkg/telemetry/init.go)
- [components/ingress/pkg/telemetry/metrics.go](components/ingress/pkg/telemetry/metrics.go)
- [components/internal/telemetry/endpoint.go](components/internal/telemetry/endpoint.go)
- [components/internal/telemetry/endpoint_test.go](components/internal/telemetry/endpoint_test.go)
- [components/internal/telemetry/init.go](components/internal/telemetry/init.go)
- [components/internal/telemetry/init_test.go](components/internal/telemetry/init_test.go)
- [oseps/0010-opentelemetry-instrumentation.md](oseps/0010-opentelemetry-instrumentation.md)

</details>



## Purpose and Scope

This page provides a high-level overview of the unified **OpenTelemetry (OTel)** observability architecture across OpenSandbox, covering the lifecycle control plane (`opensandbox-server`) and the Go-based data plane components (`execd`, `egress`, and `ingress`) as specified in **OSEP-0010** [oseps/0010-opentelemetry-instrumentation.md:37-41](). The system standardizes metrics and structured logging while keeping distributed tracing out of scope to minimize sandbox overhead [oseps/0010-opentelemetry-instrumentation.md:37-61]().

For detailed metric definitions, host metrics, and process supervision, see the child pages:
- [execd & Egress Metrics](#8.1) — Reference for execd OTel metrics, egress metrics, OTLP config, and local `/metrics/watch` SSE streaming.
- [Internal Supervisor & Process Management](#8.2) — Documentation for the `components/internal/supervisor` library handling process supervision, backoff, and pgid management.

Sources: [oseps/0010-opentelemetry-instrumentation.md:37-61]()

---

## Unified Telemetry Architecture

OpenSandbox's Go components use a shared initialization module in `components/internal/telemetry` to set up OpenTelemetry metrics collection and OTLP HTTP export [components/internal/telemetry/init.go:15-16](). This module handles configuration through environment variables, resolves endpoints for export (including fallback logic using node IP or hostinfo), and registers component-specific metric instruments [components/internal/telemetry/init.go:55-138]().

The initialization follows these steps:
1. Detect service name and resource attributes [components/internal/telemetry/init.go:80-89]().
2. Determine whether metrics exporting is enabled, based on environment variables like `OTEL_EXPORTER_OTLP_METRICS_ENDPOINT`, `OTEL_SDK_DISABLED`, and `OTEL_METRICS_EXPORTER` [components/internal/telemetry/init.go:151-171]().
3. Create and register an OTLP HTTP exporter and a `MeterProvider` [components/internal/telemetry/init.go:103-112]().
4. Invoke component-specific callbacks to register their metrics [components/internal/telemetry/init.go:115-122]().

The fallback to export via the node IP address and default port `4318` is supported unless disabled per component to preserve backward compatibility [components/internal/telemetry/init.go:60-64](). Metrics export is entirely opt-in and disabled by default if no endpoint is configured [components/internal/telemetry/init.go:123-126]().

### Telemetry Initialization Flow

This diagram bridges natural language steps to Go code entities responsible for telemetry initialization on component startup.

Title: Telemetry Initialization Flow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ComponentStartup["Component Startup"] --> InitializeOTLPTelemetry["Initialize OTLP Telemetry"]
        InitializeOTLPTelemetry --> DetectResourceAttributes["Detect Resource Attributes"]
        InitializeOTLPTelemetry --> RegisterComponentMetrics["Register Component Metrics"]
    end

    subgraph "CodeEntitySpace"
        main["main.go"] --> Init["telemetry.Init(ctx, cfg)"]
        Init --> buildResource["buildResource(...)"]
        Init --> metricsEnabled["metricsEnabled(...)"]
        Init --> otlpmetrichttpNew["otlpmetrichttp.New(...)"]
        Init --> sdkmetricNewMeterProvider["sdkmetric.NewMeterProvider(...)"]
        sdkmetricNewMeterProvider --> RegisterMetrics["cfg.RegisterMetrics()"]
    end

    ComponentStartup -.-> main
    InitializeOTLPTelemetry -.-> Init
    DetectResourceAttributes -.-> buildResource
    RegisterComponentMetrics -.-> RegisterMetrics
```

Sources: [components/internal/telemetry/init.go:66-138]()

---

## Instrumentation Scope Across Subsystems

OpenSandbox instruments metrics primarily in its Go components as part of OSEP-0010 [oseps/0010-opentelemetry-instrumentation.md:37-41](). The following table summarizes the observability footprint across key subsystems:

| Subsystem | Primary Code Module | Metric Highlights | Export Protocol |
| --------- | ------------------- | ----------------- | --------------- |
| **Server**       | `opensandbox_server.integrations.otel` | HTTP request durations, sandbox lifecycle durations | OTLP HTTP [oseps/0010-opentelemetry-instrumentation.md:37-41]() |
| **execd**        | `components/execd/pkg/telemetry`       | Execution durations, HTTP API latencies, filesystem ops, system CPU/memory/network | OTLP HTTP [oseps/0010-opentelemetry-instrumentation.md:24-25]() |
| **Egress**       | `components/egress/pkg/telemetry`      | DNS query metrics, policy allow/deny counters, nftables set sizes, egress outbound access logs | OTLP HTTP [components/internal/telemetry/init.go:15-138](), [components/ingress/pkg/telemetry/metrics.go:35-42]() |
| **Ingress**      | `components/ingress/pkg/telemetry`     | HTTP and WebSocket request counts, routing resolution, request latencies, host metrics (CPU, memory, network connections) | OTLP HTTP [oseps/0010-opentelemetry-instrumentation.md:26-27]() |

Metrics cover both aggregated HTTP metrics (method, route, status code) and resource usage statistics (CPU, memory, network), providing visibility into both request flows and system health [oseps/0010-opentelemetry-instrumentation.md:52-58]().

### Ingress Host Metrics

The `ingress` component collects host-level metrics such as CPU utilization, memory usage, and active network connections. These are exposed as observable gauges via OpenTelemetry [components/ingress/pkg/telemetry/metrics.go:177-213](). The implementation for these metrics is platform-specific, with a Linux-specific implementation using `gopsutil` [components/ingress/pkg/telemetry/hostmetrics_linux.go:25-53]() and a stub for other platforms [components/ingress/pkg/telemetry/hostmetrics_stub.go:19-23]().

Sources: [oseps/0010-opentelemetry-instrumentation.md:37-61](), [components/internal/telemetry/init.go:15-138](), [components/ingress/pkg/telemetry/metrics.go:35-42](), [components/ingress/pkg/telemetry/metrics.go:177-213](), [components/ingress/pkg/telemetry/hostmetrics_linux.go:25-53](), [components/ingress/pkg/telemetry/hostmetrics_stub.go:19-23]()

### Metrics Configuration and Enablement Flow

The diagram below shows the metrics configuration and request processing lifecycle, bridging natural language concepts to code modules.

Title: Metrics Configuration and Enablement Flow
```mermaid
graph LR
    subgraph "Natural Language Space"
        ConfigureMetricsEnvironment["Configure Metrics Environment"] --> EvaluateMetricsEnabled["Evaluate Metrics Enabled"]
        EvaluateMetricsEnabled --> BuildMeterProvider["Build Meter Provider"]
    end

    subgraph "Code Entity Space"
        metricsEnabled["telemetry.metricsEnabled(disableFallback)"] --> otlpEndpointFromEnv["telemetry.otlpEndpointFromEnv()"]
        otlpEndpointFromEnv --> otlpmetrichttpNew["otlpmetrichttp.New(...)"]
        otlpmetrichttpNew --> sdkmetricNewMeterProvider["sdkmetric.NewMeterProvider(...)"]
    end

    ConfigureMetricsEnvironment -.-> metricsEnabled
    EvaluateMetricsEnabled -.-> otlpEndpointFromEnv
    BuildMeterProvider -.-> sdkmetricNewMeterProvider
```

Sources: [components/internal/telemetry/init.go:96-128](), [oseps/0010-opentelemetry-instrumentation.md:82-125]()

---

## SDK Telemetry Reporting

Client SDKs written in Python, JavaScript/TypeScript, Kotlin/Java, Go, and C# report sandbox lifecycle and command execution metrics using telemetry hooks. These metrics enable end-to-end latency and health insights without requiring the client environment to configure OTLP collectors or exporters directly.

Telemetry reporting in the SDKs supports:
- Sandbox lifecycle events (create, start, pause, resume, destroy).
- Command execution counts and durations.
- Pool warmup and reuse statistics.

Sources: [oseps/0010-opentelemetry-instrumentation.md:52-58]()

---

## Child Pages & Detailed References

For in-depth detail on observability topics, consult the following child pages covering metrics and supervision mechanisms:

- **[execd & Egress Metrics](#8.1)**  
  Reference documentation for execd OpenTelemetry metrics, including CPU, memory, command counters, and SSE stream metrics, as well as egress metrics such as DNS counters, block events, and nftables set sizes.

- **[Internal Supervisor & Process Management](#8.2)**  
  Documentation for the `components/internal/supervisor` library that handles process management and observability-related control features such as burst detection, backoff strategies, process group ID (pgid) management, and event broadcasting.

Sources:  
[oseps/0010-opentelemetry-instrumentation.md:1-339]()

---


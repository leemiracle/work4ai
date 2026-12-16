<!-- source: DeepWiki mcp.deepwiki.com · repo daytonaio/daytona · page 15 Observability and Telemetry · fetched 2026-11-13 -->

# Observability and Telemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/analytics/services/analytics.service.ts](apps/api/src/analytics/services/analytics.service.ts)
- [apps/api/src/interceptors/metrics.interceptor.ts](apps/api/src/interceptors/metrics.interceptor.ts)
- [apps/daemon/cmd/daemon/config/config.go](apps/daemon/cmd/daemon/config/config.go)
- [apps/daemon/cmd/daemon/main.go](apps/daemon/cmd/daemon/main.go)
- [apps/daemon/internal/util/entrypoint_logs.go](apps/daemon/internal/util/entrypoint_logs.go)
- [apps/daemon/pkg/session/execute.go](apps/daemon/pkg/session/execute.go)
- [apps/daemon/pkg/session/execute_test.go](apps/daemon/pkg/session/execute_test.go)
- [apps/daemon/pkg/session/input.go](apps/daemon/pkg/session/input.go)
- [apps/daemon/pkg/session/types.go](apps/daemon/pkg/session/types.go)
- [apps/daemon/pkg/toolbox/computeruse/lazy.go](apps/daemon/pkg/toolbox/computeruse/lazy.go)
- [apps/daemon/pkg/toolbox/controller.go](apps/daemon/pkg/toolbox/controller.go)
- [apps/daemon/pkg/toolbox/server.go](apps/daemon/pkg/toolbox/server.go)
- [apps/daemon/pkg/toolbox/server_test.go](apps/daemon/pkg/toolbox/server_test.go)
- [apps/daemon/pkg/toolbox/telemetry.go](apps/daemon/pkg/toolbox/telemetry.go)
- [libs/common-go/pkg/log/prefix_writer.go](libs/common-go/pkg/log/prefix_writer.go)
- [libs/common-go/pkg/log/read_multiplex_log.go](libs/common-go/pkg/log/read_multiplex_log.go)
- [libs/common-go/pkg/telemetry/common.go](libs/common-go/pkg/telemetry/common.go)
- [libs/common-go/pkg/telemetry/logging.go](libs/common-go/pkg/telemetry/logging.go)
- [libs/common-go/pkg/telemetry/metrics.go](libs/common-go/pkg/telemetry/metrics.go)
- [libs/common-go/pkg/telemetry/tracing.go](libs/common-go/pkg/telemetry/tracing.go)

</details>





This document describes the observability and telemetry infrastructure in Daytona, including distributed tracing via OpenTelemetry, metrics collection, and log aggregation. The platform provides instrumentation across the API services, the runner daemon, and the toolbox to enable monitoring, debugging, and usage analytics.

For information about specific telemetry data stored in ClickHouse and exposed via the Analytics API, see [Metrics and Analytics](#15.2). For audit log queries and retention policies, see [Audit Logging](#15.3).

---

## Architecture Overview

Daytona implements a multi-layer observability stack that integrates the OpenTelemetry (OTel) ecosystem with custom collectors and storage backends.

```mermaid
graph TB
    subgraph "Data Generation Space"
        Toolbox["toolbox.Server<br/>(Go)"]
        Daemon["daemon.main<br/>(Go)"]
        MetricsInterceptor["MetricsInterceptor<br/>(NestJS)"]
    end
    
    subgraph "Collection & Processing"
        OTelCollector["OTel Collector<br/>(v1/logs, v1/metrics, v1/traces)"]
        PostHog["PostHog Client<br/>(Product Analytics)"]
    end
    
    subgraph "Storage & Visualization"
        ClickHouse["ClickHouse<br/>(Metrics & Traces)"]
        OpenSearch["OpenSearch<br/>(Audit Logs)"]
        Grafana["Grafana Dashboards"]
    end
    
    Toolbox -- "initTelemetry()" --> OTelCollector
    MetricsInterceptor -- "recordMetrics()" --> PostHog
    Daemon -- "slog.New(fileHandler)" --> LocalLogs["/tmp/daytona-daemon.log"]
    
    OTelCollector --> ClickHouse
    ClickHouse --> Grafana
```

**Sources:** [apps/daemon/pkg/toolbox/telemetry.go:17-160](), [apps/api/src/interceptors/metrics.interceptor.ts:78-81](), [libs/common-go/pkg/telemetry/logging.go:39-49](), [libs/common-go/pkg/telemetry/metrics.go:38-48]()

---

## OpenTelemetry Integration

### Sandbox and Toolbox Telemetry
The `toolbox.Server` within the Daytona Daemon is responsible for initializing OpenTelemetry providers for logs, metrics, and traces via its `initTelemetry` method [apps/daemon/pkg/toolbox/telemetry.go:17-160](). It uses a `telemetry.Config` object to target an OTLP endpoint defined by the `DAYTONA_OTEL_ENDPOINT` environment variable [apps/daemon/cmd/daemon/config/config.go:21]().

**Telemetry Initialization Flow:**
1. **Logging**: The `telemetry.InitLogger` function wraps the `slog.Logger` with an OTLP exporter and a fanout handler. This setup sends logs both to the local console and the remote collector [libs/common-go/pkg/telemetry/logging.go:61-75]().
2. **Metrics**: The `telemetry.InitMetrics` function registers container-specific gauges for CPU limits, memory usage (via cgroups), and disk statistics. It also starts runtime and host metrics collection [libs/common-go/pkg/telemetry/metrics.go:77-101]().
3. **Tracing**: The `telemetry.InitTracer` function configures a `trace.TracerProvider` with a batch span processor and an OTLP HTTP exporter [libs/common-go/pkg/telemetry/tracing.go:54-62]().

### Resource Attribution
All telemetry exported from the sandbox runtime is annotated with organization and infrastructure metadata to enable multi-tenant filtering. These attributes are added as `ExtraLabels` to the OpenTelemetry configuration:
- `daytona_organization_id`
- `daytona_region_id`
- `daytona_snapshot`

**Sources:** [apps/daemon/pkg/toolbox/telemetry.go:67-78](), [libs/common-go/pkg/telemetry/common.go:25-43]()

---

## Metrics and Product Analytics

### API Interception
The API service utilizes a `MetricsInterceptor` to capture high-level product usage and performance data [apps/api/src/interceptors/metrics.interceptor.ts:58-81](). This interceptor tracks request duration, status codes, and specific business events like sandbox creation or snapshot activation by calling various `capture*` methods [apps/api/src/interceptors/metrics.interceptor.ts:144-175](). The collected data is sent to PostHog for product analytics.

### Resource Monitoring
The system monitors sandbox health by reading cgroup data (v1 and v2) to report precise resource utilization [libs/common-go/pkg/telemetry/metrics.go:130-150]().

| Metric Name | Source | Description |
|-------------|--------|-------------|
| `cpu.limit` | `/sys/fs/cgroup/cpu.max` | Total CPU cores allocated to the sandbox |
| `memory.usage` | `/sys/fs/cgroup/memory.current` | Current memory consumption in bytes |
| `disk.used` | `syscall.Statfs` | Bytes consumed on the root filesystem |

For details on the ClickHouse schema and Grafana integration, see [Metrics and Analytics](#15.2).

**Sources:** [libs/common-go/pkg/telemetry/metrics.go:172-211](), [apps/api/src/interceptors/metrics.interceptor.ts:122-142]()

---

## Logging and Session Execution

### Structured Logging
The Daytona Daemon uses `slog` for structured logging, supporting multiple handlers. It can simultaneously log to `stdout` (via `tint.NewHandler`) and a rotating log file managed by `lumberjack.Logger` [apps/daemon/cmd/daemon/main.go:40-48, 107-124]().

### Command Output Capture
The `session.SessionService` implements a complex log multiplexing system for command execution within sandboxes. When a command is executed via `session.Execute` [apps/daemon/pkg/session/execute.go:23-155](), it sets up named pipes (FIFOs) for `stdout` and `stderr` within the sandbox's command directory. A shell wrapper (`cmdWrapperFormat`) then redirects the command's output to these FIFOs. Separate background processes read from these FIFOs, prefix each line with `log.STDOUT_PREFIX` or `log.STDERR_PREFIX`, and append them to a unified `output.log` file [apps/daemon/pkg/session/execute.go:196-237](). This allows the platform to provide real-time log streaming and post-execution demultiplexing using `session.DemuxLogBytes` [apps/daemon/pkg/session/execute.go:157-177]().

```mermaid
sequenceDiagram
    participant S as "session.SessionService"
    participant C as "Command (cmd.sh)"
    participant F_STDOUT as "stdout.pipe"
    participant F_STDERR as "stderr.pipe"
    participant L_STDOUT as "STDOUT Labeler"
    participant L_STDERR as "STDERR Labeler"
    participant LOG as "output.log"
    
    S->>S: "Execute(cmd)"
    S->>C: Create cmd.sh
    S->>F_STDOUT: mkfifo
    S->>F_STDERR: mkfifo
    S->>L_STDOUT: Start background process
    S->>L_STDERR: Start background process
    C->>F_STDOUT: Write stdout
    C->>F_STDERR: Write stderr
    L_STDOUT->>LOG: Append "STDOUT_PREFIX" + line
    L_STDERR->>LOG: Append "STDERR_PREFIX" + line
    C->>S: Command finishes
    S->>LOG: Write Exit Code
    S->>S: "DemuxLogBytes()"
```

**Sources:** [apps/daemon/pkg/session/execute.go:44-77](), [apps/daemon/cmd/daemon/main.go:127-165]()

---

## Child Pages

- [OpenTelemetry Collector](#15.1) — Detailed setup of the OTel collector, custom exporters, and receiver configurations for OTLP.
- [Metrics and Analytics](#15.2) — ClickHouse integration, analytics API service, and pre-built Grafana/New Relic dashboard configurations.
- [Audit Logging](#15.3) — Audit log interceptors, OpenSearch storage strategy, and event publishing for administrative actions.

---


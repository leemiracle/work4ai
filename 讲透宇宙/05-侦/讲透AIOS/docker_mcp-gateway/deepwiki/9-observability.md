<!-- source: DeepWiki mcp.deepwiki.com · repo docker/mcp-gateway · page 9 Observability · fetched 2026-11-16 -->

# Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/telemetry/README.md](docs/telemetry/README.md)
- [docs/telemetry/testing/otel-collector-config.yaml](docs/telemetry/testing/otel-collector-config.yaml)
- [docs/telemetry/testing/otel-collector-prometheus.yaml](docs/telemetry/testing/otel-collector-prometheus.yaml)
- [docs/telemetry/testing/test-telemetry.sh](docs/telemetry/testing/test-telemetry.sh)
- [pkg/catalog_next/push.go](pkg/catalog_next/push.go)
- [pkg/catalog_next/remove.go](pkg/catalog_next/remove.go)
- [pkg/telemetry/telemetry.go](pkg/telemetry/telemetry.go)
- [pkg/telemetry/telemetry_test.go](pkg/telemetry/telemetry_test.go)
- [pkg/workingset/push.go](pkg/workingset/push.go)
- [pkg/workingset/remove.go](pkg/workingset/remove.go)

</details>



This page documents the observability infrastructure in the Docker MCP Gateway, including OpenTelemetry instrumentation, metrics collection, distributed tracing, and integration with Docker Desktop's telemetry system. The gateway tracks all MCP protocol operations, server interactions, and CLI commands to provide visibility into system behavior and performance.

For information about security monitoring and interceptors, see [Security and Authentication](#8). For debugging gateway configuration and server connections, see [Gateway Runtime](#3.1).

## Telemetry System Architecture

The gateway implements comprehensive OpenTelemetry (OTEL) instrumentation through the `pkg/telemetry` package. The telemetry system initializes global tracer and meter providers from Docker CLI's OTEL configuration and creates metrics for tracking all gateway operations.

```mermaid
graph TB
    subgraph "Initialization"
        Init["telemetry.Init()"]
        GlobalProvider["otel.GetMeterProvider()"]
        GlobalTracer["otel.GetTracerProvider()"]
    end
    
    subgraph "Metrics Infrastructure"
        Meter["meter: metric.Meter"]
        ToolCounter["ToolCallCounter"]
        ToolDuration["ToolCallDuration"]
        ToolError["ToolErrorCounter"]
        GatewayStart["GatewayStartCounter"]
        ProfileOps["WorkingSetOperationsCounter"]
        CatalogOps["CatalogOperationsCounter"]
    end
    
    subgraph "Tracing Infrastructure"
        Tracer["tracer: trace.Tracer"]
        ToolSpan["StartToolCallSpan()"]
        InitSpan["StartInitializeSpan()"]
        CmdSpan["StartCommandSpan()"]
    end
    
    subgraph "Recording Functions"
        RecordTool["RecordToolError()"]
        RecordGateway["RecordGatewayStart()"]
        RecordProfile["RecordWorkingSetOperation()"]
        RecordCatalog["RecordCatalogOperation()"]
    end
    
    Init --> GlobalProvider
    Init --> GlobalTracer
    GlobalProvider --> Meter
    GlobalTracer --> Tracer
    
    Meter --> ToolCounter
    Meter --> ToolDuration
    Meter --> ToolError
    Meter --> GatewayStart
    Meter --> ProfileOps
    Meter --> CatalogOps
    
    Tracer --> ToolSpan
    Tracer --> InitSpan
    Tracer --> CmdSpan
    
    ToolCounter --> RecordTool
    ToolDuration --> RecordTool
    GatewayStart --> RecordGateway
    ProfileOps --> RecordProfile
    CatalogOps --> RecordCatalog
```

**Telemetry Initialization Flow**

Sources: [pkg/telemetry/telemetry.go:89-103](), [pkg/telemetry/telemetry_test.go:45-50]()

The `telemetry.Init()` function must be called before any telemetry operations. It retrieves the global OTEL providers configured by Docker CLI and creates all metric instruments:

```mermaid
graph LR
    subgraph "Gateway Startup"
        GatewayRun["Gateway.Run()"]
        TelemetryInit["telemetry.Init()"]
    end
    
    subgraph "Provider Setup"
        GetMeter["otel.GetMeterProvider().Meter()"]
        GetTracer["otel.GetTracerProvider().Tracer()"]
    end
    
    subgraph "Metric Creation"
        CreateCounter["meter.Int64Counter()"]
        CreateHistogram["meter.Float64Histogram()"]
        CreateGauge["meter.Int64Gauge()"]
    end
    
    subgraph "Global Instruments"
        ToolCallCounter["ToolCallCounter"]
        ToolCallDuration["ToolCallDuration"]
        WorkingSetOps["WorkingSetOperationsCounter"]
    end
    
    GatewayRun --> TelemetryInit
    TelemetryInit --> GetMeter
    TelemetryInit --> GetTracer
    GetMeter --> CreateCounter
    GetMeter --> CreateHistogram
    GetMeter --> CreateGauge
    CreateCounter --> ToolCallCounter
    CreateHistogram --> ToolCallDuration
    CreateCounter --> WorkingSetOps
```

Sources: [pkg/telemetry/telemetry.go:89-207](), [pkg/telemetry/telemetry_test.go:19-43]()

### Instrumentation Points

Telemetry instrumentation occurs at multiple layers throughout the gateway:

| Layer | Component | Metrics Recorded | Traces Created |
|-------|-----------|------------------|----------------|
| Gateway Lifecycle | `Gateway.Run()` | `mcp.gateway.starts` | None |
| Tool Calls | `withToolTelemetry()` | `mcp.tool.calls`, `mcp.tool.duration`, `mcp.tool.errors` | `mcp.tool.call` |
| Profile Operations | `workingset.Remove()`, `workingset.Push()`, etc. | `mcp.profile.operations`, `mcp.profile.operation.duration` | None |
| Catalog Operations | `catalognext.Push()`, `catalognext.Remove()`, etc. | `mcp.catalog.operations`, `mcp.catalog.operation.duration` | None |

Sources: [pkg/workingset/remove.go:16-23](), [pkg/workingset/push.go:17-24](), [pkg/catalog_next/push.go:17-24](), [pkg/catalog_next/remove.go:17-24]()

## Metrics Reference

The gateway records multiple metrics across operational categories. All metrics include contextual attributes for filtering and aggregation. For a complete list of all available metrics, see [Metrics Reference](#9.2).

### Gateway Operations Metrics

**`mcp.gateway.starts`** (Counter)
- Description: Number of gateway process starts
- Attributes: `mcp.gateway.transport`, `mcp.gateway.profile`
- Code: [pkg/telemetry/telemetry.go:42-43](), [pkg/telemetry/telemetry.go:138-146]()

**`mcp.initialize`** (Counter)
- Description: Number of client initialize calls
- Attributes: `mcp.client.name`, `mcp.client.version`
- Code: [pkg/telemetry/telemetry.go:45-46](), [pkg/telemetry/telemetry.go:148-156]()

Sources: [pkg/telemetry/telemetry.go:138-156]()

### Tool Call Metrics

**`mcp.tool.calls`** (Counter)
- Description: Number of tool invocations
- Attributes: `mcp.tool.name`, `mcp.server.origin`, `mcp.server.type`
- Code: [pkg/telemetry/telemetry.go:33-34](), [pkg/telemetry/telemetry.go:108-116]()

**`mcp.tool.duration`** (Histogram)
- Description: Tool execution duration in milliseconds
- Unit: ms
- Code: [pkg/telemetry/telemetry.go:36-37](), [pkg/telemetry/telemetry.go:118-126]()

Sources: [pkg/telemetry/telemetry.go:108-126](), [pkg/telemetry/telemetry_test.go:71-107]()

## Distributed Tracing

The gateway creates distributed trace spans for tracking operation flow and debugging. Spans include operation timing, attributes, and error information. For details on span hierarchies, see [Distributed Tracing](#9.3).

```mermaid
graph TB
    subgraph "Span Creation Functions"
        StartToolCall["StartToolCallSpan()"]
        StartInit["StartInitializeSpan()"]
        StartCmd["StartCommandSpan()"]
    end
    
    subgraph "Span Types"
        ToolSpan["mcp.tool.call<br/>SpanKind: Client"]
        InitSpan["mcp.initialize<br/>SpanKind: Server"]
        CmdSpan["mcp.command.{path}<br/>SpanKind: Server"]
    end
    
    StartToolCall --> ToolSpan
    StartInit --> InitSpan
    StartCmd --> CmdSpan
```

**Trace Span Hierarchy**

Sources: [pkg/telemetry/telemetry_test.go:177-240]()

### Span Attribute Schema

All spans include standard attributes following OpenTelemetry semantic conventions where applicable:

| Attribute Key | Type | Used By | Description |
|--------------|------|---------|-------------|
| `mcp.tool.name` | string | Tool call spans | Tool being invoked |
| `mcp.server.origin` | string | Tool spans | Server providing capability |
| `mcp.client.name` | string | Initialize spans | Client making request |
| `mcp.client.version` | string | Initialize spans | Client version |

Sources: [pkg/telemetry/telemetry_test.go:181-213](), [pkg/telemetry/telemetry_test.go:215-240]()

## Periodic Metric Export

The gateway implements periodic metric export to ensure visibility for long-running processes. This is critical for the `docker mcp gateway run` command which may run for extended periods. For details on how to configure this, see [Telemetry System](#9.1).

- **Default Interval**: 30 seconds.
- **Configuration**: Set via `DOCKER_MCP_METRICS_INTERVAL` environment variable.
- **Implementation**: Uses `ForceFlush()` on the global `MeterProvider` to push metrics to the collector without waiting for process termination.

Sources: [docs/telemetry/README.md:46-50](), [docs/telemetry/README.md:189-202]()

## Integration with Docker Desktop

The gateway's telemetry system integrates with Docker Desktop's OTEL infrastructure, automatically inheriting configuration and export endpoints via the Docker context.

```mermaid
graph TB
    subgraph "Docker CLI Layer"
        CLIContext["docker context"]
        OTELConfig["OTEL configuration"]
        Endpoint["OTEL_EXPORTER_OTLP_ENDPOINT"]
    end
    
    subgraph "Gateway Process"
        TelemetryInit["telemetry.Init()"]
        GlobalProviders["Global OTEL Providers"]
    end
    
    subgraph "Docker Desktop Backend"
        UnixSocket["Unix Socket"]
        DesktopCollector["OTEL Collector"]
    end
    
    CLIContext --> OTELConfig
    OTELConfig --> Endpoint
    Endpoint --> TelemetryInit
    TelemetryInit --> GlobalProviders
    GlobalProviders --> UnixSocket
    UnixSocket --> DesktopCollector
```

Sources: [docs/telemetry/README.md:248-264](), [docs/telemetry/testing/test-telemetry.sh:35-53]()

## Configuration and Debugging

### Environment Variables

| Variable | Purpose | Default |
|----------|---------|---------|
| `DOCKER_MCP_TELEMETRY_DEBUG` | Enable debug logging to stderr | Disabled |
| `DOCKER_MCP_METRICS_INTERVAL` | Periodic export interval | `30s` |
| `DOCKER_CLI_OTEL_EXPORTER_OTLP_ENDPOINT` | Override OTEL endpoint | From context |

Sources: [pkg/telemetry/telemetry.go:97-103](), [docs/telemetry/README.md:46-50]()

### Debug Mode

Enable telemetry debug logging to troubleshoot metric export:

```bash
export DOCKER_MCP_TELEMETRY_DEBUG=1
docker mcp gateway run
```

When enabled, the gateway logs initialization details and OTEL provider types to `stderr`. For troubleshooting specific issues, see [Debugging and Troubleshooting](#9.4).

Sources: [pkg/telemetry/telemetry.go:97-103](), [docs/telemetry/testing/test-telemetry.sh:134-140]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/open-code-review · page 8 Observability and Telemetry · fetched 2026-11-19 -->

# Observability and Telemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/config/toolsconfig/toolsconfig_test.go](internal/config/toolsconfig/toolsconfig_test.go)
- [internal/model/model_test.go](internal/model/model_test.go)
- [internal/model/preview.go](internal/model/preview.go)
- [internal/stdout/stdout_test.go](internal/stdout/stdout_test.go)
- [internal/telemetry/config_test.go](internal/telemetry/config_test.go)
- [internal/telemetry/events.go](internal/telemetry/events.go)
- [internal/telemetry/events_test.go](internal/telemetry/events_test.go)
- [internal/telemetry/metrics_test.go](internal/telemetry/metrics_test.go)
- [internal/telemetry/provider_test.go](internal/telemetry/provider_test.go)
- [internal/telemetry/shutdown_test.go](internal/telemetry/shutdown_test.go)
- [internal/telemetry/span_test.go](internal/telemetry/span_test.go)

</details>



Open Code Review (OCR) implements a robust observability stack built on **OpenTelemetry (OTel)** alongside structured CLI output rendering and telemetry reporting. This section provides an overview of how OCR tracks review execution, aggregates metrics, and reports progress [internal/telemetry/events_test.go:26-48]().

The telemetry system is designed to be opt-in and lightweight when disabled—minimizing overhead during normal runs. When enabled, it supports both local console exporters for debugging and remote OTLP exporters for centralized telemetry systems [internal/telemetry/provider_test.go:134-169]().

### Telemetry Architecture and Flow

OCR’s telemetry package (`internal/telemetry`) acts as a bridge between high-level review operations and OpenTelemetry’s tracing and metrics providers [internal/telemetry/events.go:23-50](). The core operations include starting/ending spans for pipeline phases, tools, and LLM calls, recording metrics on durations/counts, and emitting telemetry data to configured exporters [internal/telemetry/span_test.go:43-177]().

Title: "Telemetry Architecture and Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        RSession["ReviewSession"]
        ToolExec["ToolExecution"]
        LLMUsage["LLMUsage"]
        TraceProp["TracePropagation"]
    end

    subgraph "Code Entity Space (internal/telemetry)"
        StartSpan["StartSpan() / EndSpan()"]
        StartToolSpan["StartToolSpan()"]
        RecordLLMResult["RecordLLMResult()"]
        InitShutdown["Init()"]
        ContextWithTraceParent["ContextWithTraceParentFromEnv()"]
        AnyToAttr["AnyToAttr()"]
    end

    subgraph "OTel SDK & Export"
        TracerProvider["tracerProvider"]
        MeterProvider["meterProvider"]
        Exporter["OTLP or Console Exporter"]
    end

    RSession --> StartSpan
    ToolExec --> StartToolSpan
    LLMUsage --> RecordLLMResult
    TraceProp --> ContextWithTraceParent

    StartSpan & StartToolSpan & RecordLLMResult & ContextWithTraceParent & AnyToAttr --> TracerProvider & MeterProvider
    InitShutdown --> TracerProvider & MeterProvider
    TracerProvider & MeterProvider --> Exporter
```
Sources: [internal/telemetry/events.go:23-50](), [internal/telemetry/span_test.go:43-177](), [internal/telemetry/provider_test.go:134-169]()

---

## 8.1 Telemetry Configuration and Providers

Telemetry initialization is controlled by the `Init` function in the telemetry package. Initialization occurs once per run and allocates global tracer and meter providers, configured either via persistent OCR configuration files or environment variables [internal/telemetry/provider_test.go:134-169]().

Console versus OTLP exporters, graceful shutdown handlers, and endpoint parsing ensure flexible connectivity with gRPC or HTTP endpoints [internal/telemetry/events_test.go:26-48]().

For detailed configuration keys, environment variable usage, and lifecycle management, see [Telemetry Configuration and Providers](#8.1).  
Sources: [internal/telemetry/events_test.go:26-48](), [internal/telemetry/provider_test.go:134-169]()

---

## 8.2 Spans, Metrics, and Events

OCR structures telemetry into distributed traces and quantitative metrics [internal/telemetry/events.go:23-64]().

Primary span APIs (`StartSpan`, `EndSpan`, `StartToolSpan`, `StartLLMSpan`) and metric recording helpers track operations across agent loops [internal/telemetry/span_test.go:43-177](). Attributes are safely mapped using helper functions like `AnyToAttr` [internal/telemetry/span_test.go:19-41]().

Title: "LLM Usage Tracking Sequence"
```mermaid
sequenceDiagram
    participant Runner as "llmloop.Runner"
    participant Telemetry as "telemetry.StartLLMSpan"
    participant Usage as "llm.resolveUsage"
    participant Recorder as "telemetry.RecordLLMResult"

    Runner->>Telemetry: Start span for model
    Note over Runner: Execute LLM API Call
    Runner->>Usage: resolveUsage(rawResponse)
    Usage-->>Runner: UsageInfo (tokens, cache)
    Runner->>Recorder: RecordLLMResult(duration, totalTokens, err)
    Recorder->>Recorder: SetAttr llm.total_tokens
```
Sources: [internal/telemetry/span_test.go:148-177](), [internal/telemetry/events.go:23-64]()

For technical details on span naming, structure, and metrics, see [Spans, Metrics, and Events](#8.2).  
Sources: [internal/telemetry/events.go:23-64](), [internal/telemetry/span_test.go:43-177]()

---

## 8.3 CLI Output Formats and Retry Reporting

OCR provides user-facing terminal output and stream management via the `stdout` package [internal/stdout/stdout_test.go:13-72]().

ANSI color handling, text/JSON/SARIF renderers, lazy file writers, and quiet progress streams coordinate terminal presentation [internal/stdout/stdout_test.go:20-34](). Additionally, retry reporting handles robust execution bounds.

Title: "CLI Output and Stream Routing"
```mermaid
graph TD
    subgraph "Natural Language Space"
        TerminalOutput["TerminalOutput"]
        QuietStream["QuietProgressStream"]
        StreamSwap["StreamInterception"]
    end

    subgraph "Code Entity Space (internal/stdout)"
        DefaultWriter["Writer()"]
        QuietFunc["Quiet()"]
        SwapFunc["Swap()"]
    end

    subgraph "Target Streams"
        StdoutTarget["os.Stdout"]
        DiscardTarget["io.Discard"]
        BufferTarget["bytes.Buffer"]
    end

    TerminalOutput --> DefaultWriter
    QuietStream --> QuietFunc
    StreamSwap --> SwapFunc

    DefaultWriter --> StdoutTarget
    QuietFunc --> DiscardTarget
    SwapFunc --> BufferTarget
```
Sources: [internal/stdout/stdout_test.go:13-72]()

### Output and Stream Control Fields

| Field / Function     | Description                                  | Code Reference                             |
|----------------------|----------------------------------------------|--------------------------------------------|
| `Writer()`           | Returns the current stdout writer            | [internal/stdout/stdout_test.go:13-18]()   |
| `Quiet()`            | Replaces stdout with `io.Discard` temporarily| [internal/stdout/stdout_test.go:20-34]()   |
| `Swap()`             | Swaps stdout with replacement stream         | [internal/stdout/stdout_test.go:36-52]()   |

Sources: [internal/stdout/stdout_test.go:13-72]()

For comprehensive details on formats, ANSI colorization, lazy writer patterns, and retry collector behavior, see [CLI Output Formats and Retry Reporting](#8.3).
Sources: [internal/stdout/stdout_test.go:13-72]()

---

For detailed usage, configuration, and API references, explore the child pages:
- [Telemetry Configuration and Providers](#8.1)
- [Spans, Metrics, and Events](#8.2)
- [CLI Output Formats and Retry Reporting](#8.3)

Sources:  
- [internal/telemetry/events_test.go:26-48]()
- [internal/telemetry/events.go:23-64]()
- [internal/telemetry/span_test.go:19-177]()
- [internal/telemetry/provider_test.go:134-169]()
- [internal/stdout/stdout_test.go:13-72]()

---


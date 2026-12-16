<!-- source: DeepWiki mcp.deepwiki.com · repo langgenius/dify · page 12 Observability and LLMOps · fetched 2026-11-13 -->

# Observability and LLMOps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/controllers/console/app/advanced_prompt_template.py](api/controllers/console/app/advanced_prompt_template.py)
- [api/controllers/console/app/agent.py](api/controllers/console/app/agent.py)
- [api/controllers/console/app/annotation.py](api/controllers/console/app/annotation.py)
- [api/controllers/console/app/audio.py](api/controllers/console/app/audio.py)
- [api/controllers/console/app/completion.py](api/controllers/console/app/completion.py)
- [api/controllers/console/app/conversation.py](api/controllers/console/app/conversation.py)
- [api/controllers/console/app/conversation_variables.py](api/controllers/console/app/conversation_variables.py)
- [api/controllers/console/app/error.py](api/controllers/console/app/error.py)
- [api/controllers/console/app/mcp_server.py](api/controllers/console/app/mcp_server.py)
- [api/controllers/console/app/message.py](api/controllers/console/app/message.py)
- [api/controllers/console/app/model_config.py](api/controllers/console/app/model_config.py)
- [api/controllers/console/app/ops_trace.py](api/controllers/console/app/ops_trace.py)
- [api/controllers/console/app/site.py](api/controllers/console/app/site.py)
- [api/controllers/console/app/statistic.py](api/controllers/console/app/statistic.py)
- [api/controllers/console/app/workflow_statistic.py](api/controllers/console/app/workflow_statistic.py)
- [api/services/annotation_service.py](api/services/annotation_service.py)
- [api/services/app_tracing_config_service.py](api/services/app_tracing_config_service.py)
- [api/tests/unit_tests/controllers/console/app/test_audio.py](api/tests/unit_tests/controllers/console/app/test_audio.py)
- [api/tests/unit_tests/services/test_annotation_service.py](api/tests/unit_tests/services/test_annotation_service.py)
- [web/app/components/billing/__tests__/query-state.spec.tsx](web/app/components/billing/__tests__/query-state.spec.tsx)

</details>



## Purpose and scope

This parent page maps Dify’s observability concerns at a high level: application tracing integrations, OpenTelemetry-based telemetry export, and the relationship between request handling and trace context. Detailed implementation, provider-specific guidance, and log stores belong in the child pages: [Trace Manager and Provider Integrations](#12.1) and [OpenTelemetry, Logging and Sentry Integration](#12.2). The OpenTelemetry extension configures trace and metric providers and initializes instrumentation; the Flask application factory exposes trace and span IDs in response headers. [api/extensions/ext_otel.py:13-18](), [api/extensions/ext_otel.py:48-53](), [api/app_factory.py:132-152]()

Sources: [api/extensions/ext_otel.py:13-18](), [api/extensions/ext_otel.py:48-53](), [api/app_factory.py:132-152]()

## 1. Tracing integrations and architecture

Dify’s LLMOps tracing integrations and provider adapters are exposed via console endpoints such as `TraceAppConfigApi` in `api/controllers/console/app/ops_trace.py`, which handles configuration storage and verification for external platforms. At the operational telemetry layer, `extensions.ext_otel.init_app` sets up OpenTelemetry context propagation, creates a `TracerProvider`, and configures span and metric exporters [api/controllers/console/app/ops_trace.py:104-127](), [api/extensions/ext_otel.py:13-18](), [api/extensions/ext_otel.py:48-53]()

For provider-specific tracing architecture, secret management, and integrations (Langfuse, LangSmith, Arize Phoenix, Opik, Weave, Aliyun, Tencent), see [Trace Manager and Provider Integrations](#12.1).

Sources: [api/controllers/console/app/ops_trace.py:104-127](), [api/extensions/ext_otel.py:13-18](), [api/extensions/ext_otel.py:48-53]()

### Diagram: LLMOps providers and Dify trace-integration code entities

```mermaid
graph LR
    subgraph "ExternalLLMOpsPlatforms"
        Langfuse["Langfuse"]
        LangSmith["LangSmith"]
        Phoenix["ArizePhoenix"]
        Opik["Opik"]
        Weave["Weave"]
        Aliyun["Aliyun"]
        Tencent["Tencent"]
    end

    subgraph "CodeEntitySpace"
        TraceAppConfigApi["TraceAppConfigApi"]
        OpsTraceManager["OpsTraceManager"]
        TraceProviders["api/providers/trace"]
        TracePage["Trace Manager and Provider Integrations (#12.1)"]
    end

    Langfuse --> TraceProviders
    LangSmith --> TraceProviders
    Phoenix --> TraceProviders
    Opik --> TraceProviders
    Weave --> TraceProviders
    Aliyun --> TraceProviders
    Tencent --> TraceProviders
    TraceProviders --> OpsTraceManager
    TraceAppConfigApi --> OpsTraceManager
    OpsTraceManager --> TracePage
```

Sources: [api/controllers/console/app/ops_trace.py:104-127](), [api/extensions/ext_otel.py:13-18]()

## 2. Operational monitoring, metrics and trace context

OpenTelemetry configuration is controlled by `OTelConfig`, including the enable flag, OTLP endpoints, exporter type and protocol, sampling rate, and export batching settings. `init_app` builds resource attributes from application, deployment, process, host, and OS information, then sets the trace and meter providers and initializes instruments [api/configs/observability/otel/otel_config.py:5-59](), [api/extensions/ext_otel.py:53-72](), [api/extensions/ext_otel.py:121-139]()

The Flask application factory initializes request logging context before handling requests. After execution, its `add_trace_headers` hook reads the current OpenTelemetry span and, when valid, injects `X-Trace-Id` and `X-Span-Id` headers into responses. See [OpenTelemetry, Logging and Sentry Integration](#12.2) for instrumentation decorators, Sentry error tracking, and metrics details [api/app_factory.py:113-118](), [api/app_factory.py:132-152]()

Sources: [api/configs/observability/otel/otel_config.py:5-59](), [api/extensions/ext_otel.py:53-72](), [api/extensions/ext_otel.py:121-139](), [api/app_factory.py:113-118](), [api/app_factory.py:132-152]()

### Diagram: OpenTelemetry configuration and request trace correlation

```mermaid
graph LR
    subgraph "ConfigurationAndTelemetrySpace"
        OTelConfig["OTelConfig"]
        InitOtel["extensions.ext_otel.init_app"]
        ContextProp["setup_context_propagation"]
        Providers["TracerProvider and MeterProvider"]
        Instruments["init_instruments"]
        OTLP["OTLPSpanExporter and OTLPMetricExporter"]
    end

    subgraph "RequestLifecycleSpace"
        FlaskRequest["create_flask_app_with_configs request hooks"]
        CurrentSpan["get_current_span"]
        ResponseHeaders["X-Trace-Id and X-Span-Id headers"]
    end

    OTelConfig --> InitOtel
    InitOtel --> ContextProp
    InitOtel --> Providers
    InitOtel --> Instruments
    Providers --> OTLP
    FlaskRequest --> CurrentSpan
    CurrentSpan --> ResponseHeaders
```

Sources: [api/configs/observability/otel/otel_config.py:5-59](), [api/extensions/ext_otel.py:13-18](), [api/extensions/ext_otel.py:48-53](), [api/extensions/ext_otel.py:71-79](), [api/extensions/ext_otel.py:121-139](), [api/app_factory.py:132-152]()

## Summary and navigation

- **Tracing integrations:** Provider-specific trace integrations and `OpsTraceManager` details are documented in [Trace Manager and Provider Integrations](#12.1).
- **Operational telemetry:** `OTelConfig` supplies OpenTelemetry settings; `extensions.ext_otel.init_app` configures trace and metric export. [api/configs/observability/otel/otel_config.py:5-59](), [api/extensions/ext_otel.py:13-18](), [api/extensions/ext_otel.py:121-139]()
- **Request correlation:** The Flask application factory attaches active trace and span identifiers to response headers via `add_trace_headers`. [api/app_factory.py:132-152]()

Sources: [api/configs/observability/otel/otel_config.py:5-59](), [api/extensions/ext_otel.py:13-18](), [api/extensions/ext_otel.py:121-139](), [api/app_factory.py:132-152]()

---


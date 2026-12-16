<!-- source: DeepWiki mcp.deepwiki.com · repo chopratejas/headroom · page 13 Observability & Telemetry · fetched 2026-11-19 -->

# Observability & Telemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [SECURITY.md](SECURITY.md)
- [docs/content/docs/claude-code-vertex.mdx](docs/content/docs/claude-code-vertex.mdx)
- [headroom/dashboard/templates/dashboard.html](headroom/dashboard/templates/dashboard.html)
- [headroom/proxy/cost.py](headroom/proxy/cost.py)
- [headroom/proxy/prometheus_metrics.py](headroom/proxy/prometheus_metrics.py)
- [headroom/proxy/savings_tracker.py](headroom/proxy/savings_tracker.py)
- [headroom/telemetry/collector.py](headroom/telemetry/collector.py)
- [headroom/telemetry/context.py](headroom/telemetry/context.py)
- [tests/test_compression_observability.py](tests/test_compression_observability.py)
- [tests/test_dashboard_cache_lifetime_playwright.py](tests/test_dashboard_cache_lifetime_playwright.py)
- [tests/test_dashboard_cache_ttl_playwright.py](tests/test_dashboard_cache_ttl_playwright.py)
- [tests/test_proxy_cache_ttl_metrics.py](tests/test_proxy_cache_ttl_metrics.py)
- [tests/test_proxy_dashboard_stats_cache.py](tests/test_proxy_dashboard_stats_cache.py)
- [tests/test_proxy_project_savings.py](tests/test_proxy_project_savings.py)
- [tests/test_proxy_savings_history.py](tests/test_proxy_savings_history.py)
- [tests/test_proxy_telemetry_env.py](tests/test_proxy_telemetry_env.py)
- [tests/test_telemetry.py](tests/test_telemetry.py)
- [tests/test_telemetry_context.py](tests/test_telemetry_context.py)
- [tests/test_telemetry_warning.py](tests/test_telemetry_warning.py)
- [wiki/getting-started.md](wiki/getting-started.md)

</details>



Headroom provides a comprehensive observability stack designed to track token savings, monitor system performance, and offer deep visibility into the LLM transformation pipeline. This system is composed of several integrated components that operate within the proxy server and transform pipeline, capturing rich telemetry that can be consumed locally or exported to external monitoring and tracing solutions.

## High-Level Architecture

The observability subsystem in Headroom centers around four main pillars located primarily within the proxy process and the transformation layer. These components collaboratively gather metrics, track savings, and enable tracing for both real-time and historical analysis. They also enable anonymous aggregate telemetry reporting to improve Headroom as a product.

### Observability Data Flow

```mermaid
graph TD
    subgraph "Headroom Proxy Process [headroom/proxy/server.py]"
        P_SRV["Proxy Server (FastAPI)"]
        P_MET["PrometheusMetrics [headroom/proxy/prometheus_metrics.py]"]
        P_SAV["SavingsTracker [headroom/proxy/savings_tracker.py]"]
        P_BEA["TelemetryBeacon [headroom/telemetry/beacon.py]"]
        P_CST["CostTracker [headroom/proxy/cost.py]"]
    end

    subgraph "Transformation Layer"
        T_PIP["TransformPipeline [headroom/core.py]"]
        T_CTR["ContentRouter [headroom/transforms/content_router.py]"]
        T_OTEL["HeadroomOtelMetrics [headroom/observability.py]"]
    end

    subgraph "External Sinks"
        E_PROM["Prometheus / Grafana"]
        E_LF["Langfuse (Tracing)"]
        E_OTLP["OTLP Collector"]
        E_SUPA["Supabase (Anon Telemetry)"]
    end

    T_PIP -->|"record_request()"| P_MET
    T_PIP -->|"span events"| E_LF
    T_CTR -->|"strategy usage"| P_MET
    P_MET -->|"/metrics"| E_PROM
    P_MET -->|"record_compression_savings()"| P_SAV
    P_MET -->|"export"| T_OTEL
    T_OTEL -->|"gRPC/HTTP"| E_OTLP
    P_SAV -->|"JSON persistence"| P_DISK[(".headroom/proxy_savings.json")]
    P_BEA -->|"POST /rest/v1/proxy_telemetry_v2"| E_SUPA
    P_CST -->|"pricing metadata"| P_SAV
```

This architecture ensures that metrics and logs about request counts, token efficiency, latency, and compression strategies flow from the `TransformPipeline` through to Prometheus and OpenTelemetry exporters, while savings data persist locally and anonymized telemetry data is securely sent to a central analytics service.

**Sources:**
[headroom/proxy/prometheus_metrics.py:69-78](), [headroom/proxy/savings_tracker.py:1-6](), [headroom/proxy/prometheus_metrics.py:109-118](), [headroom/proxy/cost.py:1-7]()

---

## Dashboard & Savings Tracker

Headroom includes a native web dashboard accessible via the proxy server for visualizing token savings and transformation activities in near real-time.

- **SavingsTracker**: Maintains durable records of cumulative proxy compression savings plus a canonical display session window [headroom/proxy/savings_tracker.py:1-6](). It persists data to a local JSON file, typically `.headroom/proxy_savings.json` [headroom/proxy/savings_tracker.py:28-30](). It handles multiple rollups including lifetime totals, session statistics, and historical aggregates [headroom/proxy/savings_tracker.py:112-145]().
- **Cost Estimation**: Integrates with the `litellm` package to resolve model names to pricing metadata and estimate cost savings in USD based on input tokens saved [headroom/proxy/savings_tracker.py:198-215](). It also calculates savings from prefix caching based on provider-specific discount multipliers [headroom/proxy/cost.py:48-69]().
- **Live Transformation Feed**: Provides a dynamic feed of compression operations rendered with Alpine.js and HTMX [headroom/dashboard/templates/dashboard.html:8-9](). The dashboard supports "Session" and "Historical" view modes to track efficiency over time [headroom/dashboard/templates/dashboard.html:115-126]().
- **Project Attribution**: Supports per-project savings tracking using the `X-Headroom-Project` header, allowing the `SavingsTracker` to aggregate statistics for different repositories or applications [headroom/proxy/project_context.py:57-61](), [headroom/proxy/savings_tracker.py:101-110]().

For detailed information on the dashboard features, configuration, and persistence mechanisms, see [Dashboard & Savings Tracker](#13.1).

**Sources:**
[headroom/proxy/savings_tracker.py:1-40](), [headroom/proxy/cost.py:112-132](), [headroom/dashboard/templates/dashboard.html:1-126](), [headroom/proxy/project_context.py:57-61]()

---

## Prometheus, OTel & Langfuse

Headroom is designed to fit seamlessly into modern DevOps environments by exposing comprehensive instrumentation and tracing interfaces.

### Metrics & Tracing Systems

| System | Implementation | Purpose |
| :--- | :--- | :--- |
| **Prometheus** | `PrometheusMetrics` | Collects rich metrics including request counts by provider/model, token usage, latency (min/max/avg), TTFB, and per-strategy compression success [headroom/proxy/prometheus_metrics.py:82-165](). |
| **OpenTelemetry** | `HeadroomOtelMetrics` | Exports counters and histograms in OTLP format [headroom/proxy/prometheus_metrics.py:19-25](). |
| **Langfuse** | `LangfuseTracingConfig` | Implements distributed tracing for the `TransformPipeline` to provide detailed insight into transformation states. |

### Anonymous Telemetry Beacon

The `TelemetryBeacon` is a privacy-conscious client that periodically reports anonymized aggregate statistics. It derives deployment context such as:
- **install_mode**: Classifies deployment as `persistent`, `on_demand`, or `wrapped` (spawned by `headroom wrap`) [headroom/telemetry/context.py:67-78]().
- **headroom_stack**: Identifies how Headroom is invoked (e.g., `wrap_claude`, `proxy`) [headroom/telemetry/context.py:102-114]().

The beacon respects the `HEADROOM_TELEMETRY=off` environment variable and displays a warning in the dashboard when enabled [headroom/dashboard/templates/dashboard.html:127-138]().

For full implementation details, configuration options, and opt-out instructions, see [Prometheus, OTel & Langfuse](#13.2).

**Sources:**
[headroom/proxy/prometheus_metrics.py:69-172](), [headroom/telemetry/context.py:1-114](), [headroom/dashboard/templates/dashboard.html:127-138]()

---

## Code Entity Mapping

The following diagram aligns the natural language observability components to their implementing classes and logic in the codebase:

```mermaid
classDiagram
    class PrometheusMetrics {
        +requests_total: int
        +tokens_saved_total: int
        +compressions_by_strategy: dict
        +record_request()
        +record_stack(stack_name)
    }
    class SavingsTracker {
        +path: str
        +record_compression_savings()
        +snapshot()
        +record_request(model, tokens_saved, project)
    }
    class TelemetryContext {
        +detect_install_mode()
        +detect_stack()
        +normalize_stack()
    }
    class CostTracker {
        +record_tokens(model, tokens_saved, tokens_sent)
        +stats()
    }

    PrometheusMetrics --> SavingsTracker : updates durable savings [headroom/proxy/prometheus_metrics.py:74]
    PrometheusMetrics --> CostTracker : uses for pricing metadata [headroom/proxy/prometheus_metrics.py:75]
    PrometheusMetrics --> TelemetryContext : uses for labeling [headroom/telemetry/context.py:102]
    CostTracker --> SavingsTracker : provides cost estimation [headroom/proxy/cost.py:144-155]
```

**Sources:**
[headroom/proxy/prometheus_metrics.py:69-99](), [headroom/proxy/savings_tracker.py:112-145](), [headroom/telemetry/context.py:102-114](), [headroom/proxy/cost.py:141-159]()

---

For in-depth technical documentation covering the specifics of each observability component, refer to the following child pages:

- [Dashboard & Savings Tracker](#13.1) — Details on the web dashboard UI implementation, session and history rollups, API endpoints, CSV export, and the live transformation feed.
- [Prometheus, OTel & Langfuse](#13.2) — Comprehensive coverage of Prometheus metrics counters and histograms, OpenTelemetry OTLP export paths, Langfuse distributed tracing integration, and the TelemetryBeacon configuration and behavior.

---


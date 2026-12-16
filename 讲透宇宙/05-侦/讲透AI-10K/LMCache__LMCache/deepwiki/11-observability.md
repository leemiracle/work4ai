<!-- source: DeepWiki mcp.deepwiki.com · repo LMCache/LMCache · page 11 Observability · fetched 2026-11-19 -->

# Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.buildkite/k3_tests/multiprocess/scripts/workloads/vllm/lazy-offload.sh](.buildkite/k3_tests/multiprocess/scripts/workloads/vllm/lazy-offload.sh)
- [.claude/skills/lmcache-p2p-diagnose/references/decision-tree.md](.claude/skills/lmcache-p2p-diagnose/references/decision-tree.md)
- [.claude/skills/lmcache-p2p-test/references/metrics.md](.claude/skills/lmcache-p2p-test/references/metrics.md)
- [.github/scripts/run-cpu-e2e-validation.sh](.github/scripts/run-cpu-e2e-validation.sh)
- [docs/source/mp/http_api.rst](docs/source/mp/http_api.rst)
- [lmcache/v1/common/metrics/metrics.py](lmcache/v1/common/metrics/metrics.py)
- [lmcache/v1/multiprocess/http_apis/common/metrics_api.py](lmcache/v1/multiprocess/http_apis/common/metrics_api.py)

</details>



This page provides an overview of metrics, events, tracing, and debugging tooling across the multiprocess (MP) server and coordinator in LMCache. LMCache incorporates comprehensive observability across both the MP cache server and the coordinator service, supporting telemetry export via OpenTelemetry and Prometheus. Components emit metrics and telemetry through centralized initialization and event-driven subscriber pipelines [lmcache/v1/mp_coordinator/observability.py:66-88](), [docs/source/mp/observability/metrics.rst:1-43]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        MPCacheServer["MPCacheServer"]
        MPCoordinatorConfig["MPCoordinatorConfig"]
        EventBus["lmcache.v1.mp_observability.event_bus.EventBus"]
        init_otel_metrics["lmcache.v1.mp_observability.otel_init.init_otel_metrics"]
        L1Manager["lmcache.v1.distributed.l1_manager.L1Manager"]
        StorageManager["lmcache.v1.distributed.storage_manager.DistributedStorageManager"]
    end

    subgraph "Telemetry Sinks"
        MetricsApi["lmcache.v1.multiprocess.http_apis.common.metrics_api.get_metrics"]
        OTelExporter["OpenTelemetry Exporter"]
    end

    MPCacheServer --> EventBus
    MPCoordinatorConfig --> init_otel_metrics
    L1Manager --> EventBus
    StorageManager --> EventBus
    EventBus --> OTelExporter
    MetricsApi --> OTelExporter
```
Sources: [lmcache/v1/mp_coordinator/observability.py:66-88](), [lmcache/v1/mp_observability/otel_init.py:30-50](), [lmcache/v1/multiprocess/http_apis/common/metrics_api.py:11-18]()

---

## 11.1 Metrics and Telemetry

Metrics are collected via OpenTelemetry and exposed to Prometheus either via pull mode (embedded `/metrics` endpoint handled by `get_metrics` in `lmcache.v1.multiprocess.http_apis.common.metrics_api`) or push mode (via an OTLP collector). All MP metrics carry the `lmcache_mp.` prefix, while coordinator metrics use `lmcache_coordinator.` [docs/source/mp/observability/metrics.rst:38-42](), [lmcache/v1/mp_coordinator/observability.py:63](), [lmcache/v1/multiprocess/http_apis/common/metrics_api.py:11-18]().

For detailed configuration, metric specifications, subscribers, and Grafana dashboards, see [Metrics and Telemetry](#11.1).

Sources: [docs/source/mp/observability/metrics.rst:1-43](), [lmcache/v1/mp_coordinator/observability.py:63-88](), [lmcache/v1/multiprocess/http_apis/common/metrics_api.py:11-18]()

---

## 11.2 Event Bus and Tracing

The asynchronous `EventBus` delivers typed `Event` objects from core components like `L1Manager` and `StorageManager` to subscribers that handle logging and OpenTelemetry trace generation [docs/design/v1/mp_observability/METRICS.md:8-13](), [lmcache/v1/mp_observability/event_bus.py](). Traces capture end-to-end request latency profiles and transfer timelines.

For detailed event models, log subscribers, and trace CLI workflows, see [Event Bus and Tracing](#11.2).

Sources: [lmcache/v1/mp_observability/event_bus.py:1-50](), [docs/design/v1/mp_observability/METRICS.md:5-15]()

---

## 11.3 Profiling and Debugging Tools

LMCache includes specialized diagnostic tools such as `FlameProfiler`, the `lmcache tool flamegraph` command, memory garbage collection monitors, status viewers (`mp_status_viewer`), transfer channel benchmarks, and cache simulators to assist operators in diagnosing performance bottlenecks and memory behavior.

For detailed usage guidelines on debugging utilities, see [Profiling and Debugging Tools](#11.3).

Sources: [examples/observability/README.md:1-40]()

---

### Observability Component Mapping Diagram

```mermaid
graph LR
    subgraph "System Names"
        CoordMetrics["Coordinator Metrics"]
        ServerMetrics["Server Metrics"]
        Tracing["Tracing Subsystem"]
    end

    subgraph "Code Entities"
        init_coordinator_metrics["lmcache.v1.mp_coordinator.observability.init_coordinator_metrics"]
        KeyDirectory["lmcache.v1.mp_coordinator.views.key_directory.KeyDirectory"]
        EventBus["lmcache.v1.mp_observability.event_bus.EventBus"]
        MetricsApi["lmcache.v1.multiprocess.http_apis.common.metrics_api.get_metrics"]
    end

    KeyDirectory --> init_coordinator_metrics
    init_coordinator_metrics --> CoordMetrics
    EventBus --> ServerMetrics
    EventBus --> Tracing
    MetricsApi --> ServerMetrics
```
Sources: [lmcache/v1/mp_coordinator/observability.py:66-88](), [lmcache/v1/mp_coordinator/views/key_directory.py:47-51](), [lmcache/v1/multiprocess/http_apis/common/metrics_api.py:11-18]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/rl-insight · page 5 Online Monitoring Stack · fetched 2026-11-22 -->

# Online Monitoring Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/monitor/quick_start.md](docs/monitor/quick_start.md)
- [rl_insight/__init__.py](rl_insight/__init__.py)
- [rl_insight/cli.py](rl_insight/cli.py)
- [rl_insight/server/commands.py](rl_insight/server/commands.py)
- [tests/monitor/ut/test_server_commands.py](tests/monitor/ut/test_server_commands.py)

</details>



The Online Monitoring subsystem provides a real-time observability stack for reinforcement learning training, complementing the offline analysis pipeline. While the offline pipeline focuses on post-hoc performance tuning via trace files, the online monitoring system allows developers to observe live training metrics and distributed traces across a cluster using Prometheus, Tempo, and Grafana [README.md:20-28]().

### System Overview

The subsystem is divided into eight primary functional layers:
1.  **Observability Stack (Server Side)**: A standalone infrastructure managed via the `rl-insight server` CLI [rl_insight/cli.py:61-64](), providing user-managed binary installation and runtime management for monitoring services.
2.  **Training-Side Monitoring API**: A Python API used within training scripts (`rl_insight/api.py`) to emit counters, gauges, histograms, and RL state spans [README.md:93-104]().
3.  **Client Backends (Ray and Push)**: Pluggable backends (`rl_insight/client/`) that route training telemetry either through a detached Ray actor hub or directly via in-process push sinks and Prometheus pollers [README.md:158]().
4.  **Hardware Monitoring**: Integration with `node_exporter` and MindCluster NPU Exporters to ingest CPU and Ascend NPU metrics into Grafana [README.md:26]().
5.  **Grafana Dashboards and Metric Namespaces**: Bundled dashboards, data source provisioning, and specialized metric namespaces [README.md:27]().
6.  **Agent Loop Trajectory Protocol**: Framework-independent trajectory and agent step protocols (`rl_insight/agent_loop.py`) for complex multi-turn workflows [rl_insight/__init__.py:54]().
7.  **Containerized Deployment (Docker)**: Docker container definitions (`docker/Dockerfile`) and smoke test workflows for containerized runtime environments [README.md:69]().
8.  **Framework Integrations (verl, verl-omni, slime)**: Integration guides and wiring for training frameworks to stream metrics and trace data [README.md:59-61]().

### Architecture and Data Flow

The monitoring architecture utilizes Ray or push backends to decouple training workers from observability backends, ensuring that slow network I/O does not block the high-performance training loop. The system relies on a `MonitorHubActor` or push sinks as central telemetry collectors.

The following diagram illustrates the relationship between training processes, collection clients, and the server-side stack, bridging natural language concepts to code entities:

Title: Online Monitoring Component Interaction
```mermaid
graph TD
    subgraph "RL Workload Cluster"
        A1["A1_Trainer_Worker /rl_insight/api.py"] -- "metric_count() / trace_op()" --> B["MonitorRayClient /rl_insight/client/ray_monitor_client.py"]
        A2["A2_Rollout_Worker /rl_insight/api.py"] -- "metric_count() / trace_op()" --> B
        B -- "Ray Remote Call" --> C["MonitorHubActor /rl_insight/client/collector/ray_monitor_hub.py"]
    end

    subgraph "Observability Stack Managed Processes"
        C -- "HTTP /metrics" --> D["Prometheus"]
        C -- "OTLP/HTTP" --> E["Tempo"]
        D -- "Query" --> F["Grafana"]
        E -- "Query" --> F
    end

    subgraph "CLI Management"
        G["rl-insight server install /rl_insight/cli.py"] -- "ServiceInstaller" --> H["~/.rl-insight/services"]
        I["rl-insight server start /rl_insight/cli.py"] -- "LocalServiceRuntime" --> D
        I -- "LocalServiceRuntime" --> E
        I -- "LocalServiceRuntime" --> F
    end
```
Sources: [rl_insight/cli.py:61-64](), [README.md:20-28]()

---

### 5.1 Observability Stack (Server Side)

The server-side stack is managed via the `rl-insight server` CLI commands implemented around `ServerCommands` [rl_insight/cli.py:25](). It prioritizes local binary management over Docker for deployment on restricted Linux clusters.

The server CLI supports installing managed binaries (`server install`), starting the background monitoring stack (`server start`), stopping services (`server stop`), and adding Prometheus scrape targets (`server targets add`) [rl_insight/cli.py:61-149](). Runtime staging handles provisioning bundled Grafana dashboards and data source configs automatically [README.md:83-87]().

For full details on CLI commands, service catalogs, configuration schemas (`config.yaml`), and server installation workflows, see [Observability Stack (Server Side)](#5.1).

Sources: [rl_insight/cli.py:25](), [rl_insight/cli.py:61-149](), [README.md:83-87]()

---

### 5.2 Training-Side Monitoring API

The training-side API (`rl_insight/api.py`) provides high-level instrumentation functions designed to be plug-and-play with distributed training frameworks. It exposes initialization helpers (`init`, `finish`), metric emission methods (`metric_count`, `metric_gauge`, `metric_histogram`, `metric_log`), and trace context managers or decorators (`trace_state`, `trace_span`, `trace_op`) [README.md:95-104]().

Public symbols are lazy-loaded via `rl_insight/__init__.py` to ensure that core CLI commands and server operations can start without importing heavyweight training-side dependencies like Ray or OpenTelemetry [rl_insight/__init__.py:17-19]().

For details on API implementation, context managers, and lane semantics, see [Training-Side Monitoring API](#5.2).

Title: Training API Entity Map
```mermaid
classDiagram
    class "_MonitorState" {
        +bool enabled
        +Any client
        +DictConfig conf
    }
    class "MonitorRayClient" {
        +apply_event(dict event)
    }
    class "MonitorHubActor" {
        +apply_event(dict event)
        +MetricRegistry registry
        +OpenTelemetryTraceCollector tracer
    }
    class "insight_api" {
        +init()
        +metric_count()
        +metric_log()
        +trace_state()
        +trace_span()
    }

    insight_api ..> "_MonitorState" : "uses"
    _MonitorState --> "MonitorRayClient" : "holds"
    MonitorRayClient ..> "MonitorHubActor" : "Ray RPC"
    MonitorHubActor --> "MetricRegistry" : "manages"
```
Sources: [rl_insight/__init__.py:17-19]()

---

### 5.3 Hardware Monitoring (CPU and NPU Exporters)

RL-Insight integrates external hardware metrics exporters to provide visibility into cluster-level resource utilization across compute nodes [README.md:26](). 

Supported exporters include `node_exporter` (default port `9100`) for CPU, memory, and disk telemetry, and the MindCluster NPU Exporter (default port `8082`) for Ascend NPU utilization, memory, and thermal metrics [README.md:26](). Targets are registered via `rl-insight server targets add`, which updates Prometheus `file_sd` scrape configurations [rl_insight/cli.py:134-149]().

For installation guides, target file schemas (`cpu_targets.yaml`), and verification workflows, see [Hardware Monitoring (CPU and NPU Exporters)](#5.3).

Sources: [rl_insight/cli.py:134-149](), [README.md:26]()

---

### 5.4 Grafana Dashboards and Metric Namespaces

RL-Insight bundles pre-configured Grafana dashboards (`verl/`, `verl-omni/`, `agent_loop_trajectory/`, `quick_start_demo/`) provisioned automatically via data source providers and runtime staging into `~/.rl-insight/runtime/dashboards` [README.md:27](), [docs/monitor/quick_start.md:144-148]().

The monitoring stack distinguishes framework signals (`rl_insight_monitor_`), vLLM engine metrics (`vllm:`), and SGLang engine metrics (`sglang:`), utilizing state-timeline panels and TraceQL queries for distributed RL state transitions and latency analysis.

For dashboard provisioning details, folder structures, and variable configurations, see [Grafana Dashboards and Metric Namespaces](#5.4).

Sources: [README.md:20-28](), [docs/monitor/quick_start.md:144-148]()

---

### 5.5 Agent Loop Trajectory Protocol

The framework-independent Agent Loop protocol (`rl_insight/agent_loop.py`) provides high-level trajectory tracking for multi-turn agentic workloads [rl_insight/__init__.py:54](). 

It captures session identities (`project`, `experiment_name`, `sample`, `session`, `traj`, `uid`, `session_id`, `global_steps`), records terminal properties upon `session.finish()`, and enforces the `agent_step` span contract to derive lanes and emit hierarchical metrics visualized via nested Repeat rows in Grafana.

For protocol specifications, code boundaries, and schema definitions, see [Agent Loop Trajectory Protocol](#5.5).

Sources: [rl_insight/__init__.py:54]()

---

### 5.6 Containerized Deployment (Docker)

RL-Insight provides containerized packaging via `docker/Dockerfile` and associated entrypoint scripts to run the monitoring stack seamlessly within containerized environments [README.md:69]().

The container image utilizes a slim Python base image, integrates `tini` as an init process, executes `rl-insight server install` during build time, and uses `docker/entrypoint.py` for clean signal mapping and `docker/healthcheck.py` for container health probes.

For details on container builds, exposed ports, volume mapping, and smoke test execution, see [Containerized Deployment (Docker)](#5.6).

Sources: [README.md:69]()

---

### 5.7 Client Backends: Ray and Push

RL-Insight supports pluggable telemetry backends through the `MonitorClient` base interface under `rl_insight/client/`. 

Developers can select between the distributed Ray backend (`ray_monitor_client.py` communicating with `collector/ray_monitor_hub.py`) or the in-process push backend (`client/push/` featuring `PushMonitorClient`, stream routing, `PrometheusPoller`, environment tag collection, and OTLP/logging sinks) configured via `MonitorBackend` [README.md:158]().

For details on backend selection, event mapping, sink routing, and unit test suites, see [Client Backends: Ray and Push](#5.7).

Sources: [README.md:158]()

---

### 5.8 Framework Integrations (verl, verl-omni, slime)

Training frameworks like `verl`, `verl-omni`, and `slime` integrate RL-Insight instrumentation directly into their trainers to emit standardized metrics and trace spans [README.md:59-61](). 

These integrations configure TransferQueue, vLLM, and SGLang engines to expose performance telemetry, ensuring smooth out-of-the-box compatibility with bundled Grafana dashboards.

For details on wiring training loops, expected metric/trace naming conventions, and engine monitoring, see [Framework Integrations (verl, verl-omni, slime)](#5.8).

Sources: [README.md:59-61]()

---


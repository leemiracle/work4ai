<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/rl-insight · page 11 Glossary · fetched 2026-11-22 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/index.rst](docs/index.rst)
- [docs/monitor/metric-name-catalog.md](docs/monitor/metric-name-catalog.md)
- [docs/monitor/quick_start.md](docs/monitor/quick_start.md)
- [recipe/utils/schema.py](recipe/utils/schema.py)
- [rl_insight/api.py](rl_insight/api.py)
- [rl_insight/utils/__init__.py](rl_insight/utils/__init__.py)
- [rl_insight/utils/constants.py](rl_insight/utils/constants.py)
- [rl_insight/utils/monitor_config_loader.py](rl_insight/utils/monitor_config_loader.py)
- [tests/monitor/ut/test_api.py](tests/monitor/ut/test_api.py)
- [tests/monitor/ut/test_server_http_api.py](tests/monitor/ut/test_server_http_api.py)
- [tests/monitor/ut/utils/test_monitor_config_loader.py](tests/monitor/ut/utils/test_monitor_config_loader.py)

</details>



## Purpose and Scope

This page provides technical definitions for codebase-specific terms, architectural abstractions, configuration keys, and domain concepts used throughout the RL-Insight codebase (`https://github.com/verl-project/rl-insight`). It serves as a comprehensive reference mapping natural language concepts to concrete code entities, classes, functions, and files across both the online monitoring stack (`rl_insight/`) and the offline recipe analysis pipeline (`recipe/`).

---

## 1. RL-Insight Architecture Terms

RL-Insight is structured around two distinct operational subsystems: an online monitoring stack operating in live training processes via `rl_insight/`, and an offline performance analysis pipeline operating on raw profiler outputs via `recipe/`.

*   **OfflineInsightPipeline**: The high-level orchestration engine for offline trace analysis (`[recipe/pipeline/offline_insight_pipeline.py:1-50]()`), coordinating parsers, data validation, and visualizers.
*   **General Insight Pipeline**: The decoupled data collection and analysis paradigm where telemetry or profiler files are ingested independently from interactive rendering or metrics scraping (`[recipe/perf_analysis/degradation/README.md:29-36]()`).
*   **DataMap**: A `TypedDict` mapping an execution rank and role to its raw profiler file path (`[recipe/utils/schema.py:19-24]()`).
*   **EventRow**: The standardized data structure representing a single performance event across timeline parsers (`[recipe/utils/schema.py:26-35]()`).

Sources: `recipe/utils/schema.py:19-35`, `recipe/perf_analysis/degradation/README.md:29-36`, `recipe/pipeline/offline_insight_pipeline.py:1-50`

---

## 2. Recipe Terms

The offline analysis subsystem ingests profiler files from various hardware backends (Ascend NPU, NVIDIA GPU, PyTorch profiler) and MoE expert load dumps.

*   **MSTX**: Huawei Ascend NPU profiling extensions (`MstxClusterParser` in `[recipe/parser/mstx_parser.py:1-40]()`) that extract rank metadata, metadata roles, and Overlap Analysis from `trace_view.json`.
*   **NVTX**: NVIDIA Tools Extension (`NvtxClusterParser` in `[recipe/parser/nvtx_parser.py:1-40]()`) parsing JSONL event streams (`worker_process_*.jsonl`), StringIds, and synchronization markers.
*   **GMM**: Mixture of Experts (MoE) expert load analysis (`GmmParser` in `[recipe/parser/gmm_parser.py:1-40]()` and `GmmVisualizer` in `[recipe/visualizer/gmm_visualizer.py:1-40]()`), which ingests `group_list.pt` tensors under `dump_tensor_data` to generate expert load heatmaps (`[recipe/utils/schema.py:37-44]()`).
*   **MemoryClusterParser**: A specialized parser (`[recipe/parser/memory_parser.py:1-40]()`) ingesting `operator_memory.csv` and `trace_view.json` via `ijson` streaming and bisect call-stack indexing.
*   **MemoryEventRow**: A specialized `TypedDict` capturing memory allocation/deallocation metrics, call stacks, sizes, and active/reserved/allocated memory totals (`[recipe/utils/schema.py:75-116]()`).
*   **CS_POOL / CS_IDX**: Call-stack deduplication structures used by `MemoryVisualizer` (`[recipe/visualizer/memory_visualizer.py:1-50]()`) to compress duplicate call stacks and reduce generated HTML file sizes.
*   **DataEnum**: Enumeration values validating dataset schemas across parsing and verification rules (`[recipe/data/validation.py:1-30]()`).
*   **AppConfig / ConfigLoader / presets**: Configuration management classes using OmegaConf (`[recipe/config/config.py:1-50]()`, `[recipe/config/config_loader.py:1-50]()`) backed by YAML presets (`timeline.yaml`, `heatmap.yaml`, `memory.yaml`).

### Parser Abstraction Mapping

```mermaid
graph TD
    "Natural_Language_Parser" --> A["CLUSTER_PARSER_REGISTRY"]
    A --> B["get_cluster_parser_cls()"]
    B --> C["MstxClusterParser"]
    B --> D["TorchClusterParser"]
    B --> E["NvtxClusterParser"]
    B --> F["GmmParser"]
    B --> G["MemoryClusterParser"]
    
    C --> H["allocate_prof_data()"]
    C --> I["parse_analysis_data()"]
    D --> H
    D --> I
    E --> H
    E --> I
    F --> H
    F --> I
    G --> H
    G --> I

    style A font-family:monospace
    style B font-family:monospace
    style C font-family:monospace
    style D font-family:monospace
    style E font-family:monospace
    style F font-family:monospace
    style G font-family:monospace
    style H font-family:monospace
    style I font-family:monospace
```

Sources: `recipe/utils/schema.py:37-116`, `recipe/config/config.py:1-50`, `recipe/config/config_loader.py:1-50`, `recipe/parser/parser.py:1-50`, `recipe/parser/mstx_parser.py:1-40`, `recipe/parser/torch_parser.py:1-40`, `recipe/parser/nvtx_parser.py:1-40`, `recipe/parser/gmm_parser.py:1-40`, `recipe/parser/memory_parser.py:1-40`, `recipe/visualizer/gmm_visualizer.py:1-40`, `recipe/visualizer/memory_visualizer.py:1-50`

---

## 3. Monitoring Terms

The online monitoring subsystem enables real-time metric collection, tracing, and agent loop telemetry.

*   **_MonitorState**: A per-process singleton holding the current monitoring configuration and client instances, initialized via `insight.init()` (`[rl_insight/api.py:56-76]()`).
*   **MonitorEventKind**: Enum defining event kinds (`COUNTER`, `GAUGE`, `HISTOGRAM`, `TRACE`) sent through monitor collectors (`[rl_insight/utils/constants.py:71-78]()`).
*   **MonitorEnv**: Environment variable container defining constants like `RL_INSIGHT_SERVER_URL` (`[rl_insight/utils/constants.py:47-53]()`).
*   **lane / state_lane_id**: A canonical lane identifier grouping related traces in Grafana (`[rl_insight/api.py:56-105]()`).
*   **trace_state**: Context manager recording named RL state intervals and emitting trace spans (`[rl_insight/api.py:56-105]()`).
*   **trace_op**: Decorator for synchronous or asynchronous functions to emit duration spans per call (`[rl_insight/api.py:56-105]()`).
*   **trace_span**: Function reporting a completed trace span directly with timestamps in nanoseconds (`[rl_insight/api.py:56-105]()`).
*   **MetricRegistry**: Manages and exposes Prometheus counters, gauges, and histograms (`[rl_insight/utils/prometheus_utils.py:1-50]()`).
*   **PrometheusTargetStore**: Manages Prometheus scrape targets written to a `file_sd` discovery file (`[rl_insight/utils/constants.py:89-110]()`).
*   **file_sd**: Prometheus file-based service discovery mechanism (`[rl_insight/utils/constants.py:89-110]()`).
*   **OTLP**: OpenTelemetry Line Protocol for exporting telemetry data to backends like Tempo (`[rl_insight/utils/__init__.py:1-30]()`).
*   **Tempo**: High-volume distributed tracing backend used by RL-Insight for trace storage and query.
*   **TraceQL**: Query language used in Grafana Tempo to filter traces by attributes and span names.

Sources: `rl_insight/api.py:56-105`, `rl_insight/utils/constants.py:47-110`, `rl_insight/utils/prometheus_utils.py:1-50`, `rl_insight/utils/__init__.py:1-30`

---

## 4. Client Backend Terms

Client backends determine how training telemetry events are dispatched from training processes to downstream sinks or aggregators.

*   **ray vs push**: The dual monitoring backend architecture (`[rl_insight/utils/constants.py:64-68]()`). `ray` routes events through a detached Ray actor hub (`RLInsightMonitorHub`), while `push` routes events directly in-process through configured sinks.
*   **PushMonitorClient**: The client backend class (`[rl_insight/client/push/client.py:1-50]()`) that maps incoming monitor events to sink method calls and fans them out by data stream.
*   **PushSink**: Base interface for push-based telemetry sinks (`[rl_insight/client/push/sinks/base.py:1-30]()`).
*   **stream routing**: Mechanism in `PushMonitorClient` that routes events into specific logical streams (`metric`, `trace`, `rollout`) based on sink subscriptions (`[rl_insight/client/push/client.py:1-50]()`).
*   **PrometheusPoller**: Component that polls Prometheus metrics and pushes translated engine metrics into push sinks (`[rl_insight/client/push/poller.py:1-50]()`).

### Client Backend Routing Mapping

```mermaid
graph TD
    "MonitorClient_Factory" --> A["create_monitor_client()"]
    A --> B["MonitorBackend.RAY"]
    A --> C["MonitorBackend.PUSH"]
    B --> D["MonitorRayClient"]
    C --> E["PushMonitorClient"]
    E --> F["_route_metric()"]
    E --> G["_route_trace()"]
    E --> H["emit_rollout()"]
    F --> I["PushSink"]
    G --> I
    H --> I

    style A font-family:monospace
    style B font-family:monospace
    style C font-family:monospace
    style D font-family:monospace
    style E font-family:monospace
    style F font-family:monospace
    style G font-family:monospace
    style H font-family:monospace
    style I font-family:monospace
```

Sources: `rl_insight/utils/constants.py:64-68`, `rl_insight/client/push/client.py:1-50`, `rl_insight/client/push/sinks/base.py:1-30`, `rl_insight/client/push/poller.py:1-50`

---

## 5. Server Terms

*   **ServiceInstaller**: Component responsible for downloading and installing local binaries for Prometheus, Tempo, and Grafana (`[rl_insight/server/installer.py:1-50]()`).
*   **LocalServiceRuntime**: Manages the lifecycle (start, stop, status) of local monitoring services and stages Grafana dashboards (`[rl_insight/server/runtime.py:1-50]()`).
*   **SPECS**: Dictionary within `ServiceCatalog` defining managed service configurations and version requirements (`[rl_insight/server/service_catalog.py:1-50]()`).
*   **install root**: Directory (`~/.rl-insight/services`) where service binaries and configurations are housed (`[docs/monitor/quick_start.md:27-33]()`).
*   **targets add**: CLI subcommand (`rl-insight server targets add`) used to register new Prometheus scrape targets with the server (`[rl_insight/cli.py:1-50]()`).

### Server Management Mapping

```mermaid
graph TD
    "CLI_rl-insight_server" --> CMD["ServerCommands"]
    CMD --> INST["ServiceInstaller"]
    CMD --> MGR["ServerServiceManager"]
    MGR --> RUN["LocalServiceRuntime"]
    MGR --> CAT["ServiceCatalog"]
    CAT --> SPC["SPECS"]
    RUN --> REN["_render_prometheus_config()"]
    REN --> DAT["PrometheusTargetStore"]

    style CMD font-family:monospace
    style INST font-family:monospace
    style MGR font-family:monospace
    style RUN font-family:monospace
    style CAT font-family:monospace
    style SPC font-family:monospace
    style REN font-family:monospace
    style DAT font-family:monospace
```

Sources: `rl_insight/cli.py:1-50`, `rl_insight/server/installer.py:1-50`, `rl_insight/server/runtime.py:1-50`, `rl_insight/server/service_catalog.py:1-50`, `docs/monitor/quick_start.md:27-33`

---

## 6. Docker and Hardware Terms

*   **Docker terms**: Includes `Dockerfile` setup, `tini` signal handling, `entrypoint.py` signal mapping, and `healthcheck.py` service status probes (`[docker/Dockerfile:1-30]()`, `[docker/healthcheck.py:1-30]()`).
*   **Hardware terms**: Refers to host CPU and Ascend NPU hardware resources monitored via `node_exporter` (port `9100`) and MindCluster NPU Exporter (port `8082`) (`[README.md:26-28]()`, `[docs/monitor/hardware/index.md:1-20]()`).

Sources: `docker/Dockerfile:1-30`, `docker/healthcheck.py:1-30`, `README.md:26-28`, `docs/monitor/hardware/index.md:1-20`

---

## 7. Agent Loop Terms

*   **agent_loop_session**: Context function creating an immutable session identity and start timestamp (`[rl_insight/agent_loop.py:1-50]()`).
*   **agent_step span**: Trace span representing a single step or turn within an agent trajectory.
*   **session.finish()**: Method finalizing an agent session, emitting metrics and the top-level `agent_session` span (`[rl_insight/agent_loop.py:1-50]()`).

Sources: `rl_insight/agent_loop.py:1-50`

---

## 8. Framework Integration Terms

*   **verl**: Reinforcement learning framework integrated with RL-Insight for trainer, rollout, and engine metrics (`[README.md:39-47]()`, `[docs/monitor/metric-name-catalog.md:1-20]()`).
*   **verl-omni**: Multimodal extension of verl integrated with RL-Insight (`[README.md:57-61]()`).
*   **slime**: Training framework integration supported via bundled dashboards and metrics (`[README.md:80-88]()`).
*   **TransferQueue**: Inter-stage sample data gateway connecting rollout engines and trainers with request latency histograms (`[docs/monitor/metric-name-catalog.md:55-56]()`).

Sources: `README.md:39-88`, `docs/monitor/metric-name-catalog.md:1-56`

---

## 9. Offline Performance Degradation Analysis Terms

The `recipe/perf_analysis/degradation` module provides offline degradation detection and association capabilities.

*   **KDE baseline**: Kernel Density Estimation baseline. A statistical model trained on a set of "normal" training steps (typically 30 complete steps) to define the expected distribution of target metrics (`[recipe/perf_analysis/degradation/README.md:82-97]()`, `[.agent/skills/degradation-association-offline/references/algorithm-contract.md:45-56]()`).
*   **3-of-5 rule**: A rule used by the degradation detector to identify a sustained degradation event when at least 3 of 5 consecutive valid target points exceed the fitted normal range (`[.agent/skills/degradation-association-offline/references/algorithm-contract.md:51-54]()`).
*   **Top-25 association**: Ranking mechanism that identifies and retains up to 25 candidate metrics most strongly associated with a confirmed degradation event (`[.agent/skills/degradation-association-offline/references/algorithm-contract.md:67-69]()`).
*   **promtool tsdb dump**: Utility command used to extract raw time series data from the local Prometheus TSDB for offline analysis (`[.agent/skills/degradation-association-offline/references/algorithm-contract.md:6-8]()`).

### Degradation Analysis Algorithm Flow

```mermaid
flowchart TD
    A[Read time range and optional baseline] --> B[Dump local Prometheus TSDB]
    B --> C[Align metric samples by global training step]
    C --> D{Baseline available?}
    D -- Yes --> E[Load fixed KDE baseline]
    D -- No --> F[Train KDE baseline from 30 complete steps]
    E --> G[Detect target metric degradation (3-of-5 rule)]
    F --> G
    G --> H[Track and close degradation events]
    H --> I[Rank Top-25 associated metrics]
    I --> J[Write JSON evidence and Markdown report]
```

Sources: `recipe/perf_analysis/degradation/README.md:82-97`, `.agent/skills/degradation-association-offline/references/algorithm-contract.md:6-69`

---

## 10. CI and Contribution Terms

*   **Allowed Modules**: Codebase taxonomy for modules including online monitor (`monitor-api`, `monitor-cli`, `monitor-collector`, `monitor-server`, `monitor-config`) and offline analysis (`recipe`, `pipeline`, `parser`, `visualizer`, `data`).
*   **Allowed Types**: PR commit/title classification types enforced by CI checks (`feat`, `fix`, `refactor`, `chore`, `test`) (`[tests/special_sanity/check_pr_title.py:1-50]()`).
*   **[BREAKING]**: Flag prefix enforced by `check_pr_title.py` to denote breaking API changes (`[tests/special_sanity/check_pr_title.py:1-50]()`).

Sources: `pyproject.toml:1-30`, `tests/special_sanity/check_pr_title.py:1-50`
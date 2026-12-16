# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/index.rst](docs/index.rst)
- [docs/monitor/metric-name-catalog.md](docs/monitor/metric-name-catalog.md)
- [docs/monitor/quick_start.md](docs/monitor/quick_start.md)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



## Purpose and scope

RL-Insight is a performance insight and observability toolkit for reinforcement learning (RL) systems, with a focus on online observability for distributed training [docs/index.rst:4-5](). Its major subsystems support three complementary workflows: live monitoring of training signals, offline analysis of profiler data, and offline analysis of performance degradation using Prometheus data [README.md:20-35](). This parent page introduces how those workflows relate; see [Project Purpose and Architecture](#1.1) for the architecture overview and [Getting Started](#1.2) for installation and first-run guidance.

Sources: [docs/index.rst:4-5](), [README.md:20-35]()

## Project purpose

RL training can expose signals through different paths and at different times. Online monitoring brings training-side metrics and RL state traces together with subsystem metrics and dashboards [README.md:24-27](), while offline workflows analyze profiler files or historical monitoring data. The package metadata exposes separate console scripts for the monitor and Recipe entry points [pyproject.toml:45-47]().

Sources: [README.md:24-27](), [pyproject.toml:45-47]()

## High-level architecture

RL-Insight has an online monitoring stack and offline analysis workflows. In the online path, the Python API and subsystem metric endpoints feed monitoring services coordinated by the RL-Insight server; Prometheus, Tempo, and Grafana provide metric storage, trace storage, and dashboards [README.md:29-35](), [README.md:79-89](). In the offline paths, Recipe is the analysis entry point, and the performance degradation analyzer is a separate workflow over historical Prometheus data [pyproject.toml:45-47]().

For details on the operational modes and how collection relates to analysis, see [Project Purpose and Architecture](#1.1).

Sources: [README.md:29-35](), [README.md:79-89](), [pyproject.toml:45-47]()

### System component diagram

**RL-Insight workflows and data sources**

```mermaid
graph TD
    subgraph "RL_workload"
        Training["Training_code"]
        Subsystems["RL_subsystems"]
        Profiler["Profiler_files"]
    end

    subgraph "Online_monitoring"
        API["rl_insight_Python_API"]
        Server["rl_insight_server"]
        Prometheus["Prometheus"]
        Tempo["Tempo"]
        Grafana["Grafana"]
    end

    subgraph "Offline_analysis"
        Recipe["recipe_OfflineInsightPipeline"]
        Degradation["recipe_perf_analysis"]
        Reports["Analysis_outputs"]
    end

    Training -->|"metrics_and_traces"| API
    Subsystems -->|"metrics_endpoints"| Server
    API -->|"telemetry"| Server
    Server --> Prometheus
    Server --> Tempo
    Prometheus --> Grafana
    Tempo --> Grafana
    Profiler --> Recipe
    Recipe --> Reports
    Prometheus -->|"historical_TSDB_data"| Degradation
    Degradation --> Reports
```

Sources: [README.md:29-35](), [README.md:79-89](), [pyproject.toml:45-47]()

### Code entity mapping

This diagram connects the subsystem names used in the architecture to the repository’s package and command names. The public console-script mappings are defined in `pyproject.toml`; the online API and service names are described in the README [pyproject.toml:45-47](), [README.md:91-104]().

**Workflow names mapped to code entities**

```mermaid
graph LR
    subgraph "Online_monitoring_code"
        API["rl_insight_API"]
        Init["init"]
        Metric["metric_count_metric_gauge_metric_histogram"]
        Trace["trace_state_trace_op_trace_span"]
        CLI["rl_insight.cli:main"]
        MonitorCommand["rl-insight_server_commands"]
        Services["Prometheus_Tempo_Grafana"]
    end

    subgraph "Offline_analysis_code"
        RecipeCommand["rl-insight-recipe"]
        RecipePackage["recipe"]
        PerfAnalysis["recipe/perf_analysis"]
        ProfilerInput["Profiler_files"]
        TSDBInput["Prometheus_TSDB_data"]
    end

    API --> Init
    API --> Metric
    API --> Trace
    CLI --> MonitorCommand
    MonitorCommand --> Services
    RecipeCommand --> RecipePackage
    ProfilerInput --> RecipePackage
    TSDBInput --> PerfAnalysis
```

Sources: [pyproject.toml:45-47](), [README.md:79-104]()

## Major subsystems

| Subsystem | Mode | Role | Entry point |
|---|---|---|---|
| Recipe | Offline | Analyzes profiler data through the Recipe command-line entry point. | `rl-insight-recipe` [pyproject.toml:45-47]() |
| Online monitoring | Online | Connects training telemetry and subsystem metrics with Prometheus, Tempo, and Grafana. | `rl-insight` [pyproject.toml:45-47]() |
| Performance degradation analysis | Offline | Analyzes historical Prometheus data as an offline workflow. | `recipe/perf_analysis` |

Sources: [pyproject.toml:45-47](), [README.md:29-35]()

### Recipe: offline analysis pipeline

Recipe is the offline analysis workflow, distinct from the online monitoring stack. It has a dedicated `rl-insight-recipe` console script [pyproject.toml:45-47](). For the pipeline concept and Recipe capabilities, see [Project Purpose and Architecture](#1.1).

Sources: [pyproject.toml:45-47]()

### Online monitoring stack

The online stack combines a Python telemetry API and subsystem metric endpoints with Prometheus, Tempo, and Grafana [README.md:29-35](). Its documented API includes initialization, metric helpers, and trace helpers; the server commands install and start the services [README.md:79-104](). For setup and a first-run flow, see [Getting Started](#1.2).

Sources: [README.md:79-104]()

### Offline performance degradation analysis

The offline degradation-association analyzer is a separate analysis path from Recipe’s profiler-file workflow. It uses historical Prometheus data to investigate performance degradation; the README describes the online stack’s Prometheus service and persisted data [README.md:79-89](). For the overall architecture and relationship between collection and analysis, see [Project Purpose and Architecture](#1.1).

Sources: [README.md:79-89]()

## Navigation and child pages

- **[Project Purpose and Architecture](#1.1)** — Operational modes, architecture, data collection and analysis boundaries, and the Recipe workflow.
- **[Getting Started](#1.2)** — Dependencies, console scripts, server setup, and first-run instructions.

Sources: [docs/index.rst:4-10](), [pyproject.toml:14-47](), [docs/monitor/quick_start.md:7-19]()

---

# Page: Project Purpose and Architecture

# Project Purpose and Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/monitor/rl-insight-monitor-architecture.svg](assets/monitor/rl-insight-monitor-architecture.svg)
- [docs/monitor/quick_start.md](docs/monitor/quick_start.md)
- [docs/recipe/data/data_specification.md](docs/recipe/data/data_specification.md)
- [docs/recipe/developer_guides/baseclusterparser_interface.md](docs/recipe/developer_guides/baseclusterparser_interface.md)
- [docs/recipe/developer_guides/extending_guide.md](docs/recipe/developer_guides/extending_guide.md)
- [docs/recipe/developer_guides/rule_extending_guide.md](docs/recipe/developer_guides/rule_extending_guide.md)
- [docs/recipe/overview/architecture.md](docs/recipe/overview/architecture.md)
- [docs/recipe/utils/mstx_preprocessing.md](docs/recipe/utils/mstx_preprocessing.md)
- [rl_insight/config/config.yaml](rl_insight/config/config.yaml)
- [rl_insight/server/services.py](rl_insight/server/services.py)

</details>



RL-Insight is a performance analysis and observability framework designed to provide deep visibility into the execution dynamics of Reinforcement Learning (RL) training workloads. It bridges the gap between online distributed monitoring and offline post-mortem performance profiling [README.md:5-27]().

## Purpose and Scope

RL-Insight addresses the unique observability challenges of reinforcement learning systems, where workloads span heterogeneous components: actor-critic optimization loops, rollout generation engines (such as vLLM and SGLang), and data transfer queues [README.md:8-36](). The framework is engineered around two distinct operational modes:
1. An **online monitoring stack** for real-time metric collection and distributed tracing [README.md:20-28]().
2. An **offline Recipe analysis pipeline** for deep hardware and tensor-level post-mortem investigations [docs/recipe/overview/architecture.md:14-19]().

Sources: [README.md:5-36](), [docs/recipe/overview/architecture.md:14-19]()

---

## The General Insight Pipeline

The core architectural tenet of RL-Insight is the **General Insight Pipeline**, which completely decouples the mechanics of data collection from the logic of performance analysis [README.md:28-35]().

By separating collection from analysis, the framework remains agnostic of underlying RL training frameworks (such as veRL) while providing standardized ingestion schemas (`DataMap`, `EventRow`, `GmmRow`, `MemoryEventRow`) consumed by downstream parsers and visualizers [docs/recipe/overview/architecture.md:14-32]().

```mermaid
graph TD
    subgraph "Data_Collection_Space"
        R["RawProfilingData"] --> C["Collectors"]
    end
    subgraph "Insight_Pipeline_Space"
        C --> OIP["OfflineInsightPipeline"]
        OIP --> DC["DataChecker"]
        DC --> P["CLUSTER_PARSER_REGISTRY"]
        P --> V["CLUSTER_VISUALIZER_REGISTRY"]
    end
    subgraph "Artifact_Space"
        V --> HTML["InteractiveHTMLTimelines"]
        V --> PNG["StaticPNGVisualizations"]
        V --> HEAT["GMMExpertHeatmaps"]
    end
```
Sources: [README.md:28-35](), [docs/recipe/overview/architecture.md:14-32]()

---

## Two Operational Modes

### 1. Online Monitoring (`rl_insight/` Subsystem)
The online monitoring stack captures live training metrics, hardware states, and execution traces, routing them into an observability backend powered by Prometheus, Tempo, and Grafana [README.md:77-88]().
* **Training API**: Instrumented directly within training loops via `rl_insight/api.py` to emit counters, gauges, histograms, and distributed state traces (`trace_state`, `trace_op`, `trace_span`) [README.md:89-102]().
* **Server Management**: Managed via service orchestration components in `rl_insight/server/` and the `rl-insight server` CLI command interface, handling local binary deployments and target registrations under `~/.rl-insight/` [README.md:77-88](), [rl_insight/server/http_api.py:83-180]().
* **Hardware Integration**: Aggregates CPU and Ascend NPU node telemetry via `node_exporter` and NPU Exporter endpoints, registering them with Prometheus for file-based service discovery [README.md:26-28]().

### 2. Offline Recipe Analysis (`recipe/` Subsystem)
The offline Recipe pipeline processes raw execution logs and tensor dumps post-execution to diagnose complex synchronization bottlenecks and memory footprints [docs/recipe/overview/architecture.md:14-19](). It provides five core analytical capabilities:
* **RL Timeline**: Cluster-wide scheduling visualization supporting **MSTX** (Ascend NPU), **Torch Profiler**, and **NVTX** (NVIDIA GPU) formats [docs/recipe/overview/architecture.md:30-30](), [docs/recipe/overview/architecture.md:25-32](). For MSTX, preprocessing utilities are used to generate `trace_view.json` before parsing [docs/recipe/data/data_specification.md:58-75]().
* **GMM Expert Load Heatmap**: Expert load distribution analysis across Mixture-of-Experts (MoE) layers and ranks by parsing `.pt` tensor dumps (`dump_tensor_data`) [docs/recipe/overview/architecture.md:30-31](), [docs/recipe/data/data_specification.md:228-245]().
* **Memory Parser**: Ascend-specific memory analysis parsing `operator_memory.csv` and `trace_view.json` via streaming parser libraries [docs/recipe/overview/architecture.md:30-30]().
* **Memory Visualizer**: Interactive HTML memory timeline featuring cumulative trends and operator allocation Gantt charts with call-stack deduplication [docs/recipe/overview/architecture.md:31-31]().
* **Performance Degradation Analysis**: An offline module (`recipe/perf_analysis/`) that reads local Prometheus TSDB data, fits a KDE baseline, detects degradation events, and ranks associated metrics for analysis reports [docs/recipe/overview/architecture.md:25-32]().

Sources: [README.md:24-127](), [docs/recipe/overview/architecture.md:25-32](), [docs/recipe/data/data_specification.md:58-245](), [rl_insight/server/http_api.py:83-180]()

---

## System Architecture and Code Entity Mapping

To bridge natural language descriptions with concrete codebase structures, the following diagram maps conceptual layers to their corresponding Python modules and classes.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_API["TrainingPythonAPI"]
        NL_HUB["MonitorHubActor"]
        NL_PIPE["OfflineAnalysisPipeline"]
        NL_PARSER["ClusterParsers"]
        NL_VIS["Visualizers"]
        NL_PERF_ANALYSIS["PerformanceDegradationAnalysis"]
        NL_SERVER_MANAGER["ServerServiceManager"]
    end

    subgraph "Code_Entity_Space"
        CE_API["rl_insight/api.py"]
        CE_CLIENT["rl_insight/collector/ray_monitor_hub.py:MonitorHubActor"]
        CE_PIPE["recipe/pipeline/offline_insight_pipeline.py:OfflineInsightPipeline"]
        CE_REG["recipe/parser/parser.py:CLUSTER_PARSER_REGISTRY"]
        CE_MSTX["recipe/parser/mstx_parser.py:MstxClusterParser"]
        CE_TORCH["recipe/parser/torch_parser.py:TorchClusterParser"]
        CE_NVTX["recipe/parser/nvtx_parser.py:NvtxClusterParser"]
        CE_GMM_PARSER["recipe/parser/gmm_parser.py:GmmParser"]
        CE_MEMORY_PARSER["recipe/parser/memory_parser.py:MemoryClusterParser"]
        CE_VREG["recipe/visualizer/visualizer.py:CLUSTER_VISUALIZER_REGISTRY"]
        CE_TIMELINE["recipe/visualizer/timeline_visualizer.py:RLTimelineVisualizer"]
        CE_GMM_VIS["recipe/visualizer/gmm_visualizer.py:GmmVisualizer"]
        CE_MEMORY_VIS["recipe/visualizer/memory_visualizer.py:MemoryVisualizer"]
        CE_PERF_CLI["recipe/perf_analysis/degradation/cli.py:analyze"]
        CE_SERVER_SVC_MANAGER["rl_insight/server/services.py:ServerServiceManager"]
    end

    NL_API -.-> CE_API
    NL_HUB -.-> CE_CLIENT
    NL_PIPE -.-> CE_PIPE
    NL_PARSER -.-> CE_MSTX
    NL_PARSER -.-> CE_TORCH
    NL_PARSER -.-> CE_NVTX
    NL_PARSER -.-> CE_GMM_PARSER
    NL_PARSER -.-> CE_MEMORY_PARSER
    NL_VIS -.-> CE_TIMELINE
    NL_VIS -.-> CE_GMM_VIS
    NL_VIS -.-> CE_MEMORY_VIS
    NL_PERF_ANALYSIS -.-> CE_PERF_CLI
    NL_SERVER_MANAGER -.-> CE_SERVER_SVC_MANAGER
```
Sources: [README.md:89-102](), [docs/recipe/overview/architecture.md:25-32](), [rl_insight/collector/ray_monitor_hub.py:43-91](), [docs/recipe/developer_guides/extending_guide.md:22-24]()

---

## Data Flow and Subsystem Decoupling

Data collection is completely decoupled from processing logic. In the online subsystem, metrics are funneled through `MonitorHubActor` before being scraped by Prometheus [assets/monitor/rl-insight-monitor-architecture.svg:1-115](), [rl_insight/collector/ray_monitor_hub.py:43-91](). In the offline subsystem, `OfflineInsightPipeline` orchestrates validation (`DataChecker`), parsing (`BaseClusterParser`), and rendering (`BaseVisualizer`) [docs/recipe/overview/architecture.md:25-32]().

```mermaid
sequenceDiagram
    participant Training as "TrainingCode[rl_insight.api]"
    participant Server as "RLInsightServer[Prometheus/Tempo/Grafana]"
    participant Pipeline as "OfflineInsightPipeline[recipe/pipeline/offline_insight_pipeline.py]"
    participant Checker as "DataChecker[recipe/data/data_checker.py]"
    participant Parser as "BaseClusterParser[recipe/parser/parser.py]"
    participant Visualizer as "BaseVisualizer[recipe/visualizer/visualizer.py]"
    participant PerfAnalysis as "PerfAnalysis[recipe/perf_analysis/degradation/cli.py]"

    Note over Training, Server: Online Monitoring Data Flow
    Training->>Server: Emit Metrics & Traces via OTLP / /metrics
    
    Note over Pipeline, Visualizer: Offline Recipe Analysis Data Flow
    Pipeline->>Checker: validate_config() & schema check
    Checker->>Parser: allocate_prof_data() & parse_analysis_data()
    Parser-->>Pipeline: Structured DataMap [EventRow / GmmRow / MemoryEventRow]
    Pipeline->>Visualizer: run() & assemble_figure()
    Visualizer-->>Pipeline: Output Artifacts [HTML / PNG / Heatmap]

    Note over PerfAnalysis: Offline Performance Degradation Analysis
    PerfAnalysis->>Server: Read Prometheus TSDB data (promtool tsdb dump)
    PerfAnalysis-->>PerfAnalysis: Detect degradation, associate metrics, generate report
```
Sources: [README.md:28-127](), [docs/recipe/overview/architecture.md:14-32](), [rl_insight/collector/ray_monitor_hub.py:43-91]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/conf.py](docs/conf.py)
- [docs/monitor/api.md](docs/monitor/api.md)
- [docs/monitor/configuration.md](docs/monitor/configuration.md)
- [docs/monitor/getting_started.rst](docs/monitor/getting_started.rst)
- [docs/monitor/hardware/index.md](docs/monitor/hardware/index.md)
- [docs/monitor/instrumentation.rst](docs/monitor/instrumentation.rst)
- [docs/monitor/integrations/verl-omni.md](docs/monitor/integrations/verl-omni.md)
- [docs/monitor/quick_start.md](docs/monitor/quick_start.md)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope
This page provides the complete installation and first-run guide for RL-Insight. It outlines project dependencies and optional feature extras in `pyproject.toml` [pyproject.toml:1-47]() and `requirements.txt` [requirements.txt:1-11](), core console scripts `rl-insight` and `rl-insight-recipe` [pyproject.toml:44-47](), online monitoring server management via `rl-insight server` [docs/monitor/quick_start.md:27-65](), training-code instrumentation through `insight.init()` [docs/monitor/quick_start.md:88-112](), documentation guides under `docs/monitor/getting_started.rst` [docs/monitor/getting_started.rst:1-11]() and `quick_start.md` [docs/monitor/quick_start.md:1-177](), and offline analysis shell scripts using hierarchical `key=value` CLI arguments.

Sources: [pyproject.toml:1-47](), [requirements.txt:1-11](), [docs/monitor/quick_start.md:1-177](), [docs/monitor/getting_started.rst:1-11]()

---

## Dependencies and Installation

RL-Insight targets **Python >= 3.10** for core telemetry and offline analysis components [pyproject.toml:10-10](), [docs/monitor/quick_start.md:9-20](). Dependencies are declared in `pyproject.toml` [pyproject.toml:1-42]() and mirrored in `requirements.txt` [requirements.txt:1-11]().

### Core and Optional Dependencies
The package segregates core runtime logging and distributed communication from heavy offline analysis libraries via optional extras:

| Dependency Group | Target Packages | Purpose |
| :--- | :--- | :--- |
| **Core Dependencies** [pyproject.toml:14-25]() | `ray`, `omegaconf`, `fastapi`, `uvicorn`, `requests`, `prometheus_client`, `opentelemetry-sdk`, `opentelemetry-exporter-otlp-proto-http`, `pyyaml`, `psutil` | Distributed worker orchestration, configuration management, HTTP API server, Prometheus metric collection, and OpenTelemetry trace exports. |
| **Recipe Extra** [pyproject.toml:27-39]() | `numpy`, `scikit-learn`, `scipy`, `pandas`, `plotly`, `matplotlib`, `loguru`, `kaleido`, `torch`, `ijson` | Offline log parsing, timeline Gantt charts, GMM expert load heatmaps, static rendering (`kaleido`), and stream parsing (`ijson`). |
| **Test Extra** [pyproject.toml:40-42]() | `pytest` | Test framework execution. |

Sources: [pyproject.toml:1-47](), [requirements.txt:1-11]()

### Installation Commands
To install the package in editable mode with offline recipe analysis support:

```bash
git clone https://github.com/verl-project/rl-insight.git
cd rl-insight
pip install -e ".[recipe]"
```

Verify the installation by checking the console script help interfaces:

```bash
rl-insight --help
rl-insight-recipe --help
```

Sources: [pyproject.toml:1-47](), [docs/monitor/quick_start.md:7-25]()

---

## Console Scripts and Entry Points

Console scripts are registered under `[project.scripts]` in `pyproject.toml` [pyproject.toml:44-47]():

```toml
[project.scripts]
rl-insight = "rl_insight.cli:main"
rl-insight-recipe = "recipe:main"
```

1. **`rl-insight`**: Invokes `rl_insight.cli:main` [pyproject.toml:45-45]() to manage the online server stack, target registrations, and observability services [docs/monitor/quick_start.md:27-65]().
2. **`rl-insight-recipe`**: Invokes `recipe:main` [pyproject.toml:46-46]() to execute offline parser and visualizer pipelines via `AppConfig` parameterization.

Sources: [pyproject.toml:44-47](), [docs/monitor/quick_start.md:21-25]()

---

## Online Monitoring Stack: Server Management

Managed online monitoring components include Prometheus, Tempo, and Grafana controlled via `rl-insight server` commands [docs/monitor/quick_start.md:27-65]().

### Server Lifecycle Commands

| Command | Action | Description |
| :--- | :--- | :--- |
| `rl-insight server install` | Install Services | Downloads supported binary versions (Prometheus `2.54.1`, Tempo `2.6.1`, Grafana `13.0.0`) into `~/.rl-insight/services` [README.md:83-88](), [docs/monitor/quick_start.md:27-43](). |
| `rl-insight server start` | Start Stack | Launches services via `LocalServiceRuntime`. Supports `--detach`, `--attach-logs`, `--log-dir`, and `--config` [docs/monitor/quick_start.md:45-65](). |
| `rl-insight server stop` | Stop Stack | Terminates managed services using persistent PID tracking [docs/monitor/quick_start.md:62-63](). |

### Server Lifecycle Architecture

Title: "Server Lifecycle Architecture"
```mermaid
graph TD
    subgraph CLI_Layer["CLI_Layer"]
        A["rl-insight server start"] --> B["rl_insight.cli:main"]
    end

    subgraph Service_Management["Service_Management"]
        B --> C["ServerCommands"]
        C --> D["ServiceInstaller"]
        C --> E["LocalServiceRuntime"]
    end

    subgraph Runtime_Execution["Runtime_Execution"]
        E --> F["Prometheus_Server"]
        E --> G["Tempo_Server"]
        E --> H["Grafana_Server"]
    end
```
Sources: [pyproject.toml:44-47](), [docs/monitor/quick_start.md:27-65]()

---

## Training-Code Instrumentation and `insight.init()`

Training jobs import `rl_insight` to report real-time telemetry [README.md:91-105](), [docs/monitor/quick_start.md:88-112](). The initialization function `insight.init()` sets up project scopes, experiment labels, and communication channels [README.md:97-97](), [docs/monitor/api.md:7-18]().

```python
import time
import ray
import rl_insight as insight

ray.init(namespace="rl-insight-monitor")
insight.init(project="verl", experiment_name="quick_start_demo")

step = 0
labels = {"worker": "trainer_0"}
while True:
    with insight.trace_state("rollout_generate", state_lane_id="replica_0", step=step):
        time.sleep(2)

    insight.metric_count("train_step_total", amount=1, **labels)
    insight.metric_gauge("reward_mean", value=1.0 + step * 0.01, **labels)
    insight.metric_histogram(
        "step_latency_ms", value=200 + (step % 5) * 20, **labels
    )

    step += 1
    time.sleep(0.5)
```

Before execution, set the server OTLP endpoint in the environment [docs/monitor/quick_start.md:76-85]():
```bash
export RL_INSIGHT_SERVER_URL=http://<server-ip>:18080
```

Sources: [docs/monitor/quick_start.md:76-112](), [docs/monitor/api.md:7-28]()

---

## Offline Analysis Pipeline and Example Shell Scripts

The offline pipeline processes profiler output files through shell scripts located under `examples/` using hierarchical `key=value` CLI syntax.

### Recipe Shell Scripts and CLI Equivalents

1. **MSTX (Ascend NPU) Analysis**:
   ```bash
   bash examples/recipe/mstx_exec.sh
   ```
   *CLI Equivalent:* `python -m recipe.main input.path=<path> timeline.parser.type=mstx output.path=<output>`

2. **Torch Profiler Analysis**:
   ```bash
   bash examples/recipe/torch_profiler_exec.sh
   ```
   *CLI Equivalent:* `python -m recipe.main input.path=<path> timeline.parser.type=torch output.path=<output>`

3. **NVTX (NVIDIA GPU) Analysis**:
   ```bash
   bash examples/recipe/nvtx_exec.sh
   ```
   *CLI Equivalent:* `python -m recipe.main input.path=<path> timeline.parser.type=nvtx output.path=<output>`

4. **GMM (MoE Expert Load) Analysis**:
   ```bash
   bash examples/recipe/gmm_exec.sh
   ```
   *CLI Equivalent:* `python -m recipe.main input.path=<gmm_path> heatmap.parser.type=gmm heatmap.visualizer.type=gmm_heatmap output.path=<output>`

5. **Memory (Ascend NPU) Analysis**:
   ```bash
   bash examples/recipe/memory_exec.sh
   ```
   *CLI Equivalent:* `python -m recipe.main input.path=<path> memory.parser.type=memory memory.visualizer.type=memory_html output.path=<output>`

Sources: [pyproject.toml:44-47](), [README.md:64-78]()

---

## System Component Mapping and Execution Flow

### Natural Language to Code Entity Mapping

Title: "Natural Language to Code Entity Mapping"
```mermaid
graph TD
    subgraph Natural_Language_Space["Natural_Language_Space"]
        NL1["Ascend_MSTX_Profiler_Logs"]
        NL2["MoE_Expert_Tensor_Dumps"]
        NL3["Operator_Memory_CSVs"]
    end

    subgraph Code_Entity_Space["Code_Entity_Space"]
        NL1 --> CE1["MstxClusterParser"]
        NL2 --> CE2["GmmParser"]
        NL3 --> CE3["MemoryClusterParser"]
        
        CE1 --> CE4["EventRow"]
        CE2 --> CE5["GmmRow"]
        CE3 --> CE6["MemoryEventRow"]
        
        CE4 --> CE7["RLTimelineVisualizer"]
        CE5 --> CE8["GmmVisualizer"]
        CE6 --> CE9["MemoryVisualizer"]
    end
```
This diagram bridges raw performance inputs to parser classes (`MstxClusterParser`, `GmmParser`, `MemoryClusterParser`), internal row structures (`EventRow`, `GmmRow`, `MemoryEventRow`), and visualizer classes (`RLTimelineVisualizer`, `GmmVisualizer`, `MemoryVisualizer`).

Sources: [pyproject.toml:44-47](), [README.md:64-78]()

### CLI Pipeline Execution Flow

Title: "CLI Pipeline Execution Flow"
```mermaid
graph TD
    subgraph CLI_Layer["CLI_Layer"]
        CLI["python -m recipe.main"] --> Loader["ConfigLoader.load_from_cli"]
        Loader --> Config["AppConfig"]
    end

    subgraph Orchestration_Layer["Orchestration_Layer"]
        Config --> Val["validate_config"]
        Val --> Pipe["OfflineInsightPipeline"]
    end

    subgraph Pipeline_Execution["Pipeline_Execution"]
        Pipe --> Checker["DataChecker.run"]
        Checker --> Parser["BaseClusterParser.run"]
        Parser --> Vis["BaseVisualizer.run"]
    end
```
This flow details how `python -m recipe.main` [pyproject.toml:46-46]() loads configurations via `ConfigLoader`, validates options using `validate_config`, and drives `OfflineInsightPipeline` through data verification, parsing, and visualization steps.

Sources: [pyproject.toml:44-47]()

---

# Page: Recipe: Offline Analysis Pipeline

# Recipe: Offline Analysis Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recipe/__init__.py](recipe/__init__.py)
- [recipe/config/config.py](recipe/config/config.py)
- [recipe/config/config_loader.py](recipe/config/config_loader.py)
- [recipe/config/memory.yaml](recipe/config/memory.yaml)
- [recipe/pipeline/offline_insight_pipeline.py](recipe/pipeline/offline_insight_pipeline.py)

</details>



## Purpose and Scope

This page provides a high-level overview of the offline analysis pipeline located in `recipe/`. The pipeline is responsible for ingesting raw profiler outputs—such as Torch Profiler traces, NVIDIA NVTX streams, Ascend MSTX logs, GMM expert-routing tensors, and Ascend memory CSVs—and transforming them into rich HTML and PNG visualizations [recipe/pipeline/offline_insight_pipeline.py:22-57](). 

The architecture decouples configuration loading via OmegaConf from data verification, parsing, and visualization stages [recipe/config/config_loader.py:121-165](). Deep technical details regarding the pipeline execution, configuration dataclasses, and data schemas are deferred to child pages [recipe/pipeline/offline_insight_pipeline.py:22-57]().

Sources: [recipe/pipeline/offline_insight_pipeline.py:22-57](), [recipe/config/config_loader.py:121-165]()

---

## High-Level Data Flow

The core orchestration logic resides in `OfflineInsightPipeline` (`recipe/pipeline/offline_insight_pipeline.py`), which executes a strict three-stage lifecycle:

1. **Input Validation & Parsing:** `DataChecker` validates the raw input directory against the parser's expected input specification, followed by `parser.run()` which processes the raw files into structured intermediate records [recipe/pipeline/offline_insight_pipeline.py:51-53]().
2. **Intermediate Data Validation:** A second `DataChecker` pass verifies that the parser's output conforms to the schema expected by the visualizer [recipe/pipeline/offline_insight_pipeline.py:55]().
3. **Visualization:** The visualizer consumes the validated records and renders the final HTML or PNG artifact into the output directory [recipe/pipeline/offline_insight_pipeline.py:57]().

### Diagram: OfflineInsightPipeline Stage Flow

```mermaid
graph TD
    subgraph "PipelineExecution [recipe/pipeline/offline_insight_pipeline.py]"
        OIP_init["OfflineInsightPipeline.__init__"]
        OIP_run["OfflineInsightPipeline.run"]
        OIP_run --> DC_input["DataChecker.run input path"]
        DC_input --> parser_run["parser.run(config.input.path)"]
        parser_run --> DC_output["DataChecker.run visualizer.input_type"]
        DC_output --> visualizer_run["visualizer.run(output_data)"]
    end

    subgraph "ParserSubsystem [recipe/parser/]"
        get_parser_cls["get_cluster_parser_cls"]
        BaseParser["BaseClusterParser"]
        get_parser_cls -.-> BaseParser
    end

    subgraph "VisualizerSubsystem [recipe/visualizer/]"
        get_visualizer_cls["get_cluster_visualizer_cls"]
        BaseVisualizer["BaseVisualizer"]
        get_visualizer_cls -.-> BaseVisualizer
    end

    subgraph "DataValidation [recipe/data/]"
        DataChecker_Class["DataChecker"]
    end

    OIP_init --> get_parser_cls
    OIP_init --> get_visualizer_cls
    DC_input -.-> DataChecker_Class
    DC_output -.-> DataChecker_Class
```

Sources: [recipe/pipeline/offline_insight_pipeline.py:17-57]()

---

## Core Components

The pipeline architecture relies on three primary pluggable subsystems managed through registry patterns:

1. **Parser Subsystem (`recipe/parser/`):** Converts cluster profiling artifacts into normalized tabular representations (`DataMap`, `EventRow`, etc.). Selected dynamically via `get_cluster_parser_cls` [recipe/pipeline/offline_insight_pipeline.py:31-34]().
2. **Data Validation Layer (`recipe/data/`):** Enforces data contracts and schema validity across parser inputs and visualizer payloads using `DataChecker` and rule evaluation classes [recipe/pipeline/offline_insight_pipeline.py:17]().
3. **Visualizer Subsystem (`recipe/visualizer/`):** Translates parsed intermediate data into interactive HTML dashboards or static publication-grade PNG charts using Plotly or Matplotlib [recipe/pipeline/offline_insight_pipeline.py:32-38]().

Sources: [recipe/pipeline/offline_insight_pipeline.py:17-57](), [recipe/config/config.py:44-78]()

---

## Parser Selection Precedence

During initialization, `OfflineInsightPipeline` inspects the configuration hierarchies in a specific order to resolve the appropriate parser and visualizer classes [recipe/pipeline/offline_insight_pipeline.py:26-44](). The first non-null configuration section determines the active execution profile.

| Order | Config Section Checked | Parser Lookup Key | Visualizer Lookup Key |
|---|---|---|---|
| 1 | `config.timeline.parser.type` | `get_cluster_parser_cls` | `config.timeline.visualizer.type` |
| 2 | `config.memory.parser.type` | `get_cluster_parser_cls` | `config.memory.visualizer.type` |
| 3 | `config.heatmap.parser.type` | `get_cluster_parser_cls` | `config.heatmap.visualizer.type` |
| else | none configured | raises `ValueError` | n/a |

Sources: [recipe/pipeline/offline_insight_pipeline.py:26-44]()

---

## Configuration and Preset System

The pipeline is entirely parameterized using OmegaConf structured configurations defined in `recipe/config/config.py` and loaded via `ConfigLoader` (`recipe/config/config_loader.py`) [recipe/config/config_loader.py:121-165](). The system merges default dataclasses (`AppConfig`), preset YAML configurations (`timeline`, `heatmap`, `memory`), user configuration files, and command-line overrides sequentially [recipe/config/config_loader.py:125-145]().

### Diagram: Config Loading Order

```mermaid
graph LR
    subgraph "ConfigDefinitions [recipe/config/config.py]"
        AppConfig_struct["OmegaConf.structured(AppConfig)"]
    end

    subgraph "PresetConfigs [recipe/config/]"
        Timeline_yaml["timeline.yaml"]
        Heatmap_yaml["heatmap.yaml"]
        Memory_yaml["memory.yaml"]
    end

    subgraph "ConfigLoader [recipe/config/config_loader.py]"
        Merge_preset["ConfigLoader._merge_preset"]
        Merge_yaml["ConfigLoader._merge_yaml"]
        Merge_cli["OmegaConf.from_cli + OmegaConf.merge"]
        Resolve["OmegaConf.resolve"]
    end

    AppConfig_struct --> Merge_preset
    Timeline_yaml --> Merge_preset
    Heatmap_yaml --> Merge_preset
    Memory_yaml --> Merge_preset
    Merge_preset --> Merge_yaml
    Merge_yaml --> Merge_cli
    Merge_cli --> Resolve
    Resolve --> OIP["OfflineInsightPipeline(config)"]
```

Sources: [recipe/config/config_loader.py:121-165](), [recipe/config/config.py:113-129](), [recipe/config/memory.yaml:12-18]()

### Key Configuration Parameters

| Key | Type | Default | Defined in |
|---|---|---|---|
| `input.path` | `str` (required) | `MISSING` | [recipe/config/config.py:21-26]() |
| `input.rank_list` | `str` | `"all"` | [recipe/config/config.py:21-26]() |
| `output.path` | `str` | `"output"` | [recipe/config/config.py:29-33]() |
| `timeline.visualizer.type` | `str` | `"html"` | [recipe/config/config.py:43-49]() |
| `heatmap.visualizer.type` | `str` | `"gmm_heatmap"` | [recipe/config/config.py:71-78]() |
| `memory.visualizer.type` | `str` | `"memory_html"` | [recipe/config/config.py:98-102]() |
| `pipeline.type` | `str` | `"OfflineInsightPipeline"` | [recipe/config/config.py:113-117]() |

Sources: [recipe/config/config.py:21-117]()

---

## Child Pages

- **[OfflineInsightPipeline and Configuration](#2.1)**: Deep dive into `recipe/pipeline/offline_insight_pipeline.py`, command-line entry points in `recipe/main.py`, config data classes, and preset YAML implementations.
- **[Data Schemas, Type System, and Validation](#2.2)**: Detailed documentation of structured data types in `recipe/utils/schema.py` and validation rules in `recipe/data/`.

Sources: [recipe/pipeline/offline_insight_pipeline.py:22-57](), [recipe/config/config_loader.py:121-165]()

---

# Page: OfflineInsightPipeline and Configuration

# OfflineInsightPipeline and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recipe/__init__.py](recipe/__init__.py)
- [recipe/config/config.py](recipe/config/config.py)
- [recipe/config/config_loader.py](recipe/config/config_loader.py)
- [recipe/config/memory.yaml](recipe/config/memory.yaml)
- [recipe/pipeline/offline_insight_pipeline.py](recipe/pipeline/offline_insight_pipeline.py)

</details>



## Purpose and Scope

This page provides a detailed technical walkthrough of the offline recipe pipeline orchestration (`OfflineInsightPipeline`), configuration schema validation, and the OmegaConf-based configuration subsystem. It covers how raw profiling inputs flow through data checkers, parsers, and visualizers as defined in `recipe/pipeline/offline_insight_pipeline.py`, the configuration dataclasses in `recipe/config/config.py`, preset loading mechanisms, and CLI help generation via `_HelpRenderer` in `recipe/config/config_loader.py`.

Sources: [recipe/pipeline/offline_insight_pipeline.py:15-57](), [recipe/config/config.py:15-129](), [recipe/config/config_loader.py:26-190](), [recipe/config/memory.yaml:1-18]()

---

## 1. OfflineInsightPipeline Architecture and Data Flow

`OfflineInsightPipeline` (defined in `recipe/pipeline/offline_insight_pipeline.py`) orchestrates the end-to-end execution of recipe analysis tasks. It consumes an OmegaConf `DictConfig`, resolves the appropriate parser and visualizer classes based on configuration flags, and executes a validation-parsing-validation-visualizing cycle.

### Pipeline Initialization (`__init__`)

During initialization, `OfflineInsightPipeline.__init__` inspects the configuration groups to determine which parser and visualizer pair to instantiate. It checks parser types in a strict precedence order:
1. `config.timeline.parser.type` [recipe/pipeline/offline_insight_pipeline.py:26-32]()
2. `config.memory.parser.type` [recipe/pipeline/offline_insight_pipeline.py:27-35]()
3. `config.heatmap.parser.type` [recipe/pipeline/offline_insight_pipeline.py:28-38]()

The first non-`None` parser type dictates the selection. The pipeline retrieves the concrete parser class via `get_cluster_parser_cls()` and the visualizer class via `get_cluster_visualizer_cls()`, then instantiates both with the active `DictConfig` object [recipe/pipeline/offline_insight_pipeline.py:30-48](). If all parser types are `None`, it raises a `ValueError` [recipe/pipeline/offline_insight_pipeline.py:40-44]().

### Execution (`run`)

The `run()` method executes the four-stage processing workflow:
1. **Raw Input Validation:** Instantiates `DataChecker` using `self.parser.input_type` and `config.input.path`, executing validation checks on the raw profiling files [recipe/pipeline/offline_insight_pipeline.py:50-52]().
2. **Parsing:** Invokes `self.parser.run(config.input.path)` to parse raw logs into structured intermediate data [recipe/pipeline/offline_insight_pipeline.py:53]().
3. **Intermediate Data Validation:** Instantiates a second `DataChecker` using `self.visualizer.input_type` and the parsed `output_data` [recipe/pipeline/offline_insight_pipeline.py:55]().
4. **Visualization:** Passes the validated intermediate data to `self.visualizer.run(output_data)` [recipe/pipeline/offline_insight_pipeline.py:57]().

**Diagram 1 — Pipeline Wiring and Data Flow**

```mermaid
flowchart TD
    Config["DictConfig"] --> Init["OfflineInsightPipeline.__init__"]
    Init --> CheckTimeline["config.timeline.parser.type"]
    Init --> CheckMemory["config.memory.parser.type"]
    CheckTimeline -->|"Found"| GetParser["get_cluster_parser_cls"]
    CheckMemory -->|"Found"| GetParser
    GetParser --> InitParser["parser_cls(self.config)"]
    Init --> GetVis["get_cluster_visualizer_cls"]
    GetVis --> InitVis["visualizer_cls(self.config)"]
    InitParser --> Run["OfflineInsightPipeline.run"]
    InitVis --> Run
    Run --> RawCheck["DataChecker(parser.input_type, config.input.path)"]
    RawCheck --> Parse["parser.run(config.input.path)"]
    Parse --> IntermediateCheck["DataChecker(visualizer.input_type, output_data)"]
    IntermediateCheck --> Visualize["visualizer.run(output_data)"]
```

Sources: [recipe/pipeline/offline_insight_pipeline.py:15-57]()

---

## 2. Pipeline Types and Configuration Validation

The application configuration schema (`AppConfig`) defines a `pipeline` configuration group holding a `type` field (defaulting to `"OfflineInsightPipeline"`) [recipe/pipeline/offline_insight_pipeline.py:57](). While `OfflineInsightPipeline` acts as the primary driver for recipe execution, pipeline selection and configuration validation rules across the recipe entrypoints ensure that input directories, parser types, and output targets conform to expected schemas before execution begins.

Sources: [recipe/config/config.py:113-118](), [recipe/pipeline/offline_insight_pipeline.py:22-57]()

---

## 3. Configuration Layer: AppConfig Dataclasses

The configuration system relies on structured Python dataclasses defined in `recipe/config/config.py`. These dataclasses establish strong typing and default values for all recipe parameters, which are loaded into OmegaConf structures via `ConfigLoader` [recipe/config/config.py:15-129]().

### Dataclass Hierarchy Table

| Dataclass Name | Key Fields & Defaults | Description |
| :--- | :--- | :--- |
| `AppConfig` | `pipeline`, `input`, `output`, `timeline`, `heatmap`, `memory` [recipe/config/config.py:121-129]() | Root container holding all sub-configurations. |
| `PipelineConfig` | `type: str = "OfflineInsightPipeline"` [recipe/config/config.py:113-118]() | Specifies the execution pipeline driver. |
| `InputConfig` | `path: str = MISSING`, `rank_list: str = "all"` [recipe/config/config.py:21-27]() | Configures the path to profiling data and target ranks. |
| `OutputConfig` | `path: str = "output"` [recipe/config/config.py:29-34]() | Specifies the root directory for generated outputs. |
| `TimelineConfig` | `parser: TimelineParserConfig`, `visualizer: TimelineVisualizerConfig` [recipe/config/config.py:52-60]() | Groups timeline parser (`mstx`, `torch`, `nvtx`) and visualizer (`html`, `png`) settings. |
| `HeatmapConfig` | `parser: HeatmapParserConfig`, `visualizer: HeatmapVisualizerConfig` [recipe/config/config.py:81-87]() | Groups GMM expert load heatmap parser and visualizer settings. |
| `MemoryConfig` | `parser: MemoryParserConfig`, `visualizer: MemoryVisualizerConfig` [recipe/config/config.py:105-111]() | Groups memory analysis parser and interactive HTML visualizer settings. |

**Diagram 2 — AppConfig Structure and Code Entities**

```mermaid
flowchart TB
    AppConfig["AppConfig"] --> PipelineConfig["PipelineConfig"]
    AppConfig --> InputConfig["InputConfig"]
    AppConfig --> OutputConfig["OutputConfig"]
    AppConfig --> TimelineConfig["TimelineConfig"]
    AppConfig --> HeatmapConfig["HeatmapConfig"]
    AppConfig --> MemoryConfig["MemoryConfig"]
    TimelineConfig --> TimelineParserConfig["TimelineParserConfig"]
    TimelineConfig --> TimelineVisualizerConfig["TimelineVisualizerConfig"]
    HeatmapConfig --> HeatmapParserConfig["HeatmapParserConfig"]
    HeatmapConfig --> HeatmapVisualizerConfig["HeatmapVisualizerConfig"]
    MemoryConfig --> MemoryParserConfig["MemoryParserConfig"]
    MemoryConfig --> MemoryVisualizerConfig["MemoryVisualizerConfig"]
```

Sources: [recipe/config/config.py:15-129]()

---

## 4. ConfigLoader, Presets, and Help Rendering

`ConfigLoader` (defined in `recipe/config/config_loader.py`) handles configuration loading, preset merging, YAML file loading, and CLI argument overriding [recipe/config/config_loader.py:121-190]().

### Configuration Loading Flow

`ConfigLoader.load()` follows a prioritized merge sequence:
1. Initializes a structured OmegaConf object from `AppConfig` [recipe/config/config_loader.py:132]().
2. Merges a selected preset (`timeline`, `heatmap`, or `memory`) if specified via `_merge_preset()` [recipe/config/config_loader.py:134-135]().
3. Merges external YAML configuration files if `config_path` is provided via `_merge_yaml()` [recipe/config/config_loader.py:137-138]().
4. Overrides configuration values with CLI arguments parsed through `OmegaConf.from_cli()` [recipe/config/config_loader.py:140-142]().
5. Resolves interpolations with `OmegaConf.resolve()` [recipe/config/config_loader.py:144]().

The `memory.yaml` preset configures the pipeline for memory profiling analysis by setting `pipeline.type` to `OfflineInsightPipeline`, selecting the `memory` parser, and choosing the `memory_html` visualizer [recipe/config/memory.yaml:1-18]().

### CLI Help Rendering (`_HelpRenderer`)

When `--help` or `-h` is passed via CLI, `ConfigLoader.load_from_cli()` triggers `_HelpRenderer.render()`, which inspects `AppConfig` dataclasses using reflection (`inspect.getsource`, dataclass field iteration, and type hints) to dynamically generate documentation and usage examples [recipe/config/config_loader.py:26-120], [recipe/config/config_loader.py:148-154]().

**Diagram 3 — CLI Configuration and Help Rendering Flow**

```mermaid
flowchart TD
    CLIArgs["ConfigLoader.load_from_cli(argv)"] --> HelpCheck{"--help or -h in argv"}
    HelpCheck -->|"Yes"| RenderHelp["_HelpRenderer.render(SUPPORTED_PRESETS)"]
    RenderHelp --> Exit["sys.exit(0)"]
    HelpCheck -->|"No"| ParseSpecial["_parse_special_args"]
    ParseSpecial --> Load["ConfigLoader.load"]
    Load --> Structured["OmegaConf.structured(AppConfig)"]
    Structured --> Preset{"preset provided?"}
    Preset -->|"Yes"| MergePreset["_merge_preset(cfg, preset)"]
    Preset -->|"No"| Yaml["config_path provided?"]
    MergePreset --> Yaml
    Yaml -->|"Yes"| MergeYaml["_merge_yaml(cfg, config_path)"]
    Yaml -->|"No"| CLI["cli_args provided?"]
    MergeYaml --> CLI
    CLI -->|"Yes"| MergeCLI["OmegaConf.from_cli / OmegaConf.merge"]
    CLI -->|"No"| Resolve["OmegaConf.resolve(cfg)"]
    MergeCLI --> Resolve
    Resolve --> ReturnConfig["Return DictConfig"]
```

Sources: [recipe/config/config_loader.py:26-190](), [recipe/config/memory.yaml:1-18]()

---

# Page: Data Schemas, Type System, and Validation

# Data Schemas, Type System, and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/recipe/data/data_specification.md](docs/recipe/data/data_specification.md)
- [docs/recipe/developer_guides/baseclusterparser_interface.md](docs/recipe/developer_guides/baseclusterparser_interface.md)
- [docs/recipe/developer_guides/extending_guide.md](docs/recipe/developer_guides/extending_guide.md)
- [docs/recipe/developer_guides/rule_extending_guide.md](docs/recipe/developer_guides/rule_extending_guide.md)
- [docs/recipe/overview/architecture.md](docs/recipe/overview/architecture.md)
- [docs/recipe/utils/mstx_preprocessing.md](docs/recipe/utils/mstx_preprocessing.md)
- [recipe/data/data_checker.py](recipe/data/data_checker.py)
- [recipe/data/rules.py](recipe/data/rules.py)
- [recipe/utils/schema.py](recipe/utils/schema.py)
- [recipe/visualizer/memory_template.html](recipe/visualizer/memory_template.html)
- [recipe/visualizer/memory_visualizer.py](recipe/visualizer/memory_visualizer.py)

</details>



This page documents the centralized type system, data schemas, and validation subsystems defined in `recipe/utils/schema.py` and `recipe/data/` [recipe/utils/schema.py:1-166](), [recipe/data/data_checker.py:1-115](). These components govern data flow, ensure structural consistency across parsers and visualizers, and enforce validation rules for profiler traces, GMM expert load dumps, memory reports, and VeRL training logs as specified in `docs/recipe/data/data_specification.md` [docs/recipe/data/data_specification.md:1-242]().

---

## Data Validation Layer

RL-Insight implements a validation subsystem in `recipe/data/` to check input integrity before pipeline execution [recipe/data/data_checker.py:61-115](). It uses a rule-based engine to verify directory layouts, file existence, and JSON or CSV schemata.

### DataEnum and DataChecker
The `DataEnum` enum defines all supported data categories across inputs and outputs, while `DataChecker` coordinates validation via its rule registry [recipe/data/data_checker.py:43-115]().

| Entity | Role / Description |
| :--- | :--- |
| `DataEnum` | Enumeration containing `MULTI_JSON_MSTX`, `MULTI_JSON_TORCH`, `MULTI_JSON_NVTX`, `ASCEND_MEMORY`, `VERL_LOG`, `GMM_DATA`, `SUMMARY_EVENT`, `GMM_SUMMARY`, `MEMORY_SUMMARY`, and `UNKNOWN`. [recipe/data/data_checker.py:43-59]() |
| `DataChecker` | Maps each `DataEnum` type to a list of `ValidationRule` instances in its `rules` dictionary. [recipe/data/data_checker.py:61-98]() |
| `DataChecker.run()` | Iterates through registered rules for the specified data type, accumulating errors and raising `DataValidationError` upon failure. [recipe/data/data_checker.py:100-115]() |

Sources: [recipe/data/data_checker.py:43-115]()

### Validation Rules and Exceptions
Validation logic is modularized into discrete rule classes [recipe/data/rules.py:33-188]().

*   **`ValidationRule`**: Abstract base class establishing the `check(data)` abstract method and `error_message` property [recipe/data/rules.py:46-60]().
*   **`PathExistsRule`**: Validates that an input argument is a string or `Path` pointing to an existing directory [recipe/data/rules.py:61-77]().
*   **`MstxJsonFileExistsRule`**: Verifies the presence of `trace_view.json` and `profiler_info_*.json` inside `*_ascend_pt/ASCEND_PROFILER_OUTPUT/` [recipe/data/rules.py:79-132]().
*   **`MstxJsonFieldValidRule`**: Checks that JSON trace files are non-empty and contain mandatory fields (`ph`, `name`, `pid`, `tid`) [recipe/data/rules.py:134-188]().
*   **`ParserOutputValidator` / `ParserOutputValidatorRule`**: Ensures parser-generated pandas DataFrames contain required columns defined by key lists [recipe/data/data_checker.py:83-96]().
*   **`DataValidationError`**: Custom exception encapsulating a list of validation failure strings [recipe/data/rules.py:33-44]().

Sources: [recipe/data/rules.py:33-188](), [recipe/data/data_checker.py:61-96]()

---

## VeRL Log Validation Subsystem

A specialized rule set validates VeRL training log files (`.log`), confirming existence, non-emptiness, and the presence of mandatory telemetry metric substrings [docs/recipe/data/data_specification.md:194-240]().

### Log Rules and Keywords
*   **`VerlLogExistRule`**: Verifies that the target path is a non-empty file ending in `.log` and containing the string `"verl"` in its filename or within its initial 64KiB buffer [docs/recipe/data/data_specification.md:196-197]().
*   **`VerlLogKeyParamsRule`**: Inspects the first 2MiB of the log for case-insensitive matches against `DEFAULT_REQUIRED_KEYWORDS` [docs/recipe/data/data_specification.md:201-215]().

**Default Required Keywords:**
`verl`, `actor/loss`, `critic/score/mean`, `critic/rewards/mean`, `response_length/mean`, `actor/grad_norm`, `training/global_step`, `training/epoch`, `actor/lr`, `actor/entropy`, and `Training Progress:` [docs/recipe/data/data_specification.md:201-213]().

Sources: [docs/recipe/data/data_specification.md:194-240](), [recipe/data/data_checker.py:80]()

---

## Core Schema Definitions

The `recipe/utils/schema.py` module defines the `TypedDict` and dataclass structures used across parsers, reducers, and visualizers [recipe/utils/schema.py:1-166]().

### Data Mapping and Events
*   **`DataMap`**: TypedDict mapping execution ranks, logical roles, and profiler paths [recipe/utils/schema.py:19-24]().
*   **`EventRow`**: TypedDict representing a standardized RL timeline trace event [recipe/utils/schema.py:26-35]().
*   **`GmmRow`**: TypedDict representing GMM expert load measurements [recipe/utils/schema.py:37-44]().
*   **`MemoryEventRow`**: TypedDict representing operator memory allocations and deallocations produced by `MemoryClusterParser`, complete with call stack integration and cumulative memory usage fields [recipe/utils/schema.py:75-116]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `name` | `str` | Operator or event name (e.g., "Forward", "aten::empty"). [recipe/utils/schema.py:27-79]() |
| `role` | `str` | Logical training role (e.g., "actor_update"). [recipe/utils/schema.py:28-81]() |
| `start_time_ms` | `float` | Event start timestamp in **milliseconds**. [recipe/utils/schema.py:30-90]() |
| `duration_ms` | `float` | Duration in **milliseconds**. [recipe/utils/schema.py:32-94]() |
| `rank_id` | `int` | Distributed rank identifier. [recipe/utils/schema.py:33-106]() |
| `call_stack` | `str` | (Memory) Full Python call stack frames separated by `;\r\n`. [recipe/utils/schema.py:107]() |
| `size_kb` | `float` | (Memory) Memory size in KB (positive for allocation, negative for deallocation). [recipe/utils/schema.py:109]() |

Sources: [recipe/utils/schema.py:19-116]()

### Key Enforcement Lists
Parsers output dataframes whose columns are validated against explicit key lists:
*   **`EVENTKEYS`**: `role`, `name`, `rank_id`, `start_time_ms`, `end_time_ms` [recipe/utils/schema.py:49-55]().
*   **`GMMKEYS`**: `role`, `rank_id`, `step`, `stage`, `expert_index`, `load` [recipe/utils/schema.py:57-64]().
*   **`MEMORYKEYS`**: `name`, `size_kb`, `start_time_ms`, `duration_ms`, `total_allocated_mb` [recipe/utils/schema.py:66-72]().

Sources: [recipe/utils/schema.py:49-72]()

### Figure Configuration
The `FigureConfig` dataclass standardizes Plotly visual layout properties [recipe/utils/schema.py:119-132]().

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `title_prefix` | `str` | - | HTML title prefix. [recipe/utils/schema.py:120]() |
| `t0` | `float` | - | Normalization reference start time. [recipe/utils/schema.py:121]() |
| `y_axis_spacing`| `int` | `60` | Spacing in pixels between rows. [recipe/utils/schema.py:123]() |
| `nticks` | `int` | `15` | Number of X-axis tick marks. [recipe/utils/schema.py:127]() |

Sources: [recipe/utils/schema.py:119-132]()

---

## System Constants and Conventions

The `Constant` class aggregates filesystem patterns, suffix definitions, and time unit conversion factors [recipe/utils/schema.py:134-166]().

### Unit Conversions
RL-Insight normalizes all timestamps to **milliseconds (ms)** [recipe/utils/schema.py:165-166]().
*   `US_TO_MS = 1000` [recipe/utils/schema.py:165]()
*   `NS_TO_US = 1000` [recipe/utils/schema.py:166]()

### Profiler File Patterns
*   **MSTX (Ascend)**: `ASCEND_PROFILER_OUTPUT`, `ASCEND_PROFILER_SUFFIX` ("ascend_pt"), `ASCEND_PROFILER_INFO_HEAD` ("profiler_info_"), `ASCEND_PROFILER_METADATA_JSON` ("profiler_metadata.json") [recipe/utils/schema.py:147-150]().
*   **Torch Profiler**: `TORCH_PROFILER_SUFFIX` (".json.gz"), `TORCH_PROFILER_ASYNC_LLM` ("async_llm") [recipe/utils/schema.py:153-154]().
*   **NVTX (NVIDIA)**: `NV_PROFILER_SUFFIX` (".jsonl") [recipe/utils/schema.py:157]().

Sources: [recipe/utils/schema.py:134-166]()

---

## Data Flow Entity Mapping

Diagram: Data Entity and Schema Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ProfilerTraceFile"]
        B["RankMetadata"]
        C["TimelineVisualization"]
        D["VeRLLoggingFile"]
        E_GMM["GMMTensorDump"]
        E_MEM["MemoryCSVFile"]
    end

    subgraph "CodeEntitySpace"
        A -->|"ParsedInto"| E["EventRow_recipe_utils_schema"]
        B -->|"StoredIn"| F["DataMap_recipe_utils_schema"]
        C -->|"ConfiguredBy"| G["FigureConfig_recipe_utils_schema"]
        E_GMM -->|"ParsedInto"| H_GMM["GmmRow_recipe_utils_schema"]
        E_MEM -->|"ParsedInto"| H_MEM["MemoryEventRow_recipe_utils_schema"]
    end

    subgraph "ValidationRules"
        D -->|"ValidatedBy"| H["VerlLogKeyParamsRule_recipe_data_verl_log_rules"]
        H -.->|"ChecksFor"| I["DEFAULT_REQUIRED_KEYWORDS"]
        E_GMM -->|"ValidatedBy"| J_GMM["GmmDataRule_recipe_data_rules"]
        E_MEM -->|"ValidatedBy"| L_MEM["AscendMemoryFileExistsRule_recipe_data_rules"]
    end

    subgraph "SystemConstants"
        J["US_TO_MS"]
        K["ASCEND_PROFILER_OUTPUT"]
        L["TORCH_PROFILER_SUFFIX"]
        M["NV_PROFILER_SUFFIX"]
    end

    E -.->|"Uses"| J
    H_MEM -.->|"Uses"| J
    F -.->|"SearchesFor"| K
    F -.->|"SearchesFor"| L
    F -.->|"SearchesFor"| M
```
Sources: [recipe/utils/schema.py:19-166](), [recipe/data/verl_log_rules.py:1-150](), [recipe/data/data_checker.py:61-98](), [recipe/data/rules.py:61-188]()

Diagram: Type Transitions and Validation in OfflineInsightPipeline
```mermaid
graph LR
    subgraph "ValidationStage"
        Input["RawInputPath"] -->|"DataChecker_run"| Rule["PathExistsRule_recipe_data_rules"]
        Input -->|"DataChecker_run"| LogRule["VerlLogExistRule_recipe_data_verl_log_rules"]
        Rule -->|"Validated"| ValidMSTX["DataEnum_MULTI_JSON_MSTX"]
        Rule -->|"Validated"| ValidGMM["DataEnum_GMM_DATA"]
        Rule -->|"Validated"| ValidMEM["DataEnum_ASCEND_MEMORY"]
    end

    subgraph "ParserStage"
        ValidMSTX -->|"MstxClusterParser"| DM["DataMap_recipe_utils_schema"]
        ValidGMM -->|"GmmParser"| DM_GMM["DataMap_recipe_utils_schema"]
        ValidMEM -->|"MemoryClusterParser"| DM_MEM["DataMap_recipe_utils_schema"]
        DM -->|"mapper_func"| ER["EventRow_List"]
        DM_GMM -->|"mapper_func"| GR["GmmRow_List"]
        DM_MEM -->|"mapper_func"| MR["MemoryEventRow_List"]
    end

    subgraph "VisualizerStage"
        ER -->|"RLTimelineVisualizer"| FC["FigureConfig_recipe_utils_schema"]
        GR -->|"GmmVisualizer"| Heatmap["GMMHeatmapPNG"]
        MR -->|"MemoryVisualizer"| HTML["MemoryTimelineHTML"]
    end

    style Input stroke-dasharray: 5 5
```
Sources: [recipe/data/data_checker.py:43-115](), [recipe/utils/schema.py:19-132]()

---

# Page: Recipe: Parser Subsystem

# Recipe: Parser Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/recipe/data/data_specification.md](docs/recipe/data/data_specification.md)
- [docs/recipe/developer_guides/baseclusterparser_interface.md](docs/recipe/developer_guides/baseclusterparser_interface.md)
- [docs/recipe/developer_guides/extending_guide.md](docs/recipe/developer_guides/extending_guide.md)
- [docs/recipe/developer_guides/rule_extending_guide.md](docs/recipe/developer_guides/rule_extending_guide.md)
- [docs/recipe/overview/architecture.md](docs/recipe/overview/architecture.md)
- [docs/recipe/utils/mstx_preprocessing.md](docs/recipe/utils/mstx_preprocessing.md)
- [recipe/parser/memory_parser.py](recipe/parser/memory_parser.py)

</details>



## Purpose and Scope

The Parser Subsystem is the parsing stage of the **RL-Insight** offline analysis pipeline. It covers parsers for Torch Profiler, NVIDIA NVTX, Ascend MSTX, GMM expert-load data, and Ascend memory data. Parser outputs provide structured data for downstream analysis and visualization. [docs/recipe/overview/architecture.md:14-31]()

This parent page outlines the parser registry, the shared `BaseClusterParser` model, and the roles of the five concrete parsers. For implementation details, follow the linked child pages.

Sources: [docs/recipe/overview/architecture.md:14-31]()

## Parser Architecture and Data Flow

Parsers connect profiler-specific input files to the pipeline’s shared data model. `BaseClusterParser` supplies the common execution structure; concrete parsers identify rank- and role-specific inputs and interpret each profiler’s data format. The shared contract describes collecting `DataMap` entries, parsing rank-level events, and reducing results. [docs/recipe/developer_guides/baseclusterparser_interface.md:9-22]()

**Parser Entity Mapping**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Raw profiler files"]
        B["Rank-specific profiler data"]
        C["Normalized parser output"]
    end

    subgraph "CodeEntitySpace"
        A1["input_data"] -->|"allocate_prof_data()"| B1["DataMap list"]
        B1 -->|"mapper_func()"| C1["parse_analysis_data()"]
        C1 -->|"returns"| D1["EventRow / GmmRow / MemoryEventRow"]
        D1 -->|"reducer_func()"| E1["DataFrame / events_summary"]
    end

    A -.-> A1
    B -.-> B1
    C -.-> E1
```

Sources: [docs/recipe/developer_guides/baseclusterparser_interface.md:9-22](), [docs/recipe/developer_guides/baseclusterparser_interface.md:31-48](), [docs/recipe/developer_guides/baseclusterparser_interface.md:59-67](), [recipe/parser/memory_parser.py:32-38]()

**Registry and Parser Implementations**

The parser registry decouples a parser’s name from its implementation class. The five concrete parsers cover different input formats while fitting into the shared parser subsystem. [docs/recipe/overview/architecture.md:23-31](), [recipe/parser/memory_parser.py:27-38]()

```mermaid
graph TD
    subgraph "Registry"
        REG["CLUSTER_PARSER_REGISTRY"]
        DEC["register_cluster_parser"]
        GET["get_cluster_parser_cls()"]
    end

    subgraph "Parser classes"
        BASE["BaseClusterParser"]
        MSTX["MstxClusterParser"]
        TORCH["TorchClusterParser"]
        NVTX["NvtxClusterParser"]
        GMM["GmmParser"]
        MEM["MemoryClusterParser"]
    end

    DEC --> REG
    GET --> REG
    MSTX -->|"extends"| BASE
    TORCH -->|"extends"| BASE
    NVTX -->|"extends"| BASE
    GMM -->|"extends"| BASE
    MEM -->|"extends"| BASE
    MSTX -->|"mstx"| DEC
    TORCH -->|"torch"| DEC
    NVTX -->|"nvtx"| DEC
    GMM -->|"gmm"| DEC
    MEM -->|"memory"| DEC
```

Sources: [recipe/parser/parser.py:28-28](), [recipe/parser/parser.py:219-219](), [recipe/parser/__init__.py:15-19](), [recipe/parser/__init__.py:22-25](), [recipe/parser/memory_parser.py:27-38]()

---

## Core Components and Child Pages

### 3.1. BaseClusterParser and Registry

`BaseClusterParser` provides the common parser workflow: allocate input data into `DataMap` entries, parse rank-specific profiler data, reduce the results, and expose the aggregated output. The registry and its registration and lookup functions let the pipeline select a parser by name. [docs/recipe/developer_guides/baseclusterparser_interface.md:9-22](), [recipe/parser/parser.py:219-219]()

For details, see [BaseClusterParser and Registry](#3.1).

Sources: [docs/recipe/developer_guides/baseclusterparser_interface.md:9-22](), [recipe/parser/parser.py:219-219]()

### 3.2. MSTX Parser (Ascend NPU)

`MstxClusterParser` handles Ascend profiling data organized under `*_ascend_pt` directories. Its inputs include profiler metadata and `trace_view.json`; the expected layout places the trace under `ASCEND_PROFILER_OUTPUT`. [recipe/parser/mstx_parser.py:28-28](), [recipe/parser/mstx_parser.py:120-127](), [docs/recipe/data/data_specification.md:63-69]()

For details, see [MSTX Parser (Ascend NPU)](#3.2).

Sources: [recipe/parser/mstx_parser.py:28-28](), [recipe/parser/mstx_parser.py:120-127](), [docs/recipe/data/data_specification.md:63-69]()

### 3.3. Torch Profiler Parser

`TorchClusterParser` handles Torch Profiler data, commonly organized as `prof_*.json.gz` files within role directories. The input data specification identifies `distributedInfo` and `traceEvents` as important fields in the parsed JSON. [recipe/parser/torch_parser.py:28-50](), [docs/recipe/data/data_specification.md:15-23]()

For details, see [Torch Profiler Parser](#3.3).

Sources: [recipe/parser/torch_parser.py:28-50](), [docs/recipe/data/data_specification.md:15-23]()

### 3.4. MSTX Preprocessing Utility

The `mstx_preprocessing` utility prepares Ascend profiling data before parsing by invoking `torch_npu.profiler.profiler.analyse` to generate `trace_view.json`. It accepts a profiling-data root directory and skips data for which an `ASCEND_PROFILER_OUTPUT` directory already exists. [docs/recipe/utils/mstx_preprocessing.md:9-15](), [docs/recipe/utils/mstx_preprocessing.md:23-27](), [docs/recipe/utils/mstx_preprocessing.md:47-51]()

For details, see [MSTX Preprocessing Utility](#3.4).

Sources: [docs/recipe/utils/mstx_preprocessing.md:9-15](), [docs/recipe/utils/mstx_preprocessing.md:23-27](), [docs/recipe/utils/mstx_preprocessing.md:47-51]()

### 3.5. NVTX Parser (NVIDIA GPU)

`NvtxClusterParser` handles NVIDIA NVTX trace data stored in JSONL files. The input specification describes `worker_process_*.*.jsonl` files containing NVTX event records, rank metadata, and global timing information. [recipe/parser/nvtx_parser.py:28-60](), [docs/recipe/data/data_specification.md:115-137]()

For details, see [NVTX Parser (NVIDIA GPU)](#3.5).

Sources: [recipe/parser/nvtx_parser.py:28-60](), [docs/recipe/data/data_specification.md:115-137]()

### 3.6. GMM Parser (Expert Load)

`GmmParser` handles GMM expert-load dumps. Its expected input layout includes `step_{integer}`, a role directory, `rank{integer}`, and a `dump_tensor_data` directory containing `group_list.pt` files. [recipe/parser/gmm_parser.py:25-80](), [docs/recipe/data/data_specification.md:228-246]()

For details, see [GMM Parser (Expert Load)](#3.6).

Sources: [recipe/parser/gmm_parser.py:25-80](), [docs/recipe/data/data_specification.md:228-246]()

### 3.7. Memory Parser (Ascend NPU Memory Analysis)

`MemoryClusterParser` is registered as `memory` and parses Ascend memory profiling data. It combines `operator_memory.csv` records with `trace_view.json` data to add call-stack context where available, and uses streaming JSON iteration for large trace files. Its output includes memory-specific fields such as `size_kb`, timing, and cumulative memory metrics. [recipe/parser/memory_parser.py:27-38](), [recipe/parser/memory_parser.py:44-90](), [recipe/parser/memory_parser.py:92-116]()

For details, see [Memory Parser (Ascend NPU Memory Analysis)](#3.7).

Sources: [recipe/parser/memory_parser.py:27-38](), [recipe/parser/memory_parser.py:44-90](), [recipe/parser/memory_parser.py:92-116]()

---

## Data Normalization Summary

Parser outputs use data structures suited to the analysis they support: timeline events, GMM expert-load records, or memory events. The shared parser interface describes `EventRow` records for rank-level event data; `MemoryClusterParser` documents its memory-event output fields. [docs/recipe/developer_guides/baseclusterparser_interface.md:59-67](), [recipe/parser/memory_parser.py:44-90]()

| Output shape | Analysis area | Example fields |
|---|---|---|
| `EventRow` | Timeline events | `name`, `role`, `start_time_ms`, `end_time_ms`, `rank_id` |
| `GmmRow` | GMM expert load | GMM-specific record fields |
| Memory event records | Memory analysis | `name`, `size_kb`, `call_stack`, `total_allocated_mb` |

Sources: [docs/recipe/developer_guides/baseclusterparser_interface.md:59-67](), [recipe/parser/memory_parser.py:44-90]()

---

# Page: BaseClusterParser and Registry

# BaseClusterParser and Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/recipe/data/data_specification.md](docs/recipe/data/data_specification.md)
- [docs/recipe/developer_guides/baseclusterparser_interface.md](docs/recipe/developer_guides/baseclusterparser_interface.md)
- [docs/recipe/developer_guides/extending_guide.md](docs/recipe/developer_guides/extending_guide.md)
- [docs/recipe/developer_guides/rule_extending_guide.md](docs/recipe/developer_guides/rule_extending_guide.md)
- [docs/recipe/overview/architecture.md](docs/recipe/overview/architecture.md)
- [docs/recipe/utils/mstx_preprocessing.md](docs/recipe/utils/mstx_preprocessing.md)
- [recipe/utils/schema.py](recipe/utils/schema.py)

</details>



## Purpose and Scope

This section provides a deep technical dive into `recipe/parser/parser.py`, which forms the architectural core of RL-Insight's offline profiling parser subsystem. It covers the registry pattern (`CLUSTER_PARSER_REGISTRY`, `register_cluster_parser`, `get_cluster_parser_cls`), the abstract contract defined by `BaseClusterParser` (`allocate_prof_data` and `parse_analysis_data`), and the parallel Map-Reduce execution model (`mapper_func` powered by `ProcessPoolExecutor` and `reducer_func`).

Sources: [recipe/parser/parser.py:1-40](), [docs/recipe/developer_guides/baseclusterparser_interface.md:1-8]()

---

## Parser Registry and Factory

RL-Insight uses a central registry and decorator pattern to manage available parsers. This decouples the core offline pipeline from specific profiler backend implementations such as MSTX, NVTX, Torch Profiler, GMM, or Memory.

### Registry Components

| Component | Description | Location |
|:---|:---|:---|
| `CLUSTER_PARSER_REGISTRY` | A dictionary mapping string identifiers (e.g., `"torch"`, `"mstx"`, `"nvtx"`, `"gmm"`, `"memory"`) to their respective parser classes. | [recipe/parser/parser.py:201-201]() |
| `register_cluster_parser` | A decorator used to register new parser classes into the `CLUSTER_PARSER_REGISTRY`. | [recipe/parser/parser.py:204-208]() |
| `get_cluster_parser_cls` | A factory function that retrieves a parser class from the registry by its name. | [recipe/parser/parser.py:211-216]() |

Sources: [recipe/parser/parser.py:201-216]()

### Code Entity Relationship: Registry
The following diagram bridges natural language configuration names to code entities within the parser registry subsystem.

Parser Registration Flow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A[""torch""]
        B[""mstx""]
        C[""nvtx""]
        D[""gmm""]
        E[""memory""]
    end

    subgraph "CodeEntitySpace"
        REG["CLUSTER_PARSER_REGISTRY"]
        TP["TorchClusterParser"]
        MP["MstxClusterParser"]
        NP["NvtxClusterParser"]
        GP["GmmParser"]
        MEMP["MemoryClusterParser"]
        REG_DEC["register_cluster_parser"]
    end

    A -->|Lookup| REG
    B -->|Lookup| REG
    C -->|Lookup| REG
    D -->|Lookup| REG
    E -->|Lookup| REG
    TP -->|DecoratedBy| REG_DEC
    MP -->|DecoratedBy| REG_DEC
    NP -->|DecoratedBy| REG_DEC
    GP -->|DecoratedBy| REG_DEC
    MEMP -->|DecoratedBy| REG_DEC
    REG_DEC -->|InsertsInto| REG
    REG -->|Returns| TP
    REG -->|Returns| MP
    REG -->|Returns| NP
    REG -->|Returns| GP
    REG -->|Returns| MEMP
```
Sources: [recipe/parser/parser.py:201-216](), [docs/recipe/developer_guides/extending_guide.md:24-24]()

---

## BaseClusterParser Interface Contract

The `BaseClusterParser` class [recipe/parser/parser.py:28-28]() provides the structural skeleton for data ingestion and parameter initialization (such as filtering ranks via `rank_list`) [recipe/parser/parser.py:31-39]().

### Abstract Methods
Concrete subclasses must implement two core abstract methods to fulfill the interface contract:

1. **`allocate_prof_data(input_path)`**: Scans the filesystem directory structure to identify distinct ranks and their corresponding file paths, returning a list of `DataMap` objects [recipe/parser/parser.py:135-160](), [docs/recipe/developer_guides/baseclusterparser_interface.md:23-39]().
2. **`parse_analysis_data(profiler_data_path, rank_id, role)`**: The core parsing logic for a single rank/file. It extracts timing events and converts them into structured records (`EventRow`, `GmmRow`, or `MemoryEventRow` dictionaries) with timestamps normalized to milliseconds [recipe/parser/parser.py:162-199](), [docs/recipe/developer_guides/baseclusterparser_interface.md:40-67]().

Sources: [recipe/parser/parser.py:28-39](), [recipe/parser/parser.py:135-199](), [docs/recipe/developer_guides/baseclusterparser_interface.md:19-67]()

---

## Execution Model: Map-Reduce

The `run()` method [recipe/parser/parser.py:41-46]() orchestrates data flow through three distinct phases: data allocation, parallel/serial mapping, and aggregation reduction [docs/recipe/developer_guides/baseclusterparser_interface.md:9-22]().

### 1. Data Allocation
The parser invokes `allocate_prof_data` to produce a list of `DataMap` items containing `rank_id`, `role`, and `profiler_data_path` [recipe/parser/parser.py:43](), [docs/recipe/developer_guides/baseclusterparser_interface.md:23-39]().

### 2. Mapper Phase (`mapper_func`)
The mapper transforms raw files into structured Python collections:
- **Serial Processing**: If only one rank is targeted or present, processing runs in the main thread to avoid multiprocessing overhead [recipe/parser/parser.py:53-55]().
- **Parallel Processing**: For multiple ranks, tasks are dispatched via `ProcessPoolExecutor` with workers capped by `multiprocessing.cpu_count()` [recipe/parser/parser.py:57-67]().
- **Execution**: Each worker runs `_mapper_func` [recipe/parser/parser.py:98-108](), which delegates to `parse_analysis_data` [docs/recipe/developer_guides/baseclusterparser_interface.md:40-49]().

### 3. Reducer Phase (`reducer_func`)
The reducer aggregates worker outputs:
- Flattens lists of event records into a single collection [recipe/parser/parser.py:110-120]().
- Sorts events globally by `start_time_ms` [recipe/parser/parser.py:126-126]().
- Converts the final collection into a `pandas.DataFrame` assigned to `self.events_summary` [recipe/parser/parser.py:127-127]().

Sources: [recipe/parser/parser.py:41-133](), [docs/recipe/developer_guides/baseclusterparser_interface.md:5-22]()

### Code Entity Relationship: Map-Reduce Phases and Methods
The following diagram bridges conceptual Map-Reduce pipeline phases (Natural Language Space) to their corresponding execution methods and classes within the codebase (Code Entity Space).

Map-Reduce Phase to Code Entity Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        P1[""DataAllocation""]
        P2[""MapperExecution""]
        P3[""ReducerAggregation""]
    end

    subgraph "CodeEntitySpace"
        M1["BaseClusterParser.allocate_prof_data"]
        M2["BaseClusterParser.mapper_func"]
        M3["ProcessPoolExecutor"]
        M4["BaseClusterParser._mapper_func"]
        M5["BaseClusterParser.reducer_func"]
        M6["BaseClusterParser.run"]
    end

    P1 -->|Invokes| M1
    P2 -->|Dispatches| M2
    M2 -->|Spawns| M3
    M3 -->|Executes| M4
    P3 -->|Aggregates| M5
    M6 -->|Orchestrates| M1
    M6 -->|Orchestrates| M2
    M6 -->|Orchestrates| M5
```
Sources: [recipe/parser/parser.py:41-133](), [docs/recipe/developer_guides/baseclusterparser_interface.md:9-22]()

### Data Flow Sequence
The following sequence diagram illustrates method calls during `run()` execution.

Internal Data Flow and Method Mapping
```mermaid
sequenceDiagram
    participant Pipeline as "OfflineInsightPipeline"
    participant BCP as "BaseClusterParser.run()"
    participant Alloc as "BaseClusterParser.allocate_prof_data()"
    participant Mapper as "BaseClusterParser.mapper_func()"
    participant PPE as "ProcessPoolExecutor"
    participant Worker as "BaseClusterParser._mapper_func()"
    participant Reducer as "BaseClusterParser.reducer_func()"

    Pipeline->>BCP: "run(input_data)"
    BCP->>Alloc: "allocate_prof_data(input_path)"
    Alloc-->>BCP: "list[DataMap]"
    BCP->>Mapper: "mapper_func(data_maps)"
    
    loop Parallel / Serial Execution
        Mapper->>PPE: "submit(_mapper_func)"
        PPE->>Worker: "parse_analysis_data(path, rank_id, role)"
        Worker-->>PPE: "list[EventRow]"
    end
    
    PPE-->>Mapper: "mapper_res"
    Mapper->>Reducer: "reducer_func(mapper_res)"
    Reducer->>BCP: "pd.DataFrame (self.events_summary)"
    BCP-->>Pipeline: "Return events_summary"
```
Sources: [recipe/parser/parser.py:41-133](), [docs/recipe/developer_guides/baseclusterparser_interface.md:5-22]()

---

## Error Handling and Robustness

`BaseClusterParser` includes safeguards for distributed environments:
- **Missing Data**: If a `profiler_data_path` is empty for a specific rank, `_mapper_func` logs a warning and returns an empty list, allowing other ranks to complete without failing the entire run [recipe/parser/parser.py:104-106]().
- **Worker Exceptions**: Exceptions raised inside parallel workers are caught in the `as_completed` loop, logged alongside their `rank_id`, and prevented from crashing the pipeline runner [recipe/parser/parser.py:73-86]().
- **Type Validation**: The `reducer_func` verifies that `parse_analysis_data` returns a valid `list`, raising a `TypeError` otherwise to prevent silent data corruption [recipe/parser/parser.py:117-120]().

Sources: [recipe/parser/parser.py:73-120]()

---

# Page: MSTX Parser (Ascend NPU)

# MSTX Parser (Ascend NPU)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/recipe/overview/RL_Timeline_quickstart.md](docs/recipe/overview/RL_Timeline_quickstart.md)
- [docs/recipe/overview/gmm_heatmap_quickstart.md](docs/recipe/overview/gmm_heatmap_quickstart.md)
- [recipe/utils/schema.py](recipe/utils/schema.py)

</details>



## Purpose and Scope

This page documents `MstxClusterParser` [recipe/parser/mstx_parser.py:33-33](), a `BaseClusterParser` implementation [recipe/parser/parser.py:28-28]() for Ascend NPU profiling data. It describes discovery of `*_ascend_pt` directories, rank and role metadata, and conversion of `trace_view.json` “Overlap Analysis” events into `EventRow` records. The documented input layout requires `profiler_info_*.json` files under the Ascend profiler directories and `trace_view.json` under `ASCEND_PROFILER_OUTPUT` [docs/recipe/overview/RL_Timeline_quickstart.md:138-143]().

Sources: [recipe/parser/mstx_parser.py:33-33](), [recipe/parser/parser.py:28-28](), [docs/recipe/overview/RL_Timeline_quickstart.md:138-143]()

---

## 1. Data Discovery and Mapping

The parser discovers Ascend profiler directories by their `_ascend_pt` suffix, represented by `Constant.ASCEND_PROFILER_SUFFIX` [recipe/utils/schema.py:146-150](). The profiling-data quickstart specifies that the input root must contain `*_ascend_pt` directories, each with a `profiler_info_*.json` file, and that `trace_view.json` is located in an `ASCEND_PROFILER_OUTPUT` subdirectory [docs/recipe/overview/RL_Timeline_quickstart.md:138-143]().

The discovery and mapping workflow is:

1. **Directory walking:** `allocate_prof_data` traverses the input tree and selects directories matching `Constant.ASCEND_PROFILER_SUFFIX` [recipe/parser/mstx_parser.py:118-127]().
2. **Metadata extraction:** `_get_rank_id` reads rank information from `profiler_info_*.json`; `_get_task_role` obtains the task role using `profiler_metadata.json` and the parser’s role-resolution logic [recipe/parser/mstx_parser.py:184-212](). The schema defines the metadata filenames and directory suffix as constants [recipe/utils/schema.py:146-150]().
3. **Data-map construction:** The parser builds `DataMap` entries that associate rank and role metadata with a profiler-data path [recipe/parser/mstx_parser.py:148-182](). `DataMap` defines `rank_id`, `role`, `profiler_data_path`, and an optional `step` [recipe/utils/schema.py:19-24]().

**Title: MSTX Discovery: Filesystem Inputs to Parser Entities**

```mermaid
graph TD
    subgraph Filesystem["Filesystem inputs"]
        ROOT["input.path"]
        ASCEND["*_ascend_pt"]
        INFO["profiler_info_*.json"]
        META["profiler_metadata.json"]
        TRACE["ASCEND_PROFILER_OUTPUT/trace_view.json"]
    end

    subgraph Parser["MstxClusterParser entities"]
        WALK["allocate_prof_data"]
        MAP["_get_data_map"]
        RANK["_get_rank_id"]
        ROLE["_get_task_role"]
        PATH["_get_profiler_data_path"]
        ROLEMAP["_get_rank_path_with_role"]
        DATAMAP["DataMap"]
    end

    ROOT --> WALK
    WALK --> ASCEND
    ASCEND --> MAP
    MAP --> RANK
    MAP --> ROLE
    INFO --> RANK
    META --> ROLE
    MAP --> ROLEMAP
    ROLEMAP --> PATH
    PATH --> TRACE
    ROLEMAP --> DATAMAP
```

Sources: [recipe/parser/mstx_parser.py:118-135](), [recipe/parser/mstx_parser.py:148-212](), [recipe/utils/schema.py:19-24](), [recipe/utils/schema.py:146-150](), [docs/recipe/overview/RL_Timeline_quickstart.md:138-143]()

---

## 2. Key Functions and Implementation

### `allocate_prof_data`

`allocate_prof_data` traverses the input directory tree to locate `*_ascend_pt` directories and assembles the discovered profiler data into `DataMap` entries [recipe/parser/mstx_parser.py:118-130](). The base parser contract defines allocation as part of the parser workflow [recipe/parser/parser.py:28-180](). The quickstart identifies the input root and required Ascend directory and file layout [docs/recipe/overview/RL_Timeline_quickstart.md:90-93](), [docs/recipe/overview/RL_Timeline_quickstart.md:138-143]().

### `_get_profiler_data_path`

`_get_profiler_data_path` constructs the path to `trace_view.json` beneath `ASCEND_PROFILER_OUTPUT` [recipe/parser/mstx_parser.py:132-135](). These path components are also represented by `Constant.ASCEND_PROFILER_OUTPUT` [recipe/utils/schema.py:146-150]().

### Metadata helpers

`_get_rank_id` extracts rank information from `profiler_info_*.json`, while `_get_task_role` resolves the role using `profiler_metadata.json` and parser path/metadata logic [recipe/parser/mstx_parser.py:184-212](). The resulting rank and role are stored in the `DataMap` fields `rank_id` and `role` [recipe/utils/schema.py:19-24]().

### `parse_analysis_data`

`parse_analysis_data` reads the selected `trace_view.json` and extracts the parser’s timeline event data [recipe/parser/mstx_parser.py:34-116](). The parser focuses on the “Overlap Analysis” process and reduces its duration events into an event record for the associated rank and role [recipe/parser/mstx_parser.py:51-116]().

Sources: [recipe/parser/mstx_parser.py:34-135](), [recipe/parser/mstx_parser.py:184-212](), [recipe/parser/parser.py:28-180](), [recipe/utils/schema.py:19-24](), [recipe/utils/schema.py:146-150](), [docs/recipe/overview/RL_Timeline_quickstart.md:90-93](), [docs/recipe/overview/RL_Timeline_quickstart.md:138-143]()

---

## 3. Overlap Analysis Parsing Logic

The parser identifies the “Overlap Analysis” process in `trace_view.json`, then uses duration events associated with that process to derive the timeline span for the rank and role [recipe/parser/mstx_parser.py:51-114](). It converts the trace timestamps from microseconds to milliseconds using `Constant.US_TO_MS` [recipe/parser/mstx_parser.py:73-114](), [recipe/utils/schema.py:164-166]().

The processing stages are:

1. **Process identification:** The parser scans metadata events (`ph: "M"`) for the process named `"Overlap Analysis"` and resolves its process ID (`pid`) [recipe/parser/mstx_parser.py:51-62]().
2. **Duration-event selection:** It selects duration events (`ph: "X"`) associated with that process [recipe/parser/mstx_parser.py:64-81]().
3. **Span calculation:** It derives the overall start and end timestamps from the selected event timestamps and durations [recipe/parser/mstx_parser.py:73-102]().
4. **Unit conversion and record creation:** It converts the span to milliseconds and constructs an `EventRow` with event name, role, rank, and timing fields [recipe/parser/mstx_parser.py:104-116](). The schema defines the optional fields of `EventRow`, including `name`, `role`, `start_time_ms`, `end_time_ms`, `duration_ms`, and `rank_id` [recipe/utils/schema.py:26-34]().

**Title: `trace_view.json` Overlap Analysis to `EventRow`**

```mermaid
graph LR
    subgraph Trace["trace_view.json"]
        META["ph=M name=Overlap Analysis"]
        EVENT1["ph=X ts dur"]
        EVENT2["ph=X ts dur"]
    end

    subgraph Parser["MstxClusterParser.parse_analysis_data"]
        PID["resolve pid"]
        FILTER["select matching duration events"]
        START["derive start timestamp"]
        END["derive end timestamp"]
        MS["convert microseconds to milliseconds"]
        BUILD["construct EventRow"]
    end

    subgraph Output["recipe.utils.schema"]
        ROW["EventRow"]
    end

    META --> PID
    PID --> FILTER
    EVENT1 --> FILTER
    EVENT2 --> FILTER
    FILTER --> START
    FILTER --> END
    START --> MS
    END --> MS
    MS --> BUILD
    BUILD --> ROW
```

Sources: [recipe/parser/mstx_parser.py:34-116](), [recipe/utils/schema.py:26-34](), [recipe/utils/schema.py:164-166]()

---

## 4. Requirements and Constraints

| Requirement | Details |
|---|---|
| Ascend directory | The input path must contain directories ending in `_ascend_pt` [docs/recipe/overview/RL_Timeline_quickstart.md:138-143](). |
| Rank metadata | Each Ascend profiler directory must contain a `profiler_info_*.json` file [docs/recipe/overview/RL_Timeline_quickstart.md:138-143](). |
| Trace location | `trace_view.json` must be under the `ASCEND_PROFILER_OUTPUT` subdirectory [docs/recipe/overview/RL_Timeline_quickstart.md:138-143](). |
| Offline processing | MSTX profiling data must be parsed offline before use; the quickstart points to the MSTX preprocessing guide [docs/recipe/overview/RL_Timeline_quickstart.md:138-143](). |
| Timeline collection level | The quickstart states that at least level 0 data is required and that `level_none` data is unsupported [docs/recipe/overview/RL_Timeline_quickstart.md:133-140](). |
| Discrete collection | The quickstart requires profiling with `discrete=True` [docs/recipe/overview/RL_Timeline_quickstart.md:133-140](). |
| Overlap Analysis content | The parser looks for an “Overlap Analysis” process entry when parsing the trace [recipe/parser/mstx_parser.py:51-62](). |
| Output schema | Timeline event records use the `EventRow` fields, with required downstream summary keys defined separately by `EVENTKEYS` [recipe/utils/schema.py:26-34](), [recipe/utils/schema.py:46-55](). |

The quickstart provides an MSTX invocation using `timeline.parser.type=mstx` and an input root containing the profiler output [docs/recipe/overview/RL_Timeline_quickstart.md:49-58](). Its documented constraints also state that RL analysis currently processes all ranks and does not support filtering through `input.rank_list` [docs/recipe/overview/RL_Timeline_quickstart.md:133-137]().

Sources: [docs/recipe/overview/RL_Timeline_quickstart.md:49-58](), [docs/recipe/overview/RL_Timeline_quickstart.md:133-143](), [recipe/parser/mstx_parser.py:51-62](), [recipe/utils/schema.py:26-34](), [recipe/utils/schema.py:46-55]()

---

# Page: Torch Profiler Parser

# Torch Profiler Parser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/recipe/overview/RL_Timeline_quickstart.md](docs/recipe/overview/RL_Timeline_quickstart.md)
- [docs/recipe/overview/gmm_heatmap_quickstart.md](docs/recipe/overview/gmm_heatmap_quickstart.md)
- [recipe/utils/schema.py](recipe/utils/schema.py)

</details>



## Purpose and scope

This section documents `TorchClusterParser` (`recipe/parser/torch_parser.py`): its discovery of `.json.gz` profiler files, rank extraction from `distributedInfo.rank`, trace timing aggregation in milliseconds, construction of `DataMap` and `EventRow` records, and handling of empty or invalid input. [recipe/parser/torch_parser.py:28-175](), [recipe/utils/schema.py:19-35]()

Sources: [recipe/parser/torch_parser.py:28-175](), [recipe/utils/schema.py:19-35]()

## Implementation Overview

`TorchClusterParser` is defined in `recipe/parser/torch_parser.py` and registered under the `"torch"` parser key with `@register_cluster_parser`. It configures its input type for compressed JSON trace files, using the `.json.gz` suffix defined in `Constant`. [recipe/parser/torch_parser.py:28-31](), [recipe/utils/schema.py:152-154]()

Sources: [recipe/parser/torch_parser.py:28-31](), [recipe/utils/schema.py:152-154]()

### Data Discovery and Allocation

`allocate_prof_data` scans the configured input directory and identifies profiler trace files for parsing. [recipe/parser/torch_parser.py:110-126]()

1. **File scanning:** Walks the directory tree with `os.walk` and selects files ending in `Constant.TORCH_PROFILER_SUFFIX` (`.json.gz`). [recipe/parser/torch_parser.py:114-117](), [recipe/utils/schema.py:152-154]()
2. **Exclusion:** Skips files whose paths contain `Constant.TORCH_PROFILER_ASYNC_LLM` (`async_llm`). [recipe/parser/torch_parser.py:118-119](), [recipe/utils/schema.py:152-154]()
3. **Role extraction:** Uses the immediate parent directory name as the file’s role. [recipe/parser/torch_parser.py:121]()
4. **Grouping:** `_get_data_map` groups discovered file paths by role. [recipe/parser/torch_parser.py:128-142]()

Sources: [recipe/parser/torch_parser.py:110-142](), [recipe/utils/schema.py:152-154]()

### Rank and Path Resolution

`_get_rank_path_with_role` converts the role-to-path grouping into `DataMap` records for processing. It initializes `rank_id` to `-1`; the parser obtains the actual rank later from the JSON payload’s `distributedInfo.rank` field. `DataMap` defines the intermediate record fields, including `rank_id`, `role`, `profiler_data_path`, and optional `step`. [recipe/parser/torch_parser.py:144-175](), [recipe/utils/schema.py:19-24]()

Sources: [recipe/parser/torch_parser.py:144-175](), [recipe/utils/schema.py:19-24]()

## Trace Parsing Logic and Edge Cases

`parse_analysis_data` processes one compressed trace file, extracts rank and event information, and returns an event record when the input contains valid timing data. [recipe/parser/torch_parser.py:35-108]()

Sources: [recipe/parser/torch_parser.py:35-108]()

### Processing Workflow

1. **Decompression and JSON loading:** Opens the `.json.gz` file with `gzip.open` and loads its JSON content. [recipe/parser/torch_parser.py:41-42]()
2. **Rank identification:** Reads `distributedInfo.rank`. If the rank is missing or negative, the parser logs a warning and returns no records for that file. [recipe/parser/torch_parser.py:53-58]()
3. **Process ID extraction:** Reads the `pid` from the first `traceEvents` entry for the output record’s `tid` field. [recipe/parser/torch_parser.py:66-68]()
4. **Timing aggregation:** Iterates through `traceEvents`, tracking the minimum event start timestamp (`ts`) and maximum event end timestamp (`ts + dur`). [recipe/parser/torch_parser.py:71-81]()
5. **Unit conversion and output:** Converts the aggregated microsecond timings to milliseconds using `Constant.US_TO_MS`, then constructs an `EventRow` containing the role, rank, timing fields, and process identifier. `EventRow` defines the timeline fields used by the parser, including `start_time_ms`, `end_time_ms`, `duration_ms`, and `rank_id`. [recipe/parser/torch_parser.py:90-103](), [recipe/utils/schema.py:26-35](), [recipe/utils/schema.py:164-166]()

Sources: [recipe/parser/torch_parser.py:41-103](), [recipe/utils/schema.py:26-35](), [recipe/utils/schema.py:164-166]()

### Edge Case Handling

- **Empty JSON data:** Returns an empty list when the loaded JSON value is empty or null. [recipe/parser/torch_parser.py:44-46]()
- **Missing or invalid distributed rank:** Logs a warning and returns an empty list when `distributedInfo.rank` is unavailable or negative. [recipe/parser/torch_parser.py:53-58]()
- **Missing or empty `traceEvents`:** Returns an empty list if the trace event list is absent or empty. [recipe/parser/torch_parser.py:60-63]()
- **Invalid event timing:** Skips individual events with negative timestamps or durations. [recipe/parser/torch_parser.py:76-77]()
- **Timing units:** The parser converts microseconds to milliseconds using the shared `US_TO_MS` conversion constant. [recipe/parser/torch_parser.py:90-93](), [recipe/utils/schema.py:164-166]()

Sources: [recipe/parser/torch_parser.py:35-108](), [recipe/utils/schema.py:26-35](), [recipe/utils/schema.py:164-166]()

## System Architecture Diagrams

### Data Entity Mapping

This diagram maps profiler files and directory-derived roles to the parser entities that carry work into trace parsing and produce timeline rows. `DataMap` and `EventRow` are the schema types used at those stages. [recipe/parser/torch_parser.py:110-175](), [recipe/utils/schema.py:19-35]()

| Component | Code entity | Description |
|---|---|---|
| Compressed profiler trace | `.json.gz` | File suffix used to discover Torch profiler inputs. [recipe/utils/schema.py:152-154]() |
| Allocation and grouping | `TorchClusterParser.allocate_prof_data`, `TorchClusterParser._get_data_map` | Finds traces and groups paths by role. [recipe/parser/torch_parser.py:110-142]() |
| Intermediate work record | `DataMap` | Carries rank, role, profiler path, and optional step. [recipe/utils/schema.py:19-24]() |
| Parsed timeline record | `EventRow` | Defines fields including role, rank, and start/end times in milliseconds. [recipe/utils/schema.py:26-35]() |

**Diagram: Torch parser data flow**

```mermaid
graph TD
    subgraph Filesystem_Space["Filesystem Space"]
        A["actor_compute/prof_rank-0.json.gz"]
        B["critic_compute/prof_rank-1.json.gz"]
    end

    subgraph Code_Entity_Space["Code Entity Space"]
        C["TorchClusterParser.allocate_prof_data"]
        D["TorchClusterParser._get_data_map"]
        E["TorchClusterParser._get_rank_path_with_role"]
        F["DataMap"]
        G["TorchClusterParser.parse_analysis_data"]
        H["EventRow"]
    end

    A --> C
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
```

Sources: [recipe/parser/torch_parser.py:110-175](), [recipe/utils/schema.py:19-35]()

### Logical Parsing Sequence

This sequence connects trace-processing operations to the corresponding `TorchClusterParser.parse_analysis_data` behavior, including early returns for invalid rank or empty events. [recipe/parser/torch_parser.py:35-108]()

**Diagram: Trace event extraction and aggregation**

```mermaid
flowchart TD
    Start["TorchClusterParser.parse_analysis_data"]
    Load["gzip.open and json.load"]
    CheckDist["Read distributedInfo.rank"]
    GetEvents["Read traceEvents"]
    Loop["Iterate traceEvents"]
    Calc["Compute event end as ts plus dur"]
    Agg["Track minimum ts and maximum end"]
    Convert["Convert microseconds using Constant.US_TO_MS"]
    Construct["Construct EventRow with rank_id and tid"]
    Return["Return list of EventRow"]

    Start --> Load
    Load --> CheckDist
    CheckDist -- "rank missing or negative" --> WarnRank["Warn and return empty list"]
    CheckDist -- "rank valid" --> GetEvents
    GetEvents -- "missing or empty" --> WarnEvents["Return empty list"]
    GetEvents -- "events present" --> Loop
    Loop --> Calc
    Calc --> Agg
    Agg --> Convert
    Convert --> Construct
    Construct --> Return
```

Sources: [recipe/parser/torch_parser.py:35-108](), [recipe/utils/schema.py:26-35](), [recipe/utils/schema.py:164-166]()

## Key Functions and Classes

### `TorchClusterParser`

`TorchClusterParser` is the concrete parser class registered for Torch profiler input. [recipe/parser/torch_parser.py:28-31]()

| Function or class | Role |
|---|---|
| `TorchClusterParser.allocate_prof_data` | Scans the input tree for `.json.gz` files and prepares data for parsing. [recipe/parser/torch_parser.py:110-126]() |
| `TorchClusterParser.parse_analysis_data` | Processes a trace file, extracts rank and event timing, and constructs timeline output. [recipe/parser/torch_parser.py:35-108]() |
| `TorchClusterParser._get_data_map` | Groups discovered paths by directory-derived role. [recipe/parser/torch_parser.py:128-142]() |
| `TorchClusterParser._get_rank_path_with_role` | Builds `DataMap` entries, initializing the rank for later resolution from the trace payload. [recipe/parser/torch_parser.py:144-175]() |
| `DataMap` | Typed intermediate mapping for rank, role, profiler path, and optional step. [recipe/utils/schema.py:19-24]() |
| `EventRow` | Typed timeline record with event name, role, rank, timing, and optional thread identifier fields. [recipe/utils/schema.py:26-35]() |

Sources: [recipe/parser/torch_parser.py:28-175](), [recipe/utils/schema.py:19-35]()

---

# Page: MSTX Preprocessing Utility

# MSTX Preprocessing Utility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/recipe/data/data_specification.md](docs/recipe/data/data_specification.md)
- [docs/recipe/developer_guides/baseclusterparser_interface.md](docs/recipe/developer_guides/baseclusterparser_interface.md)
- [docs/recipe/developer_guides/extending_guide.md](docs/recipe/developer_guides/extending_guide.md)
- [docs/recipe/developer_guides/rule_extending_guide.md](docs/recipe/developer_guides/rule_extending_guide.md)
- [docs/recipe/overview/architecture.md](docs/recipe/overview/architecture.md)
- [docs/recipe/utils/mstx_preprocessing.md](docs/recipe/utils/mstx_preprocessing.md)

</details>



## Purpose and Scope

The MSTX preprocessing utility, located at `recipe/utils/mstx_preprocessing.py`, prepares Ascend NPU profiling data for offline analysis [docs/recipe/utils/mstx_preprocessing.md:7-14](). It acts as an upstream utility that invokes `torch_npu.profiler.profiler.analyse` to convert raw NPU trace directories into the standard `trace_view.json` artifact required by the MSTX parser (`MstxClusterParser`) [docs/recipe/utils/mstx_preprocessing.md:7-14](). This page documents the script's input directory layout, command-line interface (CLI), lazy dependency loading, idempotency checks, and execution flow.

Sources: [docs/recipe/utils/mstx_preprocessing.md:7-15](), [docs/recipe/data/data_specification.md:58-74]()

---

## 1. Overview and Purpose

Before the offline analysis pipeline parses profiling data, raw Ascend NPU telemetry must be processed into Chrome-trace compatible JSON files [docs/recipe/utils/mstx_preprocessing.md:7-14](). The utility scans a supplied root directory for role-based subdirectories containing `*_ascend_pt` profiling folders [docs/recipe/utils/mstx_preprocessing.md:37-45](). 

### Data Flow and System Integration

The following diagram maps the natural language processing stages to code components in `recipe/utils/mstx_preprocessing.py` and `docs/recipe/data/data_specification.md`:

```mermaid
flowchart LR
    subgraph "Filesystem Space"
        Root["profile-data-path"] --> Role["<role>"]
        Role --> ProfilerDir["*_ascend_pt"]
    end
    subgraph "Code Entity Space"
        ProfilerDir --> Utility["recipe/utils/mstx_preprocessing.py"]
        Utility --> LazyImport["torch_npu (Lazy Import)"]
        LazyImport --> Analyse["torch_npu.profiler.profiler.analyse"]
        Analyse --> OutputDir["ASCEND_PROFILER_OUTPUT"]
        OutputDir --> Trace["trace_view.json"]
        Trace --> Parser["MstxClusterParser"]
    end
```

Sources: [docs/recipe/utils/mstx_preprocessing.md:7-14,37-51](), [docs/recipe/data/data_specification.md:58-74]()

---

## 2. Implementation Details

The utility is structured to perform batch preprocessing across multiple worker roles and ranks efficiently [docs/recipe/utils/mstx_preprocessing.md:11-15]().

### Key Implementation Properties

- **Lazy Import of `torch_npu`:** To allow running environment checks and non-Ascend pipelines without failing on missing Ascend hardware dependencies, `torch_npu` is imported lazily only when preprocessing execution is triggered [docs/recipe/utils/mstx_preprocessing.md:11-15]().
- **Analysis Invocation:** The core processing delegates work to `torch_npu.profiler.profiler.analyse` to transform raw performance dumps [docs/recipe/utils/mstx_preprocessing.md:11-15]().
- **Idempotency Check:** If an `ASCEND_PROFILER_OUTPUT` directory already exists either directly under the `<role>` path or within the `*_ascend_pt` directory, the utility skips preprocessing for that role, preventing redundant work [docs/recipe/utils/mstx_preprocessing.md:47-51]().
- **Error Handling:** If an analysis invocation fails for a specific profiling directory, the utility catches exceptions and writes an error log without crashing the batch run for other roles [docs/recipe/utils/mstx_preprocessing.md:11-15,47-51]().

### Execution Flow

```mermaid
flowchart TD
    Start["python -m recipe.utils.mstx_preprocessing"] --> ParseArgs["Parse profile-data-path"]
    ParseArgs --> WalkDir["Walk <role> directories"]
    WalkDir --> CheckAscend["Locate *_ascend_pt"]
    CheckAscend --> ExistCheck{"ASCEND_PROFILER_OUTPUT exists?"}
    ExistCheck -->|Yes| Skip["Skip role preprocessing"]
    ExistCheck -->|No| ImportNpu["Lazy import torch_npu"]
    ImportNpu --> RunAnalyse["torch_npu.profiler.profiler.analyse"]
    RunAnalyse --> Success{"Succeeded?"}
    Success -->|Yes| GenJSON["Generate trace_view.json"]
    Success -->|No| LogError["Print error log"]
    GenJSON --> Done["Complete"]
    Skip --> Done
    LogError --> Done
```

Sources: [docs/recipe/utils/mstx_preprocessing.md:7-15,23-35,37-51]()

---

## 3. Usage and Requirements

### Directory Structure Requirements

The utility expects the target `profile-data-path` to adhere to a structured layout containing role identifiers and Ascend profiler directories [docs/recipe/utils/mstx_preprocessing.md:37-50](). Following preprocessing, the expected structure contains `trace_view.json` [docs/recipe/data/data_specification.md:58-69]():

```text
<profile-data-path>/
└── <role>/
    └── *_ascend_pt/
        ├── profiler_info_*.json
        └── ASCEND_PROFILER_OUTPUT/
            └── trace_view.json
```

Sources: [docs/recipe/utils/mstx_preprocessing.md:37-50](), [docs/recipe/data/data_specification.md:58-69]()

### CLI Usage

The script can be executed as a module via the Python interpreter, taking the profiling data root path as its single positional argument [docs/recipe/utils/mstx_preprocessing.md:23-35]():

```bash
python -m recipe.utils.mstx_preprocessing <profile-data-path>
```

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `profile-data-path` | Positional Argument | Root directory path containing role subdirectories and `*_ascend_pt` folders [docs/recipe/utils/mstx_preprocessing.md:31-35]() |

Sources: [docs/recipe/utils/mstx_preprocessing.md:23-35]()

---

# Page: NVTX Parser (NVIDIA GPU)

# NVTX Parser (NVIDIA GPU)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recipe/utils/schema.py](recipe/utils/schema.py)

</details>



## Purpose and Scope

The `NvtxClusterParser` is a specialized implementation of the `BaseClusterParser` designed to ingest and process NVIDIA NVTX (NVIDIA Tools Extension) profiling data [recipe/parser/nvtx_parser.py:27-32](). It scans JSONL (JSON Lines) files exported from Nsight Systems (`.jsonl`), extracts high-level application events (`eventType=60`), resolves string references via `StringIds`, extracts rank information from environment metadata, and converts nanosecond timestamps into millisecond values aligned with the RL-Insight standard [recipe/parser/nvtx_parser.py:34-124]().

Sources: [recipe/parser/nvtx_parser.py:27-124]()

---

## Data Discovery and File Scanning

The parser is registered under the key `"nvtx"` and expects multi-json NVTX input data [recipe/parser/nvtx_parser.py:27-32](). 

### Allocation (`allocate_prof_data`)
The `allocate_prof_data` method recursively walks the input directory to locate raw JSONL outputs produced by Nsight Systems [recipe/parser/nvtx_parser.py:126-140]().

1. **File Pattern Matching**: It targets files ending with `.jsonl` as defined by `Constant.NV_PROFILER_SUFFIX` [recipe/parser/nvtx_parser.py:131-135](), [recipe/utils/schema.py:157-157]().
2. **Naming Convention**: Files must conform to the pattern `worker_process_<PID>.<RID>.jsonl`, allowing the parser to extract initial metadata [docs/recipe/overview/RL_Timeline_quickstart.md:151-153]().
3. **Data Mapping**: A `DataMap` object is constructed via `_get_data_map`, initializing `rank_id` to `-1` because the definitive rank is discovered during deep-parsing in `parse_analysis_data` [recipe/parser/nvtx_parser.py:175-180](), [recipe/utils/schema.py:19-24]().

Sources: [recipe/parser/nvtx_parser.py:126-180](), [recipe/utils/schema.py:19-24](), [recipe/utils/schema.py:157-157](), [docs/recipe/overview/RL_Timeline_quickstart.md:151-153]()

---

## Core Parsing Logic (`parse_analysis_data`)

The `parse_analysis_data` method processes target JSONL files line-by-line to maintain low memory overhead [recipe/parser/nvtx_parser.py:34-49](). It extracts and interprets several key record types:

| Record / Schema Key | Purpose | Code Reference |
| :--- | :--- | :--- |
| `StringIds` | Establishes a dictionary mapping integer IDs to descriptive string literals (e.g., function or marker names). | [recipe/parser/nvtx_parser.py:55-60]() |
| `META_DATA_CAPTURE` | Extracts process metadata, specifically parsing the `RANK` environment variable using a regular expression (`rank_pattern`). | [recipe/parser/nvtx_parser.py:43-44](), [recipe/parser/nvtx_parser.py:62-70]() |
| `ANALYSIS_DETAILS` | Provides the global `startTime` serving as the synchronization reference ($T_0$) for timestamps. | [recipe/parser/nvtx_parser.py:72-73]() |
| `NVTX_EVENTS` | Identifies execution ranges where `eventType=60`, representing NVTX start/end markers. | [recipe/parser/nvtx_parser.py:75-76]() |

**Timestamp Conversion**:
Raw NVTX timestamps are recorded in nanoseconds and converted to milliseconds using scale factors defined in `Constant.NS_TO_US` and `Constant.US_TO_MS` [recipe/utils/schema.py:165-166](). The conversion applies the global start time offset: `start_time_ms = (start_ids + global_start_time) / Constant.US_TO_MS / Constant.NS_TO_US` [recipe/parser/nvtx_parser.py:108-110]().

Sources: [recipe/parser/nvtx_parser.py:34-124](), [recipe/utils/schema.py:165-166]()

---

## Data Flow and Architecture

The following diagrams bridge natural language concepts to concrete code entities within `NvtxClusterParser`.

### NVTX Data Extraction Flow
```mermaid
graph TD
    RawFile["worker_process_PID_RID_jsonl"] --> StringIdsTable["JSONL_Entry_StringIds"]
    RawFile --> MetaDataCaptureTable["JSONL_Entry_META_DATA_CAPTURE"]
    RawFile --> AnalysisDetailsTable["JSONL_Entry_ANALYSIS_DETAILS"]
    RawFile --> NvtxEventsTable["JSONL_Entry_NVTX_EVENTS"]

    StringIdsTable -->|"dict_int_str"| Parser["NvtxClusterParser.parse_analysis_data"]
    MetaDataCaptureTable -->|"RANK_regex"| Parser
    AnalysisDetailsTable -->|"startTime"| Parser
    NvtxEventsTable -->|"eventType_60"| Parser

    Parser -->|"EventRow"| EventRowRecord["EventRow_TypedDict"]
```
Sources: [recipe/parser/nvtx_parser.py:34-76](), [recipe/parser/nvtx_parser.py:112-122](), [recipe/utils/schema.py:27-35]()

### Function Interaction Diagram
```mermaid
sequenceDiagram
    participant Pipeline as "OfflineInsightPipeline"
    participant Parser as "NvtxClusterParser"
    participant SchemaConstant as "Constant_schema"

    Pipeline->>Parser: "allocate_prof_data(input_path)"
    Parser->>Parser: "os.walk(input_path)"
    Parser->>Parser: "Filter files by Constant.NV_PROFILER_SUFFIX"
    Parser->>Parser: "_get_data_map()"
    Parser-->>Pipeline: "list[DataMap]"

    Pipeline->>Parser: "parse_analysis_data(path, rank, role)"
    Note over Parser: "Line-by-line JSONL streaming scan"
    Parser->>Parser: "build string_map from 'StringIds'"
    Parser->>Parser: "extract RANK from 'META_DATA_CAPTURE'"
    Parser->>Parser: "retrieve global_start_time from 'ANALYSIS_DETAILS'"
    Parser->>SchemaConstant: "Access NS_TO_US & US_TO_MS"
    Parser->>Parser: "Filter NVTX_EVENTS where eventType=60"
    Parser->>Parser: "Compute start_time_ms and duration_ms"
    Parser-->>Pipeline: "list[EventRow]"
```
Sources: [recipe/parser/nvtx_parser.py:34-140](), [recipe/utils/schema.py:165-166](), [recipe/utils/schema.py:19-24]()

---

## Edge Case Handling

`NvtxClusterParser` implements defensive checks to handle malformed or incomplete profiler exports:

1. **Missing Rank**: If `META_DATA_CAPTURE` does not yield a valid `RANK` environment variable match via regex, a warning is logged and parsing for that file is aborted [recipe/parser/nvtx_parser.py:78-80]().
2. **Missing Global Start Time**: If `ANALYSIS_DETAILS` lacks a `startTime` attribute, time synchronization cannot be performed, resulting in an empty dataset return [recipe/parser/nvtx_parser.py:82-86]().
3. **Unresolved Text IDs**: Event records referencing a `textId` absent from the `StringIds` map are dropped as invalid [recipe/parser/nvtx_parser.py:97-99]().
4. **Incomplete Timing**: Events missing start or end timestamps are discarded [recipe/parser/nvtx_parser.py:101-105]().

Sources: [recipe/parser/nvtx_parser.py:78-106]()

---

## Execution Entrypoint and CLI

Analysis can be invoked via standard CLI commands (`python -m recipe.main`) or wrapper shell scripts (such as `nvtx_exec.sh` equivalents) [docs/recipe/overview/RL_Timeline_quickstart.md:75-80]().

```bash
python -m recipe.main \
    input.path=<nvtx_profiling_data_path> \
    timeline.parser.type=nvtx \
    output.path=<output_path>
```

Passing `timeline.parser.type=nvtx` directs the framework registry to load `NvtxClusterParser` [recipe/parser/nvtx_parser.py:32](). Because rank identifiers are embedded within the JSONL metadata rather than directory structures, rank discovery defaults to `"all"` during initial file allocation [docs/recipe/overview/RL_Timeline_quickstart.md:135-136]().

Sources: [recipe/parser/nvtx_parser.py:32](), [docs/recipe/overview/RL_Timeline_quickstart.md:75-80](), [docs/recipe/overview/RL_Timeline_quickstart.md:135-136]()

---

# Page: GMM Parser (Expert Load)

# GMM Parser (Expert Load)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/recipe/overview/RL_Timeline_quickstart.md](docs/recipe/overview/RL_Timeline_quickstart.md)
- [docs/recipe/overview/gmm_heatmap_quickstart.md](docs/recipe/overview/gmm_heatmap_quickstart.md)
- [recipe/utils/schema.py](recipe/utils/schema.py)

</details>



## Purpose and Scope
This page documents the `GmmParser` subsystem (`recipe/parser/gmm_parser.py`), which is responsible for ingesting, filtering, and normalizing Mixture of Experts (MoE) expert load distribution data from PyTorch tensor files (`*_group_list.pt`) generated during VeRL training runs.

Sources: `[docs/recipe/overview/gmm_heatmap_quickstart.md:5-18]()`, `[recipe/utils/schema.py:37-44]()`

## Overview and Purpose

The `GmmParser` implements the `BaseClusterParser` interface to process MoE-specific profiling artifacts. It scans directory structures generated by tools like `msprobe` within the VeRL framework to identify expert load tensors.

Key responsibilities include:
*   **Path Parsing**: Extracting training metadata (`step`, `rank_id`, `role`) from directory hierarchies using regular expressions.
*   **Data Filtering**: Applying user-defined filters for specific steps, roles, or ranks during allocation.
*   **Tensor Loading**: Reading `.pt` files containing expert token counts using `torch.load` with `weights_only=True` for security.
*   **Data Normalization**: Producing a standardized set of `GmmRow` records (represented as dictionaries) for downstream heatmap visualization.

Sources: `[docs/recipe/overview/gmm_heatmap_quickstart.md:46-71]()`, `[recipe/utils/schema.py:37-44]()`

## Implementation Details

### Directory Scanning and Allocation
The parser uses `allocate_prof_data` to recursively scan the input path for files matching the pattern `*group_list.pt`. It strictly enforces that these files reside within a `dump_tensor_data` directory.

The metadata is extracted from the file path:
*   **Rank ID**: Extracted via path regex looking for `rank(\d+)`.
*   **Step**: Extracted via path regex looking for `step_(\d+)`.
*   **Role/Stage**: Identified as the directory immediately following the `step_N` directory in the path parts.

Sources: `[docs/recipe/overview/gmm_heatmap_quickstart.md:46-71]()`

### Data Flow Diagram
The following diagram illustrates the transition from natural language domain concepts to code entities during GMM parsing.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RootDirectory["RootDirectory"]
        TrainingStep["TrainingStep"]
        ModelRole["ModelRole"]
        DeviceRank["DeviceRank"]
        ExpertLoadTensor["ExpertLoadTensor"]
    end

    subgraph "CodeEntitySpace"
        GmmParserAllocate["GmmParser.allocate_prof_data()"]
        GmmParserStep["GmmParser._extract_step_from_path()"]
        GmmParserLoad["GmmParser._load_group_list()"]
        GmmParserParse["GmmParser.parse_analysis_data()"]
        GmmRowDict["GmmRowDict"]
    end

    RootDirectory --> GmmParserAllocate
    GmmParserAllocate -- "rglob('*group_list.pt')" --> ExpertLoadTensor
    ExpertLoadTensor --> GmmParserStep
    GmmParserStep -- "regex step_(\d+)" --> TrainingStep
    ExpertLoadTensor --> GmmParserParse
    GmmParserParse -- "torch.load(weights_only=True)" --> GmmParserLoad
    GmmParserLoad --> GmmRowDict
    GmmRowDict -- "Fields: role, rank_id, step, stage, expert_index, load" --> GmmVisualizer["GmmVisualizer"]
```
Sources: `[docs/recipe/overview/gmm_heatmap_quickstart.md:46-71]()`, `[recipe/utils/schema.py:37-44]()`

### Core Functions and Methods

| Function / Method | Description |
| :--- | :--- |
| `allocate_prof_data` | Scans the filesystem and returns a list of `DataMap` objects containing metadata and file paths. |
| `_load_group_list` | Uses `torch.load` with `weights_only=True` to safely load tensors, converting them to 1D numpy arrays. |
| `parse_analysis_data` | The primary mapper function. It loads the tensor, extracts the operation index from the filename using regex, and creates one dictionary per expert index. |
| `reducer_func` | Aggregates results from all ranks/steps and sorts them by `step`, `role`, `rank_id`, `stage`, and `expert_index`. |
| `_training_step_from_path` | Helper to resolve the integer training step from the file path. |

Sources: `[docs/recipe/overview/gmm_heatmap_quickstart.md:46-71]()`, `[recipe/utils/schema.py:37-44]()`

### Data Fixture Structure
The parser expects a specific directory structure, as demonstrated in the project's data fixtures and documentation:

```text
gmm_dump/
├── step_1/
│   ├── actor_compute_log_prob/
│   │   └── rank0/
│   │       └── dump_tensor_data/
│   │           ├── NPU.npu_grouped_matmul.0.forward.kwargs.group_list.pt
│   │           └── NPU.npu_grouped_matmul.1.forward.kwargs.group_list.pt
```

*   **Step**: `step_1`
*   **Role**: `actor_compute_log_prob`
*   **Rank**: `rank0`
*   **Stage/Op Index**: Extracted from filename (e.g., `0` from `npu_grouped_matmul.0.forward...`) using regular expressions.
*   **File Content**: A serialized PyTorch tensor where the value at each index is the token count load for that specific expert.

Sources: `[docs/recipe/overview/gmm_heatmap_quickstart.md:46-71]()`

## Execution and Filtering Logic

The configuration and CLI execution map parameters into the parser instance for targeted filtering:

```mermaid
graph LR
    subgraph "CLIAndShell"
        StepCLI["heatmap.parser.step"]
        RoleCLI["heatmap.parser.role"]
        RankCLI["input.rank_list"]
    end

    subgraph "GmmParserClass"
        StepList["GmmParser._step_list"]
        RoleVal["GmmParser._role"]
        RankList["GmmParser._rank_list"]
    end

    StepCLI --> StepList
    RoleCLI --> RoleVal
    RankCLI --> RankList
```
Sources: `[docs/recipe/overview/gmm_heatmap_quickstart.md:77-113]()`

### Filtering Logic During Allocation
The parser applies filters during the `allocate_prof_data` phase to minimize unnecessary I/O:
1.  **Rank Filter**: If `rank_list` is not `all`, files where the extracted `rank_id` is outside the list are skipped.
2.  **Step Filter**: Matches the extracted step against `self._step_list`.
3.  **Role Filter**: Matches the directory name (stage) immediately following the step directory against `self._role`.

Sources: `[docs/recipe/overview/gmm_heatmap_quickstart.md:98-113]()`

---

# Page: Memory Parser (Ascend NPU Memory Analysis)

# Memory Parser (Ascend NPU Memory Analysis)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/recipe/developer_guides/memory_guide.md](docs/recipe/developer_guides/memory_guide.md)
- [docs/recipe/overview/memory_quickstart.md](docs/recipe/overview/memory_quickstart.md)
- [recipe/parser/memory_parser.py](recipe/parser/memory_parser.py)

</details>



The Memory Parser is a specialized component within RL-Insight designed to analyze memory allocation behavior on Ascend NPUs. It correlates low-level memory events from the Ascend Profiler with high-level Python call stacks, enabling developers to identify the specific source code responsible for memory bottlenecks in Reinforcement Learning (RL) training workloads [docs/recipe/overview/memory_quickstart.md:19-25](), [docs/recipe/developer_guides/memory_guide.md:9-16]().

### Purpose and Scope

The `MemoryClusterParser` [recipe/parser/memory_parser.py:33-33]() processes outputs generated by the Ascend Profiler. Its primary goal is to enrich memory allocation records with contextual information, such as the RL role (e.g., `actor_update`), rank ID, and the exact Python call stack at the time of allocation [docs/recipe/developer_guides/memory_guide.md:9-16](). It produces `MemoryEventRow` records which are then validated and passed to the visualization layer or returned as structured DataFrames [docs/recipe/developer_guides/memory_guide.md:39-44](). This page references `docs/recipe/overview/memory_quickstart.md` and `docs/recipe/developer_guides/memory_guide.md`.

Sources: [recipe/parser/memory_parser.py:33-33](), [docs/recipe/overview/memory_quickstart.md:17-25](), [docs/recipe/developer_guides/memory_guide.md:9-44]()

---

### System Architecture and Data Flow

The Memory Parser follows the standard RL-Insight "Map-Reduce" parsing pattern implemented across the recipe offline analysis pipeline [docs/recipe/developer_guides/memory_guide.md:30-41](). It utilizes `ijson` for streaming large JSON files to maintain a low memory footprint during analysis [recipe/parser/memory_parser.py:113-116]().

#### Memory Analysis Data Flow
The following diagram illustrates how raw profiler files are structured and transformed into structured `MemoryEventRow` records.

**Diagram: Memory Parser Data Transformation**
```mermaid
graph TD
    subgraph InputSpace["Ascend Profiler Files"]
        A["operator_memory.csv"]
        B["trace_view.json"]
        C["profiler_info_*.json"]
        D["profiler_metadata.json"]
    end

    subgraph MemoryClusterParserLogic["MemoryClusterParser Logic"]
        direction TB
        E["allocate_prof_data()"]
        F["_build_call_stack_index()"]
        G["_parse_operator_memory()"]
        H["_match_call_stack()"]
    end

    subgraph OutputSpace["OutputSpace"]
        I["MemoryEventRow (TypedDict)"]
        J["pd.DataFrame (MEMORY_SUMMARY)"]
    end

    C & D --> E
    E -- "DataMap" --> F
    B -- "ijson streaming" --> F
    F -- "Index (bisect)" --> H
    A -- "CSV rows" --> G
    G --> H
    H --> I
    I -- "reducer_func" --> J
```
Sources: [recipe/parser/memory_parser.py:132-151](), [docs/recipe/developer_guides/memory_guide.md:18-50]()

#### Code Entity Mapping
This diagram bridges natural language concepts to specific code entities and data structures defined in the codebase.

**Diagram: Code Entity Relationship**
```mermaid
classDiagram
    class BaseClusterParser {
        <<abstract>>
        +run()
        +allocate_prof_data()*
        +parse_analysis_data()*
        +reducer_func()
    }

    class MemoryClusterParser {
        +input_type: DataEnum.ASCEND_MEMORY
        +allocate_prof_data()
        +parse_analysis_data()
        -_build_call_stack_index()
        -_parse_operator_memory()
        -_match_call_stack()
    }

    class MemoryEventRow {
        <<TypedDict>>
        +name: str
        +role: str
        +rank_id: int
        +call_stack: str
        +call_stack_top: str
        +size_kb: float
        +start_time_ms: float
        +total_active_mb: float
    }

    BaseClusterParser <|-- MemoryClusterParser
    MemoryClusterParser ..> MemoryEventRow : produces
```
Sources: [recipe/parser/memory_parser.py:33-130](), [docs/recipe/developer_guides/memory_guide.md:52-77](), [recipe/utils/schema.py:75-116]()

Sources: [recipe/parser/memory_parser.py:33-151](), [docs/recipe/developer_guides/memory_guide.md:18-77](), [recipe/utils/schema.py:75-116]()

---

### Implementation Details

#### Key Classes and Data Structures
- **`MemoryClusterParser`**: The main parser class registered under the type `"memory"` via `@register_cluster_parser` [recipe/parser/memory_parser.py:32-33]().
- **`MemoryEventRow`**: A `TypedDict` defining the schema for memory events, including `size_kb`, `call_stack`, `call_stack_top`, and various memory pool metrics [recipe/utils/schema.py:75-116]().
- **`DataEnum`**: Uses `ASCEND_MEMORY` (input) and `MEMORY_SUMMARY` (output/visualizer input) [recipe/parser/memory_parser.py:127-127](), [docs/recipe/developer_guides/memory_guide.md:99-103]().
- **Discrete Collection**: Requires profiling data collected with `discrete=True` at `Level0` or above [docs/recipe/overview/memory_quickstart.md:59-59]().

Sources: [recipe/parser/memory_parser.py:32-128](), [docs/recipe/developer_guides/memory_guide.md:99-107]()

#### 1. Data Allocation (`allocate_prof_data`)
The parser scans the input directory for `*_ascend_pt` folders. It extracts the `rank_id` from `profiler_info_*.json` and the `role` from `profiler_metadata.json` [docs/recipe/developer_guides/memory_guide.md:136-155](). Unlike the MSTX parser which points to a single file, the Memory Parser `DataMap` points to the `ASCEND_PROFILER_OUTPUT` directory to access multiple files simultaneously [recipe/parser/memory_parser.py:148-151](), [docs/recipe/developer_guides/memory_guide.md:136-155]().

Sources: [recipe/parser/memory_parser.py:132-155](), [docs/recipe/developer_guides/memory_guide.md:136-155]()

#### 2. Call-Stack Indexing (`_build_call_stack_index`) and ijson Streaming
To associate memory allocations with source code, the parser builds a temporal index from `trace_view.json`:
- It filters for events where `cat == "cpu_op"` and the `args` field contains a `"Call stack"` [recipe/parser/memory_parser.py:99-101]().
- It uses `ijson` for streaming iteration (`ijson.items(f, "item")`) to avoid loading the entire `trace_view.json` file (which can reach hundreds of megabytes) into memory at once [recipe/parser/memory_parser.py:113-116]().
- Events are grouped by operator name and sorted by timestamp (`ts`) ascending [recipe/parser/memory_parser.py:101-101]().

Sources: [recipe/parser/memory_parser.py:99-116](), [docs/recipe/developer_guides/memory_guide.md:183-192]()

#### 3. Matching Algorithm (`_match_call_stack`) with Bisect
Memory allocations in `operator_memory.csv` do not contain call stacks. The parser matches them using a bisect-based strategy:
- For a memory event at `Allocation Time`, it searches the index for the same operator name.
- It uses `bisect.bisect_right` to find the `cpu_op` entry whose `ts` is the largest value `<= Allocation Time` [recipe/parser/memory_parser.py:102-106]().
- This works because `ts` is the operator start time and `Allocation Time` is the moment the operator internally calls a memory allocator, so `Allocation Time >= ts` [recipe/parser/memory_parser.py:104-106]().

Sources: [recipe/parser/memory_parser.py:92-110](), [docs/recipe/developer_guides/memory_guide.md:195-205]()

---

### Usage and Configuration

#### CLI Integration
To run the memory analysis, use the following flags with the recipe entrypoint [docs/recipe/overview/memory_quickstart.md:99-108]():
- `memory.parser.type=memory`: Selects the `MemoryClusterParser` [docs/recipe/overview/memory_quickstart.md:105-105]().
- `memory.visualizer.type=memory_html`: Selects the `MemoryVisualizer` [docs/recipe/overview/memory_quickstart.md:106-106]().

```bash
python -m recipe.main \
    input.path=<profiling_data_path> \
    memory.parser.type=memory \
    memory.visualizer.type=memory_html \
    output.path=<output_path>
```

Sources: [docs/recipe/overview/memory_quickstart.md:99-108]()

#### Prerequisite: Preprocessing and Data Requirements
The parser requires the `ASCEND_PROFILER_OUTPUT` directory to contain `operator_memory.csv` and `trace_view.json` [docs/recipe/overview/memory_quickstart.md:42-64](). If raw binary files exist, the `mstx_preprocessing` utility must be run first [docs/recipe/overview/memory_quickstart.md:89-93]().

| Requirement | Value / Description |
| :--- | :--- |
| Profiler | Ascend Profiler (`*_ascend_pt`) [docs/recipe/overview/memory_quickstart.md:47-49]() |
| Collection Mode | `discrete=True` [docs/recipe/overview/memory_quickstart.md:59-59]() |
| Minimum Level | `Level0` or above [docs/recipe/overview/memory_quickstart.md:59-59]() |
| Key Files | `operator_memory.csv`, `trace_view.json`, `profiler_info_*.json`, `profiler_metadata.json` [docs/recipe/overview/memory_quickstart.md:60-64]() |

Sources: [docs/recipe/overview/memory_quickstart.md:42-78]()

---

### Output Specification

The primary parser output is a `pd.DataFrame` containing `MemoryEventRow` records [recipe/parser/memory_parser.py:37-44]() where each row represents a memory allocation or deallocation event.

| Column | Type | Description |
| :--- | :--- | :--- |
| `name` | str | Operator name (e.g., `aten::empty`, `aten::matmul`) [recipe/parser/memory_parser.py:49-50]() |
| `role` | str | RL role inferred from `profiler_metadata.json` (e.g., `actor_update`) [recipe/parser/memory_parser.py:54-56]() |
| `rank_id` | int | Rank ID extracted from `profiler_info_*.json` [recipe/parser/memory_parser.py:57-58]() |
| `call_stack` | str | Full Python call stack separated by `";\r\n"` [recipe/parser/memory_parser.py:59-63]() |
| `call_stack_top` | str | First line of call stack (user-code entry point) [recipe/parser/memory_parser.py:67-69]() |
| `size_kb` | float | Memory change in KB (Positive = Alloc, Negative = Free) [recipe/parser/memory_parser.py:70-72]() |
| `start_time_ms` | float | Timestamp in milliseconds [recipe/parser/memory_parser.py:73-77]() |
| `duration_ms` | float | Allocation lifetime in milliseconds (0.0 if not released) [recipe/parser/memory_parser.py:78-81]() |
| `total_allocated_mb` | float | Cumulative allocated memory (MB) [recipe/parser/memory_parser.py:82-84]() |
| `total_reserved_mb` | float | Cumulative reserved memory (MB) [recipe/parser/memory_parser.py:85-86]() |
| `total_active_mb` | float | Cumulative active memory (MB) [recipe/parser/memory_parser.py:87-88]() |
| `device_type` | str | Device type string (e.g., `NPU:0`) [recipe/parser/memory_parser.py:89-89]() |

Sources: [recipe/parser/memory_parser.py:44-90](), [docs/recipe/overview/memory_quickstart.md:175-191]()

---

# Page: Recipe: Visualizer Subsystem

# Recipe: Visualizer Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recipe/data/data_checker.py](recipe/data/data_checker.py)
- [recipe/data/rules.py](recipe/data/rules.py)
- [recipe/visualizer/__init__.py](recipe/visualizer/__init__.py)
- [recipe/visualizer/memory_template.html](recipe/visualizer/memory_template.html)
- [recipe/visualizer/memory_visualizer.py](recipe/visualizer/memory_visualizer.py)

</details>



The **Visualizer Subsystem** is the final stage of the RL-Insight offline analysis pipeline. It transforms processed performance data (typically in the form of a `pd.DataFrame`) into visual representations, primarily interactive HTML Gantt charts, static PNG images, expert load heatmaps for Mixture-of-Experts (MoE) models, or specialized NPU memory allocation timelines. This layer is decoupled from the data parsing logic, allowing the same visualization engine to support multiple profiler sources as long as they conform to the required data schema [recipe/visualizer/visualizer.py:23-31]().

As a parent page, this section provides a high-level overview of the visualizer registry and its four primary implementations. For deeper technical details, refer to the respective child pages linked below:
- [BaseVisualizer, Registry, and RLTimelineVisualizer](#4.1) — Documents base classes, registry decorators, and pipeline wiring.
- [Gantt Chart Generation](#4.2) — Deep dive into preprocessing, downsampling, and Plotly figure assembly.
- [GMM Expert Load Heatmap Visualizer](#4.3) — Documents MoE expert load heatmaps and phase detection.
- [Memory Visualizer (Interactive HTML Timeline)](#4.4) — Documents dual-chart memory timeline generation, sidecars, and large-scale segmentation.

### High-Level Architecture

The subsystem employs a registry pattern to manage different visualization outputs. The `RLTimelineVisualizer`, `RLTimelinePNGVisualizer`, `GmmVisualizer`, and `MemoryVisualizer` act as the primary orchestrators for their respective formats, while the `CLUSTER_VISUALIZER_REGISTRY` maintains a mapping of available visualization implementations [recipe/visualizer/visualizer.py:34-44]().

#### System Component Mapping
The following diagram illustrates how high-level visualization concepts map to specific code entities within the `recipe/visualizer/` directory.

**Visualizer Logic Flow**
```mermaid
graph TD
    subgraph Natural_Language_Space
        A["VisualizerFactory"]
        B["HTMLVisualization"]
        C["PNGVisualization"]
        D["GMMHeatmap"]
        E["MemoryTimeline"]
        F["AbstractInterface"]
        G["RegistryStorage"]
    end

    subgraph Code_Entity_Space
        A1["get_cluster_visualizer_cls"]
        B1["RLTimelineVisualizer"]
        C1["RLTimelinePNGVisualizer"]
        D1["GmmVisualizer"]
        E1["MemoryVisualizer"]
        F1["BaseVisualizer"]
        G1["CLUSTER_VISUALIZER_REGISTRY"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
    E --- E1
    F --- F1
    G --- G1

    A1 -->|"looks up in"| G1
    A1 -->|"returns"| B1
    A1 -->|"returns"| C1
    A1 -->|"returns"| D1
    A1 -->|"returns"| E1
    B1 --"inherits"--> F1
    C1 --"inherits"--> F1
    D1 --"inherits"--> F1
    E1 --"inherits"--> F1
```
Sources: [recipe/visualizer/visualizer.py:23-52](), [recipe/visualizer/__init__.py:15-32](), [recipe/visualizer/memory_visualizer.py:33-43]()

---

### BaseVisualizer, Registry, and RLTimelineVisualizer

The visualizer layer is built on an extensible registration system that allows the `OfflineInsightPipeline` to swap between output formats via configuration [recipe/visualizer/visualizer.py:23-52]().

*   **BaseVisualizer**: An abstract base class defining the `run(data)` interface and setting the default input handling [recipe/visualizer/visualizer.py:23-31]().
*   **Registry Pattern**: Uses `CLUSTER_VISUALIZER_REGISTRY` to store mappings between strings and their corresponding `BaseVisualizer` subclasses [recipe/visualizer/visualizer.py:34-44]().
*   **Factory Method**: `get_cluster_visualizer_cls(name)` retrieves the appropriate class from the registry based on the pipeline configuration [recipe/visualizer/visualizer.py:47-52]().
*   **Implementations**:
    *   `RLTimelineVisualizer`: Registered as `"html"`, generates interactive Plotly-based HTML files [recipe/visualizer/timeline_visualizer.py:15-16]().
    *   `RLTimelinePNGVisualizer`: Registered as `"png"`, generates static images using the `kaleido` engine [recipe/visualizer/timeline_visualizer.py:16-16]().

For details on the visualizer class hierarchy, the configuration parameters, and the `run()` dispatch logic, see **[BaseVisualizer, Registry, and RLTimelineVisualizer](#4.1)**.

Sources: [recipe/visualizer/visualizer.py:23-52](), [recipe/visualizer/__init__.py:15-32](), [recipe/visualizer/timeline_visualizer.py:15-16]()

---

### Gantt Chart Generation

The primary logic for creating the RL Timeline resides in a series of data processing steps. Both HTML and PNG visualizers share similar logic for preparing the data before rendering.

**Data Transformation Pipeline**
```mermaid
flowchart LR
    input["RawDataFrame"] --> preprocess["load_and_preprocess"]
    preprocess --> merge["merge_short_events"]
    merge --> downsample["downsample_if_needed"]
    downsample --> build["build_traces"]
    build --> assemble["assemble_figure / assemble_static_figure"]
    assemble --> output["HTML / PNG File"]
```
Sources: [recipe/visualizer/timeline_visualizer.py:15-16]()

#### Key Pipeline Stages:
1.  **Preprocessing**: Normalizes column names, filters invalid rows, and aligns all timestamps to a relative offset [recipe/visualizer/timeline_visualizer.py:15-16]().
2.  **Event Merging**: Consolidates events shorter than a specific threshold to reduce visual noise [recipe/visualizer/timeline_visualizer.py:15-16]().
3.  **Downsampling**: Performs per-domain sampling when record counts exceed limits to ensure performance [recipe/visualizer/timeline_visualizer.py:15-16]().
4.  **Y-Axis Mapping**: Calculates vertical spacing and labels based on the combination of roles and rank IDs [recipe/visualizer/timeline_visualizer.py:15-16]().
5.  **Figure Assembly**: Generates Plotly traces and assembles the final figure with layout configurations [recipe/visualizer/timeline_visualizer.py:15-16]().

For a deep dive into the helper functions and `FigureConfig` fields, see **[Gantt Chart Generation](#4.2)**.

Sources: [recipe/visualizer/timeline_visualizer.py:15-16]()

---

### GMM Expert Load Heatmap Visualizer

The `GmmVisualizer` is a specialized visualizer for Mixture-of-Experts (MoE) workloads, visualizing load distribution across experts over training steps and layers [recipe/visualizer/gmm_visualizer.py:21-22]().

*   **Phase Detection**: Detects forward phases by identifying consecutive identical expert load signatures and truncates backward/recompute phases using a `gmm_per_layer` threshold [recipe/visualizer/gmm_visualizer.py:21-22]().
*   **Heatmap Assembly**: Uses `matplotlib` to render a heatmap where the Y-axis represents layers and the X-axis represents expert indices [recipe/visualizer/gmm_visualizer.py:21-22]().
*   **Visual Cues**: Includes a segment color bar on the left to distinguish between steps, roles, and ranks [recipe/visualizer/gmm_visualizer.py:21-22]().

For details on the phase detection algorithm, heatmap assembly, and output configuration, see **[GMM Expert Load Heatmap Visualizer](#4.3)**.

Sources: [recipe/visualizer/gmm_visualizer.py:21-22]()

---

### Memory Visualizer (Interactive HTML Timeline)

The `MemoryVisualizer` generates a specialized interactive HTML timeline for analyzing Ascend NPU memory allocation behavior [recipe/visualizer/memory_visualizer.py:33-40]().

*   **Dual-Chart Architecture**: Produces a self-contained HTML page using `memory_template.html` [recipe/visualizer/memory_template.html:1-42]() that features:
    *   **Chart 1**: A cumulative memory usage trend line over time [recipe/visualizer/memory_visualizer.py:59-60]().
    *   **Chart 2**: An operator Gantt chart showing individual allocation lifecycles [recipe/visualizer/memory_visualizer.py:61-62]().
*   **Data Optimization**: Employs `_MAX_TIMELINE_POINTS=2000` downsampling for the trend line and deduplication mechanisms to manage file sizes [recipe/visualizer/memory_visualizer.py:45-45](), [recipe/visualizer/memory_visualizer.py:177-182]().
*   **Interactive Details**: Provides a detail panel displaying operator metadata and full call stacks when a bar is clicked [recipe/visualizer/memory_template.html:44-46]().
*   **Large-Data Handling**: Supports segmentation logic to split results into multiple HTML files for million-scale events [recipe/visualizer/memory_visualizer.py:115-119]().

For details on the interactive HTML output, sidecar data handling, and large-data segmentation logic, see **[Memory Visualizer (Interactive HTML Timeline)](#4.4)**.

Sources: [recipe/visualizer/memory_visualizer.py:33-182](), [recipe/visualizer/memory_template.html:1-120]()

---

### Summary of Visualizer Components

| Component | File Reference | Responsibility |
| :--- | :--- | :--- |
| `CLUSTER_VISUALIZER_REGISTRY` | [recipe/visualizer/visualizer.py:34-44]() | Dictionary mapping string keys to visualizer classes. |
| `BaseVisualizer` | [recipe/visualizer/visualizer.py:23-31]() | Abstract interface for all visualization modules. |
| `RLTimelineVisualizer` | [recipe/visualizer/timeline_visualizer.py:15-15]() | Main class for interactive HTML timeline generation. |
| `RLTimelinePNGVisualizer` | [recipe/visualizer/timeline_visualizer.py:16-16]() | Main class for static PNG timeline generation using Kaleido. |
| `GmmVisualizer` | [recipe/visualizer/gmm_visualizer.py:21-22]() | Specialized visualizer for MoE expert load heatmaps. |
| `MemoryVisualizer` | [recipe/visualizer/memory_visualizer.py:33-40]() | Specialized visualizer for NPU memory allocation timelines. |
| `get_cluster_visualizer_cls` | [recipe/visualizer/visualizer.py:47-52]() | Factory function to retrieve registered visualizers. |

Sources: [recipe/visualizer/visualizer.py:23-52](), [recipe/visualizer/__init__.py:15-32](), [recipe/visualizer/memory_visualizer.py:33-42]()

---

# Page: BaseVisualizer, Registry, and RLTimelineVisualizer

# BaseVisualizer, Registry, and RLTimelineVisualizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recipe/visualizer/__init__.py](recipe/visualizer/__init__.py)

</details>



## Purpose and Scope

This page documents the visualization base layer in `recipe/visualizer/visualizer.py`: the abstract `BaseVisualizer`, the `CLUSTER_VISUALIZER_REGISTRY`, the `register_cluster_visualizer` decorator, and the `get_cluster_visualizer_cls` factory. It also covers the timeline implementations `RLTimelineVisualizer` (HTML) and `RLTimelinePNGVisualizer` (PNG), the configuration keys that drive them (`output.path`, `timeline.visualizer.width`, `timeline.visualizer.scale`), and how the visualizer is selected and invoked by `OfflineInsightPipeline`.

Sources: `[recipe/visualizer/visualizer.py:23-52]`, `[recipe/visualizer/__init__.py:15-32]`, `[recipe/pipeline/offline_insight_pipeline.py:22-57]`

---

## Package Exports

`recipe/visualizer/__init__.py` re-exports the visualizer classes and the factory, so callers import from `recipe.visualizer` rather than from submodules.

| Symbol | Source module | Export line |
|:---|:---|:---|
| `RLTimelineVisualizer` | `.timeline_visualizer` | `[recipe/visualizer/__init__.py:15]()` |
| `RLTimelinePNGVisualizer` | `.timeline_visualizer` | `[recipe/visualizer/__init__.py:16]()` |
| `BaseVisualizer`, `get_cluster_visualizer_cls` | `.visualizer` | `[recipe/visualizer/__init__.py:17-20]()` |
| `GmmVisualizer` | `.gmm_visualizer` | `[recipe/visualizer/__init__.py:21]()` |
| `MemoryVisualizer` | `.memory_visualizer` | `[recipe/visualizer/__init__.py:22]()` |

The `__all__` list at `[recipe/visualizer/__init__.py:25-32]()` enumerates the public names. Importing `recipe.visualizer` therefore loads all four visualizer modules, which is how their registration decorators run.

Sources: `[recipe/visualizer/__init__.py:15-32]`

---

## Architecture and Registry System

The visualization layer uses a registry-based factory. `OfflineInsightPipeline` never names a concrete class; it resolves a string (`"html"`, `"png"`, `"gmm_heatmap"`, `"memory_html"`) from config to a class through `get_cluster_visualizer_cls`. New visualizers are added by decorating a subclass with `register_cluster_visualizer`.

### Key Components

| Component | Role | Location |
|:---|:---|:---|
| `BaseVisualizer` | Abstract base class defining `input_type`, `__init__(config)`, and `run(data)`. | `[recipe/visualizer/visualizer.py:23-31]()` |
| `CLUSTER_VISUALIZER_REGISTRY` | Dict mapping type string to `BaseVisualizer` subclass. | `[recipe/visualizer/visualizer.py:34]()` |
| `register_cluster_visualizer` | Class decorator that inserts the subclass into the registry. | `[recipe/visualizer/visualizer.py:37-44]()` |
| `get_cluster_visualizer_cls` | Factory that looks up a class by name. | `[recipe/visualizer/visualizer.py:47-52]()` |

The parser subsystem uses the same pattern (`get_cluster_parser_cls`, imported at `[recipe/pipeline/offline_insight_pipeline.py:18]()`), so the two registries are symmetric.

**Bridge Diagram: Natural Language to Code Entity Space (Registry)**

```mermaid
graph TD
    subgraph NL["NaturalLanguageSpace"]
      A["VisualizerTypeString"]
      B["VisualizerPluginContract"]
    end
    subgraph CODE["CodeEntitySpace"]
      C["CLUSTER_VISUALIZER_REGISTRY"]
      D["BaseVisualizer"]
      E["register_cluster_visualizer"]
      F["get_cluster_visualizer_cls"]
    end
    A --> F
    F --> C
    E --> C
    B --> D
    D --> E
```

Sources: `[recipe/visualizer/visualizer.py:23-52]`, `[recipe/visualizer/__init__.py:17-20]`, `[recipe/pipeline/offline_insight_pipeline.py:18-19]`

---

## Pipeline Wiring and Data Flow

`OfflineInsightPipeline.__init__` reads three config sections in a fixed priority order and picks the parser and visualizer from whichever has a non-null parser type:

1. `timeline.parser.type` → `timeline.visualizer.type` (`[recipe/pipeline/offline_insight_pipeline.py:30-32]()`)
2. `memory.parser.type` → `memory.visualizer.type` (`[recipe/pipeline/offline_insight_pipeline.py:33-35]()`)
3. `heatmap.parser.type` → `heatmap.visualizer.type` (`[recipe/pipeline/offline_insight_pipeline.py:36-38]()`)

If none is set, it raises `ValueError` at `[recipe/pipeline/offline_insight_pipeline.py:39-44]()`. The visualizer is constructed as `visualizer_cls(self.config)` at `[recipe/pipeline/offline_insight_pipeline.py:48]()`, so every visualizer receives the full `DictConfig` and reads its own section.

`run()` at `[recipe/pipeline/offline_insight_pipeline.py:50-57]()` executes:

1. `DataChecker(self.parser.input_type, self.config.input.path).run()` (`[recipe/pipeline/offline_insight_pipeline.py:51]()`) validates raw input.
2. `output_data = self.parser.run(self.config.input.path)` (`[recipe/pipeline/offline_insight_pipeline.py:53]()`) produces parsed records.
3. `DataChecker(self.visualizer.input_type, output_data).run()` (`[recipe/pipeline/offline_insight_pipeline.py:55]()`) validates parser output against the visualizer's expected type.
4. `self.visualizer.run(output_data)` (`[recipe/pipeline/offline_insight_pipeline.py:57]()`) renders the artifact.

```mermaid
graph TD
    subgraph PIPE["OfflineInsightPipelineRun"]
      R1["DataCheckerParserInputType"] --> R2["parser.run input.path"]
      R2 --> R3["DataCheckerVisualizerInputType"]
      R3 --> R4["visualizer.run output_data"]
    end
    subgraph INIT["OfflineInsightPipelineInit"]
      I1["timeline.parser.type"] --> I2["get_cluster_parser_cls"]
      I1 --> I3["get_cluster_visualizer_cls timeline.visualizer.type"]
      I4["memory.parser.type"] --> I2
      I4 --> I5["get_cluster_visualizer_cls memory.visualizer.type"]
      I6["heatmap.parser.type"] --> I2
      I6 --> I7["get_cluster_visualizer_cls heatmap.visualizer.type"]
    end
    I3 --> R4
    I5 --> R4
    I7 --> R4
```

Sources: `[recipe/pipeline/offline_insight_pipeline.py:22-57]`

---

## Configuration Parameters

The configuration is a structured OmegaConf tree rooted at `AppConfig`. The keys that affect the visualizers are listed below.

| Config key | Dataclass field | Default | Used by | Definition |
|:---|:---|:---|:---|:---|
| `output.path` | `OutputConfig.path` | `"output"` | All visualizers (output directory) | `[recipe/config/config.py:29-33]()` |
| `timeline.visualizer.type` | `TimelineVisualizerConfig.type` | `"html"` | Selects `html` or `png` | `[recipe/config/config.py:43-49]()` |
| `timeline.visualizer.width` | `TimelineVisualizerConfig.width` | `2000` | PNG only, pixels | `[recipe/config/config.py:48]()` |
| `timeline.visualizer.scale` | `TimelineVisualizerConfig.scale` | `2` | PNG only, scale factor | `[recipe/config/config.py:49]()` |
| `heatmap.visualizer.dpi` | `HeatmapVisualizerConfig.dpi` | `200` | `GmmVisualizer` | `[recipe/config/config.py:71-78]()` |
| `memory.visualizer.type` | `MemoryVisualizerConfig.type` | `"memory_html"` | Selects `MemoryVisualizer` | `[recipe/config/config.py:98-102]()` |

Note on naming: the parameter is `output.path`, not `output_path`. The top-level `OutputConfig` owns the directory, and the timeline visualizers do not define their own output key. `width` and `scale` exist only under `timeline.visualizer`, and they apply only to the PNG path.

### AppConfig Composition

`AppConfig` at `[recipe/config/config.py:120-129]()` composes `PipelineConfig` (`[recipe/config/config.py:113-117]()`), `InputConfig` (`[recipe/config/config.py:21-26]()`), `OutputConfig`, `TimelineConfig` (`[recipe/config/config.py:52-59]()`), `HeatmapConfig` (`[recipe/config/config.py:81-86]()`), and `MemoryConfig` (`[recipe/config/config.py:105-110]()`). Each section groups a `parser` and a `visualizer` dataclass.

```mermaid
graph TD
    AC["AppConfig"] --> PC["PipelineConfig"]
    AC --> IC["InputConfig"]
    AC --> OC["OutputConfig path"]
    AC --> TC["TimelineConfig"]
    AC --> HC["HeatmapConfig"]
    AC --> MC["MemoryConfig"]
    TC --> TVC["TimelineVisualizerConfig width scale"]
    TC --> TPC["TimelineParserConfig"]
    HC --> HVC["HeatmapVisualizerConfig dpi cmap gmm_per_layer"]
    MC --> MVC["MemoryVisualizerConfig"]
```

Sources: `[recipe/config/config.py:21-129]`

---

## Preset Loading and Overrides

Presets are applied by `ConfigLoader` in `recipe/config/config_loader.py`. The supported preset names are defined at `[recipe/config/config_loader.py:123]()` as `{"timeline", "heatmap", "memory"}`.

`ConfigLoader.load` at `[recipe/config/config_loader.py:126-145]()` merges in this order:

1. `OmegaConf.structured(AppConfig)` base (`[recipe/config/config_loader.py:132]`)
2. preset via `_merge_preset` (`[recipe/config/config_loader.py:134-135]`)
3. YAML file via `_merge_yaml` when `config_path` is given (`[recipe/config/config_loader.py:137-138]`)
4. CLI `key=value` overrides via `OmegaConf.from_cli` merged last (`[recipe/config/config_loader.py:140-142]`)
5. `OmegaConf.resolve(cfg)` (`[recipe/config/config_loader.py:144]`)

`load_from_cli` at `[recipe/config/config_loader.py:148-165]()` parses special keys (`config_path`, `preset`). If neither is given, it infers a preset from remaining arguments and defaults to `"timeline"` (`[recipe/config/config_loader.py:158-159]()`). This is why `python -m recipe.main input.path=./x` runs the timeline pipeline.

Example invocations listed in the help text at `[recipe/config/config_loader.py:60-70]()`:

```text
python -m recipe.main preset=timeline timeline.visualizer.type=png
python -m recipe.main config_path=my_config.yaml heatmap.visualizer.dpi=300
python -m recipe.main memory.parser.type=memory memory.visualizer.type=memory_html input.path=./memory_profile
```

The `memory.yaml` preset at `[recipe/config/memory.yaml:12-18]()` sets `memory.parser.type: memory` and `memory.visualizer.type: memory_html`.

Sources: `[recipe/config/config_loader.py:60-165]`, `[recipe/config/memory.yaml:12-18]`, `[recipe/config/config.py:120-129]`

---

## Timeline Visualizers

The two timeline visualizers share the same input contract and differ only in output format. Their internals (preprocessing, downsampling, figure assembly, Plotly and kaleido calls) are covered in the Gantt chart page.

### RLTimelineVisualizer (HTML)
- Role: builds an interactive Plotly Gantt chart and writes it as HTML.
- Entry: `run(data)` in `recipe/visualizer/timeline_visualizer.py`, which calls preprocessing, downsampling, and figure assembly.
- Selected when `timeline.visualizer.type` is `html`, the default.
- Reads `output.path` for the destination.

### RLTimelinePNGVisualizer (PNG)
- Role: builds a static image through the kaleido engine.
- Selected when `timeline.visualizer.type` is `png`.
- Uses `timeline.visualizer.width` (pixels) and `timeline.visualizer.scale` (multiplier). These are the only visualizer-specific sizing keys.

Sources: `[recipe/visualizer/timeline_visualizer.py]`, `[recipe/config/config.py:43-49]`, `[recipe/pipeline/offline_insight_pipeline.py:30-32]`

---

## Summary Table: Type String to Class

| Config key | Type value | Class registered | Visualizer module |
|:---|:---|:---|:---|
| `timeline.visualizer.type` | `html` | `RLTimelineVisualizer` | `recipe/visualizer/timeline_visualizer.py` |
| `timeline.visualizer.type` | `png` | `RLTimelinePNGVisualizer` | `recipe/visualizer/timeline_visualizer.py` |
| `heatmap.visualizer.type` | `gmm_heatmap` | `GmmVisualizer` | `recipe/visualizer/gmm_visualizer.py` |
| `memory.visualizer.type` | `memory_html` | `MemoryVisualizer` | `recipe/visualizer/memory_visualizer.py` |

Sources: `[recipe/visualizer/__init__.py:15-22]`, `[recipe/config/config.py:47]`, `[recipe/config/config.py:75]`, `[recipe/config/config.py:102]`

---

# Page: Gantt Chart Generation

# Gantt Chart Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recipe/utils/schema.py](recipe/utils/schema.py)
- [recipe/visualizer/__init__.py](recipe/visualizer/__init__.py)

</details>



The Gantt Chart Generation module implements the final visualization stage of the offline analysis pipeline for RL-Insight (`recipe/visualizer/timeline_visualizer.py`). It transforms structured performance event records into either an interactive, browser-based HTML timeline or a high-resolution static PNG image. This module handles data cleaning, short event merging, downsampling, coordinate mapping, and Plotly figure assembly governed by `FigureConfig`.

Sources: [recipe/utils/schema.py:118-132]()

## Overview and Entry Points

The primary entry points for timeline visualization are `RLTimelineVisualizer` and `RLTimelinePNGVisualizer`, both registered in `CLUSTER_VISUALIZER_REGISTRY` and exported via `recipe/visualizer/__init__.py` [recipe/visualizer/__init__.py:15-32](). These classes orchestrate the data flow from raw tabular event data frames to finalized visual artifacts.

### Data Flow and Transformation

The following diagram illustrates how raw tabular event data flows through the visualization pipeline stages.

**Figure 1: Visualization Pipeline Data Flow**
```mermaid
graph TD
    subgraph "InputProcessing"
        A["input_data"] --> B["load_and_preprocess"]
        B --> C["merge_short_events"]
        C --> D["downsample_if_needed"]
    end

    subgraph "MappingAndLayout"
        D --> E["build_y_mappings"]
        E --> F["FigureConfig"]
    end

    subgraph "PlotlyConstruction"
        D --> G["build_traces"]
        G --> H["assemble_figure"]
        F --> H
    end

    subgraph "OutputStage"
        H --> I["save_html"]
        I --> J["rl_timeline.html"]
    end
```
Sources: [recipe/utils/schema.py:118-132](), [recipe/visualizer/__init__.py:15-32]()

## Core Implementation Details

### 1. Data Preprocessing (`load_and_preprocess`)
The preprocessing phase normalizes incoming DataFrames, ensuring required columns exist and timestamps are relative or absolute as needed.
- **Column Mapping**: Maps internal schema keys (`role`, `rank_id`, `start_time_ms`, etc.) to display titles. The required minimum columns are validated against `EVENTKEYS` in `recipe/utils/schema.py` [recipe/utils/schema.py:49-55]().
- **Validation**: Discards rows with null timestamps, non-numeric values, or invalid intervals where finish time precedes start time.
- **Time Offset Normalization**: Calculates the global minimum start time ($t_0$) and subtracts it from all timestamps, establishing a unified timeline starting at 0 ms.

Sources: [recipe/utils/schema.py:49-55](), [recipe/utils/schema.py:118-132]()

### 2. Event Merging and Sampling
To maintain high UI responsiveness and avoid browser memory exhaustion when rendering large profiling logs:
- **`merge_short_events`**: Aggregates adjacent or short-lived events grouped by `role`, `rank_id`, and `name`. In the HTML visualizer, events shorter than a threshold are merged. The PNG visualizer applies a spatial gap-threshold heuristic to reduce polygon counts.
- **`downsample_if_needed`**: Subsamples records per domain (`name`) if counts exceed specific thresholds.

Sources: [recipe/utils/schema.py:118-132]()

### 3. Coordinate Mapping (`build_y_mappings`)
The Y-axis organizes rows by `rank_id` and `role`.
- **Default vs. Rank Sorting**: `build_y_mappings` constructs dictionary mappings for both default appearance order and explicit numeric `rank_id` ordering.
- **Dynamic Sizing**: Determines total canvas height via `y_axis_spacing`, using a fixed step for static PNGs versus dynamic scaling for HTML charts.

Sources: [recipe/utils/schema.py:118-132]()

### 4. Trace Construction (`build_traces`)
Events are transformed into Plotly graphical shapes:
- **`plotly.graph_objects.Bar`**: Utilized with horizontal orientation (`orientation='h'`), where `base` is the start time and the bar length is the event duration.
- **Color Palettes**: Assigns consistent colors keyed by event name.
- **Hover Templates**: Binds custom tooltips displaying precise absolute timestamps recovered via $t_0$.

Sources: [recipe/utils/schema.py:118-132]()

### 5. Figure Assembly and Configuration (`FigureConfig`)
Layout configurations and rendering parameters are encapsulated within the `FigureConfig` dataclass defined in `recipe/utils/schema.py` [recipe/utils/schema.py:118-132]().

| Field | Type | Description |
|-------|------|-------------|
| `title_prefix` | `str` | Prefix text added to the chart header |
| `t0` | `float` | Global timestamp offset for absolute time reconstruction |
| `y_mappings` | `dict` | Y-axis category ordering maps |
| `y_axis_spacing` | `int` | Vertical spacing between Y-axis categories |
| `chart_height_min` / `max` | `int` | Canvas height clamping bounds |
| `xaxis_max_pad_ratio` | `float` | Padding ratio for the X-axis maximum |
| `nticks` | `int` | Number of ticks on the X-axis |
| `margin_left` / `right` / `top` / `bottom` | `int` | Plot layout boundary margins |

- **Interactive Controls**: HTML assemblies inject custom JavaScript buttons for switching hover behaviors and sorting axes.

Sources: [recipe/utils/schema.py:118-132]()

## System Entity Mapping

The diagrams below bridge architectural concepts to specific code symbols within `recipe/visualizer/timeline_visualizer.py`, `recipe/visualizer/__init__.py`, and `recipe/utils/schema.py`.

**Figure 2: Visualizer Class and Method Map**
```mermaid
graph LR
    subgraph "VisualizerSubsystem"
        RLTimelineVisualizer["RLTimelineVisualizer"] --> generate_rl_timeline["generate_rl_timeline"]
        RLTimelinePNGVisualizer["RLTimelinePNGVisualizer"] --> generate_rl_timeline_png["generate_rl_timeline_png"]
        generate_rl_timeline --> FigureConfig["FigureConfig"]
    end

    subgraph "PreprocessingMethods"
        generate_rl_timeline --> load_and_preprocess["load_and_preprocess"]
        generate_rl_timeline --> merge_short_events["merge_short_events"]
        generate_rl_timeline --> downsample_if_needed["downsample_if_needed"]
    end

    subgraph "RenderingMethods"
        generate_rl_timeline --> build_traces["build_traces"]
        generate_rl_timeline --> assemble_figure["assemble_figure"]
        assemble_figure --> save_html["save_html"]
    end
```
Sources: [recipe/utils/schema.py:118-132](), [recipe/visualizer/__init__.py:15-32]()

**Figure 3: Schema to Execution Flow**
```mermaid
graph TD
    subgraph "SchemaSpace"
        FigureConfig["FigureConfig"] --> y_mappings["y_mappings"]
        FigureConfig --> t0["t0"]
    end

    subgraph "ExecutionSpace"
        load_and_preprocess["load_and_preprocess"] --> build_y_mappings["build_y_mappings"]
        build_y_mappings --> build_traces["build_traces"]
        build_traces --> assemble_figure["assemble_figure"]
    end

    FigureConfig --> assemble_figure
```
Sources: [recipe/utils/schema.py:118-132]()

## Output and Export

- **HTML Export**: Handled by `save_html`, serializing the Plotly figure into a self-contained interactive document.
- **PNG Export**: Handled by `save_png`, utilizing the `kaleido` rendering engine to output high-DPI raster images from static layout specifications.

Sources: [recipe/utils/schema.py:118-132](), [recipe/visualizer/__init__.py:15-32]()

---

# Page: GMM Expert Load Heatmap Visualizer

# GMM Expert Load Heatmap Visualizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/recipe/overview/RL_Timeline_quickstart.md](docs/recipe/overview/RL_Timeline_quickstart.md)
- [docs/recipe/overview/gmm_heatmap_quickstart.md](docs/recipe/overview/gmm_heatmap_quickstart.md)
- [recipe/visualizer/__init__.py](recipe/visualizer/__init__.py)

</details>



The GMM Expert Load Heatmap Visualizer (`GmmVisualizer`) is a specialized component within the RL-Insight offline analysis pipeline designed to visualize the distribution of tokens across experts in Mixture of Experts (MoE) models [docs/recipe/overview/gmm_heatmap_quickstart.md:7-17](). It processes `group_list` tensors collected via `msprobe` in the VeRL framework to generate high-resolution heatmaps that reveal expert load balancing and utilization patterns across different training steps, roles, and ranks [docs/recipe/overview/gmm_heatmap_quickstart.md:7-17]().

## Overview and Architecture

The visualizer is implemented as the `GmmVisualizer` class [recipe/visualizer/gmm_visualizer.py:22-22](), which is registered under the name `gmm_heatmap` in the visualizer registry [recipe/visualizer/gmm_visualizer.py:28-29](). It operates as the final stage of the offline analysis pipeline, consuming structured data produced by the `GmmParser` and identified by the `DataEnum.GMM_SUMMARY` type [recipe/visualizer/gmm_visualizer.py:30-30]().

### Data Flow and Component Interaction

The following diagram illustrates how the `GmmVisualizer` bridges high-level analysis concepts in the Natural Language Space with concrete classes and modules in the Code Entity Space.

Title: "GMM Visualization System Map"
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        ExpertLoadData["ExpertLoadDataCollection"]
        ForwardPhaseDetection["ActorUpdateForwardBackwardPhaseDetection"]
        HeatmapImage["ExpertLoadHeatmapGeneration"]
    end

    subgraph CodeEntitySpace
        GmmParser["GmmParser"]
        GmmVisualizer["GmmVisualizer"]
        GmmRow["GmmRow"]
        GroupListFile["group_list.pt"]
        MatplotlibLibrary["matplotlib.pyplot"]
    end

    ExpertLoadData --> GroupListFile
    GroupListFile --> GmmParser
    GmmParser -->|"Produces"| GmmRow
    GmmRow -->|"Consumed by"| GmmVisualizer
    GmmVisualizer -->|"Logic:_load_signature"| ForwardPhaseDetection
    GmmVisualizer -->|"Calls"| MatplotlibLibrary
    MatplotlibLibrary -->|"Generates"| HeatmapImage
```
Sources: [recipe/visualizer/gmm_visualizer.py:22-30](), [docs/recipe/overview/gmm_heatmap_quickstart.md:7-17](), [recipe/visualizer/__init__.py:21-31]()

## Key Implementation Details

### Output Path Resolution
The visualizer includes path-resolution logic in `_resolve_output_path` [recipe/visualizer/gmm_visualizer.py:32-32]() to handle user-provided paths. If the target path is an existing directory or lacks a file suffix (e.g., `output/gmm`), it automatically appends `gmm_heatmap.png` to ensure a valid image file is generated [recipe/visualizer/gmm_visualizer.py:32-44]().

Sources: [recipe/visualizer/gmm_visualizer.py:32-44]()

### Actor Update Phase Detection and Layer Dedup
In MoE training, particularly during the `actor_update` role, multiple GMM operations (e.g., `gate_proj`, `up_proj`, `down_proj`) share identical expert routing within a single layer. The `GmmVisualizer` uses a load signature algorithm to distinguish the forward phase from backward/recompute phases:
1. **Signature Generation**: For each stage, it creates a deterministic vector of expert loads by sorting by `expert_index` using `_load_signature` [recipe/visualizer/gmm_visualizer.py:47-50]().
2. **Deduplication and Truncation**: It scans stages consecutively. If the number of identical consecutive signatures exceeds the `gmm_per_layer` threshold (default is 3), it detects the start of the backward phase and truncates the data to include only the forward pass [recipe/visualizer/gmm_visualizer.py:84-130](). This works whether gradient recomputation is enabled or disabled [recipe/visualizer/gmm_visualizer.py:74-83]().

Sources: [recipe/visualizer/gmm_visualizer.py:47-130]()

### Heatmap Assembly
The visualization is constructed using `matplotlib` with the following features:
* **Matrix Construction**: Expert loads are aggregated into a 2D matrix via `_build_matrix_from_data` [recipe/visualizer/gmm_visualizer.py:151-151]() where the X-axis represents expert indices and the Y-axis represents layers [recipe/visualizer/gmm_visualizer.py:143-145]().
* **Segment Color Bar**: A vertical bar is placed on the left side of the heatmap via `_segment_labels` [recipe/visualizer/gmm_visualizer.py:218-218](). This bar is segmented and colored to distinguish different combinations of `step`, `role`, and `rank`, with associated text labels [recipe/visualizer/gmm_visualizer.py:147-147](), [docs/recipe/overview/gmm_heatmap_quickstart.md:136-139]().
* **Density Control**: To maintain readability with high expert counts or many layers, the visualizer samples X-axis ticks and limits Y-axis labels to approximately 40 ticks via `_get_sampled_ticks` [recipe/visualizer/gmm_visualizer.py:202-212](), [docs/recipe/overview/gmm_heatmap_quickstart.md:141-143]().

Title: "GMM Matrix Construction Flow"
```mermaid
graph LR
    subgraph NaturalLanguageSpace
        MatrixProcessing["MatrixAggregation"]
        VisualAssembly["VisualLayoutAssembly"]
    end

    subgraph CodeEntitySpace
        GmmRowDF["DataFrame_GmmRow"] -->|"sort_values"| SortedData["SortedRecords"]
        SortedData -->|"groupby"| MatrixFunc["_build_matrix_from_data"]
        MatrixFunc --> Imshow["plt.imshow_Heatmap"]
        MatrixFunc --> SegmentLabels["_segment_labels_LeftBar"]
        Imshow & SegmentLabels --> PlotHeatmap["_plot_heatmap"]
    end

    MatrixProcessing --> MatrixFunc
    VisualAssembly --> PlotHeatmap
    PlotHeatmap --> SavePng["save_png"]
```
Sources: [recipe/visualizer/gmm_visualizer.py:143-218](), [docs/recipe/overview/gmm_heatmap_quickstart.md:120-129]()

## Configuration Parameters

The visualizer is configured via CLI arguments passed through `recipe.main` or via the configuration hierarchy [recipe/visualizer/gmm_visualizer.py:51-62]().

| Parameter | Default | Description |
| :--- | :--- | :--- |
| `output.path` | `output` | Destination directory or filename for the generated PNG [docs/recipe/overview/gmm_heatmap_quickstart.md:103-103](). |
| `heatmap.visualizer.dpi` | `200` | Resolution of the output image [recipe/visualizer/gmm_visualizer.py:58-58](). |
| `heatmap.visualizer.cmap` | `viridis` | Matplotlib colormap used for load intensity [recipe/visualizer/gmm_visualizer.py:59-59](). |
| `heatmap.visualizer.gmm_per_layer` | `3` | Number of GMM calls per layer used for backward phase detection [recipe/visualizer/gmm_visualizer.py:60-62](). |

Sources: [recipe/visualizer/gmm_visualizer.py:51-62](), [docs/recipe/overview/gmm_heatmap_quickstart.md:108-118]()

## Usage and Quickstart

The visualizer is typically invoked using the example script or by calling the module directly with specific flags [docs/recipe/overview/gmm_heatmap_quickstart.md:75-92]():

```bash
python -m recipe.main \
    input.path=<gmm_data_path> \
    input.rank_list=all \
    heatmap.parser.type=gmm \
    heatmap.visualizer.type=gmm_heatmap \
    heatmap.parser.step=1 \
    heatmap.parser.role=actor_compute_log_prob \
    output.path=<output_path>
```

### Input Data Structure
The visualizer expects a directory structure organized by training step, role, and rank, containing `.pt` files (tensors) generated by `msprobe`. The `GmmParser` recursively scans for `*group_list.pt` files within `dump_tensor_data` directories [docs/recipe/overview/gmm_heatmap_quickstart.md:46-64]().

Example structure:
* `step_1/actor_update/rank0/dump_tensor_data/NPU.npu_grouped_matmul.0.forward.kwargs.group_list.pt` [docs/recipe/overview/gmm_heatmap_quickstart.md:50-56]()

Sources: [docs/recipe/overview/gmm_heatmap_quickstart.md:46-92](), [recipe/visualizer/__init__.py:21-30]()

---

# Page: Memory Visualizer (Interactive HTML Timeline)

# Memory Visualizer (Interactive HTML Timeline)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/recipe/developer_guides/memory_guide.md](docs/recipe/developer_guides/memory_guide.md)
- [docs/recipe/overview/memory_quickstart.md](docs/recipe/overview/memory_quickstart.md)
- [recipe/data/data_checker.py](recipe/data/data_checker.py)
- [recipe/data/rules.py](recipe/data/rules.py)
- [recipe/visualizer/memory_template.html](recipe/visualizer/memory_template.html)
- [recipe/visualizer/memory_visualizer.py](recipe/visualizer/memory_visualizer.py)

</details>



### Purpose and Scope
`MemoryVisualizer` is the Recipe visualizer registered as `memory_html`. It accepts `DataEnum.MEMORY_SUMMARY` data and generates an interactive HTML memory timeline, with a JavaScript sidecar containing rendering data. [recipe/visualizer/memory_visualizer.py:33-42]() [recipe/visualizer/memory_template.html:38-50]()

The page documents the visualizer’s input flow, its two synchronized charts, data-size optimizations, generated files, and browser interactions. The broader memory pipeline is `MemoryParser → DataChecker → MemoryVisualizer`; this page focuses on the visualization stage. [docs/recipe/overview/memory_quickstart.md:9-13]() [recipe/data/data_checker.py:93-96]()

Sources: [recipe/visualizer/memory_visualizer.py:33-42](), [recipe/visualizer/memory_template.html:38-50](), [docs/recipe/overview/memory_quickstart.md:9-13](), [recipe/data/data_checker.py:93-96]()

---

### System Architecture and Data Flow

`MemoryVisualizer` is registered under `memory_html`, declares `DataEnum.MEMORY_SUMMARY` as its input type, and delegates `run()` to `generate_memory_timeline()`. It processes positive allocation records, groups them by `(role, rank_id)` when those columns are present, and generates a timeline for each group. [recipe/visualizer/memory_visualizer.py:33-54]() [recipe/visualizer/memory_visualizer.py:81-119]()

**Diagram: Memory analysis pipeline mapped to code entities**
```mermaid
graph TD
    Input["ASCEND_MEMORY input"] --> Parser["MemoryClusterParser"]
    Parser --> Checker["DataChecker"]
    Checker --> Summary["DataEnum.MEMORY_SUMMARY"]
    Summary --> Visualizer["MemoryVisualizer"]
    Visualizer --> Generate["generate_memory_timeline()"]
    Generate --> Single["_generate_single_timeline()"]
    Single --> HTML["memory_template.html"]
    Single --> Sidecar["detail_data_NN.js"]
```
Sources: [docs/recipe/developer_guides/memory_guide.md:22-54](), [recipe/data/data_checker.py:43-58](), [recipe/data/data_checker.py:88-96](), [recipe/visualizer/memory_visualizer.py:33-56]()

**Diagram: Visualizer data path and browser rendering entities**
```mermaid
graph LR
    DataFrame["pd.DataFrame"] --> Run["MemoryVisualizer.run()"]
    Run --> Timeline["generate_memory_timeline()"]
    Timeline --> Group["role_rank_id_group"]
    Group --> Prepare["_generate_single_timeline()"]
    Prepare --> ChartData["Chart1 and Gantt arrays"]
    Prepare --> Pool["CS_POOL and CS_IDX"]
    ChartData --> Sidecar["detail_data_NN.js"]
    Pool --> Sidecar
    Template["memory_template.html"] --> Load["script src: __DATA_FILE__"]
    Sidecar --> Load
    Load --> Plotly["Plotly.js"]
    Plotly --> Detail["Operator Detail panel"]
```
Sources: [recipe/visualizer/memory_visualizer.py:53-54](), [recipe/visualizer/memory_visualizer.py:94-119](), [recipe/visualizer/memory_visualizer.py:121-132](), [recipe/visualizer/memory_template.html:7-7](), [recipe/visualizer/memory_template.html:44-50]()

Sources: [recipe/visualizer/memory_visualizer.py:33-54](), [recipe/visualizer/memory_visualizer.py:81-132](), [recipe/visualizer/memory_template.html:7-7](), [recipe/visualizer/memory_template.html:44-50](), [docs/recipe/developer_guides/memory_guide.md:22-54]()

---

### Implementation Details

#### 1. The `MemoryVisualizer` Class

`MemoryVisualizer` extends `BaseVisualizer` and is registered with `@register_cluster_visualizer("memory_html")`. Its `input_type` is `DataEnum.MEMORY_SUMMARY`; initialization reads `output.path` from the configuration. `run(data)` delegates to `generate_memory_timeline(data)`. [recipe/visualizer/memory_visualizer.py:24-54]()

| Behavior | Implementation |
|---|---|
| Empty input handling | Returns `None` when the input is `None` or empty. [recipe/visualizer/memory_visualizer.py:81-83]() |
| Allocation filtering | Keeps rows where `size_kb > 0`; release rows are excluded from the rendered allocation events. [recipe/visualizer/memory_visualizer.py:85-92]() |
| Grouping | When `role` and `rank_id` columns exist, fills missing values and groups by `(role, rank_id)`; otherwise processes the data as one group. [recipe/visualizer/memory_visualizer.py:94-102]() |
| Per-group generation | Calls `_generate_single_timeline()` for each group and returns the first non-`None` output path. [recipe/visualizer/memory_visualizer.py:103-119]() |

Each group is sorted by `start_time_ms`. Zero durations are extended to the group’s maximum end time, `end_time_ms` is calculated, and `size_mb` is derived from `size_kb` using `_KB_TO_MB`. [recipe/visualizer/memory_visualizer.py:121-132]()

Sources: [recipe/visualizer/memory_visualizer.py:24-54](), [recipe/visualizer/memory_visualizer.py:81-119](), [recipe/visualizer/memory_visualizer.py:121-132]()

#### 2. Dual-Chart Architecture and Downsampling

The HTML template provides a Plotly chart area and an operator detail panel. The chart combines the memory usage trend and allocation Gantt view; both use a shared time axis. [recipe/visualizer/memory_template.html:7-7]() [recipe/visualizer/memory_template.html:38-46]()

| Chart | Data and role |
|---|---|
| Chart 1 — memory trend | The visualizer constructs start-time positive and end-time negative size deltas, groups deltas at identical times, sorts them, and computes cumulative memory in MB. [recipe/visualizer/memory_visualizer.py:147-159]() |
| Chart 1 — downsampling | `_MAX_TIMELINE_POINTS` is `2000`. When the grouped timeline exceeds this limit, the implementation selects evenly spaced row indices using `np.linspace`. [recipe/visualizer/memory_visualizer.py:44-47]() [recipe/visualizer/memory_visualizer.py:161-171]() |
| Chart 2 — allocation Gantt | Events are represented by their start times and durations; the template provides the shared chart area, Gantt row controls, and filter/reset controls. [recipe/visualizer/memory_visualizer.py:125-132]() [recipe/visualizer/memory_template.html:41-42]() |
| Detail panel | The template includes an `Operator Detail` panel that initially prompts the user to click a bar. [recipe/visualizer/memory_template.html:44-45]() |

The template defines Gantt start and duration arrays, derives end times, and computes the maximum end time for the initial chart range. [recipe/visualizer/memory_template.html:62-72]() The quickstart documents linked time-range zooming between the charts and bar hover/click interactions. [docs/recipe/overview/memory_quickstart.md:134-147]()

Sources: [recipe/visualizer/memory_visualizer.py:44-47](), [recipe/visualizer/memory_visualizer.py:121-171](), [recipe/visualizer/memory_template.html:38-46](), [recipe/visualizer/memory_template.html:62-72](), [docs/recipe/overview/memory_quickstart.md:134-147]()

#### 3. Data Optimization Techniques

The visualizer reduces chart payload and browser-side work for large inputs through timeline downsampling, precomputed hover information, call-stack deduplication, and segmented output. [recipe/visualizer/memory_visualizer.py:44-47]() [recipe/visualizer/memory_visualizer.py:161-171]() [recipe/visualizer/memory_template.html:86-91]() [docs/recipe/overview/memory_quickstart.md:26-32]()

| Technique | Purpose |
|---|---|
| Chart 1 downsampling | Caps the trend line at 2,000 points after cumulative memory data is calculated. [recipe/visualizer/memory_visualizer.py:161-171]() |
| Top-N hover data | `_HOVER_TOP_N` is `10`; the visualizer’s Chart 1 preparation includes active-event hover data, which the template reads from `TL_ACTIVE`. [recipe/visualizer/memory_visualizer.py:44-47]() [recipe/visualizer/memory_template.html:86-91]() |
| `CS_POOL` / `CS_IDX` | Stores call-stack strings in a pool and refers to them by index in the serialized event data, avoiding repeated full strings. [recipe/visualizer/memory_visualizer.py:214-228]() |
| Segmentation | Large inputs are split into HTML/JS file pairs. The quickstart specifies automatic segmentation when there are more than 5,000 bars and a maximum of 20 segments. [docs/recipe/overview/memory_quickstart.md:160-171]() |

The template copies `TL_ACTIVE` into `segActive` and pads missing entries with `[0, []]` until it matches the length of `TL_XY`. Its comments identify this as compatibility handling for older sidecar data. [recipe/visualizer/memory_template.html:86-91]()

Sources: [recipe/visualizer/memory_visualizer.py:44-47](), [recipe/visualizer/memory_visualizer.py:161-171](), [recipe/visualizer/memory_visualizer.py:214-228](), [recipe/visualizer/memory_template.html:86-91](), [docs/recipe/overview/memory_quickstart.md:26-32](), [docs/recipe/overview/memory_quickstart.md:160-171]()

---

### Output Artifacts and JavaScript Sidecar

For each generated timeline segment, the output consists of an HTML file and its matching JavaScript data sidecar. The quickstart names these as `memory_timeline_NN.html` and `detail_data_NN.js`; the template loads its sidecar through the `__DATA_FILE__` script placeholder. [docs/recipe/overview/memory_quickstart.md:160-171]() [recipe/visualizer/memory_template.html:49-50]()

| Artifact or element | Role |
|---|---|
| `memory_timeline_NN.html` | HTML page containing the chart layout, detail panel, and browser-side Plotly logic. [recipe/visualizer/memory_template.html:1-7]() [recipe/visualizer/memory_template.html:38-50]() |
| `detail_data_NN.js` | Sidecar loaded by the HTML page; it supplies the data variables consumed by the template. [recipe/visualizer/memory_template.html:49-50]() [recipe/visualizer/memory_template.html:62-91]() |
| `CS_POOL` / `CS_IDX` | Call-stack pool and indices used to reduce repeated call-stack data in the event payload. [recipe/visualizer/memory_visualizer.py:214-228]() |
| Segment navigation | The quickstart describes numbered output segments and Prev/Next navigation between segments. [docs/recipe/overview/memory_quickstart.md:160-171]() |

**Diagram: HTML template and sidecar relationship**
```mermaid
graph LR
    HTML["memory_timeline_NN.html"] --> Template["memory_template.html markup and browser logic"]
    Template --> Script["script src: __DATA_FILE__"]
    Script --> Sidecar["detail_data_NN.js"]
    Sidecar --> Vars["TL_XY, TL_ACTIVE, GANTT_STARTS, GANTT_DURS"]
    Sidecar --> Stacks["CS_POOL and CS_IDX"]
    Vars --> Plotly["Plotly.js chart"]
    Plotly --> Panel["Operator Detail panel"]
```
Sources: [recipe/visualizer/memory_template.html:7-7](), [recipe/visualizer/memory_template.html:44-50](), [recipe/visualizer/memory_template.html:62-91](), [recipe/visualizer/memory_visualizer.py:214-228]()

Sources: [recipe/visualizer/memory_template.html:1-7](), [recipe/visualizer/memory_template.html:38-50](), [recipe/visualizer/memory_template.html:62-91](), [recipe/visualizer/memory_visualizer.py:214-228](), [docs/recipe/overview/memory_quickstart.md:160-171]()

---

### Key Functions and Methods

#### `_generate_single_timeline(data, role, rank_id)`

`_generate_single_timeline()` prepares one `(role, rank_id)` group. It sorts events, replaces zero durations with the time remaining to the group’s maximum end time, adds `end_time_ms` and `size_mb`, and establishes the group’s absolute time range. [recipe/visualizer/memory_visualizer.py:121-145]()

It then constructs Chart 1’s relative-time start/end deltas, groups deltas at the same time, sorts them, calculates cumulative MB, and downsamples if necessary. [recipe/visualizer/memory_visualizer.py:147-171]()

Sources: [recipe/visualizer/memory_visualizer.py:121-171]()

#### `_build_chart1_data(data, t_min_abs, t_max_abs)`

The developer guide identifies `_build_chart1_data()` as the method for Chart 1 hover data and describes it as using a two-pointer sliding window. The class constants set the timeline point limit to 2,000 and the hover top-N to 10. [docs/recipe/developer_guides/memory_guide.md:74-81]() [recipe/visualizer/memory_visualizer.py:44-47]()

The visible Chart 1 preparation in `_generate_single_timeline()` builds allocation and end deltas, groups by relative time, computes the cumulative sum, and downsamples the result before creating `memory_timeline` points. [recipe/visualizer/memory_visualizer.py:147-173]()

Sources: [docs/recipe/developer_guides/memory_guide.md:74-81](), [recipe/visualizer/memory_visualizer.py:44-47](), [recipe/visualizer/memory_visualizer.py:147-173]()

#### `_build_memory_html(template_vars, output_filename)`

The developer guide identifies `_build_memory_html()` as the serialization and template-substitution stage. It also documents `CS_POOL`/`CS_IDX` as the call-stack deduplication representation, while the quickstart describes the paired HTML and JavaScript output files. [docs/recipe/developer_guides/memory_guide.md:74-81]() [recipe/visualizer/memory_visualizer.py:214-228]() [docs/recipe/overview/memory_quickstart.md:160-171]()

Sources: [docs/recipe/developer_guides/memory_guide.md:74-81](), [recipe/visualizer/memory_visualizer.py:214-228](), [docs/recipe/overview/memory_quickstart.md:160-171]()

---

### Usage and Entrypoint

The memory visualization can be run through the Recipe CLI by selecting the memory parser and `memory_html` visualizer, specifying the profiling input and output paths. The quickstart documents the complete CLI invocation. [docs/recipe/overview/memory_quickstart.md:97-108]()

Interactive behaviors documented for the generated timeline include:

| Interaction | Result |
|---|---|
| Zoom or select a time range in Chart 1 | Chart 1 and Chart 2 share linked time-range behavior. [docs/recipe/overview/memory_quickstart.md:134-141]() |
| Hover a Gantt bar | Displays operator name, size, start/end time, and overlap information. [docs/recipe/overview/memory_quickstart.md:138-143]() |
| Click a Gantt bar | Displays event details, including its call stack, in the detail panel. [docs/recipe/overview/memory_quickstart.md:138-143]() [recipe/visualizer/memory_template.html:44-45]() |
| Adjust the Gantt row count | Controls the number of visible rows; the template also provides a virtual-scroll area. [recipe/visualizer/memory_template.html:42-42]() |
| Filter or reset Gantt events | The template provides Filter and Reset controls for the current time-axis range. [recipe/visualizer/memory_template.html:42-42]() |

Sources: [docs/recipe/overview/memory_quickstart.md:97-108](), [docs/recipe/overview/memory_quickstart.md:134-147](), [recipe/visualizer/memory_template.html:42-45]()

---

# Page: Online Monitoring Stack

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

# Page: Observability Stack (Server Side)

# Observability Stack (Server Side)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/ghcr_cleanup.yml](.github/workflows/ghcr_cleanup.yml)
- [assets/monitor/rl-insight-monitor-architecture.svg](assets/monitor/rl-insight-monitor-architecture.svg)
- [docs/monitor/data_migration.md](docs/monitor/data_migration.md)
- [docs/monitor/operations.rst](docs/monitor/operations.rst)
- [docs/monitor/server_installation.md](docs/monitor/server_installation.md)
- [rl_insight/cli.py](rl_insight/cli.py)
- [rl_insight/config/config.yaml](rl_insight/config/config.yaml)
- [rl_insight/config/services/prometheus/prometheus.yml](rl_insight/config/services/prometheus/prometheus.yml)
- [rl_insight/server/commands.py](rl_insight/server/commands.py)
- [rl_insight/server/dependencies.py](rl_insight/server/dependencies.py)
- [rl_insight/server/display.py](rl_insight/server/display.py)
- [rl_insight/server/installer.py](rl_insight/server/installer.py)
- [rl_insight/server/network.py](rl_insight/server/network.py)
- [rl_insight/server/runtime.py](rl_insight/server/runtime.py)
- [rl_insight/server/services.py](rl_insight/server/services.py)
- [tests/monitor/ut/test_server_commands.py](tests/monitor/ut/test_server_commands.py)
- [tests/monitor/ut/test_server_runtime.py](tests/monitor/ut/test_server_runtime.py)

</details>



## Purpose and Scope

This page documents the server-side implementation of RL-Insight’s online monitoring stack: the `rl-insight server` CLI (`rl_insight/cli.py`), command handlers (`ServerCommands` in `rl_insight/server/commands.py`), service management (`ServerServiceManager`, `DependencyManager`, `ServiceInstaller`), local service runtime (`LocalServiceRuntime`), service catalog specifications (`SPECS`), dependency utilities (`dependencies.py`, `display.py`), control-plane APIs (`http_api.py`, `network.py`), configuration schema (`config.yaml`), and bundled service configurations, alongside operational documentation (`server_installation.md`, `operations.rst`, `configuration.md`, `data_migration.md`). 

Sources: [rl_insight/cli.py:15-56](), [rl_insight/server/commands.py:44-55](), [rl_insight/server/services.py:32-45](), [rl_insight/server/runtime.py:89-138]()

---

## CLI Management Interface and ServerCommands

The command-line interface entry point is `main()` in `rl_insight/cli.py`, which constructs argument parsers, configures Python logging levels, executes the bound subcommand handler, and handles `KeyboardInterrupt` with exit code `130`. The root parser attaches server management commands via `_add_server_parser()`. [rl_insight/cli.py:28-56](), [rl_insight/cli.py:59-66]()

### Subcommands and Arguments

| Command | Purpose and Options |
|---|---|
| `rl-insight server install` | Downloads and installs missing service binaries. Accepts `--install-dir`, `--force`, and `--local-archive`. [rl_insight/cli.py:67-90]() |
| `rl-insight server start` | Launches the local observability stack. Accepts `--auto-port`, `--log-dir`, `--extra-dashboard-dir`, and mutually exclusive `--detach` / `--attach-logs`. [rl_insight/cli.py:92-125]() |
| `rl-insight server stop` | Terminates running managed services using the server runtime state. [rl_insight/cli.py:127-132]() |
| `rl-insight server targets add <target_file>` | Ingests and registers Prometheus scrape jobs/targets from an external YAML specification. [rl_insight/cli.py:134-150]() |

All server subcommands accept the shared `--config` argument, which defaults to the bundled `rl_insight/config/config.yaml` file if omitted. [rl_insight/cli.py:152-159]()

`ServerCommands.install()` validates enablement via `_stack_management_enabled()`, queries `DependencyManager` for missing binaries, outputs planned download URLs, and executes `install_missing_dependencies()`. [rl_insight/server/commands.py:56-99]()

`ServerCommands.start()` applies any command-line overrides for `--log-dir` and `--extra-dashboard-dir`, invokes configuration validation (`validator.validate_start()`), checks for active background instances, and delegates process spawning to `ServerServiceManager`. [rl_insight/server/commands.py:101-166]()

Sources: [rl_insight/cli.py:28-159](), [rl_insight/server/commands.py:44-180]()

---

## Service Management, Installer, Catalog, and Runtime

Service lifecycle orchestration is divided across `ServerServiceManager` (`rl_insight/server/services.py`), `DependencyManager` (`rl_insight/server/dependencies.py`), `ServiceInstaller` (`rl_insight/server/installer.py`), and `LocalServiceRuntime` (`rl_insight/server/runtime.py`).

### ServerServiceManager and Dependency Checks

`ServerServiceManager` encapsulates dependency checking, installation planning, and runtime coordination. It resolves the installation root via `install_root_from_config()` and constructs a `DependencyManager` and `LocalServiceRuntime`. [rl_insight/server/services.py:32-45]()

`DependencyManager.check()` evaluates configured services using `SERVICE_NAMES` and per-service `enable` flags, yielding `ServiceStatus` dataclass records. Unmet or incompatible requirements are identified via `missing()`. [rl_insight/server/dependencies.py:41-58](), [rl_insight/server/dependencies.py:85-126]()

### ServiceInstaller and ServiceCatalog SPECS

`ServiceInstaller` handles downloading, unarchiving, and validating release artifacts for Prometheus, Tempo, and Grafana into the managed install directory (`~/.rl-insight/services`). Service metadata such as GitHub repositories, asset templates, and extension formats are defined in `SPECS` within `rl_insight/server/catalog.py`. [rl_insight/server/installer.py:36-114](), [rl_insight/server/dependencies.py:31-38]()

### LocalServiceRuntime and Dashboard Staging

`LocalServiceRuntime` manages process execution, configuration rendering, and port allocation. `prepare_files()` renders Prometheus (`_render_prometheus_config()`), Tempo (`_render_tempo_config()`), and Grafana (`_render_grafana_config()`, `_stage_grafana_dashboards()`, and `_render_grafana_provisioning()`) configuration files inside the runtime directory. [rl_insight/server/runtime.py:89-138]()

`start()` assigns ports using `_assign_ports()` and spawns processes, supporting port reallocation when `--auto-port` is enabled and port binding fails. [rl_insight/server/runtime.py:140-185]()

Sources: [rl_insight/server/services.py:32-89](), [rl_insight/server/dependencies.py:31-58](), [rl_insight/server/installer.py:36-114](), [rl_insight/server/runtime.py:89-185]()

---

## Configuration Schema, Bundled Service Configs, and Dynamic Targets

The server configuration schema is defined in `rl_insight/config/config.yaml` and loaded via `load_server_config_file()`.

### Configuration Sections

| Section | Role & Fields |
|---|---|
| `server` | Controls server enablement, `port`, `install_dir`, and `data_dir`. [rl_insight/server/services.py:91-100]() |
| `prometheus` | Configures Prometheus enablement, `prometheus_port`, and `config_file`. [rl_insight/server/runtime.py:116-121]() |
| `tempo` | Configures Tempo enablement, `query_port`, and `config_file`. [rl_insight/server/runtime.py:121-126]() |
| `otel` | Configures OpenTelemetry receiver port (`otel_port`). [rl_insight/server/runtime.py:153-169]() |
| `grafana` | Configures Grafana enablement, `port`, `config_file`, and `extra_dashboard_dir`. [rl_insight/server/runtime.py:127-130]() |

### Dynamic Target Management

Prometheus scrape configs use file-based service discovery (`file_sd_configs`) targeting a dynamic target file stored in the data directory (`prometheus-targets.yml`). `server targets add` parses external YAML job definitions, registers targets via `PrometheusTargetStore`, and triggers an HTTP reload against the Prometheus instance. [tests/monitor/ut/test_server_runtime.py:33-94](), [tests/monitor/ut/test_server_commands.py:83-134]()

Sources: [rl_insight/server/runtime.py:103-138](), [tests/monitor/ut/test_server_runtime.py:33-165](), [tests/monitor/ut/test_server_commands.py:83-134]()

---

## HTTP API and Network Detection

The server HTTP control plane (`rl_insight/server/http_api.py`) provides REST endpoints for health verification (`/healthz`) and service discovery. Network utility functions in `rl_insight/server/network.py` (`local_addresses()`, `format_host_port()`) handle local interface binding and IP address family resolution (IPv4/IPv6).

Sources: [rl_insight/server/http_api.py:1-179](), [rl_insight/server/network.py:1-108](), [rl_insight/server/runtime.py:51-51]()

---

## Server Installation, Operations, and Data Migration

### Installation Workflows

`docs/monitor/server_installation.md` outlines three distinct installation strategies:
1. **Direct Installation**: Automated downloading via `rl-insight server install`. [docs/monitor/server_installation.md:27-43]()
2. **Offline Installation**: Using pre-downloaded archives placed in a local directory passed via `--local-archive`. [docs/monitor/server_installation.md:69-96]()
3. **Manual Installation**: Placing binaries manually and setting `binary_path` options in `config.yaml`. [docs/monitor/server_installation.md:100-113]()

### Operations and Data Migration

`docs/monitor/operations.rst` and `docs/monitor/data_migration.md` cover operational guidelines, custom Grafana provisioning, and backing up or restoring the persistent state located under `server.data_dir` (defaulting to `~/.rl-insight/data`).

Sources: [docs/monitor/server_installation.md:13-113](), [docs/monitor/operations.rst:1-11](), [docs/monitor/data_migration.md:1-1()]()

---

## Architecture and Code Entity Mapping

### Diagram: Server Management Flow (Code Entity Space)

```mermaid
graph TD
    CLI["rl_insight/cli.py:main"] -->|"invokes parser"| PARSER["rl_insight/cli.py:_build_parser"]
    PARSER -->|"routes command"| CMD["rl_insight/server/commands.py:ServerCommands"]
    CMD -->|"calls methods"| MGR["rl_insight/server/services.py:ServerServiceManager"]
    MGR -->|"checks dependencies"| DEP["rl_insight/server/dependencies.py:DependencyManager"]
    DEP -->|"resolves releases"| INS["rl_insight/server/installer.py:ServiceInstaller"]
    DEP -->|"inspects catalog specs"| CAT["rl_insight/server/catalog.py:SPECS"]
    MGR -->|"executes runtime"| RUN["rl_insight/server/runtime.py:LocalServiceRuntime"]
    RUN -->|"renders configs"| RFILES["rl_insight/server/runtime.py:RuntimeFiles"]
```

Sources: [rl_insight/cli.py:28-56](), [rl_insight/server/commands.py:44-166](), [rl_insight/server/services.py:32-89](), [rl_insight/server/dependencies.py:31-177](), [rl_insight/server/installer.py:36-114](), [rl_insight/server/runtime.py:65-138]()

### Diagram: Runtime Initialization and Target Store Wiring

```mermaid
graph LR
    YAML["rl_insight/config/config.yaml"] -->|"loaded by"| LOADER["load_server_config_file"]
    LOADER -->|"passed to"| RUNTIME["LocalServiceRuntime"]
    RUNTIME -->|"renders config"| PROM_CFG["_render_prometheus_config"]
    TARGET_CLI["rl-insight server targets add"] -->|"instantiates"| STORE["PrometheusTargetStore"]
    STORE -->|"updates"| TARGET_FILE["prometheus-targets.yml"]
    TARGET_FILE -->|"scraped by"| PROM_PROC["Prometheus Process"]
```

Sources: [rl_insight/server/runtime.py:103-121](), [tests/monitor/ut/test_server_runtime.py:33-94](), [tests/monitor/ut/test_server_commands.py:83-134]()

---

# Page: Training-Side Monitoring API

# Training-Side Monitoring API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_insight/__init__.py](rl_insight/__init__.py)
- [rl_insight/api.py](rl_insight/api.py)
- [rl_insight/client/ray_monitor_client.py](rl_insight/client/ray_monitor_client.py)
- [rl_insight/collector/ray_monitor_hub.py](rl_insight/collector/ray_monitor_hub.py)
- [rl_insight/server/http_api.py](rl_insight/server/http_api.py)
- [rl_insight/utils/__init__.py](rl_insight/utils/__init__.py)
- [rl_insight/utils/constants.py](rl_insight/utils/constants.py)
- [rl_insight/utils/monitor_config_loader.py](rl_insight/utils/monitor_config_loader.py)
- [rl_insight/utils/opentelemetry_utils.py](rl_insight/utils/opentelemetry_utils.py)
- [rl_insight/utils/prometheus_utils.py](rl_insight/utils/prometheus_utils.py)
- [tests/monitor/ut/client/test_ray_monitor_client.py](tests/monitor/ut/client/test_ray_monitor_client.py)
- [tests/monitor/ut/test_api.py](tests/monitor/ut/test_api.py)
- [tests/monitor/ut/test_server_http_api.py](tests/monitor/ut/test_server_http_api.py)
- [tests/monitor/ut/utils/test_monitor_config_loader.py](tests/monitor/ut/utils/test_monitor_config_loader.py)
- [tests/monitor/ut/utils/test_prometheus_utils.py](tests/monitor/ut/utils/test_prometheus_utils.py)

</details>



## Purpose and Scope

This page documents the training-side monitoring interface exposed by `rl_insight`: how initialization and shutdown manage process-local state, how callers emit metric and trace events, and how the API connects to monitoring clients and telemetry collectors. It also covers lazy package exports and the supporting configuration, Prometheus, OpenTelemetry, and environment-variable utilities. [rl_insight/api.py:15-37](), [rl_insight/__init__.py:15-19]()

Sources: [rl_insight/api.py:15-37](), [rl_insight/__init__.py:15-19]()

---

## Architecture and Data Flow

Training code calls the public API; the module keeps process-local client state and uses a client factory to select a backend. In the Ray-backed path, the client sends events to `MonitorHubActor`, which is initialized with a `MetricRegistry` and an `OpenTelemetryTraceCollector`. [rl_insight/api.py:33-37](), [rl_insight/api.py:56-77](), [rl_insight/collector/ray_monitor_hub.py:52-59](), [rl_insight/collector/ray_monitor_hub.py:87-128]()

**Monitoring Stack: Natural Language to Code Entities**
```mermaid
graph TD
    subgraph "Natural language concepts"
        A["Training code"]
        B["Process monitoring state"]
        C["Metric and trace collection"]
        D["Prometheus metrics"]
        E["Tempo trace export"]
    end

    subgraph "Code entities"
        A1["rl_insight/api.py"]
        B1["_STATE:_MonitorState"]
        C1["create_monitor_client"]
        C2["MonitorHubActor"]
        D1["MetricRegistry"]
        E1["OpenTelemetryTraceCollector"]
    end

    A --> A1
    B --> B1
    C --> C1
    C1 --> C2
    D --> D1
    E --> E1
    A1 --> B1
    B1 --> C1
    C2 --> D1
    C2 --> E1
```
Sources: [rl_insight/api.py:33-37](), [rl_insight/api.py:56-77](), [rl_insight/collector/ray_monitor_hub.py:52-59](), [rl_insight/collector/ray_monitor_hub.py:87-128](), [rl_insight/utils/opentelemetry_utils.py:43-62]()

**API Calls to Event Collectors**
```mermaid
graph TD
    subgraph "Training API"
        A["metric_count"]
        B["metric_gauge"]
        C["metric_histogram"]
        D["metric_log"]
        E["trace_state"]
        F["trace_span"]
        G["trace_op"]
    end

    subgraph "Event and collector entities"
        H["_emit"]
        I["MonitorEventKind"]
        J["MonitorClient.apply_event"]
        K["MonitorHubActor"]
        L["MetricRegistry"]
        M["OpenTelemetryTraceCollector"]
    end

    A --> H
    B --> H
    C --> H
    D --> H
    E --> H
    F --> H
    G --> H
    H --> I
    H --> J
    J --> K
    K --> L
    K --> M
```
Sources: [rl_insight/api.py:42-53](), [rl_insight/api.py:178-195](), [rl_insight/collector/ray_monitor_hub.py:71-76]()

The event kinds defined for monitoring are `counter`, `gauge`, `histogram`, and `trace`. [rl_insight/utils/constants.py:71-78]()

Sources: [rl_insight/utils/constants.py:71-78]()

---

## Lifecycle Management and Lazy Loading

### Initialization and Shutdown API

`init()` loads the merged training monitor configuration, adds run metadata, creates a client, and replaces `_STATE` with an enabled state when a client is available. Repeated initialization is ignored with a `RuntimeWarning`. For the Ray backend, initialization is skipped if `server.url` is empty; direct-emit backends are not subject to that URL check. [rl_insight/api.py:80-143]()

`get_context()` asks the configured client for a `RunContext`; it returns `None` when no client exists or when reading the context raises an exception. [rl_insight/api.py:145-157]()

`finish()` attempts to close the client, catches shutdown errors, resets `_STATE`, and clears active trace resources. [rl_insight/api.py:159-193]()

| Function | Role |
|:---|:---|
| `init(project=None, experiment_name=None, config=None)` | Load configuration and construct the monitoring client. [rl_insight/api.py:80-143]() |
| `get_context()` | Return the client’s current `RunContext`, if available. [rl_insight/api.py:145-157]() |
| `finish()` | Close the client when possible and reset process-local state. [rl_insight/api.py:191-193]() |

Configuration defaults include the `ray` backend, an empty server URL, the `rl_insight_monitor` namespace, and metrics port `9092`. Configuration precedence is built-in defaults, the YAML file selected by `RL_INSIGHT_CONFIG`, explicit `init(config=...)` overrides, then `RL_INSIGHT_SERVER_URL` and `RL_INSIGHT_SERVER_BACKEND` environment overrides. [rl_insight/utils/monitor_config_loader.py:30-40](), [rl_insight/utils/monitor_config_loader.py:55-82](), [rl_insight/utils/monitor_config_loader.py:84-115](), [rl_insight/utils/constants.py:47-68]()

Sources: [rl_insight/api.py:80-193](), [rl_insight/utils/monitor_config_loader.py:30-40](), [rl_insight/utils/monitor_config_loader.py:55-115](), [rl_insight/utils/constants.py:47-68]()

### Lazy Loading via `__init__.py`

The package root describes its public exports as lazy so server-side commands can be used without importing trainer-side optional dependencies such as Ray or OpenTelemetry. `_EXPORTS` maps names to modules, and `__getattr__` imports the selected module on first access, retrieves the requested symbol, caches it in the package globals, and raises `AttributeError` for unknown names. [rl_insight/__init__.py:15-19](), [rl_insight/__init__.py:54-80]()

**Lazy Loading Flow**
```mermaid
graph TD
    A["Access rl_insight public name"] --> B["__getattr__(name)"]
    B --> C{"name in _EXPORTS"}
    C -->|"Yes"| D["import_module(module_name, __name__)"]
    D --> E["getattr(module, name)"]
    E --> F["Cache in globals and return"]
    C -->|"No"| G["Raise AttributeError"]
```
Sources: [rl_insight/__init__.py:54-80]()

The package-level export map includes `init`, `finish`, `get_context`, the metric helpers, and trace helpers. It also exposes `agent_loop_session` and `update_prometheus_config`. [rl_insight/__init__.py:54-69]()

Sources: [rl_insight/__init__.py:54-69]()

---

## Metric Emission API

The visible API defines `metric_count()`, `metric_gauge()`, and `metric_histogram()` as typed metric helpers. Each accepts a metric name, a value or increment, optional documentation text, and arbitrary keyword labels. `metric_count()` converts `amount` to a float before emitting a `COUNTER` event. [rl_insight/api.py:42-53]()

| Function | Event kind | Input behavior |
|:---|:---|:---|
| `metric_count(name, amount=1.0, documentation="", **labels)` | `COUNTER` | Converts `amount` to `float`. [rl_insight/api.py:46-46]() |
| `metric_gauge(name, value, documentation="", **labels)` | `GAUGE` | Public gauge helper. [rl_insight/api.py:47-47]() |
| `metric_histogram(name, value, documentation="", **labels)` | `HISTOGRAM` | Public histogram helper. [rl_insight/api.py:48-48]() |
| `metric_log(...)` | `TRACE` | Exported public helper for structured logging or metric payloads. [rl_insight/api.py:49-49]() |

The API module imports `MonitorEventKind`, `create_monitor_client`, and the `RunContext` protocol; `_MonitorState` holds the active client used by the emission path. [rl_insight/api.py:31-37](), [rl_insight/api.py:56-77]()

Sources: [rl_insight/api.py:31-37](), [rl_insight/api.py:42-53](), [rl_insight/api.py:56-77]()

---

## Trace and Lane API

### `trace_state` Context Manager and Lane Semantics

`trace_state` is part of the public API. It manages state lanes and attributes during training execution blocks. [rl_insight/api.py:52-52]()

Sources: [rl_insight/api.py:52-52]()

### `trace_op` Decorator

`trace_op` is exported by both `rl_insight.api` and the package root, wrapping callables to emit span telemetry. [rl_insight/api.py:50-50](), [rl_insight/__init__.py:54-69]()

Sources: [rl_insight/api.py:50-50](), [rl_insight/__init__.py:54-69]()

### `trace_span` Manual Reporting

`trace_span` is exported as a public API symbol for manually recording spans and execution scopes. [rl_insight/api.py:51-51](), [rl_insight/__init__.py:54-69]()

Sources: [rl_insight/api.py:51-51](), [rl_insight/__init__.py:54-69]()

---

## Hub and Client Architecture

### `MonitorHubActor` and Monitoring Collectors

`MonitorHubActor` is a Ray remote actor that receives monitoring events and exporter addresses. Its event-handler map dispatches the four event kinds to counter, gauge, histogram, and trace handlers. On initialization, the actor discovers server services, creates a `RunContext`, starts its metrics HTTP server, constructs a `MetricRegistry`, creates an `OpenTelemetryTraceCollector`, and flushes pending events and targets. [rl_insight/collector/ray_monitor_hub.py:52-76](), [rl_insight/collector/ray_monitor_hub.py:87-141]()

The training API calls `create_monitor_client()` to create its configured client, such as `MonitorRayClient`, which submits work to the hub without blocking on completion (`apply_event`). [rl_insight/api.py:33-37](), [rl_insight/client/ray_monitor_client.py:125-163]()

**Hub Event Processing**
```mermaid
graph TD
    A["Monitor client event"] --> B["MonitorHubActor event handler map"]
    B --> C{"MonitorEventKind"}
    C -->|"counter"| D["_handle_counter"]
    C -->|"gauge"| E["_handle_gauge"]
    C -->|"histogram"| F["_handle_histogram"]
    C -->|"trace"| G["_handle_trace"]
    D --> H["MetricRegistry"]
    E --> H
    F --> H
    G --> I["OpenTelemetryTraceCollector"]
```
Sources: [rl_insight/collector/ray_monitor_hub.py:71-76](), [rl_insight/collector/ray_monitor_hub.py:87-128]()

### Constants and Utilities

* **`_MonitorState`** is a dataclass used for process-local monitoring state. It contains an `enabled` flag, client, merged configuration, namespace, process ID, and process-wide labels. `_STATE` is initialized as an instance of this dataclass. [rl_insight/api.py:56-77]()
* **`MonitorEnv`** defines environment-variable names for the server URL (`RL_INSIGHT_SERVER_URL`), backend (`RL_INSIGHT_SERVER_BACKEND`), and configuration path (`RL_INSIGHT_CONFIG`). [rl_insight/utils/constants.py:47-53]()
* **`MonitorBackend`** defines the backend keys `ray` and `push`. [rl_insight/utils/constants.py:64-68]()
* **`MetricRegistry`** is exported by `prometheus_utils.py`; it uses Prometheus client primitives, managing counters, gauges, and histograms. [rl_insight/utils/prometheus_utils.py:33-55](), [tests/monitor/ut/utils/test_prometheus_utils.py:54-73]()
* **`OpenTelemetryTraceCollector`** configures a `TracerProvider` with a `BatchSpanProcessor` and an OTLP/HTTP `OTLPSpanExporter` when an endpoint is provided. Its `record_span()` method starts and ends a span using timestamps and attributes. [rl_insight/utils/opentelemetry_utils.py:43-89]()
* **Prometheus target helpers** include `PrometheusTarget` and `PrometheusTargetStore`. The store reads and writes Prometheus `file_sd` target data using thread and file locking. [rl_insight/utils/prometheus_utils.py:58-82](), [rl_insight/utils/prometheus_utils.py:99-172]()

Sources: [rl_insight/api.py:56-77](), [rl_insight/utils/constants.py:47-68](), [rl_insight/utils/prometheus_utils.py:33-55](), [rl_insight/utils/prometheus_utils.py:58-82](), [rl_insight/utils/prometheus_utils.py:99-172](), [rl_insight/utils/opentelemetry_utils.py:43-89](), [tests/monitor/ut/utils/test_prometheus_utils.py:54-73]()

### Supporting Documentation

The documentation files `docs/monitor/api.md` and `docs/monitor/instrumentation.rst` specify user-facing API contracts and instrumentation guidelines for integrating training loops with `rl_insight`. [docs/monitor/api.md](), [docs/monitor/instrumentation.rst]()

Sources: [docs/monitor/api.md](), [docs/monitor/instrumentation.rst]()

---

# Page: Hardware Monitoring (CPU and NPU Exporters)

# Hardware Monitoring (CPU and NPU Exporters)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/monitor/hardware/cpu_metrics.png](assets/monitor/hardware/cpu_metrics.png)
- [assets/monitor/hardware/npu_metrics.png](assets/monitor/hardware/npu_metrics.png)
- [docs/conf.py](docs/conf.py)
- [docs/monitor/api.md](docs/monitor/api.md)
- [docs/monitor/configuration.md](docs/monitor/configuration.md)
- [docs/monitor/getting_started.rst](docs/monitor/getting_started.rst)
- [docs/monitor/hardware/cpu_monitoring_en.md](docs/monitor/hardware/cpu_monitoring_en.md)
- [docs/monitor/hardware/cpu_monitoring_zh.md](docs/monitor/hardware/cpu_monitoring_zh.md)
- [docs/monitor/hardware/index.md](docs/monitor/hardware/index.md)
- [docs/monitor/hardware/npu_monitoring_en.md](docs/monitor/hardware/npu_monitoring_en.md)
- [docs/monitor/hardware/npu_monitoring_zh.md](docs/monitor/hardware/npu_monitoring_zh.md)
- [docs/monitor/instrumentation.rst](docs/monitor/instrumentation.rst)
- [docs/monitor/integrations/verl-omni.md](docs/monitor/integrations/verl-omni.md)
- [recipe/README.md](recipe/README.md)

</details>



RL-Insight provides a hardware monitoring subsystem that integrates external Prometheus exporters to collect node-level metrics [docs/monitor/hardware/index.md:1-3](). This layer bridges the gap between training-level application metrics and physical resource utilization (CPU, memory, network, and Ascend NPUs) [docs/monitor/hardware/cpu_monitoring_en.md:1-3](), [docs/monitor/hardware/npu_monitoring_en.md:1-3]().

Sources: [docs/monitor/hardware/index.md:1-3](), [docs/monitor/hardware/cpu_monitoring_en.md:1-3](), [docs/monitor/hardware/npu_monitoring_en.md:1-3]()

## Overview and Scope

The hardware monitoring architecture employs a decoupled lifecycle model. While RL-Insight manages the central observability stack (Prometheus, Grafana, Tempo), individual hardware exporters are maintained directly on each monitored node [docs/monitor/hardware/index.md:3-10](). RL-Insight's server-side tooling discovers these distributed endpoints, registers them into the central Prometheus file service discovery (`file_sd`) configuration, and supplies pre-configured Grafana dashboards [docs/monitor/hardware/cpu_monitoring_en.md:72-96](), [docs/monitor/hardware/npu_monitoring_en.md:84-108]().

### Supported Exporters
| Metric Type | Exporter | Default Port | Implementation Guide |
| :--- | :--- | :--- | :--- |
| **CPU, RAM, Network** | `node_exporter` | `9100` | [docs/monitor/hardware/cpu_monitoring_en.md:1-3]() |
| **Ascend NPU** | `MindCluster NPU Exporter` | `8082` | [docs/monitor/hardware/npu_monitoring_en.md:1-3]() |

Sources: [docs/monitor/hardware/index.md:1-10](), [docs/monitor/hardware/cpu_monitoring_en.md:1-3](), [docs/monitor/hardware/npu_monitoring_en.md:1-3]()

---

## Deployment and Verification Workflows

For both CPU and NPU monitoring, RL-Insight follows a four-step operational workflow: pre-check, binary installation, startup/verification, and target registration [docs/monitor/hardware/cpu_monitoring_en.md:7-95](), [docs/monitor/hardware/npu_monitoring_en.md:7-107]().

### 1. Service Discovery and Pre-check
Before installation, verify existing instances to prevent port conflicts:
*   **CPU:** Check for `node_exporter` or `prometheus-node-exporter` binaries using `command -v` and `pgrep`, and inspect if `:9100/metrics` is active [docs/monitor/hardware/cpu_monitoring_en.md:7-23]().
*   **NPU:** Verify `npu-smi info` returns successfully (required for driver access) and check if `npu-exporter` is reachable on port `8082` [docs/monitor/hardware/npu_monitoring_en.md:7-22]().

Sources: [docs/monitor/hardware/cpu_monitoring_en.md:7-23](), [docs/monitor/hardware/npu_monitoring_en.md:7-22]()

### 2. Binary Installation
RL-Insight provides automation scripts for standard binary layouts:
*   **CPU (`node_exporter` 1.12.0):** Performs architecture detection (`aarch64`/`arm64` vs `x86_64`/`amd64`) and installs the binary to `/usr/local/bin` using `sudo install` [docs/monitor/hardware/cpu_monitoring_en.md:25-49]().
*   **NPU (MindCluster NPU Exporter 26.0.0):** Places the `npu-exporter` binary in `/usr/local/bin` and configuration files (`metricConfiguration.json`, `pluginConfiguration.json`) in `/usr/local/`, creating log directories under `/var/log/mindx-dl/npu-exporter` [docs/monitor/hardware/npu_monitoring_en.md:24-53]().

Sources: [docs/monitor/hardware/cpu_monitoring_en.md:25-49](), [docs/monitor/hardware/npu_monitoring_en.md:24-53]()

### 3. Startup and Verification
Exporters are typically executed in the background using `nohup`:
*   **CPU:** `nohup /usr/local/bin/node_exporter --web.listen-address=:9100 &` [docs/monitor/hardware/cpu_monitoring_en.md:53-70]().
*   **NPU:** Requires setting `LD_LIBRARY_PATH` to point to Ascend driver libraries (e.g., `/usr/local/Ascend/driver/lib64/driver`) to load `libdcmi.so`, along with runtime flags like `GOGC=50`, `GOMAXPROCS=2`, and `GODEBUG=madvdontneed=1` [docs/monitor/hardware/npu_monitoring_en.md:57-77]().

Sources: [docs/monitor/hardware/cpu_monitoring_en.md:53-70](), [docs/monitor/hardware/npu_monitoring_en.md:57-77]()

### 4. Target Registration
Once running, exporters are registered with the RL-Insight Server via CLI commands executed on the server host [docs/monitor/hardware/cpu_monitoring_en.md:72-95](), [docs/monitor/hardware/npu_monitoring_en.md:84-107]():
```bash
rl-insight server start --detach
rl-insight server targets add <targets_yaml_file>
```

Sources: [docs/monitor/hardware/cpu_monitoring_en.md:72-95](), [docs/monitor/hardware/npu_monitoring_en.md:84-107]()

---

## Target Registration and File SD Implementation

Target registration is managed by configuration file additions that update Prometheus file service discovery (`file_sd`) configurations safely across concurrent processes [docs/monitor/hardware/cpu_monitoring_en.md:74-95](), [docs/monitor/hardware/npu_monitoring_en.md:86-107]().

### Hardware Metric Ingestion Flow

Title: "Hardware Metric Ingestion Flow"
```mermaid
graph TD
    subgraph MonitoredNode["MonitoredNode"]
        NodeExporter["node_exporter_port_9100"]
        NpuExporter["npu_exporter_port_8082"]
    end

    subgraph ServerHost["ServerHost"]
        CliTargetsAdd["rl_insight_server_targets_add"]
        PrometheusTargetStore["PrometheusTargetStore"]
        PrometheusYml["Prometheus_file_sd_targets_file"]
        PrometheusServer["Prometheus_Server"]
        Grafana["Grafana_Dashboards"]
    end

    CliTargetsAdd -->|"Parses YAML and calls"| PrometheusTargetStore
    PrometheusTargetStore -->|"Updates file_sd config via write_targets"| PrometheusYml
    PrometheusTargetStore -->|"Triggers POST reload"| PrometheusServer
    PrometheusServer -->|"Scrapes Metrics"| NodeExporter
    PrometheusServer -->|"Scrapes Metrics"| NpuExporter
    PrometheusServer -->|"Provides Data"| Grafana
```
Sources: [docs/monitor/hardware/cpu_monitoring_en.md:72-95](), [docs/monitor/hardware/npu_monitoring_en.md:84-107]()

### Implementation Details: Target Management

The target management subsystem orchestrates target updates:
*   **Target Persistence:** Maintains target state in dedicated `file_sd` YAML configuration files (`cpu_targets.yaml` and `npu_targets.yaml`) [docs/monitor/hardware/cpu_monitoring_en.md:74-86](), [docs/monitor/hardware/npu_monitoring_en.md:86-98]().
*   **Registration Logic:** Normalizes incoming target lists, merges existing definitions, and writes updated configurations [docs/monitor/hardware/cpu_monitoring_en.md:72-95](), [docs/monitor/hardware/npu_monitoring_en.md:84-107]().
*   **Live Reload:** Issues configuration reload commands to apply changes without restarting Prometheus [docs/monitor/hardware/cpu_monitoring_en.md:91-95](), [docs/monitor/hardware/npu_monitoring_en.md:103-107]().

Sources: [docs/monitor/hardware/cpu_monitoring_en.md:72-95](), [docs/monitor/hardware/npu_monitoring_en.md:84-107]()

---

## Code Entity Association (Natural Language to Code Space)

The following diagrams and tables map conceptual monitoring components to their underlying file structures and configuration primitives.

Title: "Hardware Monitoring Code Entities"
```mermaid
classDiagram
    class CpuMonitoringEn {
        +check_existing_service()
        +install_node_exporter()
        +start_node_exporter()
        +register_cpu_targets()
    }
    class NpuMonitoringEn {
        +check_existing_npu()
        +install_npu_exporter()
        +start_npu_exporter()
        +register_npu_targets()
    }
    class HardwareIndex {
        +index_table_routing()
    }
    CpuMonitoringEn ..> HardwareIndex : "linked by"
    NpuMonitoringEn ..> HardwareIndex : "linked by"
```

Title: "Exporter Deployment Routing"
```mermaid
graph TD
    IndexDoc["docs_monitor_hardware_index_md"] --> CPUGuide["docs_monitor_hardware_cpu_monitoring_en_md"]
    IndexDoc --> NPUGuide["docs_monitor_hardware_npu_monitoring_en_md"]
    CPUGuide --> NodeExporterBin["usr_local_bin_node_exporter"]
    NPUGuide --> NpuExporterBin["usr_local_bin_npu_exporter"]
```

| System Concept | Implementation Reference | File Path |
| :--- | :--- | :--- |
| CPU Monitoring Workflow | `cpu_monitoring_en.md` | `docs/monitor/hardware/cpu_monitoring_en.md:1-98` |
| NPU Monitoring Workflow | `npu_monitoring_en.md` | `docs/monitor/hardware/npu_monitoring_en.md:1-110` |
| Hardware Monitoring Index | `index.md` | `docs/monitor/hardware/index.md:1-20` |

Sources: [docs/monitor/hardware/index.md:1-20](), [docs/monitor/hardware/cpu_monitoring_en.md:1-97](), [docs/monitor/hardware/npu_monitoring_en.md:1-109]()

---

## Configuration Schema and Target Files

Target files supplied to `rl-insight server targets add` use a structured YAML format:

```yaml
jobs:
  - job_name: "node-exporter"
    targets:
      - target: "<NODE_01_IP>:9100"
        labels:
          node: "node-01"
  - job_name: "npu-exporter"
    targets:
      - target: "<NODE_01_IP>:8082"
        labels:
          node: "node-01"
```

The specified `job_name` correlates with Prometheus scrape rules, routing collected hardware metrics into the appropriate Grafana dashboard panels [docs/monitor/hardware/cpu_monitoring_en.md:72-96](), [docs/monitor/hardware/npu_monitoring_en.md:84-108]().

### Operational Best Practices
1.  **Lifecycle Independence:** RL-Insight manages target scraping registration but leaves exporter binary installation and process supervision to external orchestrators [docs/monitor/hardware/cpu_monitoring_en.md:95-95](), [docs/monitor/hardware/npu_monitoring_en.md:107-107]().
2.  **Network Security:** Exporter ports (`9100` and `8082`) should be protected via firewalls to accept scrape requests strictly from the RL-Insight Server host [docs/monitor/hardware/cpu_monitoring_en.md:70-70]().
3.  **Concurrent Safety:** Target store file handling utilizes locking mechanisms to safely coordinate simultaneous target updates across multiple worker processes [docs/monitor/hardware/cpu_monitoring_en.md:91-95](), [docs/monitor/hardware/npu_monitoring_en.md:103-107]().

Sources: [docs/monitor/hardware/cpu_monitoring_en.md:70-96](), [docs/monitor/hardware/npu_monitoring_en.md:84-108]()

---

# Page: Grafana Dashboards and Metric Namespaces

# Grafana Dashboards and Metric Namespaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/monitor/agent_loop_trajectory_dashboard.png](assets/monitor/agent_loop_trajectory_dashboard.png)
- [docs/index.rst](docs/index.rst)
- [docs/monitor/custom_dashboards.md](docs/monitor/custom_dashboards.md)
- [docs/monitor/metric-name-catalog.md](docs/monitor/metric-name-catalog.md)
- [recipe/dashboards/sglang/sglang_request_length.json](recipe/dashboards/sglang/sglang_request_length.json)
- [rl_insight/config/services/grafana/dashboards/slime/slime_training_with_sglang.json](rl_insight/config/services/grafana/dashboards/slime/slime_training_with_sglang.json)
- [rl_insight/config/services/grafana/dashboards/verl-omni/verl_omni_trainer_v1_with_vllm_omni_engine.json](rl_insight/config/services/grafana/dashboards/verl-omni/verl_omni_trainer_v1_with_vllm_omni_engine.json)
- [rl_insight/config/services/grafana/dashboards/verl/verl_tainer_v1_with_sglang_engine.json](rl_insight/config/services/grafana/dashboards/verl/verl_tainer_v1_with_sglang_engine.json)
- [rl_insight/config/services/grafana/dashboards/verl/verl_tainer_v1_with_vllm_engine.json](rl_insight/config/services/grafana/dashboards/verl/verl_tainer_v1_with_vllm_engine.json)
- [rl_insight/config/services/grafana/grafana.ini](rl_insight/config/services/grafana/grafana.ini)
- [tests/monitor/special_e2e/fixtures/dashboards/uni_agent_router.json](tests/monitor/special_e2e/fixtures/dashboards/uni_agent_router.json)
- [tests/monitor/special_e2e/test_external_dashboard.py](tests/monitor/special_e2e/test_external_dashboard.py)
- [tests/monitor/ut/test_grafana_dashboards.py](tests/monitor/ut/test_grafana_dashboards.py)

</details>



## Purpose and scope

This page describes the Grafana dashboard assets and metric naming conventions relevant to RL-Insight’s online monitoring stack. It covers the bundled dashboard directories, provisioning and runtime dashboard staging, custom dashboard configuration, dashboard variables, and examples of Prometheus and Tempo queries and panel transformations. [docs/monitor/metric-name-catalog.md:1-22]()

Sources: [docs/monitor/metric-name-catalog.md:1-22]()

---

## Bundled Dashboards

Dashboard JSON files are grouped into folders under `rl_insight/config/services/grafana/dashboards/`. The visible assets include dashboards for `verl/`, `verl-omni/`, `slime/`, `agent_loop_trajectory/`, and `quick_start_demo/`. The provisioning configuration sets `foldersFromFilesStructure: true`, so the directory structure is used to create Grafana folders. [rl_insight/config/services/grafana/dashboards/verl/verl_tainer_v1_with_vllm_engine.json:1-11]() [rl_insight/config/services/grafana/dashboards/verl/verl_tainer_v1_with_sglang_engine.json:1-11]() [rl_insight/config/services/grafana/dashboards/verl-omni/verl_omni_trainer_v1_with_vllm_omni_engine.json:1-11]() [rl_insight/config/services/grafana/dashboards/slime/slime_training_with_sglang.json:1-11]()

| Dashboard folder | Example dashboard | Observable query or purpose |
|---|---|---|
| `verl/` | `verl_tainer_v1_with_vllm_engine.json` | Prometheus queries for vLLM prompt and generation token counters. [rl_insight/config/services/grafana/dashboards/verl/verl_tainer_v1_with_vllm_engine.json:33-94]() |
| `verl/` | `verl_tainer_v1_with_sglang_engine.json` | Includes TransferQueue controller panels; for example, controller uptime and RSS memory. [rl_insight/config/services/grafana/dashboards/verl/verl_tainer_v1_with_sglang_engine.json:33-68]() |
| `verl-omni/` | `verl_omni_trainer_v1_with_vllm_omni_engine.json` | Includes TransferQueue controller panels, including uptime and RSS memory. [rl_insight/config/services/grafana/dashboards/verl-omni/verl_omni_trainer_v1_with_vllm_omni_engine.json:33-68]() |
| `slime/` | `slime_training_with_sglang.json` | Queries Tempo for training state spans and successful SGLang client-call spans. [rl_insight/config/services/grafana/dashboards/slime/slime_training_with_sglang.json:16-40]() |

Sources: [rl_insight/config/services/grafana/dashboards/verl/verl_tainer_v1_with_vllm_engine.json:1-94]() [rl_insight/config/services/grafana/dashboards/verl/verl_tainer_v1_with_sglang_engine.json:1-68]() [rl_insight/config/services/grafana/dashboards/verl-omni/verl_omni_trainer_v1_with_vllm_omni_engine.json:1-68]() [rl_insight/config/services/grafana/dashboards/slime/slime_training_with_sglang.json:1-40]()

---

## Metric Namespaces and Catalog

The metric catalog documents names used by the `verl` integration, including metric types, calculation methods, and Chinese descriptions. It distinguishes gauges, counters, histograms, statistics, and derived values. Its summary lists a global-step ruler, active scalar targets, cataloged histogram targets, active candidate names, and preprocessing candidates. [docs/monitor/metric-name-catalog.md:1-22]()

### `rl_insight_monitor_` metrics

The catalog’s global-step ruler is `rl_insight_monitor_training_global_step`. Its active scalar targets include `rl_insight_monitor_timing_s_step` and phase timing gauges such as `rl_insight_monitor_timing_s_gen`, `rl_insight_monitor_timing_s_ref`, and `rl_insight_monitor_timing_s_update_actor`. The catalog also lists candidate names for derived performance, hardware-resource, data-characteristic, and training-quality metrics. [docs/monitor/metric-name-catalog.md:24-41]() [docs/monitor/metric-name-catalog.md:57-95]()

| Metric | Catalog role or meaning |
|---|---|
| `rl_insight_monitor_training_global_step` | Gauge used as a global training-step ruler. [docs/monitor/metric-name-catalog.md:24-29]() |
| `rl_insight_monitor_timing_s_step` | Gauge for the duration of a complete training step. [docs/monitor/metric-name-catalog.md:30-41]() |
| `rl_insight_monitor_timing_s_gen` | Gauge for rollout generation duration. [docs/monitor/metric-name-catalog.md:30-41]() |
| `rl_insight_monitor_actor_loss` | Gauge for actor loss. [docs/monitor/metric-name-catalog.md:91-95]() |
| `rl_insight_monitor_perf_throughput` | Derived candidate for throughput normalized by device count. [docs/monitor/metric-name-catalog.md:61-70]() |

Treat the catalog’s categories distinctly when writing PromQL: counters generally require rate or increase calculations, histograms require aggregation such as `histogram_quantile()`, and derived values may represent calculations over other measurements. [docs/monitor/metric-name-catalog.md:5-11]()

### Engine and service metric names

The vLLM dashboard queries `vllm:request_prompt_tokens_sum` and `vllm:generation_tokens_total`, applying `rate()` and aggregating by labels such as `model_name`, `engine`, `replica`, `project`, and `experiment_name`. The metric catalog lists vLLM latency histogram names, including `vllm:request_time_per_output_token_seconds` and `vllm:e2e_request_latency_seconds`. [rl_insight/config/services/grafana/dashboards/verl/verl_tainer_v1_with_vllm_engine.json:37-94]() [docs/monitor/metric-name-catalog.md:43-55]()

The dashboard examples also query `tq_controller_uptime_seconds` and `tq_controller_memory_rss_bytes`, filtered by `project` and `experiment_name`. [rl_insight/config/services/grafana/dashboards/verl/verl_tainer_v1_with_sglang_engine.json:33-68]() [rl_insight/config/services/grafana/dashboards/verl-omni/verl_omni_trainer_v1_with_vllm_omni_engine.json:33-68]()

Sources: [docs/monitor/metric-name-catalog.md:1-95]() [rl_insight/config/services/grafana/dashboards/verl/verl_tainer_v1_with_vllm_engine.json:37-94]() [rl_insight/config/services/grafana/dashboards/verl/verl_tainer_v1_with_sglang_engine.json:33-68]() [rl_insight/config/services/grafana/dashboards/verl-omni/verl_omni_trainer_v1_with_vllm_omni_engine.json:33-68]()

---

## Grafana Provisioning System, Runtime Staging, and Custom Dashboards

### Provisioning configuration

The bundled dashboard provider uses a file provider named `RL-Insight`, scans the configured dashboard path, allows UI updates, and maps the dashboard directory structure to Grafana folders. 

`grafana.ini` provides configuration parameters for embedding, anonymous authentication, and feature toggles such as `dashboardSectionVariables = true`. [rl_insight/config/services/grafana/grafana.ini:1-17]()

### Runtime staging and custom dashboards

The dashboard staging tests exercise `_stage_grafana_dashboards` through `rl_insight.server.runtime`. The test configuration supplies `grafana.dashboards_dir` for bundled dashboards and optionally `grafana.extra_dashboard_dir` for additional dashboards. The tests verify that staging copies dashboard files without parsing their JSON, rejects JSON filename collisions before copying extra files, refreshes extra dashboard contents when staged again, and rejects a missing or non-directory extra path. [tests/monitor/ut/test_grafana_dashboards.py:24-50]() [tests/monitor/ut/test_grafana_dashboards.py:52-71]() [tests/monitor/ut/test_grafana_dashboards.py:73-90]() [tests/monitor/ut/test_grafana_dashboards.py:92-108]()

The test suite names the runtime destination as a dashboards directory beneath the supplied runtime directory. The `--extra-dashboard-dir` CLI option is the user-facing mechanism for supplying custom dashboards; consult the custom dashboard guide for its usage details. [tests/monitor/ut/test_grafana_dashboards.py:42-49]() [docs/monitor/custom_dashboards.md:10-19]()

### Dashboard staging and query flow

Diagram: Dashboard assets to Grafana panels
```mermaid
flowchart LR
    subgraph DashboardAssets ["Dashboard Assets"]
        bundled_dashboards["rl_insight/config/services/grafana/dashboards/"]
        custom_dashboards["--extra-dashboard-dir"]
    end

    subgraph RuntimeStaging ["Runtime Staging"]
        stage_function["_stage_grafana_dashboards"]
        runtime_directory["~/.rl-insight/runtime/dashboards"]
    end

    subgraph GrafanaProvisioning ["Grafana Provisioning"]
        provider_config["provisioning/dashboards/default.yml"]
        grafana_folders["foldersFromFilesStructure"]
        grafana_panels["Prometheus and Tempo panels"]
    end

    bundled_dashboards --> stage_function
    custom_dashboards --> stage_function
    stage_function --> runtime_directory
    provider_config --> runtime_directory
    runtime_directory --> grafana_folders
    grafana_folders --> grafana_panels
```

Sources: [tests/monitor/ut/test_grafana_dashboards.py:24-50]() [docs/monitor/custom_dashboards.md:10-19]() [rl_insight/config/services/grafana/grafana.ini:1-17]()

---

## Dashboard Variables and Panel Transformations

Dashboard query expressions use variables to filter data by run and engine dimensions. In the vLLM dashboard, the query expressions reference `$vllm_model_name`, `$workerid`, and `$replica`, as well as `${project:regex}` and `${experiment_name:regex}`. The expressions aggregate token rates by model, engine, replica, project, and experiment. [rl_insight/config/services/grafana/dashboards/verl/verl_tainer_v1_with_vllm_engine.json:51-80]()

| Variable or expression | Use shown in dashboard |
|---|---|
| `${project:regex}` | Filters Prometheus queries by `project`. [rl_insight/config/services/grafana/dashboards/verl/verl_tainer_v1_with_vllm_engine.json:51-56]() |
| `${experiment_name:regex}` | Filters Prometheus queries by `experiment_name`. [rl_insight/config/services/grafana/dashboards/verl/verl_tainer_v1_with_vllm_engine.json:51-56]() |
| `$vllm_model_name` | Filters vLLM series by `model_name`. [rl_insight/config/services/grafana/dashboards/verl/verl_tainer_v1_with_vllm_engine.json:51-56]() |
| `$workerid` | Filters the vLLM `engine` label. [rl_insight/config/services/grafana/dashboards/verl/verl_tainer_v1_with_vllm_engine.json:51-56]() |
| `$replica` | Filters the vLLM `replica` label. [rl_insight/config/services/grafana/dashboards/verl/verl_tainer_v1_with_vllm_engine.json:51-56]() |

### Panel transformations

Panel transformations reshape query results for visualization; they do not change the underlying metric or trace data. The `slime` dashboard filters and combines Tempo query results using transformations keyed by query reference. Its panel description clarifies that replica rows represent returned client calls, including client-side waiting and retries, rather than pure engine execution time. [rl_insight/config/services/grafana/dashboards/slime/slime_training_with_sglang.json:16-40]() [rl_insight/config/services/grafana/dashboards/slime/slime_training_with_sglang.json:96-135]()

### Natural-language concepts mapped to code entities

Diagram: Dashboard concepts and concrete dashboard entities
```mermaid
flowchart LR
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        training_metric["Training metric"]
        engine_throughput["Engine token throughput"]
        state_timeline["Training state timeline"]
        custom_dashboard["Custom dashboard directory"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        catalog["docs/monitor/metric-name-catalog.md"]
        vllm_dashboard["verl_tainer_v1_with_vllm_engine.json"]
        slime_dashboard["slime_training_with_sglang.json"]
        staging_test["test_grafana_dashboards.py"]
        extra_directory_key["grafana.extra_dashboard_dir"]
    end

    training_metric --> catalog
    engine_throughput --> vllm_dashboard
    state_timeline --> slime_dashboard
    custom_dashboard --> extra_directory_key
    extra_directory_key --> staging_test
```

Sources: [docs/monitor/metric-name-catalog.md:1-22]() [rl_insight/config/services/grafana/dashboards/verl/verl_tainer_v1_with_vllm_engine.json:37-80]() [rl_insight/config/services/grafana/dashboards/slime/slime_training_with_sglang.json:16-40]() [tests/monitor/ut/test_grafana_dashboards.py:24-50]()

### Natural-language concepts mapped to query and staging behavior

Diagram: Query and custom-dashboard implementation mapping
```mermaid
flowchart TD
    prometheus_metric_panel["Prometheus metric panel"] --> vllm_expression["rate(vllm:request_prompt_tokens_sum)"]
    run_selection["Project and experiment selection"] --> prom_labels["project and experiment_name"]
    tempo_state_panel["Tempo state panel"] --> slime_traceql["span.monitor.trace_segment = state_interval"]
    custom_dashboard_input["--extra-dashboard-dir"] --> extra_config_key["grafana.extra_dashboard_dir"]
    extra_config_key --> staging_function["_stage_grafana_dashboards"]
    staging_function --> runtime_dashboards["runtime/dashboards"]
```

Sources: [rl_insight/config/services/grafana/dashboards/verl/verl_tainer_v1_with_vllm_engine.json:51-80]() [rl_insight/config/services/grafana/dashboards/slime/slime_training_with_sglang.json:16-40]() [tests/monitor/ut/test_grafana_dashboards.py:24-50]()

---

# Page: Agent Loop Trajectory Protocol

# Agent Loop Trajectory Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/community/lark-qr.png](assets/community/lark-qr.png)
- [docs/monitor/agent_loop_protocol.md](docs/monitor/agent_loop_protocol.md)
- [rl_insight/agent_loop.py](rl_insight/agent_loop.py)
- [rl_insight/config/services/grafana/dashboards/agent_loop_trajectory/agent_loop_trajectory.json](rl_insight/config/services/grafana/dashboards/agent_loop_trajectory/agent_loop_trajectory.json)
- [rl_insight/config/services/grafana/dashboards/quick_start_demo/quick_start_demo.json](rl_insight/config/services/grafana/dashboards/quick_start_demo/quick_start_demo.json)
- [tests/monitor/ut/test_agent_loop.py](tests/monitor/ut/test_agent_loop.py)

</details>



This document details the framework-independent Agent Loop protocol implemented in `rl_insight/agent_loop.py` and `docs/monitor/agent_loop_protocol.md`. It covers session identity fields, session termination attributes, span contracts and lane derivation, emitted hierarchy metrics, ownership boundaries, and the `agent_loop_trajectory` Grafana dashboard.

Sources: [docs/monitor/agent_loop_protocol.md:3-6](), [rl_insight/agent_loop.py:15-21]()

## Protocol Ownership

The Agent Loop protocol defines clear ownership boundaries for different concerns across components:

| Concern | Owner | Rule |
|---|---|---|
| Lane ID, identity fields, span names, dashboard metrics | RL-Insight | Do not redefine these in an agent framework. |
| Trainer configuration and lazy initialization | Trainer integration (for example, verl) | Forward calls to RL-Insight; do not encode agent semantics. |
| Task, generation, and session lifecycle events | Agent runtime | Call the protocol at the correct business boundary. |

Sources: [docs/monitor/agent_loop_protocol.md:8-14]()

## Initialization

Before emitting any agent loop events, the normal RL-Insight monitor API must be initialized using `rl_insight.init()` with project and experiment names [docs/monitor/agent_loop_protocol.md:16-26](). All workers emitting data must set `RL_INSIGHT_SERVER_URL` and pass matching project and experiment identity fields [docs/monitor/agent_loop_protocol.md:28-30]().

```python
import rl_insight

rl_insight.init(
    project="my-project",
    experiment_name="my-experiment",
)
```

Sources: [docs/monitor/agent_loop_protocol.md:16-31]()

## Session Lifecycle

The agent loop session is managed through `agent_loop_session()` and the `_AgentLoopSession` container defined in `rl_insight/agent_loop.py` [rl_insight/agent_loop.py:146-210]().

### Diagram: Session Lifecycle to Code Mapping

```mermaid
graph TD
    subgraph NaturalLanguage[""Natural Language Space""]
        NL_INIT[""StartAgentSession""] --> NL_FINISH[""FinishSessionAndTrajectories""]
    end

    subgraph CodeSpace[""Code Entity Space""]
        CS_FUNC[""rl_insight.agent_loop.agent_loop_session()""] --> CS_OBJ[""rl_insight.agent_loop._AgentLoopSession""]
        CS_OBJ --> CS_FINISH[""rl_insight.agent_loop._AgentLoopSession.finish()""]
        CS_FINISH --> CS_SPAN[""rl_insight.api.trace_span()""]
    end

    NL_INIT --> CS_FUNC
    NL_FINISH --> CS_FINISH
```

Sources: [docs/monitor/agent_loop_protocol.md:33-48](), [rl_insight/agent_loop.py:146-210]()

### Creating a Session

Exactly one session object should be created at the beginning of an agent session using `agent_loop_session()` [rl_insight/agent_loop.py:189-210](). This establishes the immutable identity dictionary for the session.

```python
from rl_insight import agent_loop_session

session = agent_loop_session(
    project="my-project",
    experiment_name="my-experiment",
    sample=17,
    session=0,
    traj=0,
    uid="request-17",
    global_steps=7,
    session_id="session-abc",
)
```

Sources: [docs/monitor/agent_loop_protocol.md:33-48](), [rl_insight/agent_loop.py:189-199]()

### Required Identity Fields

`agent_loop_session()` returns an `_AgentLoopSession` instance whose `identity` attribute contains [rl_insight/agent_loop.py:146-210]():

| Field | Requirement |
|---|---|
| `project` | String project identity; must match the dashboard variable. |
| `experiment_name` | String experiment identity; must match the dashboard variable. |
| `sample` | String sample identity. |
| `session` | String session identity within the sample. |
| `traj` | Initial zero-based trajectory ID. |
| `state_lane_id` | Canonical lane ID; derive later trajectories with `agent_loop_lane_id`. |
| `uid` | Optional request UID; use `""` when unavailable. |
| `global_steps` | Numeric trainer step, or `""` when unavailable. |
| `session_id` | Optional framework session ID; use `""` when unavailable. |

The `state_lane_id` is formatted via `agent_loop_lane_id()` as `experiment=<experiment_name>/sample=<sample>/session=<session>/traj=<traj>` [rl_insight/agent_loop.py:43-48](). For a one-based `chain_id`, `traj` is derived as `chain_id - 1` [rl_insight/agent_loop.py:112-114](). All spans for one session must use matching `experiment`, `sample`, `session`, and `global_steps`.

Sources: [docs/monitor/agent_loop_protocol.md:77-99](), [rl_insight/agent_loop.py:43-48](), [rl_insight/agent_loop.py:112-114](), [rl_insight/agent_loop.py:201-210]()

### Finishing a Session

When the session concludes, `session.finish()` must be called exactly once [rl_insight/agent_loop.py:153-187](). This publishes dashboard metadata gauges and the session-level span.

```python
session.finish(
    trajectories=trajectories,
    status="success",
    runner_name="task",
    reward_source="reward_info",
    finished=True,
)
```

The `trajectories` argument is a sequence of objects supporting optional attributes:

| Attribute | Meaning | Dashboard use |
|---|---|---|
| `chain_id` | One-based framework chain ID | Converted to zero-based `traj` [rl_insight/agent_loop.py:112-114]() |
| `reward_score` | Final scalar reward | Trajectory title [rl_insight/agent_loop.py:115-127]() |
| `num_turns` | Number of model turns | Trajectory title [rl_insight/agent_loop.py:116-127]() |

If `chain_id` is absent, list position determines the zero-based trajectory ID [rl_insight/agent_loop.py:112-114](). RL-Insight emits all `agent_loop_*` hierarchy metrics inside `finish()`; agent frameworks must not emit those metrics manually.

Sources: [docs/monitor/agent_loop_protocol.md:51-75](), [rl_insight/agent_loop.py:112-128](), [rl_insight/agent_loop.py:153-187]()

## Attribute Typing

`trace_span()` accepts OpenTelemetry scalar values (`str`, `bool`, `int`, `float`) or homogeneous sequences of those scalars [docs/monitor/agent_loop_protocol.md:101-105](). Complex objects must be JSON-encoded by the caller [docs/monitor/agent_loop_protocol.md:105]().

Key typing rules:
* `global_steps` must remain numeric when a step exists; do not convert it to a string [docs/monitor/agent_loop_protocol.md:107]().
* Empty optional string fields should be `""`, not `None` [docs/monitor/agent_loop_protocol.md:108]().
* Timestamps are Unix epoch nanoseconds [docs/monitor/agent_loop_protocol.md:109]().

The dashboard's step filter uses exact numeric matching, so string `global_steps` values produce empty results [docs/monitor/agent_loop_protocol.md:111-112]().

Sources: [docs/monitor/agent_loop_protocol.md:101-112]()

## Completed Span Contract

Use `trace_span()` for completed spans [rl_insight/agent_loop.py:30](). The required names and attributes are:

| Span | Required source | Required attributes |
|---|---|---|
| `agent_session` | `session.finish()` | `monitor.trace_source="session"`, identity, `runner_name`, `status`, `num_trajectories`, `reward_source`, `finished` [rl_insight/agent_loop.py:173-186]() |
| `agent_task` | Task runner | `monitor.trace_source="task"`, identity, `task_name`, `image_ref`, `prompt_hash`, `status`, `reward`, `accuracy`, `finished`, `reward_posted`, `error` [docs/monitor/agent_loop_protocol.md:121]() |
| `gateway_generation` | Model gateway | `monitor.trace_source="gateway"`, identity, `state_lane_id`, `traj`, `chain_id`, `turn`, `type`, `tools`, `tool_args`, `reasoning`, `content`, `prompt_tokens`, `completion_tokens`, `finish_reason`, `status`, `error` [docs/monitor/agent_loop_protocol.md:122]() |

Status values must be one of: `success`, `failure`, `empty`, `capacity_exhausted`, or `error` [docs/monitor/agent_loop_protocol.md:124-125](). Keep timestamps monotonic within spans and include failures even when operations raise exceptions [docs/monitor/agent_loop_protocol.md:125-126]().

Sources: [docs/monitor/agent_loop_protocol.md:114-127](), [rl_insight/agent_loop.py:173-186]()

### Turn Text Fields

A turn carries four text fields. `tools` and `tool_args` are parallel lists with one entry per tool call [docs/monitor/agent_loop_protocol.md:128-131]():

| Field | Content |
|---|---|
| `tools` | Tool names, e.g. `["shell"]` [docs/monitor/agent_loop_protocol.md:135](). |
| `tool_args` | Tool arguments, i.e. command arguments. JSON-encoded per call [docs/monitor/agent_loop_protocol.md:136](). |
| `reasoning` | Model reasoning: text before `</think>` [docs/monitor/agent_loop_protocol.md:137](). |
| `content` | Answer content: text after `</think>` [docs/monitor/agent_loop_protocol.md:138](). |

Frameworks whose chat template prefills an opening `<think>` should split completion at the closing tag and publish both halves separately rather than combining them into a single string [docs/monitor/agent_loop_protocol.md:140-146]().

Sources: [docs/monitor/agent_loop_protocol.md:128-151]()

## Emitted Metrics Hierarchy

`_publish_agent_loop_session()` in `rl_insight/agent_loop.py` publishes a hierarchy of Prometheus gauges that populate the Grafana dashboard [rl_insight/agent_loop.py:69-144](). These metrics use the `rl_insight_monitor` prefix via `_metric_gauge()` [rl_insight/agent_loop.py:50-60]().

### Diagram: Metrics Hierarchy to Code Mapping

```mermaid
graph TD
    subgraph NaturalLanguage[""Natural Language Space""]
        NL_HIERARCHY[""AgentLoopHierarchyMetrics""] --> NL_PROMETHEUS[""PrometheusMetricsScrape""]
    end

    subgraph CodeSpace[""Code Entity Space""]
        CS_PUBLISH[""rl_insight.agent_loop._publish_agent_loop_session()""] --> CS_GAUGE[""rl_insight.agent_loop._metric_gauge()""]
        CS_GAUGE --> CS_API[""rl_insight.api.metric_gauge()""]
    end

    NL_HIERARCHY --> CS_PUBLISH
    CS_API --> NL_PROMETHEUS
```

Sources: [rl_insight/agent_loop.py:50-144]()

### Diagram: Agent Loop Prometheus Metrics Hierarchy

```mermaid
graph TD
    A[""agent_loop_run_info""] --> B[""agent_loop_sample_info""]
    B --> C[""agent_loop_session_info""]
    C --> D[""agent_loop_traj_info""]

    A -- "Labels: experiment_name, global_steps, title" --> E[""Prometheus""]
    B -- "Labels: experiment_name, global_steps, sample, title" --> E
    C -- "Labels: experiment_name, global_steps, sample, session, sess_key, title" --> E
    D -- "Labels: experiment_name, global_steps, sample, session, traj, leaf, title" --> E
```

Sources: [rl_insight/agent_loop.py:69-144]()

## Dashboard Mapping

The bundled Agent Loop Trajectory dashboard (`rl_insight/config/services/grafana/dashboards/agent_loop_trajectory/agent_loop_trajectory.json`) queries Tempo by `state_lane_id`, `experiment_name`, `project`, `global_steps`, and span source [rl_insight/config/services/grafana/dashboards/agent_loop_trajectory/agent_loop_trajectory.json:40](). Session metadata gauges structure the experiment → sample → session → trajectory tree in Grafana [docs/monitor/agent_loop_protocol.md:153-158]().

A minimal valid run requires:
1. One `agent_loop_session()` call [docs/monitor/agent_loop_protocol.md:160]().
2. At least one `gateway_generation` span with a valid lane ID [docs/monitor/agent_loop_protocol.md:161]().
3. One `session.finish()` call [docs/monitor/agent_loop_protocol.md:162]().

Task spans remain optional but enable summary panels [docs/monitor/agent_loop_protocol.md:166]().

Sources: [docs/monitor/agent_loop_protocol.md:153-167](), [rl_insight/config/services/grafana/dashboards/agent_loop_trajectory/agent_loop_trajectory.json:40]()

## Smoke Test

A smoke test verifies protocol compliance and query execution against a running RL-Insight stack:

```bash
pytest tests/monitor/special_e2e/test_monitor_smoke.py \
  -k agent_loop_dashboard_should_query_generated_protocol_data
```

Sources: [docs/monitor/agent_loop_protocol.md:168-175]()

---

# Page: Containerized Deployment (Docker)

# Containerized Deployment (Docker)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/ghcr_cleanup.yml](.github/workflows/ghcr_cleanup.yml)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/entrypoint.py](docker/entrypoint.py)
- [docker/healthcheck.py](docker/healthcheck.py)
- [docs/monitor/server_installation.md](docs/monitor/server_installation.md)
- [tests/monitor/special_e2e/docker_smoke_test.sh](tests/monitor/special_e2e/docker_smoke_test.sh)

</details>



This page documents the containerized deployment architecture for RL-Insight, covering the Docker image build configuration (`docker/Dockerfile`), the entrypoint signal wrapper (`docker/entrypoint.py`), service readiness probes (`docker/healthcheck.py`), context build exclusions (`.dockerignore`), the GitHub Actions image build and release workflow (`.github/workflows/docker.yml`), and container smoke testing (`tests/monitor/special_e2e/docker_smoke_test.sh`).

Sources: `docker/Dockerfile` [docker/Dockerfile:1-57](), `docker/entrypoint.py` [docker/entrypoint.py:1-16](), `docker/healthcheck.py` [docker/healthcheck.py:1-68](), `.dockerignore` [.dockerignore:1-23](), `.github/workflows/docker.yml` [.github/workflows/docker.yml:1-186](), `tests/monitor/special_e2e/docker_smoke_test.sh` [tests/monitor/special_e2e/docker_smoke_test.sh:1-53]()

---

## 1. Dockerfile & Build Configuration

The `docker/Dockerfile` file builds the RL-Insight observability image, bundling the CLI with Prometheus, Tempo, and Grafana [docker/Dockerfile:1-4].

### Base Image and System Dependencies
- **Base Image**: `python:3.11-slim-bookworm` [docker/Dockerfile:6-7].
- **Environment Variables**: `PYTHONUNBUFFERED=1` and `PIP_NO_CACHE_DIR=1` [docker/Dockerfile:11-12].
- **System Packages**: `ca-certificates` (for downloading release binaries), `tini` (to reap orphaned service processes), and debugging utilities like `curl`, `wget`, `zip`, `unzip`, `vim`, `less`, `procps`, `net-tools`, and `iputils-ping` [docker/Dockerfile:14-24]. An `ll` shell alias is appended to `/root/.bashrc` [docker/Dockerfile:24].
- **Privilege Model**: The container runs as root to facilitate in-container debugging, with service state and manifests stored under `/root/.rl-insight` [docker/Dockerfile:18-19].

### Package and Service Installation Data Flow

Title: "Dockerfile Build and Service Staging Architecture"
```mermaid
graph TD
    pyproject[ "pyproject.toml" ] -->|COPY| workdir[ "/opt/rl-insight" ]
    readme[ "README.md" ] -->|COPY| workdir
    license[ "LICENSE" ] -->|COPY| workdir
    rl_insight_src[ "rl_insight/" ] -->|COPY| workdir
    recipe_src[ "recipe/" ] -->|COPY| workdir
    workdir -->|RUN pip install .| python_pkg[ "Python Package Installed" ]
    python_pkg -->|RUN rl-insight server install| service_install[ "Binaries Downloaded to ~/.rl-insight/services" ]
    service_install -->|rm -rf| clean_cache[ "Download Cache Purged" ]
    clean_cache -->|COPY| entrypoint_script[ "docker/entrypoint.py & docker/healthcheck.py" ]
```
Sources: `docker/Dockerfile` [docker/Dockerfile:26-45]()

1. **Python Package Layer**: Copies `pyproject.toml`, `README.md`, `LICENSE`, `rl_insight/`, and `recipe/` to `/opt/rl-insight`, then executes `pip install .` [docker/Dockerfile:26-36]. A build argument `PIP_INDEX_URL` (defaulting to `https://pypi.org/simple`) allows specifying custom mirrors [docker/Dockerfile:30-35].
2. **Service Binaries Installation**: Runs `rl-insight server install` to fetch pinned versions of Prometheus, Tempo, and Grafana, purging the `_downloads` cache immediately after installation [docker/Dockerfile:38-42].

### Ports, Volumes, and Runtime Configuration
- **Exposed Ports**: 
  - `18080`: RL-Insight internal API [docker/Dockerfile:48-49].
  - `3000`: Grafana UI/API [docker/Dockerfile:48-49].
  - `9090`: Prometheus web/API [docker/Dockerfile:48-49].
  - `3200`: Grafana Tempo query/ingester [docker/Dockerfile:48-49].
  - `4318`: OpenTelemetry OTLP/HTTP receiver [docker/Dockerfile:48-49].
- **Data Volume**: Declares a volume mount point at `/root/.rl-insight/data` for persistent storage [docker/Dockerfile:46].
- **Startup and Command**: Entrypoint uses `tini` forwarding to `python /opt/rl-insight/docker/entrypoint.py` with default command `server start --attach-logs` [docker/Dockerfile:54-57].

Sources: `docker/Dockerfile` [docker/Dockerfile:1-57](), `docs/monitor/server_installation.md` [docs/monitor/server_installation.md:161-164]()

---

## 2. Entrypoint and Signal Handling

The container entrypoint script `docker/entrypoint.py` wraps CLI execution to manage signal propagation and clear stale state files [docker/entrypoint.py:1-16].

Title: "Entrypoint Signal Mapping and State Cleanup Execution"
```mermaid
sequenceDiagram
    participant DockerEngine as "Docker Engine"
    participant TiniInit as "Tini Init (PID 1)"
    participant EntrypointPy as "docker/entrypoint.py"
    participant CliMain as "rl_insight.cli.main()"
    
    DockerEngine->>TiniInit: "Send SIGTERM / SIGINT"
    TiniInit->>EntrypointPy: "Forward signal via signal handler"
    Note over EntrypointPy: "Binds signal.SIGTERM and signal.SIGINT to signal.default_int_handler"
    EntrypointPy->>EntrypointPy: "Unlinks stale run/rl-insight-services.json"
    EntrypointPy->>CliMain: "Invokes main()"
    Note over CliMain: "Triggers clean server shutdown sequence"
    CliMain-->>DockerEngine: "Exits with status 130"
```
Sources: `docker/Dockerfile` [docker/Dockerfile:54-57](), `docker/entrypoint.py` [docker/entrypoint.py:1-16]()

### Implementation Details (`docker/entrypoint.py`)
- **Signal Mapping**: Binds `signal.SIGTERM` and `signal.SIGINT` to `signal.default_int_handler`, allowing Docker stop requests to mimic local Ctrl+C interactive interruptions [docker/entrypoint.py:9-11].
- **Stale State Removal**: Unlinks any stale service runtime state files (`run/rl-insight-services.json`) left over from abrupt container stops before container restart [docker/entrypoint.py:13-15].
- **Execution**: Delegates to `rl_insight.cli.main()` [docker/entrypoint.py:16].

Sources: `docker/entrypoint.py` [docker/entrypoint.py:1-16](), `docker/Dockerfile` [docker/Dockerfile:54-57]()

---

## 3. Healthcheck Probe

The `docker/healthcheck.py` script checks service readiness across all four bundled components using `urllib.request` without requiring external utilities like `curl` [docker/healthcheck.py:1-69].

Title: "Healthcheck Probe Network Polling and Endpoint Validation"
```mermaid
graph TD
    healthcheck[ "docker/healthcheck.py" ] -->|local_addresses()| loopbackHost[ "Loopback IP Address" ]
    loopbackHost -->|format_host_port()| opener[ "urllib.request.build_opener" ]
    opener -->|GET /healthz| apiPort[ "Port 18080: RL-Insight API" ]
    opener -->|GET /-/ready| promPort[ "Port 9090: Prometheus" ]
    opener -->|GET /ready| tempoPort[ "Port 3200: Tempo" ]
    opener -->|GET /api/health| grafanaPort[ "Port 3000: Grafana" ]
    apiPort -->|Status 200| healthyCheck[ "Service Healthy" ]
    promPort -->|Status 200| healthyCheck
    tempoPort -->|Status 200| healthyCheck
    grafanaPort -->|Status 200| healthyCheck
```
Sources: `docker/healthcheck.py` [docker/healthcheck.py:1-68]()

### Probe Parameters (`docker/Dockerfile`)
- **Interval**: Every `30s` [docker/Dockerfile:51].
- **Timeout**: `15s` [docker/Dockerfile:51].
- **Start Period**: `90s` (allows time for binary initialization) [docker/Dockerfile:51].
- **Retries**: `3` consecutive failures mark the container as unhealthy [docker/Dockerfile:51].

Sources: `docker/Dockerfile` [docker/Dockerfile:51-53](), `docker/healthcheck.py` [docker/healthcheck.py:1-68]()

---

## 4. Build Context Exclusions (`.dockerignore`)

The `.dockerignore` file keeps the Docker build context small by excluding local development artifacts, virtual environments, caches, and VCS data [.dockerignore:1-24].

- **Excluded Patterns**:
  - `.git/` (package version is static in `pyproject.toml`) [.dockerignore:8-10]
  - Virtual environments (`**/.venv/`, `**/.venvs/`) [.dockerignore:12-14]
  - Python caches and test artifacts (`**/__pycache__/`, `**/*.py[cod]`, `**/*.egg-info/`, `**/.pytest_cache/`, `**/.ruff_cache/`, `**/.mypy_cache/`) [.dockerignore:16-22]
  - Jupyter checkpoints (`**/.ipynb_checkpoints/`) [.dockerignore:23-24]

Sources: `.dockerignore` [.dockerignore:1-23]()

---

## 5. CI Workflow (`.github/workflows/docker.yml`)

The GitHub Actions workflow for Docker handles image builds, smoke testing, and registry publishing [.github/workflows/docker.yml:1-186].

Title: "Docker CI Workflow and Release Pipeline Execution"
```mermaid
graph TD
    trigger[ "PR Push Schedule WorkflowDispatch" ] -->|Trigger| changesJob[ "changes Job" ]
    changesJob -->|Evaluate Stale/Commit| changesOutput{ "changes.outputs.build" }
    changesOutput -- "true" --> smokeJob[ "smoke Job ubuntu-latest" ]
    smokeJob -->|docker build| buildImage[ "Build rl-insight:smoke" ]
    buildImage -->|docker_smoke_test.sh| runSmoke[ "Verify Startup Stop Restart Crash" ]
    runSmoke -->|Passes| releaseJob[ "release Job Tag Push" ]
    runSmoke -->|Passes| nightlyJob[ "nightly Job Main Branch" ]
    releaseJob -->|Docker Buildx| ghcrRelease[ "Push to ghcr.io SemVer Tags" ]
    nightlyJob -->|Docker Buildx| ghcrNightly[ "Push Nightly & Sha Tags" ]
```
Sources: `.github/workflows/docker.yml` [.github/workflows/docker.yml:1-186]()

### Jobs
1. **`changes`**: Acts as a gate determining if a Docker image build is necessary. For scheduled runs, it checks if `main` has moved since the last nightly build or if the existing nightly build is stale (older than `STALE_DAYS`, default 7 days) [.github/workflows/docker.yml:35-71].
2. **`smoke`**: Conditional on `changes` outputting `build: true` [.github/workflows/docker.yml:74]. Builds `rl-insight:smoke` [.github/workflows/docker.yml:83] and executes `tests/monitor/special_e2e/docker_smoke_test.sh` [.github/workflows/docker.yml:86].
3. **`release`**: Triggers on semver version tags (`v*`) on `push` events [.github/workflows/docker.yml:91], depending on `smoke` [.github/workflows/docker.yml:92]. Sets up QEMU and Docker Buildx [.github/workflows/docker.yml:103-106], logs into GHCR [.github/workflows/docker.yml:108-112], and publishes multi-architecture images (`linux/amd64`, `linux/arm64`) with semver tags [.github/workflows/docker.yml:116-135].
4. **`nightly`**: Builds and pushes a rolling `nightly` image from `main` on `push` or `schedule` events [.github/workflows/docker.yml:142], dependent on `smoke` [.github/workflows/docker.yml:143]. Pushes `nightly` and immutable `nightly-<date>-<sha>` tags [.github/workflows/docker.yml:172-186].

Sources: `.github/workflows/docker.yml` [.github/workflows/docker.yml:1-186]()

---

## 6. End-to-End Smoke Test (`docker_smoke_test.sh`)

The script `tests/monitor/special_e2e/docker_smoke_test.sh` validates container runtime behavior across four criteria [tests/monitor/special_e2e/docker_smoke_test.sh:1-54]:

1. **Startup & Health Check**: Starts the container in detached mode and polls health status until it becomes `healthy` [tests/monitor/special_e2e/docker_smoke_test.sh:32-33].
2. **Graceful Shutdown**: Issues `docker stop` and asserts that the container exits with code `0` [tests/monitor/special_e2e/docker_smoke_test.sh:35-37].
3. **Restart Recovery**: Restarts the container and verifies health recovery and stale state clearance [tests/monitor/special_e2e/docker_smoke_test.sh:39-41].
4. **Crash Propagation**: Force-kills an internal service process (e.g., Prometheus) via `docker exec` and `os.kill()` and verifies that the foreground stack detects failure, shuts down, and exits with a non-zero exit code [tests/monitor/special_e2e/docker_smoke_test.sh:43-52].

Sources: `tests/monitor/special_e2e/docker_smoke_test.sh` [tests/monitor/special_e2e/docker_smoke_test.sh:1-53]()

---

# Page: Client Backends: Ray and Push

# Client Backends: Ray and Push

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/monitor/push-distributions.md](docs/monitor/push-distributions.md)
- [rl_insight/client/__init__.py](rl_insight/client/__init__.py)
- [rl_insight/client/base.py](rl_insight/client/base.py)
- [rl_insight/client/push/__init__.py](rl_insight/client/push/__init__.py)
- [rl_insight/client/push/client.py](rl_insight/client/push/client.py)
- [rl_insight/client/push/driver.py](rl_insight/client/push/driver.py)
- [rl_insight/client/push/poller.py](rl_insight/client/push/poller.py)
- [rl_insight/client/push/sinks/__init__.py](rl_insight/client/push/sinks/__init__.py)
- [rl_insight/client/push/sinks/base.py](rl_insight/client/push/sinks/base.py)
- [rl_insight/client/push/sinks/logging.py](rl_insight/client/push/sinks/logging.py)
- [rl_insight/client/push/sinks/otlp.py](rl_insight/client/push/sinks/otlp.py)
- [rl_insight/client/push/tags.py](rl_insight/client/push/tags.py)
- [rl_insight/client/push/translate.py](rl_insight/client/push/translate.py)
- [rl_insight/client/ray_monitor_client.py](rl_insight/client/ray_monitor_client.py)
- [rl_insight/collector/base.py](rl_insight/collector/base.py)
- [rl_insight/collector/ray_monitor_hub.py](rl_insight/collector/ray_monitor_hub.py)
- [rl_insight/server/http_api.py](rl_insight/server/http_api.py)
- [rl_insight/utils/opentelemetry_utils.py](rl_insight/utils/opentelemetry_utils.py)
- [rl_insight/utils/protocol.py](rl_insight/utils/protocol.py)
- [tests/monitor/e2e/test_run_isolation.py](tests/monitor/e2e/test_run_isolation.py)
- [tests/monitor/ut/client/push/test_push_distributions.py](tests/monitor/ut/client/push/test_push_distributions.py)
- [tests/monitor/ut/client/push/test_push_translate.py](tests/monitor/ut/client/push/test_push_translate.py)
- [tests/monitor/ut/client/test_base.py](tests/monitor/ut/client/test_base.py)
- [tests/monitor/ut/client/test_ray_monitor_client.py](tests/monitor/ut/client/test_ray_monitor_client.py)
- [tests/monitor/ut/collector/test_ray_monitor_hub.py](tests/monitor/ut/collector/test_ray_monitor_hub.py)
- [tests/monitor/ut/utils/test_opentelemetry_utils.py](tests/monitor/ut/utils/test_opentelemetry_utils.py)

</details>



## 1. Purpose and Scope

This document details the telemetry client subsystem located in `rl_insight/client/`. RL-Insight supports two distinct training-side telemetry transmission backends:
1. **Ray Backend**: Delegates telemetry emission asynchronously to a job-scoped Ray actor hub (`MonitorHubActor`) via `MonitorRayClient` [rl_insight/client/ray_monitor_client.py:125-163]().
2. **Push Backend**: Forwards metrics, spans, and rollout events in-process directly to one or more configured `PushSink` drivers (`PushMonitorClient`) without requiring a Ray actor cluster or a self-hosted server [rl_insight/client/push/client.py]().

This page covers the abstract base interfaces, backend factory registration, Ray-based distribution, the complete push pipeline (event-to-sink mapping, stream routing, sink driver loading, Prometheus metric polling, metric translation, environment tagging, and OTLP/logging sinks), configuration loading via `MonitorBackend`, and associated unit test suites.

Sources:
- `rl_insight/client/ray_monitor_client.py`
- `rl_insight/client/push/client.py`
- `rl_insight/client/push/driver.py`
- `rl_insight/client/push/sinks/base.py`

---

## 2. The `MonitorClient` Base Interface and Backend Factory

Training code interacts with RL-Insight through telemetry APIs (`metric_count`, `metric_gauge`, `trace_state`, etc.) that delegate to a global monitor state singleton (`_MonitorState`). The singleton resolves the underlying client using the backend factory defined in `rl_insight/client/base.py` [rl_insight/client/base.py:39-91]() and registered in `rl_insight/client/__init__.py`.

Diagram: Client Backend Resolution Factory
```mermaid
graph TD
    TrainingAPI["Training Telemetry API\n(rl_insight.api)"] -->|delegates| MonitorState["_MonitorState singleton\n(rl_insight.api)"]
    MonitorState -->|rl_insight.client.base| Factory["create_monitor_client(conf: DictConfig)\n(rl_insight/client/base.py)"]
    Factory -->|server.backend=ray| RayClientFn["create_ray_monitor_client()\n(rl_insight/client/ray_monitor_client.py)"]
    Factory -->|server.backend=push| PushClientFn["create_push_monitor_client()\n(rl_insight/client/push/client.py)"]
    RayClientFn -->|instantiates| RayClient["MonitorRayClient\n(rl_insight/client/ray_monitor_client.py)"]
    PushClientFn -->|instantiates| PushClient["PushMonitorClient\n(rl_insight/client/push/client.py)"]

    classDef code fill:#f9f,stroke:#333,stroke-width:1px;
    class Factory,RayClientFn,PushClientFn,RayClient,PushClient code;
```
*Figure 1: Client factory dispatching to Ray or Push backends using code entity identifiers.*

Sources:
- `rl_insight/client/base.py`
- `rl_insight/client/ray_monitor_client.py`
- `tests/monitor/ut/client/test_base.py`

---

## 3. The Ray Backend

The Ray backend uses `MonitorRayClient` to forward events asynchronously to a job-scoped Ray actor (`MonitorHubActor`) [rl_insight/client/ray_monitor_client.py:125-163]().

### Actor Lifecycle and Discovery

`get_or_create_monitor_hub()` inspects the Ray runtime context to retrieve the current job ID and constructs a job-scoped actor name via `_current_job_actor_name()` (`MonitorRayActor.NAME_{job_id}`) [rl_insight/client/ray_monitor_client.py:46-50]().
- If an actor with that name already exists in `MonitorRayActor.NAMESPACE`, its handle is reused [rl_insight/client/ray_monitor_client.py:68-74]().
- Otherwise, a new non-detached `MonitorHubActor` is instantiated with runtime environment variables (`RL_INSIGHT_SERVER_URL`) [rl_insight/client/ray_monitor_client.py:79-94](). Because the actor is not detached, it cleans up automatically when the training job terminates.

### Fire-and-Forget Event Submission

`MonitorRayClient.apply_event(event)` implements the `MonitorClient` interface by invoking `self._actor.apply_event.remote(event)` [rl_insight/client/ray_monitor_client.py:150-159](). This is a fire-and-forget remote call that does not block training execution on `ray.get()`, ensuring zero training overhead.

Sources:
- `rl_insight/client/ray_monitor_client.py`
- `tests/monitor/ut/client/test_ray_monitor_client.py`
- `rl_insight/collector/ray_monitor_hub.py`

---

## 4. The In-Process Push Backend

The push backend (`rl_insight/client/push/`) provides a lightweight, dependency-minimal telemetry forwarding mechanism that operates entirely within the training process.

Diagram: Push Backend Event Routing
```mermaid
graph TD
    Client["PushMonitorClient.apply_event()\n(rl_insight/client/push/client.py)"] -->|event.kind=trace| RouteTrace["_route_trace()\n(rl_insight/client/push/client.py)"]
    Client -->|event.kind=metric| RouteMetric["_route_metric()\n(rl_insight/client/push/client.py)"]
    RouteTrace -->|PushSink.emit_span| SinkOt["OtlpSpanSink / LoggingSink\n(rl_insight/client/push/sinks/)"]
    RouteMetric -->|PushSink.emit_*| SinkBase["PushSink interface\n(rl_insight/client/push/sinks/base.py)"]
    Poller["PrometheusPoller\n(rl_insight/client/push/poller.py)"] -->|set_active_registry| Translate["ScrapeState.translate()\n(rl_insight/client/push/translate.py)"]
    Translate -->|Emissions| Rollout["PushMonitorClient.emit_rollout()\n(rl_insight/client/push/client.py)"]

    classDef code fill:#f9f,stroke:#333,stroke-width:1px;
    class Client,RouteTrace,RouteMetric,SinkOt,SinkBase,Poller,Translate,Rollout code;
```
*Figure 2: Push backend event routing architecture with code entity mapping.*

### 4.1 Client Architecture and Event Routing

`PushMonitorClient` manages a list of bound sink wrappers (`_BoundSink`), each configured with specific data streams (`metric`, `trace`, `rollout`), a metric prefix, and optional transformation rules.
- **Trace Routing (`_route_trace`)**: Extracts span boundaries (`start_time_ns`, `end_time_ns`), names with `_trace_prefix`, and raw attributes, invoking `emit_span()` on all bound sinks subscribed to the `trace` stream [rl_insight/client/push/client.py]().
- **Metric Routing (`_route_metric`)**: Evaluates incoming counters, gauges, histograms, and timers against sink-specific rules (allowing renaming, scaling factors, and custom tag injection) before invoking sink emission methods [rl_insight/client/push/client.py]().
- **Fault Tolerance (`_safe`)**: If any sink method raises an exception, the error is caught, a warning is logged, the failing sink is marked dead (`bound.alive = False`), and it is pruned from future dispatch rounds to protect the training process from crashing due to observability backend failures [rl_insight/client/push/client.py]().

Sources:
- `rl_insight/client/push/client.py`

### 4.2 Sink Drivers and Factories

`rl_insight/client/push/driver.py` (`build_sink`) loads sink instances dynamically from OmegaConf configuration dictionaries using dotted-path factory lookups.

Built-in sink implementations include:
- **Logging Sink (`rl_insight/client/push/sinks/logging.py`)**: `LoggingSink` formats and logs spans and metrics through Python's standard `logging` module.
- **OTLP Span Sink (`rl_insight/client/push/sinks/otlp.py`)**: `OtlpSpanSink` integrates with OpenTelemetry SDK (`TracerProvider`, `BatchSpanProcessor`, `OTLPSpanExporter`) to export spans to an external OTLP/HTTP collector (such as Tempo or Jaeger). If OpenTelemetry packages are missing, importing `otlp.py` raises `ImportError`, which `driver.py` catches to gracefully disable only that sink.

Sources:
- `rl_insight/client/push/driver.py`
- `rl_insight/client/push/sinks/base.py`
- `rl_insight/client/push/sinks/logging.py`
- `rl_insight/client/push/sinks/otlp.py`

### 4.3 Prometheus Polling and Metric Registry

`PrometheusPoller` (`rl_insight/client/push/poller.py`) periodically scrapes an active Prometheus metric registry (`set_active_registry`) to collect internal framework and hardware counters, translating them into rollout events dispatched via `PushMonitorClient.emit_rollout()`.

Sources:
- `rl_insight/client/push/driver.py`
- `rl_insight/client/push/sinks/base.py`
- `rl_insight/client/push/poller.py`

### 4.4 Translation and Environment Tagging

- **Metric Translation (`rl_insight/client/push/translate.py`)**: The `ScrapeState` class handles the translation of Prometheus text exposition into `Emission` objects, which are then sent to sinks [rl_insight/client/push/translate.py:143-150](). It supports rule types like `counter_delta`, `summary_mean_us`, `gauge`, `gauge_timer`, `ratio`, `histogram`, and `counter_ratio` [rl_insight/client/push/translate.py:37-45](). The `build_family_map` function parses Prometheus text exposition into metric families [rl_insight/client/push/translate.py:59-74](). For `histogram` rules, it computes quantiles and mean values from bucket deltas and handles resets [rl_insight/client/push/translate.py:150-187](), as specified in `docs/monitor/push-distributions.md` [docs/monitor/push-distributions.md:1-29]().
- **Environment Tagging (`rl_insight/client/push/tags.py`)**: `collect_env_tags(rules, environ)` parses declarative configuration rules to extract low-cardinality metadata (e.g., cluster IDs, job ranks, pod names) from environment variables, supporting fallback values and string formatting templates.

Sources:
- `rl_insight/client/push/translate.py`
- `docs/monitor/push-distributions.md`
- `rl_insight/client/push/tags.py`

---

## 5. Backend Selection via `MonitorBackend`

Backend configuration is governed by `MonitorBackend` constants defined in `rl_insight/utils/constants.py`. `load_monitor_config()` merges monitor settings across precedence levels ranging from built-in defaults (`_TRAINING_MONITOR_DEFAULTS`), external YAML config files (`RL_INSIGHT_CONFIG`), explicit programmatic mappings passed to `init()`, and environment overrides (`RL_INSIGHT_SERVER_URL` and `RL_INSIGHT_SERVER_BACKEND`) [rl_insight/client/base.py:62-91]().

Sources:
- `rl_insight/client/base.py`
- `tests/monitor/ut/client/test_base.py`

---

## 6. Push Client Unit and Integration Tests

The test suite under `tests/monitor/ut/client/push/` validates the push monitoring subsystem:
- `test_push_client.py`: Verifies event routing, prefix handling, stream filtering, and fault isolation (`_safe`) when sinks raise exceptions.
- `test_push_integration.py`: Tests end-to-end integration between `PushMonitorClient`, sink drivers, and environment tag collection.
- `test_push_distributions.py`: Validates `histogram` and `counter_ratio` translation rules within `ScrapeState`, ensuring correct quantile calculation, handling of inconsistent histograms, and series isolation [tests/monitor/ut/client/push/test_push_distributions.py:44-60]().

Sources:
- `tests/monitor/ut/client/push/test_push_distributions.py`
- `tests/monitor/ut/client/push/test_push_translate.py`

---

# Page: Framework Integrations (verl, verl-omni, slime)

# Framework Integrations (verl, verl-omni, slime)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/conf.py](docs/conf.py)
- [docs/index.rst](docs/index.rst)
- [docs/monitor/api.md](docs/monitor/api.md)
- [docs/monitor/configuration.md](docs/monitor/configuration.md)
- [docs/monitor/getting_started.rst](docs/monitor/getting_started.rst)
- [docs/monitor/hardware/index.md](docs/monitor/hardware/index.md)
- [docs/monitor/instrumentation.rst](docs/monitor/instrumentation.rst)
- [docs/monitor/integrations/verl-omni.md](docs/monitor/integrations/verl-omni.md)
- [docs/monitor/integrations/verl.md](docs/monitor/integrations/verl.md)
- [docs/monitor/metric-name-catalog.md](docs/monitor/metric-name-catalog.md)
- [rl_insight/config/services/grafana/dashboards/slime/slime_training_with_sglang.json](rl_insight/config/services/grafana/dashboards/slime/slime_training_with_sglang.json)

</details>



This page details how reinforcement learning training frameworks (`verl`, `verl-omni`, and `slime`) integrate with the `rl_insight` telemetry and monitoring system. It covers framework wiring architectures, expected metric namespaces from the metric catalog, inference engine and TransferQueue integrations, and bundled Grafana dashboards leveraging Prometheus and TraceQL queries. [docs/monitor/integrations/verl.md:1-18](), [docs/monitor/integrations/verl-omni.md:1-8](), [rl_insight/config/services/grafana/dashboards/slime/slime_training_with_sglang.json:1-41]()

Sources: [docs/monitor/integrations/verl.md:1-18](), [docs/monitor/integrations/verl-omni.md:1-8](), [rl_insight/config/services/grafana/dashboards/slime/slime_training_with_sglang.json:1-41]()

---

## 1. Framework Wiring Architecture & Initialization

Training frameworks initialize monitoring through `rl_insight`'s public Python API (`insight.init()`) and record state intervals using `insight.trace_state()`, function durations using `insight.trace_op()`, or scalar metrics using `insight.metric_gauge()` and `insight.metric_count()`. The integration guides direct users to framework-specific setup scripts, while the underlying telemetry client handles batching, transport, and reporting to Prometheus and Tempo. [docs/monitor/integrations/verl.md:3-8](), [docs/monitor/integrations/verl-omni.md:3-8](), [docs/monitor/api.md:5-28]()

**Diagram 1 — Natural Language to Code Entity Space: Framework Telemetry Wiring**

```mermaid
flowchart TD
    VerlQuickStart["verl Quick Start guide"] --> VerlGuide["verl RL-Insight integration guide"]
    OmniQuickStart["verl-omni Quick Start guide"] --> OmniGuide["verl-omni RL-Insight integration guide"]
    VerlGuide --> InitAPI["insight.init() in docs/monitor/api.md"]
    OmniGuide --> InitAPI
    InitAPI --> StateAPI["insight.trace_state()"]
    InitAPI --> OpAPI["insight.trace_op()"]
    InitAPI --> MetricAPI["insight.metric_gauge()"]
    StateAPI --> TempoStorage["Tempo Trace Engine"]
    OpAPI --> TempoStorage
    MetricAPI --> PromStorage["Prometheus TSDB"]
```

Sources: [docs/monitor/integrations/verl.md:3-8](), [docs/monitor/integrations/verl-omni.md:3-8](), [docs/monitor/api.md:5-48]()

The generic API establishes how training steps, rollout generations, and reference model computations emit spans and metrics. Framework trainers call these hooks within their execution loops to populate logical timeline lanes (`state_lane_id`) and track synchronous or asynchronous operations. [docs/monitor/api.md:49-89]()

Sources: [docs/monitor/api.md:49-89]()

---

## 2. Expected Metric Names and Namespaces

Framework metric names follow strict naming conventions cataloged across the monitoring subsystem. Metrics are categorized into gauges, counters, histograms, statistics, and derived values. [docs/monitor/metric-name-catalog.md:5-12]()

| Metric Category | Exact Name / Pattern | Data Type | Description |
|---|---|---|---|
| Global Step Ruler | `rl_insight_monitor_training_global_step` | Gauge | Current global training step; aligns other metrics across workers [docs/monitor/metric-name-catalog.md:28]() |
| Step Timing | `rl_insight_monitor_timing_s_step` | Gauge | Total elapsed time for a complete training step (s) [docs/monitor/metric-name-catalog.md:34]() |
| Rollout Timing | `rl_insight_monitor_timing_s_gen` | Gauge | Total elapsed time for rollout generation phase (s) [docs/monitor/metric-name-catalog.md:35]() |
| Actor Update | `rl_insight_monitor_timing_s_update_actor` | Gauge | Actor parameter update phase duration (s) [docs/monitor/metric-name-catalog.md:39]() |
| Engine Latency | `vllm:e2e_request_latency_seconds` | Histogram | vLLM end-to-end request latency histogram [docs/monitor/metric-name-catalog.md:49-50]() |
| TransferQueue | `tq_controller_request_duration_seconds` | Histogram | TransferQueue controller request handling latency [docs/monitor/metric-name-catalog.md:55]() |

Sources: [docs/monitor/metric-name-catalog.md:5-56]()

---

## 3. Inference Engine and TransferQueue Integration

Reinforcement learning pipelines rely heavily on external inference engines (such as `vllm` and `sglang`) and asynchronous data-transfer modules (`TransferQueue`). RL-Insight instruments these components to expose operational health and throughput metrics. [rl_insight/config/services/grafana/dashboards/verl/verl_tainer_v1_with_vllm_engine.json:33-91](), [rl_insight/config/services/grafana/dashboards/verl/verl_tainer_v1_with_sglang_engine.json:37-53]()

### TransferQueue Metrics

Controllers manage data movement between rollout generation and training workers. Dashboards query metrics like `tq_controller_uptime_seconds` and `tq_controller_memory_rss_bytes`, filtered dynamically by Grafana project and experiment variables. [rl_insight/config/services/grafana/dashboards/verl/verl_tainer_v1_with_sglang_engine.json:37-53](), [rl_insight/config/services/grafana/dashboards/verl/verl_tainer_v1_with_sglang_engine.json:115-136]()

### Inference Engine Metrics

For vLLM and SGLang integrations, token throughput panels evaluate rate-based calculations over counters such as `vllm:request_prompt_tokens_sum` and `vllm:generation_tokens_total`, grouped by `model_name`, `engine`, `replica`, `project`, and `experiment_name`. [rl_insight/config/services/grafana/dashboards/verl/verl_tainer_v1_with_vllm_engine.json:33-91]()

Sources: [rl_insight/config/services/grafana/dashboards/verl/verl_tainer_v1_with_vllm_engine.json:33-91](), [rl_insight/config/services/grafana/dashboards/verl/verl_tainer_v1_with_sglang_engine.json:37-53]()

---

## 4. Bundled Dashboards and TraceQL Queries

Bundled dashboards provide out-of-the-box visualization for `verl`, `verl-omni`, and `slime` training runs. They issue specific Prometheus queries for hardware and engine counters, and TraceQL queries against Tempo for distributed timeline analysis. [rl_insight/config/services/grafana/dashboards/slime/slime_training_with_sglang.json:33-41]()

**Diagram 2 — Natural Language to Code Entity Space: TraceQL Query Evaluation in Dashboards**

```mermaid
flowchart TD
SchPanel["slime training timeline panel"] --> TraceQLQuery["TraceQL query string in slime_training_with_sglang.json"]
TraceQLQuery --> TempoService["span.resource.service.name = rl_insight_monitor"]
TempoService --> TraceSegment["span.monitor.trace_segment = state_interval"]
TraceSegment --> StateMatcher["span.state_name =~ ref_compute_log_prob|actor_update|train_batch"]
```

Sources: [rl_insight/config/services/grafana/dashboards/slime/slime_training_with_sglang.json:33-41]()

| Dashboard Preset | Configuration File | Key Evaluated Query / Panels |
|---|---|---|
| verl with vLLM | `verl_tainer_v1_with_vllm_engine.json` | Token throughput panels using `vllm:request_prompt_tokens_sum` [rl_insight/config/services/grafana/dashboards/verl/verl_tainer_v1_with_vllm_engine.json:33-91]() |
| verl with SGLang | `verl_tainer_v1_with_sglang_engine.json` | TransferQueue uptime and RSS memory consumption [rl_insight/config/services/grafana/dashboards/verl/verl_tainer_v1_with_sglang_engine.json:37-53]() |
| slime with SGLang | `slime_training_with_sglang.json` | TraceQL timeline extraction filtering state intervals (`train_batch`, `actor_update`) [rl_insight/config/services/grafana/dashboards/slime/slime_training_with_sglang.json:33-41]() |
| verl-omni with vLLM-Omni | `verl_omni_trainer_v1_with_vllm_omni_engine.json` | Multimodal transfer and queue monitoring queries [rl_insight/config/services/grafana/dashboards/verl-omni/verl_omni_trainer_v1_with_vllm_omni_engine.json:37-53]() |

Sources: [rl_insight/config/services/grafana/dashboards/slime/slime_training_with_sglang.json:33-41](), [rl_insight/config/services/grafana/dashboards/verl/verl_tainer_v1_with_vllm_engine.json:33-91](), [rl_insight/config/services/grafana/dashboards/verl/verl_tainer_v1_with_sglang_engine.json:37-53]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/__init__.py](tests/__init__.py)
- [tests/requirements.txt](tests/requirements.txt)
- [tests/special_sanity/__init__.py](tests/special_sanity/__init__.py)

</details>



The RL-Insight test suite ensures the reliability of the performance analysis pipeline and maintains high code quality standards through automated checks. The suite is divided into three primary categories: unit tests for individual modules, end-to-end (E2E) integration tests using real fixture data, and sanity checks for repository health and CI/CD compliance.

For details on specific test suites, see the child pages:
- [Parser, Visualizer, and Monitor Unit Tests](#6.1)
- [End-to-End Tests](#6.2)
- [Sanity and CI Checks](#6.3)

---

## Test Suite Structure

The testing infrastructure is built on `pytest`, utilizing a modular directory structure under `tests/` to separate functional tests from maintenance scripts.

| Category | Directory | Primary Tool | Description |
|:---|:---|:---|:---|
| **Parser & Visualizer Unit Tests** | `tests/recipe/parser/`, `tests/recipe/data/` | `pytest` | Validates individual components like `MstxClusterParser`, `TorchClusterParser`, `MemoryClusterParser`, and `DataChecker`. |
| **Monitor Unit Tests** | `tests/monitor/ut/` | `pytest` | Validates the online monitoring stack including `MetricRegistry`, `MonitorHubActor`, and `OpenTelemetryTraceCollector`. |
| **End-to-End Tests** | `tests/recipe/special_e2e/` | `pytest` | Validates the full `recipe.main` execution flow using static data fixtures (MSTX, Torch, NVTX, GMM, Memory). |
| **Sanity & CI** | `tests/special_sanity/` | Custom Scripts | Validates PR titles, descriptions, and license headers. |

### Component Mapping
The following diagram illustrates how the test entities relate to the core system components across both the offline Recipe and online Monitoring subsystems, bridging natural language intent to code entities.

**Test-to-System Mapping**
```mermaid
graph TD
    subgraph "TestSpace"
        T1["TestMstxClusterParser"]
        T2["TestMemoryClusterParser"]
        T3["test_metric_registry"]
        T4["test_apply_event"]
        T5["test_record_span"]
        T6["test_mstx_e2e"]
        T7["SanityScripts"]
    end

    subgraph "CodeEntitySpace"
        C1["MstxClusterParser"]
        C2["MemoryClusterParser"]
        C3["MetricRegistry"]
        C4["MonitorHubActor"]
        C5["OpenTelemetryTraceCollector"]
        C6["recipe.main.main"]
        C7["GitHubActions"]
    end

    T1 -.->|tests| C1
    T2 -.->|tests| C2
    T3 -.->|tests| C3
    T4 -.->|tests| C4
    T5 -.->|tests| C5
    T6 -.->|invokes| C6
    T7 -.->|validates| C7
```
Sources: [tests/__init__.py:1-13]()

---

## Parser, Visualizer, and Monitor Unit Tests

These tests focus on the data processing integrity of the `recipe.parser`, `recipe.visualizer`, and `recipe.data` modules, as well as the core components of the online monitoring stack. They utilize complex fixtures to simulate profiler outputs and verify system behavior.

*   **Recipe Unit Tests**: These tests, located in `tests/recipe/parser/` and `tests/recipe/data/`, validate that `MstxClusterParser`, `TorchClusterParser`, `NvtxClusterParser`, `MemoryClusterParser`, and `GmmParser` correctly interpret profiler outputs and extract event timings. They also cover the `DataChecker` and `ValidationRule` logic, and the static image generation of `RLTimelinePNGVisualizer`.
*   **Monitor Unit Tests**: The `tests/monitor/ut/` suite ensures the reliability of the online observability stack. This includes verifying `MetricRegistry`, `MonitorHubActor`, `OpenTelemetryTraceCollector`, and client communication. Public API functions and context managers are validated for telemetry state and tracing.
*   **Monitor Stress Testing**: The `tests/monitor/test_monitor_stress.py` script evaluates the system under high concurrency to measure latency and throughput ceilings. The findings from these tests are documented in `stress_test_report.md`.

For details, see [Parser, Visualizer, and Monitor Unit Tests](#6.1).

Sources: [tests/__init__.py:1-13]()

---

## End-to-End Tests

The `special_e2e` suite performs integration smoke tests by invoking the full pipeline. Unlike unit tests that use mocks, these tests point the `main()` function to real data fixtures.

*   **Recipe End-to-End Tests**: Located in `tests/recipe/special_e2e/`, these tests invoke the full `recipe.main.main` function, which initializes the `OfflineInsightPipeline`. They utilize real-world profiler and tensor dump directory structures for MSTX, Torch, NVTX, GMM, and Memory stored in `data/recipe/`. The suite verifies that the final output files, such as `rl_timeline.html`, `gmm_heatmap.png`, or `memory_timeline_*.html`, are successfully generated in the output directory.
*   **Monitor Smoke Test**: A basic smoke test in `tests/monitor/special_e2e/test_monitor_smoke.py` ensures the online stack can initialize and receive events in a real environment. This test involves installing and starting the `rl-insight` server services (Prometheus, Tempo, Grafana) and then verifying their readiness before running the smoke test.

For details, see [End-to-End Tests](#6.2).

Sources: [tests/__init__.py:1-13]()

---

## Sanity and CI Checks

Specialized scripts and workflows ensure project conventions and maintain repository health.

*   **Sanity Checks**: The `tests/special_sanity/` directory [tests/special_sanity/__init__.py:1-13]() contains scripts like `check_pr_title.py` which validates Pull Request titles against a regex for allowed modules and types (e.g., `feat`, `fix`), `check_pr_description.py` which ensures that the PR body has been updated from the default template, and `check_license.py` for license header validation.
*   **Documentation Checks**: `tests/doc/test_docs_urls.py` ensures that all documentation links remain valid.
*   **Pre-commit Hooks**: The project uses `ruff` for linting/formatting, `mypy` for type checking, and `check-license` as part of its pre-commit hook set. These hooks help maintain code quality before commits are made.

For details, see [Sanity and CI Checks](#6.3).

Sources: [tests/__init__.py:1-13](), [tests/special_sanity/__init__.py:1-13]()

---

## Execution Flow

The test execution logic bridges developer intent to execution registries across subsystems.

**Execution Logic Mapping**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL["RunMonitorTests"]
    end

    subgraph "CodeEntitySpace"
        CE1["pytest"]
        CE2["rl_insight.api"]
        CE3["MonitorRayClient"]
        CE4["MonitorHubActor"]
        CE5["MetricRegistry"]
    end

    NL --> CE1
    CE1 --> CE2
    CE2 --> CE3
    CE3 --> CE4
    CE4 --> CE5
```
Sources: [tests/__init__.py:1-13]()

---

## Running Tests

To run the full suite locally, ensure the project is installed in editable mode and test dependencies from `tests/requirements.txt` are satisfied [tests/requirements.txt:1-3]().

```bash
# Install dependencies
pip install -e ".[recipe,test]"

# Run recipe parser unit tests
pytest -s -x tests/recipe/parser

# Run recipe data checker unit tests
pytest -s -x tests/recipe/data

# Run recipe e2e tests
pytest -s -x tests/recipe/special_e2e

# Run monitor unit tests
pytest -s -x tests/monitor/ut

# Run monitor smoke test (requires server installation and start)
# rl-insight server install
# rl-insight server start --detach
pytest -s -v tests/monitor/special_e2e/test_monitor_smoke.py

# Run monitor stress test
python tests/monitor/test_monitor_stress.py
```
Sources: [tests/requirements.txt:1-3](), [tests/__init__.py:1-13](), [tests/special_sanity/__init__.py:1-13]()

---

# Page: Parser, Visualizer, and Monitor Unit Tests

# Parser, Visualizer, and Monitor Unit Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/monitor/stress_heatmap.png](assets/monitor/stress_heatmap.png)
- [docs/monitor/custom_dashboards.md](docs/monitor/custom_dashboards.md)
- [docs/monitor/stress_test_report.md](docs/monitor/stress_test_report.md)
- [recipe/dashboards/sglang/sglang_request_length.json](recipe/dashboards/sglang/sglang_request_length.json)
- [rl_insight/api.py](rl_insight/api.py)
- [rl_insight/server/runtime.py](rl_insight/server/runtime.py)
- [tests/monitor/special_e2e/fixtures/dashboards/uni_agent_router.json](tests/monitor/special_e2e/fixtures/dashboards/uni_agent_router.json)
- [tests/monitor/special_e2e/test_external_dashboard.py](tests/monitor/special_e2e/test_external_dashboard.py)
- [tests/monitor/test_monitor_stress.py](tests/monitor/test_monitor_stress.py)
- [tests/monitor/ut/test_api.py](tests/monitor/ut/test_api.py)
- [tests/monitor/ut/test_grafana_dashboards.py](tests/monitor/ut/test_grafana_dashboards.py)
- [tests/monitor/ut/test_server_platform.py](tests/monitor/ut/test_server_platform.py)
- [tests/monitor/ut/test_server_runtime.py](tests/monitor/ut/test_server_runtime.py)

</details>



This page documents the unit and integration testing infrastructure for the RL-Insight parser and visualizer subsystems, as well as the online monitoring stack. These tests ensure the reliability of data ingestion pipelines, the accuracy of trace event processing across various profiler formats, and the robustness of monitoring APIs, server runtimes, collector components, and client push/ray backends.

Sources: [tests/monitor/ut/test_api.py:15]()

## Overview of Test Modules

The testing suite is organized into specific modules targeting different layers of the recipe analysis and online monitoring systems:

1.  **`tests/recipe/parser/test_cluster_analysis.py`**: Tests the MSTX (Ascend NPU) parser implementation, base parser registry, visualizer registry, and high-level integration.
2.  **`tests/recipe/parser/test_torch_parser.py`**: Unit tests for `TorchClusterParser`, handling PyTorch trace formats and distributed execution information.
3.  **`tests/recipe/parser/test_nvtx_parser.py`**: Validates `NvtxClusterParser` for NVIDIA GPU profiles, including JSONL line parsing and string ID resolution.
4.  **`tests/recipe/parser/test_memory_parser.py`**: Validates `MemoryClusterParser` for Ascend NPU memory analysis, covering streaming JSON parsing and call-stack indexing.
5.  **`tests/recipe/parser/test_png_visualizer.py`**: Tests `RLTimelinePNGVisualizer` static figure assembly and data preprocessing.
6.  **`tests/recipe/parser/test_gmm_parser.py`**: Tests cross-platform path parsing for GMM expert load data.
7.  **`tests/recipe/data/test_data_checker.py`**: Validates `DataChecker` and `ValidationRule` implementations for pre-flight input checks.
8.  **`tests/recipe/data/test_paths.py`**: Tests path manipulation utilities within the recipe module.
9.  **Monitor Unit Tests (`tests/monitor/ut/`)**: Covers server commands (`test_server_commands.py`), runtimes, HTTP APIs (`tests/monitor/ut/test_server_http_api.py`), core API helpers (`tests/monitor/ut/test_api.py`), client collectors, push sinks (`tests/monitor/ut/client/push/`), Prometheus utils (`tests/monitor/ut/utils/test_prometheus_utils.py`), config loaders (`tests/monitor/ut/utils/test_monitor_config_loader.py`) [tests/monitor/ut/utils/test_monitor_config_loader.py:15-163](), OpenTelemetry utils (`tests/monitor/ut/utils/test_opentelemetry_utils.py`), Grafana dashboard staging (`tests/monitor/ut/test_grafana_dashboards.py`) [tests/monitor/ut/test_grafana_dashboards.py:15-108](), and platform lifecycles (`tests/monitor/ut/test_server_platform.py`) [tests/monitor/ut/test_server_platform.py:15-167]().

Sources: [tests/monitor/ut/test_api.py:15](), [tests/monitor/ut/test_server_platform.py:15-167](), [tests/monitor/ut/utils/test_prometheus_utils.py:15](), [tests/monitor/ut/test_grafana_dashboards.py:15-108](), [tests/monitor/ut/utils/test_monitor_config_loader.py:15-163]()

## Test Fixtures and Mocking

The test suite uses `pytest` fixtures to build isolated temporary directory structures simulating real profiler file layouts.

### Mock MSTX and Memory Structures
*   **`mock_mstx_profiler_structure`**: Builds an Ascend NPU profiler directory tree containing `profiler_info_0.json`, `profiler_metadata.json`, and `ASCEND_PROFILER_OUTPUT/trace_view.json` [tests/recipe/parser/test_cluster_analysis.py:63-121]().
*   **`_create_ascend_profile_dir`**: Extends the MSTX structure with `operator_memory.csv` containing memory events (e.g., `aten::empty`, `aten::matmul`) matched against Python call stacks in `trace_view.json` [tests/recipe/parser/test_memory_parser.py:54-74]().

### Deterministic Execution via Mocking
To prevent CI overhead, `ProcessPoolExecutor` is patched in cluster analysis tests [tests/recipe/parser/test_cluster_analysis.py:265-270]() to force serial execution while maintaining code path coverage.

Sources: [tests/recipe/parser/test_cluster_analysis.py:63-121](), [tests/recipe/parser/test_memory_parser.py:54-74](), [tests/recipe/parser/test_cluster_analysis.py:265-270]()

## Parser and Visualizer Registry Tests

The system uses registry patterns to decouple pipelines from concrete backends.

| Test Class | Target Registry | Logic Verified |
| :--- | :--- | :--- |
| `TestParserRegistry` | `CLUSTER_PARSER_REGISTRY` | Verifies `@register_cluster_parser` and `get_cluster_parser_cls` [tests/recipe/parser/test_cluster_analysis.py:188-212](). |
| `TestVisualizerRegistry` | `CLUSTER_VISUALIZER_REGISTRY` | Ensures visualizer classes are registered and retrievable [tests/recipe/parser/test_cluster_analysis.py:230-248](). |
| `TestMemoryParserRegistry` | `CLUSTER_PARSER_REGISTRY` | Confirms `MemoryClusterParser` registers under `"memory"` [tests/recipe/parser/test_memory_parser.py:217-225](). |

Sources: [tests/recipe/parser/test_cluster_analysis.py:188-248](), [tests/recipe/parser/test_memory_parser.py:217-225]()

## Parser Implementation Tests

### MstxClusterParser Validation
`TestMstxClusterParser` validates NPU rank ID extraction from `profiler_info_0.json` and parses "Overlap Analysis" processes from `trace_view.json` with microsecond-to-millisecond conversion [tests/recipe/parser/test_cluster_analysis.py:322-330]().

### MemoryClusterParser Validation
`TestMemoryClusterParser` validates memory event enrichment [tests/recipe/parser/test_memory_parser.py:232-261]():
*   **`TestBuildCallStackIndex`**: Verifies streaming extraction of `cpu_op` call stacks using `ijson`.
*   **`TestMatchCallStack`**: Verifies `bisect_right` binary search matching where memory allocation timestamp `T_alloc` matches the nearest operator start `T_op` (`T_op <= T_alloc`).
*   **Fields**: Confirms extraction of `total_allocated_mb`, `size_kb`, and `call_stack_top`.

### NvtxClusterParser Validation
`TestNvtxClusterParser` checks string ID maps, `RANK` extraction from `META_DATA_CAPTURE`, and `eventType=60` NVTX event resolution [tests/recipe/parser/test_nvtx_parser.py:24-100]().

### GMM Parser Validation
`GmmParser` tests verify cross-platform path parsing (Windows vs. POSIX) and training step extraction via `_training_step_from_path` [tests/recipe/parser/test_gmm_parser.py:15-36]().

Sources: [tests/recipe/parser/test_cluster_analysis.py:322-330](), [tests/recipe/parser/test_memory_parser.py:232-261](), [tests/recipe/parser/test_nvtx_parser.py:24-100](), [tests/recipe/parser/test_gmm_parser.py:15-36]()

## Visualizer Implementation Tests

### RLTimelinePNGVisualizer Validation
`TestRLTimelinePNGVisualizer` validates static image generation [tests/recipe/parser/test_png_visualizer.py:61-170]():
*   **Preprocessing**: Tests `load_and_preprocess` time normalization and filtering.
*   **Sampling**: Tests `merge_short_events` and `downsample_if_needed`.
*   **Assembly**: Verifies Plotly/Kaleido static figure output generation.

Sources: [tests/recipe/parser/test_png_visualizer.py:61-170]()

## Data Validation Layer Tests

`DataChecker` validates input structures before pipeline execution [tests/recipe/data/test_data_checker.py:29-148]():
*   **`SUMMARY_EVENT`**: Requires DataFrame input with columns like `rank_id` and `domain` [tests/recipe/data/test_data_checker.py:76-95]().
*   **`VERL_LOG`**: Validates presence of metric keywords [tests/recipe/data/test_data_checker.py:114-130]().
*   **`ASCEND_MEMORY`**: Checks path existence and required Ascend profiler outputs [tests/recipe/data/test_data_checker.py:132-148]().

Sources: [tests/recipe/data/test_data_checker.py:29-148]()

## Monitor Unit Tests

The online monitoring stack is comprehensively covered by unit tests in `tests/monitor/ut/`:
*   **`test_api.py`**: Tests `api.init()`, `api.finish()`, metric helpers (`api.metric_count`, `api.metric_gauge`, `api.metric_histogram`, `api.metric_log`), `api.trace_state` lane management, and `api.trace_op` using a `RecordingClient` test double [tests/monitor/ut/test_api.py:30-162](). The `RecordingClient` captures all submitted events for assertion [tests/monitor/ut/test_api.py:30-39]().
*   **`test_server_commands.py`**: Validates server CLI commands like `rl-insight server targets add`, target file parsing, `PrometheusTargetStore` registration, and target reloading [tests/monitor/ut/test_server_commands.py:32-133]().
*   **`test_server_runtime.py`**: Tests local runtime rendering, specifically `runtime_module._render_prometheus_config` migration of static configurations into persistent `prometheus-targets.yml` file_sd stores [tests/monitor/ut/test_server_runtime.py:46-210]().
*   **`test_server_http_api.py`**: Validates FastAPI endpoints such as `/api/v1/prometheus/targets`, confirming targets are persisted via `PrometheusTargetStore` without requiring full Prometheus reloads [tests/monitor/ut/test_server_http_api.py:28-60]().
*   **`test_server_platform.py`**: Tests cross-platform release archive URL construction, zip/tar safety path checks (`ServiceInstaller._extract_archive` parent path rejection), and child process lifecycle management [tests/monitor/ut/test_server_platform.py:40-167]().
*   **`test_agent_loop.py`**: Validates framework-independent agent loop utilities, lane formatting (`agent_loop_lane_id`), session metadata publishing, and session tracing.
*   **`test_prometheus_utils.py`**: Validates `MetricRegistry` counter, gauge, and histogram metrics [tests/monitor/ut/utils/test_prometheus_utils.py:52-72](), legacy scraper name escaping [tests/monitor/ut/utils/test_prometheus_utils.py:81-111](), and `PrometheusTargetStore` concurrent cross-process file_sd writes and HTTP reloads [tests/monitor/ut/utils/test_prometheus_utils.py:113-196]().
*   **`test_grafana_dashboards.py`**: Validates Grafana dashboard staging (`runtime_module._stage_grafana_dashboards`), handling built-in and extra dashboard directories, checking JSON collisions, and refreshing extra dashboards [tests/monitor/ut/test_grafana_dashboards.py:34-108]().
*   **`test_monitor_config_loader.py`**: Tests `load_monitor_config` layering (defaults, external YAML via `RL_INSIGHT_CONFIG`, explicit `init()` arguments, and `RL_INSIGHT_SERVER_URL`/`RL_INSIGHT_SERVER_BACKEND` env vars) and `load_server_config_file` [tests/monitor/ut/utils/test_monitor_config_loader.py:32-163]().
*   **`test_opentelemetry_utils.py`**: Validates `OpenTelemetryTraceCollector` integration with `InMemorySpanExporter` and resource service naming [tests/monitor/ut/utils/test_opentelemetry_utils.py:29-64]().
*   **`test_ray_monitor_hub.py`**: Tests `MonitorHubActor` event dispatching (`_handle_counter`, `_handle_gauge`, `_handle_histogram`, `_handle_trace`) [tests/monitor/ut/collector/test_ray_monitor_hub.py:83-136](), metrics server initialization, and Prometheus scrape target registration [tests/monitor/ut/collector/test_ray_monitor_hub.py:49-82]().
*   **`test_base.py` (`client`)**: Tests `create_monitor_client` dynamic factory dispatch via `MONITOR_CLIENT_REGISTRY` and missing backend validation [tests/monitor/ut/client/test_base.py:32-62]().
*   **`tests/monitor/ut/client/push/`**: Validates `PushMonitorClient`, stream routing, sink building, and built-in logging sinks (`LoggingSink`, `_MetricsOnlySink`, metric name normalization) [tests/monitor/ut/client/push/test_push_sinks.py:45-104]().

Sources: [tests/monitor/ut/test_api.py:30-197](), [tests/monitor/ut/test_server_commands.py:32-133](), [tests/monitor/ut/test_server_runtime.py:46-165](), [tests/monitor/ut/test_server_http_api.py:28-60](), [tests/monitor/ut/test_server_platform.py:40-167](), [tests/monitor/ut/utils/test_prometheus_utils.py:31-196](), [tests/monitor/ut/utils/test_opentelemetry_utils.py:29-64](), [tests/monitor/ut/collector/test_ray_monitor_hub.py:49-164](), [tests/monitor/ut/client/test_base.py:32-62](), [tests/monitor/ut/test_grafana_dashboards.py:34-108](), [tests/monitor/ut/utils/test_monitor_config_loader.py:32-163]()

## Stress and Concurrency Testing

`tests/monitor/test_monitor_stress.py` validates the online monitoring stack under heavy concurrency.

### Matrix Testing and Checkpoints
*   **Matrix**: Tests combinations of `PROCESS_LEVELS` (1, 2, 4) and `THREAD_LEVELS` (10, 20) in its base configuration [tests/monitor/test_monitor_stress.py:56-58](), scaling up to 64 processes and 640 threads in extended test runs [docs/monitor/stress_test_report.md:49-52]().
*   **Resuming**: Results are checkpointed to disk after each combination to allow safe resume-after-interruption [tests/monitor/test_monitor_stress.py:15-16](), using `_load_checkpoint` and `_save_checkpoint` functions [tests/monitor/test_monitor_stress.py:84-95]().

### Key Findings (`stress_test_report.md`)
*   **Data Integrity**: Across 2 million events and 100 process-thread configurations, the system delivered **zero data loss and zero errors** [docs/monitor/stress_test_report.md:10-13, 94-103]().
*   **Throughput Scaling**: Throughput scales linearly with process count, reaching ~135,000 events/sec at 64p × 10t [docs/monitor/stress_test_report.md:16-23, 70]().
*   **Latency Behavior**: Latency is driven by thread count due to Ray actor mailbox queuing depth [docs/monitor/stress_test_report.md:16-19, 84]().
*   **Grafana Bottleneck**: Grafana frontend browser rendering becomes a bottleneck when rendering numerous time-series buckets simultaneously, far below the ingestion capacity of the `MonitorHubActor` [docs/monitor/stress_test_report.md:127-135]().
*   **Heatmaps**: Visualizations in `assets/monitor/stress_heatmap.png` clearly show throughput scaling vertically with process count and latency scaling horizontally with thread count [docs/monitor/stress_test_report.md:87-91]().

Sources: [tests/monitor/test_monitor_stress.py:1-95](), [docs/monitor/stress_test_report.md:1-135](), [assets/monitor/stress_heatmap.png:1-30]()

## Data Flow Diagram: Memory Parser Validation

### Memory Parser Call-Stack Matching Flow
```mermaid
graph TD
    subgraph "Test_Fixture_Input"
        CSV["operator_memory.csv"] -- "Alloc: aten::empty @ 1000.1ms" --> P["_parse_operator_memory"]
        JSON["trace_view.json"] -- "Event: aten::empty @ 1000.0ms" --> B["_build_call_stack_index"]
    end

    subgraph "MemoryClusterParser_Logic"
        B -- "ijson streaming" --> INDEX["Call Stack Index"]
        P -- "Iterate Rows" --> MATCH["_match_call_stack"]
        INDEX -- "bisect_right" --> MATCH
        MATCH -- "Enrich" --> ROW["MemoryEventRow"]
    end

    subgraph "Verification"
        ROW -- "Assert" --> VAL["call_stack_top == 'fsdp2.py(112): train_batch'"]
    end
```
Sources: [tests/recipe/parser/test_memory_parser.py:54-209]()

## Monitoring Architecture: API to Hub Dispatch

### Monitoring API and Hub Interaction
```mermaid
graph LR
    subgraph "Natural_Language_Training_Process"
        API["api.py: metric_count()"]
        STATE["api.py: _MonitorState"]
    end

    subgraph "Code_Entity_Client_Layer"
        CLI["MonitorRayClient"]
        ACTOR_PROXY["MonitorHubActor (Ray Handle)"]
    end

    subgraph "Code_Entity_Collector_Hub"
        HUB["ray_monitor_hub.py: MonitorHubActor"]
        REG["MetricRegistry"]
        PROM["Prometheus HTTP Server"]
    end

    API --> STATE
    STATE -- "client.apply_event()" --> CLI
    CLI -- "actor.apply_event.remote()" --> ACTOR_PROXY
    ACTOR_PROXY -- "Ray RPC" --> HUB
    HUB -- "_handle_counter()" --> REG
    REG -- "collect()" --> PROM
```
Sources: [rl_insight/api.py:24-160](), [rl_insight/client/ray_monitor_client.py:112-131](), [tests/monitor/ut/test_api.py:59-108](), [rl_insight/collector/ray_monitor_hub.py:29-46]()

## Server Runtime Target Management Flow

### Server Runtime Prometheus Target Flow
```mermaid
graph TD
    subgraph "Natural_Language_Target_Registration"
        REQ["rl-insight server targets add"]
        STORE["PrometheusTargetStore"]
    end

    subgraph "Code_Entity_Runtime_Renderer"
        RENDER["runtime.py: _render_prometheus_config"]
        CONST["constants.py: prometheus_targets_file_from_config"]
        TARGETS_FILE["prometheus-targets.yml (file_sd)"]
    end

    REQ --> STORE
    STORE -- "persist targets" --> TARGETS_FILE
    RENDER -- "select data path" --> CONST
    CONST -- "resolve targets path" --> TARGETS_FILE
    RENDER -- "inject file_sd_configs" --> PROD_CONF["rendered prometheus.yml"]
```
Sources: [rl_insight/utils/constants.py:94-105](), [tests/monitor/ut/test_server_runtime.py:44-92](), [tests/monitor/ut/test_server_http_api.py:28-60]()

---

# Page: End-to-End Tests

# End-to-End Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/monitor_smoke_test.yml](.github/workflows/monitor_smoke_test.yml)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/entrypoint.py](docker/entrypoint.py)
- [docker/healthcheck.py](docker/healthcheck.py)
- [docs/monitor/custom_dashboards.md](docs/monitor/custom_dashboards.md)
- [recipe/dashboards/sglang/sglang_request_length.json](recipe/dashboards/sglang/sglang_request_length.json)
- [tests/monitor/special_e2e/docker_smoke_test.sh](tests/monitor/special_e2e/docker_smoke_test.sh)
- [tests/monitor/special_e2e/fixtures/dashboards/uni_agent_router.json](tests/monitor/special_e2e/fixtures/dashboards/uni_agent_router.json)
- [tests/monitor/special_e2e/test_external_dashboard.py](tests/monitor/special_e2e/test_external_dashboard.py)
- [tests/monitor/special_e2e/test_monitor_smoke.py](tests/monitor/special_e2e/test_monitor_smoke.py)
- [tests/monitor/ut/test_grafana_dashboards.py](tests/monitor/ut/test_grafana_dashboards.py)
- [tests/monitor/ut/test_inference_trace_dashboard.py](tests/monitor/ut/test_inference_trace_dashboard.py)

</details>



The end-to-end (E2E) test suite in RL-Insight validates complete system integration across both operational modes: the offline Recipe analysis pipeline and the live online monitoring stack [tests/monitor/special_e2e/test_monitor_smoke.py:15-42](). These tests execute against real fixture data and managed telemetry services to ensure that profiling parsers, visualizers, metrics collectors, and container runtimes function reliably.

---

### Purpose and Scope

The end-to-end tests are structured into two distinct domains:
1. **Recipe E2E Tests (`tests/recipe/special_e2e/`)**: Invoke `recipe.main` against minimized fixtures in `data/recipe/` for MSTX, Torch, NVTX, GMM, and Memory formats, asserting correct parsing and artifact output (HTML, PNG, sidecars).
2. **Monitor Special E2E & Container Tests (`tests/monitor/special_e2e/`)**: Execute tests against live Prometheus, Tempo, and Grafana instances managed by the CLI or CI workflows, validating metrics ingestion, trace state querying, external dashboard provisioning, and container lifecycle scripts [tests/monitor/special_e2e/test_monitor_smoke.py:97-124](), [.github/workflows/monitor_smoke_test.yml:111-141](), [tests/monitor/special_e2e/docker_smoke_test.sh:1-53]().

Sources: [tests/monitor/special_e2e/test_monitor_smoke.py:15-124](), [.github/workflows/monitor_smoke_test.yml:111-141](), [tests/monitor/special_e2e/docker_smoke_test.sh:1-53]()

---

### Recipe End-to-End Pipeline Tests

The offline E2E test suite exercises the complete pipeline without mocking internal parsing logic. By invoking the entry point with Hydra-style arguments, tests verify validation, parsing, and visualization generation.

#### Test Execution Flow and Fixtures
* **Memory E2E Test**: Implemented in `tests/recipe/special_e2e/test_memory_e2e.py`, it targets Ascend NPU memory analysis, ingestion of `operator_memory.csv` and `trace_view.json`, and outputs `memory_timeline_*.html` and `detail_data_*.js`.
* **Other Formats**: MSTX, Torch, NVTX, and GMM tests validate equivalent workflows for Ascend NPU traces, PyTorch JSON profiler outputs, NVIDIA worker logs, and MoE expert load tensors.

Title: "Recipe E2E Natural Language to Code Entity Space Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["MemoryProfileDirectory"]
        B["GMMPtTensors"]
        C["RankID"]
        D["RoleName"]
    end

    subgraph "CodeEntitySpace"
        A --> E["MemoryClusterParser.parse_analysis_data"]
        B --> F["GmmParser._load_group_list"]
        C --> G["profiler_info_*.json"]
        D --> H["profiler_metadata.json"]
    end

    E --> I["OfflineInsightPipeline.run"]
    F --> I
    G --> I
    H --> I
```
Sources: [tests/monitor/special_e2e/test_monitor_smoke.py:15-42]()

| Step | Entity | Action |
| :--- | :--- | :--- |
| 1 | `pytest` | Triggers tests in `tests/recipe/special_e2e/` [.github/workflows/monitor_smoke_test.yml:111-113]() |
| 2 | `monkeypatch` | Sets `sys.argv` with `input.path`, `output.path`, and parser/visualizer types |
| 3 | `recipe.main` | Entry point called to start the analysis pipeline |
| 4 | `Visualizer` | Writes output artifacts to `tmp_path` |

Sources: [.github/workflows/monitor_smoke_test.yml:111-113]()

---

### Monitor Smoke Tests and External Dashboards

The online monitoring E2E tests (`tests/monitor/special_e2e/test_monitor_smoke.py` and `test_external_dashboard.py`) validate the full telemetry and visualization cycle against a running Prometheus/Tempo/Grafana stack [tests/monitor/special_e2e/test_monitor_smoke.py:97-124](), [tests/monitor/special_e2e/test_external_dashboard.py:59-71]().

#### Telemetry Data Path Validation
`test_monitor_smoke.py` establishes a Ray namespace and connects the reporting client via `insight.init()` [tests/monitor/special_e2e/test_monitor_smoke.py:112-123](). It emits test counters, gauges, histograms, and state traces, then asserts that:
1. Prometheus successfully scrapes and indexes counters and gauges with expected dimensions [tests/monitor/special_e2e/test_monitor_smoke.py:181-192]().
2. Tempo records OpenTelemetry trace states and spans.

#### External Dashboard Provisioning
`test_external_dashboard.py` verifies Grafana's capability to provision custom dashboards via `--extra-dashboard-dir` [docs/monitor/custom_dashboards.md:7-11]().
* **Loading Check**: Asserts that `uni_agent_router.json` [tests/monitor/special_e2e/fixtures/dashboards/uni_agent_router.json:1-42]() loaded into Grafana's runtime storage appears via `/api/dashboards/uid/uni-agent-router-smoke` [tests/monitor/special_e2e/test_external_dashboard.py:59-64]().
* **Removal Check**: Asserts that removing the source file and restarting the server successfully purges the dashboard from Grafana search results [tests/monitor/special_e2e/test_external_dashboard.py:78-86]().

Title: "Monitor E2E Test to Code Entity Space Mapping"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NS1["TestSmokeClient"] --> CS1["test_monitor_smoke.py"]
    end

    subgraph "CodeEntitySpace"
        CS1 --> API["rl_insight.api.init"]
        API --> HUB["MonitorHubActor"]
        HUB --> PROM["PrometheusTargetStore"]
        HUB --> TEMPO["OpenTelemetryTraceCollector"]
    end
```
Sources: [tests/monitor/special_e2e/test_monitor_smoke.py:97-192](), [tests/monitor/special_e2e/test_external_dashboard.py:59-86](), [docs/monitor/custom_dashboards.md:7-11](), [tests/monitor/special_e2e/fixtures/dashboards/uni_agent_router.json:1-42]()

---

### Containerized Deployment Smoke Tests

Container lifecycle and health checks are validated via `tests/monitor/special_e2e/docker_smoke_test.sh`, `docker/healthcheck.py`, and `docker/entrypoint.py` [tests/monitor/special_e2e/docker_smoke_test.sh:1-53](), [docker/healthcheck.py:1-68](), [docker/entrypoint.py:1-16]().

#### Healthcheck and Entrypoint Mechanics
* **`docker/healthcheck.py`**: Programmatically verifies HTTP readiness across the four primary service ports without requiring external tools like `curl` [docker/healthcheck.py:46-51]():
    * Port `18080` (`/healthz`) [docker/healthcheck.py:47]()
    * Port `9090` (`/-/ready`) [docker/healthcheck.py:48]()
    * Port `3200` (`/ready`) [docker/healthcheck.py:49]()
    * Port `3000` (`/api/health`) [docker/healthcheck.py:50]()
* **`docker/entrypoint.py`**: Manages container signal translation (`SIGTERM`, `SIGINT`) to the foreground CLI and unlinks stale runtime state files before starting services [docker/entrypoint.py:9-15]().
* **`docker_smoke_test.sh`**: Drives container instantiation, wait-for-healthy polling, graceful stop verification, container restart recovery, and fault-injection testing (killing Prometheus triggers container stack shutdown) [tests/monitor/special_e2e/docker_smoke_test.sh:22-53]().

Title: "Docker Smoke Test Sequence"
```mermaid
sequenceDiagram
    participant S as "docker_smoke_test.sh"
    participant D as "DockerEngine"
    participant H as "docker/healthcheck.py"
    participant C as "docker/entrypoint.py"

    S->>D: "docker run -d --name $NAME --stop-timeout 45 $IMAGE"
    D->>C: "exec /usr/bin/tini -- python /opt/rl-insight/docker/entrypoint.py server start --attach-logs"
    C->>C: "unlink stale state file (rl-insight-services.json)"
    C->>C: "rl_insight.cli.main() starts server"
    loop Health Polling (wait_healthy)
        S->>D: "docker inspect --format '{{.State.Health.Status}}' $NAME"
        D->>H: "python /opt/rl-insight/docker/healthcheck.py"
        H-->>D: "Exit 0 if healthy, 1 otherwise"
        D-->>S: "Container health status"
    end
    S->>D: "docker stop --timeout 45 $NAME"
    D->>C: "SIGTERM to entrypoint.py"
    C->>C: "rl_insight.cli.main() handles SIGTERM, stops services"
    D-->>S: "Container exit code (expected 0)"
    S->>D: "docker start $NAME"
    D->>C: "exec /usr/bin/tini -- python /opt/rl-insight/docker/entrypoint.py server start --attach-logs"
    loop Health Polling (wait_healthy)
        S->>D: "docker inspect --format '{{.State.Health.Status}}' $NAME"
        D->>H: "python /opt/rl-insight/docker/healthcheck.py"
        H-->>D: "Exit 0 if healthy, 1 otherwise"
        D-->>S: "Container health status"
    end
    S->>D: "docker exec $NAME python -c '... os.kill(prometheus_pid, signal.SIGKILL)'"
    D->>C: "Prometheus process killed"
    C->>C: "rl_insight.cli.main() detects child process exit, exits itself"
    D-->>S: "Container exit code (expected non-zero)"
```
Sources: [tests/monitor/special_e2e/docker_smoke_test.sh:22-53](), [docker/healthcheck.py:46-51](), [docker/entrypoint.py:9-15]()

---

### CI/CD Orchestration and Health Polling

The monitor smoke test workflow (`.github/workflows/monitor_smoke_test.yml`) orchestrates service installation, polling loops, test execution, and cleanup [.github/workflows/monitor_smoke_test.yml:28-149]().

Title: "CI Monitor Workflow Execution"
```mermaid
graph TD
    A["Install Python dependencies"] --> B["Verify CLI entry point"]
    B --> C["Install server services (Prometheus, Tempo, Grafana)"]
    C --> D["Start server stack (--detach)"]
    D --> E["Wait for services to be ready (curl health checks)"]
    E --> F["Run monitor smoke test (pytest tests/monitor/special_e2e/test_monitor_smoke.py)"]
    F --> G["Run monitor stress test (python tests/monitor/test_monitor_stress.py)"]
    G --> H["Verify external dashboard is loaded (rl-insight server start --extra-dashboard-dir, pytest test_external_dashboard.py)"]
    H --> I["Verify removed external dashboard is deleted (rm dashboard, rl-insight server start, pytest test_external_dashboard.py)"]
    I --> J["Stop server stack (rl-insight server stop, ray stop, rm ~/.rl-insight/services)"]
```

#### Orchestration Steps
1. **Binary Installation**: Runs `rl-insight server install` to provision Prometheus, Tempo, and Grafana under `~/.rl-insight/services` [.github/workflows/monitor_smoke_test.yml:53-59]().
2. **Daemon Startup**: Launches the server stack in detached mode [.github/workflows/monitor_smoke_test.yml:60-64]().
3. **Polling Loop**: Executes sequential `curl` health checks against hub (`18080`), Prometheus (`9090`), Tempo (`3200`), and Grafana (`3000`) with retry budgets [.github/workflows/monitor_smoke_test.yml:65-110]().
4. **Test Execution**: Runs `test_monitor_smoke.py`, `test_monitor_stress.py`, and dashboard provisioning tests [.github/workflows/monitor_smoke_test.yml:111-141]().
5. **Guaranteed Cleanup**: Uses `if: always()` to ensure server processes and Ray runtimes are terminated [.github/workflows/monitor_smoke_test.yml:142-149]().

Sources: [.github/workflows/monitor_smoke_test.yml:28-149]()

---

# Page: Sanity and CI Checks

# Sanity and CI Checks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check_doc_url.yml](.github/workflows/check_doc_url.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [rl_insight/server/catalog.py](rl_insight/server/catalog.py)
- [tests/doc/test_docs_urls.py](tests/doc/test_docs_urls.py)
- [tests/special_sanity/check_license.py](tests/special_sanity/check_license.py)
- [tests/special_sanity/check_links.py](tests/special_sanity/check_links.py)
- [tests/special_sanity/check_pr_description.py](tests/special_sanity/check_pr_description.py)

</details>



RL-Insight maintains an automated testing and sanity check suite to ensure code quality, consistency, and compliance with project standards. These checks are integrated into the developer workflow via local pre-commit hooks and GitHub Actions workflows.

---

## Overview and Scope

The sanity and continuous integration (CI) subsystem verifies metadata, licensing, link integrity, type safety, and syntax correctness across the repository. It comprises three main components:
1. **Special Sanity Checks (`tests/special_sanity/`)**: Scripts like `check_pr_title.py`, `check_pr_description.py`, `check_license.py`, and `check_links.py` that enforce governance, PR naming conventions, and copyright compliance [tests/special_sanity/check_pr_description.py:37-60](), [tests/special_sanity/check_license.py:35-50](), [tests/special_sanity/check_links.py:166-191]().
2. **Documentation Link and URL Verification (`tests/doc/test_docs_urls.py`, `tests/special_sanity/check_links.py`)**: Automated liveness and link policy checks for documentation files [tests/doc/test_docs_urls.py:98-116](), [tests/special_sanity/check_links.py:58-76]().
3. **Pre-commit Hook Pipeline (`.pre-commit-config.yaml`)**: Local hooks running `ruff`, `ruff-format`, `mypy`, license checks, and bytecode compilation [.pre-commit-config.yaml:1-30]().

Sources: `tests/special_sanity/check_pr_description.py`, `tests/special_sanity/check_license.py`, `tests/special_sanity/check_links.py`, `tests/doc/test_docs_urls.py`, `.pre-commit-config.yaml`

---

## Special Sanity Checks (`tests/special_sanity/`)

The project utilizes specialized scripts located in `tests/special_sanity/` to validate Pull Request (PR) metadata, link policies, and source file compliance.

### PR Title Validation

The script `tests/special_sanity/check_pr_title.py` enforces a strict naming convention for PR titles using regular expressions, ensuring that automated release tooling can properly categorize changes.

* **Environment Integration:** The script retrieves the PR title from the environment.
* **Progress Prefixes:** It handles multi-part PRs by stripping progress prefixes before further validation.
* **Breaking Changes:** It detects the `[BREAKING]` prefix to flag breaking changes.
* **Module Taxonomy:** PRs must specify allowed modules in brackets (e.g., `[pipeline, visualizer]`).
* **Type Taxonomy:** The change type must be one of: `feat`, `fix`, `refactor`, `chore`, or `test`.

**Allowed Modules and Types:**

| Category | Allowed Values |
| :--- | :--- |
| **Modules** | `monitor-api`, `monitor-cli`, `monitor-collector`, `monitor-server`, `monitor-config`, `recipe`, `pipeline`, `parser`, `visualizer`, `data`, `deployment`, `perf`, `algo`, `env`, `doc`, `cfg`, `ci`, `misc` |
| **Types** | `feat`, `fix`, `refactor`, `chore`, `test` |

Sources: `tests/special_sanity/check_pr_title.py`, `.github/PULL_REQUEST_TEMPLATE.md`

### PR Description Validation

The `tests/special_sanity/check_pr_description.py` script ensures that contributors do not leave default placeholder text in the PR template [tests/special_sanity/check_pr_description.py:71-82]().

* **Template Comparison:** `load_template()` reads the first `NUM_LINES` (5 lines) of `.github/PULL_REQUEST_TEMPLATE.md` [tests/special_sanity/check_pr_description.py:19-20, 37-59]().
* **Body Extraction:** `load_pr_body()` parses the GitHub event payload from `GITHUB_EVENT_PATH` [tests/special_sanity/check_pr_description.py:62-68, 89-94]().
* **Validation:** `check_pr_description()` compares the PR body against template lines, raising a `PRDescriptionError` if an exact match occurs [tests/special_sanity/check_pr_description.py:71-82]().

Title and Description Validation Flow
```mermaid
graph TD
    Env["PR_TITLE & GITHUB_EVENT_PATH"] --> LoadPayload["load_pr_body"]
    subgraph "Code Entity Space: check_pr_description.py"
        LoadPayload --> ExtractBody["pr_body.splitlines"]
        ExtractBody --> LoadTpl["load_template"]
        LoadTpl --> CheckDesc["check_pr_description"]
        CheckDesc --> RaiseErr{"pr_first == template_lines?"}
        RaiseErr -- "Yes" --> Err["Raise PRDescriptionError"]
        RaiseErr -- "No" --> Success["Print Success Message"]
    end
```
Sources: `tests/special_sanity/check_pr_description.py`, `.github/PULL_REQUEST_TEMPLATE.md`

### License Header Enforcement

The `tests/special_sanity/check_license.py` script verifies that Python source files contain an approved copyright license header (such as Bytedance, verl-project authors, SGLang, Amazon, etc.) defined in `license_headers` [tests/special_sanity/check_license.py:35-50](). `get_py_files()` recursively scans specified target directories [.pre-commit-config.yaml:18-22](), [tests/special_sanity/check_license.py:53-66]().

Sources: `tests/special_sanity/check_license.py`, `.pre-commit-config.yaml`

### Documentation Link Policy Enforcement

The `tests/special_sanity/check_links.py` script enforces link policies across `README.md` and documentation sources in `docs/` [tests/special_sanity/check_links.py:28-30]().

* **Link Extraction:** `extract_links()` parses markdown, reStructuredText, and HTML links using regular expressions [tests/special_sanity/check_links.py:58-76]().
* **Relative Link Policy:** `check_readme_no_relative_links()` and `check_docs_internal_links_are_relative()` enforce correct relative vs absolute link topologies [tests/special_sanity/check_links.py:130-150]().
* **Branch Validation:** `check_no_links_to_other_branches()` ensures absolute references target permissible branches [tests/special_sanity/check_links.py:153-164]().

Sources: `tests/special_sanity/check_links.py`, `.github/workflows/check_doc_url.yml`

---

## Documentation URL Validation (`tests/doc/test_docs_urls.py`)

To maintain documentation integrity, the project includes an automated check for broken links via `tests/doc/test_docs_urls.py`, executed in CI [.github/workflows/check_doc_url.yml:13-34]().

* **URL Extraction:** `extract_urls_from_file()` uses `URL_PATTERN` to extract HTTP/HTTPS links [tests/doc/test_docs_urls.py:37-37, 56-66]().
* **Validation Logic:** `is_url_valid()` issues a `HEAD` request (falling back to a streamed `GET` request on 403/405/429 statuses) [tests/doc/test_docs_urls.py:69-87]().
* **Template Handling:** `is_template_url()` filters out placeholder strings like `<server-ip>` or `${VERSION}` [tests/doc/test_docs_urls.py:90-95]().
* **Test Assertion:** `test_docs_folder_all_urls_are_valid()` asserts zero invalid links exist across all documentation files [tests/doc/test_docs_urls.py:98-116]().

Documentation URL Verification Pipeline
```mermaid
graph TD
    Start["test_docs_folder_all_urls_are_valid"] --> GetFiles["get_all_files_in_docs"]
    subgraph "Code Entity Space: test_docs_urls.py"
        GetFiles --> Extract["extract_urls_from_file"]
        Extract --> CheckTemplate["is_template_url"]
        CheckTemplate -- "Is Template" --> Skip["Continue"]
        CheckTemplate -- "Real URL" --> Validate["is_url_valid"]
        Validate --> HttpHead["requests.head"]
        HttpHead --> Status{"Status 200-399?"}
        Status -- "No (403/405/429)" --> HttpGet["requests.get"]
        Status -- "Yes" --> Valid["URL Valid"]
    end
    Valid --> Assert["assert len invalid_links == 0"]
```
Sources: `tests/doc/test_docs_urls.py`

---

## Pre-commit Hook Pipeline (`.pre-commit-config.yaml`)

RL-Insight uses `pre-commit` to execute checks locally before commits are finalized.

### Hook Configuration

The configuration in `.pre-commit-config.yaml` defines the following sequential steps [.pre-commit-config.yaml:1-30]():

1. **Ruff:** Performs linting and autofixes [.pre-commit-config.yaml:2-7]().
2. **Ruff-format:** Enforces code formatting [.pre-commit-config.yaml:8-9]().
3. **Mypy:** Static type checking with extra stubs for PyYAML, requests, and psutil [.pre-commit-config.yaml:10-15]().
4. **Check-license:** Invokes `tests/special_sanity/check_license.py` [.pre-commit-config.yaml:16-23]().
5. **Compileall:** Compiles Python files to bytecode with warnings treated as errors (`-W error`), ignoring virtual environments [.pre-commit-config.yaml:24-30]().

Pre-commit Hook Execution Architecture
```mermaid
graph TD
    GitCommit["git commit"] --> PreCommit[".pre-commit-config.yaml"]
    subgraph "Local Hook Execution"
        PreCommit --> Ruff["ruff --fix"]
        Ruff --> RuffFmt["ruff-format"]
        RuffFmt --> Mypy["mypy"]
        Mypy --> CheckLic["check_license.py"]
        CheckLic --> CompileAll["compileall"]
    end
    CompileAll -- "Success" --> Commit["Commit Created"]
    CompileAll -- "Failure" --> Abort["Commit Aborted"]
```
Sources: `.pre-commit-config.yaml`, `tests/special_sanity/check_license.py`

---

# Page: CI/CD and Developer Workflow

# CI/CD and Developer Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check_pr_title.yml](.github/workflows/check_pr_title.yml)
- [.github/workflows/monitor_unit_test.yml](.github/workflows/monitor_unit_test.yml)
- [.github/workflows/pre_commit.yml](.github/workflows/pre_commit.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page provides an overview of the automation, quality assurance, and contribution processes governing the RL-Insight codebase. The project utilizes GitHub Actions for continuous integration, pre-commit hooks for local linting, and a structured Pull Request (PR) workflow to ensure consistency across the performance analysis pipeline and online monitoring stack [CONTRIBUTING.md:1-4]().

For detailed information on workflow triggers, concurrency groups, and job steps, see [GitHub Actions Workflows](#7.1). For details on setting up your local environment, contribution guidelines, PR templates, and taxonomy enforcement, see [Contribution Guidelines](#7.2).

Sources: [CONTRIBUTING.md:1-4]()

## System Overview: CI/CD Pipeline

The RL-Insight developer workflow is designed to catch errors early through a layered approach: local hooks, PR metadata validation, and automated integration testing.

### Workflow Integration Diagram
The following diagram illustrates how a developer's contribution moves from local development to the main branch, highlighting the specific scripts and tools involved at each stage, bridging natural language space to code entity space.

```mermaid
graph TD
    subgraph "LocalEnvironment"["Local Environment"]
        Dev["Developer"] -- "git commit" --> PreCommit["pre-commit hooks"]
        PreCommit --> Ruff["ruff / ruff-format"]
        PreCommit --> Mypy["mypy"]
        PreCommit --> CheckLicense["check_license.py"]
        PreCommit --> CompileAll["python -m compileall"]
    end

    Dev -- "git push & open PR" --> GHActions["GitHub Actions"]

    subgraph "GitHubActionsCI"["GitHub Actions CI"]
        GHActions --> TitleCheck["check_pr_title.yml"]
        TitleCheck --> TitleScript["tests/special_sanity/check_pr_title.py"]

        GHActions --> LintCheck["pre_commit.yml"]
        LintCheck --> PreCommitAction["pre-commit/action"]

        GHActions --> UnitTest["monitor_unit_test.yml"]
        UnitTest --> PytestUnit["pytest tests/monitor/ut"]

        GHActions --> E2ECheck["monitor_smoke_test.yml"]
        E2ECheck --> PytestE2E["pytest tests/monitor/special_e2e"]

        GHActions --> DocCheck["check_doc_url.yml"]
        DocCheck --> PytestDoc["pytest tests/doc/test_docs_urls.py"]

        GHActions --> DockerBuild["docker.yml"]
    end

    TitleScript -- "Success" --> Review["Maintainer Review"]
    PytestUnit -- "Success" --> Review
    PytestE2E -- "Success" --> Review
    PytestDoc -- "Success" --> Review
    DockerBuild -- "Success" --> Review
    Review -- "Merge" --> Main["main branch"]
```
Sources: [.github/workflows/check_pr_title.yml:30-57](), [.github/workflows/pre_commit.yml:21-41](), [.github/workflows/monitor_unit_test.yml:33-53](), [CONTRIBUTING.md:27-56]()

## GitHub Actions Workflows

The project maintains several automated workflows under `.github/workflows/` to validate contributions across different environments and Python versions [.github/workflows/check_pr_title.yml:30-57](), [.github/workflows/pre_commit.yml:21-41](), [.github/workflows/monitor_unit_test.yml:33-53](). These include PR metadata validation (`check_pr_title.yml`), static analysis (`pre_commit.yml`), unit tests (`monitor_unit_test.yml`), end-to-end integration tests, Docker image builds (`docker.yml`), and documentation checks.

For comprehensive details on workflow triggers, concurrency groups, and job steps, see [GitHub Actions Workflows](#7.1).

Sources: [.github/workflows/check_pr_title.yml:30-57](), [.github/workflows/pre_commit.yml:21-41](), [.github/workflows/monitor_unit_test.yml:33-53]()

## Contribution Process and Pre-Commit Configuration

Contributors follow a standardized process to maintain high standards for performance observability tools, spanning both the offline Recipe pipeline and online monitoring stack [CONTRIBUTING.md:1-4]().

### PR Metadata and Taxonomy
The project enforces a strict taxonomy for PR titles and descriptions using automated scripts located under `tests/special_sanity/` (such as `tests/special_sanity/check_pr_title.py` and `tests/special_sanity/check_pr_description.py`) invoked via `.github/workflows/check_pr_title.yml:48-57` to categorize changes across components.

```mermaid
graph TD
    subgraph "InputData"["Input Data Space"]
        PRTitle["Environment PR_TITLE"]
        GHPath["Environment GITHUB_EVENT_PATH"]
    end

    subgraph "ValidationLogic"["Code Entity Space"]
        Script["tests/special_sanity/check_pr_title.py"]
        ExtractPrefix["extract_prefix()"]
        MatchModules["match_modules()"]
        MatchTypes["match_types()"]
    end

    PRTitle --> Script
    GHPath --> Script
    Script --> ExtractPrefix
    ExtractPrefix --> MatchModules
    MatchModules --> MatchTypes
```
Sources: [.github/workflows/check_pr_title.yml:48-57](), [CONTRIBUTING.md:85-92]()

### Local Development Environment and Pre-Commit Hooks
Before submitting code, developers install the project in editable mode and initialize pre-commit hooks to execute static analysis via `.pre-commit-config.yaml` [CONTRIBUTING.md:29-56]().

*   **Base/Monitor installation**: `pip install -e ".[test]"` [CONTRIBUTING.md:33-34]()
*   **Recipe development installation**: `pip install -e ".[recipe,test]"` [CONTRIBUTING.md:38-39]()
*   **Pre-commit installation**: `pre-commit install` followed by `pre-commit run --all-files` [CONTRIBUTING.md:47-52]()

For complete details on contribution guidelines, issue templates, LICENSE conventions, and pre-commit hooks (`ruff`, `ruff-format`, `mypy`, `check-license`, and `compileall`), see [Contribution Guidelines](#7.2).

Sources: [CONTRIBUTING.md:27-56]()

## Documentation and Infrastructure

The project's documentation is maintained as Markdown files under `docs/` and verified through automated link and URL checks [CONTRIBUTING.md:75-84](). Documentation health is continuously validated on every push and pull request.

For details on documentation build pipelines and content structure, see [Documentation Infrastructure](#8).

Sources: [CONTRIBUTING.md:75-84]()

---

# Page: GitHub Actions Workflows

# GitHub Actions Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check_doc_url.yml](.github/workflows/check_doc_url.yml)
- [.github/workflows/check_pr_title.yml](.github/workflows/check_pr_title.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/ghcr_cleanup.yml](.github/workflows/ghcr_cleanup.yml)
- [.github/workflows/monitor_unit_test.yml](.github/workflows/monitor_unit_test.yml)
- [.github/workflows/pre_commit.yml](.github/workflows/pre_commit.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/monitor/server_installation.md](docs/monitor/server_installation.md)
- [tests/doc/test_docs_urls.py](tests/doc/test_docs_urls.py)
- [tests/special_sanity/check_links.py](tests/special_sanity/check_links.py)

</details>



This page documents the GitHub Actions workflows in `.github/workflows/` that run on RL-Insight pull requests, pushes, tags, and schedules. It covers triggers, concurrency groups, matrices, and job steps for the workflow files. Test internals are documented in [6. Testing](), and the Docker image contents are documented in [5.6. Containerized Deployment (Docker)]().

Sources: [.github/workflows/check_pr_title.yml:30-34](), [.github/workflows/pre_commit.yml:1-14](), [.github/workflows/monitor_unit_test.yml:1-24](), [.github/workflows/monitor_smoke_test.yml:1-22](), [.github/workflows/docker.yml:1-25](), [.github/workflows/ghcr_cleanup.yml:1-18](), [.github/workflows/check_doc_url.yml:1-10]()

---

## 1. Workflow Inventory

| Workflow file | `name:` | Triggers | Concurrency | Runners / matrix |
|:--|:--|:--|:--|:--|
| `check_pr_title.yml` | Check Pr Title | `pull_request` (`opened`, `edited`, `synchronize`) [.github/workflows/check_pr_title.yml:32-34]() | none declared | `ubuntu-latest`, Python 3.11 [.github/workflows/check_pr_title.yml:38-46]() |
| `pre_commit.yml` | Pre Commit | `schedule` weekly, `pull_request`, `push` to `main`/`v0.*`, `workflow_dispatch` [.github/workflows/pre_commit.yml:5-14]() | none declared | `ubuntu-latest`, Python 3.12 [.github/workflows/pre_commit.yml:21-25]() |
| `monitor_unit_test.yml` | Unit Test Monitor | `push` to `main`/`v0.*`, `pull_request` with path filter [.github/workflows/monitor_unit_test.yml:3-23]() | group `${{ github.workflow }}-${{ github.ref }}`, cancel unless `main` [.github/workflows/monitor_unit_test.yml:25-27]() | `ubuntu-latest` and `windows-latest` × Python 3.10 and 3.11 [.github/workflows/monitor_unit_test.yml:32-39]() |
| `monitor_smoke_test.yml` | Special E2e Monitor Smoke Test | `push` to `main`/`v0.*`, `pull_request` with path filter [.github/workflows/monitor_smoke_test.yml:3-18]() | group `${{ github.workflow }}-${{ github.ref }}`, cancel unless `main` [.github/workflows/monitor_smoke_test.yml:20-22]() | `ubuntu-latest` and `windows-latest` × Python 3.11 [.github/workflows/monitor_smoke_test.yml:34-37]() |
| `docker.yml` | Docker | `pull_request` with path filter, `push` to `main`, tags `v*`, daily `schedule`, `workflow_dispatch` [.github/workflows/docker.yml:3-19]() | group `${{ github.workflow }}-${{ github.ref }}`, cancel only for `pull_request`/`push` [.github/workflows/docker.yml:21-25]() | `ubuntu-latest` |
| `ghcr_cleanup.yml` | GHCR Cleanup | weekly `schedule`, `workflow_dispatch` with `dry-run` input [.github/workflows/ghcr_cleanup.yml:3-11]() | static group `ghcr-cleanup`, `cancel-in-progress: false` [.github/workflows/ghcr_cleanup.yml:16-18]() | `ubuntu-latest` |
| `check_doc_url.yml` | Check Documentation | `push` to `main`/`v0.*`, `pull_request` (`opened`, `edited`, `synchronize`), `workflow_dispatch` [.github/workflows/check_doc_url.yml:3-10]() | not verified | `ubuntu-latest` [.github/workflows/check_doc_url.yml:15]() |

Sources: [.github/workflows/check_pr_title.yml:30-38](), [.github/workflows/pre_commit.yml:1-25](), [.github/workflows/monitor_unit_test.yml:1-39](), [.github/workflows/monitor_smoke_test.yml:1-37](), [.github/workflows/docker.yml:1-25](), [.github/workflows/ghcr_cleanup.yml:1-18](), [.github/workflows/check_doc_url.yml:1-16]()

---

## 2. Workflow Header Conventions

`check_pr_title.yml` begins with a comment block describing the test layout and the CI categories [.github/workflows/check_pr_title.yml:1-28](). All workflows set `permissions: contents: read` at the top level [.github/workflows/check_pr_title.yml:30-57](), [.github/workflows/pre_commit.yml:16-18](), [.github/workflows/monitor_unit_test.yml:29-30](), [.github/workflows/monitor_smoke_test.yml:24-25](), [.github/workflows/docker.yml:27-28](), [.github/workflows/ghcr_cleanup.yml:23-24](), [.github/workflows/check_doc_url.yml:15-18](). Jobs that need more scope request it locally, for example `packages: write` for publishing and container cleanup.

Sources: [.github/workflows/check_pr_title.yml:1-28](), [.github/workflows/pre_commit.yml:16-18](), [.github/workflows/monitor_unit_test.yml:29-30](), [.github/workflows/monitor_smoke_test.yml:24-25](), [.github/workflows/docker.yml:27-28](), [.github/workflows/ghcr_cleanup.yml:23-24](), [.github/workflows/check_doc_url.yml:15-18]()

---

## 3. PR Metadata Validation (`check_pr_title.yml`)

This workflow validates the PR title and description on every `opened`, `edited`, and `synchronize` event [.github/workflows/check_pr_title.yml:32-34]().

### Job `check_pr_title` steps

| Step | Command / action | Inputs | Citation |
|:--|:--|:--|:--|
| Checkout | `actions/checkout@v4` | — | [.github/workflows/check_pr_title.yml:40-41]() |
| Set up Python | `actions/setup-python@v5` | `python-version: '3.11'` | [.github/workflows/check_pr_title.yml:43-46]() |
| Title check | `python3 tests/special_sanity/check_pr_title.py` | env `PR_TITLE` from `github.event.pull_request.title` | [.github/workflows/check_pr_title.yml:48-52]() |
| Description check | `python3 tests/special_sanity/check_pr_description.py` | env `PR_TITLE`, `GITHUB_EVENT_PATH` | [.github/workflows/check_pr_title.yml:53-57]() |

The title rules themselves (module and type taxonomy, `[BREAKING]` flag) are defined in the scripts and described in [7.2. Contribution Guidelines]().

Sources: [.github/workflows/check_pr_title.yml:30-57]()

---

## 4. Pre-Commit Checks (`pre_commit.yml`)

This workflow runs the repository's pre-commit hooks across all files on `pull_request`, on `push` to `main` and `v0.*`, weekly on a cron, and manually [.github/workflows/pre_commit.yml:5-14]().

### Job `pre_commit` steps

1. **Checkout** with `actions/checkout@v4.2.2` pinned by SHA [.github/workflows/pre_commit.yml:27]().
2. **Set up Python 3.12** [.github/workflows/pre_commit.yml:28-31]().
3. **Install the current repository**: `pip install pre-commit` and `pip install --no-deps -e .` [.github/workflows/pre_commit.yml:32-35]().
4. **Switch Ruff output format**: a `sed` rewrites `--output-format=full` to `--output-format=github` in `.pre-commit-config.yaml`, then re-stages that file [.github/workflows/pre_commit.yml:36-39]().
5. **Run hooks**: `pre-commit/action@v3.0.1`, which checks all files by default [.github/workflows/pre_commit.yml:40-41]().

The hook set is documented in [6.3. Sanity and CI Checks]().

Sources: [.github/workflows/pre_commit.yml:1-41]()

---

## 5. Monitor Unit Tests (`monitor_unit_test.yml`)

### Triggers and path filter

The `push` trigger covers `main` and `v0.*`. The `pull_request` trigger runs only when relevant monitoring, API, or test paths change [.github/workflows/monitor_unit_test.yml:3-23]().

### Concurrency

The group is `${{ github.workflow }}-${{ github.ref }}`, and `cancel-in-progress` is `${{ github.ref != 'refs/heads/main' }}` [.github/workflows/monitor_unit_test.yml:25-27]().

### Matrix and steps

- Matrix: `python-version: ["3.10", "3.11"]` × `os: [ubuntu-latest, windows-latest]` [.github/workflows/monitor_unit_test.yml:32-39]().
- Timeout: 10 minutes [.github/workflows/monitor_unit_test.yml:35]().
- Run steps execute `pip install -e ".[test]"` followed by `pytest -s -x tests/monitor/ut tests/monitor/e2e` [.github/workflows/monitor_unit_test.yml:49-53]().

Sources: [.github/workflows/monitor_unit_test.yml:1-53]()

---

## 6. Monitor Smoke and Stress Tests (`monitor_smoke_test.yml`)

This workflow starts the managed observability stack on the runner and then runs data-path smoke and stress tests against it.

### Job `special_e2e_monitor_smoke_test` Sequence

```mermaid
graph TD
    A["Checkout code"] --> B["Set up Python 3.11"]
    B --> C["pip install -e .[test]"]
    C --> D["rl-insight --help"]
    D --> E["rl-insight server install"]
    E --> F["rl-insight server start --detach"]
    F --> G["Wait for services: 18080 healthz, 9090 ready, 3200 ready, 3000 api/health"]
    G --> H["pytest test_monitor_smoke.py"]
    H --> I["python test_monitor_stress.py (Linux only)"]
    I --> J["server stop, server start --extra-dashboard-dir fixtures/dashboards, pytest external dashboard test"]
    J --> K["rm uni_agent_router.json, restart, pytest removed-dashboard test"]
    K --> L["always: server stop, ray stop --force, rm -rf ~/.rl-insight/services"]
```

Sources: [.github/workflows/monitor_smoke_test.yml:39-149]()

---

## 7. Docker Image Workflow (`docker.yml`)

### Job Graph

```mermaid
graph TD
    CH["changes: decide build"] --> SM["smoke: build rl-insight:smoke + docker_smoke_test.sh"]
    SM --> RL["release: tags v* push only"]
    SM --> NI["nightly: main push or schedule"]
```

Sources: [.github/workflows/docker.yml:30-186]()

---

## 8. Registry Cleanup (`ghcr_cleanup.yml`)

### Job `cleanup` Steps

| Step | Action settings | Purpose | Citation |
|:--|:--|:--|:--|
| Unlink legacy latest tag | `package: rl-insight`, `delete-tags: "latest"`, `older-than: 7 days`, `dry-run` from env | Removes the `latest` tag without delayed `keep-n-tagged` gates | [.github/workflows/ghcr_cleanup.yml:33-46]() |
| Prune nightly image versions | `delete-tags: "nightly-*"`, `exclude-tags: "nightly,0.*,[0-9]*"`, `keep-n-tagged: 10`, `delete-untagged`, `delete-ghost-images`, `delete-partial-images`, `delete-orphaned-images` | Keeps the 10 newest nightly images and removes incomplete or untagged versions | [.github/workflows/ghcr_cleanup.yml:48-68]() |

Sources: [.github/workflows/ghcr_cleanup.yml:1-68]()

---

## 9. Documentation URL Validation (`check_doc_url.yml`)

This workflow ensures link health and syntax validity across documentation pages [.github/workflows/check_doc_url.yml:1-45]():
- Job `check_doc_urls` (running `tests/doc/test_docs_urls.py`) recursively scans `docs/` for HTTP/HTTPS links and validates availability via `requests` [.github/workflows/check_doc_url.yml:13-33](), [tests/doc/test_docs_urls.py:43-116]().
- Job `check_links` (running `tests/special_sanity/check_links.py`) enforces internal markdown/RST link constraints and cross-branch reference restrictions [.github/workflows/check_doc_url.yml:35-45](), [tests/special_sanity/check_links.py:16-192]().

Sources: [.github/workflows/check_doc_url.yml:1-45](), [tests/doc/test_docs_urls.py:15-116](), [tests/special_sanity/check_links.py:16-192]()

---

## 10. Workflow-to-Script Mapping

Workflow to Code Entity Mapping
```mermaid
graph LR
    subgraph "Workflow_Files"
        W1[".github/workflows/check_pr_title.yml"]
        W2[".github/workflows/pre_commit.yml"]
        W3[".github/workflows/monitor_unit_test.yml"]
        W4[".github/workflows/monitor_smoke_test.yml"]
        W5[".github/workflows/docker.yml"]
        W6[".github/workflows/ghcr_cleanup.yml"]
        W7[".github/workflows/check_doc_url.yml"]
    end

    subgraph "Entry_Points"
        S1["tests/special_sanity/check_pr_title.py"]
        S2["tests/special_sanity/check_pr_description.py"]
        S3[".pre-commit-config.yaml"]
        S4["rl-insight server CLI"]
        S5["tests/monitor/ut"]
        S6["tests/monitor/e2e"]
        S7["tests/monitor/special_e2e/test_monitor_smoke.py"]
        S8["tests/monitor/test_monitor_stress.py"]
        S9["tests/monitor/special_e2e/test_external_dashboard.py"]
        S10["docker/Dockerfile"]
        S11["tests/monitor/special_e2e/docker_smoke_test.sh"]
        S12["dataaxiom/ghcr-cleanup-action"]
        S13["tests/doc/test_docs_urls.py"]
        S14["tests/special_sanity/check_links.py"]
    end

    W1 --> S1
    W1 --> S2
    W2 --> S3
    W3 --> S5
    W3 --> S6
    W4 --> S4
    W4 --> S7
    W4 --> S8
    W4 --> S9
    W5 --> S10
    W5 --> S11
    W6 --> S12
    W7 --> S13
    W7 --> S14
```

Sources: [.github/workflows/check_pr_title.yml:48-57](), [.github/workflows/pre_commit.yml:36-41](), [.github/workflows/monitor_unit_test.yml:52-53](), [.github/workflows/monitor_smoke_test.yml:53-140](), [.github/workflows/docker.yml:85-89](), [.github/workflows/ghcr_cleanup.yml:40-68](), [.github/workflows/check_doc_url.yml:33-45]()

Workflow Trigger Topology
```mermaid
graph TD
    subgraph "Trigger_Events"
        PR["pull_request"]
        PUSH["push main or v*"]
        SCHED["schedule"]
        DISP["workflow_dispatch"]
    end

    subgraph "Workflow_Names"
        PT["Check Pr Title"]
        PC["Pre Commit"]
        MUT["Unit Test Monitor"]
        MST["Special E2e Monitor Smoke Test"]
        DCK["Docker"]
        CLN["GHCR Cleanup"]
        CDU["Check Documentation"]
    end

    PR --> PT
    PR --> PC
    PR --> MUT
    PR --> MST
    PR --> DCK
    PR --> CDU

    PUSH --> PC
    PUSH --> MUT
    PUSH --> MST
    PUSH --> DCK
    PUSH --> CDU

    SCHED --> PC
    SCHED --> DCK
    SCHED --> CLN

    DISP --> PC
    DISP --> DCK
    DISP --> CLN
    DISP --> CDU
```

Sources: [.github/workflows/check_pr_title.yml:32-34](), [.github/workflows/pre_commit.yml:5-14](), [.github/workflows/monitor_unit_test.yml:3-23](), [.github/workflows/monitor_smoke_test.yml:3-18](), [.github/workflows/docker.yml:3-19](), [.github/workflows/ghcr_cleanup.yml:3-11](), [.github/workflows/check_doc_url.yml:3-10]()

---

# Page: Contribution Guidelines

# Contribution Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug-report.yml](.github/ISSUE_TEMPLATE/bug-report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature-request.yml](.github/ISSUE_TEMPLATE/feature-request.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/monitor_unit_test.yml](.github/workflows/monitor_unit_test.yml)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [rl_insight/config/services/grafana/provisioning/dashboards/default.yml](rl_insight/config/services/grafana/provisioning/dashboards/default.yml)
- [tests/special_sanity/check_pr_title.py](tests/special_sanity/check_pr_title.py)

</details>



This page outlines the contribution workflow, technical standards, automated validation checks, and repository conventions for `rl-insight`. It covers the developer environment setup (`CONTRIBUTING.md`), code linting and formatting via pre-commit, the pull request template taxonomy and `[BREAKING]` flag enforcement (`tests/special_sanity/check_pr_title.py`), structured issue templates, and repository metadata conventions (`.gitignore` and `LICENSE`).

Sources: [CONTRIBUTING.md:1-99](), [.github/PULL_REQUEST_TEMPLATE.md:1-42](), [tests/special_sanity/check_pr_title.py:1-108]()

---

## 1. Development Workflow

Local development relies on standard Python virtual environments (Python >= 3.10) and editable package installations [CONTRIBUTING.md:29-34]().

### 1.1 Package Installation
Contributors install `rl-insight` in editable mode with testing dependencies using `pip`:

```bash
# General development and test environment
pip install -e ".[test]"
```
[CONTRIBUTING.md:33-34]()

When developing or testing offline Recipe analysis features, include optional dependencies:
```bash
# Recipe offline analysis and test environment
pip install -e ".[recipe,test]"
```
[CONTRIBUTING.md:37-40]()

### 1.2 Pre-commit Setup
Code quality, linting, and formatting standards are maintained via `pre-commit` hooks [CONTRIBUTING.md:44-48](). Developers must initialize pre-commit locally before committing changes:

```bash
pip install pre-commit
pre-commit install
# Run against staged changes
pre-commit run
# Run against all files in the repository
pre-commit run --all-files
```
[CONTRIBUTING.md:47-52]()

Sources: [CONTRIBUTING.md:27-56]()

---

## 2. Code Linting, Formatting, and Pre-commit Hooks

The `.pre-commit-config.yaml` configuration and CI workflows (such as [.github/workflows/monitor_unit_test.yml]()) execute static analysis checks:
- **Ruff**: Fast Python linter and formatter [CONTRIBUTING.md:54-55]().
- **Mypy**: Static type checker [CONTRIBUTING.md:55-55]().
- **License Header Check**: Validates Apache 2.0 license headers via `tests/special_sanity/check_license.py`.
- **Compilation Check**: `compileall` ensures syntax correctness across all modules.

Sources: [CONTRIBUTING.md:42-56](), [.github/workflows/monitor_unit_test.yml:1-53]()

---

## 3. Pull Request Standards and Taxonomy

All pull requests must follow the template [.github/PULL_REQUEST_TEMPLATE.md:1-42]() and pass automated validation in [tests/special_sanity/check_pr_title.py:1-108]().

### 3.1 PR Title Format and Taxonomy
PR titles are strictly parsed and validated against the format:
`[BREAKING][module1, module2] type: description` [tests/special_sanity/check_pr_title.py:97-98](), [.github/PULL_REQUEST_TEMPLATE.md:8-16]().

| Category | Allowed Modules (`allowed_modules`) | Description |
| :--- | :--- | :--- |
| **Online Monitor** | `monitor-api`, `monitor-cli`, `monitor-collector`, `monitor-server`, `monitor-config` | Components managing the Prometheus/Tempo/Grafana monitoring stack [tests/special_sanity/check_pr_title.py:23-28](). |
| **Offline Recipe** | `recipe`, `pipeline`, `parser`, `visualizer`, `data` | Components driving offline profiler parsing, validation, and visualization [tests/special_sanity/check_pr_title.py:29-34](). |
| **Cross-cutting** | `deployment`, `perf`, `algo`, `env`, `doc`, `cfg`, `ci`, `misc` | Infrastructure, documentation, CI, and cross-cutting utilities [tests/special_sanity/check_pr_title.py:35-43](). |

| Change Type | Allowed Values (`allowed_types`) | Description |
| :--- | :--- | :--- |
| **Type** | `feat`, `fix`, `refractor`, `chore`, `test` | Nature of the code modification [tests/special_sanity/check_pr_title.py:46-46](). |
| **Breaking Flag** | `[BREAKING]` | Mandatory prefix if CLI arguments, configuration schemas, or public function signatures are modified [tests/special_sanity/check_pr_title.py:54-58](). |

Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-17](), [tests/special_sanity/check_pr_title.py:18-47]()

---

## 4. Automated PR Validation Logic

The script [tests/special_sanity/check_pr_title.py:19-19]() reads the `PR_TITLE` environment variable during CI execution to validate title syntax.

Title Parsing and Validation Data Flow:
```mermaid
graph TD
    Start["Start"] --> GetEnv["os.environ.get('PR_TITLE')"]
    GetEnv --> MatchProgress["re.match(r'^\[\d/[\dNn]\]\s*(.+)$', pr_title)"]
    MatchProgress --> MatchBreaking["re.match(r'^\[BREAKING\]\s*(.+)$', pr_title)"]
    MatchBreaking --> ExtractCore["core_pr_title"]
    ExtractCore --> RegexModules["re_modules_pattern.match(core_pr_title)"]
    RegexModules --> ValidateModules["modules in allowed_modules"]
    ValidateModules --> RegexTypes["re_types_pattern.match(core_pr_title)"]
    RegexTypes --> ValidateTypes["change_type in allowed_types"]
    ValidateTypes --> FinalStatus["print / raise Exception"]

    subgraph CodeEntitySpace["Code Entity Space"]
        GetEnv["os_environ_get_PR_TITLE"]
        MatchProgress["re_match_progress_prefix"]
        MatchBreaking["re_match_BREAKING_flag"]
        ExtractCore["Extract_core_pr_title"]
        RegexModules["re_modules_pattern_match"]
        ValidateModules["Validate_against_allowed_modules"]
        RegexTypes["re_types_pattern_match"]
        ValidateTypes["Validate_against_allowed_types"]
        FinalStatus["Print_success_or_raise_exception"]
    end
```
Sources: [tests/special_sanity/check_pr_title.py:19-108]()

---

## 5. Issue Templates

Structured issue templates capture metadata for bug reports and feature requests.

### 5.1 Feature Requests (`feature-request.yml`)
Feature requests require:
- **Feature Request Description**: Concise summary and paper/code references [.github/ISSUE_TEMPLATE/feature-request.yml:6-13]().
- **Motivation**: Problem context and use-case rationale [.github/ISSUE_TEMPLATE/feature-request.yml:15-22]().
- **Contribution Plan**: Indication of contributor commitment [.github/ISSUE_TEMPLATE/feature-request.yml:25-32]().

### 5.2 Bug Reports (`bug-report.yml`)
Bug reports require:
- **System Info**: Output from diagnostic scripts (`python scripts/diagnose.py`) [.github/ISSUE_TEMPLATE/bug-report.yml:11-18]().
- **Task Context**: Checkboxes indicating official examples vs. custom scripts [.github/ISSUE_TEMPLATE/bug-report.yml:20-37]().
- **Reproduction Steps**: Code snippet, configuration, error messages, and stack traces [.github/ISSUE_TEMPLATE/bug-report.yml:38-50]().

Sources: [.github/ISSUE_TEMPLATE/feature-request.yml:1-32](), [.github/ISSUE_TEMPLATE/bug-report.yml:1-65]()

---

## 6. Repository Conventions

### 6.1 `.gitignore` Rules
The `.gitignore` file excludes Python build artifacts (`__pycache__/`, `*.py[codz]`), packaging directories (`build/`, `dist/`, `*.egg-info/`), virtual environments (`.venv/`, `env/`), test caches (`.pytest_cache/`, `.ruff_cache/`), and documentation build outputs (`docs/_build/`) [.gitignore:1-210]().

Sources: [.gitignore:1-210]()

### 6.2 Licensing
All contributions are licensed under the Apache License, Version 2.0 [LICENSE:1-3](). Contributors grant perpetual, worldwide, non-exclusive copyright and patent licenses to the `rl-insight` project while retaining attribution requirements [LICENSE:66-88]().

Sources: [LICENSE:1-125]()

---

## 7. CI/CD Integration & Developer Lifecycle

Developer Interaction and CI Lifecycle Diagram:
```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Local as "LocalEnvironment"
    participant PreCommit as "pre_commit_run"
    participant GHA as "GitHubActions"
    participant TitleCheck as "check_pr_title.py"

    Dev->>Local: "pip install -e '.[recipe,test]'"
    Dev->>Local: "pre-commit install"
    Dev->>PreCommit: "pre-commit run --all-files"
    PreCommit-->>Local: "Lint_Pass"
    Dev->>GHA: "git push and open PR"
    GHA->>TitleCheck: "tests/special_sanity/check_pr_title.py"
    TitleCheck-->>GHA: "Validation_Result"
    GHA-->>Dev: "CI_Build_Success_Or_Failure"

    subgraph CodeEntitySpace["Code Entity Space"]
        Local["pip_install_recipe_test"]
        PreCommit["pre_commit_run_all_files"]
        TitleCheck["check_pr_title_exec"]
    end
```
Sources: [CONTRIBUTING.md:34-73](), [tests/special_sanity/check_pr_title.py:15-108]()

---

# Page: Documentation Infrastructure

# Documentation Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yaml](.readthedocs.yaml)
- [docs/index.rst](docs/index.rst)
- [docs/monitor/metric-name-catalog.md](docs/monitor/metric-name-catalog.md)
- [docs/requirements-docs.txt](docs/requirements-docs.txt)

</details>



## Purpose and Scope

The RL-Insight documentation infrastructure is designed to provide high-quality, searchable, and automated technical references. It utilizes **Sphinx** as the primary documentation engine, leveraging **MyST-Parser** to support Markdown content alongside traditional reStructuredText (RST). The documentation is automatically built and hosted via **Read the Docs**, ensuring that the latest architectural changes and API updates are always accessible to the community.

This is a parent page providing a high-level overview of the documentation stack. For detailed technical configurations and directory trees, refer to the child pages:
*   [Sphinx Configuration and Build](#8.1)
*   [Documentation Content Structure](#8.2)

---

### System Architecture: Documentation Flow

The following diagram illustrates how the documentation is synthesized from source files, configuration, and the codebase itself, bridging natural language specifications with code entities.

**Documentation Synthesis and Hosting Pipeline**
```mermaid
graph TD
    subgraph "Natural_Language_and_Structure"
        MD[""docs/monitor/quick_start.md""]
        RST[""docs/index.rst""]
    end

    subgraph "Code_Entity_Space"
        PY[""rl_insight/""]
        DOCSTRINGS["Google_Style_Docstrings"]
    end

    subgraph "Build_Engine"
        CONF[""docs/conf.py""]
        SPHINX["Sphinx_Builder"]
        EXT_AD["sphinx.ext.autodoc"]
        EXT_MYST["myst_parser"]
        EXT_NAP["sphinx.ext.napoleon"]
    end

    subgraph "Deployment_Infrastructure"
        RTD_YAML["".readthedocs.yaml""]
        RTD_HOST["Read_the_Docs_Ubuntu_24.04"]
        REQ[""docs/requirements-docs.txt""]
    end

    MD --> EXT_MYST
    RST --> SPHINX
    PY --> EXT_AD
    DOCSTRINGS --> EXT_NAP
    EXT_MYST --> SPHINX
    EXT_AD --> SPHINX
    EXT_NAP --> SPHINX
    CONF --> SPHINX
    REQ --> RTD_HOST
    SPHINX --> RTD_HOST
    RTD_YAML --> RTD_HOST
```
Sources: `[.readthedocs.yaml:1-24]`, `[docs/index.rst:17-38]`, `[docs/requirements-docs.txt:1-5]`

---

### Core Components

#### 1. Sphinx Configuration (`docs/conf.py`)
The configuration file defines the behavior of the documentation builder. Key settings include:
*   **Theme:** Uses `sphinx_rtd_theme` for the classic Read the Docs appearance.
*   **Extensions:** Integrates `autodoc` and `autosummary` for automatic API generation, `napoleon` for parsing Google-style docstrings, and `myst_parser` for Markdown support.
*   **Source Mapping:** Configures Sphinx to recognize both `.rst` and `.md` files as valid source types via `source_suffix`.
*   **Math Support:** Enables `dollarmath` and `amsmath` via `myst_enable_extensions`.

For details, see [Sphinx Configuration and Build](#8.1).

#### 2. Build Environment (`.readthedocs.yaml`)
The project specifies a modern build environment to ensure compatibility with the latest Python features:
*   **OS:** Ubuntu 24.04 `[.readthedocs.yaml:9-9]()`.
*   **Python:** Version 3.13 `[.readthedocs.yaml:11-11]()`.
*   **Dependencies:** Documentation-specific requirements are isolated in `docs/requirements-docs.txt` `[.readthedocs.yaml:22-22]()`, which includes `sphinx`, `myst_parser`, `sphinx-markdown-tables`, and `sphinx-rtd-theme` `[docs/requirements-docs.txt:1-5]()`.

For details, see [Sphinx Configuration and Build](#8.1).

#### 3. Content Hierarchy (`docs/index.rst`)
The documentation is organized into logical sections via `toctree` directives:
*   **Monitor:** Covers `Getting Started`, `Instrumentation`, `Operations`, and `Hardware Monitoring` `[docs/index.rst:17-24]()`.
*   **Framework Integrations:** Covers framework specific guides such as `verl` and `verl-omni` `[docs/index.rst:25-32]()`.
*   **Tuning Guides:** Includes asynchronous training and multimodal model tuning tutorials `[docs/index.rst:32-38]()`.

For details, see [Documentation Content Structure](#8.2).

Sources: `[.readthedocs.yaml:1-24]`, `[docs/requirements-docs.txt:1-5]`, `[docs/index.rst:17-38]`

---

### Documentation Infrastructure Map

The table below maps documentation requirements to the specific infrastructure entities and code symbols responsible for them.

| Requirement | Entity / Extension | Configuration Field |
| :--- | :--- | :--- |
| **API Auto-generation** | `sphinx.ext.autodoc` | `extensions` |
| **Markdown Support** | `myst_parser` | `extensions` |
| **Google Docstrings** | `sphinx.ext.napoleon` | `napoleon_google_docstring` |
| **Build Dependencies** | `pip install` | `docs/requirements-docs.txt` `[docs/requirements-docs.txt:1-5]()` |
| **Environment Config** | Read the Docs YAML | `version: 2` `[.readthedocs.yaml:5-5]()` |
| **Entry Point** | `master_doc` | `"index"` |

Sources: `[.readthedocs.yaml:1-24]`, `[docs/requirements-docs.txt:1-5]`, `[docs/index.rst:17-38]`

---

### File Hierarchy to Documentation Mapping

This diagram maps the physical file structure in `docs/` to the logical sections rendered in the documentation.

**Documentation Content Mapping**
```mermaid
graph LR
    subgraph "Physical_Files"
        INDEX[""docs/index.rst""]
        MON_QUICK[""docs/monitor/quick_start.md""]
        HW_INDEX[""docs/monitor/hardware/index.md""]
        CPU_EN[""docs/monitor/hardware/cpu_monitoring_en.md""]
        NPU_ZH[""docs/monitor/hardware/npu_monitoring_zh.md""]
    end

    subgraph "Logical_Sections"
        MON_SEC[""Monitor_Section""]
        HW_SEC[""Hardware_Monitoring""]
    end

    INDEX -- "toctree" --> MON_SEC
    MON_SEC -- "sub-toctree" --> HW_SEC

    MON_QUICK -.-> MON_SEC
    HW_INDEX -.-> HW_SEC
    CPU_EN -.-> HW_SEC
    NPU_ZH -.-> HW_SEC
```
Sources: `[docs/index.rst:17-32]`

---

### Related Child Pages

*   **[Sphinx Configuration and Build](#8.1)**
    Details `docs/conf.py` settings including `html_theme` (`sphinx_rtd_theme`), extensions (`autodoc`, `napoleon`, `myst_parser`), and the `.readthedocs.yaml` pipeline that imports modules for automated API documentation.

*   **[Documentation Content Structure](#8.2)**
    Maps the `docs/` directory including the `index.rst` `toctree` hierarchy (Monitor and Recipe sections), hardware monitoring guides in `docs/monitor/hardware/`, and the developer guide references.

Sources: `[docs/index.rst:1-44]`, `[.readthedocs.yaml:1-24]`, `[docs/requirements-docs.txt:1-5]`

---

# Page: Sphinx Configuration and Build

# Sphinx Configuration and Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yaml](.readthedocs.yaml)
- [docs/conf.py](docs/conf.py)
- [docs/monitor/api.md](docs/monitor/api.md)
- [docs/monitor/configuration.md](docs/monitor/configuration.md)
- [docs/monitor/getting_started.rst](docs/monitor/getting_started.rst)
- [docs/monitor/hardware/index.md](docs/monitor/hardware/index.md)
- [docs/monitor/instrumentation.rst](docs/monitor/instrumentation.rst)
- [docs/monitor/integrations/verl-omni.md](docs/monitor/integrations/verl-omni.md)
- [docs/requirements-docs.txt](docs/requirements-docs.txt)

</details>



## Purpose and Scope

This page details the documentation infrastructure for RL-Insight, focusing on the Sphinx configuration (`docs/conf.py`), the markdown and docstring extensions used, the documentation requirements (`docs/requirements-docs.txt`), and the automated build pipeline hosted on Read the Docs via `.readthedocs.yaml`.

---

## Overview of Documentation Stack

RL-Insight uses a hybrid documentation architecture that combines Sphinx's native reStructuredText processing with MyST-Parser for Markdown files, alongside autodoc extensions to extract docstrings directly from Python modules.

| Component | Technology | Role / Configuration |
| :--- | :--- | :--- |
| **Generator** | Sphinx | Core documentation build engine [docs/conf.py:1-5]() |
| **Theme** | `sphinx_rtd_theme` | Renders the visual layout [docs/conf.py:87-87]() |
| **Parser** | `myst_parser` | Parses CommonMark-compliant Markdown files [docs/conf.py:31-31]() |
| **API Bridge** | `autodoc` / `napoleon` | Extracts and formats Google-style Python docstrings [docs/conf.py:32-37]() |
| **Hosting** | Read the Docs | CI/CD automation for document publishing [.readthedocs.yaml:1-24]() |

Sources:
- [docs/conf.py:30-37]()
- [docs/conf.py:87-87]()
- [docs/requirements-docs.txt:1-5]()
- [.readthedocs.yaml:1-24]()

---

## Sphinx Configuration (`docs/conf.py`)

The `docs/conf.py` file configures how Sphinx discovers, parses, and formats the project documentation.

### Extension Registry and Settings
Sphinx is configured with several built-in and third-party extensions in `extensions`:
* `myst_parser`: Enables Markdown support (`.md`) [docs/conf.py:31-31]()
* `sphinx.ext.autodoc`: Automatically extracts documentation from Python modules [docs/conf.py:32-32]()
* `sphinx.ext.autosummary`: Generates summary tables for documented classes and functions [docs/conf.py:33-33]()
* `sphinx.ext.autosectionlabel`: Automatically generates targets for section headings (`autosectionlabel_prefix_document = True`) [docs/conf.py:34-40]()
* `sphinx.ext.napoleon`: Parses Google-style Python docstrings into reStructuredText [docs/conf.py:35-51]()
* `sphinx.ext.viewcode`: Adds highlighted source code links to documented Python entities [docs/conf.py:36-36]()

### MyST-Parser and Formatting
Markdown formatting supports advanced math extensions via `myst_enable_extensions`:
* `dollarmath`: Enables inline (`$`) and block (`$$`) math notation [docs/conf.py:43-44]()
* `amsmath`: Enables advanced math environments [docs/conf.py:43-45]()
* `myst_heading_anchors = 4`: Automatically assigns header anchors down to level 4 [docs/conf.py:47-47]()

Source suffix mappings are defined to accept both `.rst` and `.md` files [docs/conf.py:55-58]():
```python
source_suffix = {
    ".rst": "restructuredtext",
    ".md": "markdown",
}
```
*[docs/conf.py:55-58]*

Docstring parsing enforces Google style exclusively:
```python
napoleon_google_docstring = True
napoleon_numpy_docstring = False
```
*[docs/conf.py:50-51]*

Files and directories excluded from the Sphinx build include `_build`, `Thumbs.db`, `.DS_Store`, `recipe/**`, and Chinese hardware monitor documentation (`monitor/hardware/*_zh.md`) [docs/conf.py:74-80]().

Sources:
- [docs/conf.py:23-81]()

---

## Read the Docs Pipeline (`.readthedocs.yaml`)

Documentation is built and deployed automatically via Read the Docs using the configuration specified in `.readthedocs.yaml`.

### Build Environment
The pipeline runs on an Ubuntu-based container environment with Python 3.13 [.readthedocs.yaml:8-11]():
```yaml
build:
  os: ubuntu-24.04
  tools:
    python: "3.13"
sphinx:
  configuration: docs/conf.py
```
*[.readthedocs.yaml:8-15]*

### Build Workflow and Dependencies
Python dependencies required by Sphinx are declared in `docs/requirements-docs.txt`:
```text
sphinx
myst_parser
sphinx-markdown-tables
sphinx-rtd-theme
```
*[docs/requirements-docs.txt:2-5]*

The `.readthedocs.yaml` installation step installs both the documentation requirements and the root package (`path: .`) in editable/pip mode so that `autodoc` can import `rl_insight` and `recipe` modules during the build [.readthedocs.yaml:20-24]():
```yaml
python:
  install:
    - requirements: docs/requirements-docs.txt
    - method: pip
      path: .
```
*[.readthedocs.yaml:20-24]*

### Documentation Build Flow

```mermaid
graph TD
    subgraph "SourceSpace"
        PY_SRC["rl_insight_and_recipe"]
        MD_DOCS["docs_md_files"]
        RST_DOCS["docs_rst_files"]
    end

    subgraph "BuildProcess"
        RTD_ENV[".readthedocs.yaml"]
        CONF_PY["docs/conf.py"]
        REQ_DOCS["docs/requirements-docs.txt"]

        RTD_ENV -->|"setup_ubuntu_24_04_python_3_13"| BUILD_RUN["sphinx_build"]
        REQ_DOCS -->|"install_dependencies"| BUILD_RUN
        CONF_PY -->|"configure_extensions"| BUILD_RUN

        PY_SRC -->|"pip_install_dot"| BUILD_RUN
        MD_DOCS -->|"myst_parser"| BUILD_RUN
        RST_DOCS -->|"docutils"| BUILD_RUN
    end

    subgraph "OutputSpace"
        HTML_SITE["html_documentation_output"]
        BUILD_RUN --> HTML_SITE
    end
```
*Figure 1: Documentation build pipeline bridging environment definitions and build execution flows.*

Sources:
- [.readthedocs.yaml:1-24]()
- [docs/conf.py:1-37]()
- [docs/requirements-docs.txt:1-5]()

---

## Code Entity Mapping

This diagram maps natural language documentation configuration concepts to concrete code entities and configuration parameters in `docs/conf.py` and `.readthedocs.yaml`.

```mermaid
classDiagram
    class SphinxConfig {
        +str html_theme
        +list extensions
        +dict source_suffix
        +list exclude_patterns
    }
    class RTDPipeline {
        +str os
        +str python
        +str install_path
    }
    class FileSystem {
        +file docs_conf_py
        +file rtd_yaml
        +file requirements_docs
    }

    FileSystem --|> SphinxConfig : "defines_[docs/conf.py]"
    FileSystem --|> RTDPipeline : "configures_[.readthedocs.yaml]"
    RTDPipeline ..> SphinxConfig : "executes_with"
```
*Figure 2: Mapping of file-system assets to Sphinx configuration structures and RTD pipeline definitions.*

Sources:
- [docs/conf.py:1-81]()
- [.readthedocs.yaml:1-24]()
- [docs/requirements-docs.txt:1-5]()

---

# Page: Documentation Content Structure

# Documentation Content Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/conf.py](docs/conf.py)
- [docs/index.rst](docs/index.rst)
- [docs/monitor/api.md](docs/monitor/api.md)
- [docs/monitor/configuration.md](docs/monitor/configuration.md)
- [docs/monitor/getting_started.rst](docs/monitor/getting_started.rst)
- [docs/monitor/hardware/index.md](docs/monitor/hardware/index.md)
- [docs/monitor/instrumentation.rst](docs/monitor/instrumentation.rst)
- [docs/monitor/integrations/verl-omni.md](docs/monitor/integrations/verl-omni.md)
- [docs/monitor/metric-name-catalog.md](docs/monitor/metric-name-catalog.md)
- [docs/recipe/data/data_specification.md](docs/recipe/data/data_specification.md)
- [docs/recipe/developer_guides/baseclusterparser_interface.md](docs/recipe/developer_guides/baseclusterparser_interface.md)
- [docs/recipe/developer_guides/extending_guide.md](docs/recipe/developer_guides/extending_guide.md)
- [docs/recipe/developer_guides/rule_extending_guide.md](docs/recipe/developer_guides/rule_extending_guide.md)
- [docs/recipe/overview/architecture.md](docs/recipe/overview/architecture.md)
- [docs/recipe/utils/mstx_preprocessing.md](docs/recipe/utils/mstx_preprocessing.md)

</details>



## Purpose and Scope

This page maps the documentation content structure of RL-Insight under the `docs/` tree. It covers the Sphinx configuration in `docs/conf.py`, global `toctree` definitions in `docs/index.rst`, the monitor documentation subsystem (`docs/monitor/`), the offline recipe analysis documentation subsystem (`docs/recipe/`), tuning case studies, and the utilization of architectural graphics and assets under `assets/`. It is targeted at developers and contributors navigating or extending documentation assets, configuration settings, and link validation policies.

Sources: [docs/index.rst:1-33](), [docs/conf.py:1-80]()

---

## 1. Directory Tree Mapping and Index Structure

The primary documentation root is centered around `docs/index.rst`, which establishes the global table of contents (`toctree`) for the project [docs/index.rst:17-33](). The documentation is bifurcated into online monitoring (`docs/monitor/`), offline recipe analysis (`docs/recipe/`), and tuning guides (`docs/tuning_case/`).

### Diagram: Documentation Subsystems Mapping
```mermaid
graph TD
    Root[""DocumentationRootIndexdocs/index.rst""]
    Monitor[""MonitorSubsystemdocs/monitor/""]
    Recipe[""RecipeSubsystemdocs/recipe/""]
    TuningCase[""TuningCaseStudiesdocs/tuning_case/""]

    IndexRST[""docs/index.rst""]
    QuickStart[""docs/monitor/quick_start.md""]
    CustomDashboards[""docs/monitor/custom_dashboards.md""]
    AgentProto[""docs/monitor/agent_loop_protocol.md""]
    PushDistributions[""docs/monitor/push-distributions.md""]
    ServerInstall[""docs/monitor/server_installation.md""]
    DataMig[""docs/monitor/data_migration.md""]
    StressTestReport[""docs/monitor/stress_test_report.md""]
    MetricCatalog[""docs/monitor/metric-name-catalog.md""]
    Hardware[""docs/monitor/hardware/index.md""]
    Arch[""docs/recipe/overview/architecture.md""]
    DataSpec[""docs/recipe/data/data_specification.md""]
    MstxPreproc[""docs/recipe/utils/mstx_preprocessing.md""]
    ExtendingGuide[""docs/recipe/developer_guides/extending_guide.md""]
    AsyncTuning[""docs/tuning_case/async_mode_tuning_tutorial.md""]

    Root --> IndexRST
    IndexRST --> Monitor
    IndexRST --> Recipe
    IndexRST --> TuningCase

    Monitor --> QuickStart
    Monitor --> CustomDashboards
    Monitor --> AgentProto
    Monitor --> PushDistributions
    Monitor --> ServerInstall
    Monitor --> DataMig
    Monitor --> StressTestReport
    Monitor --> MetricCatalog
    Monitor --> Hardware

    Recipe --> Arch
    Recipe --> DataSpec
    Recipe --> MstxPreproc
    Recipe --> ExtendingGuide

    TuningCase --> AsyncTuning
```

Sources: [docs/index.rst:17-33](), [docs/monitor/hardware/index.md:1-20](), [docs/recipe/overview/architecture.md:1-32](), [docs/recipe/utils/mstx_preprocessing.md:1-51](), [docs/recipe/developer_guides/extending_guide.md:1-44]()

---

## 2. Monitor Documentation Subsystem (`docs/monitor/`)

The `docs/monitor/` directory houses guides related to the online observability stack, covering Prometheus, Tempo, Grafana, hardware exporters, and the Agent Loop protocol.

*   **Getting Started (`docs/monitor/getting_started.rst`)**: Entry point uniting quick start instructions, server installation, and client configuration [docs/monitor/getting_started.rst:1-11]().
*   **Quick Start (`docs/monitor/quick_start.md`)**: Covers installation via editable install, service setup using `rl-insight server install`, stack execution via `rl-insight server start`, and training code instrumentation using the `rl_insight` API.
*   **Instrumentation (`docs/monitor/instrumentation.rst`)**: Parent guide linking Python API details, the Agent Loop protocol, and push metric distributions [docs/monitor/instrumentation.rst:1-11]().
*   **Python API (`docs/monitor/api.md`)**: Documents `rl_insight` public functions (`init`, `finish`, `metric_count`, `metric_gauge`, `metric_histogram`, `metric_log`, `trace_state`, `trace_op`, `trace_span`) [docs/monitor/api.md:1-91]().
*   **Configuration (`docs/monitor/configuration.md`)**: Details server settings, training client Ray vs. push backends, environment overrides, and connectivity verification [docs/monitor/configuration.md:1-137]().
*   **Operations (`docs/monitor/operations.rst`)**: Operational management guidelines for the live monitoring stack [docs/monitor/getting_started.rst:1-11]().
*   **Custom Grafana Dashboards (`docs/monitor/custom_dashboards.md`)**: Provides instructions on how to add custom Grafana dashboards using the `--extra-dashboard-dir` argument during server startup [docs/monitor/configuration.md:1-137]().
*   **Agent Loop Protocol (`docs/monitor/agent_loop_protocol.md`)**: Details the framework-independent protocol for instrumenting agent loops, session states, and trajectory spans [docs/monitor/instrumentation.rst:1-11]().
*   **Push Distributions (`docs/monitor/push-distributions.md`)**: Documents the push backend for client-side telemetry, including event-to-sink mapping and stream routing [docs/monitor/instrumentation.rst:1-11]().
*   **Server Installation (`docs/monitor/server_installation.md`)**: Details version requirements for Prometheus, Tempo, and Grafana, along with platform support [docs/monitor/configuration.md:1-137]().
*   **Data Directory Migration (`docs/monitor/data_migration.md`)**: Provides guidance on migrating historical data directories under `~/.rl-insight/data`.
*   **Stress Test Report (`docs/monitor/stress_test_report.md`)**: Contains reports and analysis from stress testing the monitoring stack.
*   **Metric Name Catalog (`docs/monitor/metric-name-catalog.md`)**: Lists exact metric names with Chinese descriptions, data types, and roles [docs/monitor/metric-name-catalog.md:1-95]().
*   **Hardware Monitoring (`docs/monitor/hardware/index.md`)**: Provides a matrix for CPU/Memory/Network (`node_exporter` on port 9100) and Ascend NPU (`NPU Exporter` on port 8082) monitoring [docs/monitor/hardware/index.md:1-20]().
    *   **CPU Monitoring (`docs/monitor/hardware/cpu_monitoring_en.md`, `docs/monitor/hardware/cpu_monitoring_zh.md`)**: Guides for setting up `node_exporter` [docs/monitor/hardware/index.md:1-20]().
    *   **NPU Monitoring (`docs/monitor/hardware/npu_monitoring_en.md`, `docs/monitor/hardware/npu_monitoring_zh.md`)**: Guides for setting up `NPU Exporter` [docs/monitor/hardware/index.md:1-20]().
*   **Framework Integrations (`docs/monitor/integrations/`)**:
    *   **Verl Integration (`docs/monitor/integrations/verl.md`)**: Instructions for wiring `rl_insight` into verl trainers [docs/index.rst:1-33]().
    *   **Verl-Omni Integration (`docs/monitor/integrations/verl-omni.md`)**: Guide for connecting verl-omni environments to RL-Insight [docs/monitor/integrations/verl-omni.md:1-8]().

Sources: [docs/monitor/getting_started.rst:1-11](), [docs/monitor/instrumentation.rst:1-11](), [docs/monitor/hardware/index.md:1-20](), [docs/monitor/integrations/verl-omni.md:1-8](), [docs/monitor/metric-name-catalog.md:1-95]()

---

## 3. Recipe Documentation Subsystem (`docs/recipe/`)

The `docs/recipe/` tree is divided into overview architecture and quickstarts, data specifications, utilities, and developer guides.

*   **Overview (`docs/recipe/overview/`)**:
    *   **Architecture (`docs/recipe/overview/architecture.md`)**: Describes the decoupled architecture distinguishing between data collection and the analysis/visualization logic. It defines the roles of `Entry`, `Config`, `DataRule`, `Parser`, and `Visualizer`.
*   **Data (`docs/recipe/data/`)**:
    *   **Data Specification (`docs/recipe/data/data_specification.md`)**: Documents directory layouts and schema contracts for Torch, MSTX, NVTX, GMM, and Verl logs [docs/recipe/data/data_specification.md:1-246]().
*   **Utils (`docs/recipe/utils/`)**:
    *   **MSTX Preprocessing (`docs/recipe/utils/mstx_preprocessing.md`)**: Reference for the `recipe.utils.mstx_preprocessing` utility, essential for invoking `torch_npu.profiler` analysis to generate `trace_view.json` for Ascend NPU analysis [docs/recipe/utils/mstx_preprocessing.md:1-51]().
*   **Developer Guides (`docs/recipe/developer_guides/`)**:
    *   **Extending Guide (`docs/recipe/developer_guides/extending_guide.md`)**: Step-by-step instructions for adding new `DataRule`, `Parser`, `Visualizer`, or `Pipeline` types [docs/recipe/developer_guides/extending_guide.md:1-44]().
    *   **BaseClusterParser Interface (`docs/recipe/developer_guides/baseclusterparser_interface.md`)**: Technical contract for implementing parser methods [docs/recipe/developer_guides/baseclusterparser_interface.md:1-67]().
    *   **Rule Extending Guide (`docs/recipe/developer_guides/rule_extending_guide.md`)**: Guide for creating custom `ValidationRule` subclasses and registering them in `DataChecker.rules` [docs/recipe/data/data_specification.md:1-10]().

Sources: [docs/recipe/data/data_specification.md:1-246](), [docs/recipe/utils/mstx_preprocessing.md:1-51](), [docs/recipe/developer_guides/extending_guide.md:1-44](), [docs/recipe/developer_guides/baseclusterparser_interface.md:1-67]()

---

## 4. Tuning Case Studies (`docs/tuning_case/`)

This directory contains practical guides and tutorials demonstrating how RL-Insight can be used for performance tuning.

*   **Async RL Training Tuning Guide (`docs/tuning_case/async_mode_tuning_tutorial.md`)**: A tutorial on diagnosing and tuning asynchronous rollout/training overlap using RL-Insight timelines and dashboards [docs/index.rst:33-38]().
*   **Multimodal Model Tuning Using RL-Insight (`docs/tuning_case/multimodal_model_tuning_using_rl_insight.md`)**: Case study detailing Qwen3-Omni on NPU deployment comparisons and memory diagnostics [docs/index.rst:33-38]().

Sources: [docs/index.rst:33-38]()

---

## 5. Assets (`assets/`)

The `assets/` directory stores various images and diagrams used throughout the documentation. These include architectural diagrams, hardware screenshots, and logos.

*   **Monitor Assets (`assets/monitor/`)**: Contains images related to the online monitoring stack, such as architecture diagrams and logo graphics.
*   **Recipe Assets (`assets/recipe/`)**: Includes diagrams specific to the offline analysis pipeline (e.g., pipeline visualizer graphs).
*   **Doc Assets (`assets/doc/`)**: Stores screenshots and images used in specific documentation pages, such as async tuning sequences and Qwen3-Omni NPU benchmark snapshots.

Sources: [docs/conf.py:1-80]()

---

## 6. System Data Flow & Code Entity Mapping

The following diagram bridges natural language documentation concepts to concrete code entities involved in documentation link checks and validation scripts.

### Diagram: Link Enforcement Code Mapping
```mermaid
graph TD
    NLCheck[""DocumentationLinkPolicyEnforcement""]
    NLExt[""ExternalDocumentationURLsValidation""]

    CheckLinksPy[""tests.special_sanity.check_links.main()""]
    IterDocFiles[""tests.special_sanity.check_links.iter_doc_files()""]
    ExtractLinks[""tests.special_sanity.check_links.extract_links()""]
    TestDocsUrlsPy[""tests.doc.test_docs_urls.py""]
    CheckDocWorkflow[".github.workflows.check_doc_url.yml"]

    NLCheck --> CheckLinksPy
    CheckLinksPy --> IterDocFiles
    IterDocFiles --> ExtractLinks
    NLExt --> TestDocsUrlsPy
    CheckDocWorkflow --> CheckLinksPy
    CheckDocWorkflow --> TestDocsUrlsPy
```

Sources: [.github/workflows/check_doc_url.yml:1-45](), [tests/special_sanity/check_links.py:16-195]()

---

## 7. Documentation Infrastructure and Build Pipeline

The documentation repository leverages Sphinx for generation and Read the Docs for hosting.

*   **Sphinx Configuration (`docs/conf.py`)**: Configures extensions including `myst_parser` for Markdown support, `autodoc` for module inspection, `autosummary`, and `napoleon` for Google-style docstrings [docs/conf.py:30-37](). It specifies source suffixes for both `.rst` and `.md` files [docs/conf.py:55-58]() and excludes unbuilt recipe trees [docs/conf.py:74-80]().
*   **Requirements (`docs/requirements-docs.txt`)**: Specifies documentation build dependencies.
*   **Build Automation (`.readthedocs.yaml`)**: Defines the container build pipeline, Python version, and system packages required to compile the source trees into HTML outputs.

Sources: [docs/conf.py:1-80]()

---

# Page: Developer Guides

# Developer Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/recipe/data/data_specification.md](docs/recipe/data/data_specification.md)
- [docs/recipe/developer_guides/baseclusterparser_interface.md](docs/recipe/developer_guides/baseclusterparser_interface.md)
- [docs/recipe/developer_guides/extending_guide.md](docs/recipe/developer_guides/extending_guide.md)
- [docs/recipe/developer_guides/rule_extending_guide.md](docs/recipe/developer_guides/rule_extending_guide.md)
- [docs/recipe/overview/architecture.md](docs/recipe/overview/architecture.md)
- [docs/recipe/utils/mstx_preprocessing.md](docs/recipe/utils/mstx_preprocessing.md)

</details>



This page provides an overview of the extension points within the `rl-insight` recipe subsystem and introduces applied tuning case studies. It is designed for developers who wish to integrate new profiler backend parsers, implement custom validation rules, define entirely new analysis pipelines, or diagnose complex performance bottlenecks using RL-Insight tools [docs/recipe/developer_guides/extending_guide.md:7-44]().

The framework is built on a modular architecture that decouples data validation, parsing, visualization, and orchestration using registries and abstract base classes [docs/recipe/developer_guides/extending_guide.md:7-44](), [docs/recipe/overview/architecture.md:25-32]().

### Extension Points Overview

The framework provides primary layers for customization and extension:
1.  **DataRule**: Defines data contracts and validation logic for inputs and intermediate results across pipeline boundaries [docs/recipe/developer_guides/extending_guide.md:7-14]().
2.  **Parser/Visualizer**: Implements the logic for transforming raw hardware/profiler data into structured events (`EventRow`, `GmmRow`, `MemoryEventRow`) and then into visual artifacts [docs/recipe/developer_guides/extending_guide.md:16-36](), [docs/recipe/developer_guides/baseclusterparser_interface.md:42-67]() [docs/recipe/data/data_specification.md:1-189]().
3.  **Pipeline**: Orchestrates the execution flow between data checkers, parsers, and visualizers [docs/recipe/developer_guides/extending_guide.md:38-44]().

**RL-Insight Extension Architecture**
```mermaid
graph TD
    subgraph "RegistrySpace"
        PR["recipe/parser/parser.py::CLUSTER_PARSER_REGISTRY"]
        VR["recipe/visualizer/visualizer.py::CLUSTER_VISUALIZER_REGISTRY"]
        PLR["recipe/main.py::SUPPORTED_PIPELINE_TYPES"]
    end

    subgraph "LogicSpace"
        BCP["recipe/parser/parser.py::BaseClusterParser"]
        BV["recipe/visualizer/visualizer.py::BaseVisualizer"]
        OP["recipe/pipeline/offline_insight_pipeline.py::OfflineInsightPipeline"]
        DC["recipe/data/data_checker.py::DataChecker"]
    end

    subgraph "DataContractSpace"
        DE["recipe/data/data_checker.py::DataEnum"]
        VR_RULE["recipe/data/rules.py::ValidationRule"]
    end

    OP -->|calls| DC
    OP -->|orchestrates| BCP
    OP -->|orchestrates| BV
    
    BCP -.->|registers_in| PR
    BV -.->|registers_in| VR
    DC -.->|uses| DE
    DE -.->|binds| VR_RULE
```
Sources: [docs/recipe/developer_guides/extending_guide.md:7-44](), [docs/recipe/overview/architecture.md:25-32]()

---

### 1. Extending DataRules

`DataRule` instances describe the morphology and constraints of data across pipeline boundaries [docs/recipe/developer_guides/extending_guide.md:7-10](). Developers extend this layer when introducing new input formats or modifying semantic fields.

The extension process involves:
*   Adding a new identifier to `DataEnum` [docs/recipe/developer_guides/extending_guide.md:11]().
*   Implementing a `ValidationRule` subclass in `recipe/data/rules.py` by overriding `check(data)` and exposing `error_message` [docs/recipe/developer_guides/extending_guide.md:12](), [docs/recipe/developer_guides/rule_extending_guide.md:9-23]().
*   Mounting the rule in `DataChecker.rules` within `recipe/data/data_checker.py` [docs/recipe/developer_guides/extending_guide.md:12](), [docs/recipe/developer_guides/rule_extending_guide.md:32-37]().
*   Setting the `input_type` attribute on corresponding consumers to match the new `DataEnum` [docs/recipe/developer_guides/extending_guide.md:13]().

For detailed implementation steps and multi-step rule chaining patterns, see [BaseClusterParser Interface Reference and DataRule Extension](#9.2).

Sources: [docs/recipe/developer_guides/extending_guide.md:7-15](), [docs/recipe/developer_guides/rule_extending_guide.md:7-57]()

---

### 2. Extending Parsers and Visualizers

Parsers and Visualizers serve as the functional engines of `OfflineInsightPipeline` [docs/recipe/developer_guides/extending_guide.md:16-18](). 
*   **Parsers**: Inherit from `BaseClusterParser` to process backend-specific profiling artifacts into a unified `EventRow` format [docs/recipe/developer_guides/baseclusterparser_interface.md:7-21](), [docs/recipe/developer_guides/baseclusterparser_interface.md:42-49]().
*   **Visualizers**: Inherit from `BaseVisualizer` to consume structured parser outputs and produce HTML timelines, static charts, or heatmaps [docs/recipe/developer_guides/extending_guide.md:28-34]().

**System Integration Flow**
```mermaid
graph LR
    subgraph "ParserImplementation"
        CP["recipe/parser/parser.py::BaseClusterParser"] -->|register_cluster_parser| PREG["recipe/parser/parser.py::CLUSTER_PARSER_REGISTRY"]
        CP -->|implements| BCP_RUN["recipe/parser/parser.py::BaseClusterParser.run"]
    end

    subgraph "VisualizerImplementation"
        CV["recipe/visualizer/visualizer.py::BaseVisualizer"] -->|register_cluster_visualizer| VREG["recipe/visualizer/visualizer.py::CLUSTER_VISUALIZER_REGISTRY"]
        CV -->|implements| BV_RUN["recipe/visualizer/visualizer.py::BaseVisualizer.run"]
    end

    PREG --> Main["recipe/main.py"]
    VREG --> Main
```
Sources: [docs/recipe/developer_guides/extending_guide.md:16-36](), [docs/recipe/developer_guides/baseclusterparser_interface.md:9-21]()

For step-by-step guides on implementing the `BaseClusterParser` execution lifecycle (`allocate_prof_data` and `parse_analysis_data`) or `BaseVisualizer`, see [Extending Parsers, Visualizers, and Pipelines](#9.1).

Sources: [docs/recipe/developer_guides/extending_guide.md:16-36](), [docs/recipe/developer_guides/baseclusterparser_interface.md:1-67]()

---

### 3. Extending Pipelines

Pipelines define high-level execution flows and manage parser-visualizer bindings [docs/recipe/developer_guides/extending_guide.md:38-40](). Developers create custom pipelines when introducing alternative execution paradigms, such as custom preprocessing stages or streaming multi-process steps [docs/recipe/developer_guides/extending_guide.md:38-40]().

Custom pipelines must implement `__init__(self, config)` and `run(self)` and register themselves within `SUPPORTED_PIPELINE_TYPES` [docs/recipe/developer_guides/extending_guide.md:42-43]().

For implementation details and configuration bindings, see [Extending Parsers, Visualizers, and Pipelines](#9.1).

Sources: [docs/recipe/developer_guides/extending_guide.md:38-44]()

---

### 4. Applied Tuning Case Studies

RL-Insight includes detailed applied tuning tutorials that demonstrate how timeline analysis and dashboard metrics are leveraged in real-world reinforcement learning deployments:
- **Async Mode Tuning**: Diagnosing and tuning asynchronous rollout/training overlap using timeline visualizations [docs/tuning_case/async_mode_tuning_tutorial.md]() (see [Async Mode Tuning Case Study](#9.3)).
- **Multimodal Model Tuning**: Analyzing throughput, memory bottlenecks, KV-cache utilization, and FSDP OOM errors for multimodal workloads like Qwen3-Omni on NPU hardware [docs/tuning_case/multimodal_model_tuning_using_rl_insight.md]() (see [Multimodal Model Tuning Case Study](#9.4)).

Sources: [docs/recipe/developer_guides/extending_guide.md:1-44]()

---

### Child Pages
- [Extending Parsers, Visualizers, and Pipelines](#9.1) — Documents the four-step process for extending `DataRule` (add `DataEnum` value, mount `ValidationRule` in `DataChecker.rules`, set `input_type`, update `data_specification.md`), and the registration patterns for new `Parser`, `Visualizer`, and `Pipeline` implementations using `GmmParser` and `MemoryClusterParser` as examples.
- [BaseClusterParser Interface Reference and DataRule Extension](#9.2) — Provides the full contract for `BaseClusterParser` (lifecycle, `allocate_prof_data` and `parse_analysis_data` inputs/outputs, `EventRow` requirements) and detailed instructions for implementing and chaining `ValidationRule` objects within `DataChecker`.
- [Async Mode Tuning Case Study](#9.3) — Walks through how RL-Insight timelines and dashboards are used to diagnose and tune asynchronous rollout/training overlap.
- [Multimodal Model Tuning Case Study](#9.4) — Walks through Qwen3-Omni on NPU deployment comparisons, throughput/memory/KV-cache diagnostics, FSDP OOM and bookkeeping errors.

Sources: [docs/recipe/developer_guides/extending_guide.md:1-44](), [docs/recipe/developer_guides/baseclusterparser_interface.md:1-67]()

---

# Page: Extending Parsers, Visualizers, and Pipelines

# Extending Parsers, Visualizers, and Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/recipe/data/data_specification.md](docs/recipe/data/data_specification.md)
- [docs/recipe/developer_guides/baseclusterparser_interface.md](docs/recipe/developer_guides/baseclusterparser_interface.md)
- [docs/recipe/developer_guides/extending_guide.md](docs/recipe/developer_guides/extending_guide.md)
- [docs/recipe/developer_guides/rule_extending_guide.md](docs/recipe/developer_guides/rule_extending_guide.md)
- [docs/recipe/overview/architecture.md](docs/recipe/overview/architecture.md)
- [docs/recipe/utils/mstx_preprocessing.md](docs/recipe/utils/mstx_preprocessing.md)
- [recipe/visualizer/__init__.py](recipe/visualizer/__init__.py)

</details>



This page provides a technical guide for extending the RL-Insight framework. It covers the process for adding new data validation rules, implementing custom parsers and visualizer components using the registry pattern, and orchestrating them within custom offline insight pipelines, using `GmmParser`, `GmmVisualizer`, and `MemoryClusterParser` as concrete architectural references [docs/recipe/developer_guides/extending_guide.md:7-44]().

## 1. Overview of Extension Points

RL-Insight is structured as a modular pipeline where data validation, profile parsing, and visualization generation are completely decoupled. Developers can extend the system across three primary architectural tiers:

1.  **Data Layer (`DataRule`)**: Adding new `DataEnum` identifiers and `ValidationRule` implementations to support custom file formats or modified event schemas [docs/recipe/developer_guides/extending_guide.md:7-15]().
2.  **Component Layer (`Parser` & `Visualizer`)**: Implementing new subclasses inheriting from `BaseClusterParser` or `BaseVisualizer`, registered dynamically via global registries [docs/recipe/developer_guides/extending_guide.md:16-36]().
3.  **Pipeline Layer (`Pipeline`)**: Creating new `OfflineInsightPipeline` variants to execute custom processing topologies, multi-stage transformations, or specialised file collection sequences [docs/recipe/developer_guides/extending_guide.md:38-44]().

### System Interlocking Diagram

Title: "Extension Points Architecture"

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Input["RawProfilerData"]
        Rules["ValidationRules"]
        Output["InteractiveTimelineOrHeatmap"]
    end

    subgraph "CodeEntitySpace"
        DC["DataChecker"]
        DE["DataEnum"]
        BCP["BaseClusterParser"]
        BV["BaseVisualizer"]
        OIP["OfflineInsightPipeline"]
        
        OIP -- "uses" --> DC
        OIP -- "orchestrates" --> BCP
        OIP -- "orchestrates" --> BV
        BCP -- "defines" --> DE_IN["input_type"]
        BV -- "defines" --> DE_OUT["input_type"]
        DC -- "validates via" --> DE
    end

    Input --> OIP
    Rules --> DC
    OIP --> Output
```
Sources: [docs/recipe/developer_guides/extending_guide.md:7-44](), [docs/recipe/overview/architecture.md:25-32]()

---

## 2. Extending DataRules

Extending the data validation layer is required when introducing a new parser that consumes a novel schema or an artifact format with specific required keys. Data rules are implemented by inheriting from `ValidationRule` in `recipe/data/rules.py` and registering them via `DataChecker` [docs/recipe/developer_guides/rule_extending_guide.md:9-16]().

### Implementation Steps
1.  **Add DataEnum**: Define a new entry in `DataEnum` (e.g., `ASCEND_MEMORY`, `GMM_DATA`, or `VERL_LOG`) where string values align with CLI parameters [docs/recipe/developer_guides/extending_guide.md:11-11]().
2.  **Mount ValidationRule**: In `DataChecker.rules`, map the new `DataEnum` to a list of `ValidationRule` subclasses, ensuring both `check()` and `error_message` are implemented [docs/recipe/developer_guides/extending_guide.md:12-12](), [docs/recipe/developer_guides/rule_extending_guide.md:17-30]().
3.  **Set input_type**: Update the `input_type` class attribute in your custom **Parser** or **Visualizer** to reference the newly created `DataEnum` [docs/recipe/developer_guides/extending_guide.md:13-13]().
4.  **Document Data Spec**: Update `docs/recipe/data/data_specification.md` to formally document the expected data morphology [docs/recipe/developer_guides/extending_guide.md:14-14]().

Sources: [docs/recipe/developer_guides/extending_guide.md:7-15](), [docs/recipe/developer_guides/rule_extending_guide.md:9-57]()

---

## 3. Extending Parsers and Visualizers

The component layer employs a registry pattern allowing the execution pipeline to dynamically resolve and instantiate classes from string config identifiers.

### Adding a New Parser
A parser transforms raw cluster profiler outputs into standardized record sets (e.g., `EventRow`, `GmmRow`, or `MemoryEventRow`).

1.  **Inherit**: Create a new module (e.g., `recipe/parser/my_parser.py`) inheriting from `BaseClusterParser` [docs/recipe/developer_guides/extending_guide.md:22-23]().
2.  **Implement**: Implement the mandatory `run()` workflow, incorporating `allocate_prof_data()`, mapping, and `reducer_func()` steps [docs/recipe/developer_guides/extending_guide.md:23-23](), [docs/recipe/developer_guides/baseclusterparser_interface.md:9-21]().
    *   `allocate_prof_data()`: Takes the root profiling data path, scans the directory, identifies data locations for each rank, and organizes them into a list of `DataMap` objects. Each `DataMap` must contain `rank_id`, `role`, and `profiler_data_path` [docs/recipe/developer_guides/baseclusterparser_interface.md:24-39](). For example, for Torch Profiler data, this would involve scanning `<profile-data-path>/<role>/prof_*.json.gz` [docs/recipe/data/data_specification.md:15-18]().
    *   `parse_analysis_data()`: This method is implemented by the concrete parser subclass. It receives the `profiler_data_path`, `rank_id`, and `role` for a single rank. It reads the profiling data, extracts event information according to the parser's data format, converts event times to milliseconds, and returns a list of `EventRow` objects. Each `EventRow` must include `name`, `role`, `domain`, `start_time_ms`, `end_time_ms`, `duration_ms`, `rank_id`, and `tid` [docs/recipe/developer_guides/baseclusterparser_interface.md:41-67]().
3.  **Register**: Annotate the class with `@register_cluster_parser("<name>")` so `get_cluster_parser_cls("<name>")` resolves it correctly [docs/recipe/developer_guides/extending_guide.md:24-24]().
4.  **Configure**: Add corresponding parser configuration fields to `ParserConfig` dataclasses in `recipe/config/config.py` [docs/recipe/developer_guides/extending_guide.md:25-25]().

### Adding a New Visualizer
A visualizer consumes intermediate parsed data structures to render final artifacts (HTML reports, PNG heatmaps, or interactive timelines).

1.  **Inherit**: Create a module (e.g., `recipe/visualizer/my_visualizer.py`) inheriting from `BaseVisualizer` [docs/recipe/developer_guides/extending_guide.md:30-31]().
2.  **Implement**: Implement the `run()` method to process records and write out the visual artifact [docs/recipe/developer_guides/extending_guide.md:31-31]().
3.  **Register**: Apply the `@register_cluster_visualizer("<name>")` decorator [docs/recipe/developer_guides/extending_guide.md:32-32]().
4.  **Configure**: Append configuration fields in the appropriate `VisualizerConfig` dataclass within `recipe/config/config.py` [docs/recipe/developer_guides/extending_guide.md:33-33]().

### Parser and Visualizer Registration Architecture

Title: "Component Registry and Inheritance Hierarchy"

```mermaid
classDiagram
    class BaseClusterParser {
        <<abstract>>
        +input_type: DataEnum
        +run(input_data)
        +allocate_prof_data(input_path)
        +parse_analysis_data(path, rank, role)
    }
    class BaseVisualizer {
        <<abstract>>
        +input_type: DataEnum
        +run(data)
    }
    class CLUSTER_PARSER_REGISTRY {
        +dict[str, type]
    }
    class CLUSTER_VISUALIZER_REGISTRY {
        +dict[str, type]
    }

    BaseClusterParser <|-- GmmParser
    BaseClusterParser <|-- MemoryClusterParser
    BaseClusterParser ..> CLUSTER_PARSER_REGISTRY : "registered via @register_cluster_parser"
    BaseVisualizer <|-- GmmVisualizer
    BaseVisualizer <|-- MemoryVisualizer
    BaseVisualizer ..> CLUSTER_VISUALIZER_REGISTRY : "registered via @register_cluster_visualizer"
```
Sources: [docs/recipe/developer_guides/extending_guide.md:16-36](), [recipe/visualizer/__init__.py:15-22]()

---

## 4. Extending Pipelines and Worked Examples

Pipelines dictate high-level control flow. Create a custom pipeline when standard parser-to-visualizer execution sequences are insufficient (e.g., multi-stage data staging or integrating online streaming steps).

### Implementation Steps
1.  **Implement Pipeline Class**: Create a class in `recipe/pipeline/` implementing `__init__(self, config)` and `run(self)`, orchestrating `DataChecker`, parser resolution via `get_cluster_parser_cls`, and visualizer resolution via `get_cluster_visualizer_cls` [docs/recipe/developer_guides/extending_guide.md:42-42]().
2.  **Register Pipeline**: Register the new type in `PipelineConfig.type` defaults or within preset YAML files [docs/recipe/developer_guides/extending_guide.md:43-43]().
3.  **Update ConfigLoader**: Add any new preset configurations to `ConfigLoader.SUPPORTED_PRESETS` in `recipe/config/config_loader.py` [docs/recipe/developer_guides/extending_guide.md:43-43]().
4.  **Sync Components**: Ensure dependent data rules, parsers, and visualizers are synchronized with the pipeline's data contract [docs/recipe/developer_guides/extending_guide.md:44-44]().

### Worked Examples
*   **GmmParser / GmmVisualizer**: Extends the parser to ingest PyTorch tensor dumps (`*group_list.pt`) and uses `GmmVisualizer` to compile actor update phase load distributions into matrix heatmaps [docs/recipe/developer_guides/extending_guide.md:36-36](). The `GmmParser` recursively searches for `group_list.pt` files within `dump_tensor_data` directories, extracting `step_{integer}` and `rank{integer}` from the path [docs/recipe/data/data_specification.md:230-236]().
*   **MemoryClusterParser / MemoryVisualizer**: Implements operator memory consumption profiling with ASCEND operator memory CSVs and trace logs, rendered via interactive multi-panel HTML timelines [docs/recipe/developer_guides/extending_guide.md:36-44](), orchestrated by `OfflineInsightPipeline` [recipe/pipeline/offline_insight_pipeline.py:22-57]().
*   **MSTX Preprocessing**: The `mstx_preprocessing.py` utility demonstrates a pre-processing step that can be integrated into a pipeline. It takes a profiling data root directory and calls `torch_npu.profiler.profiler.analyse` on subdirectories to generate `trace_view.json` files, which are then consumed by `MstxClusterParser` [docs/recipe/utils/mstx_preprocessing.md:9-10](). This utility checks for the existence of `ASCEND_PROFILER_OUTPUT` to avoid re-processing already analyzed data [docs/recipe/utils/mstx_preprocessing.md:50-51]().

Sources: [docs/recipe/developer_guides/extending_guide.md:38-44](), [recipe/pipeline/offline_insight_pipeline.py:22-57](), [docs/recipe/data/data_specification.md:230-236](), [docs/recipe/utils/mstx_preprocessing.md:9-10](), [docs/recipe/utils/mstx_preprocessing.md:50-51]()

---

# Page: BaseClusterParser Interface Reference and DataRule Extension

# BaseClusterParser Interface Reference and DataRule Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/recipe/data/data_specification.md](docs/recipe/data/data_specification.md)
- [docs/recipe/developer_guides/baseclusterparser_interface.md](docs/recipe/developer_guides/baseclusterparser_interface.md)
- [docs/recipe/developer_guides/extending_guide.md](docs/recipe/developer_guides/extending_guide.md)
- [docs/recipe/developer_guides/memory_guide.md](docs/recipe/developer_guides/memory_guide.md)
- [docs/recipe/developer_guides/rule_extending_guide.md](docs/recipe/developer_guides/rule_extending_guide.md)
- [docs/recipe/overview/architecture.md](docs/recipe/overview/architecture.md)
- [docs/recipe/overview/memory_quickstart.md](docs/recipe/overview/memory_quickstart.md)
- [docs/recipe/utils/mstx_preprocessing.md](docs/recipe/utils/mstx_preprocessing.md)
- [recipe/data/data_checker.py](recipe/data/data_checker.py)
- [recipe/data/rules.py](recipe/data/rules.py)
- [recipe/visualizer/memory_template.html](recipe/visualizer/memory_template.html)
- [recipe/visualizer/memory_visualizer.py](recipe/visualizer/memory_visualizer.py)

</details>



## 1. Overview and Scope

This page provides a technical reference for core extension interfaces in RL-Insight: the `BaseClusterParser` contract for implementing new profiler backends and the `ValidationRule` system for enforcing data integrity, illustrated via the Memory Parser implementation.

Sources: [docs/recipe/developer_guides/baseclusterparser_interface.md:1-8](), [docs/recipe/developer_guides/rule_extending_guide.md:1-11](), [docs/recipe/developer_guides/memory_guide.md:5-13]()

---

## 2. BaseClusterParser Interface Reference

The `BaseClusterParser` is the abstract base class for all cluster-level parsers defined in `recipe/parser/parser.py`. It implements a Map-Reduce execution model to process profiling data from multiple ranks in parallel using a `ProcessPoolExecutor`.

Sources: [recipe/parser/parser.py:41-191](), [docs/recipe/developer_guides/baseclusterparser_interface.md:9-21]()

### 2.1. Execution Lifecycle (`run`)

The `run()` method defines a unified lifecycle for all parsers. Subclasses primarily implement data discovery and single-rank parsing logic.

| Step | Function | Description |
| :--- | :--- | :--- |
| 1 | `allocate_prof_data(input_data)` | Scans the input directory and returns a list of `DataMap` objects [docs/recipe/developer_guides/baseclusterparser_interface.md:13-13](). |
| 2 | `mapper_func(_data_maps)` | Orchestrates parallel execution of `_mapper_func` across CPU cores [docs/recipe/developer_guides/baseclusterparser_interface.md:15-15](). |
| 3 | `_mapper_func(data_map)` | Wrapper that extracts rank metadata and calls `parse_analysis_data`. |
| 4 | `parse_analysis_data(...)` | **(Abstract)** Implementation of single-rank profiler file parsing [docs/recipe/developer_guides/baseclusterparser_interface.md:17-17](). |
| 5 | `reducer_func(mapper_res)` | Flattens and sorts results from all ranks into a single `pd.DataFrame` [docs/recipe/developer_guides/baseclusterparser_interface.md:19-19](). |

Sources: [recipe/parser/parser.py:41-191](), [docs/recipe/developer_guides/baseclusterparser_interface.md:9-21]()

### 2.2. Data Flow Architecture

Title: Parser Data Flow (Natural Language to Code Entity)
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["ProfilerDirectory"]
        B["RankMetadata"]
        C["IndividualTraceFiles"]
        D["UnifiedTimelineData"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        A --> E["allocate_prof_data()"]
        E --> F["list[DataMap]"]
        F --> G["mapper_func()"]
        G --> H["ProcessPoolExecutor"]
        H --> I["parse_analysis_data()"]
        I --> J["list[dict[str, Any]]"]
        J --> K["reducer_func()"]
        K --> L["self.events_summary"]
    end
```
Sources: [recipe/parser/parser.py:41-191](), [docs/recipe/developer_guides/baseclusterparser_interface.md:23-67]()

### 2.3. Key Interface Contracts

#### allocate_prof_data(input_path: str) -> list[DataMap]
Scans the `input_path` and identifies all available ranks.
*   **Input**: Root directory string (`input_data`), e.g., `<profile-data-path>/` [docs/recipe/developer_guides/baseclusterparser_interface.md:32-33](), [docs/recipe/data/data_specification.md:15-17]().
*   **Output**: List of `DataMap` TypedDict objects containing:
    *   `rank_id` (int): Unique rank identifier [docs/recipe/developer_guides/baseclusterparser_interface.md:36-36]().
    *   `role` (str): Task role (e.g., 'rollout', 'actor', 'critic') [docs/recipe/developer_guides/baseclusterparser_interface.md:37-37]().
    *   `profiler_data_path` (str): Path to rank's profiler file or directory [docs/recipe/developer_guides/baseclusterparser_interface.md:38-38]().

#### parse_analysis_data(profiler_data_path, rank_id, role) -> list[dict[str, Any]]
Performs parsing of a single rank's file.
*   **Requirements**:
    *   Convert all time units to **milliseconds** [docs/recipe/developer_guides/baseclusterparser_interface.md:47-47]().
    *   Return a list of dictionaries representing event rows [docs/recipe/developer_guides/baseclusterparser_interface.md:59-67]().
    *   Standard timeline parsers output follows `EventRow` (`name`, `role`, `domain`, `start_time_ms`, `end_time_ms`, `duration_ms`, `rank_id`, `tid`) [docs/recipe/developer_guides/baseclusterparser_interface.md:59-67]().
    *   Memory parsers output follows `MemoryEventRow` (`name`, `role`, `rank_id`, `call_stack`, `call_stack_top`, `size_kb`, `start_time_ms`, `duration_ms`, `total_allocated_mb`, `total_reserved_mb`, `total_active_mb`, `device_type`) [docs/recipe/developer_guides/memory_guide.md:110-127]().

Sources: [docs/recipe/developer_guides/baseclusterparser_interface.md:40-67](), [docs/recipe/developer_guides/memory_guide.md:109-127](), [docs/recipe/data/data_specification.md:15-17]()

---

## 3. DataRule Extension and Rule Chaining Guide

The `ValidationRule` system allows developers to add custom checks (file existence, JSON schema validation) running before and after pipeline execution.

Sources: [docs/recipe/developer_guides/rule_extending_guide.md:5-11]()

### 3.1. Implementing a ValidationRule
Inherit from `ValidationRule` (`recipe/data/rules.py`) and implement `check()` and `error_message`.

Title: ValidationRule Inheritance Hierarchy (Natural Language to Code Entity)
```mermaid
classDiagram
    class ValidationRule {
        <<abstract>>
        +_error_message: str
        +check(data) bool*
        +error_message() str
    }
    class PathExistsRule {
        +check(data) bool
    }
    class MstxJsonFileExistsRule {
        +check(data) bool
    }
    class MstxJsonFieldValidRule {
        +check(data) bool
    }
    ValidationRule <|-- PathExistsRule
    ValidationRule <|-- MstxJsonFileExistsRule
    ValidationRule <|-- MstxJsonFieldValidRule
```
Sources: [recipe/data/rules.py:46-132](), [docs/recipe/developer_guides/rule_extending_guide.md:12-31]()

### 3.2. Registration and Chaining
Rules are registered in `DataChecker.rules` by mapping a `DataEnum` value to a rule list.

**The Chain Pattern:**
1.  **PathExistsRule**: Verifies root directory existence [recipe/data/rules.py:61-76]().
2.  **FileExistsRule**: Verifies required files exist (`MstxJsonFileExistsRule` checks for `trace_view.json` and `profiler_info_*.json`) [recipe/data/rules.py:79-132](), [docs/recipe/data/data_specification.md:103-106]().
3.  **FieldValidRule**: Verifies internal file contents (`MstxJsonFieldValidRule` checks JSON format and required keys like `ph`, `name`, `pid`, `tid`) [recipe/data/rules.py:134-210](), [docs/recipe/data/data_specification.md:112-113]().

**Registration Steps:**
1.  **Add Enum**: Add member to `DataEnum` in `recipe/data/data_checker.py` [recipe/data/data_checker.py:43-59](), [docs/recipe/developer_guides/rule_extending_guide.md:38-41]().
2.  **Bind Rules**: Associate new Enum with rule instances in `DataChecker.rules` [recipe/data/data_checker.py:64-98](), [docs/recipe/developer_guides/rule_extending_guide.md:42-57]().

| Component | Role |
| :--- | :--- |
| **Base Class** | `ValidationRule` [recipe/data/rules.py:46-59]() |
| **Data Type Registry** | `DataEnum` [recipe/data/data_checker.py:43-59]() |
| **Rule Registry** | `DataChecker.rules` [recipe/data/data_checker.py:64-98]() |

Sources: [recipe/data/data_checker.py:43-98](), [recipe/data/rules.py:46-210](), [docs/recipe/developer_guides/rule_extending_guide.md:32-57](), [docs/recipe/data/data_specification.md:103-113]()

### 3.3. Memory Parser Worked Example
The Memory Parser (`MemoryClusterParser`) serves as a reference for complex extensions. Registered as `"memory"` with input type `DataEnum.ASCEND_MEMORY` and output type `DataEnum.MEMORY_SUMMARY`.

Title: Memory Parser Data Flow
```mermaid
graph TD
    A["InputData_ASCEND_MEMORY"] --> B["DataChecker_Validation"]
    B --> C["MemoryClusterParser"]

    C --> C1["allocate_prof_data()"]
    C1 --> C2["mapper_func()"]
    C2 --> C3["parse_analysis_data()"]
    C3 --> C3a["_build_call_stack_index()"]
    C3a --> C3b["trace_view.json"]
    C3 --> C3c["_parse_operator_memory()"]
    C3c --> C3d["operator_memory.csv"]
    C3c --> C3e["_match_call_stack()"]
    C3 --> C4["reducer_func()"]

    C4 --> D["OutputData_MEMORY_SUMMARY"]
    D --> D1["DataChecker_Validation"]
    D1 --> D2["ParserOutputValidatorRule"]
    D1 --> D3["MemoryContentRule"]
    D --> E["MemoryVisualizer"]
    E --> E1["generate_memory_timeline()"]
    E1 --> F["HTML_and_detail_data_js"]
```
Sources: [docs/recipe/developer_guides/memory_guide.md:25-54]()

Key implementation aspects:
*   **Input Requirements**: Requires `operator_memory.csv` and `trace_view.json`, plus `profiler_info_*.json` and `profiler_metadata.json` (`discrete=True`) [docs/recipe/overview/memory_quickstart.md:59-65]().
*   **Preprocessing**: `mstx_preprocessing` generates `trace_view.json` [docs/recipe/overview/memory_quickstart.md:88-95](), [docs/recipe/utils/mstx_preprocessing.md:9-14]().
*   **Streaming Parsing**: Uses `ijson` in `_build_call_stack_index` [docs/recipe/developer_guides/memory_guide.md:185-191](), [recipe/parser/memory_parser.py:114-116]().
*   **Data Association**: Binary search matching on operator name and timestamp (`ts <= allocation_time`) [docs/recipe/developer_guides/memory_guide.md:193-210](), [recipe/parser/memory_parser.py:102-106](), [docs/recipe/overview/memory_quickstart.md:203-209]().
*   **Custom Schema**: Produces `MemoryEventRow` with fields like `size_kb`, `total_allocated_mb`, `call_stack_top` [docs/recipe/developer_guides/memory_guide.md:109-127](), [recipe/utils/schema.py:110-123]().
*   **Visualizer**: `MemoryVisualizer` generates dual-chart interactive HTML using `memory_template.html` [docs/recipe/developer_guides/memory_guide.md:74-81](), [recipe/visualizer/memory_visualizer.py:33-34](), [recipe/visualizer/memory_template.html:1-774]().
*   **Validation Rules**: Uses `ParserOutputValidatorRule` and `MemoryContentRule` [recipe/data/data_checker.py:88-96]().

Sources: [docs/recipe/developer_guides/memory_guide.md:5-81](), [docs/recipe/developer_guides/memory_guide.md:153-210](), [recipe/data/data_checker.py:88-96](), [recipe/parser/memory_parser.py:33-125](), [recipe/utils/schema.py:110-123](), [recipe/visualizer/memory_visualizer.py:33-34](), [recipe/visualizer/memory_template.html:1-774](), [docs/recipe/overview/memory_quickstart.md:31-32](), [docs/recipe/overview/memory_quickstart.md:59-65](), [docs/recipe/overview/memory_quickstart.md:88-95](), [docs/recipe/overview/memory_quickstart.md:170-172](), [docs/recipe/overview/memory_quickstart.md:203-209](), [docs/recipe/developer_guides/memory_guide.md:90-99](), [docs/recipe/developer_guides/memory_guide.md:131-132](), [docs/recipe/utils/mstx_preprocessing.md:9-14]()

---

# Page: Async Mode Tuning Case Study

# Async Mode Tuning Case Study

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/doc/async_mode_tuning/image1.png](assets/doc/async_mode_tuning/image1.png)
- [assets/doc/async_mode_tuning/image10.png](assets/doc/async_mode_tuning/image10.png)
- [assets/doc/async_mode_tuning/image11.png](assets/doc/async_mode_tuning/image11.png)
- [assets/doc/async_mode_tuning/image15.png](assets/doc/async_mode_tuning/image15.png)
- [assets/doc/async_mode_tuning/image16.png](assets/doc/async_mode_tuning/image16.png)
- [assets/doc/async_mode_tuning/image17.jpg](assets/doc/async_mode_tuning/image17.jpg)
- [assets/doc/async_mode_tuning/image18.png](assets/doc/async_mode_tuning/image18.png)

</details>



## Purpose and Scope

This case study explains how to use RL-Insight timelines and dashboards to diagnose asynchronous rollout/training overlap and guide performance tuning. It covers three execution modes—`separate async`, `fully async`, and `colocate async`—and emphasizes measuring system throughput alongside training quality. [docs/tuning_case/async_mode_tuning_tutorial.md:1-7]()

Sources: `docs/tuning_case/async_mode_tuning_tutorial.md`

## Tuning Objective: Overlap Without Losing Quality

Asynchronous training aims to overlap Trainer and Rollouter workloads so each component utilizes computing cycles when the other would otherwise be idle. The tuning workflow addresses three primary failure patterns:

- **Rollouter bubbles:** Rollouters complete inference for available samples and wait for prompts after the Trainer finishes an actor weight update.
- **Trainer bubbles:** The Trainer waits for Rollouters to generate and enqueue training samples.
- **Quality degradation:** Excessive off-policy training parameters can induce reward variance or training bias.

Timelines serve as diagnostic tools rather than mere utilization displays, exposing active/idle intervals, periods of inactivity, and periodicity. [docs/tuning_case/async_mode_tuning_tutorial.md:9-17]()

Sources: `docs/tuning_case/async_mode_tuning_tutorial.md`

### Signals to Inspect Together

| Signal group | What to inspect | Diagnostic purpose |
|---|---|---|
| Timeline | Active Trainer/Rollouter intervals, parameter versions, and validation intervals | Locate idle time and identify periodic bubbles. [docs/tuning_case/async_mode_tuning_tutorial.md:18-22]() |
| Rollout load | Requests per replica, `running request`, scheduler state, and cache utilization | Detect uneven request distribution and idle inference ranks. [docs/tuning_case/async_mode_tuning_tutorial.md:18-23]() |
| Training load | Mini-batch execution time, training memory, and `timing_s/gen` | Assess training-side load; in `fully async`, `timing_s/gen` reflects time the Trainer waits for samples. [docs/tuning_case/async_mode_tuning_tutorial.md:18-24]() |
| Data distribution | Input and output sequence-length distributions | Check whether long-tail sequences create imbalance across replicas and ranks. [docs/tuning_case/async_mode_tuning_tutorial.md:18-25]() |
| Training quality | Reward, accuracy, staleness, and RS/IS metrics | Check whether a throughput change carries an unacceptable quality cost. [docs/tuning_case/async_mode_tuning_tutorial.md:18-26]() |

Sources: `docs/tuning_case/async_mode_tuning_tutorial.md`

### Diagnostic Loop: From Timeline to Controlled Experiment

**Diagram: Diagnostic Loop and Action Mapping**
```mermaid
flowchart TD
    Observe["Inspect timeline and dashboards"] --> Classify["Classify idle side and timing pattern"]
    Classify --> Rollouter["Rollouter bubble"]
    Classify --> Trainer["Trainer bubble"]
    Classify --> Validation["Trainer idle during validation"]
    Classify --> Imbalance["Replica or rank imbalance"]
    Classify --> Quality["Reward volatility or quality change"]
    Rollouter --> ActionA["Check rollout resources and staleness"]
    Trainer --> ActionB["Check rollout capacity, token limit, and staleness"]
    Validation --> ActionC["Evaluate use_trainer_do_validate"]
    Imbalance --> ActionD["Check sequence lengths, replica count, and assignment"]
    Quality --> ActionE["Revisit staleness and RS/IS"]
    ActionA --> Experiment["Change one variable class"]
    ActionB --> Experiment
    ActionC --> Experiment
    ActionD --> Experiment
    ActionE --> Experiment
    Experiment --> Compare["Compare steady-state throughput, timeline, and quality"]
```
Sources: `docs/tuning_case/async_mode_tuning_tutorial.md`

## Async Modes and Tuning Knobs

The three modes differ in resource allocation strategies and governing control parameters. Parameter names may vary across versions; the parameters below reflect the tutorial experiment environment. [docs/tuning_case/async_mode_tuning_tutorial.md:28-37]()

| Mode | Resource layout | Main trade-off | Primary knobs named in the tutorial |
|---|---|---|---|
| `separate async` | Training and rollout use dedicated devices; Rollouters use an independent resource pool, while the Trainer uses Hybrid Engines. | Match Trainer sample consumption to Rollouter sample generation; Hybrid Engine switching adds execution complexity. | Trainer/Rollouter resource ratio, `warm_up_batch`, enable switch, `adaptive_switch_threshold`. [docs/tuning_case/async_mode_tuning_tutorial.md:30-33]() |
| `fully async` | Training and rollout use separate devices; Rollouters have an independent pool, and Hybrid Engines can participate in inference during validation. | Balance sample generation rates against staleness bounds. | Trainer/Rollouter resource ratio, `staleness_threshold`. [docs/tuning_case/async_mode_tuning_tutorial.md:30-34]() |
| `colocate async` | Training and rollout share devices and execute sequentially. | Sequential resource sharing limits parallel overlap potential. | `warm_up_batch`. [docs/tuning_case/async_mode_tuning_tutorial.md:30-34]() |

Sources: `docs/tuning_case/async_mode_tuning_tutorial.md`

### Bridging Natural-Language Modes to Code Entities

This diagram maps natural-language configuration concepts to the underlying initialization functions and parameter names.

**Diagram: Mode Configuration to Code Entities**
```mermaid
flowchart LR
    Separate["separate_async"] --> Setup["_setup()"]
    Separate --> Standalone["init_standalone()"]
    Separate --> Warmup["warm_up_batch"]
    Separate --> Adaptive["adaptive_switch_threshold"]
    Fully["fully_async"] --> Staleness["staleness_threshold"]
    Fully --> Sync["parameter_sync_step"]
    Colocate["colocate_async"] --> Warmup
    Separate --> Validate["use_trainer_do_validate"]
```
Sources: `docs/tuning_case/async_mode_tuning_tutorial.md`

## Establish a Baseline Before Tuning

Keep the model architecture, dataset, total device count, and core training hyperparameters fixed. Record at least:

- End-to-end throughput.
- Trainer and Rollouter device counts.
- Train batch size, PPO mini-batch size, and PPO maximum token limits.
- `parameter_sync_step`, `warm_up_batch`, and staleness tolerances.
- Validation frequency.
- Reward and accuracy curves. [docs/tuning_case/async_mode_tuning_tutorial.md:39-52]()

Sources: `docs/tuning_case/async_mode_tuning_tutorial.md`

## Locate Bottlenecks from the Timeline

Use the timeline to identify whether the Trainer or Rollouter is waiting, then verify via associated metric signals. [docs/tuning_case/async_mode_tuning_tutorial.md:54-62]()

| Timeline or dashboard observation | Likely explanation | First action |
|---|---|---|
| Rollouters idle while the Trainer continues updating | Excess inference resources or an overly strict staleness limit | In `separate async`, reduce Rollouters; in `fully async`, first evaluate higher staleness. [docs/tuning_case/async_mode_tuning_tutorial.md:54-59]() |
| Trainer periodically waits for samples | Insufficient rollout throughput, or too few consumable samples within a parameter-sync interval | Increase effective rollout capacity, raise `ppo_max_token_len_per_gpu`, or adjust staleness. [docs/tuning_case/async_mode_tuning_tutorial.md:54-60]() |
| Trainer idle during validation | Trainer does not participate in validation rollout | Evaluate `use_trainer_do_validate`. [docs/tuning_case/async_mode_tuning_tutorial.md:54-60]() |
| Some replicas or ranks idle | Uneven sequence lengths, indivisible request counts, or scheduling tails | Check sequence lengths, replica count, and request assignment. [docs/tuning_case/async_mode_tuning_tutorial.md:54-61]() |
| Reward becomes more volatile as staleness increases | Greater off-policy severity | Reduce staleness or revise the RS/IS strategy. [docs/tuning_case/async_mode_tuning_tutorial.md:54-62]() |

The metric catalog defines concrete timing metrics: `rl_insight_monitor_timing_s_gen` tracks rollout generation duration, while `rl_insight_monitor_timing_s_step` tracks complete training step duration. [docs/monitor/metric-name-catalog.md:24-41]()

Sources: `docs/tuning_case/async_mode_tuning_tutorial.md`; `docs/monitor/metric-name-catalog.md`

### Bridging Observations to Code Metrics and Tuning Knobs

This diagram maps diagnostic observations to specific metric identifiers and code parameters.

**Diagram: Diagnostic Observations to Code Metrics**
```mermaid
flowchart TD
    TrainerWait["Trainer waits for samples"] --> Timing["timing_s/gen"]
    Timing --> Metric["rl_insight_monitor_timing_s_gen"]
    TrainerWait --> TokenLimit["ppo_max_token_len_per_gpu"]
    TrainerWait --> Staleness["staleness_threshold"]
    RollouterIdle["Rollouter idle"] --> ResourceRatio["Trainer/Rollouter resource ratio"]
    RollouterIdle --> Staleness
    ValidationIdle["Trainer idle during validation"] --> Validate["use_trainer_do_validate"]
    RankIdle["Replica or rank idle"] --> SequenceLengths["Input and output sequence lengths"]
    RankIdle --> Assignment["Request assignment logic"]
    Quality["Reward volatility"] --> Reward["Reward and accuracy metrics"]
    Quality --> RSIS["RS/IS metrics"]
```
Sources: `docs/tuning_case/async_mode_tuning_tutorial.md`; `docs/monitor/metric-name-catalog.md`

## Separate Async: Distinguish Hybrid Engines from Standalone Rollouters

The tutorial outlines this initialization sequence for separate-async mode:

1. Base `_setup()` executes and initializes Hybrid Engines.
2. `init_standalone()` creates an independent resource pool and starts standalone rollout servers.
3. Standalone replica ranks start after Hybrid Engine replicas to prevent Ray named-actor conflicts. [docs/tuning_case/async_mode_tuning_tutorial.md:72-88]()

**Diagram: Initialization Sequence and Replica Mapping**
```mermaid
flowchart TD
    Setup["_setup()"] --> Hybrid["Create Hybrid Engines"]
    Hybrid --> StandaloneInit["init_standalone()"]
    StandaloneInit --> Pool["Create independent resource pool"]
    StandaloneInit --> Servers["Start rollout servers"]
    Hybrid --> HybridRanks["Hybrid Engine replicas start first"]
    HybridRanks --> StandaloneRanks["Standalone ranks start afterward"]
    HybridRanks --> ConflictAvoidance["Avoid Ray named actor conflicts"]
    Total["32 replicas in example"] --> HybridExample["Replicas 0-7 are Hybrid Engines"]
    Total --> Distinction["Total replica count is not standalone Rollouter count"]
```
Sources: `docs/tuning_case/async_mode_tuning_tutorial.md`

### Screenshot Evidence: Replica Mapping

The tutorial includes visual references demonstrating separate-async replica initialization and rank assignment, mapping Hybrid Engines to ranks `0–7`. [docs/tuning_case/async_mode_tuning_tutorial.md:82-88]()

Sources: `docs/tuning_case/async_mode_tuning_tutorial.md`; `assets/doc/async_mode_tuning/image2.png`

## Separate Async: Validation Participation

In the experimental implementation, Hybrid Engines switch to rollout mode during `on_validate_begin()` to participate in validation, mapping to `use_trainer_do_validate` behavior. [docs/tuning_case/async_mode_tuning_tutorial.md:90-95]()

**Diagram: Hybrid Engine Validation State Transitions**
```mermaid
stateDiagram-v2
    [*] --> TrainerMode
    TrainerMode --> RolloutMode: "on_validate_begin()"
    RolloutMode --> RolloutMode: "validation completes"
    RolloutMode --> TrainerMode: "on_sample_end() after next replay buffer sample"
```
Sources: `docs/tuning_case/async_mode_tuning_tutorial.md`

### Screenshot Sequence and Evidence Boundaries

The documentation assets include image files under `assets/doc/async_mode_tuning/`. Specific visual deductions should rely on the tutorial text rather than binary inspection of image files. [docs/index.rst:32-37]()

Sources: `docs/index.rst`; `assets/doc/async_mode_tuning/image1.png`; `assets/doc/async_mode_tuning/image10.png`; `assets/doc/async_mode_tuning/image11.png`; `assets/doc/async_mode_tuning/image15.png`; `assets/doc/async_mode_tuning/image16.png`; `assets/doc/async_mode_tuning/image17.jpg`; `assets/doc/async_mode_tuning/image18.png`

Use the tuning guide figure sequence alongside dashboard metrics to evaluate baseline performance against tuning adjustments. [docs/index.rst:32-37]()

Sources: `docs/index.rst`; `docs/tuning_case/async_mode_tuning_tutorial.md`

---

# Page: Multimodal Model Tuning Case Study

# Multimodal Model Tuning Case Study

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/doc/qwen3_omni_npu/async-throughput-overview.png](assets/doc/qwen3_omni_npu/async-throughput-overview.png)
- [assets/doc/qwen3_omni_npu/backward-memory-snapshot.png](assets/doc/qwen3_omni_npu/backward-memory-snapshot.png)
- [docs/tuning_case/multimodal_model_tuning_using_rl_insight.md](docs/tuning_case/multimodal_model_tuning_using_rl_insight.md)

</details>



## Purpose and Scope

This page summarizes the Qwen3-Omni NPU tuning case study: its workload and environment, compatibility and memory issues, the NPU operator patch, and the separate-async tuning comparison. The documented run is a specific workload and revision set, rather than a universal configuration recommendation. [docs/tuning_case/multimodal_model_tuning_using_rl_insight.md:1-5]()

Sources: [docs/tuning_case/multimodal_model_tuning_using_rl_insight.md:1-5]()

## 1. Workload and Environment

The case study trains the Qwen3-Omni Thinker on the AVQA-R1-6K audio-visual question-answering dataset with GSPO. FSDP2 trains the Thinker language-model parameters; the Talker, Code2Wav module, vision tower, and audio tower are excluded or frozen. “Full-parameter” therefore refers to the trainable Thinker component, not every parameter in the complete Qwen3-Omni pipeline. [docs/tuning_case/multimodal_model_tuning_using_rl_insight.md:10-12]()

### Hardware and Software Specifications

| Item | Configuration |
| --- | --- |
| Model | `Qwen3-Omni-30B-A3B-Instruct` |
| Architecture | MoE; 30B total parameters and approximately 3B active parameters |
| Task | AVQA GSPO training on AVQA-R1-6K |
| Hardware | Ascend 910B; 16 NPUs per node; 64 GiB HBM per NPU |
| Training backend | FSDP2 |
| Rollout backend | vLLM 0.28.0, vLLM-Ascend, and vLLM-Omni |
| CANN | Upgraded from 9.0.1 to 9.1.0 during adaptation |

[docs/tuning_case/multimodal_model_tuning_using_rl_insight.md:12-22]()

The experiment pinned revisions across vLLM, vLLM-Ascend, vLLM-Omni, `verl`, and `verl-omni`. This matters because several issues were repository interface mismatches rather than model-level failures. [docs/tuning_case/multimodal_model_tuning_using_rl_insight.md:24-34]()

**Diagram: Workload components and integration boundary**

```mermaid
graph TD
    Dataset["AVQA-R1-6K"] -->|"GSPO training workload"| Thinker["Qwen3-Omni-Thinker"]
    Training["verl-FSDP2"] -->|"Trains Thinker language-model parameters"| Thinker
    Rollout["vLLM-0.28.0"] --> Ascend["vLLM-Ascend"]
    Ascend --> Omni["vLLM-Omni"]
    Omni -->|"Rollout integration"| Workload["Qwen3-Omni training workload"]
    Frozen["Talker-Code2Wav-vision-audio-towers"] -->|"Excluded or frozen"| Workload
```

Sources: [docs/tuning_case/multimodal_model_tuning_using_rl_insight.md:10-34]()

**Natural-language-to-code-entity map**

| System concept | Searchable name in the case study |
| --- | --- |
| Training framework and distributed training | `verl`, FSDP2 |
| Rollout runtime | `vLLM 0.28.0` |
| Ascend rollout backend | `vLLM-Ascend` |
| Multimodal integration | `vLLM-Omni` |
| Model component being trained | Qwen3-Omni Thinker |
| NPU operator integration reference | `verl` PR #7960 |

These names identify the components and integration references discussed in the case study. [docs/tuning_case/multimodal_model_tuning_using_rl_insight.md:10-34, 93-95]()

Sources: [docs/tuning_case/multimodal_model_tuning_using_rl_insight.md:10-34, 93-95]()

## 2. Compatibility and Stability Issues

The case study records compatibility, memory, and asynchronous resource-lifecycle issues encountered across the training and rollout components. [docs/tuning_case/multimodal_model_tuning_using_rl_insight.md:36-37]()

### 2.1 Aligning vLLM-Omni with the vLLM-Ascend Bookkeeping API

The initial rollout failed with `ValueError: too many values to unpack (expected 6)` when vLLM-Omni called the vLLM-Ascend `_bookkeeping_sync` method. The case study’s `bookkeeping-unpack-error.png` screenshot documents the mismatch. [docs/tuning_case/multimodal_model_tuning_using_rl_insight.md:38-43]()

The vLLM-Ascend implementation returned two additional NaN-detection values, `_num_nans_in_logits` and `_num_nans_device`; the corresponding screenshot is `bookkeeping-return-values.png`. The experiment patched the vLLM-Omni NPU model runner to unpack eight values and ignore the additional values where they were not consumed. Before reproducing or carrying such a patch forward, verify the pinned revisions because upstream interfaces may have converged. [docs/tuning_case/multimodal_model_tuning_using_rl_insight.md:44-48]()

**Natural-language-to-code-entity map: bookkeeping mismatch**

```mermaid
graph LR
    Caller["vLLM-Omni-NPU-model-runner"] -->|"Calls"| Method["_bookkeeping_sync"]
    Method -->|"Implemented by"| Backend["vLLM-Ascend"]
    Backend -->|"Returns additional values"| NanValues["_num_nans_in_logits-and-_num_nans_device"]
    Caller -->|"Expected six; patched to unpack eight"| Error["ValueError-too-many-values-to-unpack"]
```

Sources: [docs/tuning_case/multimodal_model_tuning_using_rl_insight.md:38-48]()

### 2.2 Reducing FSDP Gradient-Accumulation Memory (OOM)

During actor updates, several NPUs reached the 64 GiB device limit. The `fsdp-oom-memory.png` screenshot records the memory pressure, while `backward-memory-snapshot.png` shows the increase during backward. [docs/tuning_case/multimodal_model_tuning_using_rl_insight.md:50-58]()

The case study attributes the increase to delayed gradient synchronization during accumulation. With `use_no_sync_for_gradient_accumulation=true`, non-final micro-batches skip reduce-scatter. This reduces communication, but each rank retains a full unsharded gradient until the final micro-batch. [docs/tuning_case/multimodal_model_tuning_using_rl_insight.md:60]()

Let `P` be parameter count, `N` the FSDP world size, `M` the number of micro-batches per mini-batch, and `b` the bytes per gradient element. The documented approximate trade-off is: [docs/tuning_case/multimodal_model_tuning_using_rl_insight.md:62-75]()

| Item | Synchronize every micro-batch | Delay synchronization |
| --- | --- | --- |
| Reduce-scatter operations per mini-batch | `M` | `1` |
| Total gradient synchronization volume | `M · b · P · (N−1) / N` | `b · P · (N−1) / N` |
| Per-rank gradient residency | Sharded after each backward | Full gradient retained during accumulation |

The experiment cherry-picked `verl` PR #7458 and set `actor_rollout_ref.actor.fsdp_config.use_no_sync_for_gradient_accumulation=false`. This restored synchronization and resharding after each micro-batch backward; observed peak memory dropped to approximately 36 GiB per NPU, at the cost of additional communication. [docs/tuning_case/multimodal_model_tuning_using_rl_insight.md:77-83]()

**Diagram: Gradient synchronization and memory trade-off**

```mermaid
graph TD
    Backward["Micro-batch-backward"] --> Choice["use_no_sync_for_gradient_accumulation"]
    Choice -->|"true: defer synchronization"| Retain["Retain-full-unsharded-gradient"]
    Retain --> Peak["Higher-per-rank-memory-pressure"]
    Choice -->|"false: synchronize each micro-batch"| Reshard["Reduce-scatter-and-reshard-after-backward"]
    Reshard --> Lower["Observed-peak-approx-36GiB-per-NPU"]
```

Sources: [docs/tuning_case/multimodal_model_tuning_using_rl_insight.md:50-83]()

### 2.3 Identifying the KV-Cache Wake-Up Race

Async execution exposed a lifecycle race: request admission resumed after model weights were awake but before the KV cache had been restored. A request arriving during that interval failed with `RuntimeError: KV Cache not available`; the case study includes `kv-cache-unavailable-error.png` as diagnostic evidence. [docs/tuning_case/multimodal_model_tuning_using_rl_insight.md:85-91]()

A robust fix must hold request admission until both weights and KV-cache resources are ready. The screenshot is evidence of the failure mode, not proof that a particular upstream version contains a fix. [docs/tuning_case/multimodal_model_tuning_using_rl_insight.md:91-92]()

**Diagram: Async rollout resource readiness**

```mermaid
sequenceDiagram
    participant Weights as "Model-weights"
    participant Cache as "KV-cache"
    participant Admission as "Request-admission"
    Weights->>Admission: "Wake-up completes"
    Note over Cache,Admission: "Race window if admission resumes before cache restoration"
    Admission->>Cache: "Request arrives"
    Cache-->>Admission: "KV-Cache-not-available"
    Cache->>Admission: "Readiness gate should open only after restoration"
```

Sources: [docs/tuning_case/multimodal_model_tuning_using_rl_insight.md:85-92]()

Sources: [docs/tuning_case/multimodal_model_tuning_using_rl_insight.md:36-92]()

## 3. NPU Operator Patching and Performance Impact

The training path was patched to use native `torch_npu` operators for Qwen-family modules: `npu_rms_norm`, `npu_swiglu`, `npu_rotary_mul`, and `npu_grouped_matmul`. The case study points to `verl` PR #7960 for the corresponding NPU patch framework. [docs/tuning_case/multimodal_model_tuning_using_rl_insight.md:93-95]()

**Diagram: Native NPU operator integration**

```mermaid
graph LR
    RMS["npu_rms_norm"] --> Layer["Qwen-family-modules"]
    SwiGLU["npu_swiglu"] --> Layer
    Rotary["npu_rotary_mul"] --> Layer
    GroupedMatmul["npu_grouped_matmul"] --> Layer
    Layer --> Training["Training-path"]
```

Sources: [docs/tuning_case/multimodal_model_tuning_using_rl_insight.md:93-95]()

In the observed 16-NPU run, patched and unpatched reward curves followed similar trajectories; the comparison is shown in `npu-patch-reward.png`. The actor-update measurement decreased by more than 20% in the captured comparison, shown in `npu-patch-actor-update.png`. These results are specific to the workload and revision set; numerical parity and performance should be revalidated when changing the model, CANN, `torch_npu`, or `verl` revision. [docs/tuning_case/multimodal_model_tuning_using_rl_insight.md:97-105]()

Sources: [docs/tuning_case/multimodal_model_tuning_using_rl_insight.md:93-106]()

## 4. Separate-Async Tuning with RL-Insight

In the separate-async experiments, `rXtY` denotes `X` rollout NPUs and `Y` training NPUs. Rollout and training use disjoint resource pools, so configurations with different `X` and `Y` do not use the same total number of NPUs. Compare both end-to-end throughput and throughput per allocated NPU. [docs/tuning_case/multimodal_model_tuning_using_rl_insight.md:107-110]()

### 4.1 Baseline Configuration (`r8t8`)

The documented `r8t8` baseline uses the following parameters: [docs/tuning_case/multimodal_model_tuning_using_rl_insight.md:111-120]()

| Parameter | Value |
| --- | --- |
| Train batch size | 256 |
| PPO mini-batch size | 32 |
| Parameter sync step | 8 |
| Warm-up batches | 1 |
| PPO maximum tokens per NPU | 10k |

Sources: [docs/tuning_case/multimodal_model_tuning_using_rl_insight.md:111-120]()

**Diagram: Separate-async resource pools**

```mermaid
graph LR
    RolloutPool["rX-rollout-NPUs"] -->|"Generated rollouts"| TrainingPool["tY-training-NPUs"]
    RolloutPool -.->|"Disjoint resource pool"| TrainingPool
    Baseline["r8t8-baseline"] --> RolloutPool
    Baseline --> TrainingPool
```

Sources: [docs/tuning_case/multimodal_model_tuning_using_rl_insight.md:107-120]()

---

# Page: Offline Performance Degradation Analysis

# Offline Performance Degradation Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agent/skills/degradation-association-offline/SKILL.md](.agent/skills/degradation-association-offline/SKILL.md)
- [.agent/skills/degradation-association-offline/references/algorithm-contract.md](.agent/skills/degradation-association-offline/references/algorithm-contract.md)
- [.agent/skills/degradation-association-offline/references/diagnostic-experience.md](.agent/skills/degradation-association-offline/references/diagnostic-experience.md)
- [recipe/perf_analysis/__init__.py](recipe/perf_analysis/__init__.py)
- [recipe/perf_analysis/degradation/README.md](recipe/perf_analysis/degradation/README.md)
- [recipe/perf_analysis/degradation/__init__.py](recipe/perf_analysis/degradation/__init__.py)

</details>



This page provides a high-level overview of `recipe/perf_analysis/`, the offline performance degradation detection and association module [recipe/perf_analysis/degradation/README.md:1-6](). This subsystem reads the local Prometheus TSDB over a user-selected time range, fits or loads a Kernel Density Estimation (KDE) baseline, tracks performance degradation events using a 3-of-5 rule, and ranks associated metrics into structured JSON and Markdown analysis reports [recipe/perf_analysis/degradation/README.md:3-6]().

The module is engineered to operate offline on stored time-series data without requiring a live Prometheus HTTP query server during analysis [.agent/skills/degradation-association-offline/references/algorithm-contract.md:5-14](). It is primarily invoked via a dedicated Agent Skill or through its command-line interface [recipe/perf_analysis/degradation/README.md:8-16]().

### Offline Degradation Analysis Architecture

```mermaid
flowchart TD
    UserInput["UserInput: TimeRange & BaselineSource"] --> CLI["recipe/perf_analysis/degradation/cli.py"]
    CLI --> DataIngest["recipe/perf_analysis/degradation/data.py"]
    DataIngest --> BaselineMgr["recipe/perf_analysis/degradation/baseline.py"]
    BaselineMgr --> Detector["recipe/perf_analysis/degradation/detector.py"]
    Detector --> Assoc["recipe/perf_analysis/degradation/association.py"]
    Assoc --> Orchestrator["recipe/perf_analysis/degradation/offline.py"]
    Orchestrator --> Outputs["analysis/ JSON & Markdown Reports"]
```
Sources: [recipe/perf_analysis/degradation/README.md:85-97]()

For a deep dive into the implementation details, see the child pages below:
- [Degradation Detection Pipeline and CLI](#10.1)
- [Agent Skill: degradation-association-offline](#10.2)

Sources: [recipe/perf_analysis/degradation/README.md:1-6](), [.agent/skills/degradation-association-offline/references/algorithm-contract.md:5-14]()

---

## 10.1 Degradation Detection Pipeline and CLI

The core analysis pipeline is housed within `recipe/perf_analysis/degradation/` [recipe/perf_analysis/degradation/README.md:1-6](). The execution starts at the command-line interface defined in `cli.py`, which exposes an `analyze` entrypoint accepting parameters such as `--start-time`, `--end-time`, and `--baseline-file` [.agent/skills/degradation-association-offline/SKILL.md:39-67]().

Data ingestion is handled by `data.py`, which invokes `promtool tsdb dump` to extract raw samples from the local Prometheus database and aligns them by global training steps using `rl_insight_monitor_training_global_step` as the primary step ruler [.agent/skills/degradation-association-offline/SKILL.md:42-45](). Baseline management (`baseline.py`) constructs a Gaussian KDE baseline from the initial 30 complete steps if no pre-existing baseline is provided [.agent/skills/degradation-association-offline/references/algorithm-contract.md:47-48](). Degradation detection (`detector.py`) applies a 3-of-5 lifecycle rule to monitor targets (such as `rl_insight_monitor_timing_s_step` and related timing metrics), while `association.py` computes correlation and ranking models to produce Top-25 associated metrics [.agent/skills/degradation-association-offline/references/algorithm-contract.md:29-69](). Finally, `offline.py` orchestrates the pipeline and writes out `standard_data.json`, `abnormal_data.json`, and `analysis.json` [.agent/skills/degradation-association-offline/references/algorithm-contract.md:74-79]().

### Natural Language to Code Entity Space: Degradation Pipeline

```mermaid
flowchart TD
    CLIConcept["Command Line Interface"] --> CLIModule["recipe/perf_analysis/degradation/cli.py"]
    TSDBIngest["Prometheus TSDB Dump & Alignment"] --> DataModule["recipe/perf_analysis/degradation/data.py"]
    KDEBaseline["KDE Baseline Fitting & Loading"] --> BaselineModule["recipe/perf_analysis/degradation/baseline.py"]
    EventDetection["3-of-5 Degradation Event Lifecycle"] --> DetectorModule["recipe/perf_analysis/degradation/detector.py"]
    MetricAssociation["Top-25 Metric Ranking"] --> AssociationModule["recipe/perf_analysis/degradation/association.py"]
    PipelineOrchestration["Offline Execution & JSON Output"] --> OfflineModule["recipe/perf_analysis/degradation/offline.py"]
```
Sources: [.agent/skills/degradation-association-offline/SKILL.md:8-16](), [.agent/skills/degradation-association-offline/references/algorithm-contract.md:1-79]()

For complete technical specifications, refer to [Degradation Detection Pipeline and CLI](#10.1).

Sources: [.agent/skills/degradation-association-offline/SKILL.md:8-79](), [.agent/skills/degradation-association-offline/references/algorithm-contract.md:1-79]()

---

## 10.2 Agent Skill: degradation-association-offline

The degradation analysis module is packaged and exposed to AI agents via the `degradation-association-offline` skill, located at the repository root under `.agent/skills/degradation-association-offline/` (and mirrored in `.claude/skills` and `.codex/skills`) [recipe/perf_analysis/degradation/README.md:8-14](). 

This integration standardizes how users and automated diagnostic agents trigger offline analyses. The skill file (`SKILL.md`) defines the operational workflow—specifying environment checks, TSDB range queries, invocation parameters, and Markdown report generation [.agent/skills/degradation-association-offline/SKILL.md:19-125](). It adheres to strict algorithmic invariants documented in `references/algorithm-contract.md`, applies root-cause heuristics from `references/diagnostic-experience.md`, and translates metric names into precise Chinese descriptions using the catalog in `docs/monitor/metric-name-catalog.md` [.agent/skills/degradation-association-offline/references/algorithm-contract.md:74-83]().

For detailed instructions on prompt formats, diagnostic vocabularies, and output conventions, refer to [Agent Skill: degradation-association-offline](#10.2).

Sources: [recipe/perf_analysis/degradation/README.md:8-14](), [.agent/skills/degradation-association-offline/SKILL.md:1-125](), [.agent/skills/degradation-association-offline/references/algorithm-contract.md:1-83]()

---

# Page: Degradation Detection Pipeline and CLI

# Degradation Detection Pipeline and CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recipe/perf_analysis/degradation/association.py](recipe/perf_analysis/degradation/association.py)
- [recipe/perf_analysis/degradation/baseline.py](recipe/perf_analysis/degradation/baseline.py)
- [recipe/perf_analysis/degradation/cli.py](recipe/perf_analysis/degradation/cli.py)
- [recipe/perf_analysis/degradation/data.py](recipe/perf_analysis/degradation/data.py)
- [recipe/perf_analysis/degradation/detector.py](recipe/perf_analysis/degradation/detector.py)
- [recipe/perf_analysis/degradation/metrics.py](recipe/perf_analysis/degradation/metrics.py)
- [recipe/perf_analysis/degradation/offline.py](recipe/perf_analysis/degradation/offline.py)

</details>



## Purpose and scope

This page documents the one-shot offline degradation analyzer in `recipe/perf_analysis/degradation/`: its `analyze` CLI, Prometheus TSDB ingestion and training-step alignment, KDE baseline model, point classification and event tracking, metric catalog, candidate association, and report orchestration. The workflow starts from a user-selected time range and a local Prometheus TSDB, then produces JSON analysis artifacts. [recipe/perf_analysis/degradation/cli.py:15-26](), [recipe/perf_analysis/degradation/data.py:15-16](), [recipe/perf_analysis/degradation/offline.py:15-15]()

Sources: [recipe/perf_analysis/degradation/cli.py:15-26](), [recipe/perf_analysis/degradation/data.py:15-16](), [recipe/perf_analysis/degradation/offline.py:15-15]()

## CLI Entrypoint: `analyze`

The CLI accepts one command, `analyze`, and requires `--start-time` and `--end-time`. Each time may be supplied as Unix seconds or as a timezone-aware ISO-8601 timestamp; `_timestamp()` converts either form to a Unix timestamp and rejects ISO-8601 values without a timezone. [recipe/perf_analysis/degradation/cli.py:29-39](), [recipe/perf_analysis/degradation/cli.py:50-67]()

| Argument | Behavior |
|---|---|
| `--start-time` | Required start of the analysis range. [recipe/perf_analysis/degradation/cli.py:57-61]() |
| `--end-time` | Required end of the analysis range. The CLI rejects a start time greater than or equal to the end time. [recipe/perf_analysis/degradation/cli.py:62-67](), [recipe/perf_analysis/degradation/cli.py:89-93]() |
| `--data-dir` | TSDB directory; defaults to `DEFAULT_TSDB_DIR`, which is `~/.rl-insight/data/prometheus`. [recipe/perf_analysis/degradation/cli.py:68-73](), [recipe/perf_analysis/degradation/data.py:78-81]() |
| `--analysis-dir` | Report root, defaulting to `analysis/`. The CLI creates a range-specific directory beneath it. [recipe/perf_analysis/degradation/cli.py:74-79](), [recipe/perf_analysis/degradation/cli.py:94-96]() |
| `--baseline-file` | Optional baseline path. When omitted, the CLI selects `standard_data.json` inside the range-specific report directory; the help text describes creating the baseline from the first 30 complete steps. [recipe/perf_analysis/degradation/cli.py:80-84](), [recipe/perf_analysis/degradation/cli.py:97-101]() |
| `--promtool` | Optional explicit executable path passed through to offline analysis. [recipe/perf_analysis/degradation/cli.py:85](), [recipe/perf_analysis/degradation/cli.py:103-111]() |

`main()` parses arguments, constructs the report directory name from UTC-formatted start and end timestamps, chooses the baseline and abnormal-data paths, then calls `analyze_offline()`. [recipe/perf_analysis/degradation/cli.py:41-47](), [recipe/perf_analysis/degradation/cli.py:89-111]() The CLI catches analysis, input, state, window, type, and value errors; it prints a JSON error object to `stderr` and returns status `1`. On success it adds resolved report paths to the result, writes `analysis.json`, prints the result as JSON, and returns `0`. [recipe/perf_analysis/degradation/cli.py:112-142]()

Sources: [recipe/perf_analysis/degradation/cli.py:29-47](), [recipe/perf_analysis/degradation/cli.py:50-86](), [recipe/perf_analysis/degradation/cli.py:89-142](), [recipe/perf_analysis/degradation/data.py:78-81]()

## Data Ingestion and Step Alignment

`data.py` defines the series and sample model used by the pipeline and handles reading a selected time range from the local Prometheus TSDB. A `SeriesId` consists of a metric name and sorted label pairs; a `Sample` holds a timestamp and value; and a `TimeSeries` pairs a `SeriesId` with its samples. [recipe/perf_analysis/degradation/data.py:32-76]()

### `promtool tsdb dump` ingestion

`load_time_series()` builds a metric-name selector and invokes `promtool tsdb dump` with millisecond `--min-time` and `--max-time` bounds, the selector, and the expanded TSDB directory. It raises `OfflineInputError` when `promtool` fails or the requested range contains no configured metrics. [recipe/perf_analysis/degradation/data.py:135-165]()

The `_promtool()` resolver checks an explicit path first, then `PATH`, then the installed Prometheus service tree under `~/.rl-insight/services/prometheus`; if none is found, it raises `OfflineInputError`. [recipe/perf_analysis/degradation/data.py:91-100]() `_parse_dump()` ignores lines that do not match the sample format, parses labels and values, converts millisecond timestamps to seconds, and merges samples by series identity and timestamp before returning sorted `TimeSeries` objects. [recipe/perf_analysis/degradation/data.py:83-85](), [recipe/perf_analysis/degradation/data.py:103-133]()

### Step alignment on `rl_insight_monitor_training_global_step`

The pipeline’s global-step metric is `rl_insight_monitor_training_global_step`. [recipe/perf_analysis/degradation/metrics.py:19-19]() Offline orchestration requires exactly one concrete time series for that metric, then derives the analysis step span from its integer-valued samples. [recipe/perf_analysis/degradation/offline.py:71-95]()

`StepFrame` represents the metric snapshot for one half-open training-step interval, including its step number, start and end times, and a mapping from `SeriesId` to a value or `None`. [recipe/perf_analysis/degradation/data.py:179-187]() Step construction validates global-step samples as integer boundaries; missing or invalid boundaries are represented by the `WindowError` and `MissingGlobalStepError` exception types. [recipe/perf_analysis/degradation/data.py:171-177](), [recipe/perf_analysis/degradation/data.py:189-206]()

Sources: [recipe/perf_analysis/degradation/data.py:32-76](), [recipe/perf_analysis/degradation/data.py:78-165](), [recipe/perf_analysis/degradation/data.py:168-206](), [recipe/perf_analysis/degradation/metrics.py:19-19](), [recipe/perf_analysis/degradation/offline.py:71-95]()

## Baseline Generation: KDE over 30 Complete Steps

`baseline.py` fits per-series baselines from step-aligned metric snapshots. Its principal data structures are `NormalRange` (one fitted normal mode and its bounds), `SeriesBaseline` (the ranges for one concrete series), and `BaselineFit` (successful baselines plus per-series skip reasons). [recipe/perf_analysis/degradation/baseline.py:15-15](), [recipe/perf_analysis/degradation/baseline.py:102-132]()

The offline module sets `BASELINE_STEPS` to `30`; the CLI’s `--baseline-file` help text describes creating the baseline from the first 30 complete steps. [recipe/perf_analysis/degradation/offline.py:62-64](), [recipe/perf_analysis/degradation/cli.py:80-84]() `BaselineParameters` defines the fit’s configurable minimum sample count, KDE bandwidth and grid, range padding and ratios, peak prominence, and step-gap controls. [recipe/perf_analysis/degradation/baseline.py:41-61]()

`_fit_kde()` requires at least two finite values and uses `scipy.stats.gaussian_kde`. When all values are identical, it adds small seeded noise before fitting to avoid a zero-width input distribution. [recipe/perf_analysis/degradation/baseline.py:171-187]() Baseline errors distinguish malformed input, too few valid observations, and failure to find a stable segment. [recipe/perf_analysis/degradation/baseline.py:29-39]()

Sources: [recipe/perf_analysis/degradation/baseline.py:15-39](), [recipe/perf_analysis/degradation/baseline.py:41-61](), [recipe/perf_analysis/degradation/baseline.py:102-132](), [recipe/perf_analysis/degradation/baseline.py:171-187](), [recipe/perf_analysis/degradation/offline.py:62-64](), [recipe/perf_analysis/degradation/cli.py:80-84]()

## Degradation Detection: 3-of-5 Event Lifecycle

`detector.py` classifies metric values against fitted normal ranges and tracks target degradation events. `Policy` defines whether upward, downward, or either-direction deviations count as abnormal. `Direction` distinguishes `NORMAL`, `UP`, `DOWN`, and `BETWEEN_MODES`. [recipe/perf_analysis/degradation/detector.py:33-48]()

### Point classification

`classify_point()` takes a `StepFrame`, a `SeriesBaseline`, and a policy. It validates the policy and normal ranges, then compares the value with the fitted ranges. A missing value produces a `PointResult` with `value=None`, `direction=None`, and `abnormal=False`; a non-finite non-missing value raises `DetectorError`. [recipe/perf_analysis/degradation/detector.py:134-155](), [recipe/perf_analysis/degradation/detector.py:166-190]()

A value within any fitted range is classified as `NORMAL`; a value above every range is `UP`, a value below every range is `DOWN`, and a value between separated ranges is `BETWEEN_MODES`. The policy determines whether the resulting direction sets the `abnormal` flag. [recipe/perf_analysis/degradation/detector.py:192-220]() The point-level result records identity, step and time bounds, value, policy, direction, abnormal status, and matched mode. [recipe/perf_analysis/degradation/detector.py:68-85]()

### Event evidence window

`DetectorParameters` defaults to an evidence window of five points and a minimum of three abnormal points. These fields encode the pipeline’s 3-of-5 evidence threshold. [recipe/perf_analysis/degradation/detector.py:50-66]() `DegradationEvent` records event direction, start and confirmation coordinates, end coordinates, optional closure coordinates, and abnormal/evidence counts; `EventUpdate` can carry a point result and confirmation or closure notifications. [recipe/perf_analysis/degradation/detector.py:87-129]()

The configured target metrics are scalar `timing_s_*` metrics. Offline analysis assigns targets `Policy.UP`, while candidate metrics use `Policy.BOTH`; target series receive `EventTracker` instances. [recipe/perf_analysis/degradation/metrics.py:21-31](), [recipe/perf_analysis/degradation/offline.py:119-159]()

Sources: [recipe/perf_analysis/degradation/detector.py:15-16](), [recipe/perf_analysis/degradation/detector.py:33-85](), [recipe/perf_analysis/degradation/detector.py:87-129](), [recipe/perf_analysis/degradation/detector.py:134-220](), [recipe/perf_analysis/degradation/metrics.py:21-31](), [recipe/perf_analysis/degradation/offline.py:119-159]()

## Metric Categories

`metrics.py` supplies the catalog used for step alignment, target detection, and candidate association. `GLOBAL_STEP_METRIC` names the step-boundary series. `TARGET_METRICS` lists eight latency targets, including step, generation, reference, advantage, actor-update, weight-update, and testing timings. [recipe/perf_analysis/degradation/metrics.py:19-31]()

`HISTOGRAM_TARGET_METRICS` catalogs histogram families such as vLLM request latency and transfer-queue request duration; the module notes that these require aggregation before modeling. [recipe/perf_analysis/degradation/metrics.py:33-42]() Candidate metrics are represented by `MetricSpec(name, category)`. The declared categories are `latency`, `training_quality`, `rollout_quality`, `data_characteristics`, `hardware_resources`, `vllm_engine`, and `transfer_queue`. [recipe/perf_analysis/degradation/metrics.py:45-61]()

`CANDIDATE_METRIC_SPECS` is the ordered catalog of scalar candidate names and their presentation categories. It includes per-token timings, throughput, memory, sequence-length and response statistics, and training-quality metrics. [recipe/perf_analysis/degradation/metrics.py:63-143]()

| Metric role | Meaning in the pipeline |
|---|---|
| Global-step series | Provides the step coordinate system for aligned frames. [recipe/perf_analysis/degradation/metrics.py:19-19]() |
| Target series | May open a degradation event; targets use upward-deviation policy in offline analysis. [recipe/perf_analysis/degradation/metrics.py:21-31](), [recipe/perf_analysis/degradation/offline.py:135-153]() |
| Candidate series | Supplies context for associating changes with a target event; candidates use `Policy.BOTH`. [recipe/perf_analysis/degradation/offline.py:128-153]() |
| Histogram families | Cataloged separately because aggregation is required before modeling. [recipe/perf_analysis/degradation/metrics.py:33-42]() |

Sources: [recipe/perf_analysis/degradation/metrics.py:19-143](), [recipe/perf_analysis/degradation/offline.py:128-153]()

## Association: Top-25 Ranking

`association.py` defines the association result model and configurable parameters for ranking candidate metrics against a confirmed target event. `AssociationParameters` defaults to a correlation weight of `0.85`, a random-forest weight of `0.15`, a minimum of 10 aligned points, a minimum of 30 random-forest samples, and a minimum coverage ratio of `0.6`. [recipe/perf_analysis/degradation/association.py:15-16](), [recipe/perf_analysis/degradation/association.py:37-51]()

The module imports Pearson and Spearman correlation, a `RandomForestClassifier`, permutation importance, and balanced accuracy for association evidence. [recipe/perf_analysis/degradation/association.py:23-27]() `AssociationItem` stores the candidate identity, score, correlation values and selected method, random-forest eligibility and importance, and alignment/coverage measures. `AssociationResult` records status, effective weights, random-forest status and sample information, skipped candidates, and ranked associations. [recipe/perf_analysis/degradation/association.py:103-142]()

Offline orchestration sets `TOP_K = 25`; its `_association()` method calls `analyze_association()` for the target history and candidate histories, selects the first 25 returned associations, derives dominant directions over the event interval, and serializes the association result. [recipe/perf_analysis/degradation/offline.py:62-65](), [recipe/perf_analysis/degradation/offline.py:162-187]()

Sources: [recipe/perf_analysis/degradation/association.py:15-27](), [recipe/perf_analysis/degradation/association.py:37-51](), [recipe/perf_analysis/degradation/association.py:103-142](), [recipe/perf_analysis/degradation/offline.py:62-65](), [recipe/perf_analysis/degradation/offline.py:162-187]()

## Offline Orchestration: `analyze_offline`

`offline.py` is the batch orchestrator and JSON persistence layer for running degradation analysis over offline data. [recipe/perf_analysis/degradation/offline.py:15-15]() Its constants define a 30-step baseline period, 30 pre-context steps, and a Top-25 association limit. [recipe/perf_analysis/degradation/offline.py:62-65]()

### Data flow and key steps

At the orchestration boundary, the CLI passes the TSDB directory, selected start and end times, baseline path, abnormal-data output path, and optional `promtool` path to `analyze_offline()`. [recipe/perf_analysis/degradation/cli.py:97-111]()

`OfflineAnalyzer` filters supplied baselines to configured targets and candidates, assigns `Policy.UP` to targets and `Policy.BOTH` to candidates, and creates an `EventTracker` for each target. It also maintains recent point-result context and event-specific contexts for the offline batch. [recipe/perf_analysis/degradation/offline.py:119-159]()

For each frame, `process()` requires consecutive step numbers, calls `classify_frame()`, appends the results to its recent and active contexts, then iterates through target trackers. [recipe/perf_analysis/degradation/offline.py:189-201]() When an event is associated, `_association()` invokes `analyze_association()`, truncates the ranking to `TOP_K`, determines directions for those candidates, and produces serialized association data. [recipe/perf_analysis/degradation/offline.py:162-187]()

The CLI chooses `abnormal_data.json` as the `output_path` passed into `analyze_offline()` and writes the returned result to `analysis.json` after adding resolved report paths. When no `--baseline-file` is specified, it chooses `standard_data.json` as the baseline path. [recipe/perf_analysis/degradation/cli.py:94-111](), [recipe/perf_analysis/degradation/cli.py:134-140]()

Sources: [recipe/perf_analysis/degradation/offline.py:15-15](), [recipe/perf_analysis/degradation/offline.py:62-65](), [recipe/perf_analysis/degradation/offline.py:119-201](), [recipe/perf_analysis/degradation/cli.py:94-111](), [recipe/perf_analysis/degradation/cli.py:134-140]()

### Pipeline architecture and code mapping

The following mapping connects the user-visible analysis workflow to the implementation entry points: the CLI calls `analyze_offline()`, which uses TSDB ingestion and step alignment, then baseline fitting and detection, followed by association and report output. [recipe/perf_analysis/degradation/cli.py:89-111](), [recipe/perf_analysis/degradation/data.py:135-165](), [recipe/perf_analysis/degradation/offline.py:162-201]()

**Diagram: CLI workflow mapped to code entities**

```mermaid
flowchart LR
    CLI["cli.py:main"] -->|"time range and paths"| OFFLINE["offline.py:analyze_offline"]
    OFFLINE -->|"TSDB series"| LOAD["data.py:load_time_series"]
    LOAD -->|"promtool output"| PARSE["data.py:_parse_dump"]
    OFFLINE -->|"step intervals"| ALIGN["data.py:build_step_frames"]
    OFFLINE -->|"baseline model"| FIT["baseline.py:fit_baselines"]
    OFFLINE -->|"point classification"| CLASSIFY["detector.py:classify_frame"]
    OFFLINE -->|"candidate ranking"| ASSOC["association.py:analyze_association"]
    CLI -->|"result JSON"| ANALYSIS["analysis.json"]
    CLI -->|"output_path"| ABNORMAL["abnormal_data.json"]
    CLI -->|"default baseline path"| STANDARD["standard_data.json"]
```

Sources: [recipe/perf_analysis/degradation/cli.py:89-140](), [recipe/perf_analysis/degradation/data.py:135-165](), [recipe/perf_analysis/degradation/offline.py:162-201](), [recipe/perf_analysis/degradation/baseline.py:15-16](), [recipe/perf_analysis/degradation/detector.py:166-172](), [recipe/perf_analysis/degradation/association.py:15-16]()

**Diagram: data and analysis stages mapped to code entities**

```mermaid
flowchart TD
    subgraph INPUT["Local Prometheus input"]
        TSDB["DEFAULT_TSDB_DIR"]
        PROMTOOL["_promtool"]
        DUMP["promtool tsdb dump"]
        PARSER["_parse_dump"]
        SERIES["TimeSeries and SeriesId"]
        TSDB --> PROMTOOL --> DUMP --> PARSER --> SERIES
    end
    subgraph STEPS["Step-aligned analysis"]
        GLOBAL["GLOBAL_STEP_METRIC"]
        FRAMES["StepFrame"]
        BASELINE["BaselineFit and SeriesBaseline"]
        POINTS["PointResult"]
        TRACKER["EventTracker and DegradationEvent"]
        RANK["AssociationResult"]
        GLOBAL --> FRAMES
        SERIES --> FRAMES
        FRAMES --> BASELINE
        BASELINE --> POINTS
        POINTS --> TRACKER
        TRACKER --> RANK
    end
    subgraph OUTPUT["CLI report paths"]
        STANDARD["standard_data.json"]
        ABNORMAL["abnormal_data.json"]
        ANALYSIS["analysis.json"]
    end
    BASELINE --> STANDARD
    POINTS --> ABNORMAL
    RANK --> ANALYSIS
```

Sources: [recipe/perf_analysis/degradation/data.py:36-76](), [recipe/perf_analysis/degradation/data.py:78-165](), [recipe/perf_analysis/degradation/data.py:179-206](), [recipe/perf_analysis/degradation/baseline.py:102-132](), [recipe/perf_analysis/degradation/detector.py:68-129](), [recipe/perf_analysis/degradation/offline.py:119-201](), [recipe/perf_analysis/degradation/cli.py:94-140]()

---

# Page: Agent Skill: degradation-association-offline

# Agent Skill: degradation-association-offline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agent/skills/degradation-association-offline/SKILL.md](.agent/skills/degradation-association-offline/SKILL.md)
- [.agent/skills/degradation-association-offline/references/algorithm-contract.md](.agent/skills/degradation-association-offline/references/algorithm-contract.md)
- [.agent/skills/degradation-association-offline/references/diagnostic-experience.md](.agent/skills/degradation-association-offline/references/diagnostic-experience.md)
- [docs/index.rst](docs/index.rst)
- [docs/monitor/metric-name-catalog.md](docs/monitor/metric-name-catalog.md)
- [recipe/perf_analysis/__init__.py](recipe/perf_analysis/__init__.py)
- [recipe/perf_analysis/degradation/README.md](recipe/perf_analysis/degradation/README.md)
- [recipe/perf_analysis/degradation/__init__.py](recipe/perf_analysis/degradation/__init__.py)

</details>



## Purpose and Scope

This wiki page documents the `degradation-association-offline` Agent Skill located at `.agent/skills/degradation-association-offline/` (mirrored in `.claude/skills` and `.codex/skills`) `[.agent/skills/degradation-association-offline/SKILL.md:1-4]`. The skill provides a structured, deterministic one-shot workflow to analyze performance degradation by querying the local RL-Insight Prometheus TSDB over a user-selected time range, fitting or loading a Gaussian Kernel Density Estimation (KDE) baseline, tracking degradation events via a 3-of-5 lifecycle rule, and ranking associated metrics into structured JSON outputs and Markdown diagnostic reports `[.agent/skills/degradation-association-offline/SKILL.md:1-124]`, `[.agent/skills/degradation-association-offline/references/algorithm-contract.md:1-14]`.

Sources: `[.agent/skills/degradation-association-offline/SKILL.md:1-4]`, `[.agent/skills/degradation-association-offline/references/algorithm-contract.md:1-14]`

## SKILL.md Workflow and Environment Integration

The skill is defined in `.agent/skills/degradation-association-offline/SKILL.md` and operates on the deterministic analysis engine implemented under `recipe/perf_analysis/degradation/` `[.agent/skills/degradation-association-offline/SKILL.md:1-10]`. It mandates strict execution protocols, prohibiting modifications to the underlying KDE baseline, event targets, lifecycle tracking, or association rules `[.agent/skills/degradation-association-offline/SKILL.md:8-10]`.

### Environment Check and Setup

Before initiating analysis, the operator must execute commands from the repository root directory that contains `recipe/perf_analysis/degradation/cli.py` `[.agent/skills/degradation-association-offline/SKILL.md:20-22]`. If dependencies are missing, the agent prompts for installation via `pip install -e ".[recipe]"` `[.agent/skills/degradation-association-offline/SKILL.md:23-24]`.

The skill reads from RL-Insight's default local Prometheus TSDB located at `~/.rl-insight/data/prometheus` and writes its outputs to the `analysis/` root directory `[.agent/skills/degradation-association-offline/SKILL.md:25-28]`. The standard artifact layout generated per analysis run is:
* `analysis/<start>_<end>/standard_data.json` `[.agent/skills/degradation-association-offline/SKILL.md:30]`
* `analysis/<start>_<end>/abnormal_data.json` `[.agent/skills/degradation-association-offline/SKILL.md:31]`
* `analysis/<start>_<end>/analysis.json` `[.agent/skills/degradation-association-offline/SKILL.md:32]`
* `analysis/<start>_<end>/report.md` `[.agent/skills/degradation-association-offline/SKILL.md:33]`

When `--baseline-file` is specified, the baseline is loaded from that path, while the remaining files continue to be written into the run's report directory `[.agent/skills/degradation-association-offline/SKILL.md:35-37]`.

### Offline Data Input and Step Alignment

The user supplies `--start-time` and `--end-time` as Unix timestamps or ISO-8601 strings with timezone offsets `[.agent/skills/degradation-association-offline/SKILL.md:41]`. Data ingestion is performed directly from the local Prometheus block files via `promtool tsdb dump`, avoiding HTTP query overhead and local parser errors `[.agent/skills/degradation-association-offline/SKILL.md:42-44]`.

The metric `rl_insight_monitor_training_global_step` functions as the synchronization step ruler `[.agent/skills/degradation-association-offline/SKILL.md:45]`. The analysis skips any partial global step visible immediately after `--start-time` and begins at the subsequent step transition `[.agent/skills/degradation-association-offline/SKILL.md:46-48]`. All configured scalar metrics are preserved: the eight `timing_s_*` metrics serve as event targets, whereas all other scalar metrics act as candidate evidence `[.agent/skills/degradation-association-offline/SKILL.md:50-54]`.

### Execution and Report Generation

The analysis is invoked via the CLI entrypoint `recipe/perf_analysis/degradation/cli.py` `[.agent/skills/degradation-association-offline/SKILL.md:60-63]`:

```bash
python -m recipe.perf_analysis.degradation.cli analyze \
  --start-time <ISO-8601-or-Unix-seconds> \
  --end-time <ISO-8601-or-Unix-seconds>
```

By default, the analyzer trains a Gaussian KDE baseline using the first 30 complete steps within the specified time range `[.agent/skills/degradation-association-offline/SKILL.md:65-67]`. It tracks point anomalies via `recipe/perf_analysis/degradation/detector.py`, establishes confirmed/closed event lifecycles, and computes a whole-event Top-25 association ranking upon event closure via `recipe/perf_analysis/degradation/association.py` `[.agent/skills/degradation-association-offline/SKILL.md:70-72]`. If a confirmed event remains active when the time range ends, its accumulated context is analyzed through the final complete step and tagged as `open_at_range_end` `[.agent/skills/degradation-association-offline/SKILL.md:72-75]`.

Title: "Degradation Workflow and Code Entity Architecture"

```mermaid
graph TD
    UserCLIInput["User CLI Input"] --> CliEntry["recipe/perf_analysis/degradation/cli.py"]
    CliEntry --> OfflineOrchestrator["recipe/perf_analysis/degradation/offline.py"]
    OfflineOrchestrator --> TSDBDump["promtool tsdb dump"]
    TSDBDump --> DataAlign["recipe/perf_analysis/degradation/data.py"]
    DataAlign --> BaselineMgr["recipe/perf_analysis/degradation/baseline.py"]
    BaselineMgr --> DetectorEngine["recipe/perf_analysis/degradation/detector.py"]
    DetectorEngine --> AssociationRanker["recipe/perf_analysis/degradation/association.py"]
    AssociationRanker --> OutputWriter["recipe/perf_analysis/degradation/offline.py (Report Gen)"]
```

Sources: `[.agent/skills/degradation-association-offline/SKILL.md:1-124]`, `[recipe/perf_analysis/degradation/README.md:1-104]`

## Algorithm Contract Invariants

The offline degradation algorithm contract (`.agent/skills/degradation-association-offline/references/algorithm-contract.md`) defines the core mathematical and behavioral rules `[.agent/skills/degradation-association-offline/references/algorithm-contract.md:1-14]`.

### Invariants and Metric Roles
* **Step Alignment**: Exactly one series for `rl_insight_monitor_training_global_step` is required `[.agent/skills/degradation-association-offline/references/algorithm-contract.md:18-19]`. Step `k` is defined over `[timestamp(k), timestamp(k + 1))` using the last finite sample `[.agent/skills/degradation-association-offline/references/algorithm-contract.md:22-23]`.
* **Event Targets**: The eight scalar `UP` targets that can trigger degradation events are `[.agent/skills/degradation-association-offline/references/algorithm-contract.md:29-38]`:
  1. `rl_insight_monitor_timing_s_step`
  2. `rl_insight_monitor_timing_s_gen`
  3. `rl_insight_monitor_timing_s_ref`
  4. `rl_insight_monitor_timing_s_adv`
  5. `rl_insight_monitor_timing_s_old_log_prob`
  6. `rl_insight_monitor_timing_s_update_actor`
  7. `rl_insight_monitor_timing_s_update_weights`
  8. `rl_insight_monitor_timing_s_testing`
* **Candidates**: 102 scalar candidates use a `BOTH` evaluation policy and are grouped into categories such as `latency`, `training_quality`, `rollout_quality`, `data_characteristics`, `hardware_resources`, `vllm_engine`, and `transfer_queue` `[.agent/skills/degradation-association-offline/references/algorithm-contract.md:40-43]`.
* **Detection & Lifecycle**: A target event is confirmed when at least 3 out of 5 consecutive valid points exceed the fitted baseline range `[.agent/skills/degradation-association-offline/references/algorithm-contract.md:50-51]`. An event closes when a subsequent 5-point window contains fewer than 3 abnormal points `[.agent/skills/degradation-association-offline/references/algorithm-contract.md:52-54]`.
* **Association Scoring**: Combines correlation weight (`0.85`) and random forest feature importance weight (`0.15`) across the event span plus 30 steps of pre-event context `[.agent/skills/degradation-association-offline/references/algorithm-contract.md:60-68]`. At most 25 candidate associations are returned per final event `[.agent/skills/degradation-association-offline/references/algorithm-contract.md:69-70]`.

Sources: `[.agent/skills/degradation-association-offline/references/algorithm-contract.md:1-83]`

## Diagnostic Experience Heuristics

Diagnostic priors (`.agent/skills/degradation-association-offline/references/diagnostic-experience.md`) guide root-cause interpretation using association scores and metric semantics without inferring unobserved hardware or software signals `[.agent/skills/degradation-association-offline/references/diagnostic-experience.md:1-7]`.

### Diagnostic Categories and Closed Vocabulary
* **Workload/data condition**: `Sequence-length anomaly` must be cited as a likely cause (and ranked as cause 1 if it forms the leading high-scoring group) when prompt, response, or global sequence length metrics dominate the Top-K evidence `[.agent/skills/degradation-association-offline/references/diagnostic-experience.md:31-38]`.
* **Compute**: Encompasses issues such as `NPU frequency throttling`, `NPU core offline`, `AI Core overload`, and `AI Vector overload` `[.agent/skills/degradation-association-offline/references/diagnostic-experience.md:44-59]`.
* **Network**: Encompasses `Parameter-plane NIC bandwidth limitation`, `Parameter-plane switch-port egress bandwidth limitation`, `Parameter-plane network congestion`, and `Transient parameter-plane link interruption` `[.agent/skills/degradation-association-offline/references/diagnostic-experience.md:66-76]`.
* **Host CPU**: Encompasses `Host CPU core offline`, `Host CPU overload`, and `Host CPU frequency throttling` `[.agent/skills/degradation-association-offline/references/diagnostic-experience.md:92-99]`.
* **HBM**: Encompasses `HBM congestion` reflecting memory bandwidth or capacity contention `[.agent/skills/degradation-association-offline/references/diagnostic-experience.md:111-114]`.
* **TransferQueue**: Treated as an inter-stage sample data gateway rather than a primary fault domain; latency patterns in TransferQueue metrics point primarily to Compute overload conditions `[.agent/skills/degradation-association-offline/references/diagnostic-experience.md:126-134]`.

Title: "Diagnostic Mapping to Code Entities"

```mermaid
graph TD
    DiagnosticHeuristics["diagnostic-experience.md Heuristics"] --> AssociationResults["recipe/perf_analysis/degradation/association.py Top-25"]
    MetricCatalog["docs/monitor/metric-name-catalog.md"] --> MetricsEngine["recipe/perf_analysis/degradation/metrics.py"]
    MetricsEngine --> JsonArtifacts["analysis/<start>_<end>/abnormal_data.json"]
    AssociationResults --> ReportMarkdown["analysis/<start>_<end>/report.md"]
    JsonArtifacts --> ReportMarkdown
```

Sources: `[.agent/skills/degradation-association-offline/references/diagnostic-experience.md:1-131]`, `[docs/monitor/metric-name-catalog.md:1-95]`

## Metric Catalog and Localization

The metric catalog located at `docs/monitor/metric-name-catalog.md` provides authoritative Chinese descriptions for all metrics produced by `recipe/perf_analysis/degradation/metrics.py` `[docs/monitor/metric-name-catalog.md:1-4]`.

### Catalog Summary
* **Global-step ruler**: 1 entry (`rl_insight_monitor_training_global_step`) `[docs/monitor/metric-name-catalog.md:18,29]`
* **Active scalar targets**: 8 entries (`rl_insight_monitor_timing_s_*`) `[docs/monitor/metric-name-catalog.md:19,31-42]`
* **Cataloged histogram targets**: 7 entries `[docs/monitor/metric-name-catalog.md:20,44-57]`
* **Active candidate names**: 102 entries spanning categories (`latency`, `hardware_resources`, `data_characteristics`, `rollout_quality`, `training_quality`, etc.) `[docs/monitor/metric-name-catalog.md:21,58-95]`
* **Cataloged preprocessing candidates**: 16 entries `[docs/monitor/metric-name-catalog.md:22]`
* **Total catalog entries**: 134 `[docs/monitor/metric-name-catalog.md:23]`

Sources: `[docs/monitor/metric-name-catalog.md:1-95]`, `[recipe/perf_analysis/degradation/README.md:1-104]`

---

# Page: Glossary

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
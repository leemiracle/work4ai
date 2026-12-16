<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/rl-insight · page 1 Overview · fetched 2026-11-22 -->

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


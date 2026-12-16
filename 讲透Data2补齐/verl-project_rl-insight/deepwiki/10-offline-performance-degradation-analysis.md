<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/rl-insight · page 10 Offline Performance Degradation Analysis · fetched 2026-11-22 -->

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


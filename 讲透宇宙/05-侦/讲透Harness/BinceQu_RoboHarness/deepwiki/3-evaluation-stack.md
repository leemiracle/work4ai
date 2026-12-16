<!-- source: DeepWiki mcp.deepwiki.com · repo BinceQu/RoboHarness · page 3 Evaluation Stack · fetched 2026-11-13 -->

# Evaluation Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/README.md](eval/README.md)

</details>



The `eval/` directory houses the execution and evaluation stack of RoboHarness. It operates independently of the agent interfaces found in `harness/`, taking responsibility for launching task instances, managing simulator environments via the pinned `BEHAVIOR` submodule, executing run orchestration, interacting with RoboDojo backends, and rendering trajectory viewers [eval/README.md:1-15](). 

As a parent component, the evaluation stack coordinates multiple sub-systems including the BEHAVIOR interface server, task runners, RoboDojo backends, and evaluation viewers [eval/README.md:6-12]().

Sources: `[eval/README.md:1-15]()`

---

## Evaluation Pipeline Architecture

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        TaskDefinition["Benchmark Task Config"]
        AgentControl["Agent Decision Loop"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        CoreRunner["runner/core.py"]
        BehaviorInterface["eval/behavior/behavior_interface"]
        Simulator["BEHAVIOR Submodule"]
        OfficialEvaluator["eval/behavior/official_eval_harness"]
    end

    TaskDefinition -->|LoadedBy| CoreRunner
    CoreRunner -->|Spawns| BehaviorInterface
    BehaviorInterface -->|InteractsWith| Simulator
    AgentControl -->|Commands| BehaviorInterface
    Simulator -->|ScoredBy| OfficialEvaluator

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `[eval/README.md:8-10]()`

---

## 3.1 BEHAVIOR Interface Server

The BEHAVIOR interface server (`eval/behavior/`) bridges agent tool calls and the OmniGibson-based BEHAVIOR simulator. It encapsulates observation streams, camera capture, depth overlays, recording services, operator controls, and task catalog helpers [eval/README.md:9-9](). It also maintains the RTAB-Map SLAM pipeline and the official evaluator wrapper harness [eval/README.md:9-9]().

For detailed technical coverage of camera frames, keypoint geometry, RTAB-Map SLAM integration, and the idle step gate, see [BEHAVIOR Interface Server](#3.1).

Sources: `[eval/README.md:9-9]()`

---

## 3.2 Run Orchestration (`eval/runner`)

The `runner` package orchestrates benchmark execution behind `./run.sh` [eval/README.md:8-8](). Main entrypoints like `core.py` load tasks, initialize native execution contexts, spin up workspace handlers (`workspace*.py`), monitor token and tick budgets, and record results into `runs/<id>/summary.json` [eval/README.md:8-8]().

For deeper details on process lifecycles, listeners, budgets, and transport mechanisms, see [Run Orchestration (eval/runner)](#3.2).

Sources: `[eval/README.md:8-8]()`

---

## RoboDojo and Viewer Architecture

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        EvaluationRun["Robot Evaluation Run"]
        VisualInspection["Trajectory Analysis"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        RoboDojoBackend["eval/robodojo"]
        ViewerService["eval/viewer"]
        WorkspaceRunner["runner/workspace_arx.py"]
    end

    WorkspaceRunner -->|Connects| RoboDojoBackend
    RoboDojoBackend -->|ExecutesFleet| EvaluationRun
    EvaluationRun -->|GeneratesTrajectory| ViewerService
    VisualInspection -->|Inspects| ViewerService

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `[eval/README.md:10-11]()`

---

## 3.3 RoboDojo Backend

The `eval/robodojo` package connects V2 `ARX_X5` workspaces to the RoboDojo evaluator backend [eval/README.md:10-10](). It handles server initialization, fleet health monitoring, asset path shimming, and evaluator wrappers [eval/README.md:10-10]().

For comprehensive documentation on the RoboDojo server lifecycle and test suites, see [RoboDojo Backend](#3.3).

Sources: `[eval/README.md:10-10]()`

---

## 3.4 Viewers and Interface Tests

The `eval/viewer` package supplies read-only trajectory visualization tools for inspecting completed BEHAVIOR and RoboDojo evaluation runs [eval/README.md:11-11](). These tools work in tandem with extensive validation test suites such as `behavior_interface_eval_test` and `robodojo/tests` [eval/README.md:9-11]().

For further details on viewer interfaces, trajectory rendering, and the test file structures, see [Viewers and Interface Tests](#3.4).

Sources: `[eval/README.md:9-11]()`

---


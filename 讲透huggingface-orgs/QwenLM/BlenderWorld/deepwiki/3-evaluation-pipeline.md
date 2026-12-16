<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/BlenderWorld · page 3 Evaluation Pipeline · fetched 2026-11-18 -->

# Evaluation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blenderworld/evaluation.py](blenderworld/evaluation.py)

</details>



The Evaluation Pipeline transforms model submission archives (`.zip`) into verified benchmark scores through a rigorous, multi-stage lifecycle. It handles execution run locking, state preservation via `plan.json`, evidence rendering through a Blender runtime guard, and multi-modal judging via agent and Vision-Language Model (VLM) evaluators. 

For a high-level view of how submissions transition from raw code and assets to structured scores, this page outlines the orchestration, evidence rendering, judging routing, and runtime validation components. For detailed technical specifications, refer to the child pages linked below.

---

## 3.1. Evaluation Orchestration

The orchestration layer coordinates the end-to-end evaluation run for all tasks in a benchmark dataset. Managed primarily in `blenderworld/evaluation.py`, the orchestration engine handles multi-process task distribution, concurrency control, run locking, and incremental resumption using `plan.json` tracking files. Each task gets an isolated directory where input resources, rubrics, and workspace snapshots are staged before scoring.

For full details on concurrency locks, dry-run modes, task-specific directories, score validation functions like `validate_score()`, and aggregate output generation (`summary.json` and `results.csv`), see [Evaluation Orchestration](#3.1).

```mermaid
graph TD
    subgraph "Natural Language Space: Orchestration Flow"
        Start["Evaluation Request"] --> Lock["Acquire Run Lock"]
        Lock --> Plan["Initialize plan.json"]
        Plan --> TaskLoop["Iterate Task Dataset"]
        TaskLoop --> Stage["Prepare Task Directory"]
        Stage --> Score["Execute score_task()"]
        Score --> Validate["Validate Score Boundaries"]
        Validate --> Summary["Write summary.json / results.csv"]
    end
    subgraph "Code Entity Space"
        Start --> CLI["blenderworld.cli.evaluate()"]
        CLI --> EvalMod["blenderworld.evaluation"]
        EvalMod --> Prep["prepare_evaluation()"]
        Prep --> ScoreTask["score_task()"]
        ScoreTask --> ValScore["validate_score()"]
    end
    
    style Start fill:none,stroke:#333,stroke-width:2px
    style CLI fill:none,stroke:#333,stroke-width:2px
```
*Figure 3.1: Bridge between user orchestration requests and code execution handlers in `blenderworld/evaluation.py`.*

Sources: `blenderworld/evaluation.py:48-113`

---

## 3.2. Render Agent and Blender Runtime Guard

BlenderWorld enforces a strict evaluation protocol to ensure all models are rendered under identical, deterministic conditions. As defined by `PROTOCOL` in `blenderworld/evaluation.py`, rendering requires the CYCLES engine, exactly 64 samples, 1024x1024 resolution, and an adaptive 8-view layout `[blenderworld/evaluation.py:20-24]()`. A coding agent handles corrective re-renders up to a maximum limit (`max_corrective_rerenders: 2`) when visual criteria or scene errors require adjustments.

For comprehensive documentation on the adaptive 8-view evidence protocol, runtime environment variable injection, and the safety guards implemented in `blender_runtime.py`, see [Render Agent and Blender Runtime Guard](#3.2).

Sources: `blenderworld/evaluation.py:20-24`

---

## 3.3. Judges and Evidence Routing

Once evidence (such as multi-view renders, animation frames, and scene summaries) is generated and verified, the pipeline routes it to specialized judges within the `blenderworld.evaluators` package. This package features a scene-summary agent judge and a VLM binary rubric judge (`judge_blender_binary_rubrics`) that evaluates criteria against reference images and videos `[blenderworld/evaluation.py:15-16]()`. The evaluation router performs stringent evidence checks and validates CLI log execution statuses before accepting rubric points.

For details on the evaluation modules, binary rubric scoring logic, VLM prompts, and log status checks, see [Judges and Evidence Routing](#3.3).

```mermaid
graph TD
    subgraph "Natural Language Space: Judging and Evidence Routing"
        Evidence["Staged Evidence & Renders"] --> Route["Route to Judge Modules"]
        Route --> SceneJudge["Scene Summary Agent Judge"]
        Route --> VLMJudge["VLM Binary Rubric Judge"]
        SceneJudge --> Aggregate["Aggregate Dimension Scores"]
        VLMJudge --> Aggregate
        Aggregate --> Fused["Compute Fused Score (0-100)"]
    end
    subgraph "Code Entity Space"
        Evidence --> ScoreTaskCall["score_task()"]
        ScoreTaskCall --> RunMod["run_module()"]
        RunMod --> JudgeMod["blenderworld.evaluators.judge_blender_agent"]
        RunMod --> VisionMod["blenderworld.evaluators.judge_blender_binary_rubrics"]
        VisionMod --> BuildScore["build_score_summary()"]
    end
    
    style Evidence fill:none,stroke:#333,stroke-width:2px
    style ScoreTaskCall fill:none,stroke:#333,stroke-width:2px
```
*Figure 3.2: Mapping of evaluation evidence routing from logical judgement phases to module execution handlers in `blenderworld/evaluation.py` and `blenderworld/evaluators/`.*

Sources: `blenderworld/evaluation.py:15-16`, `blenderworld/evaluation.py:79-125`

---

## 3.4. Runtime Requirements and Validation

The evaluation pipeline depends on precise software and hardware versions to maintain benchmark integrity. It enforces strict version pins for Blender, Node.js, coding agents (Codex, Claude Code), and GPU backends. Before any evaluation plan executes, `inspect_runtime()` and `record_runtime()` probe the execution environment `[blenderworld/evaluation.py:17]()`. If any dependency fails to match requirements, a `RuntimeValidationError` is raised immediately to abort the run.

For the exact pinned version requirements, GPU probing routines, and error-handling behavior, see [Runtime Requirements and Validation](#3.4).

Sources: `blenderworld/evaluation.py:17`, `blenderworld/runtime.py:1-40`

---


<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/BlenderWorld · page 6 Glossary · fetched 2026-11-18 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [blenderworld/data.py](blenderworld/data.py)
- [blenderworld/evaluation.py](blenderworld/evaluation.py)
- [blenderworld/harbor_export.py](blenderworld/harbor_export.py)

</details>



## Purpose and Scope

This page provides precise technical definitions for BlenderWorld-specific nomenclature, architectural variables, protocol constants, data models, and evaluation primitives. Each entry associates natural language conceptual names with their concrete implementations, data flows, and code entities across the codebase.

---

## Dataset and Task Primitives

### `task_id bw_XXXX`
A neutral, zero-padded unique string identifier ranging from `bw_0001` to `bw_0223` assigned to every benchmark task. Task IDs index dataset records, task directories, and output artifacts.
* **Implementation:** `blenderworld/data.py:41-43`

### `modality`
The classification of input conditioning for a task, categorized into three types: text-only (`text`: 78 tasks), image-and-text (`image`: 130 tasks), and video-and-text (`video`: 15 tasks).
* **Implementation:** `blenderworld/data.py:50-52`

### `binary criterion`
A discrete atomic verification requirement within a rubric that evaluates to either pass (`1`) or fail (`0`). Each benchmark task contains multiple binary criteria across its rubric.
* **Implementation:** `blenderworld/data.py:70-72`

### `importance weight`
An integer assignment (`1`, `2`, or `3`) reflecting the relative significance of a binary criterion, used in weighted rubric score aggregations.
* **Implementation:** `blenderworld/data.py:70-72`, `README.md:113-116`

### `SHA256SUMS`
A release manifest containing cryptographic SHA-256 checksums and relative paths for every file in the dataset distribution package, used to verify asset integrity.
* **Implementation:** `blenderworld/data.py:91-103`

```mermaid
graph TD
    DatasetSpace[""Natural Language: Dataset & Task Definitions""] -->|Task Identifiers| LoadTasks["blenderworld/data.py:load_tasks"]
    DatasetSpace -->|Modality Verification| VerifyMod["blenderworld/data.py:verify"]
    DatasetSpace -->|Integrity Checksums| ShaVerify["blenderworld/data.py:sha256"]

    LoadTasks -->|Returns Rows| RowDict["Task Record Dictionary"]
    VerifyMod -->|Validates Counts| CounterCheck["Counter(modalities)"]
    ShaVerify -->|Computes Hash| Digest["SHA256 Hex Digest"]
```
*Sources: blenderworld/data.py:41-103*

---

## Evaluation and Scoring Architecture

### `evidence type`
The routing classification assigned to a criterion dictating how evidence is gathered for judging: `scene_summary` (inspected via Blender agent / scene hierarchy), `render` (rendered viewport images), or `either`.
* **Implementation:** `blenderworld/data.py:73-74`

### `rubric / dimension / fused score`
The tripartite scoring model where:
- **Rubric score** aggregates weighted binary verification items into a 0-100 scale.
- **Dimension score** evaluates eight holistic quality ratings (1-10 scale) multiplied by 10.
- **Fused score** combines them equally using a 0.5 weight ratio.
* **Implementation:** `blenderworld/evaluation.py:105-109`

### `PROTOCOL`
A configuration dictionary defining global runtime parameters for evaluation, including view counts, resolution, sample rates, rendering engine choice, corrective retry limits, and score weighting formulas.
* **Implementation:** `blenderworld/evaluation.py:20-23`

### `plan.json`
An orchestration output file written during evaluation runs or dry-runs detailing the scheduled execution steps across selected tasks and submissions.
* **Implementation:** `blenderworld/evaluation.py:89-92`

### `adaptive views`
A set of eight targeted camera viewpoints selected during rendering to capture comprehensive geometric and textural evidence from submitted Blender scenes.
* **Implementation:** `blenderworld/evaluation.py:20`, `README.md:109-111`

### `corrective re-render`
An automated rendering recovery mechanism allowing up to two retries per view when rendering evidence or diagnosing viewport issues.
* **Implementation:** `blenderworld/evaluation.py:20-21`, `README.md:111-112`

```mermaid
graph TD
    EvalSpace[""Natural Language: Evaluation & Scoring Protocol""] -->|Protocol Config| ProtoDict["blenderworld/evaluation.py:PROTOCOL"]
    EvalSpace -->|Score Validation| ValScore["blenderworld/evaluation.py:validate_score"]
    EvalSpace -->|Workspace Staging| PrepEval["blenderworld/evaluation.py:prepare_evaluation"]

    ProtoDict -->|Parameters| RenderSettings["Views, Samples, Engine"]
    ValScore -->|Math Verification| ScoreFormulas["Rubric + Dimension Fused Score"]
    PrepEval -->|Unpacks ZIP| EvalWorkspace["blenderworld/evaluation.py:.eval_workspace"]
```
*Sources: blenderworld/evaluation.py:20-113*

---

## Agent and Judgment Roles

### `render agent`
An automated agent responsible for setting up cameras, invoking Blender rendering operations, and managing corrective re-renders across adaptive views.
* **Implementation:** `blenderworld/evaluation.py:13`, `README.md:109`

### `agent-as-judge`
An evaluator role utilizing coding agents to inspect scene hierarchies, object relationships, and modifiers for criteria classified under `scene_summary`.
* **Implementation:** `blenderworld/evaluation.py:121-125`, `README.md:113`

### `VLM judge`
A vision-capable multimodal language model endpoint responsible for scoring visual criteria and eight holistic quality dimensions against rendered evidence images.
* **Implementation:** `blenderworld/evaluation.py:15`, `README.md:113`

### `.eval_workspace`
A staging directory created within each task's evaluation folder that securely unpacks and isolates submission archives prior to evidence collection and judging.
* **Implementation:** `blenderworld/evaluation.py:50-52`

*Sources: blenderworld/evaluation.py:13-125, README.md:109-113*

---

## Packaging and Deployment

### `submission ZIP`
A standardized portable archive format containing a generated `final.blend` project file at its root, along with optional `textures/` and `outputs/` directories.
* **Implementation:** `blenderworld/submissions.py:18`, `README.md:81-88`

### `Harbor task`
A self-contained containerized task package designed for execution within the Harbor evaluation framework, combining task descriptions, environment scaffolding, test harness scripts, and verifier configs.
* **Implementation:** `blenderworld/harbor_export.py:58-114`

### `MCP bridge`
A Model Context Protocol (MCP) server executable (`bw-blender-mcp`) that communicates over stdio to provide generation agents with scene inspection tools and direct `bpy` script execution capabilities inside Blender.
* **Implementation:** `blenderworld/harbor_export.py:89-94`, `README.md:109`

*Sources: blenderworld/submissions.py:18, blenderworld/harbor_export.py:58-114, README.md:81-109*
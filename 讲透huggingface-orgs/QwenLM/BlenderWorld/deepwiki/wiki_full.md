# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [blenderworld/__init__.py](blenderworld/__init__.py)
- [docs/BlenderWorld__Benchmarking_Visual_Agents_for_3D_Creation_from_Real_World_References.pdf](docs/BlenderWorld__Benchmarking_Visual_Agents_for_3D_Creation_from_Real_World_References.pdf)

</details>



BlenderWorld is an open-source benchmarking framework designed to evaluate visual coding agents on realistic 3D-creation tasks inside Blender. The benchmark comprises **223 tasks** spanning diverse application scenarios (products, architecture, environments, characters, animation, and scientific visualization) governed by **2,651 binary criteria** [README.md:28-30](). 

This wiki page provides a high-level parent overview of the BlenderWorld system architecture, the end-to-end task lifecycle, and core benchmark metrics. For specific installation walkthroughs, see [Getting Started](#1.1). For deep-dive specifications on task categories, weighting, and scoring formulas, see [Benchmark Design and Scoring](#1.2).

---

## End-to-End Lifecycle

The BlenderWorld workflow follows a strict pipeline: downloading the dataset, preparing isolated workspaces for agents, generating 3D assets via coding agents or automated harnesses, packaging submissions, and executing the multi-view evaluation pipeline.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Dataset Acquisition"]
        B["Workspace Preparation"]
        C["Model Generation"]
        D["Submission Packaging"]
        E["Automated Evaluation"]
    end

    subgraph "Code Entity Space"
        A --> F["bw download (cli/main.py)"]
        B --> G["bw prepare (cli/main.py)"]
        C --> H["model-output/final.blend"]
        D --> I["bw pack-submission (cli/main.py)"]
        E --> J["bw evaluate (cli/main.py)"]
    end
```
Sources: [README.md:56-104]()

1. **Download & Verify**: Retrieve benchmark definitions and resources using the CLI [README.md:63-67]().
2. **Prepare**: Stage task directories containing prompt text (`query.txt`), parameter definitions (`input.json`), and visual references [README.md:75-81]().
3. **Generate**: Provide the prepared workspace to an agent or generation harness to construct the `final.blend` project file [README.md:81]().
4. **Pack**: Bundle the project files and associated assets into a standard submission archive [README.md:83-88]().
5. **Evaluate**: Run the automated rendering and judging orchestration to produce comprehensive JSON and CSV scorecards [README.md:97-104]().

Sources: [README.md:56-104](), [blenderworld/__init__.py:2]()

---

## Benchmark Structure and Scoring Architecture

Tasks within BlenderWorld accept varying input modalities: text-only prompts, image-and-text references, or video-and-text inputs [README.md:32-38](). Selected tasks include specialized specification attachments [README.md:39]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        TC["Task Categories & Modalities"]
        BC["Binary Rubric Criteria"]
        HQ["Holistic Quality Ratings"]
        FS["Final Fused Score"]
    end

    subgraph "Code Entity Space"
        TC --> TData["dataset.jsonl"]
        BC --> RubricJSON["rubrics.json"]
        HQ --> EvalAgent["evaluators/ scene_summary & VLM"]
        RubricJSON --> RubricFormula["Rubric Score Calc"]
        EvalAgent --> DimFormula["Dimension Score Calc"]
        RubricFormula --> FS
        DimFormula --> FS
    end
```
Sources: [README.md:28-44](), [README.md:112-120]()

The evaluation system combines structural checks via binary criteria with holistic quality assessments [README.md:107-120](). Scoring is split evenly between rubric performance and multi-dimensional quality ratings [README.md:109]().

Sources: [README.md:28-44](), [README.md:105-121]()

---

## Child Pages

For detailed instructions and technical specifications, navigate to the child pages:
- [Getting Started](#1.1) — Installation via `pyproject.toml`, the `python -m blenderworld` entrypoint, dataset downloading commands, and running a first end-to-end lifecycle pass.
- [Benchmark Design and Scoring](#1.2) — Detailed breakdown of task categories, input modalities, binary criteria weighting models, rubric/dimension/final scoring mathematical formulas, and the adaptive 8-view render protocol.

Sources: [README.md:10-14](), [README.md:105-122]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [blenderworld/__main__.py](blenderworld/__main__.py)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This page covers the initial setup and end-to-end execution of BlenderWorld. It details package installation via `pyproject.toml`, entrypoint execution through `blenderworld.__main__.py` and the `bw` command-line interface, dataset acquisition and verification from remote repositories, and a complete end-to-end workflow spanning task preparation, submission packing, and evaluation.

Sources: [`README.md:56-104`](), [`pyproject.toml:1-25`](), [`blenderworld/__main__.py:1-4`]()

---

## Installation and Package Structure

BlenderWorld is packaged as a standard Python project requiring Python 3.10 or higher [pyproject.toml:10](). The package metadata, dependencies, and console entrypoints are declared in `pyproject.toml`.

```
+-------------------------------------------------------------------------+
|                       Natural Language Space                            |
|        "User runs pip install and invokes the CLI entrypoint"          |
+-------------------------------------------------------------------------+
                                     |
                                     v
+-------------------------------------------------------------------------+
|                         Code Entity Space                               |
|  [pyproject.toml] -> defines project metadata & script "bw"             |
|  [blenderworld.cli:main] -> entrypoint function invoked by setuptools   |
|  [blenderworld/__main__.py] -> delegates to cli.main() via SystemExit   |
+-------------------------------------------------------------------------+
```

**Title:** "Installation and CLI Entrypoint Architecture"

```mermaid
graph TD
    A["pyproject.toml"] -->|Declares| B["project.scripts.bw = blenderworld.cli:main"]
    C["blenderworld/__main__.py"] -->|Imports and executes| D["blenderworld.cli.main"]
    B -->|Resolves to| D
    E["UserShell"] -->|Runs| F["python -m pip install -e ."]
    E -->|Runs| G["python -m blenderworld"]
    G -->|Executes| C
```

To install the package in editable mode along with its core dependencies (`requests`, `Pillow`, `json-repair`, `huggingface-hub`), execute [README.md:63-65]():

```bash
git clone https://github.com/QwenLM/BlenderWorld.git
cd BlenderWorld
python -m pip install -e .
```

The core dependencies and optional extras (`data`, `harbor`) are defined in `pyproject.toml`:

```toml
[project]
name = "blenderworld"
version = "0.3.0"
requires-python = ">=3.10"
dependencies = ["requests>=2.31", "Pillow>=10", "json-repair>=0.30", "huggingface-hub>=0.25"]

[project.optional-dependencies]
data = ["datasets>=3", "pyarrow>=17"]
harbor = ["harbor==0.23.0"]

[project.scripts]
bw = "blenderworld.cli:main"
```[pyproject.toml:5-18]()

When invoking the module directly via python, `blenderworld/__main__.py` routes execution directly to the command line interface:

```python
from .cli import main

raise SystemExit(main())
```[blenderworld/__main__.py:1-3]()

Sources: [`README.md:56-65`](), [`pyproject.toml:1-25`](), [`blenderworld/__main__.py:1-4`]()

---

## Dataset Download and Verification

Once installed, the BlenderWorld dataset (containing 223 tasks and 2,651 binary criteria) must be downloaded from Hugging Face or ModelScope and verified against its structural manifests [README.md:30]().

```
+-------------------------------------------------------------------------+
|                       Natural Language Space                            |
|       "Download benchmark data and verify checksum invariants"         |
+-------------------------------------------------------------------------+
                                     |
                                     v
+-------------------------------------------------------------------------+
|                         Code Entity Space                               |
|  [bw download] -> fetches data via huggingface-hub client               |
|  [bw verify] -> validates dataset schema and SHA256SUMS manifests       |
|  [bw list] -> queries task metadata by modality (--modality image)      |
+-------------------------------------------------------------------------+
```

**Title:** "Dataset Acquisition and Verification Workflow"

```mermaid
graph TD
    A["UserTerminal"] -->|Executes| B["bw download --output data/BlenderWorld"]
    B -->|Downloads via| C["huggingface-hub"]
    A -->|Executes| D["bw verify data/BlenderWorld"]
    D -->|Validates manifests| E["SHA256SUMS/dataset.jsonl"]
    A -->|Executes| F["bw list data/BlenderWorld --modality image"]
    F -->|Filters tasks| G["TaskRegistry"]
```

Run the following commands to download, verify, and inspect the dataset [README.md:66-69]():

```bash
bw download --output data/BlenderWorld
bw verify data/BlenderWorld
bw list data/BlenderWorld --modality image
```

To pin a specific version or point to a local directory, pass `--revision <commit_sha>` or use an existing dataset directory via `--dataset` [README.md:71]().

Sources: [`README.md:30`](), [`README.md:56-71`]()

---

## First End-to-End Run: Prepare, Pack, and Evaluate

Executing an end-to-end evaluation involves three phases using the `bw` command group: preparation (`bw prepare`), packaging (`bw pack-submission`), and evaluation (`bw evaluate`).

```
+-------------------------------------------------------------------------+
|                       Natural Language Space                            |
|       "Prepare task workspace, pack model output, run evaluation"      |
+-------------------------------------------------------------------------+
                                     |
                                     v
+-------------------------------------------------------------------------+
|                         Code Entity Space                               |
|  [bw prepare] -> stages query.txt, input.json, and reference assets     |
|  [bw pack-submission] -> bundles final.blend into submission ZIP        |
|  [bw evaluate] -> orchestrates rendering, VLM judge, and scoring        |
+-------------------------------------------------------------------------+
```

**Title:** "End-to-End Task Lifecycle and CLI Pipeline"

```mermaid
graph TD
    A["DatasetDirectory"] -->|bw prepare| B["Workspace / work/bw_0001"]
    B -->|Contains| C["query.txt & input.json & references"]
    C -->|Agent Generation| D["Model Output / model-output/final.blend"]
    D -->|bw pack-submission| E["Submission ZIP / submissions/bw_0001.zip"]
    E -->|bw evaluate| F["Evaluation Run / runs/one-task"]
    F -->|Produces| G["summary.json & results.csv"]
```

### Step 1: Prepare the Task Workspace
Generate a local working directory for a specific task ID (e.g., `bw_0001`) [README.md:78]():

```bash
bw prepare --dataset data/BlenderWorld --task-id bw_0001 --output work/bw_0001
```

The prepared workspace contains `query.txt`, `input.json`, and any required reference media [README.md:81]().

### Step 2: Package the Submission
After generating the 3D asset using Blender 4.2.10 (saving the primary scene file as `model-output/final.blend`), bundle the output into a submission archive [README.md:83-85]():

```bash
bw pack-submission --source model-output --task-id bw_0001 \
  --output submissions/bw_0001.zip
```

The resulting ZIP archive must contain `final.blend` at its root, alongside optional `textures/` and `outputs/` directories [README.md:88]().

### Step 3: Evaluate the Submission
Run the evaluation pipeline against the packaged submission [README.md:97-100]():

```bash
bw evaluate --dataset data/BlenderWorld --submissions submissions \
  --task-id bw_0001 --output runs/one-task --dry-run

bw evaluate --dataset data/BlenderWorld --submissions submissions \
  --task-id bw_0001 --output runs/one-task --resume
```

Using `--dry-run` writes the execution plan without invoking Blender or external LLM APIs [README.md:103](). Omitting `--task-id` triggers evaluation across all 223 benchmark tasks [README.md:103]().

Sources: [`README.md:56-104`]()

---

# Page: Benchmark Design and Scoring

# Benchmark Design and Scoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/BlenderWorld__Benchmarking_Visual_Agents_for_3D_Creation_from_Real_World_References.pdf](docs/BlenderWorld__Benchmarking_Visual_Agents_for_3D_Creation_from_Real_World_References.pdf)
- [docs/assets/benchmark-overview.jpg](docs/assets/benchmark-overview.jpg)
- [docs/assets/evaluation-pipeline.png](docs/assets/evaluation-pipeline.png)
- [docs/evaluation.md](docs/evaluation.md)

</details>



This page covers the benchmark design, task categories, modalities, binary criteria weightings, mathematical scoring formulas (rubrics, dimensions, final scores), and the adaptive 8-view protocol implemented in BlenderWorld, along with associated documentation and paper assets.

## Task Categories and Modalities

BlenderWorld comprises 223 Blender 3D-creation tasks containing a total of 2,651 binary criteria. Tasks evaluate the capability of visual coding agents to synthesize complex 3D assets from real-world reference inputs spanning multiple modalities [docs/BlenderWorld__Benchmarking_Visual_Agents_for_3D_Creation_from_Real_World_References.pdf:1-47444, docs/evaluation.md:1-5]():

- **Text-to-3D**: Tasks driven exclusively by detailed natural language specifications and descriptive constraints.
- **Image-to-3D**: Tasks requiring reconstruction from single or multi-view static photographic references.
- **Video-to-3D**: Tasks referencing dynamic temporal sequences, requiring agents to capture motion, temporal continuity, or structural progression.

Each task binds a unique task identifier (`task_id`, formatted as `bw_XXXX`) to input references, staging parameters, and a structured rubric file [docs/evaluation.md:11-16]().

```mermaid
graph TD
    A["ReferenceInput"] -->|ModalitySelection| B["TaskSpecification"]
    B -->|TextReferences| C["TextTo3DTask"]
    B -->|ImageReferences| D["ImageTo3DTask"]
    B -->|VideoReferences| E["VideoTo3DTask"]
    C --> F["DatasetRegistry"]
    D --> F
    E --> F
```
*Sources: [docs/evaluation.md:1-25](), [docs/BlenderWorld__Benchmarking_Visual_Agents_for_3D_Creation_from_Real_World_References.pdf:1-47444]()*

## Binary Criteria and Importance Weights

Evaluation of each task relies on a breakdown of atomic, verifiable properties divided into binary criteria. Each criterion is assigned an `importance_weight` reflecting its structural or visual criticality [docs/evaluation.md:25-30]():

- **Binary Rubric Scores**: Each individual criterion is evaluated to a binary outcome (pass/fail).
- **Criterion Routing**: Criteria are routed to specialized judge modules based on their evaluation type (`scene_summary`, `render`, or `either`) [docs/evaluation.md:25-28]().
- **Weighting Model**: Binary rubric scores are multiplied by their respective `importance_weight` attributes during intermediate aggregation steps.

```mermaid
graph TD
    U["BinaryCriteriaCatalog"] -->|AssignWeight| V["ImportanceWeight"]
    V -->|RouteCriteria| W["SceneSummaryAgentJudge"]
    V -->|RouteCriteria| X["VLMBinaryRubricJudge"]
    W --> Y["BinaryVerdictOutput"]
    X --> Y
```
*Sources: [docs/evaluation.md:25-30]()*

## Rubric, Dimension, and Final Score Formulas

BlenderWorld aggregates low-level binary criteria into holistic dimensions and final benchmark scores using defined mathematical formulas [docs/evaluation.md:25-30]():

1. **Binary Rubric Aggregation**:
   $$\text{RubricScore}_j = \sum_{k} w_{jk} \cdot c_{jk}$$
   where $w_{jk}$ is the `importance_weight` of criterion $k$ in rubric group $j$, and $c_{jk} \in \{0, 1\}$ is the binary judgment outcome.

2. **Dimension Score Formula**:
   $$\text{DimensionScore}_d = 10 \times \frac{1}{|R_d|} \sum_{r \in R_d} \text{Rating}_r$$
   where $R_d$ represents the set of 1–10 ratings across the eight holistic dimensions evaluated by the vision judge.

3. **Final Benchmark Score**:
   $$\text{FinalScore} = \frac{1}{8} \sum_{d=1}^{8} \text{DimensionScore}_d$$
   The final score is the unweighted mean of all eight dimension scores, with no catastrophic-failure or scene-fidelity caps. Incomplete outputs or missing evaluator renders are treated as engineering failures yielding zero score for the task [docs/evaluation.md:25-30]().

*Sources: [docs/evaluation.md:25-30]()*

## Adaptive 8-View Protocol

The evaluation pipeline enforces an **adaptive 8-view protocol** to capture comprehensive visual evidence from submitted Blender project files (`final.blend`) [docs/evaluation.md:19-22]():

- **View Selection**: A rendering agent dynamically selects eight canonical viewing angles from the actual 3D scene geometry.
- **Runtime Constraints**: Renders execute under strict runtime guards: Cycles engine, 64 samples, and 1024×1024 resolution [docs/evaluation.md:19-20]().
- **Corrective Re-renders**: The renderer validates each output PNG. If visual anomalies or framing errors occur, the renderer may correct each view at most twice (up to three total attempts per output path).
- **Startup Hooks**: A Blender startup hook logs the active render engine, sample count, compute device, and completion status, actively rejecting fourth-attempt overflows [docs/evaluation.md:19-20]().

```mermaid
graph TD
    A["FinalBlendWorkspace"] -->|OpenProject| B["Adaptive8ViewProtocol"]
    B -->|RenderAttempt| C["CyclesRenderer1024x1024"]
    C -->|ValidatePNG| D{IsOutputValid}
    D -->|FailWithRetriesLeft| E["CorrectiveReRender"]
    E --> C
    D -->|Pass| F["EvidenceImageCatalog"]
    D -->|ExceededMaxRetries| G["RuntimeValidationError"]
```
*Sources: [docs/evaluation.md:19-22]()*

## Documentation and Paper Assets

The benchmark design is thoroughly documented through project files and academic paper assets stored within the repository structure [docs/BlenderWorld__Benchmarking_Visual_Agents_for_3D_Creation_from_Real_World_References.pdf:1-47444, docs/evaluation.md:1-45, docs/assets/benchmark-overview.jpg:1-34, docs/assets/evaluation-pipeline.png:1-15]():

- **Paper Asset**: `docs/BlenderWorld__Benchmarking_Visual_Agents_for_3D_Creation_from_Real_World_References.pdf` provides the foundational academic framing, experimental design principles, and quantitative validation results [docs/BlenderWorld__Benchmarking_Visual_Agents_for_3D_Creation_from_Real_World_References.pdf:1-47444]().
- **Evaluation Guide**: `docs/evaluation.md` details environment specifications, runtime guard rails, and scoring semantics [docs/evaluation.md:1-44]().
- **Visual Figures**: Architecture diagrams and benchmark overview schematics reside under `docs/assets/` (e.g., `docs/assets/benchmark-overview.jpg` and `docs/assets/evaluation-pipeline.png`) [docs/assets/benchmark-overview.jpg:1-34, docs/assets/evaluation-pipeline.png:1-15]().

*Sources: [docs/BlenderWorld__Benchmarking_Visual_Agents_for_3D_Creation_from_Real_World_References.pdf:1-47444](), [docs/evaluation.md:1-44](), [docs/assets/benchmark-overview.jpg:1-34](), [docs/assets/evaluation-pipeline.png:1-15]()*

---

# Page: CLI and Dataset Layer

# CLI and Dataset Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blenderworld/cli.py](blenderworld/cli.py)
- [blenderworld/data.py](blenderworld/data.py)

</details>



This page provides a high-level overview of the `bw` command-line interface and the dataset data model for BlenderWorld. The CLI and dataset layer serve as the local control plane for benchmark interaction, validation, task staging, submission packaging, and orchestration.

For specific details, consult the child pages:
- [bw Command Reference](#2.1) — Subcommands, argument flags, default settings, and environment variable overrides.
- [Dataset Format and Verification](#2.2) — `dataset.jsonl` schema, task identifiers, resource integrity, and `SHA256SUMS`/manifest validation rules.
- [Task Preparation and Submissions](#2.3) — Generator input staging (`prepare()`), submission ZIP requirements, and packing structures.

Title: CLI and Dataset Architecture Mapping
```mermaid
graph TD
subgraph NaturalLanguageSpace["Natural Language Space"]
DownloadCmd["Download Dataset"] --> VerifyCmd["Verify Dataset"]
ListCmd["List Tasks By Modality"] --> PrepareCmd["Prepare Task Staging"]
PackCmd["Pack Model Outputs"] --> EvalCmd["Evaluate Submissions"]
end
subgraph CodeEntitySpace["Code Entity Space"]
MainParser["blenderworld/cli.py:main()"] --> Snapshot["huggingface_hub:snapshot_download"]
MainParser --> VerifyFn["blenderworld/data.py:verify()"]
MainParser --> PrepareFn["blenderworld/data.py:prepare()"]
MainParser --> LoadTasksFn["blenderworld/data.py:load_tasks()"]
MainParser --> PackSubFn["blenderworld/submissions:pack_submission()"]
MainParser --> EvalFn["blenderworld/evaluation:evaluate()"]
end
DownloadCmd -.-> MainParser
VerifyCmd -.-> VerifyFn
ListCmd -.-> LoadTasksFn
PrepareCmd -.-> PrepareFn
PackCmd -.-> PackSubFn
EvalCmd -.-> EvalFn
```
Sources: `blenderworld/cli.py:10-83`, `blenderworld/data.py:47-127`

---

## 2.1 bw Command Surface Overview

The BlenderWorld command-line utility is exposed via the `bw` entrypoint script, implemented using Python's `argparse` module in `blenderworld/cli.py:10-53`. It manages the entire local lifecycle of tasks—from dataset downloading and integrity checking to Harbor exports and evaluation scoring.

Subcommands accept parameters corresponding to task datasets, execution flags, and model endpoints. Environment variables such as `BLENDER_BIN`, `RENDER_AGENT_MODEL`, and `JUDGE_MODEL` provide configuration overrides for execution runtime paths and API models.

For comprehensive flag descriptions, defaults, and error codes, see [bw Command Reference](#2.1).

Sources: `blenderworld/cli.py:10-83`

---

## 2.2 Dataset Architecture and Verification Invariants

BlenderWorld is distributed as a self-contained portable dataset comprising 223 benchmark tasks across text, image, and video modalities. The dataset layout relies on a centralized `dataset.jsonl` index, task-specific asset folders under `tasks/bw_XXXX/`, rubric files (`rubrics.json`), and release-wide cryptographic verification files (`SHA256SUMS` and `manifest.json`).

Integrity validation is handled by `blenderworld/data.py:verify()`, which checks file size counts, SHA256 hashes, path containment constraints via `resolve()`, and rubric schema rules.

Title: Dataset Validation Flow
```mermaid
graph TD
subgraph TaskDataModel["Task Data Model"]
DatasetJsonl["dataset.jsonl"] --> TaskJson["tasks/bw_XXXX/task.json"]
TaskJson --> RubricJson["tasks/bw_XXXX/rubrics.json"]
ResourceFields["attachments/reference_images"] --> Sha256Sums["SHA256SUMS"]
end
subgraph ValidationEngine["Validation Engine"]
VerifyFunc["blenderworld/data.py:verify()"] --> LoadTasks["blenderworld/data.py:load_tasks()"]
VerifyFunc --> Sha256Check["blenderworld/data.py:sha256()"]
VerifyFunc --> ResolvePath["blenderworld/data.py:resolve()"]
end
DatasetJsonl -.-> LoadTasks
Sha256Sums -.-> Sha256Check
TaskJson -.-> ResolvePath
```
Sources: `blenderworld/data.py:1-108`

For full schema specifications and validation rules, see [Dataset Format and Verification](#2.2).

---

## 2.3 Task Preparation and Model Submissions

Before a generator model produces a 3D asset for a specific task, generator-visible inputs must be staged using the `prepare()` function defined in `blenderworld/data.py:111-127`. This procedure extracts only the prompt text (`query.txt`), input metadata (`input.json`), and associated reference files into an isolated directory, keeping scoring rubrics hidden.

Once generation completes, model outputs including `final.blend` must be packed into a task submission ZIP (`bw_XXXX.zip`) using `pack_submission()`.

For exact staging layouts and submission structure specifications, see [Task Preparation and Submissions](#2.3).

Sources: `blenderworld/data.py:111-127`, `blenderworld/cli.py:63-65`

---

# Page: bw Command Reference

# bw Command Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [blenderworld/__main__.py](blenderworld/__main__.py)
- [blenderworld/cli.py](blenderworld/cli.py)

</details>



## Purpose and Scope

The `bw` command-line interface serves as the primary orchestration tool for the BlenderWorld benchmark ecosystem. It coordinates the end-to-end task lifecycle, encompassing frozen dataset retrieval from Hugging Face [blenderworld/cli.py:13](), structural verification [blenderworld/cli.py:17](), task inventory listing [blenderworld/cli.py:19](), agent workspace preparation [blenderworld/cli.py:22](), submission packaging [blenderworld/cli.py:26](), Harbor container task exports [blenderworld/cli.py:30](), and parallelized multi-model evaluation [blenderworld/cli.py:40](). 

This reference details every subcommand, their flag configurations, default fallback values, and environment variable bindings.

Sources: `blenderworld/cli.py:10-83`

---

## CLI Entrypoint and Command Routing Architecture

The CLI is initialized via the package entrypoint `python -m blenderworld`, which invokes `blenderworld/__main__.py` to execute `main()` defined in `blenderworld/cli.py`. Argument parsing is handled through Python's `argparse` module, dispatching parsed arguments to underlying library modules (`huggingface_hub`, `blenderworld.data`, `blenderworld.submissions`, `blenderworld.harbor_export`, and `blenderworld.evaluation`).

```mermaid
graph TD
    A["User Command: python -m blenderworld"] --> B["blenderworld/__main__.py:main()"]
    B --> C["blenderworld/cli.py:main()"]
    C --> D["argparse.ArgumentParser(prog='bw')"]
    
    D -->|"download"| E["huggingface_hub.snapshot_download"]
    D -->|"verify"| F["blenderworld.data.verify()"]
    D -->|"list"| G["blenderworld.data.load_tasks()"]
    D -->|"prepare"| H["blenderworld.data.prepare()"]
    D -->|"pack-submission"| I["blenderworld.submissions.pack_submission()"]
    D -->|"export-harbor"| J["blenderworld.harbor_export.export_harbor()"]
    D -->|"evaluate"| K["blenderworld.evaluation.evaluate()"]

    style A fill:#none,stroke:#333,stroke-width:2px
    style C fill:#none,stroke:#333,stroke-width:2px
    style K fill:#none,stroke:#333,stroke-width:2px
```
*Sources: `blenderworld/__main__.py:1-4`, `blenderworld/cli.py:10-83`*

---

## Subcommand Reference

### 1. `download`

Retrieves the frozen BlenderWorld dataset snapshot from the Hugging Face hub repository.

* **Arguments & Flags:**
  * `--repo-id` *(str)*: Hugging Face repository identifier. **Default:** `"Qwen/BlenderWorld"` [blenderworld/cli.py:14]().
  * `--revision` *(str)*: Git branch, tag, or commit SHA for pinning revisions. **Default:** `"main"` [blenderworld/cli.py:15]().
  * `--output` *(str)*: Local target directory for the dataset snapshot. **Default:** `"data/BlenderWorld"` [blenderworld/cli.py:16]().
* **Execution Flow:** Invokes `huggingface_hub.snapshot_download` [blenderworld/cli.py:56-57] followed immediately by a integrity check via `verify(args.output)` [blenderworld/cli.py:58]().

Sources: `blenderworld/cli.py:13-16`, `blenderworld/cli.py:55-58`

---

### 2. `verify`

Inspects a local dataset directory, validating task contents, asset paths, and cryptographic checksum manifests.

* **Positional Arguments:**
  * `dataset` *(str)*: Path to the local dataset directory [blenderworld/cli.py:18]().
* **Execution Flow:** Calls `verify(args.dataset)` to evaluate schema conformance and resource existence [blenderworld/cli.py:60]().

Sources: `blenderworld/cli.py:17-18`, `blenderworld/cli.py:60`

---

### 3. `list`

Filters and outputs summary metadata for tasks contained within the dataset.

* **Positional Arguments:**
  * `dataset` *(str)*: Path to the local dataset directory [blenderworld/cli.py:20]().
* **Flags:**
  * `--modality` *(str)*: Filter tasks by input modality. **Choices:** `text`, `image`, `video` [blenderworld/cli.py:21]().
* **Execution Flow:** Iterates through `load_tasks(args.dataset)`, filtering records matching the requested modality constraint and projecting `task_id`, `modality`, and `rubric_count` [blenderworld/cli.py:66-68]().

Sources: `blenderworld/cli.py:19-21`, `blenderworld/cli.py:66-68`

---

### 4. `prepare`

Stages generator-visible inputs for a specific task into an isolated workspace directory.

* **Flags:**
  * `--dataset` *(str)*: Path to the local dataset directory *(Required)* [blenderworld/cli.py:23]().
  * `--task-id` *(str)*: Neutral task identifier (e.g., `bw_0001`) *(Required)* [blenderworld/cli.py:24]().
  * `--output` *(str)*: Target directory for staged query assets *(Required)* [blenderworld/cli.py:25]().
* **Execution Flow:** Calls `prepare(args.dataset, args.task_id, args.output)` to generate `query.txt`, `input.json`, and link necessary reference media [blenderworld/cli.py:61-62]().

Sources: `blenderworld/cli.py:22-25`, `blenderworld/cli.py:61-62`

---

### 5. `pack-submission`

Packages generated model outputs into a standardized evaluation submission ZIP file.

* **Flags:**
  * `--source` *(str)*: Output directory or interim ZIP containing `final.blend` at its root *(Required)* [blenderworld/cli.py:27]().
  * `--task-id` *(str)*: Neutral task identifier *(Required)* [blenderworld/cli.py:28]().
  * `--output` *(str)*: File path for the resulting submission archive (e.g., `submissions/bw_XXXX.zip`) *(Required)* [blenderworld/cli.py:29]().
* **Execution Flow:** Invokes `pack_submission(args.source, args.task_id, args.output)` [blenderworld/cli.py:63-65]().

Sources: `blenderworld/cli.py:26-29`, `blenderworld/cli.py:63-65`

---

### 6. `export-harbor`

Exports BlenderWorld tasks into self-contained Harbor benchmark structures. Requires Python 3.12+.

* **Flags:**
  * `--dataset` *(str)*: Path to the local dataset directory *(Required)* [blenderworld/cli.py:31]().
  * `--output` *(str)*: Target output directory for exported Harbor tasks *(Required)* [blenderworld/cli.py:32]().
  * `--namespace` *(str)*: Namespace prefix for Harbor tasks. **Default:** `"Qwen"` [blenderworld/cli.py:33]().
  * `--task-id` *(list)*: Specific task IDs to export; supports multi-flag accumulation via `action="append"` [blenderworld/cli.py:34]().
  * `--cpus` *(int)*: Allocated vCPUs per container. **Default:** `8` [blenderworld/cli.py:35]().
  * `--memory-mb` *(int)*: Allocated container memory in megabytes. **Default:** `16384` [blenderworld/cli.py:36]().
  * `--gpus` *(int)*: Allocated GPU count. **Default:** `0` [blenderworld/cli.py:37]().
  * `--agent-timeout` *(int)*: Agent generation timeout in seconds. **Default:** `14400` [blenderworld/cli.py:38]().
  * `--verifier-timeout` *(int)*: Verifier execution timeout in seconds. **Default:** `28800` [blenderworld/cli.py:39]().
* **Execution Flow:** Calls `export_harbor(...)` with the parsed resource allocation parameters [blenderworld/cli.py:69-73]().

Sources: `blenderworld/cli.py:30-39`, `blenderworld/cli.py:69-73`

---

### 7. `evaluate`

Orchestrates the evaluation pipeline, executing adaptive rendering, scene inspection, rubric scoring, and dimension rating on submission ZIPs.

* **Flags & Environment Variable Overrides:**

| Flag | Type / Choices | Default / Fallback Source | Description |
| :--- | :--- | :--- | :--- |
| `--dataset` | `str` *(Required)* | None [blenderworld/cli.py:41]() | Path to local dataset directory |
| `--submissions` | `str` *(Required)* | None [blenderworld/cli.py:42-43]() | Directory containing `bw_XXXX.zip` files or a direct path to a single task ZIP |
| `--output` | `str` *(Required)* | None [blenderworld/cli.py:44]() | Output directory for evaluation run artifacts (`summary.json`, `results.csv`) |
| `--task-id` | `str` (Multi) | None [blenderworld/cli.py:45]() | Restrict evaluation to specified task IDs (accumulating action) |
| `--dry-run` | Flag | `False` [blenderworld/cli.py:46]() | Generate execution plan without executing Blender or model calls |
| `--resume` | Flag | `False` [blenderworld/cli.py:47]() | Resume an incomplete evaluation run using existing workspace states |
| `--blender-bin` | `str` | `os.environ.get("BLENDER_BIN", "blender")` [blenderworld/cli.py:48]() | Path to the Blender 4.2.10 binary executable |
| `--render-agent-model` | `str` | `os.environ.get("RENDER_AGENT_MODEL", "gpt-5.6-terra")` [blenderworld/cli.py:49]() | Model identifier used by the render agent |
| `--agent-judge-model` | `str` | `os.environ.get("AGENT_JUDGE_MODEL", "gpt-5.6-terra")` [blenderworld/cli.py:50]() | Model identifier for Agent-as-Judge inspection |
| `--judge-model` | `str` | `os.environ.get("JUDGE_MODEL", "gpt-5.6-terra")` [blenderworld/cli.py:51]() | Model identifier for VLM binary rubric judging |
| `--judge-api-endpoint` | `str` | `os.environ.get("JUDGE_API_ENDPOINT", "https://api.openai.com/v1/chat/completions")` [blenderworld/cli.py:52]() | Chat Completions API endpoint URL |

* **Execution Flow and Exit Codes:**
  * Invokes `evaluate(args)` [blenderworld/cli.py:75]().
  * Dumps run JSON results to stdout [blenderworld/cli.py:77]().
  * Exits with status code `2` if evaluation encounters unhandled failures where succeeded task counts mismatch total task denominators (excluding dry runs) [blenderworld/cli.py:78-79](). Otherwise returns `0` [blenderworld/cli.py:80]().

```mermaid
graph TD
    A["bw evaluate CLI Arguments"] --> B["blenderworld.cli.evaluate(args)"]
    
    subgraph "Environment Variable Fallbacks"
        C1["BLENDER_BIN"] --> B
        C2["RENDER_AGENT_MODEL"] --> B
        C3["AGENT_JUDGE_MODEL"] --> B
        C4["JUDGE_MODEL"] --> B
        C5["JUDGE_API_ENDPOINT"] --> B
    end

    B --> D{"args.dry_run?"}
    D -->|True| E["Generate plan.json (No execution)"]
    D -->|False| F{"args.resume?"}
    
    F -->|True| G["Resume incomplete workspace"]
    F -->|False| H["Initialize fresh evaluation workspace"]

    G --> I["Execute Adaptive Rendering & Judging Pipeline"]
    H --> I
    
    I --> J["Write summary.json & results.csv"]
    J --> K{"Success Count Match?"}
    K -->|No| L["Exit Code 2 (Failure)"]
    K -->|Yes| M["Exit Code 0 (Success)"]

    style A fill:#none,stroke:#333,stroke-width:2px
    style B fill:#none,stroke:#333,stroke-width:2px
    style I fill:#none,stroke:#333,stroke-width:2px
    style L fill:#none,stroke:#333,stroke-width:2px
    style M fill:#none,stroke:#333,stroke-width:2px
```
*Sources: `blenderworld/cli.py:40-53`, `blenderworld/cli.py:75-80`*

---

## Exception Handling and Process Termination

All subcommands are wrapped in a top-level `try...except` block within `blenderworld/cli.py`. Caught exceptions of type `OSError`, `ValueError`, or `RuntimeError` are gracefully intercepted and written to `stderr` with a prefixed `bw: ` namespace, terminating the interpreter with exit code `2`.

```mermaid
graph TD
    A["Command Execution"] --> B{"Exception Raised?"}
    B -->|OSError / ValueError / RuntimeError| C["parser.exit(2, f'bw: {error}\n')"]
    B -->|None| D["Normal Exit Code 0 / 2"]

    style A fill:#none,stroke:#333,stroke-width:2px
    style C fill:#none,stroke:#333,stroke-width:2px
```
*Sources: `blenderworld/cli.py:54-82`*

---

# Page: Dataset Format and Verification

# Dataset Format and Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blenderworld/data.py](blenderworld/data.py)
- [docs/dataset.md](docs/dataset.md)

</details>



## Purpose and Scope
This page details the structural schema of the BlenderWorld dataset, the format of task records (`dataset.jsonl` and `task.json`), the resource field layout, scoring rubrics (`rubrics.json`), and the integrity verification implementation housed in `blenderworld/data.py`. It serves as a technical reference for how datasets are structured, parsed, and validated for benchmark execution.

Sources: [blenderworld/data.py:1-127](), [docs/dataset.md:1-58]()

---

## Dataset Layout and Task Schema
The BlenderWorld portable dataset consists of a root release directory containing flat metadata indexes, a release checksum file (`SHA256SUMS`), a manifest file (`manifest.json`), and a `tasks/` directory containing individual task bundles. Each line in `dataset.jsonl` represents a complete task record, which is identically mirrored by `task.json` within each task's subdirectory.

```text
BlenderWorld/
  dataset.jsonl
  rubrics.json
  annotation_notes.json
  manifest.json
  SHA256SUMS
  tasks/
    bw_0001/
      task.json
      query.txt
      rubric.json
      references/
      attachments/
      supplemental/
```

Task IDs conform strictly to the regex pattern `bw_\d{4}` and must be globally unique across the dataset [blenderworld/data.py:41-43](). The benchmark contains exactly 223 tasks partitioned into three modalities: `text` (78 tasks), `image` (130 tasks), and `video` (15 tasks) [blenderworld/data.py:50-52]().

Sources: [blenderworld/data.py:39-52](), [docs/dataset.md:5-23]()

---

## Resource Fields and Path Resolution
The dataset schema tracks external files via specialized resource fields defined as `RESOURCE_FIELDS` in `blenderworld/data.py`:

```python
RESOURCE_FIELDS = ("attachments", "supplemental_attachments", "reference_images",
                   "reference_videos", "rubric_reference_images")
```

Each entry within these fields contains a dataset-root-relative path (`path`), a task-directory-relative path (`task_relative_path`), exact byte size (`bytes`), and cryptographic hash (`sha256`) [blenderworld/data.py:80-86](), [docs/dataset.md:23-33]().

Path traversal and security invariants are enforced by the `resolve(root, relative)` helper function, which throws a `ValueError` if a relative path escapes the designated dataset root directory [blenderworld/data.py:31-36]().

```mermaid
graph TD
    A["dataset.jsonl"] --> B["load_tasks(root)"]
    B --> C["verify(root)"]
    C --> D["resolve(root, entry['path'])"]
    D --> E["sha256(path)"]
    E --> F["Check bytes and hash match"]
    
    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Path resolution and resource validation pipeline showing code entities from `blenderworld/data.py`.*

Sources: [blenderworld/data.py:11-36](), [blenderworld/data.py:80-87]()

---

## Rubrics and Evaluation Criteria Format
Scoring specifications are aggregated into a top-level `rubrics.json` file as well as distributed per-task `rubric.json` files [blenderworld/data.py:53-66](), [docs/dataset.md:8-17](). 

Each evaluation rubric defines a list of binary criteria (`rubrics`) [blenderworld/data.py:67-74](). Every criterion item must adhere to strict validation rules:
- `score_values`: Must be strictly `[0, 1]` [blenderworld/data.py:70-72]().
- `importance_weight`: Must be an integer weighting of `1`, `2`, or `3` [blenderworld/data.py:71-72]().
- `evidence_type`: Must belong to the set `{"scene_summary", "render", "either"}` [blenderworld/data.py:73-74]().

The total number of criteria across all tasks sums precisely to `2651` [blenderworld/data.py:89-90]().

| Field | Description | Constraints |
| :--- | :--- | :--- |
| `id` | Unique criterion identifier within task rubric | Must be unique per task [blenderworld/data.py:67-69]() |
| `criterion` | Natural language description of evaluation goal | Text string |
| `pass_condition` | Requirements for a passing score | Text string |
| `fail_condition` | Requirements for a failing score | Text string |
| `importance_weight` | Relative weight of criterion | `1`, `2`, or `3` [blenderworld/data.py:71-72]() |
| `evidence_type` | Required verification evidence channel | `scene_summary`, `render`, or `either` [blenderworld/data.py:73-74]() |

Sources: [blenderworld/data.py:53-74](), [docs/dataset.md:25-38]()

---

## Verification Invariants in `data.py`
The `verify(root)` function in `blenderworld/data.py` acts as the definitive integrity check for the local dataset layout [blenderworld/data.py:47-108](). It enforces several cryptographic and structural invariants:

1. **Task Count and Modality Balance:** Asserts that loaded task rows match expected counts per modality [blenderworld/data.py:50-52]().
2. **Rubric Index Uniformity:** Validates that `rubrics.json` contains exactly 223 matching task schemas [blenderworld/data.py:53-56]().
3. **Task-Local Consistency:** Ensures `task.json`, `query.txt`, and local `rubric.json` contents precisely mirror index definitions without discrepancy [blenderworld/data.py:58-69]().
4. **Attachment and Media Integrity:** Confirms that all declared attachments, reference images, reference videos, and rubric attachments exist on disk and match their stored SHA-256 digests computed via `sha256(path)` [blenderworld/data.py:75-87]().
5. **Release Checksums (`SHA256SUMS`):** Verifies every file against a release manifest list, confirming that no unmanaged or corrupted files exist in the tree [blenderworld/data.py:91-103]().
6. **Manifest Coverage:** Validates `manifest.json` against actual file inventories [blenderworld/data.py:104-106]().

```mermaid
graph TD
    Root["verify(root)"] --> LoadTasks["load_tasks(root)"]
    Root --> CheckRubrics["Read rubrics.json"]
    LoadTasks --> CheckRows["Validate Modalities & IDs (bw_XXXX)"]
    CheckRubrics --> LoopTasks["Iterate task rows"]
    LoopTasks --> VerifyTaskJson["Match task.json"]
    LoopTasks --> VerifyQuery["Match query.txt via resolve()"]
    LoopTasks --> VerifyRubric["Match rubric.json & criteria limits"]
    LoopTasks --> VerifyResources["Check RESOURCE_FIELDS & sha256()"]
    VerifyResources --> CheckSums["Verify SHA256SUMS Inventory"]
    CheckSums --> CheckManifest["Verify manifest.json coverage"]

    style Root fill:none,stroke:#000,stroke-width:2px
    style LoadTasks fill:none,stroke:#000,stroke-width:2px
    style CheckRubrics fill:none,stroke:#000,stroke-width:2px
    style CheckRows fill:none,stroke:#000,stroke-width:2px
    style LoopTasks fill:none,stroke:#000,stroke-width:2px
    style VerifyTaskJson fill:none,stroke:#000,stroke-width:2px
    style VerifyQuery fill:none,stroke:#000,stroke-width:2px
    style VerifyRubric fill:none,stroke:#000,stroke-width:2px
    style VerifyResources fill:none,stroke:#000,stroke-width:2px
    style CheckSums fill:none,stroke:#000,stroke-width:2px
    style CheckManifest fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Comprehensive execution flow of `verify(root)` in `blenderworld/data.py`.*

Sources: [blenderworld/data.py:47-108]()

---

# Page: Task Preparation and Submissions

# Task Preparation and Submissions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blenderworld/data.py](blenderworld/data.py)
- [blenderworld/submissions.py](blenderworld/submissions.py)
- [docs/submissions.md](docs/submissions.md)

</details>



This page covers the technical mechanisms for task preparation and model submission handling in BlenderWorld. It details how the dataset prepares generator-visible inputs using `prepare()` [blenderworld/data.py:111](), and how model outputs are validated, packaged, and inspected via `pack_submission()` and internal submission parsing logic [blenderworld/submissions.py:135]().

---

## 1. Task Preparation and Staging (`prepare()`)

Before a generation model or agent interacts with a task, the benchmark runtime stages the isolated environment resources. The `prepare()` function in `blenderworld/data.py` extracts only generator-visible inputs, leaving confidential scoring rubrics concealed inside the core dataset [blenderworld/data.py:111-112]().

### Staging Data Flow

```mermaid
graph TD
    "DatasetRoot" -->|"load_tasks()"| A["blenderworld/data.py:load_tasks"]
    A -->|"Match task_id"| B["blenderworld/data.py:prepare"]
    B -->|"Write text"| C["query.txt"]
    B -->|"Resolve and Copy"| D["attachments/images/videos"]
    B -->|"Write JSON"| E["input.json"]
    
    subD["Code Entities"]
    style subD fill:none,stroke:none
    
    classDef default stroke:#000,fill:#fff;
```
*Sources: [blenderworld/data.py:39-44](), [blenderworld/data.py:111-127]()*

### Implementation Details

When invoked, `prepare(root, task_id, output)` performs the following steps:
1. Locates the task record matching `task_id` via `load_tasks()` [blenderworld/data.py:114]().
2. Creates the target output directory with strict non-overwrite semantics (`output.mkdir(parents=True, exist_ok=False)`) [blenderworld/data.py:117]().
3. Writes the generation prompt to `query.txt` [blenderworld/data.py:118]().
4. Iterates through resource fields (`attachments`, `reference_images`, `reference_videos`), safely resolving and copying assets into the output directory structure using `resolve()` to prevent path traversal [blenderworld/data.py:120-125]().
5. Generates an `input.json` file cataloging the `task_id`, the `query_file` path, and a list of relative file dependencies [blenderworld/data.py:126]().

*Sources: [blenderworld/data.py:111-127]()*

---

## 2. Submission Contract and Directory Layout

A submission in BlenderWorld is encapsulated in a single ZIP archive per task [docs/submissions.md:3](). The contract requires specific layout constraints and naming conventions to ensure the automated evaluation pipeline can ingest the project file without ambiguity.

### Expected Layout

```text
bw_0001.zip
  final.blend                 # required: primary project at the ZIP root
  textures/                   # optional: dependencies used by the project
    wood.png
  outputs/                    # optional: images, videos, mesh exports, etc.
    render.png
    animation.mp4
  submission.json             # optional: generated by bw pack-submission
```
*Sources: [docs/submissions.md:12-21]()*

### Structural Constraints
- **Primary Project**: `final.blend` must reside directly at the root of the ZIP archive [docs/submissions.md:8](), [blenderworld/submissions.py:121-122](). Wrapping directories (e.g., `bw_0001/final.blend`) are strictly prohibited [docs/submissions.md:28]().
- **Blender Version**: Projects must be compatible with Blender **4.2.10** [docs/submissions.md:8]().
- **Path Portability**: All dependencies must use relative paths or be packed directly inside the directory structure [docs/submissions.md:9-10]().
- **Limits**: Archives are constrained to a maximum of `100,000` members and `20 GiB` of uncompressed data (`MAX_FILES`, `MAX_BYTES`) [blenderworld/submissions.py:20-21]().

*Sources: [docs/submissions.md:1-36](), [blenderworld/submissions.py:17-21]*

---

## 3. Submission Packing and Inspection Logic

The `blenderworld/submissions.py` module manages packaging, security auditing, and manifest validation for submissions.

### Inspection Architecture

```mermaid
graph TD
    A["bw pack-submission"] -->|"Call"| B["blenderworld/submissions.py:pack_submission"]
    B -->|"Validate Source"| C["blenderworld/submissions.py:_payload"]
    C -->|"Directory Source"| D["blenderworld/submissions.py:_directory"]
    C -->|"Archive Source"| E["blenderworld/submissions.py:_archive"]
    D -->|"Validate Path"| F["blenderworld/submissions.py:_name"]
    E -->|"Validate Path"| F
    E -->|"Check Manifest"| G["blenderworld/submissions.py:_check_manifest"]
    B -->|"Write ZIP & Hashes"| H["Output ZIP"]

    subD["Code Entities"]
    style subD fill:none,stroke:none

    classDef default stroke:#000,fill:#fff;
```
*Sources: [blenderworld/submissions.py:24-161]()*

### Key Functions and Validation Rules

- **`_name(name)`**: Validates member paths, ensuring no absolute paths, backslashes, null bytes, or `..` parent-directory traversals occur (`ValueError("Archive member escapes its root")`) [blenderworld/submissions.py:24-30]().
- **`_archive(source)`**: Context manager that opens submission ZIP files, verifies member counts (`MAX_FILES`), uncompressed sizes (`MAX_BYTES`), and rejects symbolic links or special device files [blenderworld/submissions.py:43-74]().
- **`_directory(source)`**: Context manager that recursively scans an uncompressed model output directory, asserting that no symlinks or special files are present [blenderworld/submissions.py:77-92]().
- **`_check_manifest(files, read, task_id)`**: Optional validation step for `submission.json`. It verifies that the manifest format matches `blenderworld-submission-v1`, confirms the `task_id`, and asserts that every delivered file matches its SHA-256 hash counterpart recorded in the manifest mapping [blenderworld/submissions.py:94-110]().
- **`pack_submission(source, task_id, output)`**: Packages a model's output directory or standard ZIP into a verified submission archive, writing out SHA-256 checksums to `submission.json` via a temporary staging file [blenderworld/submissions.py:135-161]().

*Sources: [blenderworld/submissions.py:1-211]()*

---

# Page: Evaluation Pipeline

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

# Page: Evaluation Orchestration

# Evaluation Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blenderworld/evaluation.py](blenderworld/evaluation.py)
- [docs/evaluation.md](docs/evaluation.md)

</details>



The evaluation orchestration layer manages the end-to-end execution of benchmark runs, transforming raw `.zip` submissions into validated numerical scores. It handles run-level concurrency control via process locks, reproducibility verification through `plan.json`, isolated per-task staging directories, evidence preparation, invocation of judging modules, score validation, and final data aggregation into `summary.json` and `results.csv`.

Sources: `blenderworld/evaluation.py:1-125` [blenderworld/evaluation.py:1-125](), `docs/evaluation.md:1-45` [docs/evaluation.md:1-44]()

---

## Evaluation Lifecycle and Execution Flow

The evaluation orchestrator coordinates a series of deterministic steps for every task in a dataset. When a run is initiated via the command line interface, the orchestrator acquires an exclusive run lock, initializes or verifies `plan.json`, prepares isolated workspaces, executes structural and visual scoring modules, validates the resulting JSON payloads, and compiles aggregate metrics.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["Initiate Evaluation Run"] --> B["Acquire Run Lock"]
        B --> C["Verify or Create plan.json"]
        C --> D["Prepare Task Directory"]
        D --> E["Execute Agent & Vision Judges"]
        E --> F["Validate Scores"]
        F --> G["Aggregate to summary.json & results.csv"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        H["bw evaluate CLI"] --> I["fcntl.flock (lock file)"]
        I --> J["tree_hashes() / plan.json check"]
        J --> K["prepare_evaluation()"]
        K --> L["score_task() / run_module()"]
        L --> M["validate_score()"]
        M --> N["write_json() / csv.writer"]
    end

    A -.-> H
    B -.-> I
    C -.-> J
    D -.-> K
    E -.-> L
    F -.-> M
    G -.-> N
```
*Figure 1: Bridge from execution phases to implementation functions in `blenderworld/evaluation.py`.*

Sources: `blenderworld/evaluation.py:26-125` [blenderworld/evaluation.py:26-125]()

---

## Run Control: Locking, `plan.json`, Dry-Run, and Resume

To prevent race conditions and ensure reproducibility across distributed or concurrent local testing environments, the orchestrator enforces strict run control policies.

### Run Locking and `plan.json`
Before executing tasks, the orchestrator writes or verifies a `plan.json` file in the output run directory. This file captures code hashes, task set manifests, rubric definitions, original submission file hashes, model identifiers, and the global `PROTOCOL` configuration dictionary defined in `blenderworld/evaluation.py:20-24` [blenderworld/evaluation.py:20-24]. 

Resuming a run (`--resume`) requires an exact match against the existing `plan.json`. If an inconsistency is detected between the current execution environment and a prior partial run, execution aborts to prevent corrupting benchmark histories. Simultaneous execution against the same output directory is blocked by acquiring an exclusive lock using file descriptors and `fcntl.flock()`.

### Dry-Run Mode
When invoked with `--dry-run`, the orchestrator inspects the selected task set and submission inventory, validates that all required `.zip` archives exist under `submissions/`, and outputs the execution plan without incurring model API costs or rendering frames.

Sources: `blenderworld/evaluation.py:20-24` [blenderworld/evaluation.py:20-24](), `docs/evaluation.md:33-45` [docs/evaluation.md:33-44]()

---

## Per-Task Directory Layout and Artifacts

For each task processed during a run, the orchestrator creates an isolated subdirectory under `tasks/<task_id>/` via `prepare_evaluation()` [blenderworld/evaluation.py:48-76](). This directory acts as the self-contained execution context for rendering, scene inspection, and rubric evaluation.

```mermaid
graph TD
    TaskDir["tasks/<task_id>/"] --> Workspace[".eval_workspace/"]
    TaskDir --> SubArchive["submission_archive.json"]
    TaskDir --> Query["query.txt"]
    TaskDir --> Rubric["rubric.json"]
    TaskDir --> InputMedia["input_media_sha256.json"]
    TaskDir --> ImageAssets["image_assets/"]
    TaskDir --> RubricsBatch["rubrics_batch.json"]
    TaskDir --> AgentLog["agent_judge.log"]
    
    Workspace --> UnpackedFiles["Extracted final.blend & deliverables"]
    ImageAssets --> RefImages["Reference Images & Sampled Videos"]
```
*Figure 2: Per-task directory layout generated during `prepare_evaluation()`.*

The staging sequence performs the following operations:
1. Unpacks the submission archive into `.eval_workspace/` and records its manifest checksums in `submission_archive.json` [blenderworld/evaluation.py:52-53]().
2. Writes the natural language query prompt to `query.txt` [blenderworld/evaluation.py:54]().
3. Resolves and copies dataset-level rubric requirements to `rubric.json` and `rubrics_batch.json` [blenderworld/evaluation.py:55-56,76]().
4. Copies input media and reference images/videos into `image_assets/` for multimodal comparison [blenderworld/evaluation.py:59-70]().
5. Samples long-form reference videos into ordered frame sequences using `sample_video()` [blenderworld/evaluation.py:31-46]() and computes tree hashes of the submission workspace [blenderworld/evaluation.py:75]().

Sources: `blenderworld/evaluation.py:26-76` [blenderworld/evaluation.py:26-76]()

---

## Score Validation and Aggregation

Once evaluation modules finish executing, `validate_score()` [blenderworld/evaluation.py:88-112]() inspects the raw output dictionaries before they are committed to aggregate results.

```mermaid
graph TD
    subgraph ValidationPipeline ["Validation & Aggregation Flow"]
    RC["Raw Judge Output"] --> V1{{"Result ok and not dry_run?"}}
    V1 -->|No| Err["Raise ValueError"]
    V1 -->|Yes| V2{{"Check Rubric IDs & Binary Scores (0 or 1)"}}
    V2 -->|Invalid| Err
    V2 -->|Valid| V3{{"Check Dimension Scores (1-10)"}}
    V3 -->|Invalid| Err
    V3 -->|Valid| V4["Compute weighted_score_0_100 & dimension_score"]
    V4 --> V5{{"Verify Fused Score Formula: 0.5 * (rubric + dimension)"}}
    V5 -->|Mismatch| Err
    V5 -->|Match| Out["Commit to results.csv & summary.json"]
    end
```
*Figure 3: Data flow and validation checks executed inside `validate_score()`.*

### Validation Rules enforced by `validate_score()`
* **Execution Status**: The result dictionary must report `ok: true` and cannot originate from a dry-run [blenderworld/evaluation.py:89-90]().
* **Rubric Completeness**: All expected rubric IDs from `rubric.json` must be present with zero duplicates [blenderworld/evaluation.py:93-96]().
* **Binary Constraints**: Individual rubric scores must be strict binary integers (`0` or `1`) [blenderworld/evaluation.py:97-98]().
* **Dimension Constraints**: Holistic dimension ratings must be integers between `1` and `10` inclusive, matching all dimensions defined in `vision.DIMENSIONS` [blenderworld/evaluation.py:99-104]().
* **Fused Score Verification**: The orchestrator independently recalculates the fused score using the paper's 1:1 unweighted mean formula:

$$\text{Fused Score} = 0.5 \times (\text{Rubric Score} + \text{Dimension Score})$$

Any divergence greater than $10^{-6}$ raises a `ValueError` [blenderworld/evaluation.py:105-109]().

### Aggregation Outputs
Successfully validated task scores are written to `results.csv` and summarized alongside category and modality breakdowns in `summary.json`. Incomplete evaluations or engineering failures record a score of zero and retain error logs under the respective task directory.

Sources: `blenderworld/evaluation.py:88-112` [blenderworld/evaluation.py:88-112](), `docs/evaluation.md:25-45` [docs/evaluation.md:25-44]()

---

# Page: Render Agent and Blender Runtime Guard

# Render Agent and Blender Runtime Guard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blenderworld/blender_runtime.py](blenderworld/blender_runtime.py)
- [blenderworld/evaluators/asset_paths.py](blenderworld/evaluators/asset_paths.py)
- [blenderworld/render_agent.py](blenderworld/render_agent.py)

</details>



## Purpose and Scope

This page details the implementation of the adaptive 8-view evidence rendering system and the execution-time guardrails used in BlenderWorld evaluation. The subsystem consists of two primary components: the coding agent orchestrator (`render_agent.py`), which uses an LLM-based coding agent to inspect a submission and render eight complementary views, and the Blender runtime guard (`blender_runtime.py`), which hooks into Blender's execution lifecycle to enforce strict rendering invariants (Cycles render engine, 64 samples, 1024x1024 resolution) and limit corrective re-renders. Additionally, asset path resolution and denoiser compatibility handling (`asset_paths.py`) ensure robust headless execution across different systems.

Sources: `blenderworld/render_agent.py:1-131`(), `blenderworld/blender_runtime.py:1-66`(), `blenderworld/evaluators/asset_paths.py:1-164`()

---

## Architecture: Render Agent Orchestration

The render agent pipeline initializes a controlled execution environment, generates a prompt instructing an autonomous coding agent to render exactly eight views, invokes the agent via CLI subprocess, and validates the resulting image artifacts and tracking reports.

```mermaid
graph TD
    A["Agentic Evidence Request"] --> B["render_agent.py:normalize_blender_path"]
    B --> C["render_agent.py:run"]
    C --> D["render_agent.py:prompt_for"]
    C --> E["Subprocess Claude CLI Execution"]
    E --> F["render_agent.py:validate_views"]
    F --> G["Valid Multiview Evidence"]

    subgraph NaturalLanguageSpace
        A
    end

    subgraph CodeEntitySpace
        B
        C
        D
        E
        F
        G
    end
```

Sources: `blenderworld/render_agent.py:21-131`()

---

## Render Agent Implementation (`render_agent.py`)

The `render_agent.py` module orchestrates the rendering of visual evidence for submitted `.blend` files. 

### Constants and Configuration
The rendering protocol enforces strict specifications:
* `VIEW_COUNT`: Exactly `8` views must be generated `[blenderworld/render_agent.py:15]()`.
* `RESOLUTION`: Each view must be rendered at `1024` pixels square `[blenderworld/render_agent.py:16]()`.
* `SAMPLES`: Cycles sampling is fixed at `64` samples `[blenderworld/render_agent.py:17]()`.
* `MAX_CORRECTIVE_RERENDERS`: At most `2` corrective re-renders are permitted per view (3 total attempts) `[blenderworld/render_agent.py:18]()`.

### Path Normalization and Wrapper Generation
Before invoking the agent, `run()` normalizes the path to the Blender binary and writes a custom wrapper script at `evaluation/blender`. This wrapper executes Blender in background mode (`--background`), sets the exit code on failure, and preloads `blender_runtime.py` via the `--python` flag `[blenderworld/render_agent.py:99-111]`.

### Prompt Construction and Agent Invocation
The function `prompt_for()` constructs a detailed instruction payload for the agent, requiring it to inspect `query.txt`, `rubric.json`, and reference folders, then render complementary views into `evaluation/multiview/` `[blenderworld/render_agent.py:35-68]`. The agent is invoked via `subprocess.run()` running the `claude` CLI with restricted tool permissions (`Bash`, `Read`, `Write`, `Edit`, `Glob`, `Grep`) and disabled web access `[blenderworld/render_agent.py:122-126]`.

### View Validation
Once the agent completes execution, `validate_views()` verifies that:
1. Exactly `VIEW_COUNT` `.png` files exist in `evaluation/multiview/` `[blenderworld/render_agent.py:71-76]`.
2. The `render_agent_report.json` report matches the expected schema, view count, and engine `[blenderworld/render_agent.py:77-81]`.
3. Every image file conforms to the required `1024x1024` resolution using PIL validation `[blenderworld/render_agent.py:83-87]`.
4. The render attempt history in `render_attempts.json` confirms successful completion under Cycles with 64 samples and within the re-render limit `[blenderworld/render_agent.py:88-95]()`.

Sources: `blenderworld/render_agent.py:1-131`()

---

## Blender Runtime Guard (`blender_runtime.py`)

The `blender_runtime.py` script is loaded by Blender before executing scripts or rendering. It acts as an enforcement layer guaranteeing that rendering operations adhere strictly to benchmark criteria.

```mermaid
graph TD
    A["Blender Render Triggered"] --> B["blender_runtime.py:before"]
    B --> C["blender_runtime.py:update_attempt"]
    C --> D{"Check File & Path Validation"}
    D -- "Invalid path/non-PNG" --> E["Raise RuntimeError / Abort"]
    D -- "Valid path" --> F{"Check Attempt Count <= 3"}
    F -- "Exceeded" --> E
    F -- "Within limit" --> G{"Check Engine/Samples/Res"}
    G -- "Non-compliant" --> E
    G -- "Compliant" --> H["Record Attempt in render_attempts.json"]
    H --> I["Blender Executes Render"]
    I --> J["blender_runtime.py:after"]
    J --> K["Mark Attempt Completed in State"]

    subgraph NaturalLanguageSpace
        A
    end

    subgraph CodeEntitySpace
        B
        C
        D
        E
        F
        G
        H
        I
        J
        K
    end
```

Sources: `blenderworld/blender_runtime.py:1-66`()

### Version Verification and Asset Registration
The runtime guard asserts that the host Blender version matches Blender `4.2.10` exactly, raising a `RuntimeError` otherwise `[blenderworld/blender_runtime.py:14-15]`. It also registers evaluator asset paths `[blenderworld/blender_runtime.py:17]()`.

### Attempt Tracking and Invariant Enforcement (`update_attempt`)
The core enforcement logic resides in `update_attempt()`, which is bound to `render_pre` and `render_write` persistent handlers `[blenderworld/blender_runtime.py:20-65]`:
* **Path Locking**: It uses file locking (`fcntl.flock`) on `.render.lock` to safely read and write `render_attempts.json` concurrently across render processes `[blenderworld/render_agent.py:28-29]()`.
* **Path Validation**: Target render outputs must be `.png` files located within the designated `BLENDER_EVAL_VIEW_ROOT` folder `[blenderworld/render_agent.py:22-26]()`.
* **Attempt Limiting**: A maximum of 3 total attempts (initial render + 2 corrective re-renders) is permitted per view file. Exceeding this triggers a `RuntimeError` `[blenderworld/render_agent.py:36-37]()`.
* **Parameter Enforcement**: Active scene properties must use `CYCLES`, exactly `64` samples, `1024x1024` resolution, and `100%` resolution percentage `[blenderworld/render_agent.py:38-41]()`.

Sources: `blenderworld/blender_runtime.py:1-66`()`

---

## Asset Paths and Compatibility Management (`asset_paths.py`)

When evaluating archived `.blend` projects, missing absolute image paths or incompatible denoiser settings can cause headless render failures. The `asset_paths.py` module addresses this:

* **Workspace Resolution**: `workspace_for()` locates the `.eval_workspace` directory relative to the blend file path `[blenderworld/evaluators/asset_paths.py:16-29]()`.
* **Asset Relocation**: `find_asset()` searches the workspace for missing textures matching the original filename suffix without introducing ambiguous matches `[blenderworld/evaluators/asset_paths.py:32-52]()`.
* **Image Restoration**: `restore_images()` iterates over `bpy.data.images`, re-pointing unresolvable absolute file paths to local workspace copies and reloading them `[blenderworld/evaluators/asset_paths.py:55-96]()`.
* **Denoiser Compatibility**: `compatible_denoising()` safely downgrades unsupported `OPTIX` denoisers to `OPENIMAGEDENOISE` on CPU/non-OptiX hardware environments to prevent crashes while preserving render output quality `[blenderworld/evaluators/asset_paths.py:99-117]()`.

Sources: `blenderworld/evaluators/asset_paths.py:1-164`()

---

# Page: Judges and Evidence Routing

# Judges and Evidence Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blenderworld/evaluators/__init__.py](blenderworld/evaluators/__init__.py)
- [blenderworld/evaluators/evidence_checks.py](blenderworld/evaluators/evidence_checks.py)
- [blenderworld/evaluators/judge_blender_agent.py](blenderworld/evaluators/judge_blender_agent.py)
- [blenderworld/evaluators/judge_blender_binary_rubrics.py](blenderworld/evaluators/judge_blender_binary_rubrics.py)

</details>



## Purpose and Scope
This page details the implementation of the `blenderworld/evaluators` package [blenderworld/evaluators/__init__.py:1](), which routes different forms of evaluation evidence—such as rendered images, animation frames, exported files, and `.blend` scene graphs—to specialized judges. It covers read-only evidence checks and CLI log status validation [blenderworld/evaluators/evidence_checks.py:1-7](), the VLM-based binary rubric judge [blenderworld/evaluators/judge_blender_binary_rubrics.py:3-17](), and the scene-summary agent judge that interacts directly with Blender's Python API (`bpy`) [blenderworld/evaluators/judge_blender_agent.py:3-31]().

Sources: `blenderworld/evaluators/__init__.py:1-2` [blenderworld/evaluators/__init__.py:1](), `blenderworld/evaluators/evidence_checks.py:1-7` [blenderworld/evaluators/evidence_checks.py:1-7](), `blenderworld/evaluators/judge_blender_agent.py:1-31` [blenderworld/evaluators/judge_blender_agent.py:1-31](), `blenderworld/evaluators/judge_blender_binary_rubrics.py:1-17` [blenderworld/evaluators/judge_blender_binary_rubrics.py:1-17]()

---

## 1. Architecture and Evidence Routing Overview

The evaluation pipeline routes distinct types of generated assets to the appropriate evaluation engine. Visual deliverables and rendering outputs are processed by the VLM binary rubric judge [blenderworld/evaluators/judge_blender_binary_rubrics.py:3-17](), while scene-graph-dependent requirements (`scene_summary` or `either` evidence types) are routed to the coding agent judge, which executes inspection scripts inside a secure Blender execution context [blenderworld/evaluators/judge_blender_agent.py:3-31]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Rendered Multiview PNGs"] --> B["VLM Binary Rubric Judge"]
        C[".blend Scene Artifacts"] --> D["Agent-as-Judge BPY Execution"]
        E["CLI Execution Logs"] --> F["Evidence & Refusal Validator"]
    end

    subgraph "Code Entity Space"
        B --> G["judge_blender_binary_rubrics.py"]
        D --> H["judge_blender_agent.py"]
        F --> I["evidence_checks.py"]
        G --> J["vj.normalize_scores"]
        H --> K["normalize_agent_rubrics"]
        I --> L["cli_log_status"]
    end
```

Sources: `blenderworld/evaluators/evidence_checks.py:1-131` [blenderworld/evaluators/evidence_checks.py:1-131](), `blenderworld/evaluators/judge_blender_agent.py:3-31` [blenderworld/evaluators/judge_blender_agent.py:3-31](), `blenderworld/evaluators/judge_blender_binary_rubrics.py:3-17` [blenderworld/evaluators/judge_blender_binary_rubrics.py:3-17]()

---

## 2. Read-Only Evidence Helpers and CLI Log Validation (`evidence_checks.py`)

The `blenderworld/evaluators/evidence_checks.py` module provides helper utilities for scanning submission artifacts, verifying PNG image headers, computing inventories, and parsing CLI logs for API errors or content filter refusals without mutating task states [blenderworld/evaluators/evidence_checks.py:1-131]().

### Key Functions
- `cli_event_content_refusal(event)`: Inspects JSON log events to recognize API error status codes (e.g., HTTP 400) and content policy violations [blenderworld/evaluators/evidence_checks.py:19-65]().
- `cli_log_status(path)`: Scans every CLI event line from execution logs, capturing terminal results and tracking refusal states across parent and child tasks [blenderworld/evaluators/evidence_checks.py:68-79]().
- `png_metadata(path)`: Validates PNG `IHDR` headers, dimensions, bit depth, color type, and alpha channel transparency properties [blenderworld/evaluators/evidence_checks.py:82-103]().
- `file_inventory(root)`: Recursively inventories materialized files under `exports/` and `output/` directories to generate manifest structures [blenderworld/evaluators/evidence_checks.py:106-131]().

Sources: `blenderworld/evaluators/evidence_checks.py:1-251` [blenderworld/evaluators/evidence_checks.py:1-250]()

---

## 3. VLM Binary Rubric Judge (`judge_blender_binary_rubrics.py`)

The vision-based scoring engine evaluates multi-view renders against binary rubric lists using a Vision-Language Model (by default `gpt-5.6-terra`) [blenderworld/evaluators/judge_blender_binary_rubrics.py:3-62]().

### Execution Flow and Rules
- **Inputs**: Consumes `binary_rubrics_batch.json`, reference images, and rendered multi-view PNGs across a standardized `VIEW_ORDER` [blenderworld/evaluators/judge_blender_binary_rubrics.py:5-76]().
- **Resume Safety**: Skips existing per-task `judgement.json` files unless `--overwrite` is specified [blenderworld/evaluators/judge_blender_binary_rubrics.py:14-17]().
- **Scoring System**: Each rubric is scored strictly as `0` or `1` based on visual evidence present in the submitted views, guided by strict provenance rules distinguishing evaluator rerenders from author files [blenderworld/evaluators/judge_blender_binary_rubrics.py:90-145]().

Sources: `blenderworld/evaluators/judge_blender_binary_rubrics.py:1-2575` [blenderworld/evaluators/judge_blender_binary_rubrics.py:1-2574]()

---

## 4. Scene-Summary Agent Judge (`judge_blender_agent.py`)

While the VLM judge evaluates static renders, `blenderworld/evaluators/judge_blender_agent.py` spawns a coding agent per task to open the submitted `.blend` file using Blender's Python API (`bpy`) [blenderworld/evaluators/judge_blender_agent.py:3-31]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        M["Task .blend Submission"] --> N["Agent BPY Inspection Script"]
        N --> O["Cross-Check Sub-Verdicts: bpy_check & visual_check"]
        O --> P["Final Fused Rubric & Dimension Score"]
    end

    subgraph "Code Entity Space"
        M --> Q["judge_blender_agent.py"]
        Q --> R["_coerce_check"]
        Q --> S["normalize_agent_rubrics"]
        S --> T["vj.build_score_summary"]
        Q --> U["agent_bpy_dump.json & agent_judgement_raw.json"]
    end
```

### Cross-Check Enforcement and Audit Trail
- **Sub-Verdicts**: Each rubric evaluation emits two cross-check sub-verdicts: `bpy_check` (inspecting `.blend` internals) and `visual_check` (evaluating generated renders), each categorized as `pass`, `fail`, or `na` via `_coerce_check()` [blenderworld/evaluators/judge_blender_agent.py:88-101]().
- **Worst-of-Both Logic**: A rubric passes only if every applicable sub-verdict passes. Furthermore, any dimension flagged with a `render_conflict` is clamped into the lower score band [blenderworld/evaluators/judge_blender_agent.py:19-26]().
- **Audit Trail**: Persists raw outputs and execution records to `agent_bpy_dump.json` and `agent_judgement_raw.json` next to the final task judgement [blenderworld/evaluators/judge_blender_agent.py:27-30]().

Sources: `blenderworld/evaluators/judge_blender_agent.py:1-879` [blenderworld/evaluators/judge_blender_agent.py:1-878]()

---

# Page: Runtime Requirements and Validation

# Runtime Requirements and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blenderworld/evaluation.py](blenderworld/evaluation.py)
- [blenderworld/runtime.py](blenderworld/runtime.py)

</details>



The BlenderWorld evaluation and generation pipelines enforce strict environment and dependency constraints before executing resource-intensive tasks or incurring evaluator model API costs. This page documents the pinned versions for the runtime environment, the automated GPU backend probing routines, and the exception handling semantics governed by `RuntimeValidationError` in `blenderworld/runtime.py`.

---

## 1. Pinned Runtime Versions and Requirements

BlenderWorld maintains strict version pinning across its evaluation and generation stack to guarantee reproducibility across different testbeds. The exact requirements are declared via the `RUNTIME_VERSIONS` dictionary and exposed through the `requirements()` helper function `[blenderworld/runtime.py:17-49]`.

The system distinguishes between tools required for evaluation versus those required for end-to-end task generation:
* **Evaluation Tools**: `blender`, `node`, `claude_code` `[blenderworld/runtime.py:47]`.
* **Generation Tools**: `blender`, `node`, `codex`, `claude_code` `[blenderworld/runtime.py:48]`.

| Component / Tool | Pinned Version | Role in BlenderWorld |
|------------------|----------------|----------------------|
| `blender`        | `4.2.10`       | 3D scene creation, simulation, rendering, and headless evaluation |
| `node`           | `22.17.0`      | JavaScript runtime required for agent frameworks and tooling |
| `claude_code`    | `2.1.220`      | Coding agent interface for task execution and scene manipulation |
| `codex`          | `0.147.0`      | Generation-phase code assistant tool |

Sources: `[blenderworld/runtime.py:17-49]()`

---

## 2. Executable Discovery and Version Parsing

Before executing workflows, the runtime checks that the required binaries exist in the system PATH and match the pinned semantic version strings exactly. This is implemented by the `_version()` function `[blenderworld/runtime.py:51-68]`.

The verification flow operates as follows:
1. `shutil.which()` locates the executable path `[blenderworld/runtime.py:52]`.
2. The binary is executed with the `--version` flag under a clean environment (`DISABLE_AUTOUPDATER=1`) with a 30-second timeout `[blenderworld/runtime.py:57-59]`.
3. Standard output is parsed using a regular expression (`\bv?(\d+\.\d+\.\d+(?:[-+][A-Za-z0-9.-]+)?)\b`) to extract the actual version string `[blenderworld/runtime.py:63-64]`.
4. If the extracted version differs from `RUNTIME_VERSIONS[name]` or the return code is non-zero, a `RuntimeValidationError` is raised `[blenderworld/runtime.py:65-66]`.
5. Upon success, a dictionary containing the resolved filesystem path, parsed version, and SHA-256 hash of the binary is returned `[blenderworld/runtime.py:67-68]`.

Sources: `[blenderworld/runtime.py:51-68]()`

---

## 3. GPU Backend Probing and Blender Inspection

To guarantee that the Cycles rendering engine can utilize hardware acceleration (such as OptiX or CUDA) during evidence rendering, `inspect_runtime()` executes a background Blender instance containing an embedded Python probe script (`BLENDER_PROBE`) `[blenderworld/runtime.py:24-42, 71-94]`.

```mermaid
Title: "Runtime Inspection and GPU Probing Architecture"

subgraph "NaturalLanguageSpace"
  sub1["BlenderCyclesRenderer"]
  sub2["GPUDeviceProber"]
end

subgraph "CodeEntitySpace"
  sub1 --> C1["blenderworld/runtime.py:inspect_runtime()"]
  sub2 --> C2["blenderworld/runtime.py:BLENDER_PROBE"]
  C1 --> C3["blenderworld/runtime.py:_version()"]
  C2 --> C4["bpy.context.preferences.addons['cycles'].preferences"]
  C1 --> C5["RuntimeValidationError"]
end
```
Sources: `[blenderworld/runtime.py:14-94]()`

The `BLENDER_PROBE` script performs the following actions inside the embedded Python runtime of Blender `[blenderworld/runtime.py:24-42]`:
* Configures `bpy.context.preferences.addons['cycles'].preferences` compute device types, iterating over `('OPTIX', 'CUDA')` `[blenderworld/runtime.py:26-27]`.
* Queries available compute devices and collects valid names per backend `[blenderworld/runtime.py:30-33]`.
* Extracts `bpy.app.version` and `bpy.app.build_hash` to ensure the core binary matches `bpy` module expectations `[blenderworld/runtime.py:36-41]`.
* Emits a JSON-serialized report prefixed by `BLENDERWORLD_RUNTIME=` to stdout `[blenderworld/runtime.py:39-41]`.

`inspect_runtime()` captures this output, parses the JSON payload, verifies version parity between the outer wrapper and `bpy`, and attaches the GPU backend details to the runtime report `[blenderworld/runtime.py:83-93]`.

Sources: `[blenderworld/runtime.py:24-94]()`

---

## 4. Runtime Validation Semantics and State Recording

Runtime validation errors are treated distinctly from failed agent submissions or evaluator failures. An invalid environment aborts execution immediately before any evaluation costs are incurred.

```mermaid
Title: "Runtime Validation Flow Data Flow"

sequenceDiagram
    participant CLI as "CLI Entrypoint"
    participant IR as "inspect_runtime()<br/>blenderworld/runtime.py:71-94"
    participant VER as "_version()<br/>blenderworld/runtime.py:51-68"
    participant PROBE as "BLENDER_PROBE<br/>blenderworld/runtime.py:24-42"
    participant REC as "record_runtime()<br/>blenderworld/runtime.py:97-103"

    CLI->>IR: "Initiate runtime inspection"
    IR->>VER: "Check blender, node, claude_code binaries"
    VER-->>IR: "Return verified binary paths and SHA256 hashes"
    IR->>PROBE: "Launch blender --background --python-expr BLENDER_PROBE"
    PROBE-->>IR: "Return BLENDERWORLD_RUNTIME JSON (versions, GPUs)"
    IR-->>CLI: "Return complete runtime inspection report"
    CLI->>REC: "Pass report to record_runtime(output, report)"
    alt "runtime.json exists with divergent content"
        REC-->>CLI: "Raise RuntimeValidationError"
    else "runtime.json does not exist"
        REC->>CLI: "Write runtime.json and proceed"
    end
```
Sources: `[blenderworld/runtime.py:14-102]()`

### `RuntimeValidationError` Semantics
`RuntimeValidationError` inherits from `RuntimeError` `[blenderworld/runtime.py:14-15]`. It is raised under any of the following conditions:
* Missing executable binaries for pinned tools (`shutil.which` returns `None`) `[blenderworld/runtime.py:53-54]`.
* Semantic version mismatch between the discovered binary and `RUNTIME_VERSIONS` `[blenderworld/runtime.py:65-66]`.
* Failure or non-zero exit code during background Blender execution or GPU probe evaluation `[blenderworld/runtime.py:85-86]`.
* Discrepancy between the recorded `runtime.json` state and a newly probed environment within an existing output workspace `[blenderworld/runtime.py:99-100]`.

### State Persistence via `record_runtime()`
The `record_runtime(output, report)` function ensures reproducibility across runs by serializing the validation report to `<output>/runtime.json` `[blenderworld/runtime.py:97-103]`. If the target file already exists, its contents are compared against the current report; any drift in tool paths, versions, or hardware backends immediately triggers a `RuntimeValidationError`, preventing inconsistent benchmarking runs `[blenderworld/runtime.py:99-100]`.

Sources: `[blenderworld/runtime.py:14-15]`, `[blenderworld/runtime.py:97-102]()`

---

# Page: Harbor Integration

# Harbor Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blenderworld/harbor_export.py](blenderworld/harbor_export.py)
- [docs/harbor.md](docs/harbor.md)

</details>



## Purpose and Scope

BlenderWorld provides native integration with the Harbor evaluation framework, enabling the 223 benchmark tasks to be exported as self-contained, reproducible task packages [docs/harbor.md:1-6](). This page provides a high-level overview of the Harbor integration layer, covering task generation, container configuration, and the Model Context Protocol (MCP) bridge used during agent execution.

For detailed technical breakdowns of each sub-topic, refer to the respective child pages:
- [Harbor Export](#4.1) for the `export_harbor` pipeline and task asset generation [blenderworld/harbor_export.py:135-136]().
- [Harbor Container Assets](#4.2) for Dockerfiles, runtime environment setups, and test scripts [docs/harbor.md:47-54]().
- [Blender MCP Bridge](#4.3) for the `mcp_bridge.py` stdio server and `blender_startup.py` integration [blenderworld/harbor_export.py:89-94]().

Sources: `blenderworld/harbor_export.py:135-136`, `docs/harbor.md:1-6`, `docs/harbor.md:47-54`, `blenderworld/harbor_export.py:89-94`

---

### Diagram: Harbor Task Export Pipeline

```mermaid
graph TD
    A["FrozenDataset"] -->| "bw export-harbor" | B[export_harbor]
    B --> C[_harbor]
    B --> D[_copy_dataset_task]
    D --> E[task.json]
    D --> F[rubrics.json]
    B --> G[_config]
    G --> H[task.toml]
    B --> I[_instruction]
    I --> J[instruction.md]
    
    sub: "Code Entity Space"
    click B "https://github.com/QwenLM/BlenderWorld/blob/main/blenderworld/harbor_export.py"
    click C "https://github.com/QwenLM/BlenderWorld/blob/main/blenderworld/harbor_export.py"
    click D "https://github.com/QwenLM/BlenderWorld/blob/main/blenderworld/harbor_export.py"
    click G "https://github.com/QwenLM/BlenderWorld/blob/main/blenderworld/harbor_export.py"
    click I "https://github.com/QwenLM/BlenderWorld/blob/main/blenderworld/harbor_export.py"
```
*Figure 4.1: Mapping natural language export requests to concrete functions in `blenderworld/harbor_export.py`.*

Sources: `blenderworld/harbor_export.py:1-160`, `docs/harbor.md:1-44`

---

## 4.1 Harbor Export

The export pipeline translates frozen dataset entries into Harbor-compatible task directories [docs/harbor.md:3-5](). Handled primarily by `export_harbor()` in `blenderworld/harbor_export.py` [blenderworld/harbor_export.py:135-136](), this process validates the dataset, generates `task.toml` configuration files via `_config()` [blenderworld/harbor_export.py:55-114](), creates contextual instructions via `_instruction()` [blenderworld/harbor_export.py:32-53](), and packages required inputs.

For detailed information on manifest generation, task hashing, and structural scaffolding, see [Harbor Export](#4.1).

Sources: `blenderworld/harbor_export.py:32-136`, `docs/harbor.md:3-44`

---

## 4.2 Harbor Container Assets

Harbor task execution relies on distinct agent and verifier container boundaries [docs/harbor.md:36-37](). The agent environment provisions Blender, Node.js, and coding agents (`codex` or `claude-code`) [docs/harbor.md:48-49](), while the verifier environment hosts the isolated evaluation harness and vision/agent judges [docs/harbor.md:52-54](). Credential routing and environment templates are managed through files such as `verifier.env.example` [docs/harbor.md:32,52-54]().

For detailed information on Dockerfiles, resource limits, and execution scripts, see [Harbor Container Assets](#4.2).

Sources: `docs/harbor.md:32-68`

---

## 4.3 Blender MCP Bridge

To assist coding agents during 3D scene generation, BlenderWorld integrates a Model Context Protocol (MCP) server [blenderworld/harbor_export.py:89-94](). Launched via `bw-blender-mcp` [blenderworld/harbor_export.py:92](), the stdio transport server communicates with the agent to expose scene inspection tools, viewport rendering triggers, and direct `bpy` execution capabilities [docs/harbor.md:49,64]().

For detailed information on the `mcp_bridge.py` server architecture and `blender_startup.py` tools, see [Blender MCP Bridge](#4.3).

Sources: `blenderworld/harbor_export.py:89-94`, `docs/harbor.md:49,64`

---

### Diagram: Execution and Verification Flow

```mermaid
graph TD
    A["HarborRunner"] -->| "harbor run" | B[AgentContainer]
    B -->| "stdio mcp" | C[bw-blender-mcp]
    C -->| "bpy execution" | D[BlenderRuntime]
    B -->| "exports final.blend" | E[VerifierContainer]
    E --> F[EvaluatorLifecycle]
    F --> G[RewardCalculation]
    
    sub: "Code Entity Space"
    click C "https://github.com/QwenLM/BlenderWorld/blob/main/blenderworld/harbor_export.py"
```
*Figure 4.2: Runtime control flow linking agent containers to the Blender MCP bridge and verifier pipeline.*

Sources: `blenderworld/harbor_export.py:89-94`, `docs/harbor.md:56-68`

---

# Page: Harbor Export

# Harbor Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blenderworld/harbor_export.py](blenderworld/harbor_export.py)
- [blenderworld/harbor_verify.py](blenderworld/harbor_verify.py)

</details>



The `export_harbor` pipeline transforms the frozen BlenderWorld dataset into self-contained Harbor task packages. This enables benchmarking BlenderWorld tasks within the Harbor evaluation framework, complete with pinned environment specifications, MCP server integration, instruction scaffolding, and isolated verifier execution.

Sources: [blenderworld/harbor_export.py:1-160]()

---

## 1. Export Pipeline Architecture & Prerequisites

The export process is orchestrated by `export_harbor()`, which validates the target environment, checks dependencies against a pinned `harbor` package version (`0.23.0`), and iterates through selected tasks to generate individual Harbor task directories.

```mermaid
graph TD
    A["CLI Command"] --> B["export_harbor"]
    B --> C["_harbor"]
    C --> D["verify"]
    C --> E["load_tasks"]
    B --> F["_copy_dataset_task"]
    B --> G["_config"]
    B --> H["_instruction"]
    
    style B fill:#fff,stroke:#000,stroke-width:2px
    style C fill:#fff,stroke:#000,stroke-width:2px
    style F fill:#fff,stroke:#000,stroke-width:2px
    style G fill:#fff,stroke:#000,stroke-width:2px
    style H fill:#fff,stroke:#000,stroke-width:2px
```
*Figure 1: Harbor export control flow bridging entry points to core builder functions.*

Sources: [blenderworld/harbor_export.py:20-30](), [blenderworld/harbor_export.py:135-160]()

### Dependency and Environment Checks
The `_harbor()` function ensures that the optional `harbor` library is installed at the exact pinned version and imports required Harbor modules (`DatasetManifest`, `Task`, `Packager`).

```python
# Validation criteria enforced by _harbor() and export_harbor()
HARBOR_VERSION = "0.23.0"
```
- Namespace compliance: Checked via regex (`[A-Za-z0-9][A-Za-z0-9._-]*`) to prevent directory traversal or invalid package identifiers [blenderworld/harbor_export.py:139-140]().
- Resource sanitization: Verifies that CPU count, memory, and timeouts are positive integers, and that GPU counts are non-negative [blenderworld/harbor_export.py:141-142]().
- Path isolation: Ensures the output export directory is strictly outside the frozen dataset source tree [blenderworld/harbor_export.py:143-145]().

Sources: [blenderworld/harbor_export.py:20-30](), [blenderworld/harbor_export.py:135-146]()

---

## 2. Task Configuration and Scaffolding (`task.toml`)

For every exported task, `_config()` generates a strict `task.toml` configuration file adhering to Harbor schema version `1.3`. It defines runtime limits, storage allocations, MCP server bridges, and verifier environment variables.

| Section | Parameter | Default / Value | Description |
| :--- | :--- | :--- | :--- |
| `[task]` | `name` | `{namespace}/BlenderWorld-{task_id}` | Fully qualified task identifier in Harbor registry |
| `[metadata]` | `blender_version` | `4.2.10` | Pinned runtime version for Blender |
| `[metadata]` | `node_version` | `22.17.0` | Pinned Node.js version |
| `[environment]` | `cpus` | `8` | Assigned vCPUs for agent execution |
| `[environment]` | `memory_mb` | `16384` | RAM allocation (16 GB) |
| `[environment.mcp_servers]` | `command` | `/usr/local/bin/bw-blender-mcp` | Stdio transport command for the Blender MCP bridge |
| `[verifier]` | `environment_mode` | `separate` | Runs verification in an isolated container instance |

Sources: [blenderworld/harbor_export.py:55-114]()

```mermaid
graph TD
    A["_config"] --> B["task.toml"]
    B --> C["MetadataBlock"]
    B --> D["EnvironmentBlock"]
    B --> E["McpServerBlock"]
    B --> F["VerifierBlock"]
    
    C --> C1["task_id"]
    C --> C2["modality"]
    C --> C3["blender_version"]
    
    D --> D1["cpus"]
    D --> D2["memory_mb"]
    D --> D3["storage_mb"]
    
    E --> E1["bw-blender-mcp"]
    
    F --> F1["separate_mode"]
    F --> F2["env_keys"]

    style A fill:#fff,stroke:#000,stroke-width:2px
    style B fill:#fff,stroke:#000,stroke-width:2px
```
*Figure 2: Structure of generated Harbor task configuration.*

Sources: [blenderworld/harbor_export.py:55-114]()

---

## 3. Instruction Generation (`instruction.md`)

The `_instruction()` function builds the agent prompt dynamically based on the specific task row data. It maps input references, defines acceptable deliverables, and establishes tool use boundaries.

```markdown
# BlenderWorld bw_XXXX

## Task
[Dynamic user query from dataset]

## Inputs
The original request is also in `/workspace/inputs/query.txt`.
- `reference_images`: `/workspace/inputs/...`

## Deliverables
Save the editable project as `/workspace/exports/final.blend`. Put all requested images, videos, model exports, and texture dependencies under `/workspace/exports/`.

## Tools
Blender is installed as `blender`. A Blender MCP server is configured...
```

Sources: [blenderworld/harbor_export.py:32-53]()

---

## 4. Dataset Staging and Verifier Integration

### Staging Task Assets
The helper function `_copy_dataset_task()` populates the task directory structure by copying task metadata, queries, rubrics, and associated resource fields into the export hierarchy [blenderworld/harbor_export.py:117-133]().

```python
# Resource fields copied during dataset task staging
RESOURCE_FIELDS = ["reference_images", "reference_videos", "attachments"]
```

Sources: [blenderworld/harbor_export.py:10](), [blenderworld/harbor_export.py:117-133]()

### Harbor Verifier (`harbor_verify.py`)
When Harbor runs verification on a submission, it invokes `run_verifier()` from `blenderworld/harbor_verify.py`. This acts as an adapter bridging Harbor's execution lifecycle to the standalone BlenderWorld evaluation engine.

```mermaid
graph TD
    A["main"] --> B["run_verifier"]
    B --> C["load_tasks"]
    B --> D["pack_submission"]
    B --> E["evaluate"]
    E --> F["metrics.json"]
    E --> G["reward.json"]

    style A fill:#fff,stroke:#000,stroke-width:2px
    style B fill:#fff,stroke:#000,stroke-width:2px
    style E fill:#fff,stroke:#000,stroke-width:2px
```
*Figure 3: Verification workflow translating Harbor verification requests into BlenderWorld evaluation metrics.*

Sources: [blenderworld/harbor_verify.py:17-80]()

### Key Verifier Invariants
1. **Single-Task Boundary**: A Harbor verifier package must contain exactly one task; otherwise, `run_verifier()` raises a `ValueError` [blenderworld/harbor_verify.py:28-30]().
2. **Symlink Prohibition**: Submissions containing symbolic links are rejected to guarantee package integrity [blenderworld/harbor_verify.py:33-34]().
3. **Immutability Check**: Tree hashes are computed before and after evaluation to ensure the original submission remains unmodified during verification [blenderworld/harbor_verify.py:35](), [blenderworld/harbor_verify.py:52-54]().
4. **Reward Normalization**: Final scores (scored out of 100) are normalized into decimal rewards (`[0.0, 1.0]`) written to `reward.json` [blenderworld/harbor_verify.py:57-59](), [blenderworld/harbor_verify.py:63]().

Sources: [blenderworld/harbor_verify.py:17-64]()

---

# Page: Harbor Container Assets

# Harbor Container Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blenderworld/harbor_assets/Dockerfile.agent](blenderworld/harbor_assets/Dockerfile.agent)
- [blenderworld/harbor_assets/Dockerfile.verifier](blenderworld/harbor_assets/Dockerfile.verifier)
- [blenderworld/harbor_assets/LICENSE](blenderworld/harbor_assets/LICENSE)
- [blenderworld/harbor_assets/README.md](blenderworld/harbor_assets/README.md)
- [blenderworld/harbor_assets/install_blender.sh](blenderworld/harbor_assets/install_blender.sh)
- [blenderworld/harbor_assets/requirements-tools.txt](blenderworld/harbor_assets/requirements-tools.txt)
- [blenderworld/harbor_assets/requirements-verifier.txt](blenderworld/harbor_assets/requirements-verifier.txt)
- [blenderworld/harbor_assets/test.sh](blenderworld/harbor_assets/test.sh)
- [blenderworld/harbor_assets/verifier.env.example](blenderworld/harbor_assets/verifier.env.example)

</details>



## Purpose and Scope

This section details the container image definitions, environment setups, installation scripts, and testing entrypoints that encapsulate BlenderWorld tasks for Harbor integration [blenderworld/harbor_assets/README.md:1-13](). By isolating the generation agent workspace from the evaluation verifier, BlenderWorld ensures deterministic execution, secure judging, and reproducible benchmark evaluations across remote sandbox environments.

Sources: `blenderworld/harbor_assets/README.md:1-13`()

---

## Agent Container Architecture (`Dockerfile.agent`)

The agent container provides a fully configured environment where coding agents (such as Codex and Claude Code) operate alongside Blender 4.2.10 and the Model Context Protocol (MCP) bridge for Blender [blenderworld/harbor_assets/Dockerfile.agent:1-37](). 

### Key Environment Variables and Layers
- **Base Images**: Built from `node:22.17.0-bookworm-slim` for Node utilities and `python:3.12-slim-bookworm` for Python execution [blenderworld/harbor_assets/Dockerfile.agent:1-2]().
- **System Packages**: Installs display, rendering, and graphics utilities including `ffmpeg`, `xvfb`, `xauth`, and Mesa/GL libraries (`libgl1`, `libegl1`, `libx11-6`) [blenderworld/harbor_assets/Dockerfile.agent:10-14]().
- **Agent CLIs**: Globally installs `@openai/codex@0.147.0` and `@anthropic-ai/claude-code@2.1.220` [blenderworld/harbor_assets/Dockerfile.agent:21-24]().
- **MCP for Blender**: Creates a virtual environment in `/opt/bw-mcp`, installs `mcp-for-blender==2.1.3` and `mcp==1.30.0`, and scaffolds the bundled addon [blenderworld/harbor_assets/Dockerfile.agent:27-29]().

```mermaid
graph TD
    A["Node22Image"] -->|Copy Node Binaries| C["Python312SlimBase"]
    B["Python312SlimBase"] -->|Install APT Packages| C
    C -->|Run install_blender.sh| D["Blender4.2.10Runtime"]
    C -->|Install Global NPM| E["CodexAndClaudeCode"]
    C -->|Setup Virtualenv| F["BWMCPBridge"]
    F -->|Copy mcp_bridge.py| G["ExecutablePath"]
    
    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
```

Sources: `blenderworld/harbor_assets/Dockerfile.agent:1-38`()

---

## Verifier Container Architecture (`Dockerfile.verifier`)

The verifier container isolates the evaluation logic, preventing the generation agent from tampering with test harnesses, rubrics, or scoring weights [blenderworld/harbor_assets/Dockerfile.verifier:1-31]().

### Verification Execution Flow
- **Package Mounting**: Copies the entire `blenderworld` package into `/opt/blenderworld/` [blenderworld/harbor_assets/Dockerfile.verifier:25]().
- **Test Entrypoint**: Copies `test.sh` to `/tests/test.sh` and marks it executable [blenderworld/harbor_assets/Dockerfile.verifier:26-28]().
- **Dataset Staging**: Copies task specifications and rubrics into `/tests/dataset/` [blenderworld/harbor_assets/Dockerfile.verifier:29]().

```mermaid
graph TD
    H["DockerfileVerifier"] -->|Install Python Requirements| I["requirements-verifier.txt"]
    H -->|Copy Package| J["OptBlenderworld"]
    H -->|Copy Test Script| K["TestsTestSh"]
    H -->|Copy Dataset| L["TestsDatasetDir"]
    K -->|Triggers Entrypoint| M["HarborVerifyModule"]
    
    style H fill:#fff,stroke:#000,stroke-width:1px
    style I fill:#fff,stroke:#000,stroke-width:1px
    style J fill:#fff,stroke:#000,stroke-width:1px
    style K fill:#fff,stroke:#000,stroke-width:1px
    style L fill:#fff,stroke:#000,stroke-width:1px
    style M fill:#fff,stroke:#000,stroke-width:1px
```

Sources: `blenderworld/harbor_assets/Dockerfile.verifier:1-32`()

---

## Blender Installation and Verification (`install_blender.sh`)

Blender 4.2.10 is installed identically across both agent and verifier containers via `install_blender.sh` [blenderworld/harbor_assets/install_blender.sh:1-16]().

### Script Workflow
1. **Download Archive**: Fetches `blender-4.2.10-linux-x64.tar.xz` from the primary Blender release URL or fallback mirrors [blenderworld/harbor_assets/install_blender.sh:3-8]().
2. **Checksum Verification**: Validates the SHA-256 hash `7b888b36cf5bd7e35d495eb9717f7a9b645ea5f2fb4fe9850991800b8f08d531` [blenderworld/harbor_assets/install_blender.sh:6-10]().
3. **Extraction & Bundled Python**: Extracts the binary package to `/opt/blender`, ensures pip availability in Blender's internal Python 3.11 environment, and installs `requests==2.32.5` [blenderworld/harbor_assets/install_blender.sh:11-14]().
4. **Smoke Test**: Launches Blender in background factory-startup mode to confirm version parity `(4, 2, 10)` [blenderworld/harbor_assets/install_blender.sh:16]().

Sources: `blenderworld/harbor_assets/install_blender.sh:1-17`()

---

## Requirements and Environment Configuration

Dependencies are segregated into separate requirement files for tools and verification, complemented by example environment variables [blenderworld/harbor_assets/requirements-tools.txt:1-6](), [blenderworld/harbor_assets/requirements-verifier.txt:1-4](), [blenderworld/harbor_assets/verifier.env.example:1-9]().

### Dependency Specifications
- **Tools Requirements (`requirements-tools.txt`)**: Pinned data-science and manipulation packages used during modeling workflows:
  - `numpy==2.2.6` [blenderworld/harbor_assets/requirements-tools.txt:3]()
  - `Pillow==11.3.0` [blenderworld/harbor_assets/requirements-tools.txt:4]()
  - `scipy==1.15.3` [blenderworld/harbor_assets/requirements-tools.txt:5]()
  - `imageio==2.37.0` [blenderworld/harbor_assets/requirements-tools.txt:6]()
- **Verifier Requirements (`requirements-verifier.txt`)**: Packages required by the verification pipeline:
  - `requests==2.32.5` [blenderworld/harbor_assets/requirements-verifier.txt:1]()
  - `Pillow==11.3.0` [blenderworld/harbor_assets/requirements-verifier.txt:2]()
  - `json-repair==0.50.1` [blenderworld/harbor_assets/requirements-verifier.txt:3]()
  - `huggingface-hub==0.35.3` [blenderworld/harbor_assets/requirements-verifier.txt:4]()

### Verifier Environment (`verifier.env.example`)
Configures judge endpoints and models for evaluation:
```env
BW_AGENT_JUDGE_ENDPOINT=
BW_AGENT_JUDGE_API_KEY=
BW_VISION_JUDGE_ENDPOINT=
BW_VISION_JUDGE_API_KEY=
BW_RENDER_MODEL=gpt-5.6-terra
BW_AGENT_JUDGE_MODEL=gpt-5.6-terra
BW_VISION_JUDGE_MODEL=gpt-5.6-terra
```
*(See `blenderworld/harbor_assets/verifier.env.example:1-10`)*

Sources: `blenderworld/harbor_assets/requirements-tools.txt:1-7]`, `blenderworld/harbor_assets/requirements-verifier.txt:1-5]`, `blenderworld/harbor_assets/verifier.env.example:1-10`()

---

## Test Execution Entrypoint (`test.sh`)

The verifier container invokes `/tests/test.sh` when Harbor initiates testing [blenderworld/harbor_assets/test.sh:1-6](). 

```bash
#!/bin/bash
set -euo pipefail
exec python -m blenderworld.harbor_verify \
    --dataset "${BW_HARBOR_DATASET:-/tests/dataset}" \
    --submission "${BW_HARBOR_SUBMISSION:-/workspace/exports}" \
    --output "${BW_HARBOR_OUTPUT:-/logs/verifier}"
```
*(See `blenderworld/harbor_assets/test.sh:1-7`)*

This script reads environment variables configured by Harbor (`BW_HARBOR_DATASET`, `BW_HARBOR_SUBMISSION`, `BW_HARBOR_OUTPUT`) and delegates execution to the standalone `blenderworld.harbor_verify` module [blenderworld/harbor_assets/test.sh:3-6]().

Sources: `blenderworld/harbor_assets/test.sh:1-7`()

---

# Page: Blender MCP Bridge

# Blender MCP Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blenderworld/harbor_assets/blender_startup.py](blenderworld/harbor_assets/blender_startup.py)
- [blenderworld/harbor_assets/mcp_bridge.py](blenderworld/harbor_assets/mcp_bridge.py)

</details>



## Purpose and Scope

The Blender Model Context Protocol (MCP) Bridge provides automated coding agents with direct scene inspection and `bpy` (Blender Python API) execution capabilities within Harbor tasks. It bridges standard input/output (stdio) MCP clients with a running, headless Blender instance via a dedicated addon bridge. The system comprises two core components: `mcp_bridge.py`, which owns and manages the lifecycle of the Blender process and the MCP server [blenderworld/harbor_assets/mcp_bridge.py:1-80](), and `blender_startup.py`, which initializes the internal Blender runtime and registers the MCP addon [blenderworld/harbor_assets/blender_startup.py:1-21]().

Sources: [blenderworld/harbor_assets/mcp_bridge.py:1-80](), [blenderworld/harbor_assets/blender_startup.py:1-21]()

---

## Bridge Orchestration and Lifecycle

The `mcp_bridge.py` script serves as the primary entrypoint for standard I/O MCP communication. Inside its `main()` function [blenderworld/harbor_assets/mcp_bridge.py:12-55](), the bridge performs the following setup sequence:

1. **Environment Configuration**: Prepares environment variables, establishing fallback paths for Blender binaries (`/opt/blender`), disabling update checks (`BLENDERMCP_NO_UPDATE_CHECK="1"`), disabling telemetry (`BLENDER_MCP_DISABLE_TELEMETRY="1"`), and locating the MCP addon path (`BLENDER_MCP_ADDON_PATH`) [blenderworld/harbor_assets/mcp_bridge.py:13-17]().
2. **Dynamic Port Allocation**: Binds a temporary local TCP socket on `127.0.0.1` with port `0` to dynamically reserve an open port [blenderworld/harbor_assets/mcp_bridge.py:19-21](). This prevents port collisions when multiple MCP client sessions run concurrently.
3. **Process Spawning**: Launches Blender headlessly through `xvfb-run` using factory startup settings, loading `blender_startup.py` as an initialization script [blenderworld/harbor_assets/mcp_bridge.py:35-39]().
4. **Startup Synchronization**: Polls the reserved TCP port until Blender's internal server accepts connections, honoring a configurable startup timeout via `BW_MCP_STARTUP_TIMEOUT` [blenderworld/harbor_assets/mcp_bridge.py:40-50]().
5. **MCP Server Execution**: Spawns the MCP-for-Blender server process (`mcp-for-blender`), linking `sys.stdin` and `sys.stdout` directly to the parent process for standard I/O MCP stream handling [blenderworld/harbor_assets/mcp_bridge.py:52-54]().
6. **Robust Cleanup**: Registers signal handlers for `SIGINT` and `SIGTERM` [blenderworld/harbor_assets/mcp_bridge.py:28-32]() and ensures that process groups are terminated using `os.killpg()` during teardown [blenderworld/harbor_assets/mcp_bridge.py:56-72]().

Sources: [blenderworld/harbor_assets/mcp_bridge.py:12-80]()

---

## Blender Session Initialization

The `blender_startup.py` script runs inside the Blender Python interpreter upon startup. It configures the runtime environment and activates the `blendermcp` addon:

- **Version Validation**: Asserts that `bpy.app.version` strictly matches `(4, 2, 10)`, raising a `RuntimeError` if version mismatches occur [blenderworld/harbor_assets/blender_startup.py:8-9]().
- **Addon Dynamic Loading**: Uses `importlib.util` to load the addon module from `BLENDER_MCP_ADDON_PATH` (defaulting to `/opt/bw-mcp/addon.py`), assigns it into `sys.modules`, and executes its loader [blenderworld/harbor_assets/mcp_bridge.py:17(), blenderworld/harbor_assets/blender_startup.py:12-16]().
- **Addon Registration**: Invokes `addon.register()` and mutates `bpy.context.scene` properties to configure the server port (`blendermcp_port`), auto-start behavior (`blendermcp_auto_start_server = True`), and PolyHaven asset integration (`blendermcp_use_polyhaven = True`) [blenderworld/harbor_assets/blender_startup.py:17-20]().

Sources: [blenderworld/harbor_assets/blender_startup.py:1-21]()

---

## Process Architecture and Data Flow

The following diagram bridges the natural language description of the bridge startup sequence to the concrete functions and files involved in code entity space.

```mermaid
title "Blender MCP Bridge Startup Sequence"
graph TD
    A["NaturalLanguageStart"] --> B["mcp_bridge.py:main()"]
    B --> C["socket.socket()"]
    C --> D["subprocess.Popen(xvfb-run)"]
    D --> E["blender_startup.py"]
    E --> F["bpy.app.version check"]
    F --> G["addon.register()"]
    G --> H["mcp-for-blender server"]
    H --> I["stdio MCP client"]
```

Sources: [blenderworld/harbor_assets/mcp_bridge.py:12-55](), [blenderworld/harbor_assets/blender_startup.py:8-21]()

---

## Communication and Port Management

The bridge coordinates communication between the MCP client, the `mcp-for-blender` executable, and the running Blender instance via loopback TCP sockets and standard I/O streams.

```mermaid
title "MCP Bridge Communication Topology"
graph LR
    subgraph "ClientSpace"
        A["StdioMCPClient"]
    end
    subgraph "BridgeProcess"
        B["mcp_bridge.py"]
        C["mcp-for-blender"]
    end
    subgraph "BlenderInstance"
        D["xvfb-run blender"]
        E["blender_startup.py"]
        F["blendermcp Addon Server"]
    end
    A -->|"stdin / stdout"| B
    B -->|"spawns"| C
    C -->|"MCP protocol"| F
    B -->|"spawns via xvfb"| D
    D -->|"executes"| E
    E -->|"starts listener on BLENDER_PORT"| F
```

Sources: [blenderworld/harbor_assets/mcp_bridge.py:35-55](), [blenderworld/harbor_assets/blender_startup.py:17-19]()

---

# Page: Project Documentation and Licensing

# Project Documentation and Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [docs/assets/README.md](docs/assets/README.md)

</details>



## Purpose and Scope

This page provides a high-level overview of the BlenderWorld project's documentation structure, visual assets, and licensing terms. BlenderWorld maintains comprehensive markdown documentation for datasets, evaluations, harbor integration, and submission specifications alongside paper figures and assets [docs/assets/README.md:1-15](). The project is distributed under the MIT License [LICENSE:1-21](). 

As a parent page, this section summarizes project documentation organization and legal terms. For deep technical details, see the child pages:
- [Docs and Figures](#5.1)
- [Licensing and Packaging](#5.2)

---

## 5.1 Docs and Figures

The project houses its human-readable guides and visual assets under the `docs/` directory. These materials include setup instructions, benchmark specifications, evaluation protocols, and figures extracted from the primary research publication [docs/assets/README.md:1-3](). 

Visual assets located in `docs/assets/` correspond to architectural diagrams, pipeline flows, and benchmark statistics presented in the paper [docs/assets/README.md:5-12](). For instance, benchmark overviews and evaluation pipeline schematics are stored alongside mascot graphics and dataset statistics to support README files and academic publications [docs/assets/README.md:7-11]().

For detailed breakdowns of dataset guides, evaluation workflows, harbor configurations, submission requirements, and visual asset generation, see [Docs and Figures](#5.1).

### Documentation and Asset Mapping

```mermaid
graph TD
    A["Paper Figures Source"] -->|Rendered & Trimmed| B["docs/assets/benchmark-overview.jpg"]
    C["Repository README"] -->|References Asset| B
    D["Documentation Guides"] -->|Covers Submissions| E["docs/submissions.md"]
    F["Evaluation Specifications"] -->|Covers Runtime| G["docs/evaluation.md"]

    sub51["Code Entity Space: docs/ and docs/assets/"]
    style sub51 fill:none,stroke:#000
```
*Figure 5.1: Mapping of natural language documentation and paper figures to file paths in `docs/`.*

Sources: [docs/assets/README.md:1-15]()

---

## 5.2 Licensing and Packaging

BlenderWorld is open-source software made available under the terms of the MIT License [LICENSE:1-21](). The license grants permission for commercial and non-commercial use, modification, and distribution, subject to the inclusion of the original copyright notice and permission notice [LICENSE:5-13]().

The codebase attributes copyright to the BlenderWorld contributors [LICENSE:3-3]() and disclaims all warranties regarding software performance, merchantability, or fitness for a particular purpose [LICENSE:15-21](). Package packaging metadata and versioning align with these licensing requirements.

For complete license text, contributor guidelines, and distribution metadata details, see [Licensing and Packaging](#5.2).

### Licensing and Distribution Mapping

```mermaid
graph TD
    A["Open Source Terms"] -->|Governs Usage| B["LICENSE"]
    C["Contributor Obligations"] -->|Applies To| B
    D["Package Distribution"] -->|Includes Notice| B

    sub52["Code Entity Space: LICENSE"]
    style sub52 fill:none,stroke:#000
```
*Figure 5.2: Mapping of project legal terms and licensing policies to the root `LICENSE` entity.*

Sources: [LICENSE:1-21]()

---

# Page: Docs and Figures

# Docs and Figures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/assets/benchmark-construction.png](docs/assets/benchmark-construction.png)
- [docs/assets/blenderworld-logo.png](docs/assets/blenderworld-logo.png)
- [docs/assets/dataset-statistics.png](docs/assets/dataset-statistics.png)
- [docs/dataset.md](docs/dataset.md)
- [docs/evaluation.md](docs/evaluation.md)
- [docs/harbor.md](docs/harbor.md)
- [docs/submissions.md](docs/submissions.md)

</details>



## Purpose and Scope
This page details the contents, architectural layout, and specifications of the documentation and visual assets provided in the `docs/` and `docs/assets/` directories of the BlenderWorld repository. It covers the core guides (`dataset.md`, `evaluation.md`, `harbor.md`, `submissions.md`) and maps out how documentation elements connect to code execution pathways, dataset layouts, submission packaging, evaluation orchestrations, and Harbor containerization.

Sources: [docs/dataset.md:1-58](), [docs/evaluation.md:1-44](), [docs/harbor.md:1-126](), [docs/submissions.md:1-108]()

---

## 1. Documentation Core Structure (`docs/`)
The `docs/` directory contains markdown guides explaining the end-to-end benchmark lifecycle, data schemas, evaluation protocols, and container packaging.

| Document | Primary Focus | Key Integrations / Outputs |
| --- | --- | --- |
| `docs/dataset.md` | Dataset layout and schemas | Hugging Face bundle (`Qwen/BlenderWorld`), `dataset.jsonl`, `rubrics.json`, task directories |
| `docs/submissions.md` | Submission ZIP structure | `final.blend`, relative textures, `bw pack-submission` CLI, `submission.json` manifest |
| `docs/evaluation.md` | Evaluation runtime and judges | Adaptive 8-view rendering, scene summary agent, VLM binary rubric judge, `plan.json` |
| `docs/harbor.md` | Harbor container export | Self-contained Harbor tasks, `dataset.toml`, `task.toml`, `verifier.env.example` |

Sources: [docs/dataset.md:1-58](), [docs/evaluation.md:1-44](), [docs/harbor.md:1-126](), [docs/submissions.md:1-108]()

---

## 2. Dataset Format and Resource Layout (`docs/dataset.md`)
The benchmark dataset is hosted on Hugging Face as `Qwen/BlenderWorld` (`test` split containing all 223 tasks) [docs/dataset.md:3-3]. The layout defines strict relative path conventions for task descriptors, queries, rubrics, and reference assets.

```text
BlenderWorld/
  dataset.jsonl
  rubrics.json
  annotation_notes.json
  metadata/{text,image,video}.{jsonl,parquet}
  manifest.json
  SHA256SUMS
  tasks/bw_0001/
    task.json
    query.txt
    rubric.json
    references/
    attachments/
    supplemental/
```

### Dataset Schema Fields
* `task_id`: Stable neutral task identifier (`bw_0001` through `bw_0223`) [docs/dataset.md:27-27, docs/submissions.md:96-96].
* `modality`: Categorized as `text`, `image`, or `video` [docs/dataset.md:28-28].
* `query`: Natural language generation instruction [docs/dataset.md:29-29].
* `rubric_count`: Total number of binary criteria [docs/dataset.md:34-34].
* `metadata`: Language, domain, scenario, and original descriptors [docs/dataset.md:36-36].

Sources: [docs/dataset.md:1-58]()

---

## 3. Submission Contract and Packaging (`docs/submissions.md`)
Submissions require a standardized archive structure per task (`<task_id>.zip`) containing the primary editable Blender file at its root [docs/submissions.md:3-14].

```mermaid
graph TD
    subgraph Natural_Language_Space ["User/Agent Generation Output"]
        A["Model Output Directory"] --> B["bw pack-submission CLI"]
    end

    subgraph Code_Entity_Space ["Submission Pipeline"]
        B --> C["bw_XXXX.zip"]
        C --> D["final.blend (Root Level)"]
        C --> E["textures/ and outputs/"]
        C --> F["submission.json (SHA-256 Manifest)"]
    end

    Sources: [docs/submissions.md:1-108]()
```

### Submission Verification Rules
* The archive must place `final.blend` directly at the root [docs/submissions.md:8-14].
* Optional `submission.json` uses `blenderworld-submission-v1` format mapping files to SHA-256 checksums [docs/submissions.md:58-74].
* Limits: Maximum 100,000 members and 20 GiB uncompressed data; absolute paths and parent-directory traversals (`..`) are strictly rejected [docs/submissions.md:105-107].

Sources: [docs/submissions.md:1-108]()

---

## 4. Evaluation Protocol and Judges (`docs/evaluation.md`)
The evaluation pipeline orchestrates environment validation, workspace isolation, adaptive 8-view rendering, and multi-modal rubric judging [docs/evaluation.md:1-45].

```mermaid
graph TD
    subgraph Natural_Language_Space ["Evaluation Commands"]
        A["bw evaluate --dataset ... --submission ..."] --> B["Runtime Validation (blender 4.2.10)"]
    end

    subgraph Code_Entity_Space ["Execution & Judging Pipeline"]
        B --> C[".eval_workspace Isolation"]
        C --> D["Adaptive 8-View Render Agent"]
        D --> E["Scene Inspector (scene_summary criteria)"]
        D --> F["VLM Binary Rubric Judge (render/either criteria)"]
        E --> G["summary.json & results.csv"]
        F --> G
    end

    Sources: [docs/evaluation.md:1-44]()
```

### Scoring and Verdict Routing
* **Binary Rubric Scores**: Weighted by `importance_weight` [docs/evaluation.md:29-29].
* **Quality Dimensions**: Eight 1–10 ratings evaluated by the VLM judge [docs/evaluation.md:27-29].
* **Final Aggregation**: Unweighted mean of dimension scores with no catastrophic-failure caps [docs/evaluation.md:29-29]. Incomplete outputs or missing renders trigger engineering failures with zero score [docs/evaluation.md:29-29].

Sources: [docs/evaluation.md:1-44]()

---

## 5. Harbor Integration and Export (`docs/harbor.md`)
BlenderWorld supports exporting tasks into self-contained Harbor containers via the `export_harbor` command [docs/harbor.md:3-17].

```text
BlenderWorld-harbor/
  dataset.toml
  export_manifest.json
  SHA256SUMS
  verifier.env.example
  bw_0001/
    task.toml
    instruction.md
    environment/
    tests/
```

* **Environment (`environment/`)**: Public image recipe, MCP launcher, and bundled generation inputs [docs/harbor.md:36-36].
* **Tests (`tests/`)**: Independent verifier image, evaluator code, rubric, and media references [docs/harbor.md:37-37].
* **Reward JSON**: `/logs/verifier/reward.json` records `reward`, `rubric_score`, and `dimension_score` on a 0–1 scale [docs/harbor.md:93-97].

Sources: [docs/harbor.md:1-126]()

---

## 6. Visual Assets and Figures (`docs/assets/`)
The `docs/assets/` directory houses visual artifacts embedded within the README and academic paper:
* `blenderworld-logo.png`: Official project branding logo.
* `benchmark-construction.png`: Schematic diagram illustrating task curation, rubric formulation, and validation flows.
* `dataset-statistics.png`: Visual charts showing task modality distributions, rubric counts, and category breakdowns.

Sources: [docs/assets/benchmark-construction.png:1-2828](), [docs/assets/blenderworld-logo.png:1-498](), [docs/assets/dataset-statistics.png:1-1485]()

---

# Page: Licensing and Packaging

# Licensing and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [blenderworld/__init__.py](blenderworld/__init__.py)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope
This page details the licensing framework, distribution metadata, build configurations, and versioning strategy of the `blenderworld` package. It outlines how the project is structured for PyPI distribution, its dependency specifications, and the legal constraints governing its use and contribution under the MIT license.

---

## 1. MIT License Terms and Copyright Structure
The BlenderWorld repository is distributed under the terms of the MIT License. The license grants broad permissions to use, copy, modify, merge, publish, distribute, sublicense, and sell copies of the software, subject to the inclusion of the copyright notice and permission notice in all copies or substantial portions of the software.

The copyright is held collectively by the BlenderWorld contributors as defined in `LICENSE`:

```text
MIT License

Copyright (c) 2026 BlenderWorld contributors
...
```

The license expressly disclaims all warranties, ensuring that the software is provided "as is", without warranty of merchantability, fitness for a particular purpose, or non-infringement.

Sources: `[LICENSE:1-21]()`

---

## 2. Package Metadata and Build System (`pyproject.toml`)
The project utilizes `setuptools` as its build backend, adhering to PEP 517/518 specifications via `pyproject.toml`.

### Build System and Project Core
The build backend is configured to use `setuptools >= 68`:
```toml
[build-system]
requires = ["setuptools>=68"]
build-backend = "setuptools.build_meta"
```
[pyproject.toml:1-3]()

The core project metadata specifies the package name (`blenderworld`), version, description, README pointer, and Python version constraints (`>=3.10`):
```toml
[project]
name = "blenderworld"
version = "0.3.0"
description = "BlenderWorld: benchmarking visual agents for 3D creation from real-world references"
readme = "README.md"
requires-python = ">=3.10"
dependencies = ["requests>=2.31", "Pillow>=10", "json-repair>=0.30", "huggingface-hub>=0.25"]
```
[pyproject.toml:5-11]()

### Optional Dependencies and Entry Points
Optional feature groups allow users to install extra requirements depending on whether they are running dataset processing or Harbor container integrations:
```toml
[project.optional-dependencies]
data = ["datasets>=3", "pyarrow>=17"]
harbor = ["harbor==0.23.0"]
```
[pyproject.toml:13-16]()

The command-line interface entry point registers the `bw` command, which delegates execution to `blenderworld.cli:main`:
```toml
[project.scripts]
bw = "blenderworld.cli:main"
```
[pyproject.toml:17-18]()

Package discovery rules ensure all subpackages under `blenderworld*` are included, alongside auxiliary runtime assets stored in `harbor_assets/*`:
```toml
[tool.setuptools.packages.find]
include = ["blenderworld*"]

[tool.setuptools.package-data]
blenderworld = ["harbor_assets/*"]
```
[pyproject.toml:20-24]()

Sources: `[pyproject.toml:1-24]()`

---

## 3. Versioning and Package Initialization (`blenderworld/__init__.py`)
The package entry point `blenderworld/__init__.py` establishes the runtime module docstring and centralizes the version string read by packaging tools and introspection utilities:

```python
"""BlenderWorld task preparation and evaluation."""
__version__ = "0.3.0"
```
[blenderworld/__init__.py:1-2]()

Sources: `[blenderworld/__init__.py:1-2]()`

---

## 4. Packaging and Distribution Architecture
The relationship between configuration files, entry points, and distributed assets is mapped below, connecting natural language concepts to concrete code entities.

```mermaid
graph TD
    PyProject["pyproject.toml"] -->|Defines Metadata| CorePkg["blenderworld"]
    PyProject -->|Registers Script| CLI["blenderworld.cli:main"]
    PyProject -->|Includes Assets| Assets["harbor_assets/*"]
    InitFile["blenderworld/__init__.py"] -->|Declares Version| CorePkg
    LicenseFile["LICENSE"] -->|Governs Terms| Dist["Wheel/SDist Distribution"]
    CorePkg --> Dist
    CLI --> Dist
    Assets --> Dist
    LicenseFile --> Dist

    subgraph "Code Entity Space"
        CorePkg
        CLI
        InitFile
    end

    subgraph "Artifact Space"
        PyProject
        LicenseFile
        Assets
        Dist
    end
```
Sources: `[pyproject.toml:1-24]`, `[LICENSE:1-21]`, `[blenderworld/__init__.py:1-2]()`

---

# Page: Glossary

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
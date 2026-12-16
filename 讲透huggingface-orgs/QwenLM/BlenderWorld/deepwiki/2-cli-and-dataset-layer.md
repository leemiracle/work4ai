<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/BlenderWorld · page 2 CLI and Dataset Layer · fetched 2026-11-18 -->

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


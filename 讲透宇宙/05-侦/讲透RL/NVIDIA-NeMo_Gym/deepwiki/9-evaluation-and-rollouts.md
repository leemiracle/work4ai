<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA-NeMo/Gym · page 9 Evaluation and Rollouts · fetched 2026-12-07 -->

# Evaluation and Rollouts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fern/versions/latest/pages/evaluation-tutorials/blade-analysis-skill.mdx](fern/versions/latest/pages/evaluation-tutorials/blade-analysis-skill.mdx)
- [fern/versions/latest/pages/evaluation-tutorials/index.mdx](fern/versions/latest/pages/evaluation-tutorials/index.mdx)
- [fern/versions/latest/pages/evaluation/aggregate-metrics.mdx](fern/versions/latest/pages/evaluation/aggregate-metrics.mdx)
- [fern/versions/latest/pages/evaluation/diagnose-results.mdx](fern/versions/latest/pages/evaluation/diagnose-results.mdx)
- [fern/versions/latest/pages/evaluation/index.mdx](fern/versions/latest/pages/evaluation/index.mdx)
- [fern/versions/latest/pages/evaluation/resume.mdx](fern/versions/latest/pages/evaluation/resume.mdx)
- [fern/versions/latest/pages/evaluation/rollout-health.mdx](fern/versions/latest/pages/evaluation/rollout-health.mdx)
- [fern/versions/latest/pages/observability/rollout-evidence.mdx](fern/versions/latest/pages/observability/rollout-evidence.mdx)
- [fern/versions/latest/pages/reference/cli-commands.mdx](fern/versions/latest/pages/reference/cli-commands.mdx)
- [fern/versions/v0.4.0/pages/evaluation-tutorials/blade-analysis-skill.mdx](fern/versions/v0.4.0/pages/evaluation-tutorials/blade-analysis-skill.mdx)
- [fern/versions/v0.4.0/pages/evaluation-tutorials/index.mdx](fern/versions/v0.4.0/pages/evaluation-tutorials/index.mdx)
- [fern/versions/v0.4.0/pages/evaluation/benchmarks.mdx](fern/versions/v0.4.0/pages/evaluation/benchmarks.mdx)
- [fern/versions/v0.4.0/pages/evaluation/diagnose-results.mdx](fern/versions/v0.4.0/pages/evaluation/diagnose-results.mdx)
- [fern/versions/v0.4.0/pages/evaluation/index.mdx](fern/versions/v0.4.0/pages/evaluation/index.mdx)
- [nemo_gym/artifacts/exporters/atif.py](nemo_gym/artifacts/exporters/atif.py)
- [nemo_gym/artifacts/exporters/base.py](nemo_gym/artifacts/exporters/base.py)
- [nemo_gym/cli/env.py](nemo_gym/cli/env.py)
- [nemo_gym/cli/eval.py](nemo_gym/cli/eval.py)
- [nemo_gym/cli/main.py](nemo_gym/cli/main.py)
- [nemo_gym/config/secret_utils.py](nemo_gym/config/secret_utils.py)
- [nemo_gym/rollouts/health/checks.py](nemo_gym/rollouts/health/checks.py)
- [nemo_gym/rollouts/provenance.py](nemo_gym/rollouts/provenance.py)
- [nemo_gym/rollouts/rollout_collection.py](nemo_gym/rollouts/rollout_collection.py)
- [nemo_gym/rollouts/rollout_recovery.py](nemo_gym/rollouts/rollout_recovery.py)
- [nemo_gym/rollouts/rollout_store.py](nemo_gym/rollouts/rollout_store.py)
- [nemo_gym/utils/path_utils.py](nemo_gym/utils/path_utils.py)
- [resources_servers/blackjack/app.py](resources_servers/blackjack/app.py)
- [resources_servers/blackjack/tests/test_app.py](resources_servers/blackjack/tests/test_app.py)
- [resources_servers/gymnasium/configs/gymnasium.yaml](resources_servers/gymnasium/configs/gymnasium.yaml)
- [resources_servers/gymnasium/data/.gitignore](resources_servers/gymnasium/data/.gitignore)
- [resources_servers/gymnasium/data/example.jsonl](resources_servers/gymnasium/data/example.jsonl)
- [resources_servers/gymnasium/data/example_rollouts.jsonl](resources_servers/gymnasium/data/example_rollouts.jsonl)
- [resources_servers/workplace_assistant/app.py](resources_servers/workplace_assistant/app.py)
- [resources_servers/workplace_assistant/dataset_preprocess.py](resources_servers/workplace_assistant/dataset_preprocess.py)
- [resources_servers/workplace_assistant/notebooks/workplace-claude-demo.ipynb](resources_servers/workplace_assistant/notebooks/workplace-claude-demo.ipynb)
- [resources_servers/workplace_assistant/tests/test_app.py](resources_servers/workplace_assistant/tests/test_app.py)
- [resources_servers/workplace_assistant/tests/test_checkpoint.py](resources_servers/workplace_assistant/tests/test_checkpoint.py)
- [tests/unit_tests/config/test_secret_utils.py](tests/unit_tests/config/test_secret_utils.py)
- [tests/unit_tests/eval/test_compare.py](tests/unit_tests/eval/test_compare.py)
- [tests/unit_tests/eval/test_judge_only_settle_receipt.py](tests/unit_tests/eval/test_judge_only_settle_receipt.py)
- [tests/unit_tests/eval/test_rejudge_before_strict_rejection.py](tests/unit_tests/eval/test_rejudge_before_strict_rejection.py)
- [tests/unit_tests/eval/test_rejudge_complete_only.py](tests/unit_tests/eval/test_rejudge_complete_only.py)
- [tests/unit_tests/rollouts/test_rollout_collection.py](tests/unit_tests/rollouts/test_rollout_collection.py)
- [tests/unit_tests/rollouts/test_rollout_health.py](tests/unit_tests/rollouts/test_rollout_health.py)
- [tests/unit_tests/rollouts/test_rollout_records.py](tests/unit_tests/rollouts/test_rollout_records.py)
- [tests/unit_tests/rollouts/test_rollout_recovery.py](tests/unit_tests/rollouts/test_rollout_recovery.py)
- [tests/unit_tests/rollouts/test_rollout_store.py](tests/unit_tests/rollouts/test_rollout_store.py)

</details>



This page provides an overview of NeMo Gym's evaluation pipeline: collecting execution rollouts, monitoring run health, computing performance metrics, reverifying records, and executing pre-packaged benchmarks. 

This is a parent page. For deep technical details, refer to the child pages:
- Rollout Collection Pipeline ([Rollout Collection Pipeline](#9.1))
- Run Health, Resume and Recovery ([Run Health, Resume and Recovery](#9.2))
- Metrics, Reward Profiling and Comparison ([Metrics, Reward Profiling and Comparison](#9.3))
- Benchmarks ([Benchmarks](#9.4))
- Datasets and Task Data Preparation ([Datasets and Task Data Preparation](#9.5))

---

## Evaluation Pipeline Architecture

```mermaid
flowchart TD
    TaskData["TaskDatasetDataSource"] --> Helper["RolloutCollectionHelper"]
    Helper --> Agent["AgentServer /v1/responses"]
    Agent --> Model["ModelServer /v1/chat/completions"]
    Agent --> Env["EnvironmentServer /verify"]
    Env --> Store["RolloutStore / RunManifest"]
    Store --> Health["RolloutHealthCheck / quality_summary.json"]
    Store --> Metrics["RolloutAggregationHelper / _aggregate_metrics.json"]

    subgraph "Code Entities"
        TaskData -.-> rch["RolloutCollectionConfig"]
        Helper -.-> r_helper["RolloutCollectionHelper"]
        Env -.-> v_api["/verify"]
        Store -.-> r_store["RolloutStore"]
        Health -.-> h_check["health_check_run_dir"]
        Metrics -.-> m_helper["RolloutAggregationHelper"]
    end
```

Sources: `[nemo_gym/rollouts/rollout_collection.py:128-132]`, `[nemo_gym/rollouts/rollout_recovery.py:167-176]`, `[tests/unit_tests/rollouts/test_rollout_collection.py:128-132]`

---

## 9.1 Rollout Collection Pipeline

The rollout collection subsystem orchestrates asynchronous task execution across agent harnesses, model endpoints, and environment verifiers. The dispatcher utilizes `RolloutCollectionHelper` to manage concurrency limits, retries, and failure routing [nemo_gym/rollouts/rollout_collection.py:128-132](). Failed attempts or infrastructure disruptions write out typed failure sidecars while successful trajectories build standardized `ng_trajectory` observation bundles [fern/versions/latest/pages/observability/rollout-evidence.mdx:8-18]().

For details, see [Rollout Collection Pipeline](#9.1).

Sources: `[nemo_gym/rollouts/rollout_collection.py:128-132]`, `[fern/versions/latest/pages/observability/rollout-evidence.mdx:8-18]`

---

## 9.2 Run Health, Resume and Recovery

Run health bookkeeping tracks expected versus completed rollouts, verifying artifact integrity through `RunManifest` configuration digests [nemo_gym/rollouts/rollout_recovery.py:167-176]() and the `RolloutStore` execution locks. Health validators generate `quality_summary.json` and `rollout_verdicts.jsonl` reports to distinguish infrastructure failures from model reasoning faults without mutating underlying rewards [fern/versions/latest/pages/evaluation/rollout-health.mdx:18-29]().

For details, see [Run Health, Resume and Recovery](#9.2).

Sources: `[nemo_gym/rollouts/rollout_recovery.py:167-176]`, `[fern/versions/latest/pages/evaluation/rollout-health.mdx:18-29]`

---

## 9.3 Metrics, Reward Profiling and Comparison

Aggregation utilities compute summary statistics over agent responses via the `/aggregate_metrics` server endpoint [fern/versions/latest/pages/evaluation/aggregate-metrics.mdx:6-21](). Workflows support repeat-level reward profiling, candidate versus baseline parity reports via `gym eval compare`, and offline reverification of saved trajectories.

For details, see [Metrics, Reward Profiling and Comparison](#9.3).

Sources: `[fern/versions/latest/pages/evaluation/aggregate-metrics.mdx:6-21]`, `[fern/versions/latest/pages/reference/cli-commands.mdx:65-68]`

---

## 9.4 Benchmarks

The `benchmarks/` directory houses pre-configured evaluation suites structured around `config.yaml`, dataset preparation scripts (`prepare.py`), and task manifests (`manifest.yaml`). These bundle agent overlay configurations (e.g., `opencode.yaml`, `pi.yaml`) to standardize out-of-the-box evaluations against public task domains [fern/versions/latest/pages/reference/cli-commands.mdx:23-27]().

For details, see [Benchmarks](#9.4).

Sources: `[fern/versions/latest/pages/reference/cli-commands.mdx:23-27]`

---

## 9.5 Datasets and Task Data Preparation

Task data management under `nemo_gym/data` implements task materialization models, Harbor format dataset preparations, and validation CLI workflows (`gym dataset validate`, `gym dataset collate`) [fern/versions/latest/pages/reference/cli-commands.mdx:30-41](). This layer ensures uniform input structures across diverse domain requirements and license tracking.

For details, see [Datasets and Task Data Preparation](#9.5).

Sources: `[fern/versions/latest/pages/reference/cli-commands.mdx:30-41]`

---


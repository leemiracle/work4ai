<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA-NeMo/Gym · page 12 CLI Reference · fetched 2026-12-07 -->

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fern/versions/latest/pages/evaluation/resume.mdx](fern/versions/latest/pages/evaluation/resume.mdx)
- [fern/versions/latest/pages/evaluation/rollout-health.mdx](fern/versions/latest/pages/evaluation/rollout-health.mdx)
- [fern/versions/latest/pages/observability/rollout-evidence.mdx](fern/versions/latest/pages/observability/rollout-evidence.mdx)
- [fern/versions/latest/pages/reference/cli-commands.mdx](fern/versions/latest/pages/reference/cli-commands.mdx)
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



The unified NeMo Gym command-line interface (CLI) — invoked via `gym` or its drop-in alias `ng` — serves as the central control plane for NeMo Gym [fern/versions/latest/pages/reference/cli-commands.mdx:6-9](). It consolidates configuration parsing, component discovery, dataset administration, server lifecycle control, and evaluation pipelines under a coherent command group hierarchy.

All CLI logic is anchored by `nemo_gym/cli/main.py`, which implements specialized argument parsing through `_GymArgumentParser` to provide contextual error recovery and fuzzy matching ("did you mean?") for mistyped options [nemo_gym/cli/main.py:45-60](). Flags are declaratively mapped to Hydra and OmegaConf overrides via structured `Flag` definitions [nemo_gym/cli/main.py:63-121](), seamlessly bridging natural language command flags into the underlying configuration system (`GlobalConfigDictParser`) [nemo_gym/cli/eval.py:58-67]().

Title: CLI Architecture and Command Dispatch
```mermaid
flowchart TD
    User["User CLI Input<br/>gym <group> <command>"] --> Parser["Argument Parsing<br/>_GymArgumentParser<br/>nemo_gym/cli/main.py:45"]
    Parser --> Flags["Hydra Override Translation<br/>Flag dataclass<br/>nemo_gym/cli/main.py:63"]
    Flags --> Config["Global Configuration<br/>GlobalConfigDictParser<br/>nemo_gym/cli/eval.py:58"]
    Config --> EnvGroup["Environment Group<br/>gym env<br/>nemo_gym/cli/env.py"]
    Config --> EvalGroup["Evaluation Group<br/>gym eval<br/>nemo_gym/cli/eval.py"]
    Config --> UtilGroup["Utilities & Testing<br/>gym dev / dataset<br/>nemo_gym/cli/main.py"]
```
Sources: [nemo_gym/cli/main.py:45-121](), [nemo_gym/cli/env.py:96-151](), [nemo_gym/cli/eval.py:58-67]()

---

## 12.1. gym env — Running Servers

The `gym env` command group governs server provisioning, environment validation, pre-warming virtual environments, and executing resources server test suites [fern/versions/latest/pages/reference/cli-commands.mdx:43-53](). It manages individual server components across agents, models, resources, and environment servers through `ServerSupervisor` [nemo_gym/cli/env.py:88-92]().

For detailed information on launching servers, checking health, inspecting states, and dumping configurations, see [gym env — Running Servers](#12.1).

Sources: [fern/versions/latest/pages/reference/cli-commands.mdx:43-53](), [nemo_gym/cli/env.py:88-92]()

---

## 12.2. gym eval — Evaluation Commands

The `gym eval` command group orchestrates end-to-end evaluation pipelines, including benchmark preparation (`gym eval prepare`), rollout collection (`gym eval run`), job submission to executors (`gym eval submit`), shard aggregation, health verification, and result comparison (`gym eval compare`) [fern/versions/latest/pages/reference/cli-commands.mdx:54-69](). These commands handle retries, recovery manifests, and automated telemetry integration [nemo_gym/cli/eval.py:58-137]().

For detailed instructions on running evaluations, re-judging existing rollouts, profiling rewards, and handling recovery, see [gym eval — Evaluation Commands](#12.2).

Sources: [fern/versions/latest/pages/reference/cli-commands.mdx:54-69](), [nemo_gym/cli/eval.py:58-137]()

---

## 12.3. Utility and Testing Commands

The utility and testing command groups provide diagnostic helpers, dataset management (upload/download/collate via HuggingFace or GitLab integrations), developer testing suites (`gym dev test`), and migration comparison utilities (`gym dev compare`) [fern/versions/latest/pages/reference/cli-commands.mdx:30-41, 70-73](). 

For comprehensive guides on dataset registries, local test runners, helper scripts, and contribution workflows, see [Utility and Testing Commands](#12.3).

Sources: [fern/versions/latest/pages/reference/cli-commands.mdx:30-41, 70-73]()

---


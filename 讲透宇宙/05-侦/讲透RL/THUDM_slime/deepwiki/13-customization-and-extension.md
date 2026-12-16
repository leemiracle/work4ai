<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/slime · page 13 Customization and Extension · fetched 2026-11-13 -->

# Customization and Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/get_started/customization.md](docs/en/get_started/customization.md)
- [docs/zh/get_started/customization.md](docs/zh/get_started/customization.md)

</details>



## Purpose and Scope

This page documents slime's extensibility system, which allows users to customize nearly every major component of the training pipeline without modifying core framework code. Through path-based function loading, you can inject custom logic for data generation, reward calculation, loss computation, and data processing to adapt slime to complex scenarios like multi-turn dialogues, tool use, agentic workflows, and domain-specific training objectives [docs/en/get_started/customization.md:1-3]().

As a parent page, this section provides a high-level overview of the extension architecture. For detailed guides and implementations, refer to the child pages:
- [Plugin System Overview](#13.1) — `load_function` utility, plugin contracts, customization points, and `.claude/skills` guides. For details, see [Plugin System Overview](#13.1).
- [Custom Rollout Functions](#13.2) — `custom-generate-function-path`, `rollout-function-path`, and `eval-function-path` interfaces. For details, see [Custom Rollout Functions](#13.2).
- [Custom Reward Models](#13.3) — `custom-rm-path`, `async_rm`, and `batched_async_rm` signatures. For details, see [Custom Reward Models](#13.3).
- [Custom Data Processing](#13.4) — `data-source-path`, filters, postprocess and convert-samples hooks. For details, see [Custom Data Processing](#13.4).
- [Megatron Training Hooks](#13.5) — `custom-megatron-init-path`, before-log-prob/train-step hooks, and custom loss hooks. For details, see [Megatron Training Hooks](#13.5).
- [Internal APIs and Utilities](#13.6) — HTTP client, distributed utils, process groups, whitening, and `ReloadableProcessGroup`. For details, see [Internal APIs and Utilities](#13.6).
- [Debugging and Profiling](#13.7) — Debugging tips, profiling tools, trace timeline viewer, and troubleshooting. For details, see [Debugging and Profiling](#13.7).

Sources: [docs/en/get_started/customization.md:1-3]()

---

## Extension Architecture Overview

slime provides a path-based function loading system where users specify Python module paths in command-line arguments. The framework dynamically imports and invokes these functions at specific execution points using the internal loading utility, enabling deep customization without forking the codebase [docs/en/get_started/customization.md:3-3]().

Title: "Extension Loading and Execution Mapping"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        CLIArgs["CLIArguments<br/>(--custom-*-path)"]
        CustomLogic["CustomUserModule<br/>(UserScript.py)"]
    end

    subgraph "CodeEntitySpace"
        LoadFunc["load_function()<br/>(slime.utils)"]
        RolloutMgr["RolloutManager<br/>(slime.rollout.rollout_manager)"]
        GenRollout["generate_rollout<br/>(slime.rollout.sglang_rollout)"]
        TrainActor["MegatronTrainRayActor<br/>(slime.training.actor)"]
    end

    CLIArgs --> LoadFunc
    CustomLogic -. "imported by" .-> LoadFunc
    LoadFunc --> GenRollout
    LoadFunc --> TrainActor
    RolloutMgr --> GenRollout
```
Sources: [docs/en/get_started/customization.md:3-3](), [docs/en/get_started/customization.md:51-60]()

---

## Agentic Extension Patterns

A key strength of slime is its support for agentic workflows through customization interfaces. Instead of forking training kernels, tool use, sandbox interaction, and multi-turn loops are plugged into the existing pipeline via defined hooks [docs/en/get_started/customization.md:32-34]().

The core data structure facilitating this is the `Sample` class, which tracks state across generation, reward scoring, and training [docs/en/get_started/customization.md:99-101](). For instance, `custom_generate` allows per-sample multi-agent generation or tool execution, returning either a single `Sample` or a `list[Sample]` for split trajectories [docs/en/get_started/customization.md:99-101](). For details, see [Custom Rollout Functions](#13.2) and [Custom Reward Models](#13.3).

Title: "Agentic Workflow and Sample Processing Mapping"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        AgentScript["AgentLoop / ToolUse<br/>(Search-R1, CodingAgents)"]
        VerifierService["ExternalVerifier<br/>(Sandbox / RuleRM)"]
    end

    subgraph "CodeEntitySpace"
        CustomGen["custom_generate()<br/>(--custom-generate-function-path)"]
        CustomRM["custom_rm()<br/>(--custom-rm-path)"]
        SampleObj["Sample<br/>(slime.utils.types.Sample)"]
        RolloutMgrActor["RolloutManager<br/>(slime.rollout.rollout_manager)"]
    end

    AgentScript --> CustomGen
    VerifierService --> CustomRM
    CustomGen -- "populates tokens / loss_mask" --o SampleObj
    CustomRM -- "populates reward" --o SampleObj
    SampleObj --> RolloutMgrActor
```
Sources: [docs/en/get_started/customization.md:32-47](), [docs/en/get_started/customization.md:99-101](), [docs/en/get_started/customization.md:108-113]()

---

## Available Extension Points Reference

The table below lists the primary customization interfaces available via function path arguments. For detailed specifications, refer to [Plugin System Overview](#13.1).

| Interface Argument | Purpose | Expected Signature |
|-------------------|---------|-------------------|
| `--rollout-function-path` | Override entire rollout logic | `def(args, rollout_id, data_source, evaluation) -> RolloutFnTrainOutput \| RolloutFnEvalOutput` [docs/en/get_started/customization.md:59-59]() |
| `--custom-generate-function-path` | Override only generation step | `async def(args, sample, sampling_params) -> Sample \| list[Sample]` [docs/en/get_started/customization.md:99-101]() |
| `--custom-rm-path` | Implement custom reward computation logic. | `async def(args, sample: Sample) -> float` or `async def(args, samples: list[Sample]) -> list[float]` [docs/en/get_started/customization.md:13-13]() |
| `--dynamic-sampling-filter-path` | Filter during dynamic sampling | `def(args, samples, **kwargs) -> DynamicFilterOutput` [docs/en/get_started/customization.md:14-14]() |
| `--buffer-filter-path` | Filter buffer before training | `def(args, rollout_id, buffer, num_samples) -> list[list[Sample]]` [docs/en/get_started/customization.md:15-15]() |
| `--custom-loss-function-path` | Implement custom training loss computation. | `None (requires --loss-type custom_loss)` [docs/en/get_started/customization.md:19-19]() |
| `--custom-pg-loss-reducer-function-path` | Customize pg_loss reduction | `def(...) -> Callable` [docs/en/get_started/customization.md:21-21]() |
| `--rollout-data-postprocess-path` | Post-process after log probs | `def(args, samples: list[list[Sample]])` [docs/en/get_started/customization.md:18-18]() |
| `--custom-megatron-init-path` | Custom initialization after Megatron setup. | `def(args)` [docs/en/get_started/customization.md:28-28]() |
| `--custom-tis-function-path` | Off-policy correction logic | `def(args, samples: list[Sample])` [docs/en/get_started/customization.md:20-20]() |
| `--rollout-sample-filter-path` | Determine if individual samples participate in loss calculation. | `def(args, samples: list[Sample])` [docs/en/get_started/customization.md:16-16]() |
| `--data-source-path` | Override the data source for rollout prompts. | `def(args, data_path, tokenizer, is_eval) -> DataSource` [docs/en/get_started/customization.md:26-26]() |
| `--eval-function-path` | Override the rollout function specifically for evaluation. | `def(args, rollout_id, data_source, evaluation=True) -> RolloutFnEvalOutput` [docs/en/get_started/customization.md:27-27]() |
| `--custom-megatron-before-log-prob-hook-path` | Custom logic before log probability computation. | `def(args, model, tokens, position_ids, attention_mask, labels)` [docs/en/get_started/customization.md:29-29]() |
| `--custom-megatron-before-train-step-hook-path` | Custom logic before each training step. | `def(args, model, batch, optimizer, lr_scheduler)` [docs/en/get_started/customization.md:30-30]() |
| `--custom-reward-post-process-path` | Custom post-processing of rewards before advantage computation. | `def(args, samples: list[Sample]) -> list[Sample]` [docs/en/get_started/customization.md:22-22]() |
| `--custom-convert-samples-to-train-data-path` | Override the conversion of samples to training data format. | `def(args, samples: list[Sample]) -> list[TrainData]` [docs/en/get_started/customization.md:23-23]() |
| `--custom-rollout-log-function-path` | Custom logging for training rollouts. | `def(args, rollout_id, samples: list[Sample])` [docs/en/get_started/customization.md:24-24]() |
| `--custom-eval-rollout-log-function-path` | Custom logging for evaluation rollouts. | `def(args, rollout_id, samples: list[Sample])` [docs/en/get_started/customization.md:25-25]() |

Sources: [docs/en/get_started/customization.md:9-30](), [docs/zh/get_started/customization.md:9-30]()

---

## Internal APIs and Utilities

Custom extensions can leverage slime's internal infrastructure for networking, data manipulation, and distributed coordination. For detailed implementation guides on these internals, see [Internal APIs and Utilities](#13.6) and [Debugging and Profiling](#13.7).

- **Tracing**: Custom logic like long-running generation or verifier calls can be debugged using the trace utilities provided in `slime.observability.trace_utils` [docs/en/get_started/customization.md:45-45]().
- **CI/CD Validation**: Customizations should be validated using the project's CI suite, which includes contract tests for customization hooks.
- **Weight Conversion**: The weight conversion scripts allow extending model support for new architectures.
- **Megatron Configuration Overrides**: For training configurations, the YAML-based system allows role-specific overrides for actor and critic training parameters.

Sources: [docs/en/get_started/customization.md:45-45]()

---


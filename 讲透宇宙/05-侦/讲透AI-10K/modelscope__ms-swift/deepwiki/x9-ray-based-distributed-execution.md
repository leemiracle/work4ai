<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/ms-swift · extra page Ray-Based Distributed Execution · fetched 2026-11-19 -->

# Ray-Based Distributed Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/Instruction/Distillation.md](docs/source/Instruction/Distillation.md)
- [docs/source/Instruction/Ray.md](docs/source/Instruction/Ray.md)
- [docs/source_en/Instruction/Distillation.md](docs/source_en/Instruction/Distillation.md)
- [docs/source_en/Instruction/Ray.md](docs/source_en/Instruction/Ray.md)
- [swift/arguments/sampling_args.py](swift/arguments/sampling_args.py)
- [swift/cli/sample.py](swift/cli/sample.py)
- [swift/cli/sft.py](swift/cli/sft.py)
- [swift/pipelines/sampling/base.py](swift/pipelines/sampling/base.py)
- [swift/pipelines/sampling/distill_sampler.py](swift/pipelines/sampling/distill_sampler.py)
- [swift/pipelines/sampling/utils.py](swift/pipelines/sampling/utils.py)
- [swift/pipelines/sampling/vanilla_sampler.py](swift/pipelines/sampling/vanilla_sampler.py)
- [swift/pipelines/train/rlhf.py](swift/pipelines/train/rlhf.py)
- [swift/ray/__init__.py](swift/ray/__init__.py)
- [swift/ray/megatron/gkd_trainer.py](swift/ray/megatron/gkd_trainer.py)
- [swift/ray/megatron/grpo_trainer.py](swift/ray/megatron/grpo_trainer.py)
- [swift/ray/megatron/model_worker.py](swift/ray/megatron/model_worker.py)
- [swift/rl_core/data.py](swift/rl_core/data.py)
- [swift/rlhf_trainers/gkd_helpers.py](swift/rlhf_trainers/gkd_helpers.py)
- [swift/utils/hf_config.py](swift/utils/hf_config.py)
- [tests/general/test_sampler_engine_kwargs.py](tests/general/test_sampler_engine_kwargs.py)
- [tests/utils/test_hf_config.py](tests/utils/test_hf_config.py)
- [tests/utils/test_teacher_adapters.py](tests/utils/test_teacher_adapters.py)

</details>



## Purpose and Scope
This document details the Ray-based distributed execution architecture in `ms-swift`, covering `swift/ray` and `swift/ray_utils`. It explains Ray worker abstractions, resource grouping, Megatron-specific model workers, distributed Ray-based reinforcement learning and distillation trainers (`GRPOTrainer`, `GKDTrainer`), and scaling pipelines for distributed sampling and data generation.

---

## 1. Ray Infrastructure and Worker Groups

The Ray integration in `ms-swift` leverages decorator-based actor and task management via `RayHelper` inside `swift/ray_utils`. Workers are partitioned into logical resource groups (`sampler`, `prm`, `orm`, `actor`, `learner`, etc.) to isolate distinct phases of data generation, reward scoring, and model training.

The `@RayHelper.worker` decorator registers classes as Ray remote actors, pinning them to specific hardware profiles and resource allocations configured via CLI arguments or environment variables [swift/pipelines/sampling/vanilla_sampler.py:26-27]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        RH["RayHelper"] -->|@RayHelper.worker| VS["VanillaSampler"]
        RH -->|@RayHelper.worker| DS["DistillSampler"]
        MMW["MegatronModelWorker"] -->|Wraps Model| TMW["TrainableModelWorker"]
        TMW -->|Extends| MMW
    end

    subgraph "Natural Language Space"
        VS -->|"Sampler Group"| SG["Inference Engine (vLLM / Transformers / Client)"]
        DS -->|"Sampler Group (API)"| OAI["OpenAIEngine"]
        TMW -->|"Learner Group"| MCORE["Megatron Core Training Step"]
    end
```
*Figure 1: Ray Worker Architecture mapping system roles to code entities.*

Sources: `swift/pipelines/sampling/vanilla_sampler.py:26-27()`, `swift/ray/megatron/model_worker.py:18-104()`

---

## 2. Megatron Model Workers

Distributed Ray execution for large-scale Megatron models relies on model worker abstractions defined in `swift/ray/megatron/model_worker.py`. These wrap Megatron model instances to support lifecycle operations, weight synchronization, and CPU offloading.

### MegatronModelWorker
`MegatronModelWorker` wraps a single Megatron model in an inference-only context [swift/ray/megatron/model_worker.py:18-31](). It provides two creation paths:
1. `__init__(args, models, bridge)`: Wraps models initialized in the current process (such as reference models created during pipeline setup).
2. `from_pretrained(args, model_dir)`: Loads an inference-only model (e.g., a reference model or a colocated teacher with distinct weights) independently from disk [swift/ray/megatron/model_worker.py:34-50]().

Key methods include `compute_per_token_logps` which interfaces with Megatron utility routines [swift/ray/megatron/model_worker.py:52-59](), and context-managed offloading (`offload_to_cpu`, `reload_to_gpu`, and `loaded_context`) to manage memory overhead during multi-model execution [swift/ray/megatron/model_worker.py:61-85]().

### TrainableModelWorker
`TrainableModelWorker` inherits from `MegatronModelWorker` and manages active training tasks by wrapping a lifecycle trainer (`_LifecycleTrainer`) [swift/ray/megatron/model_worker.py:87-100](). It exposes optimizer management, step execution via `run_train_step`, and gradient-aware memory offloading for optimizers and model parameters [swift/ray/megatron/model_worker.py:101-129]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        MMW["MegatronModelWorker"] -->|from_pretrained| IC["Inference / Ref Model"]
        MMW -->|compute_per_token_logps| PL["Compute Logprobs"]
        TMW["TrainableModelWorker"] -->|Inherits| MMW
        TMW -->|run_train_step| TS["Optimizer Train Step"]
        TMW -->|offload_to_cpu| OC["Offload Optimizer & Weights"]
    end
```
*Figure 2: Megatron Model Worker lifecycle management.*

Sources: `swift/ray/megatron/model_worker.py:18-130()`

---

## 3. Ray-Based RLHF and Distillation Trainers

Driver-side trainers coordinate distributed worker groups to execute Ray-based reinforcement learning and knowledge distillation pipelines.

### GRPOTrainer (`swift/ray/megatron/grpo_trainer.py`)
The Ray-backed `GRPOTrainer` inherits from `BaseRayTrainer` [swift/ray/megatron/grpo_trainer.py:32-33]() and orchestrates asynchronous or colocated rollouts, advantage estimation, and policy updates.
* **State Preparation**: Configures generation counts (`num_generations`), advantage estimators, reward scaling, and multi-teacher infrastructure [swift/ray/megatron/grpo_trainer.py:35-66]().
* **Multi-Turn Scheduling**: Integrates driver-side multi-turn schedulers (`MultiTurnScheduler`) to support interactive rollouts and gym environments [swift/ray/megatron/grpo_trainer.py:86-120]().
* **Reward Functions**: Resolves and aggregates reward functions alongside optional gym-environment rewards [swift/ray/megatron/grpo_trainer.py:121-135]().

### GKDTrainer (`swift/ray/megatron/gkd_trainer.py`)
The Ray-backed `GKDTrainer` implements generalized knowledge distillation (GKD) on top of Ray worker groups [swift/ray/megatron/gkd_trainer.py:25]().
* **On-Policy/Off-Policy Scheduling**: Controls the distillation schedule probability (`lmbda`) to alternate between student on-policy generation and dataset-driven off-policy distillation [swift/ray/megatron/gkd_trainer.py:31-36]() and [swift/ray/megatron/gkd_trainer.py:98-118]().
* **Colocated Teacher Sync**: Initializes colocated teacher models across workers when explicit teacher model directories are supplied [swift/ray/megatron/gkd_trainer.py:93-96]().

Sources: `swift/ray/megatron/grpo_trainer.py:32-135()`, `swift/ray/megatron/gkd_trainer.py:25-118()`

---

## 4. Ray Sampling and Data Generation Pipelines

`ms-swift` implements distributed sampling architectures for rollout collection and dataset distillation using `VanillaSampler` and `DistillSampler` [swift/pipelines/sampling/vanilla_sampler.py:26-27](), [swift/pipelines/sampling/distill_sampler.py:70-71]().

### VanillaSampler
Decorated with `@RayHelper.worker(group=['sampler', 'prm', 'orm'])`, `VanillaSampler` initializes local inference engines (`TransformersEngine`, `VllmEngine`, or `LmdeployEngine`) to generate completions across partitioned data segments [swift/pipelines/sampling/vanilla_sampler.py:26-55](). It handles message caching (`read_cache`), row normalization, and parallel inference execution (`generate`) [swift/pipelines/sampling/vanilla_sampler.py:59-168]().

### DistillSampler
`DistillSampler` inherits from `VanillaSampler` and targets client-server API endpoints (such as DashScope or OpenAI-compatible servers) using `OpenAIEngine` [swift/pipelines/sampling/distill_sampler.py:12-83](). It bypasses local model weight loading while preserving asynchronous batch distribution and response parsing [swift/pipelines/sampling/distill_sampler.py:84-155]().

Sources: `swift/pipelines/sampling/vanilla_sampler.py:26-172()`, `swift/pipelines/sampling/distill_sampler.py:12-156()`

---

## 5. Recipes and Execution Patterns

The `examples/ray` directory contains execution scripts and configuration recipes demonstrating Ray-based distributed training, rollout generation, and reward modeling. These recipes establish the environment variables, Ray cluster initializations, and argument payloads required to spin up multi-node or multi-GPU training jobs for GRPO, GKD, and large-scale Megatron workflows.

Sources: `swift/pipelines/sampling/vanilla_sampler.py:1-20()`, `swift/ray/megatron/grpo_trainer.py:1-35()`

---


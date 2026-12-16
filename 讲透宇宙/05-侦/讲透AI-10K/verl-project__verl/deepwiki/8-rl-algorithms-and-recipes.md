<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl · page 8 RL Algorithms and Recipes · fetched 2026-11-19 -->

# RL Algorithms and Recipes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/advance/agent_loop.rst](docs/advance/agent_loop.rst)
- [docs/algo/baseline.md](docs/algo/baseline.md)
- [docs/algo/dapo.md](docs/algo/dapo.md)
- [docs/perf/device_tuning.rst](docs/perf/device_tuning.rst)
- [docs/start/agentic_rl.rst](docs/start/agentic_rl.rst)
- [examples/data_preprocess/gsm8k.py](examples/data_preprocess/gsm8k.py)
- [examples/data_preprocess/gsm8k_multiturn_w_tool.py](examples/data_preprocess/gsm8k_multiturn_w_tool.py)
- [examples/data_preprocess/gsm8k_tool_agent_loop.py](examples/data_preprocess/gsm8k_tool_agent_loop.py)

</details>



## Purpose and Scope

This page documents the reinforcement learning algorithms and training recipes supported by `verl`, including how they are implemented, configured, and executed. It covers the modular algorithm framework that enables easy extension of diverse RL algorithms through composable components like advantage estimators, KL controllers, and policy loss functions. `verl` is designed to support production-scale training across various hardware backends including NVIDIA, AMD, and Ascend NPUs [docs/algo/baseline.md:1-39]().

For details on specific algorithm families, refer to the following child pages:
*   [PPO and Variants](#8.1) — PPO variants and entropy control.
*   [GRPO and Outcome-Based Algorithms](#8.2) — GRPO, DAPO, RLOO, GDPO, GPG, OPO, OTB estimators.
*   [Supervised Fine-Tuning](#8.3) — SFT trainers, multiturn SFT dataset, engine-based SFT.
*   [Training Recipes and Examples](#8.4) — Concrete recipes across models/tasks and examples/ conventions.
*   [Advanced Async Training Algorithms](#8.5) — One-step off-policy and fully async policy training systems.
*   [On-Policy Distillation](#8.6) — TeacherModelManager and distillation losses for FSDP and Megatron.
*   [Rollout Correction](#8.7) — Importance/rejection sampling corrections and mismatch metrics.
*   [Self-Play and Preference Algorithms](#8.8) — SPIN, SPPO, DPO extension recipes.

Sources: [docs/algo/baseline.md:1-39]()

## Algorithm Architecture Overview

`verl` implements RL algorithms through a modular architecture that separates concerns into advantage estimation, policy loss computation, and KL divergence control. The trainer orchestrates these components by coordinating distributed worker groups. The training configuration is primarily governed by `AlgoConfig` [verl/trainer/config/ppo_trainer.yaml:67-136]() and managed via rollout correction settings [verl/trainer/config/ppo_trainer.yaml:39-41]().

### Natural Language Space to Code Entity Space Mapping

The following diagrams map high-level RL concepts and agentic workflows to the specific code entities in `verl`.

Title: "RL Algorithm Registry and Configuration Mapping"
```mermaid
graph TD
    AlgoConfig["AlgoConfig (verl/trainer/config/ppo_trainer.yaml)"] --> KLControl["KLControlConfig"]
    AlgoConfig --> FilterGroups["FilterGroupsConfig"]
    AlgoConfig --> RolloutCorr["RolloutCorrectionConfig"]
    
    RolloutCorr --> RolloutCorrectionConfigDef["verl/trainer/config/ppo_trainer.yaml:39-41"]
    
    AlgoConfig --> AdvEstimatorEnum["AdvantageEstimator (verl/trainer/ppo/core_algos.py)"]
    AdvEstimatorEnum --> GAE["GAE"]
    AdvEstimatorEnum --> GRPO["GRPO"]
    AdvEstimatorEnum --> RLOO["RLOO"]
    AdvEstimatorEnum --> GDPO["GDPO"]
    AdvEstimatorEnum --> GPG["GPG"]
    
    AdvEstimatorEnum --> AdvEstimatorRegistry["ADV_ESTIMATOR_REGISTRY"]
    AdvEstimatorRegistry --> GetAdvEstimatorFn["get_adv_estimator_fn"]
    
    KLControl --> AdaptiveKLController["AdaptiveKLController"]
    KLControl --> FixedKLController["FixedKLController"]
    AdaptiveKLController --> ApplyKLPenalty["apply_kl_penalty (verl/trainer/ppo/ray_trainer.py)"]
    FixedKLController --> ApplyKLPenalty
```
Sources: [verl/trainer/config/ppo_trainer.yaml:67-136](), [verl/trainer/ppo/core_algos.py:88-111](), [verl/trainer/ppo/core_algos.py:113-135](), [verl/trainer/ppo/core_algos.py:153-176](), [verl/trainer/ppo/core_algos.py:178-191](), [verl/trainer/ppo/ray_trainer.py:78-117]()

Title: "PPO Training Loop Components"
```mermaid
graph TD
    RayPPOTrainer["RayPPOTrainer.fit()"] --> CreateRLDataset["create_rl_dataset"]
    RayPPOTrainer --> CreateRLSampler["create_rl_sampler"]
    RayPPOTrainer --> ApplyKLPenalty["apply_kl_penalty"]
    RayPPOTrainer --> ExtractReward["extract_reward"]
    RayPPOTrainer --> ComputeAdvantage["AdvantageEstimator.compute_advantage"]
    RayPPOTrainer --> PolicyUpdate["Policy and Value Updates"]
    
    CreateRLDataset --> VerlUtils["verl/trainer/ppo/utils.py"]
    CreateRLSampler --> VerlUtils
    ApplyKLPenalty --> RayTrainerFile["verl/trainer/ppo/ray_trainer.py"]
    ExtractReward --> RewardFile["verl/trainer/ppo/reward.py"]
    ComputeAdvantage --> CoreAlgosFile["verl/trainer/ppo/core_algos.py"]
    PolicyUpdate --> CoreAlgosFile
```
Sources: [verl/trainer/ppo/ray_trainer.py:1-1823](), [verl/trainer/ppo/core_algos.py:1-2559](), [verl/trainer/ppo/utils.py:1-100]()

## Algorithm Families and Child Pages

### PPO and Variants
Proximal Policy Optimization (PPO) is the foundational actor-critic algorithm in `verl`. This family supports advanced policy updates, clipped surrogate objectives, and specialized penalty formulations. The `ppo_trainer.yaml` configuration file [verl/trainer/config/ppo_trainer.yaml]() defines parameters such as `clip_ratio` [docs/examples/config.rst:128]() and `entropy_coeff` [docs/examples/config.rst:129](). For details, see [PPO and Variants](#8.1).

Sources: [docs/examples/config.rst:128-129]()

### GRPO and Outcome-Based Algorithms
Group Relative Policy Optimization (GRPO) and other outcome-based advantage estimators eliminate the need for a separate value critic network by leveraging group sampling and relative scoring. The `adv_estimator` field in `AlgoConfig` [verl/trainer/config/ppo_trainer.yaml:78]() allows selection of estimators like `grpo`, `rloo`, `gdpo`, and `gpg` [verl/trainer/ppo/core_algos.py:97-111](). For details, see [GRPO and Outcome-Based Algorithms](#8.2).

Sources: [verl/trainer/config/ppo_trainer.yaml:78](), [verl/trainer/ppo/core_algos.py:97-111]()

### Supervised Fine-Tuning
`verl` provides dedicated SFT trainer modules, multi-turn SFT dataset handling, and high-performance engine-based training pathways [docs/workers/model_engine.rst:31-45](). For details, see [Supervised Fine-Tuning](#8.3).

Sources: [docs/workers/model_engine.rst:31-45]()

### Training Recipes and Examples
Concrete training recipes across models and tasks are organized under the `examples/` directory following clear naming conventions [docs/perf/device_tuning.rst:1-25](). These recipes demonstrate how to configure various algorithms and engines, such as using `ppo_trainer.yaml` with different `model_engine` overrides like `megatron` [verl/trainer/config/ppo_megatron_trainer.yaml:1-6](). For details, see [Training Recipes and Examples](#8.4).

Sources: [docs/perf/device_tuning.rst:1-25](), [verl/trainer/config/ppo_megatron_trainer.yaml:1-6]()

### Advanced Async Training Algorithms
`verl` supports decoupled training and inference workflows to prevent GPU idling during complex agentic interactions or tool calls [docs/start/agentic_rl.rst:18-35](). This includes one-step off-policy training and fully asynchronous policy training systems. The `TaskRunnerV1` [verl/trainer/main_ppo.py:107-113]() class in `main_ppo.py` orchestrates these advanced training modes. For details, see [Advanced Async Training Algorithms](#8.5).

*   **8.5.1 One-Step Off-Policy Training**: Resource isolation and NCCL parameter synchronization. For details, see [Advanced Async Training Algorithms](#8.5).
*   **8.5.2 Fully Async Policy Training**: Decoupled Trainer and Rollouter with streaming inference and partial rollouts [docs/start/agentic_rl.rst:18-35](). For details, see [Advanced Async Training Algorithms](#8.5).
*   **8.5.3 Dynamic Resource Scheduling**: Managed via `DynamicResourceController` and utilization metrics. For details, see [Advanced Async Training Algorithms](#8.5).

Sources: [verl/trainer/main_ppo.py:107-113](), [docs/start/agentic_rl.rst:18-35]()

### On-Policy Distillation
The on-policy distillation pipeline utilizes `TeacherModelManager` to coordinate distillation losses during active training loops. Distillation can be enabled via the `distillation` configuration [verl/trainer/config/ppo_trainer.yaml:43-44]() and checked using `is_distillation_enabled` [verl/trainer/ppo/ray_trainer.py:41](). For details, see [On-Policy Distillation](#8.6).

Sources: [verl/trainer/config/ppo_trainer.yaml:43-44](), [verl/trainer/ppo/ray_trainer.py:41]()

### Rollout Correction
Rollout correction handles off-policy discrepancies arising from training-inference backend mismatches using importance sampling (IS) weights and rejection sampling (RS) masks. The `rollout_correction` configuration [docs/examples/config.rst:131-136]() within the actor settings specifies parameters like `rollout_is` and `rollout_is_threshold`. For details, see [Rollout Correction](#8.7).

Sources: [docs/examples/config.rst:131-136]()

### Self-Play and Preference Algorithms
`verl` infrastructure natively supports self-play and preference optimization extension recipes, including SPIN, SPPO, and DPO-like variants [docs/algo/baseline.md:33-37](). The `use_pf_ppo` flag [verl/trainer/config/ppo_trainer.yaml:125]() and `pf_ppo` settings [verl/trainer/config/ppo_trainer.yaml:128-134]() in the algorithm configuration enable preference feedback PPO. For details, see [Self-Play and Preference Algorithms](#8.8).

Sources: [docs/algo/baseline.md:33-37](), [verl/trainer/config/ppo_trainer.yaml:125](), [verl/trainer/config/ppo_trainer.yaml:128-134]()

## Core Algorithm Components

### Advantage Estimator System

The advantage estimator system provides a registry-based framework for implementing different advantage computation methods. The `AdvantageEstimator` enum [verl/trainer/ppo/core_algos.py:88-111]() lists supported estimators, which are registered using `register_adv_est` [verl/trainer/ppo/core_algos.py:116-135]() and retrieved via `get_adv_estimator_fn` [verl/trainer/ppo/core_algos.py:137-150]().

| Algorithm Key | Description |
|:---|:---|
| `gae` | Generalized Advantage Estimation; requires a critic model |
| `grpo` | Group Relative Policy Optimization; uses group-based normalization |
| `rloo` | REINFORCE Leave-One-Out estimator |
| `reinforce_plus_plus` | Enhanced REINFORCE implementation |
| `gdpo` | Generalized Differential Policy Optimization |
| `gpg` | Generative Policy Gradient |
| `remax` | REINFORCE with Max-Entropy |
| `opo` | Off-Policy Optimization |
| `grpo_passk` | GRPO with top-K sampling |
| `rloo_vectorized` | Vectorized RLOO |
| `grpo_vectorized` | Vectorized GRPO |
| `optimal_token_baseline` | Optimal Token Baseline |
| `tir_optimal_token_baseline` | TIR Optimal Token Baseline |

Sources: [verl/trainer/ppo/core_algos.py:88-111](), [verl/trainer/ppo/core_algos.py:116-135](), [verl/trainer/ppo/core_algos.py:137-150]()

### KL Divergence Control and Rollout Correction

`verl` supports diverse KL control mechanisms configured via fixed or adaptive horizons. The `kl_ctrl` section in the algorithm configuration [verl/trainer/config/ppo_trainer.yaml:107-123]() defines the type (`fixed` or `adaptive`), `kl_coef`, `horizon`, and `target_kl`. The `AdaptiveKLController` [verl/trainer/ppo/core_algos.py:153-176]() and `FixedKLController` [verl/trainer/ppo/core_algos.py:178-191]() classes manage these. Additionally, the rollout correction module supports token-level and sequence-level importance sampling weights, safety clipping bounds, and rejection sampling masks to prevent RL collapse caused by training-inference precision or backend mismatches.

Sources: [verl/trainer/config/ppo_trainer.yaml:107-123](), [verl/trainer/ppo/core_algos.py:153-176](), [verl/trainer/ppo/core_algos.py:178-191]()

## Summary

`verl`'s RL framework provides robust, production-ready abstractions supporting traditional PPO, GRPO, advanced rollout correction, and asynchronous multi-policy pipelines. For detailed implementation guides and child page references, consult the sections above.

Sources: []()

---


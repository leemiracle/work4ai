<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl · page 5 PPO Training System · fetched 2026-11-13 -->

# PPO Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/examples/config.rst](docs/examples/config.rst)
- [verl/trainer/config/ppo_megatron_trainer.yaml](verl/trainer/config/ppo_megatron_trainer.yaml)
- [verl/trainer/config/ppo_trainer.yaml](verl/trainer/config/ppo_trainer.yaml)
- [verl/trainer/main_ppo.py](verl/trainer/main_ppo.py)
- [verl/trainer/ppo/core_algos.py](verl/trainer/ppo/core_algos.py)
- [verl/trainer/ppo/ray_trainer.py](verl/trainer/ppo/ray_trainer.py)

</details>



The purpose and scope of this page is to provide a comprehensive architectural overview of the PPO training implementation in `verl`, coordinating distributed Ray workers, memory-efficient training engines (`FSDPEngine` and `MegatronEngine`), high-throughput inference backends (`vLLM` and `SGLang`), and diverse advantage and reward estimators. As a parent page, it introduces core components at a high level and links to detailed child pages.

Sources: [verl/trainer/ppo/ray_trainer.py:17-19](), [verl/trainer/main_ppo.py:33-41]()

---

## 5.1. PPO Training Overview

The PPO training framework is orchestrated by a single-controller architecture where a Ray driver process (`RayPPOTrainer` or its V1 counterparts) manages distributed worker groups [verl/trainer/ppo/ray_trainer.py:17-19](), [verl/trainer/main_ppo.py:33-41](). The system relies on three primary model roles: an **Actor** (`Role.ACTOR`) for policy optimization, a **Critic** (`Role.CRITIC`) for value estimation, and a **Reference Policy** (`Role.REF_POLICY`) for baseline probabilities.

Diagram: PPO System Component Architecture
```mermaid
graph TD
    subgraph Ray_Driver_Controller ["Ray Driver ray_trainer.py"]
        RayPPOTrainer["RayPPOTrainer.fit()\nverl/trainer/ppo/ray_trainer.py"]
    end

    subgraph Ray_Worker_Groups ["Ray Worker Groups"]
        actor_rollout_wg["RayWorkerGroup\nActorRolloutRefWorker"]
        critic_wg["RayWorkerGroup\nCriticWorker"]
        ref_policy_wg["RayWorkerGroup\nActorRolloutRefWorker"]
        RayPPOTrainer --> actor_rollout_wg
        RayPPOTrainer --> critic_wg
        RayPPOTrainer --> ref_policy_wg
    end

    subgraph Model_Execution_Engines ["Distributed Engines"]
        FSDPEngine_Actor["FSDPEngine / MegatronEngine"]
        FSDPEngine_Critic["FSDPEngine / MegatronEngine"]
        FSDPEngine_Ref["FSDPEngine / MegatronEngine"]
        actor_rollout_wg --> FSDPEngine_Actor
        critic_wg --> FSDPEngine_Critic
        ref_policy_wg --> FSDPEngine_Ref
    end
```
Sources: [verl/trainer/ppo/ray_trainer.py:17-39](), [verl/trainer/main_ppo.py:33-41](), [verl/trainer/ppo/utils.py:51-61]()

For details on the algorithm workflow and components, see [PPO Training Overview](#5.1).

---

## 5.2. Training Loop

The core training execution flow is managed by `RayPPOTrainer.fit()` [verl/trainer/ppo/ray_trainer.py:17](). Each iteration loops through prompt sampling via `StatefulDataLoader`, rollout generation, reference log-probability collection, reward computation via `extract_reward()`, KL penalty adjustments via `apply_kl_penalty()`, advantage estimation, and multi-epoch policy/value updates.

Diagram: PPO Training Iteration Data Flow
```mermaid
flowchart TD
    SDL["StatefulDataLoader\ntrain_dataloader"] --> Gen["Rollout Generation\nAgentLoopManager"]
    Gen --> Ref["Reference Log-Probs\ncompute_ref_log_prob"]
    Ref --> RM["Reward Computation\nextract_reward"]
    RM --> KL["KL Penalty\napply_kl_penalty"]
    KL --> Crit["Critic Values\ncompute_values"]
    Crit --> Adv["Advantage Estimation\ncompute_gae_advantage_return"]
    Adv --> Upd["Policy & Value Updates\nupdate_actor / update_critic"]
```
Sources: [verl/trainer/ppo/ray_trainer.py:30-35](), [verl/trainer/ppo/ray_trainer.py:78-117]()

For a comprehensive walkthrough of the training loop, see [Training Loop](#5.2).

---

## 5.3. Actor Workers

Actor workers manage policy model execution during training updates and weight synchronization. Built on top of either PyTorch FSDP (`FSDPEngine`) or Megatron-LM (`MegatronEngine`), they handle distributed gradient accumulation, tensor parallelism, sequence parallelism (`ulysses_sequence_parallel_size`), and optimizer step execution [docs/examples/config.rst:120-158]().

Sources: [docs/examples/config.rst:120-158](), [verl/trainer/ppo/utils.py:51-61]()

For detailed architecture and backend implementations, see [Actor Workers](#5.3).

---

## 5.4. Critic Workers

`CriticWorker` instances handle value function estimation ($v(s)$) required by advantage estimators like GAE. They operate in training mode during value loss optimization and inference mode during value evaluation. Like actors, they support FSDP and Megatron distributed backends [verl/trainer/config/ppo_trainer.yaml:30-31]().

Sources: [verl/trainer/ppo/utils.py:57](), [verl/trainer/config/ppo_trainer.yaml:30-31]()

For implementation specifics and state management, see [Critic Workers](#5.4).

---

## 5.5. ActorRolloutRefWorker

The `ActorRolloutRefWorker` is a colocated worker class that manages up to three logical roles (Actor, Rollout inference engine, and Reference policy) on shared GPU memory resources under `hybrid_engine: true` [verl/trainer/config/ppo_trainer.yaml:53-60](). It coordinates memory management, weight broadcasting, and sleep/wake cycles between training and generation phases.

Sources: [verl/trainer/ppo/utils.py:51-61](), [verl/trainer/config/ppo_trainer.yaml:53-60]()

For a deep dive into resource sharing and replica management, see [ActorRolloutRefWorker](#5.5).

---

## 5.6. Advantage Estimation

`verl` supports a wide range of advantage estimators registered through `ADV_ESTIMATOR_REGISTRY` in `core_algos.py`. Supported algorithms include Generalized Advantage Estimation (`gae`), Group Relative Policy Optimization (`grpo`), REINFORCE Leave-One-Out (`rloo`), ReMax (`remax`), Generalized Differential Policy Optimization (`gdpo`), and Optimal Token Baseline (`optimal_token_baseline`) [verl/trainer/ppo/core_algos.py:88-111]().

Diagram: Advantage Estimator Registry Mapping
```mermaid
graph TD
    subgraph Registry ["ADV_ESTIMATOR_REGISTRY"]
        gae["GAE\nAdvantageEstimator.GAE"]
        grpo["GRPO\nAdvantageEstimator.GRPO"]
        rloo["RLOO\nAdvantageEstimator.RLOO"]
        remax["ReMax\nAdvantageEstimator.REMAX"]
        gdpo["GDPO\nAdvantageEstimator.GDPO"]
        otb["Optimal Token Baseline\nAdvantageEstimator.OPTIMAL_TOKEN_BASELINE"]
    end
```
Sources: [verl/trainer/ppo/core_algos.py:88-111](), [verl/trainer/ppo/core_algos.py:113-151]()

For mathematical formulations and registry details, see [Advantage Estimation](#5.6).

---

## 5.7. Reward Computation

The reward subsystem (`extract_reward`) combines rule-based verification, custom reward functions, external reward model scoring, and sandbox execution environments. Additionally, `apply_kl_penalty()` computes token-level KL divergence against the reference policy using `core_algos.kl_penalty()` and incorporates penalty coefficients into the final token rewards [verl/trainer/ppo/ray_trainer.py:78-117]().

Sources: [verl/trainer/ppo/ray_trainer.py:51-117](), [verl/trainer/config/ppo_trainer.yaml:97-120]()

For reward pipeline architecture and KL configuration, see [Reward Computation](#5.7).

---

## 5.8. Policy and Value Updates

Policy updates utilize clipped surrogate objectives (PPO-clip variants) with optional KL regularization losses. Critic updates optimize Mean Squared Error (MSE) value loss against returns. Both modules support micro-batching, gradient clipping, dynamic batch sizing, and learning rate scheduling [docs/examples/config.rst:120-158]().

Sources: [docs/examples/config.rst:120-158](), [verl/trainer/config/ppo_trainer.yaml:62-130]()

For loss definitions and optimization steps, see [Policy and Value Updates](#5.8).

---

## 5.9. Metrics and Monitoring

Training telemetry tracks algorithm statistics (KL divergence, advantage means, policy entropy), rollout metrics (speculative decoding accept rates via `compute_spec_decode_metrics()`), throughput (`compute_throughout_metrics()`), and timing breakdowns (`compute_timing_metrics()`) [verl/trainer/ppo/ray_trainer.py:44-50](). Metrics can be logged to console, Weights & Biases, MLflow, or monitored via RL-Insight and Prometheus dashboards.

Sources: [verl/trainer/ppo/ray_trainer.py:44-50](), [verl/trainer/ppo/metric_utils.py:44-50]()

For logging setups and instrumentation, see [Metrics and Monitoring](#5.9).

---

## 5.10. V1 Trainer Architecture

The `verl/trainer/ppo/v1` directory introduces a new family of trainers, selected via `trainer.use_v1` in the configuration. This includes `trainer_base`, `trainer_sync`, `trainer_colocate_async`, and `trainer_separate_async`. These V1 trainers offer enhanced flexibility in managing replay buffers, LLM servers, and metrics aggregation. The `TaskRunnerV1` class [verl/trainer/main_ppo.py:114-116]() is responsible for initializing and running these V1 trainers, including setting up the `AgentLoopManagerTQ` for sequence generation [verl/trainer/main_ppo.py:127-147]().

Diagram: V1 Trainer Architecture Overview
```mermaid
graph TD
    TRV1["TaskRunnerV1\nverl/trainer/main_ppo.py"] --> GetTrainerCls["get_trainer_cls(config.trainer.v1.trainer_mode)\nverl/trainer/ppo/v1/__init__.py"]
    GetTrainerCls --> TrainerBase["TrainerBase"]
    GetTrainerCls --> TrainerSync["TrainerSync"]
    GetTrainerCls --> TrainerColocateAsync["TrainerColocateAsync"]
    GetTrainerCls --> TrainerSeparateAsync["TrainerSeparateAsync"]

    TRV1 --> InitAgentLoopManager["init_agent_loop_manager()\nverl/trainer/main_ppo.py"]
    InitAgentLoopManager --> AgentLoopManagerTQ["AgentLoopManagerTQ\nverl/trainer/ppo/v1/agent_loop_manager.py"]

    subgraph V1_Trainer_Components ["V1 Components"]
        TrainerBase --> ReplayBuffer["ReplayBuffer"]
        TrainerBase --> LLMServer["LLMServer"]
        TrainerBase --> MetricsAggregation["Metrics Aggregation"]
    end
```
Sources: [verl/trainer/main_ppo.py:114-158]()

For detailed documentation on the V1 trainer family, their configurations, and specific use cases, see [V1 Trainer Architecture](#5.10).

---


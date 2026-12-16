<!-- source: DeepWiki mcp.deepwiki.com · repo RLinf/RLinf · page 6 Embodied RL · fetched 2026-11-13 -->

# Embodied RL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)

</details>



This page provides a high-level overview of the Embodied RL infrastructure within RLinf. It describes the primary components, their coordination, and the supported models and environments for robotic control and interactive physical tasks. Detailed technical specifications for each subsystem are available in the linked child pages.

Sources: [rlinf/runners/embodied_runner.py:53-66]()

---

## Domain Summary

The Embodied RL domain handles reinforcement learning for robotic control, scaling from simulated tabletop manipulation and navigation to real-world deployment. Key features include:

*   **On-Policy & Off-Policy Support**: Implementation of PPO, GRPO, SAC, RLPD, IQL, and DAgger tailored for continuous action spaces and high-dimensional observations [rlinf/runners/embodied_runner.py:52-66](), [rlinf/workers/actor/fsdp_actor_worker.py:96-135]().
*   **VLA Fine-Tuning**: Native support for Vision-Language-Action models like `OPENVLA`, `OPENPI`, `STARVLA`, `GR00T`, `DEXBOTIC`, and `LingBotVLA` [rlinf/config.py:81-156]().
*   **Action Chunking**: Support for multi-step action prediction to improve temporal consistency, managed via environment-specific preparation utilities [rlinf/envs/action_utils.py:1-63]().
*   **Real-World Integration**: Specialized support for Franka robots, XSquare Turtle2, GimArm, and DOS-W1 hardware [README.md:34]().
*   **World Model Training**: Capabilities to train policies within learned simulators such as `Cosmos3`, `SD3`, and `WAN22_TI2V_5B` [rlinf/config.py:104,118-119]().
*   **Asynchronous Orchestration**: Support for overlapping environment interaction with training to maximize throughput via `AsyncEmbodiedRunner` variants [rlinf/runners/embodied_runner.py:74-76]().

Sources: [rlinf/runners/embodied_runner.py:52-76](), [rlinf/config.py:81-156](), [README.md:34]()

---

## High-Level Component Map

The following diagrams illustrate the relationship between the orchestration runners, distributed workers, action preparation pipelines, and underlying code entities, bridging natural language concepts to exact code identifiers.

### Diagram: Embodied RL System Architecture

```mermaid
graph TD
    subgraph "Orchestration"
        ER["EmbodiedRunner rlinf/runners/embodied_runner.py"]
    end

    subgraph "Actor Workers (Training)"
        FA["EmbodiedFSDPActor rlinf/workers/actor/embodied_fsdp_actor_worker.py"]
        SAC_A["EmbodiedSACFSDPPolicy rlinf/workers/actor/fsdp_sac_policy_worker.py"]
        NFT_A["EmbodiedNFTFSDPPolicy rlinf/workers/actor/fsdp_nft_policy_worker.py"]
        RLTAC_A["RLTACFSDPPolicy rlinf/workers/actor/fsdp_rlt_ac_policy_worker.py"]
        RLTTD3_A["RLTTD3FSDPPolicy rlinf/workers/actor/fsdp_rlt_td3_policy_worker.py"]
        DAGGER_A["EmbodiedDAGGERFSDPPolicy rlinf/workers/actor/fsdp_dagger_policy_worker.py"]
        PIPE_FA["PipelineEmbodiedFSDPActor rlinf/workers/actor/fsdp_actor_worker_pipeline.py"]
    end

    subgraph "Rollout Workers (Inference)"
        RW["MultiStepRolloutWorker rlinf/workers/rollout/hf/huggingface_worker.py"]
        PHYAI_RW["PhyAIRolloutWorker rlinf/workers/rollout/phyai/phyai_rollout_worker.py"]
    end

    subgraph "Environment Workers"
        EW["EnvWorker rlinf/workers/env/env_worker.py"]
    end

    subgraph "Reward Workers"
        RW_MODEL["EmbodiedRewardWorker rlinf/workers/reward/reward_worker.py"]
        RW_API["EmbodiedAPIRewardWorker rlinf/workers/reward/reward_worker.py"]
    end

    subgraph "Physical and Simulated Envs"
        MS["MANISKILL rlinf/envs/sim/maniskill/maniskill_env.py"]
        LB["LIBERO rlinf/envs/sim/libero/libero_env.py"]
        GS["GENESIS rlinf/envs/sim/genesis/genesis_env.py"]
        RW_ENV["REALWORLD rlinf/envs/real/real_world_env.py"]
        WM["WorldModels rlinf/envs/sim/world_model/world_model_env.py"]
    end

    ER --> FA
    ER --> SAC_A
    ER --> NFT_A
    ER --> RLTAC_A
    ER --> RLTTD3_A
    ER --> DAGGER_A
    ER --> PIPE_FA
    ER --> RW
    ER --> PHYAI_RW
    ER --> EW
    ER --> RW_MODEL
    ER --> RW_API
    EW --> MS
    EW --> LB
    EW --> GS
    EW --> RW_ENV
    EW --> WM
```
Sources: [rlinf/runners/embodied_runner.py:52-72](), [rlinf/workers/rollout/hf/huggingface_worker.py:41-55](), [rlinf/workers/env/env_worker.py:61-102](), [rlinf/envs/__init__.py:76-189]()

---

## Worker Roles and Communication

RLinf decouples simulation, inference, and training into specialized worker groups to maximize throughput.

| Worker Class | Code Entity | Primary Responsibility |
|---|---|---|
| **EnvWorker** | `EnvWorker` | Manages environment lifecycle, observation processing, and auto-reset behavior [rlinf/workers/env/env_worker.py:61-140](). |
| **RolloutWorker** | `MultiStepRolloutWorker` | Performs model inference to generate action chunks using HuggingFace backends [rlinf/workers/rollout/hf/huggingface_worker.py:41-139](). |
| **FSDPActor** | `FSDPActor` / `EmbodiedFSDPActor` | Orchestrates distributed training using FSDP, handles policy updates and advantage computation [rlinf/workers/actor/fsdp_actor_worker.py:96-135](). |
| **RewardWorker** | `EmbodiedRewardWorker` / `EmbodiedAPIRewardWorker` | Computes rewards, potentially using external models or APIs [examples/embodiment/train_embodied_agent.py:169-173](). |

### Communication Channels
Workers communicate using asynchronous `Channel` primitives to ensure non-blocking execution [rlinf/runners/embodied_runner.py:94-100]():
*   **Env Channel**: Transfers environment observations to rollout workers [rlinf/runners/embodied_runner.py:95]().
*   **Rollout Channel**: Transfers generated actions back to environment workers [rlinf/runners/embodied_runner.py:96]().
*   **Actor Channel**: Transfers collected experience (trajectories) to training actors [rlinf/runners/embodied_runner.py:97]().
*   **Reward Channel**: Optional channel for standalone reward model computation [rlinf/runners/embodied_runner.py:99]().

Sources: [rlinf/runners/embodied_runner.py:94-100](), [rlinf/workers/env/env_worker.py:61-100](), [rlinf/workers/rollout/hf/huggingface_worker.py:133-138]()

---

## Supported Models and Environments

### VLA Models
RLinf supports a wide array of Vision-Language-Action architectures via the `SupportedModel` registry [rlinf/config.py:43-156]():
*   **OpenVLA / OpenVLA-OFT**: SOTA vision-language-action models with optimized fine-tuning [rlinf/config.py:86-87]().
*   **OpenPI / StarVLA / MolmoAct2**: High-performance embodied foundation models [rlinf/config.py:88-91]().
*   **GR00T / GR00T_N1D6 / GR00T_N1D7**: Specialized models for humanoid and general simulation [rlinf/config.py:97, 121, 123]().
*   **LingBotVLA / DexBotic**: Advanced models for dexterous manipulation [rlinf/config.py:98-99, 105]().
*   **DreamZero / ABot-M0 / Evo1**: Support for SFT and RL fine-tuning [rlinf/config.py:100, 106, 124]().

### Environments and Action Preparation
Different environments require specific action transformations (e.g., gripper normalization, dimension extraction). These are centralized in `action_utils.py`.

### Diagram: Action Preparation Flow

```mermaid
graph LR
    subgraph "Model Inference Output"
        RAW["PolicyOutput rlinf/data/schema/embodied_types.py"]
    end

    subgraph "Action Utilities rlinf/envs/action_utils.py"
        MS_P["prepare_actions_for_maniskill"]
        LB_P["prepare_actions_for_libero"]
        IL_P["prepare_actions_for_isaaclab"]
        RC_P["prepare_actions_for_robocasa"]
        GS_P["prepare_actions_for_genesis"]
        PL_P["prepare_actions_for_polaris"]
        CA_P["prepare_actions_for_calvin"]
        MW_P["prepare_actions_for_metaworld"]
    end

    RAW --> MS_P
    RAW --> LB_P
    RAW --> IL_P
    RAW --> RC_P
    RAW --> GS_P
    RAW --> PL_P
    RAW --> CA_P
    RAW --> MW_P
    MS_P --> MS_ENV["ManiskillEnv rlinf/envs/sim/maniskill/maniskill_env.py"]
    LB_P --> LB_ENV["LiberoEnv rlinf/envs/sim/libero/libero_env.py"]
    IL_P --> IL_ENV["IsaacLab rlinf/envs/sim/isaaclab/__init__.py"]
    RC_P --> RC_ENV["RobocasaEnv rlinf/envs/sim/robocasa/robocasa_env.py"]
    GS_P --> GS_ENV["GenesisEnv rlinf/envs/sim/genesis/genesis_env.py"]
    PL_P --> PL_ENV["PolarisEnv rlinf/envs/sim/polaris/polaris_env.py"]
    CA_P --> CA_ENV["CalvinEnv rlinf/envs/sim/calvin/calvin_gym_env.py"]
    MW_P --> MW_ENV["MetaWorldEnv rlinf/envs/sim/metaworld/metaworld_env.py"]
```
Sources: [rlinf/envs/action_utils.py:1-194](), [rlinf/data/schema/embodied_types.py:33-33](), [rlinf/envs/__init__.py:76-189]()

---

## Training Algorithms and Workflows

*   **On-Policy (PPO/GRPO)**: Standard for fine-tuning VLAs and continuous control policies via `EmbodiedRunner` [rlinf/runners/embodied_runner.py:53-66]().
*   **Off-Policy & Imitation (SAC, RLPD, IQL, DAgger)**: Preferred for sample efficiency and offline-to-online learning [rlinf/workers/actor/fsdp_actor_worker.py:96-135]() [rlinf/workers/env/env_worker.py:151-158]().
*   **World Models & Reward Modeling**: Advanced pipelines utilizing video generation models or external vision-language reward models [rlinf/config.py:104,118-119]().

Sources: [rlinf/runners/embodied_runner.py:53-66](), [rlinf/workers/actor/fsdp_actor_worker.py:96-135](), [rlinf/workers/env/env_worker.py:151-158]()

---

## Sub-Page Index

For detailed technical specifications, refer to the child pages:

- **6.1 Embodied Training Pipeline**: Explain the full embodied RL training loop: environment interaction, rollout generation, advantage computation, pipeline stages, and policy updates. For details, see [Embodied Training Pipeline](#6.1) ([rlinf/runners/embodied_runner.py]()).
- **6.2 Environment Workers**: Document `EnvWorker`, environment abstraction, observation processing, action preparation (`prepare_actions`), env wrappers, and auto-reset behavior. For details, see [Environment Workers](#6.2) ([rlinf/workers/env/env_worker.py]()).
- **6.3 Environment Integrations**: Detail supported environments (ManiSkill, LIBERO, BEHAVIOR, IsaacLab, Genesis, RoboCasa, MetaWorld, CALVIN, RoboTwin, EmbodiChain, Roboverse, D4RL), vectorized env infrastructure, and configs. For details, see [Environment Integrations](#6.3).
- **6.4 Rollout Workers**: Explain `MultiStepRolloutWorker`, action generation, model inference optimization, decoupled mode, and pipeline parallelism. For details, see [Rollout Workers](#6.4) ([rlinf/workers/rollout/hf/huggingface_worker.py]()).
- **6.5 VLA Models and Architectures**: Document OpenVLA, OpenVLA-OFT, OpenPI/pi0/pi0.5, GR00T, LingBotVLA, DexBotic, DreamZero, StarVLA, MolmoAct2, CNN/MLP policies, and RTC guidance. For details, see [VLA Models and Architectures](#6.5) ([rlinf/config.py]()).
- **6.6 PPO and GRPO for Embodied AI**: Explain PPO and GRPO implementation for embodied tasks, advantage estimation, clipped objectives, and entropy tuning. For details, see [PPO and GRPO for Embodied AI](#6.6) ([rlinf/workers/actor/fsdp_actor_worker.py]()).
- **6.7 SAC, RLPD, IQL and DAgger**: Document off-policy and imitation algorithms for embodied learning: SAC, RLPD, CrossQ, IQL, DSRL, RLT, and DAgger/HG-DAgger workers. For details, see [SAC, RLPD, IQL and DAgger](#6.7).
- **6.8 Replay Buffers and Data Collection**: Explain `TrajectoryReplayBuffer`, demo buffers, LeRobot dataset writers/toolkits, episode collection wrappers, async preloading, and sampling. For details, see [Replay Buffers and Data Collection](#6.8).
- **6.9 Real-World Robot Training**: Guide for training policies on physical robots (Franka, dual-Franka, Turtle2, GimArm, DOSW1, Piper, SO101), teleoperation, cameras, safety, and verification. For details, see [Real-World Robot Training](#6.9).
- **6.10 World Model Training**: Document training in learned world models (OpenSora, WAN, Cosmos3, DreamZero), dynamics model integration, datasets, and rollout generation. For details, see [World Model Training](#6.10).
- **6.11 Supervised Fine-Tuning (SFT)**: Document the SFT subsystem: `FSDPSftWorker`, VLA/VLM/CFG/value SFT workers, examples/sft configs, dataset transforms, and norm-stat toolkits. For details, see [Supervised Fine-Tuning (SFT)](#6.11).
- **6.12 Offline RL and Reward Models**: Explain offline RL workflows (RECAP advantage labeling, STEAM pair datasets, value-model SFT, policy optimization) and reward modeling (VLM trend reward, reward workers). For details, see [Offline RL and Reward Models](#6.12).
- **6.13 Diffusion Model Training**: Document diffusion/video model training and RL fine-tuning under `rlinf/models/diffusion` (SD3, WAN) and script examples; relation to world-model and DreamZero stacks. For details, see [Diffusion Model Training](#6.13).

Sources: [rlinf/runners/embodied_runner.py:53-115](), [rlinf/workers/env/env_worker.py:61-142](), [rlinf/config.py:43-156]()

---


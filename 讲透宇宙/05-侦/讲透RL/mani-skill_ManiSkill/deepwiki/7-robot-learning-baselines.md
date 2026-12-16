<!-- source: DeepWiki mcp.deepwiki.com · repo mani-skill/ManiSkill · page 7 Robot Learning Baselines · fetched 2026-11-13 -->

# Robot Learning Baselines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yaml](.readthedocs.yaml)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/source/tasks/index.md](docs/source/tasks/index.md)
- [docs/source/user_guide/additional_resources/benchmarking_results/rtx_4090/fps_num_envs_state.png](docs/source/user_guide/additional_resources/benchmarking_results/rtx_4090/fps_num_envs_state.png)
- [docs/source/user_guide/reinforcement_learning/baselines.md](docs/source/user_guide/reinforcement_learning/baselines.md)
- [docs/source/user_guide/reinforcement_learning/index.md](docs/source/user_guide/reinforcement_learning/index.md)
- [docs/source/user_guide/tutorials/custom_tasks/loading_objects.md](docs/source/user_guide/tutorials/custom_tasks/loading_objects.md)
- [docs/source/user_guide/vision_language_action_models/index.md](docs/source/user_guide/vision_language_action_models/index.md)
- [examples/baselines/README.md](examples/baselines/README.md)
- [examples/baselines/experimental/README.md](examples/baselines/experimental/README.md)
- [examples/baselines/experimental/sac_moe/README.md](examples/baselines/experimental/sac_moe/README.md)
- [examples/baselines/ppo/README.md](examples/baselines/ppo/README.md)
- [mani_skill/envs/tasks/quadruped/quadruped_reach.py](mani_skill/envs/tasks/quadruped/quadruped_reach.py)

</details>



ManiSkill provides a comprehensive suite of robot learning baselines, including **Reinforcement Learning (RL)**, **Imitation Learning (IL)**, and experimental **Vision-Language-Action (VLA)** models [docs/source/user_guide/reinforcement_learning/baselines.md:3-17](), [docs/source/user_guide/vision_language_action_models/index.md:3-7](). These baselines leverage GPU-parallelized simulation to achieve high-throughput training and evaluation.

This page serves as a high-level overview. For detailed technical information, see the child pages:
- [Reinforcement Learning Baselines (PPO, SAC, TD-MPC2)](#7.1)
- [Imitation Learning Baselines (BC, Diffusion Policy, ACT)](#7.2)
- [StableBaselines3 Integration](#7.3)

---

## 7.1. Reinforcement Learning Baselines (PPO, SAC, TD-MPC2)

ManiSkill supports online reinforcement learning algorithms optimized for batched vector environments [examples/baselines/ppo/README.md:3-5](), [docs/source/user_guide/reinforcement_learning/baselines.md:9-17](). Implementations include single-file PyTorch scripts for Proximal Policy Optimization (`ppo.py`, `ppo_rgb.py`, `ppo_fast.py`) [examples/baselines/ppo/README.md:3-7](), Soft Actor-Critic (`sac`) [docs/source/user_guide/reinforcement_learning/baselines.md:16-16](), Temporal Difference Learning for Model Predictive Control (`td-mpc2`) [docs/source/user_guide/reinforcement_learning/baselines.md:17-17](), and experimental Mixture-of-Experts extensions (`sac_moe.py`) [examples/baselines/experimental/sac_moe/README.md:3-7]().

For deep technical details on Args dataclasses, neural network architectures, encoders, replay buffers, and logging pipelines, see [Reinforcement Learning Baselines (PPO, SAC, TD-MPC2)](#7.1).

### Learning System Entity Map
```mermaid
graph TD
    subgraph "AlgorithmSpace"
        A["ppo.py / ppo_rgb.py"] -->|manages| B["AgentClass"]
        B -->|contains| C["Actor / Critic Networks"]
        D["sac_moe.py"] -->|uses| E["MoE Network"]
    end

    subgraph "ManiSkillCore"
        F["ManiSkillVectorEnv"] -->|wraps| G["BaseEnv"]
        G -->|provides| H["Batched Tensors"]
    end

    subgraph "DataLogging"
        I["W&B Logger"]
        J["RecordEpisode Wrapper"]
        K["HDF5 Trajectories"]
    end

    A -->|steps| F
    D -->|steps| F
    F -->|feeds| B
    F -->|monitored by| J
    J -->|saves to| K
    A -->|logs to| I
```
Sources: [examples/baselines/ppo/README.md:3-7](), [examples/baselines/experimental/sac_moe/README.md:3-7]()

---

## 7.2. Imitation Learning Baselines (BC, Diffusion Policy, ACT)

Imitation learning algorithms leverage expert demonstrations (collected via motion planners or teleoperation) to train policies via Behavior Cloning, conditional generation, or transformer-based action chunking [docs/source/user_guide/reinforcement_learning/baselines.md:11-11](). These baselines process HDF5 trajectory datasets, build standard evaluation environments using `make_env`, and evaluate generalization against unseen initial conditions.

For details on architectures, HDF5 dataset loaders, and evaluation procedures, see [Imitation Learning Baselines (BC, Diffusion Policy, ACT)](#7.2).

---

## 7.3. StableBaselines3 Integration

To integrate with the broader reinforcement learning ecosystem, ManiSkill provides the `ManiSkillSB3VecEnv` wrapper [docs/source/user_guide/reinforcement_learning/setup.md:48-51](). This adapter exposes ManiSkill's GPU-parallelized simulation environments through the standard `stable_baselines3.common.vec_env.VecEnv` interface, allowing users to train standard SB3 algorithms directly on GPU-accelerated tasks.

For code examples, wrapper usage, and custom training scripts, see [StableBaselines3 Integration](#7.3).

---

## Vision-Language-Action (VLA) Models

ManiSkill supports evaluation and pretraining for foundation-level Vision-Language-Action models such as **Octo**, **RDT-1B**, and **RT-x** series models [docs/source/user_guide/vision_language_action_models/index.md:3-7](). RDT-1B utilizes ManiSkill trajectories for pretraining and simulation benchmarking, while Octo and RT-series models use real-to-sim environments [docs/source/user_guide/vision_language_action_models/index.md:9-10]().

Sources: [docs/source/user_guide/vision_language_action_models/index.md:1-10]()

---

## Standard Benchmarks and Evaluation

ManiSkill establishes standardized benchmark suites ranging from small evaluation sets (8 tasks) for rapid prototyping to large sets (50 tasks) covering tabletop, locomotion, and mobile manipulation [docs/source/user_guide/reinforcement_learning/baselines.md:19-29](). 

### Evaluation Pipeline
```mermaid
graph LR
    subgraph "PolicyEvaluation"
        L["gym.make"] -->|instantiates| M["ManiSkillVectorEnv"]
        M -->|executes| N["Policy Inference"]
        N -->|records| O["Metric Recording"]
    end

    subgraph "VisualVerification"
        P["replay_trajectory.py"] -->|loads| Q["rt-fast Renderer"]
        Q -->|generates| R["MP4 Video"]
    end

    O -->|optional| P
```
Sources: [examples/baselines/ppo/README.md:80-89](), [docs/source/user_guide/reinforcement_learning/setup.md:67-85]()

### Quickstart Baseline Commands

To train a state-based PPO baseline on `PushCube-v1` [examples/baselines/ppo/README.md:20-24]():
```bash
python ppo.py --env_id="PushCube-v1" \
  --num_envs=2048 --update_epochs=8 --num_minibatches=32 \
  --total_timesteps=2_000_000 --eval_freq=10 --num-steps=20
```

To replay evaluation trajectories and render high-quality MP4 videos [examples/baselines/ppo/README.md:84-87]():
```bash
python -m mani_skill.trajectory.replay_trajectory \
  --traj-path=path/to/trajectory.h5 --use-env-states --shader="rt-fast" \
  --save-video --allow-failure -o "none"
```
Sources: [examples/baselines/ppo/README.md:20-89]()

---


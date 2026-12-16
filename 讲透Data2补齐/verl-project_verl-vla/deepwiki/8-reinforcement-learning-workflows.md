<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-vla · page 8 Reinforcement Learning Workflows · fetched 2026-11-22 -->

# Reinforcement Learning Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/_static/images/pi05-libero-spatial-task2-fpo-eval.png](docs/_static/images/pi05-libero-spatial-task2-fpo-eval.png)
- [docs/_static/images/pi05-libero-spatial-task2-fpo-training.png](docs/_static/images/pi05-libero-spatial-task2-fpo-training.png)
- [docs/reinforcement-learning/fpo/index.md](docs/reinforcement-learning/fpo/index.md)
- [docs/reinforcement-learning/fpo/pi05/index.md](docs/reinforcement-learning/fpo/pi05/index.md)
- [docs/reinforcement-learning/fpo/pi05/libero-spatial.md](docs/reinforcement-learning/fpo/pi05/libero-spatial.md)
- [docs/reinforcement-learning/index.md](docs/reinforcement-learning/index.md)
- [examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/fpo.yaml](examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/fpo.yaml)
- [examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/run_train.sh](examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/run_train.sh)

</details>



This page provides a high-level overview of the Reinforcement Learning (RL) post-training workflows supported by `verl-vla`. The framework facilitates improving pre-trained Vision-Language-Action (VLA) models through online interaction and reward-guided optimization.

The RL subsystem is built upon the `RobRaySACTrainer` [src/verl_vla/trainer/sac/sac_trainer.py:42-50]() and `FPORayTrainer` [src/verl_vla/trainer/fpo/fpo_trainer.py:38-45](), coordinated by the `TrainCluster` abstraction to allow for distributed rollout and training across multiple GPUs and nodes [README.md:32-35]().

### RL Subsystems Overview

The RL workflows in `verl-vla` bridge the gap between high-level policy definitions and low-level distributed execution.

#### Natural Language to Code Entity Space: RL Infrastructure
The following diagram maps RL concepts to their specific implementations in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["RL Trainer"]
        B["Experience Storage"]
        C["Optimization Target"]
        D["Algorithm Logic"]
    end

    subgraph "Code Entity Space"
        A1["RobRaySACTrainer"]
        A2["FPORayTrainer"]
        B1["EpisodeBuffer"]
        B2["SACReplayPool"]
        C1["SACTrainingWorker"]
        D1["dsrl.yaml"]
        D2["fpo.yaml"]
    end

    A --- A1
    A --- A2
    B --- B1
    B --- B2
    C --- C1
    D --- D1
    D --- D2

    A1 -->|manages| C1
    A2 -->|uses| B1
    C1 -->|updates| B1
    B1 -->|persists to| B2
```
**Sources:** [src/verl_vla/trainer/sac/sac_trainer.py:42-100](), [src/verl_vla/trainer/fpo/fpo_trainer.py:38-60](), [src/verl_vla/trainer/sac/episode_buffer.py:1-20](), [src/verl_vla/trainer/sac/sac_training_worker.py:1-50]()

---

### DSRL: Decoupled Steering Reinforcement Learning
DSRL is a method for efficient RL fine-tuning of large VLA models. Instead of updating the massive base policy, DSRL freezes the base VLA (e.g., PI0.5 or GR00T) and trains a compact **Steering Actor** that modifies the initial noise $x_0$ of the flow-matching process [docs/reinforcement-learning/dsrl/index.md:3-6]().

*   **Key Components:**
    *   **Steering Actor:** Small MLP, CNN, or Transformer that outputs noise adjustments [src/verl_vla/workflows/config/model/adapter/dsrl/actor/cnn.yaml:15-30]().
    *   **Flow-SDE:** The mechanism that integrates steering noise into the VLA's action generation [src/verl_vla/workflows/config/model/adapter/pi0.yaml:88-101]().
*   **Configurations:** Managed via `dsrl.yaml` files which define the noise scale, critic architecture, and warmup schedules [examples/rl/dsrl/gr00t/arena_libero_spatial_online_from_sft_10000/dsrl.yaml]().

For detailed runnable examples and tuning guides, see **[DSRL RL Examples](#8.1)**.

---

### TD3+BC and SAC
For models that support direct weight updates or utilize Gaussian action heads (like the Gaussian Actor or ACT), `verl-vla` provides standard Off-Policy RL workflows.

*   **TD3+BC:** Combines the Twin Delayed DDPG algorithm with a Behavior Cloning (BC) regularization term to keep the RL policy close to the demonstration data distribution [docs/reinforcement-learning/td3-bc/index.md:3-5]().
*   **SAC (Soft Actor-Critic):** Utilized for stochastic policies to maximize both reward and entropy, preventing premature convergence [docs/reinforcement-learning/td3-bc/index.md:3-5]().
*   **Replay Infrastructure:** Uses `EpisodeBuffer` to handle raw rollout steps and `SACReplayPool` for task-aware sampling [examples/rl/dsrl/gr00t/README.md:165-172]().

For configuration details and LIBERO/Arena results, see **[TD3+BC and SAC RL Examples](#8.2)**.

---

### RECAP: Iterative Post-Training
RECAP is an iterative workflow that alternates between policy rollout and advantage-conditioned fine-tuning. Unlike SAC, which uses a continuous training loop, RECAP follows a multi-stage execution pattern [docs/reinforcement-learning/recap/index.md:3-6]().

#### Natural Language to Code Entity Space: RECAP Workflow
```mermaid
graph LR
    subgraph "RECAP Stages"
        S1["Eval/Rollout"]
        S2["Return Estimation"]
        S3["Value Training"]
        S4["Policy Tuning"]
    end

    subgraph "Code Entities"
        E1["vvla-eval"]
        E2["compute_returns.py"]
        E3["ReCapValueCriticTrainableModel"]
        E4["RobRaySFTTrainer"]
    end

    S1 --- E1
    S2 --- E2
    S3 --- E3
    S4 --- E4
```
**Sources:** [docs/reinforcement-learning/recap/index.md:3-6](), [src/verl_vla/trainer/recap/value_critic.py]()

RECAP utilizes **Advantage-Conditioned Prompting (ACP)** to steer the policy toward high-reward behaviors during the SFT phase.

For multi-iteration setup and stage resumption guides, see **[RECAP RL Examples](#8.3)**.

---

### FPO: Flow-Matching Policy Optimization
FPO applies a PPO-style clipped objective directly to flow-matching policies like PI0.5 [docs/reinforcement-learning/fpo/index.md:3-7](). It avoids the need for exact action likelihoods by using conditional flow-matching (CFM) loss ratios.

*   **Monte Carlo Sampling:** Evaluates CFM losses across multiple sampled flow times and noise tensors (controlled by `n_action_samples`) [examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/fpo.yaml:47]().
*   **Value Head:** Uses a separate MLP value head trained with Semi-Markov GAE to handle the temporal structure of action chunks [docs/reinforcement-learning/fpo/pi05/libero-spatial.md:90-93]().
*   **Efficiency:** Employs KV-cache prefix reuse to avoid redundant computation for image/language tokens during the multi-sample CFM evaluation [docs/reinforcement-learning/fpo/pi05/libero-spatial.md:120-123]().

For configuration details and results on LIBERO Spatial Task 2, see **[FPO RL Examples](#8.4)**.

---

### Summary of RL Configurations

| Algorithm | Model Support | Typical Environment | Primary Config |
| :--- | :--- | :--- | :--- |
| **DSRL** | PI0.5, GR00T | LIBERO, Arena | `dsrl.yaml` |
| **TD3+BC** | Gaussian Actor, PI0.5 | LIBERO | `td3_bc.yaml` |
| **SAC** | ACT, GR00T | Arena | `act_sac.yaml` |
| **RECAP** | GR00T, PI0.5 | Arena, LIBERO | `arena_gr1.yaml` |
| **FPO** | PI0.5 | LIBERO | `fpo.yaml` |

**Sources:** [examples/rl/dsrl/gr00t/run_train.sh:51-53](), [examples/rl/td3_bc/gaussian_actor/libero_spatial_task0_online_from_hf_step100/run_train.sh:20](), [examples/rl/recap/gr00t/arena_gr1_from_checkpoint_10000/run_train.sh:48-50](), [examples/rl/fpo/pi05/libero_spatial_task2_online_from_sft_step100/fpo.yaml:6-8]()

---


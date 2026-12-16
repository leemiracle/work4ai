<!-- source: DeepWiki mcp.deepwiki.com · repo Khrylx/PyTorch-RL · page 3 Generative Adversarial Imitation Learning (GAIL) · fetched 2026-12-07 -->

# Generative Adversarial Imitation Learning (GAIL)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/expert_traj/Hopper-v2_expert_traj.p](assets/expert_traj/Hopper-v2_expert_traj.p)
- [assets/learned_models/Hopper-v2_ppo.p](assets/learned_models/Hopper-v2_ppo.p)
- [gail/gail_gym.py](gail/gail_gym.py)
- [gail/save_expert_traj.py](gail/save_expert_traj.py)

</details>



## Purpose and Scope

This page describes GAIL as implemented in the `gail/` directory of this repository. It covers the end-to-end pipeline: collecting expert demonstrations, training the discriminator, and running policy optimization against the discriminator reward. The GAIL implementation reuses the PPO policy update core (see [PPO](#2.2)) and the agent/sample collection infrastructure (see [Agent and Sample Collection](#4.1)).

For details on the discriminator network architecture, see [Discriminator Network](#5.3). For the PPO update step used inside the GAIL loop, see [PPO Step](#4.3).

---

## Conceptual Overview

GAIL trains a policy to imitate expert behavior without access to a reward signal from the environment. Instead, it trains a **discriminator** to distinguish between state-action pairs from the expert and from the learned policy, and uses the discriminator's output as a surrogate reward.

The pipeline has two distinct phases:

**Phase 1 — Expert Trajectory Collection**
Run a pre-trained policy deterministically to record state-action pairs.

**Phase 2 — Imitation Learning**
Train a discriminator alongside a PPO policy. The discriminator's output replaces the environment reward.

**Training Loop (GAIL)**

```mermaid
flowchart TD
    A["Agent collects trajectories\n(using expert_reward)"] --> B["update_params()"]
    B --> C["estimate_advantages()"]
    B --> D["Update Discriminator\n(BCELoss, 1 iteration)"]
    B --> E["PPO mini-batch update\n(10 epochs, batch=64)"]
    D --> F["discrim_net outputs"]
    F --> G["expert_reward = -log(D(s,a))"]
    G --> A
```

Sources: [gail/gail_gym.py:109-148]()

---

## Phase 1: Saving Expert Trajectories

**Script:** `gail/save_expert_traj.py`

### What it does

1. Loads a pre-trained `policy_net`, its associated `value_net` (unused), and the `running_state` (`ZFilter`) from a pickle file at `--model-path`.
2. Sets `running_state.fix = True` to freeze the normalizer statistics — no updates to the running mean/variance occur during collection.
3. Runs the policy **deterministically** by taking the mean action (`policy_net(state_var)[0][0]`) rather than sampling.
4. Appends concatenated `[state, action]` vectors to `expert_traj` at every timestep.
5. Stops when the total step count reaches `--max-expert-state-num`.
6. Saves `(expert_traj, running_state)` as a `.p` pickle file to `assets/expert_traj/`.

### Key implementation details

| Detail | Code reference |
|---|---|
| Load pre-trained model | [gail/save_expert_traj.py:33]() |
| Freeze `ZFilter` | [gail/save_expert_traj.py:34]() |
| Mean (deterministic) action | [gail/save_expert_traj.py:51]() |
| Append `[state, action]` | [gail/save_expert_traj.py:60]() |
| Serialize output | [gail/save_expert_traj.py:77]() |

### Command-line arguments

| Argument | Default | Description |
|---|---|---|
| `--env-name` | `Hopper-v2` | Gym environment name |
| `--model-path` | *(required)* | Path to the pre-trained policy pickle |
| `--render` | `False` | Render environment during collection |
| `--seed` | `1` | Random seed |
| `--max-expert-state-num` | `50000` | Max total steps to collect |

### Output format

The output file is a tuple `(expert_traj, running_state)` where:
- `expert_traj` is a NumPy array of shape `(N, state_dim + action_dim)` — each row is a concatenated state-action pair.
- `running_state` is the frozen `ZFilter` instance that was used during collection. It is reloaded in Phase 2 to ensure consistent state normalization.

Sources: [gail/save_expert_traj.py:1-77]()

---

## Phase 2: GAIL Training

**Script:** `gail/gail_gym.py`

### Initialization

The script initializes three networks and three Adam optimizers:

```mermaid
flowchart LR
    subgraph "Networks"
        PN["policy_net\n(Policy or DiscretePolicy)"]
        VN["value_net\n(Value)"]
        DN["discrim_net\n(Discriminator)"]
    end
    subgraph "Optimizers"
        OP["optimizer_policy\n(Adam, lr=3e-4)"]
        OV["optimizer_value\n(Adam, lr=3e-4)"]
        OD["optimizer_discrim\n(Adam, lr=3e-4)"]
    end
    PN --- OP
    VN --- OV
    DN --- OD
```

The discriminator input dimension is `state_dim + action_dim` [gail/gail_gym.py:81]().

The expert trajectory and its associated `ZFilter` are loaded from the pickle file, and `running_state.fix = True` is set immediately to keep the normalizer frozen throughout training [gail/gail_gym.py:94-95]().

Sources: [gail/gail_gym.py:75-95]()

---

### The Discriminator Reward

The `expert_reward` function computes the surrogate reward used in place of the environment reward:

```
expert_reward(state, action) = -log( D(state ⊕ action) )
```

where `D` is `discrim_net` and `⊕` denotes horizontal concatenation.

[gail/gail_gym.py:98-101]()

This reward is highest when the discriminator classifies the state-action pair as expert-like (output close to 0 under the labeling convention used here — see discriminator update below for label assignments).

The `expert_reward` function is passed to the `Agent` as `custom_reward` [gail/gail_gym.py:105-106](). When set, the `Agent` calls this function instead of recording the environment reward. For full details on how `Agent` handles `custom_reward`, see [Agent and Sample Collection](#4.1).

Sources: [gail/gail_gym.py:98-106]()

---

### GPU / CPU Transfer Pattern

The discriminator must be on CPU during sample collection because the `Agent` workers run on CPU. Before and after each call to `agent.collect_samples()`, the discriminator is explicitly moved:

- `discrim_net.to(torch.device('cpu'))` before collection
- `discrim_net.to(device)` before parameter updates

This pattern applies to both the training collection pass and the evaluation pass [gail/gail_gym.py:154-164]().

Sources: [gail/gail_gym.py:151-165]()

---

### Parameter Update: `update_params()`

Each iteration calls `update_params(batch, i_iter)`, which performs three sequential steps:

**Step 1 — Advantage Estimation**

States, actions, rewards (discriminator rewards), and masks are extracted from the batch. Value estimates and fixed log-probabilities are computed under `torch.no_grad()`. `estimate_advantages()` is called to compute GAE advantages and returns.

[gail/gail_gym.py:110-119]()

**Step 2 — Discriminator Update (1 iteration)**

Labels follow the convention that **agent** samples are labeled `1` and **expert** samples are labeled `0`. The loss is:

```
L_discrim = BCE(D(s_agent, a_agent), 1) + BCE(D(s_expert, a_expert), 0)
```

This trains `D` to output `1` for agent behavior and `0` for expert behavior, making `-log(D(s,a))` a high reward when the agent fools the discriminator into outputting near `0`.

[gail/gail_gym.py:122-130]()

**Step 3 — PPO Policy Update (10 epochs, mini-batches of 64)**

Data is shuffled and split into mini-batches. `ppo_step()` is called on each mini-batch with `clip_epsilon` and `l2_reg` from the command-line arguments.

[gail/gail_gym.py:132-148]()

---

### Full Iteration Flow

```mermaid
sequenceDiagram
    participant ML as "main_loop()"
    participant AG as "agent (Agent)"
    participant DN as "discrim_net"
    participant UP as "update_params()"
    participant PPO as "ppo_step()"

    ML->>DN: "to(cpu)"
    ML->>AG: "collect_samples(min_batch_size)"
    AG-->>ML: "batch, log"
    ML->>DN: "to(device)"
    ML->>UP: "update_params(batch)"
    UP->>DN: "discriminator update (BCELoss)"
    UP->>PPO: "ppo_step() x optim_epochs x mini-batches"
    ML->>DN: "to(cpu)"
    ML->>AG: "collect_samples(eval_batch_size, mean_action=True)"
    AG-->>ML: "_, log_eval"
    ML->>DN: "to(device)"
    ML->>ML: "log and save"
```

Sources: [gail/gail_gym.py:151-177]()

---

### Command-line Arguments

| Argument | Default | Description |
|---|---|---|
| `--env-name` | `Hopper-v2` | Gym environment name |
| `--expert-traj-path` | *(required)* | Path to the expert trajectory pickle |
| `--render` | `False` | Render during sample collection |
| `--log-std` | `0.0` | Initial log std for continuous policy |
| `--gamma` | `0.99` | Discount factor for GAE |
| `--tau` | `0.95` | GAE parameter |
| `--l2-reg` | `1e-3` | L2 regularization weight for value net |
| `--learning-rate` | `3e-4` | Adam learning rate for all three networks |
| `--clip-epsilon` | `0.2` | PPO surrogate objective clip range |
| `--num-threads` | `4` | Number of agent worker threads |
| `--seed` | `1` | Random seed |
| `--min-batch-size` | `2048` | Steps per training collection pass |
| `--eval-batch-size` | `2048` | Steps per evaluation pass |
| `--max-iter-num` | `500` | Total number of training iterations |
| `--log-interval` | `1` | Iterations between log prints |
| `--save-model-interval` | `0` | Iterations between model saves (0 = off) |
| `--gpu-index` | `0` | CUDA device index |

Sources: [gail/gail_gym.py:20-54]()

---

### Model Saving

When `--save-model-interval > 0`, the tuple `(policy_net, value_net, discrim_net)` is pickled to `assets/learned_models/{env_name}_gail.p` [gail/gail_gym.py:171-174](). All three networks are moved to CPU before serialization and restored to `device` afterwards.

---

## Running GAIL End-to-End

```bash
# Step 1: Save expert trajectories from a pre-trained PPO model
python gail/save_expert_traj.py --model-path assets/learned_models/Hopper-v2_ppo.p

# Step 2: Run GAIL imitation learning
python gail/gail_gym.py --env-name Hopper-v2 \
    --expert-traj-path assets/expert_traj/Hopper-v2_expert_traj.p
```

Sources: [README.md:32-35]()

---

## Relationship Between Components

```mermaid
flowchart TD
    subgraph "Phase 1: save_expert_traj.py"
        PM["assets/learned_models/*.p\n(policy_net, value_net, running_state)"]
        SET["save_expert_traj.py\nmean action rollout"]
        ET["assets/expert_traj/*_expert_traj.p\n(expert_traj ndarray, running_state)"]
        PM --> SET --> ET
    end

    subgraph "Phase 2: gail_gym.py"
        ET2["assets/expert_traj/*_expert_traj.p"]
        GG["gail_gym.py"]
        AG2["Agent\ncollect_samples()"]
        ER["expert_reward()\n= -log(D(s,a))"]
        DN2["discrim_net\n(Discriminator)"]
        PPO2["ppo_step()\npolicy_net + value_net"]
        ET2 --> GG
        GG --> AG2
        AG2 -->|"custom_reward"| ER
        ER --> DN2
        DN2 -->|"BCELoss update"| DN2
        GG --> PPO2
    end

    ET --> ET2
```

Sources: [gail/save_expert_traj.py:33-77](), [gail/gail_gym.py:94-106]()

---


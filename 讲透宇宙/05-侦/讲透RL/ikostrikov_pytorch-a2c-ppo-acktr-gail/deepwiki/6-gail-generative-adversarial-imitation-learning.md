<!-- source: DeepWiki mcp.deepwiki.com · repo ikostrikov/pytorch-a2c-ppo-acktr-gail · page 6 GAIL - Generative Adversarial Imitation Learning · fetched 2026-12-07 -->

# GAIL - Generative Adversarial Imitation Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [a2c_ppo_acktr/algo/gail.py](a2c_ppo_acktr/algo/gail.py)
- [gail_experts/README.md](gail_experts/README.md)
- [gail_experts/convert_to_pytorch.py](gail_experts/convert_to_pytorch.py)
- [main.py](main.py)

</details>



## Purpose and Overview

This document describes the implementation of Generative Adversarial Imitation Learning (GAIL) within the PyTorch A2C/PPO/ACKTR/GAIL framework. GAIL is an imitation learning approach that enables agents to learn behaviors from expert demonstrations without requiring an explicit reward function. Instead, GAIL uses a discriminator network to distinguish between expert and agent behaviors, generating an implicit reward signal.

This implementation allows GAIL to be combined with any of the reinforcement learning algorithms in the framework (A2C, PPO, ACKTR). For information about these reinforcement learning algorithms, see [Reinforcement Learning Algorithms](#5).

## GAIL Architecture Overview

GAIL consists of two main components: a discriminator network that tries to distinguish between expert and agent behavior, and a mechanism to use expert demonstrations as training data.

```mermaid
graph TD
    subgraph "GAIL System"
        D["Discriminator"]
        ED["ExpertDataset"]
        R["Reward Generation"]
        
        ED -->|"expert state-action pairs"| D
        Agent -->|"policy state-action pairs"| D
        D -->|"discrimination score"| R
        R -->|"shaped rewards"| Agent
    end
    
    subgraph "RL Components"
        Agent["RL Agent (A2C/PPO/ACKTR)"]
        Env["Environment"]
        
        Agent -->|"actions"| Env
        Env -->|"observations"| Agent
    end
    
    style D stroke-width:2px
    style ED stroke-width:2px
```

Sources: [a2c_ppo_acktr/algo/gail.py](), [main.py:74-155]()

## GAIL Components

### Discriminator

The `Discriminator` class is the core component of GAIL, responsible for distinguishing between expert demonstrations and agent behavior.

```mermaid
classDiagram
    class Discriminator {
        +trunk: nn.Sequential
        +optimizer: torch.optim.Adam
        +returns: tensor
        +ret_rms: RunningMeanStd
        +__init__(input_dim, hidden_dim, device)
        +compute_grad_pen(expert_state, expert_action, policy_state, policy_action, lambda_)
        +update(expert_loader, rollouts, obsfilt)
        +predict_reward(state, action, gamma, masks, update_rms)
    }
```

#### Discriminator Architecture

The discriminator uses a simple MLP architecture with tanh activations:

```mermaid
graph LR
    Input["Input Layer\n(state+action dim)"] --> H1["Hidden Layer 1\n(hidden_dim)"]
    H1 --> Tanh1["Tanh"]
    Tanh1 --> H2["Hidden Layer 2\n(hidden_dim)"]
    H2 --> Tanh2["Tanh"]
    Tanh2 --> Output["Output Layer\n(1)"]
```

Sources: [a2c_ppo_acktr/algo/gail.py:11-27]()

#### Reward Calculation

The discriminator generates rewards by interpreting its output as a probability that the behavior came from an expert:

1. The discriminator outputs a score (logit)
2. A sigmoid function converts this to a probability
3. The log ratio between this probability and its complement becomes the reward
4. The reward is normalized using a running mean and standard deviation

The reward calculation is implemented in the `predict_reward` method:

```mermaid
graph TD
    S["State + Action"] --> D["Discriminator"]
    D --> L["Logit"]
    L --> SIG["Sigmoid"]
    SIG --> |"s"| LR["Log Ratio\nlog(s) - log(1-s)"]
    LR --> |"raw reward"| N["Normalize"]
    N --> |"final reward"| Agent["Agent Training"]
```

Sources: [a2c_ppo_acktr/algo/gail.py:97-110]()

### Expert Dataset

The `ExpertDataset` class handles loading and processing expert demonstrations:

```mermaid
classDiagram
    class ExpertDataset {
        +trajectories: dict
        +length: int
        +get_idx: list
        +__init__(file_name, num_trajectories, subsample_frequency)
        +__len__()
        +__getitem__(i)
    }
```

Expert demonstrations are stored as:
- A collection of trajectories (sequences of state-action pairs)
- Each trajectory is a valid demonstration of the desired behavior
- Trajectories are subsampled to provide more diverse training data

Sources: [a2c_ppo_acktr/algo/gail.py:113-166]()

## GAIL Training Process

The GAIL training process is integrated into the main training loop and consists of these key steps:

```mermaid
sequenceDiagram
    participant M as "Main Loop"
    participant A as "Agent (A2C/PPO/ACKTR)"
    participant D as "Discriminator"
    participant E as "Environment"
    participant ED as "Expert Dataset"
    
    M->>ED: Load expert demonstrations
    M->>D: Initialize discriminator
    
    loop For each update
        loop Collect experiences
            M->>A: Get action
            A-->>M: action
            M->>E: Step environment
            E-->>M: next_obs, rewards
            M->>M: Store in rollouts
        end
        
        loop GAIL training (gail_epoch iterations)
            M->>ED: Get batch of expert data
            M->>D: Update discriminator (expert data + rollouts)
        end
        
        loop For each step in rollouts
            M->>D: predict_reward(state, action)
            D-->>M: GAIL rewards
            M->>M: Replace environment rewards with GAIL rewards
        end
        
        M->>M: Compute returns using GAIL rewards
        M->>A: Update agent using GAIL rewards
    end
```

Sources: [main.py:74-155]()

### Discriminator Training

The discriminator is trained to classify state-action pairs as either coming from expert demonstrations or the current policy:

1. Expert demonstrations are classified with a target of 1 (expert behavior)
2. Current policy samples are classified with a target of 0 (agent behavior)
3. A gradient penalty is added for stability (WGAN-GP style)
4. The discriminator is updated more frequently in early training (warm-up period)

Sources: [a2c_ppo_acktr/algo/gail.py:57-95](), [main.py:145-150]()

## Expert Data Preparation

Before using GAIL, expert data must be converted to the appropriate format:

```mermaid
graph TD
    H5["Expert Data\n(.h5 format)"] -->|"convert_to_pytorch.py"| PT["PyTorch Format\n(.pt file)"]
    PT --> |"ExpertDataset class"| Training["GAIL Training"]
```

The framework includes a conversion script to transform demonstrations from H5 format to PyTorch format, which stores:
- States
- Actions
- Rewards
- Trajectory lengths

Sources: [gail_experts/convert_to_pytorch.py](), [gail_experts/README.md]()

## Using GAIL in Training

To enable GAIL training, you need to:

1. Prepare expert demonstrations in the correct format
2. Add the `--gail` flag to the training command
3. Optionally configure GAIL-specific parameters

The main GAIL parameters include:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--gail` | Enable GAIL | False |
| `--gail-experts-dir` | Directory containing expert trajectories | `./gail_experts` |
| `--gail-batch-size` | Batch size for discriminator training | 128 |
| `--gail-epoch` | Number of discriminator updates per agent update | 5 |

Example command to run GAIL training with PPO:

```bash
python main.py --env-name "HalfCheetah-v2" --algo ppo --use-gae --num-steps 2048 --lr 3e-4 --gail
```

Sources: [main.py:74-90](), [gail_experts/README.md]()

## GAIL Implementation Details

### Integration with Main Training Loop

GAIL is integrated into the main training loop in `main.py`:

1. The discriminator and expert dataset are initialized if `args.gail` is True
2. During training, the discriminator is updated using expert data and the agent's rollouts
3. The environment rewards are replaced with rewards predicted by the discriminator
4. These GAIL rewards are used to compute returns and update the agent

This integration allows GAIL to be used with any of the reinforcement learning algorithms implemented in the framework.

```mermaid
graph TD
    subgraph "main.py"
        Init["Initialize GAIL\nDiscriminator and ExpertDataset"]
        Train["Training Loop"]
        DiscUpdate["Update Discriminator"]
        RewCalc["Calculate GAIL Rewards"]
        AgentUpdate["Update Agent"]
        
        Init --> Train
        Train --> DiscUpdate
        DiscUpdate --> RewCalc
        RewCalc --> AgentUpdate
        AgentUpdate --> Train
    end
```

Sources: [main.py:74-155]()

### Discriminator Implementation

The discriminator uses a gradient penalty similar to WGAN-GP for more stable training. The `compute_grad_pen` method implements this penalty by:

1. Creating interpolated samples between expert and agent data
2. Computing gradients of the discriminator output with respect to the inputs
3. Penalizing gradients with norm different from 1

This technique helps prevent mode collapse and training instability common in adversarial training.

Sources: [a2c_ppo_acktr/algo/gail.py:29-55]()

### Expert Dataset Handling

The expert dataset is implemented as a PyTorch `Dataset`, making it compatible with PyTorch's data loading utilities. Key features include:

1. Loading only a subset of trajectories to reduce memory usage
2. Subsampling trajectories at a specified frequency for better diversity
3. Random starting points within trajectories for more varied training data

The dataset provides pairs of states and actions from expert demonstrations, which are fed to the discriminator during training.

Sources: [a2c_ppo_acktr/algo/gail.py:113-166]()

## Conclusion

The GAIL implementation in this framework provides a flexible approach to imitation learning that can be combined with any of the implemented reinforcement learning algorithms. By leveraging a GAN-like structure, it enables learning from demonstrations without requiring an explicit reward function, making it useful for tasks where reward design is challenging.

---


<!-- source: DeepWiki mcp.deepwiki.com · repo yihaosun1124/OfflineRL-Kit · extra page Implicit Q-Learning (IQL) · fetched 2026-11-13 -->

# Implicit Q-Learning (IQL)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [offlinerlkit/policy/__init__.py](offlinerlkit/policy/__init__.py)
- [offlinerlkit/policy/model_based/combo.py](offlinerlkit/policy/model_based/combo.py)
- [offlinerlkit/policy/model_free/bc.py](offlinerlkit/policy/model_free/bc.py)
- [run_example/run_iql.py](run_example/run_iql.py)

</details>



## Purpose and Scope

This document covers the Implicit Q-Learning (IQL) algorithm implementation in OfflineRL-Kit, a model-free offline reinforcement learning method that learns policies without explicit policy improvement steps. IQL is designed to avoid distributional shift issues common in offline RL by using implicit policy extraction through advantage-weighted behavioral cloning.

For information about other model-free algorithms, see [Other Model-Free Algorithms](#4.1.4). For model-based approaches, see [Model-Based Policies](#4.2).

## Algorithm Overview

IQL addresses offline RL challenges by separating policy extraction from Q-function learning. Instead of using explicit policy improvement that can lead to out-of-distribution actions, IQL learns a value function and extracts the policy implicitly through advantage-weighted regression.

### Key Characteristics

| Characteristic | Description |
|---|---|
| **Policy Type** | Model-free, off-policy |
| **Network Architecture** | Four networks: Actor, Q-critic (×2), V-critic |
| **Key Innovation** | Implicit policy extraction via expectile regression |
| **Primary Use Case** | Offline RL with distributional shift mitigation |
| **Stability** | High - avoids explicit policy improvement |

## Implementation Architecture

### Network Components

IQL requires four distinct neural networks, each serving a specific purpose in the algorithm:

```mermaid
graph TB
    subgraph "IQL Network Architecture"
        OBS[("observations")]
        ACT[("actions")]
        
        subgraph "Actor Network"
            ACTOR["ActorProb(actor_backbone, DiagGaussian)"]
        end
        
        subgraph "Critic Networks"
            Q1["Critic(critic_q1_backbone)"]
            Q2["Critic(critic_q2_backbone)"]
            V["Critic(critic_v_backbone)"]
        end
        
        subgraph "Outputs"
            POLICY_ACT["Policy Actions"]
            Q1_VAL["Q1 Values"]
            Q2_VAL["Q2 Values"]
            V_VAL["V Values"]
        end
    end
    
    OBS --> ACTOR
    OBS --> V
    OBS --> Q1
    OBS --> Q2
    ACT --> Q1
    ACT --> Q2
    
    ACTOR --> POLICY_ACT
    Q1 --> Q1_VAL
    Q2 --> Q2_VAL
    V --> V_VAL
    
    subgraph "Key Parameters"
        EXPECTILE["expectile: 0.7"]
        TEMP["temperature: 3.0"]
        TAU["tau: 0.005"]
        GAMMA["gamma: 0.99"]
    end
```

**Sources:** [run_example/run_iql.py:106-120](), [run_example/run_iql.py:139-153]()

### Component Responsibilities

| Component | Input | Output | Purpose |
|---|---|---|---|
| `ActorProb` | observations | action distribution | Policy network for action selection |
| `Critic` (Q1/Q2) | observations + actions | Q-values | Twin Q-function approximation |
| `Critic` (V) | observations | state values | Value function for advantage estimation |

## Configuration and Hyperparameters

### Core IQL Parameters

The `IQLPolicy` constructor accepts several algorithm-specific parameters:

```mermaid
graph LR
    subgraph "IQL Configuration"
        subgraph "Network Parameters"
            ACTOR_NET["actor: ActorProb"]
            Q1_NET["critic_q1: Critic"]
            Q2_NET["critic_q2: Critic"]
            V_NET["critic_v: Critic"]
        end
        
        subgraph "Optimizers"
            ACTOR_OPT["actor_optim"]
            Q1_OPT["critic_q1_optim"]
            Q2_OPT["critic_q2_optim"]
            V_OPT["critic_v_optim"]
        end
        
        subgraph "Algorithm Parameters"
            EXPECT["expectile: float"]
            TEMP["temperature: float"]
            TAU_PARAM["tau: float"]
            GAMMA_PARAM["gamma: float"]
        end
        
        subgraph "Environment"
            ACTION_SPACE["action_space: gym.spaces.Space"]
        end
    end
    
    ACTOR_NET --> ACTOR_OPT
    Q1_NET --> Q1_OPT
    Q2_NET --> Q2_OPT
    V_NET --> V_OPT
```

**Sources:** [run_example/run_iql.py:139-153]()

### Recommended Hyperparameters

Based on the implementation comments and default values:

| Parameter | Recommended Value | Description |
|---|---|---|
| `expectile` | 0.7 | Expectile parameter for value function learning |
| `temperature` | 3.0 | Temperature for policy extraction |
| `tau` | 0.005 | Soft update coefficient for target networks |
| `gamma` | 0.99 | Discount factor |
| `actor_lr` | 3e-4 | Actor learning rate |
| `critic_q_lr` | 3e-4 | Q-critic learning rate |
| `critic_v_lr` | 3e-4 | V-critic learning rate |

**Sources:** [run_example/run_iql.py:21-22](), [run_example/run_iql.py:25-46]()

## Training Pipeline Integration

### Training Flow

IQL integrates with the standard OfflineRL-Kit training infrastructure through the `MFPolicyTrainer`:

```mermaid
graph TB
    subgraph "IQL Training Pipeline"
        subgraph "Data Preparation"
            DATASET["D4RL Dataset"]
            BUFFER["ReplayBuffer"]
            NORM["Reward Normalization"]
        end
        
        subgraph "Network Initialization"
            MLP_ACTOR["MLP(actor_backbone)"]
            MLP_Q1["MLP(critic_q1_backbone)"]
            MLP_Q2["MLP(critic_q2_backbone)"]
            MLP_V["MLP(critic_v_backbone)"]
            DIST["DiagGaussian"]
        end
        
        subgraph "Policy Construction"
            IQL_POLICY["IQLPolicy"]
        end
        
        subgraph "Training Orchestration"
            TRAINER["MFPolicyTrainer"]
            LOGGER["Logger"]
            SCHEDULER["LR Scheduler (optional)"]
        end
        
        subgraph "Environment"
            ENV["Gym Environment"]
        end
    end
    
    DATASET --> BUFFER
    DATASET --> NORM
    
    MLP_ACTOR --> IQL_POLICY
    MLP_Q1 --> IQL_POLICY
    MLP_Q2 --> IQL_POLICY
    MLP_V --> IQL_POLICY
    DIST --> IQL_POLICY
    
    IQL_POLICY --> TRAINER
    BUFFER --> TRAINER
    ENV --> TRAINER
    LOGGER --> TRAINER
    SCHEDULER --> TRAINER
```

**Sources:** [run_example/run_iql.py:85-192]()

### Data Processing

IQL includes specific data preprocessing steps for different environment types:

| Environment Type | Preprocessing | Implementation |
|---|---|---|
| AntMaze tasks | Reward shift by -1.0 | [run_example/run_iql.py:89-90]() |
| Locomotion tasks | Reward normalization | [run_example/run_iql.py:91-92]() |
| Other tasks | Standard loading | [run_example/run_iql.py:88]() |

### Network Initialization

The implementation uses orthogonal initialization for improved training stability:

```mermaid
graph LR
    subgraph "Network Initialization"
        NETWORKS["Actor + 3 Critics"]
        ORTHOGONAL["Orthogonal Weight Init"]
        ZERO_BIAS["Zero Bias Init"]
        
        NETWORKS --> ORTHOGONAL
        NETWORKS --> ZERO_BIAS
    end
```

**Sources:** [run_example/run_iql.py:122-126]()

## Usage Example

The basic usage pattern follows the standard OfflineRL-Kit structure:

1. **Environment and Dataset Setup**: Load environment and offline dataset
2. **Network Construction**: Create actor and critic backbones with `MLP`
3. **Policy Instantiation**: Create `IQLPolicy` with networks and hyperparameters  
4. **Training**: Use `MFPolicyTrainer` for training orchestration

The complete training script demonstrates this pattern in [run_example/run_iql.py:85-192]().

## Integration Points

IQL integrates with several framework components:

| Component | Integration Point | Purpose |
|---|---|---|
| `MFPolicyTrainer` | Training orchestration | Handles training loop and evaluation |
| `ReplayBuffer` | Data management | Stores and samples offline dataset |
| `Logger` | Experiment tracking | Records training progress and metrics |
| `ActorProb`/`Critic` | Neural networks | Provides policy and value function approximation |

**Sources:** [run_example/run_iql.py:11-17](), [offlinerlkit/policy/__init__.py:8]()

---


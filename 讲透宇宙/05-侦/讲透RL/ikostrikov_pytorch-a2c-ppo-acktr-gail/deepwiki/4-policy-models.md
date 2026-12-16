<!-- source: DeepWiki mcp.deepwiki.com · repo ikostrikov/pytorch-a2c-ppo-acktr-gail · page 4 Policy Models · fetched 2026-12-07 -->

# Policy Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [a2c_ppo_acktr/distributions.py](a2c_ppo_acktr/distributions.py)
- [a2c_ppo_acktr/model.py](a2c_ppo_acktr/model.py)

</details>



This document describes the policy model architecture used across all reinforcement learning algorithms in this codebase. The policy models implement actor-critic architectures that generate both actions (actor) and state value estimates (critic) based on environment observations. For information about the specific reinforcement learning algorithms that use these policies, see [Reinforcement Learning Algorithms](#5).

## Policy Architecture Overview

The policy architecture in this codebase follows an actor-critic design pattern with flexible network backends that adapt to different observation types. The main `Policy` class integrates a base neural network with action distribution modules to create a complete policy.

```mermaid
flowchart TD
    subgraph "Policy Architecture"
        Observation["Observation Input"] --> Policy["Policy Class"]
        Policy --> Base["Base Network\n(CNNBase or MLPBase)"]
        Base --> |"actor features"| Distribution["Action Distribution\n(Categorical/DiagGaussian/Bernoulli)"]
        Base --> |"critic output"| Value["Value Estimate"]
        Distribution --> Action["Action Output"]
        
        RNN["Recurrent State\n(optional)"] --> Base
        Masks["Episode Masks"] --> Base
    end
```

Sources: [a2c_ppo_acktr/model.py:15-79]()

## Policy Class

The main `Policy` class automatically selects the appropriate base network architecture based on the shape of observations and creates the appropriate action distribution based on the action space type.

```mermaid
classDiagram
    class Policy {
        +base: NNBase
        +dist: Distribution
        +is_recurrent
        +recurrent_hidden_state_size
        +act(inputs, rnn_hxs, masks, deterministic)
        +get_value(inputs, rnn_hxs, masks)
        +evaluate_actions(inputs, rnn_hxs, masks, action)
    }
    
    Policy --> NNBase : contains
    Policy --> Distribution : contains
    
    class NNBase {
        <<abstract>>
        #_hidden_size: int
        #_recurrent: bool
        +is_recurrent: bool
        +recurrent_hidden_state_size: int
        +output_size: int
        +forward(inputs, rnn_hxs, masks)
    }
    
    class CNNBase {
        +main: Sequential
        +critic_linear: Linear
        +forward(inputs, rnn_hxs, masks)
    }
    
    class MLPBase {
        +actor: Sequential
        +critic: Sequential
        +critic_linear: Linear
        +forward(inputs, rnn_hxs, masks)
    }
    
    NNBase <|-- CNNBase : extends
    NNBase <|-- MLPBase : extends
    
    class Distribution {
        <<interface>>
        +forward(x)
    }
    
    class Categorical {
        +linear: Linear
        +forward(x)
    }
    
    class DiagGaussian {
        +fc_mean: Linear
        +logstd: AddBias
        +forward(x)
    }
    
    class Bernoulli {
        +linear: Linear
        +forward(x)
    }
    
    Distribution <|.. Categorical : implements
    Distribution <|.. DiagGaussian : implements
    Distribution <|.. Bernoulli : implements
```

Sources: [a2c_ppo_acktr/model.py:15-79]()

The `Policy` class has three main methods:
1. `act()`: Used during rollout collection to select actions based on current observations
2. `get_value()`: Used to get state value estimates without generating actions
3. `evaluate_actions()`: Used during policy updates to evaluate previously taken actions

## Base Network Architectures

The codebase provides two main neural network architectures that serve as the backbone for the policy:

### NNBase

`NNBase` is the abstract base class that defines the common interface and recurrent functionality used by all network architectures.

Sources: [a2c_ppo_acktr/model.py:82-166]()

### CNNBase

`CNNBase` is used for image-based observations (shape length = 3) and implements a convolutional neural network:

```
Observations (N×C×H×W) → Conv2d → ReLU → Conv2d → ReLU → Conv2d → ReLU → Flatten → Linear → ReLU
```

The network outputs both a state value estimate (critic) and feature representation (actor features) used for action distribution.

Sources: [a2c_ppo_acktr/model.py:169-195]()

### MLPBase

`MLPBase` is used for vector-based observations (shape length = 1) and implements separate multilayer perceptrons for the actor and critic:

```mermaid
flowchart TD
    Input["Input (N×D)"] --> Actor["Actor MLP:\nLinear → Tanh → Linear → Tanh"]
    Input --> Critic["Critic MLP:\nLinear → Tanh → Linear → Tanh"]
    Critic --> Value["Linear → Value Estimate"]
    Actor --> Features["Actor Features"]
```

Sources: [a2c_ppo_acktr/model.py:198-229]()

## Action Distributions

The policy model supports three types of action distributions, each implemented as a PyTorch module that produces a corresponding probability distribution:

### Categorical Distribution

Used for discrete action spaces (`Discrete`). The module maps actor features to logits for a categorical distribution over discrete actions.

Sources: [a2c_ppo_acktr/distributions.py:59-73]()

### DiagGaussian Distribution

Used for continuous action spaces (`Box`). The module outputs the mean and log standard deviation for a multivariate Gaussian with diagonal covariance matrix.

Sources: [a2c_ppo_acktr/distributions.py:76-95]()

### Bernoulli Distribution

Used for binary action spaces (`MultiBinary`). The module maps actor features to logits for independent Bernoulli distributions.

Sources: [a2c_ppo_acktr/distributions.py:98-109]()

## Distribution Wrappers

The codebase extends PyTorch's standard probability distributions to provide a consistent interface:

```mermaid
flowchart TD
    subgraph "Distribution Hierarchy"
        F["Feature Vector"] --> D["Distribution Module\n(Categorical/DiagGaussian/Bernoulli)"]
        D --> PD["PyTorch Distribution\n(FixedCategorical/FixedNormal/FixedBernoulli)"]
        PD --> |"sample()"| A["Action"]
        PD --> |"log_probs()"| LP["Log Probabilities"]
        PD --> |"entropy()"| E["Entropy"]
        PD --> |"mode()"| M["Mode (Deterministic Action)"]
    end
```

Sources: [a2c_ppo_acktr/distributions.py:1-57]()

Each distribution wrapper standardizes:
- Action sampling and shape handling
- Log probability calculation
- Entropy computation
- Deterministic action selection (mode)

## Recurrent Policies

All base networks support recurrent policies through an optional GRU (Gated Recurrent Unit) layer. When enabled, the policy maintains a hidden state that is updated at each step.

The `_forward_gru()` method in `NNBase` handles both single-step and batched multi-step sequences, with special logic to correctly reset hidden states when episodes terminate.

Sources: [a2c_ppo_acktr/model.py:111-166]()

## Integration with RL Algorithms

The policy models are used by all the reinforcement learning algorithms in the codebase (A2C, PPO, ACKTR) through a common interface:

```mermaid
flowchart TD
    subgraph "Training Loop Integration"
        RL["RL Algorithm\n(A2C/PPO/ACKTR)"] --> |"evaluate_actions()"| P["Policy"]
        Env["Environment"] --> |"observations"| P
        P --> |"act()"| A["Actions"]
        A --> Env
        P --> |"get_value()"| V["Value Estimates"]
    end
```

This standardized interface allows the same policy model implementations to be reused across all the different algorithms.

Sources: [a2c_ppo_acktr/model.py:54-79]()

## Example Policy Instantiation

The policy is automatically configured based on the observation space and action space. For example:

- For Atari games: `CNNBase` + `Categorical` distribution
- For MuJoCo: `MLPBase` + `DiagGaussian` distribution

The selection happens in the `Policy` class constructor, which examines the shape of the observation space and the type of action space.

Sources: [a2c_ppo_acktr/model.py:15-40]()

---


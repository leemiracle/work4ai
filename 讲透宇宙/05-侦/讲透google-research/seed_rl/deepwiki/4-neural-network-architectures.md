<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/seed_rl · page 4 Neural Network Architectures · fetched 2026-11-24 -->

# Neural Network Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/sac/networks.py](agents/sac/networks.py)
- [agents/vtrace/networks.py](agents/vtrace/networks.py)
- [dmlab/networks.py](dmlab/networks.py)
- [football/networks.py](football/networks.py)

</details>



This document provides a technical overview of the neural network architectures implemented in the SEED RL (Scalable, Efficient, and Effective Deep Reinforcement Learning) framework. These architectures serve as the function approximators that underpin the various reinforcement learning algorithms used throughout the system. 

For information about how these architectures are integrated with specific RL algorithms, see [Reinforcement Learning Algorithms](#3).

## Architecture Overview

SEED RL implements several neural network architectures designed for different environments and tasks:

```mermaid
flowchart TD
    subgraph "Neural Network Architectures"
        direction LR
        MLPandLSTM["MLPandLSTM\n(agents/vtrace)"] 
        GFootball["GFootball\n(football)"]
        ImpalaDeep["ImpalaDeep\n(dmlab)"]
        ActorCriticMLP["ActorCriticMLP\n(agents/sac)"]
        ActorCriticLSTM["ActorCriticLSTM\n(agents/sac)"]
    end
    
    subgraph "Components"
        direction TB
        Stack["Stack Module"] --> ResBlocks["Residual Blocks"]
        LSTM["LSTM Cells"]
        MLP["MLP Layers"]
        LSTMwithFF["LSTMwithFeedForwardBranch"]
    end
    
    Stack --> GFootball
    Stack --> ImpalaDeep
    LSTM --> MLPandLSTM
    LSTM --> ImpalaDeep
    LSTM --> LSTMwithFF
    MLP --> MLPandLSTM
    MLP --> ActorCriticMLP
    MLP --> LSTMwithFF
    LSTMwithFF --> ActorCriticLSTM
```

Sources: [agents/vtrace/networks.py](), [football/networks.py](), [dmlab/networks.py](), [agents/sac/networks.py]()

## Core Architectures

### MLPandLSTM Architecture

The MLPandLSTM architecture is a general-purpose neural network that combines multilayer perceptrons (MLPs) with Long Short-Term Memory (LSTM) cells. This architecture is primarily used with the V-trace algorithm.

```mermaid
flowchart TD
    subgraph "MLPandLSTM Architecture"
        Input["Environment Outputs"] --> MLP["MLP Layers\n(self._mlp)"]
        MLP --> LSTM["Stacked LSTM Cells\n(self._core)"]
        LSTM --> Head["Network Head\n(self._head)"]
        Head --> PolicyLogits["Policy Logits\n(self._policy_logits)"]
        Head --> Baseline["Baseline Value\n(self._baseline)"]
        PolicyLogits --> Action["Action Sample\n(parametric_action_distribution.sample)"]
    end
```

**Key Components:**
- **MLP**: Processes raw observations
- **Stacked LSTM**: Handles temporal dependencies
- **Policy and Value Heads**: Generate action distributions and state value estimates

The class accepts configurable MLP and LSTM layer sizes, making it adaptable to different environments.

Sources: [agents/vtrace/networks.py:25-121]()

### GFootball Architecture

The GFootball architecture is a deep residual network specifically designed for the Google Research Football environment.

```mermaid
flowchart TD
    subgraph "GFootball Architecture"
        Input["Frame"] --> Unpackbits["Unpackbits\n(observation.unpackbits)"]
        Unpackbits --> Normalize["Normalize (÷ 255)"]
        Normalize --> Stack1["Stack 1\n(16 channels, 2 blocks)"]
        Stack1 --> Stack2["Stack 2\n(32 channels, 2 blocks)"]
        Stack2 --> Stack3["Stack 3\n(32 channels, 2 blocks)"]
        Stack3 --> Stack4["Stack 4\n(32 channels, 2 blocks)"]
        Stack4 --> ReLU["ReLU Activation"]
        ReLU --> Flatten["Flatten"]
        Flatten --> Dense["Dense Layer\n(256 units)"]
        Dense --> Head["Network Head"]
        Head --> PolicyLogits["Policy Logits\n(self._policy_logits)"]
        Head --> Baseline["Baseline Value\n(self._baseline)"]
        PolicyLogits --> Action["Action Sample"]
    end
```

**Key Features:**
- Four residual stacks with increasing channel counts
- Special observation unpacking for football state representation
- No recurrent state (purely convolutional/residual architecture)

Sources: [football/networks.py:68-150]()

### ImpalaDeep Architecture

The ImpalaDeep architecture is based on the deep residual network described in the IMPALA paper, designed for DeepMind Lab environments.

```mermaid
flowchart TD
    subgraph "ImpalaDeep Architecture"
        Input["Frame"] --> Normalize["Normalize (÷ 255)"]
        Normalize --> Stack1["Stack 1\n(16 channels, 2 blocks)"]
        Stack1 --> Stack2["Stack 2\n(32 channels, 2 blocks)"]
        Stack2 --> Stack3["Stack 3\n(32 channels, 2 blocks)"]
        Stack3 --> ReLU["ReLU Activation"]
        ReLU --> Flatten["Flatten"]
        Flatten --> Dense["Dense Layer\n(256 units)"]
        Dense --> ReLU2["ReLU Activation"]
        RewardClip["Clipped Reward\n(-1 to 1)"] --> Concat["Concatenate"]
        OneHotAction["One-Hot Previous Action"] --> Concat
        ReLU2 --> Concat
        Concat --> LSTM["LSTM Core\n(256 units)"]
        LSTM --> Head["Network Head"]
        Head --> PolicyLogits["Policy Logits"]
        Head --> Baseline["Baseline Value"]
        PolicyLogits --> Action["Action Sample"]
    end
```

**Notable Features:**
- Three residual stacks for visual processing
- Incorporation of reward clipping and one-hot encoded previous actions
- LSTM core with 256 units for temporal processing

Sources: [dmlab/networks.py:63-171]()

### Actor-Critic Architectures for SAC

The Soft Actor-Critic (SAC) algorithm uses two specialized architectures for continuous control tasks:

#### ActorCriticMLP

A pure feed-forward architecture for environments without temporal dependencies:

```mermaid
flowchart TD
    subgraph "ActorCriticMLP Architecture"
        Input["Observation"] --> ConcatObs["Concatenate Observation Fields\n(self._concat_obs)"]
        ConcatObs --> ActorMLP["Actor MLP\n(self._actor_mlp)"]
        ConcatObs --> VMLP["Value MLP\n(self._v_mlp)"]
        
        Action["Action"] --> ConcatActionObs["Concat Action & Observation"]
        ConcatObs --> ConcatActionObs
        ConcatActionObs --> QMLPs["Q-value MLPs\n(self._q_mlp)"]
        
        ActorMLP --> ActionParams["Action Parameters"]
        ActionParams --> ActionDist["Action Distribution"]
        ActionDist --> SampleAction["Sampled Action"]
        
        VMLP --> StateValue["State Value"]
        QMLPs --> QValues["Q-Values"]
    end
```

Sources: [agents/sac/networks.py:32-141]()

#### ActorCriticLSTM

A recurrent architecture for environments with temporal dependencies:

```mermaid
flowchart TD
    subgraph "ActorCriticLSTM Architecture"
        Input["Observation"] --> ConcatObs["Concatenate Observation Fields"]
        PrevAction["Previous Action"] --> RecurrentInput["Recurrent Input"]
        ConcatObs --> RecurrentInput
        
        RecurrentInput --> ActorNet["Actor Network\n(LSTMwithFeedForwardBranch)"]
        ConcatObs --> ActorNet
        
        RecurrentInput --> VNet["Value Network\n(LSTMwithFeedForwardBranch)"]
        ConcatObs --> VNet
        
        RecurrentInput --> QNets["Q Networks\n(LSTMwithFeedForwardBranch)"]
        Action["Action"] --> QInput["Q Input"]
        ConcatObs --> QInput
        QInput --> QNets
        
        ActorNet --> ActionParams["Action Parameters"]
        ActionParams --> SampleAction["Sampled Action"]
        
        VNet --> StateValue["State Value"]
        QNets --> QValues["Q-Values"]
    end
```

Sources: [agents/sac/networks.py:224-382]()

## Network Components

### Stack Module

The Stack module is a key building block used in both the ImpalaDeep and GFootball architectures. It implements convolutional processing with residual connections.

```mermaid
flowchart LR
    subgraph "Stack Module"
        Input["Input"] --> Conv["Conv2D\n(3x3, stride=1)"]
        Conv --> MaxPool["MaxPool2D\n(3x3, stride=2)"]
        MaxPool --> ResBlocks["Residual Blocks"]
        ResBlocks --> Output["Output"]
    end
    
    subgraph "Residual Block"
        BlockInput["Block Input"] --> ReLU1["ReLU"]
        ReLU1 --> ResConv0["Conv2D\n(3x3, stride=1)"]
        ResConv0 --> ReLU2["ReLU"]
        ReLU2 --> ResConv1["Conv2D\n(3x3, stride=1)"]
        ResConv1 --> Add["Add"]
        BlockInput --> Add
        Add --> BlockOutput["Block Output"]
    end
```

The Stack module provides downscaling through convolution and max pooling, followed by residual blocks that maintain spatial dimensions while processing features.

Sources: 
- [dmlab/networks.py:26-60]()
- [football/networks.py:27-65]()

### LSTMwithFeedForwardBranch

Used in the SAC architecture, this component processes input through parallel recurrent and feed-forward paths:

```mermaid
flowchart LR
    subgraph "LSTMwithFeedForwardBranch"
        FFInput["Feed-Forward Input"] --> FFMLP["FF MLP\n(self._ff_mlp)"]
        RecInput["Recurrent Input"] --> PreMLP["Pre LSTM MLP\n(self._pre_mlp)"]
        PreMLP --> LSTM["Stacked LSTM\n(self._core)"]
        LSTM --> LSTMOut["LSTM Output"]
        FFMLP --> FFOut["FF Output"]
        FFOut --> Concat["Concatenate"]
        LSTMOut --> Concat
        Concat --> PostMLP["Post MLP\n(self._post_mlp)"]
        PostMLP --> Output["Output"]
    end
```

This architecture enables both temporal processing through the LSTM path and direct feature processing through the feed-forward path.

Sources: [agents/sac/networks.py:143-221]()

## Network Outputs and Interfaces

All neural network architectures in SEED RL implement a consistent interface:

| Method | Purpose |
|--------|---------|
| `initial_state(batch_size)` | Returns the initial state for recurrent networks |
| `__call__(prev_actions, env_outputs, core_state, unroll, is_training)` | Main forward pass method |
| `get_action(...)` | Function-decorated version of `__call__` |
| `_unroll(prev_actions, env_outputs, core_state)` | Processes sequences of inputs (when unroll=True) |

For V-trace networks, outputs are returned as an `AgentOutput` namedtuple:

```python
AgentOutput = collections.namedtuple('AgentOutput',
                                     'action policy_logits baseline')
```

For SAC networks, separate methods provide access to different network outputs:
- `get_action_params`: Returns action distribution parameters
- `get_Q`: Returns state-action values (Q-values)
- `get_V`: Returns state values (V-values)

## Integration with RL Algorithms

| Architecture | Primary Algorithm | Environment Types |
|--------------|-------------------|-------------------|
| MLPandLSTM | V-trace | General-purpose |
| ImpalaDeep | V-trace | DeepMind Lab |
| GFootball | V-trace | Google Research Football |
| ActorCriticMLP | SAC | Continuous control without temporal dependencies |
| ActorCriticLSTM | SAC | Continuous control with temporal dependencies |

## Environment-Specific Features

### DeepMind Lab (ImpalaDeep)
- Frame normalization (dividing by 255)
- Three residual stacks for visual processing
- Incorporation of clipped rewards and one-hot encoded previous actions

### Google Research Football (GFootball)
- Specialized observation unpacking using `observation.unpackbits`
- Four deeper residual stacks for complex visual processing
- Direct mapping to action distribution without recurrence

### Continuous Control Environments (SAC networks)
- Support for both MLP and LSTM-based processing
- Multiple critic networks for ensemble Q-learning
- Special handling for goal-based environments (`gym.GoalEnv`)
- Separate networks for actor, critics, and value function

Sources: [agents/sac/networks.py](), [dmlab/networks.py](), [football/networks.py]()

## Implementation Details

For each architecture, the SEED RL framework implements:

1. Efficient state handling for recurrent networks
2. Episode boundary detection to reset recurrent states
3. Proper shape handling for batched operations
4. TensorFlow function decoration for performance
5. Consistent interfaces for integration with RL algorithms

The network implementations also manage batch and time dimensions appropriately for both single-step inference and unrolled sequence processing.

Sources: [agents/vtrace/networks.py](), [agents/sac/networks.py](), [dmlab/networks.py](), [football/networks.py]()

---


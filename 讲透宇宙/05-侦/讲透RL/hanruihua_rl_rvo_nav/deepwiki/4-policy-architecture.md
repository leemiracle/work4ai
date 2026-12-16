<!-- source: DeepWiki mcp.deepwiki.com · repo hanruihua/rl_rvo_nav · page 4 Policy Architecture · fetched 2026-12-07 -->

# Policy Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_rvo_nav/policy/policy_rnn_ac.py](rl_rvo_nav/policy/policy_rnn_ac.py)

</details>



## Purpose and Scope

This document details the RNN-based actor-critic policy architecture used in the rl_rvo_nav system for multi-robot navigation. The policy handles variable-length sequential observations from neighboring robots and outputs continuous control actions. For training procedures that use this policy, see [Training System](#3). For environment integration details, see [Environment System](#5).

## Architecture Overview

The policy system implements an actor-critic architecture with RNN-based sequence processing to handle multi-agent observations. The core design enables processing of variable-length neighbor information while maintaining a fixed-size robot state representation.

### Core Policy Architecture

```mermaid
graph TB
    subgraph "rnn_ac Policy Class"
        RNNAC["rnn_ac<br/>Main Policy Controller"]
        ACTOR["GaussianActor<br/>π(a|s)"]
        CRITIC["Critic<br/>V(s)"]
        RNN_READER["rnn_Reader<br/>Sequence Processor"]
    end
    
    subgraph "Input Processing"
        ROBOT_STATE["Robot State<br/>[state_dim=5]"]
        MOVING_STATE["Moving State<br/>[variable length]"]
        OBS_INPUT["Combined Observation<br/>[robot_state + moving_state]"]
    end
    
    subgraph "RNN Components"
        RNN_NET["rnn_net<br/>(GRU/LSTM/biGRU)"]
        LAYER_NORM["LayerNorm<br/>Normalization"]
    end
    
    subgraph "Output Networks"
        MLP_ACTOR["Actor MLP<br/>[obs_dim → hidden → act_dim]"]
        MLP_CRITIC["Critic MLP<br/>[obs_dim → hidden → 1]"]
    end
    
    OBS_INPUT --> ROBOT_STATE
    OBS_INPUT --> MOVING_STATE
    
    ROBOT_STATE --> RNN_READER
    MOVING_STATE --> RNN_READER
    
    RNN_READER --> RNN_NET
    RNN_NET --> LAYER_NORM
    LAYER_NORM --> ACTOR
    LAYER_NORM --> CRITIC
    
    ACTOR --> MLP_ACTOR
    CRITIC --> MLP_CRITIC
    
    RNNAC --> ACTOR
    RNNAC --> CRITIC
    RNNAC --> RNN_READER
```

Sources: [rl_rvo_nav/policy/policy_rnn_ac.py:30-53]()

## Core Components

### Main Policy Class (`rnn_ac`)

The `rnn_ac` class serves as the primary interface for the policy architecture, coordinating between actor and critic networks through shared RNN processing.

| Parameter | Default | Description |
|-----------|---------|-------------|
| `state_dim` | 5 | Fixed robot state dimension |
| `rnn_input_dim` | 4 | Moving neighbor state dimension |
| `rnn_hidden_dim` | 64 | RNN hidden layer size |
| `hidden_sizes_ac` | (256, 256) | Actor network layer sizes |
| `hidden_sizes_v` | (16, 16) | Critic network layer sizes |
| `rnn_mode` | 'GRU' | RNN type: GRU/LSTM/biGRU |

The class provides two main inference methods:
- `step()`: Returns action, value, and log probability for training
- `act()`: Returns only action for evaluation

Sources: [rl_rvo_nav/policy/policy_rnn_ac.py:30-71]()

### Sequence Processing (`rnn_Reader`)

The `rnn_Reader` class handles the core challenge of processing variable-length neighbor observations through RNN networks.

```mermaid
graph LR
    subgraph "Input Structure"
        RS["robot_state<br/>[state_dim]"]
        MS["moving_state<br/>[mov_len × input_dim]"]
    end
    
    subgraph "RNN Processing"
        RESHAPE["Reshape<br/>[1, mov_len, input_dim]"]
        RNN["RNN Network<br/>(GRU/LSTM/biGRU)"]
        SQUEEZE["Squeeze Hidden<br/>[hidden_dim]"]
    end
    
    subgraph "Output Formation"
        CONCAT["Concatenate<br/>[state_dim + hidden_dim]"]
        LN["LayerNorm<br/>Normalization"]
        OUTPUT["Processed Observation<br/>[obs_dim]"]
    end
    
    MS --> RESHAPE
    RESHAPE --> RNN
    RNN --> SQUEEZE
    
    RS --> CONCAT
    SQUEEZE --> CONCAT
    CONCAT --> LN
    LN --> OUTPUT
```

The `rnn_Reader` supports both single observation processing (`obs_rnn`) and batch processing (`obs_rnn_list`) with sequence packing for efficient computation.

Sources: [rl_rvo_nav/policy/policy_rnn_ac.py:73-166]()

### Actor Network (`GaussianActor`)

The actor network implements a continuous action policy using a Gaussian distribution with learnable standard deviation.

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| Mean Network | `mlp` layers with tanh output | Action mean prediction |
| Log Standard Deviation | Learnable parameter | Action exploration control |
| Distribution | `Normal(mu, std)` | Gaussian action sampling |

The actor processes RNN output through MLP layers to produce action means, while maintaining separate learnable log standard deviations for exploration.

Sources: [rl_rvo_nav/policy/policy_rnn_ac.py:189-227]()

### Critic Network (`Critic`)

The critic network estimates state values for the actor-critic algorithm, sharing the RNN processing with the actor but using separate MLP layers.

```mermaid
graph TB
    subgraph "Shared Processing"
        OBS["Observation Input"]
        RNN_PROC["rnn_reader.obs_rnn()"]
        PROCESSED["Processed Features<br/>[obs_dim]"]
    end
    
    subgraph "Value Network"
        MLP_V["Value MLP<br/>[obs_dim → hidden → 1]"]
        SQUEEZE["Squeeze Output<br/>Scalar Value"]
        VALUE["V(s)"]
    end
    
    OBS --> RNN_PROC
    RNN_PROC --> PROCESSED
    PROCESSED --> MLP_V
    MLP_V --> SQUEEZE
    SQUEEZE --> VALUE
```

Sources: [rl_rvo_nav/policy/policy_rnn_ac.py:230-250]()

## Neural Network Architecture Details

### RNN Layer Configuration

The system supports three RNN architectures:

| RNN Mode | Implementation | Hidden Processing |
|----------|---------------|------------------|
| `GRU` | `nn.GRU(input_dim, hidden_dim)` | Direct use of final hidden state |
| `LSTM` | `nn.LSTM(input_dim, hidden_dim)` | Uses hidden state, ignores cell state |
| `biGRU` | `nn.GRU(bidirectional=True)` | Sums forward and backward hidden states |

All RNN modes output to the same `hidden_dim` size, ensuring compatibility with downstream networks.

Sources: [rl_rvo_nav/policy/policy_rnn_ac.py:80-122]()

### MLP Helper Functions

The architecture uses two MLP construction utilities:

- `mlp()`: Standard sequential layers with configurable activation functions
- `mlp3()`: Alternative with dropout layers for regularization (currently unused)

Both functions support flexible layer sizing and activation configuration.

Sources: [rl_rvo_nav/policy/policy_rnn_ac.py:9-28]()

## Data Flow and Processing

### Single Observation Processing

```mermaid
graph TD
    subgraph "Input Observation"
        FULL_OBS["obs[state_dim + mov_len×input_dim]"]
        SPLIT["Split Observation"]
        ROBOT["robot_state[state_dim]"]
        MOVING["moving_state[mov_len×input_dim]"]
    end
    
    subgraph "RNN Processing"
        RESHAPE["reshape(1, mov_len, input_dim)"]
        RNN_FORWARD["RNN Forward Pass"]
        HIDDEN["Extract Hidden State"]
    end
    
    subgraph "Feature Combination"
        CONCAT["cat(robot_state, hidden)"]
        NORM["LayerNorm"]
        FEATURES["features[obs_dim]"]
    end
    
    subgraph "Policy Output"
        ACTOR_NET["Actor MLP"]
        CRITIC_NET["Critic MLP"]
        ACTION["Action Distribution"]
        VALUE["State Value"]
    end
    
    FULL_OBS --> SPLIT
    SPLIT --> ROBOT
    SPLIT --> MOVING
    
    MOVING --> RESHAPE
    RESHAPE --> RNN_FORWARD
    RNN_FORWARD --> HIDDEN
    
    ROBOT --> CONCAT
    HIDDEN --> CONCAT
    CONCAT --> NORM
    NORM --> FEATURES
    
    FEATURES --> ACTOR_NET
    FEATURES --> CRITIC_NET
    ACTOR_NET --> ACTION
    CRITIC_NET --> VALUE
```

Sources: [rl_rvo_nav/policy/policy_rnn_ac.py:100-126]()

### Batch Processing with Sequence Packing

For training efficiency, the system supports batch processing with variable-length sequences using PyTorch's sequence packing utilities:

1. **Padding**: Variable-length sequences are padded to uniform length
2. **Packing**: Sequences are packed to avoid computation on padding tokens  
3. **RNN Processing**: Packed sequences processed efficiently through RNN
4. **Unpacking**: Hidden states extracted and combined with robot states

This approach enables efficient training on batches with varying numbers of neighbors per robot.

Sources: [rl_rvo_nav/policy/policy_rnn_ac.py:128-166]()

---


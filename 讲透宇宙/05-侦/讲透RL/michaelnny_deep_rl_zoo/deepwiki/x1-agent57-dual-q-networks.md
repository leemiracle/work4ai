<!-- source: DeepWiki mcp.deepwiki.com · repo michaelnny/deep_rl_zoo · extra page Agent57 Dual Q-Networks · fetched 2026-12-07 -->

# Agent57 Dual Q-Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_rl_zoo/agent57/run_atari.py](deep_rl_zoo/agent57/run_atari.py)

</details>



## Purpose and Scope

This page documents Agent57's dual Q-network architecture, which maintains separate neural networks for extrinsic (environment) and intrinsic (curiosity-driven) reward signals. This design allows the agent to independently learn the value of external task rewards and internal exploration bonuses, combining them using a transformed Bellman operator for action selection.

For information about Agent57's meta-controller for policy selection, see [Agent57 Meta-Controller](#5.4.1). For the broader Agent57 system overview, see [Agent57](#5.4). For NGU's single Q-network approach, see [NGU](#5.3).

## Architectural Overview

Agent57 uses a fundamentally different Q-network design compared to NGU. While NGU uses a single Q-network that processes combined extrinsic and intrinsic rewards, Agent57 maintains two completely separate Q-value streams with independent LSTM hidden states and Q-value heads.

### Dual Q-Network Structure

```mermaid
graph TB
    subgraph "Agent57Conv2dNet Architecture"
        Input["Agent57NetworkInputs<br/>s_t, a_tm1, ext_r_t, int_r_t,<br/>policy_index, ext_hidden_s, int_hidden_s"]
        
        SharedConv["Shared Convolutional Backbone<br/>NatureCnnBackboneNet"]
        
        subgraph "Extrinsic Stream"
            ExtLSTM["Extrinsic LSTM<br/>processes ext_r_t, a_tm1"]
            ExtLinear["Extrinsic Linear Layers"]
            ExtQHead["Extrinsic Q-Value Head<br/>output: [batch, time, action_dim]"]
            ExtHidden["ext_hidden_s output"]
        end
        
        subgraph "Intrinsic Stream"
            IntLSTM["Intrinsic LSTM<br/>processes int_r_t, a_tm1"]
            IntLinear["Intrinsic Linear Layers"]
            IntQHead["Intrinsic Q-Value Head<br/>output: [batch, time, action_dim]"]
            IntHidden["int_hidden_s output"]
        end
        
        PolicyEmbed["Policy Index Embedding<br/>num_policies embeddings"]
        
        Input --> SharedConv
        Input --> PolicyEmbed
        
        SharedConv --> ExtLSTM
        SharedConv --> IntLSTM
        
        PolicyEmbed --> ExtLinear
        PolicyEmbed --> IntLinear
        
        ExtLSTM --> ExtLinear
        IntLSTM --> IntLinear
        
        ExtLinear --> ExtQHead
        IntLinear --> IntQHead
        
        ExtLSTM --> ExtHidden
        IntLSTM --> IntHidden
        
        Output["Agent57NetworkOutputs<br/>ext_q_values, int_q_values,<br/>ext_hidden_s, int_hidden_s"]
        
        ExtQHead --> Output
        IntQHead --> Output
        ExtHidden --> Output
        IntHidden --> Output
    end
    
    ActionSelection["Action Selection<br/>Q_combined = h(Q_ext) + β * h(Q_int)"]
    
    Output --> ActionSelection
```

**Sources:** [deep_rl_zoo/agent57/run_atari.py:34](), [deep_rl_zoo/agent57/run_atari.py:180](), [deep_rl_zoo/agent57/run_atari.py:200-213]()

The architecture consists of:
- A shared convolutional backbone (`NatureCnnBackboneNet`) that processes image observations
- Two independent LSTM streams, each maintaining separate hidden states
- Policy index embeddings that modulate both streams
- Separate linear layers and Q-value heads for extrinsic and intrinsic rewards

## Network Inputs

Agent57's Q-network requires a specialized input structure that includes both extrinsic and intrinsic reward histories, separate hidden states, and policy selection information.

### Agent57NetworkInputs Structure

| Field | Type | Description |
|-------|------|-------------|
| `s_t` | Tensor [batch, time, C, H, W] | Current state observations |
| `a_tm1` | Tensor [batch, time] | Previous actions |
| `ext_r_t` | Tensor [batch, time] | Extrinsic rewards |
| `int_r_t` | Tensor [batch, time] | Intrinsic rewards |
| `policy_index` | Tensor [batch, time] | Index selecting which policy (0 to num_policies-1) |
| `ext_hidden_s` | Tuple[Tensor, Tensor] | Extrinsic LSTM hidden state (h, c) |
| `int_hidden_s` | Tuple[Tensor, Tensor] | Intrinsic LSTM hidden state (h, c) |

**Sources:** [deep_rl_zoo/agent57/run_atari.py:34](), [deep_rl_zoo/agent57/run_atari.py:200-208]()

Example network instantiation and forward pass:

```python
# Create network
network = Agent57Conv2dNet(
    state_dim=state_dim, 
    action_dim=action_dim, 
    num_policies=FLAGS.num_policies
)

# Get initial hidden states
ext_state, int_state = network.get_initial_hidden_state(batch_size=1)

# Prepare inputs
x = Agent57NetworkInputs(
    s_t=torch.from_numpy(obs[None, None, ...]).float(),
    a_tm1=torch.zeros(1, 1).long(),
    ext_r_t=torch.zeros(1, 1).float(),
    int_r_t=torch.zeros(1, 1).float(),
    policy_index=torch.zeros(1, 1).long(),
    ext_hidden_s=ext_state,
    int_hidden_s=int_state,
)
```

**Sources:** [deep_rl_zoo/agent57/run_atari.py:180-181](), [deep_rl_zoo/agent57/run_atari.py:197-208]()

## Network Outputs

The dual Q-network produces separate Q-value estimates and hidden states for each reward stream.

### Agent57NetworkOutputs Structure

| Field | Type | Description |
|-------|------|-------------|
| `ext_q_values` | Tensor [batch, time, action_dim] | Q-values for extrinsic rewards |
| `int_q_values` | Tensor [batch, time, action_dim] | Q-values for intrinsic rewards |
| `ext_hidden_s` | Tuple[Tensor, Tensor] | Updated extrinsic LSTM state |
| `int_hidden_s` | Tuple[Tensor, Tensor] | Updated intrinsic LSTM state |

**Sources:** [deep_rl_zoo/agent57/run_atari.py:209-213]()

The network returns both Q-value streams simultaneously, allowing the agent to:
1. Compute separate TD errors for extrinsic and intrinsic learning
2. Combine Q-values using the transformed Bellman operator
3. Maintain independent recurrent state for each reward type

## Separation of Extrinsic and Intrinsic Streams

### Independent LSTM Hidden States

A key design choice in Agent57 is maintaining completely separate LSTM hidden states for extrinsic and intrinsic Q-networks. This separation provides several benefits:

```mermaid
graph LR
    subgraph "Episode Timeline"
        T0["t=0"] --> T1["t=1"] --> T2["t=2"] --> T3["t=3"]
    end
    
    subgraph "Extrinsic Stream State Flow"
        ExtH0["ext_hidden_s(0)"] --> ExtH1["ext_hidden_s(1)"]
        ExtH1 --> ExtH2["ext_hidden_s(2)"]
        ExtH2 --> ExtH3["ext_hidden_s(3)"]
        
        ExtR0["ext_r_t(0)"] --> ExtH1
        ExtR1["ext_r_t(1)"] --> ExtH2
        ExtR2["ext_r_t(2)"] --> ExtH3
    end
    
    subgraph "Intrinsic Stream State Flow"
        IntH0["int_hidden_s(0)"] --> IntH1["int_hidden_s(1)"]
        IntH1 --> IntH2["int_hidden_s(2)"]
        IntH2 --> IntH3["int_hidden_s(3)"]
        
        IntR0["int_r_t(0)"] --> IntH1
        IntR1["int_r_t(1)"] --> IntH2
        IntR2["int_r_t(2)"] --> IntH3
    end
    
    T0 -.-> ExtH0
    T1 -.-> ExtH1
    T2 -.-> ExtH2
    T3 -.-> ExtH3
    
    T0 -.-> IntH0
    T1 -.-> IntH1
    T2 -.-> IntH2
    T3 -.-> IntH3
```

**Sources:** [deep_rl_zoo/agent57/run_atari.py:197](), [deep_rl_zoo/agent57/run_atari.py:206-207](), [deep_rl_zoo/agent57/run_atari.py:212-213]()

Benefits of separate hidden states:
1. **Independent temporal credit assignment**: Extrinsic rewards often have sparse, delayed signals (e.g., game score), while intrinsic rewards are dense and immediate (e.g., novelty). Separate LSTMs allow each stream to learn appropriate temporal dependencies.
2. **Reduced interference**: Prevents intrinsic reward patterns from corrupting extrinsic value estimates and vice versa.
3. **Specialized memory**: Each LSTM can specialize in remembering relevant history for its reward type.

## Combining Q-Values with Transformed Bellman Operator

Agent57 combines extrinsic and intrinsic Q-values using a transformed Bellman operator, which applies a non-linear transformation to prevent Q-value interference.

### Action Selection Process

```mermaid
graph TB
    ExtQ["Extrinsic Q-values<br/>Q_ext(s,a)"]
    IntQ["Intrinsic Q-values<br/>Q_int(s,a)"]
    
    Transform1["Transform h(·)<br/>h(x) = sign(x) * (√(|x| + 1) - 1) + εx"]
    Transform2["Transform h(·)<br/>Same transformation"]
    
    Scale["Scale by β<br/>β from policy_index"]
    
    Combine["Combined Q-value<br/>Q(s,a) = h(Q_ext) + β * h(Q_int)"]
    
    ArgMax["Action Selection<br/>a = argmax_a Q(s,a)"]
    
    ExtQ --> Transform1
    IntQ --> Transform2
    
    Transform1 --> Combine
    Transform2 --> Scale
    Scale --> Combine
    
    Combine --> ArgMax
```

**Sources:** [deep_rl_zoo/agent57/run_atari.py:78](), [deep_rl_zoo/agent57/run_atari.py:99]()

### Transformed Retrace Loss

During training, Agent57 uses a "transformed retrace" loss that applies the transformation at each step of the Retrace operator computation:

| Parameter | Flag | Default Value | Description |
|-----------|------|---------------|-------------|
| `transformed_retrace` | `--transformed_retrace` | `True` | Enable transformed Bellman operator |
| `retrace_lambda` | `--retrace_lambda` | `0.95` | Lambda coefficient for Retrace |
| `ext_discount` | `--ext_discount` | `0.997` | Discount factor for extrinsic rewards |
| `int_discount` | `--int_discount` | `0.99` | Discount factor for intrinsic rewards |

**Sources:** [deep_rl_zoo/agent57/run_atari.py:65-66](), [deep_rl_zoo/agent57/run_atari.py:98-99]()

The transformation serves to:
- Normalize Q-value magnitudes between extrinsic and intrinsic streams
- Prevent one stream from dominating action selection
- Stabilize learning by reducing variance in combined Q-values

## Training the Dual Q-Networks

### Learner Configuration

The Agent57 learner is configured to optimize both Q-networks simultaneously using a shared optimizer:

```mermaid
graph TB
    subgraph "Learner Agent"
        Network["Agent57Conv2dNet<br/>Contains ext and int Q-networks"]
        TargetNet["Target Network<br/>Frozen copy for stability"]
        Optimizer["Adam Optimizer<br/>lr=0.0001, eps=0.0001"]
        
        Replay["PrioritizedReplay<br/>Stores unrolled sequences"]
        
        subgraph "Loss Computation"
            ExtLoss["Extrinsic Retrace Loss<br/>Uses ext_q_values, ext_r_t, γ_ext"]
            IntLoss["Intrinsic Retrace Loss<br/>Uses int_q_values, int_r_t, γ_int"]
            TotalLoss["Total Loss<br/>L = L_ext + L_int"]
        end
        
        UpdateTarget["Update Target Network<br/>Every 1500 updates"]
        UpdatePriorities["Update Replay Priorities<br/>priority_eta mixes ext and int TD errors"]
    end
    
    Replay --> ExtLoss
    Replay --> IntLoss
    Network --> ExtLoss
    Network --> IntLoss
    TargetNet --> ExtLoss
    TargetNet --> IntLoss
    
    ExtLoss --> TotalLoss
    IntLoss --> TotalLoss
    
    TotalLoss --> Optimizer
    Optimizer --> Network
    
    Network --> UpdateTarget
    UpdateTarget --> TargetNet
    
    ExtLoss --> UpdatePriorities
    IntLoss --> UpdatePriorities
    UpdatePriorities --> Replay
```

**Sources:** [deep_rl_zoo/agent57/run_atari.py:265-285]()

### Key Training Parameters

| Parameter | Flag | Default | Description |
|-----------|------|---------|-------------|
| `learning_rate` | `--learning_rate` | `0.0001` | Learning rate for Q-network optimizer |
| `batch_size` | `--batch_size` | `32` | Batch size for learning updates |
| `target_net_update_interval` | `--target_net_update_interval` | `1500` | Steps between target network updates |
| `priority_eta` | `--priority_eta` | `0.9` | Mixing factor for ext/int TD errors in prioritization: `priority = η * max(abs(td_ext), abs(td_int)) + (1-η) * mean(abs(td_ext), abs(td_int))` |
| `clip_grad` | `--clip_grad` | `True` | Enable gradient clipping |
| `max_grad_norm` | `--max_grad_norm` | `40.0` | Maximum gradient norm |

**Sources:** [deep_rl_zoo/agent57/run_atari.py:61](), [deep_rl_zoo/agent57/run_atari.py:76](), [deep_rl_zoo/agent57/run_atari.py:58-59](), [deep_rl_zoo/agent57/run_atari.py:104](), [deep_rl_zoo/agent57/run_atari.py:115-118]()

The learner computes separate Retrace losses for extrinsic and intrinsic Q-values, then combines them into a single loss for backpropagation. The prioritized replay system uses a mixture of extrinsic and intrinsic TD errors (controlled by `priority_eta`) to determine sampling priorities.

## Actor Usage of Dual Q-Networks

Each actor maintains local copies of the dual Q-network and uses both Q-value streams for action selection based on its assigned policy.

```mermaid
graph TB
    subgraph "Actor Process"
        LocalNet["Local Agent57Conv2dNet<br/>Copy of learner network"]
        
        Observe["Observe state s_t"]
        
        ExtHidden["Maintain ext_hidden_s"]
        IntHidden["Maintain int_hidden_s"]
        
        Forward["Forward Pass<br/>Get ext_q_values, int_q_values"]
        
        PolicyBeta["Get β from policy_index<br/>β ∈ [0, policy_beta]"]
        
        Combine["Combine Q-values<br/>Q = h(Q_ext) + β * h(Q_int)"]
        
        Select["Select Action<br/>ε-greedy or greedy"]
        
        Execute["Execute action a_t<br/>Receive ext_r_t, int_r_t"]
        
        Store["Store Transition<br/>Add to unroll buffer"]
        
        UpdateCheck{"actor_update_interval<br/>steps elapsed?"}
        
        SyncNet["Sync network params<br/>from shared_params"]
    end
    
    Observe --> Forward
    ExtHidden --> Forward
    IntHidden --> Forward
    LocalNet --> Forward
    
    Forward --> PolicyBeta
    PolicyBeta --> Combine
    
    Combine --> Select
    Select --> Execute
    Execute --> Store
    
    Store --> UpdateCheck
    UpdateCheck -->|Yes| SyncNet
    UpdateCheck -->|No| Observe
    SyncNet --> Observe
    
    Execute --> ExtHidden
    Execute --> IntHidden
```

**Sources:** [deep_rl_zoo/agent57/run_atari.py:299-330]()

### Actor Configuration

Key parameters for actor network usage:

| Parameter | Flag | Default | Description |
|-----------|------|---------|-------------|
| `num_actors` | `--num_actors` | `8` | Number of parallel actors |
| `actor_update_interval` | `--actor_update_interval` | `100` | Frequency of network parameter synchronization (in actor steps) |
| `num_policies` | `--num_policies` | `32` | Number of policies with different β values |
| `policy_beta` | `--policy_beta` | `0.3` | Maximum intrinsic reward scaling factor |
| `actors_on_gpu` | `--actors_on_gpu` | `True` | Run actors on GPU |

**Sources:** [deep_rl_zoo/agent57/run_atari.py:53](), [deep_rl_zoo/agent57/run_atari.py:119](), [deep_rl_zoo/agent57/run_atari.py:79](), [deep_rl_zoo/agent57/run_atari.py:78](), [deep_rl_zoo/agent57/run_atari.py:123]()

Each actor:
1. Maintains local copies of the dual Q-network
2. Uses its assigned policy index to determine β scaling factor
3. Periodically synchronizes network parameters from the learner via `shared_params`
4. Collects transitions with both extrinsic and intrinsic rewards computed using local embedding and RND networks

## Comparison with NGU Single Q-Network

The dual Q-network design in Agent57 differs fundamentally from NGU's approach:

| Aspect | NGU | Agent57 |
|--------|-----|---------|
| **Q-Network Structure** | Single Q-network with combined rewards | Dual Q-networks (extrinsic + intrinsic) |
| **LSTM States** | Single hidden state | Separate ext_hidden_s and int_hidden_s |
| **Reward Processing** | Pre-combines ext and int rewards before Q-learning | Separate Retrace losses for each stream |
| **Action Selection** | Uses single Q-value | Combines transformed Q-values: h(Q_ext) + β*h(Q_int) |
| **Target Updates** | Single target network | Single target (contains both streams) |
| **TD Error** | Single TD error for prioritization | Mixed TD error using priority_eta |

**Sources:** [deep_rl_zoo/agent57/run_atari.py:180](), [deep_rl_zoo/agent57/run_atari.py:197](), [deep_rl_zoo/agent57/run_atari.py:210-213]()

The dual Q-network architecture provides:
- **Better separation of concerns**: Extrinsic and intrinsic learning are decoupled
- **More stable learning**: Transformed Bellman operator prevents value interference
- **Flexible combination**: Different policies can weight extrinsic vs intrinsic rewards differently via β
- **Independent credit assignment**: Each LSTM learns temporal patterns specific to its reward type

This design enables Agent57 to achieve superior performance on hard exploration tasks by allowing the meta-controller to adaptively balance exploration (high β) and exploitation (low β) through policy selection, while maintaining stable learning in both Q-networks.

---


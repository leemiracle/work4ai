<!-- source: DeepWiki mcp.deepwiki.com · repo michaelnny/deep_rl_zoo · extra page DRQN (Deep Recurrent Q-Network) · fetched 2026-12-07 -->

# DRQN (Deep Recurrent Q-Network)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_rl_zoo/c51_dqn/run_atari.py](deep_rl_zoo/c51_dqn/run_atari.py)
- [deep_rl_zoo/dqn/run_atari.py](deep_rl_zoo/dqn/run_atari.py)
- [deep_rl_zoo/drqn/run_atari.py](deep_rl_zoo/drqn/run_atari.py)

</details>



## Purpose and Scope

This document describes the DRQN (Deep Recurrent Q-Network) implementation, which extends DQN with recurrent neural networks (LSTMs) to handle partially observable Markov decision processes (POMDPs). DRQN is designed for environments where the agent cannot observe the full state from a single observation frame.

For the basic DQN algorithm without recurrence, see [DQN Implementation](#3.1.1). For the more advanced distributed recurrent variant with burn-in and prioritized replay, see [R2D2](#3.2.2).

**Sources:** [deep_rl_zoo/drqn/run_atari.py:15-17]()

## Overview

DRQN addresses the limitation that standard DQN assumes fully observable environments. In many real-world scenarios, a single observation does not reveal the complete state. DRQN incorporates an LSTM layer into the Q-network architecture, allowing the agent to maintain internal memory and integrate information across multiple timesteps.

The key innovation is replacing the fully connected layers in DQN with LSTM layers that maintain hidden states across timesteps, enabling the network to learn temporal dependencies and handle partial observability.

**Sources:** [deep_rl_zoo/drqn/run_atari.py:15-17](), [deep_rl_zoo/drqn/run_atari.py:107]()

## System Architecture

```mermaid
graph TB
    subgraph "DRQN Training System"
        RunScript["run_atari.py<br/>main()"]
        
        EnvBuilder["gym_env.create_atari_environment<br/>with obscure_epsilon"]
        
        Network["DrqnConvNet<br/>CNN + LSTM"]
        
        Agent["agent.Drqn<br/>Sequence learning"]
        
        EvalActor["DrqnEpsilonGreedyActor<br/>Maintains hidden state"]
        
        Replay["UniformReplay<br/>Stores transitions"]
        
        Accumulator["TransitionAccumulator<br/>Builds transitions"]
        
        MainLoop["main_loop.run_single_thread_training_iterations"]
    end
    
    subgraph "Network Components"
        NatureCNN["NatureCnnBackboneNet<br/>Feature extraction"]
        LSTM["LSTM Layer<br/>Temporal integration"]
        QHead["Linear Q-value head"]
    end
    
    subgraph "Training Flow"
        Observe["Observe state s_t"]
        HiddenState["Maintain hidden_state"]
        Forward["Forward pass with LSTM"]
        SelectAction["ε-greedy action selection"]
        StoreTransition["Store in replay"]
        SampleSequence["Sample sequences<br/>unroll_length steps"]
        ComputeLoss["Compute Q-learning loss<br/>over sequence"]
        UpdateNetwork["Backprop through time"]
    end
    
    RunScript --> EnvBuilder
    RunScript --> Network
    RunScript --> Agent
    RunScript --> EvalActor
    RunScript --> MainLoop
    
    Network --> NatureCNN
    Network --> LSTM
    Network --> QHead
    
    Agent --> Network
    Agent --> Replay
    Agent --> Accumulator
    
    MainLoop --> Observe
    Observe --> HiddenState
    HiddenState --> Forward
    Forward --> SelectAction
    SelectAction --> StoreTransition
    StoreTransition --> SampleSequence
    SampleSequence --> ComputeLoss
    ComputeLoss --> UpdateNetwork
    UpdateNetwork --> HiddenState
```

**Sources:** [deep_rl_zoo/drqn/run_atari.py:85-218]()

## Key Differences from Standard DQN

| Feature | DQN | DRQN |
|---------|-----|------|
| Network Architecture | CNN + MLP | CNN + LSTM |
| Observability | Fully observable | Partial observability |
| Hidden State | None | LSTM hidden state maintained |
| Replay Sampling | Single transitions | Sequences of transitions |
| Unroll Length | N/A | 10 timesteps |
| Replay Capacity | 1,000,000 | 20,000 |
| Batch Size | 32 | 8 |
| Training Complexity | Standard backprop | Backpropagation through time |

**Sources:** [deep_rl_zoo/drqn/run_atari.py:45-48](), [deep_rl_zoo/dqn/run_atari.py:43-45]()

## Network Architecture: DrqnConvNet

The `DrqnConvNet` network combines convolutional layers for visual feature extraction with an LSTM layer for temporal integration:

```mermaid
graph LR
    Input["Input: state<br/>[batch, seq_len, channels, H, W]"]
    HiddenIn["hidden_state<br/>(h_t, c_t)"]
    
    CNN["NatureCnnBackboneNet<br/>Conv layers"]
    Features["Features<br/>[batch, seq_len, 512]"]
    
    LSTM["LSTM(512, 512)<br/>Temporal integration"]
    LSTMOut["LSTM output<br/>[batch, seq_len, 512]"]
    HiddenOut["New hidden_state<br/>(h_t+1, c_t+1)"]
    
    QHead["Linear(512, action_dim)<br/>Q-values"]
    Output["Q-values<br/>[batch, seq_len, action_dim]"]
    
    Input --> CNN
    CNN --> Features
    Features --> LSTM
    HiddenIn --> LSTM
    LSTM --> LSTMOut
    LSTM --> HiddenOut
    LSTMOut --> QHead
    QHead --> Output
```

The network processes sequences of observations and maintains hidden states across timesteps. Each observation passes through the CNN backbone, then the resulting feature vectors are fed sequentially through the LSTM layer.

**Key Implementation Details:**

1. **Initial Hidden State**: The network provides `get_initial_hidden_state()` method to initialize LSTM states at the start of episodes
2. **Sequence Processing**: The network expects input shape `[batch_size, sequence_length, channels, height, width]`
3. **Output Format**: Returns Q-values of shape `[batch_size, sequence_length, action_dim]` and updated hidden states

**Sources:** [deep_rl_zoo/drqn/run_atari.py:128-135]()

## Partial Observability via State Obscuring

DRQN creates partially observable environments using the `obscure_epsilon` parameter. This parameter determines the probability of replacing the current observation with a blank/zero frame, forcing the agent to rely on memory to infer the true state.

```mermaid
graph LR
    CurrentFrame["Current Frame"]
    Random["Random(0,1)"]
    Decision{"< obscure_epsilon?"}
    BlankFrame["Blank Frame<br/>(zeros)"]
    Output["Observation to Agent"]
    
    CurrentFrame --> Decision
    Random --> Decision
    Decision -->|"Yes"| BlankFrame
    Decision -->|"No"| CurrentFrame
    BlankFrame --> Output
    CurrentFrame --> Output
```

**Configuration:**
- Default `obscure_epsilon = 0.5` means 50% of frames are blanked out
- This creates a challenging POMDP where temporal integration is essential
- Without memory (like standard DQN), the agent would struggle to determine game state

**Sources:** [deep_rl_zoo/drqn/run_atari.py:57](), [deep_rl_zoo/drqn/run_atari.py:107]()

## Agent Implementation: agent.Drqn

The DRQN agent extends the standard DQN learning algorithm to handle sequences:

```mermaid
graph TB
    subgraph "Agent Step Cycle"
        ObserveState["step(): Observe s_t"]
        MaintainHidden["Maintain episode hidden_state"]
        NetworkForward["network(s_t, hidden_state)"]
        GetQValues["Extract Q-values"]
        EpsilonGreedy["ε-greedy action selection"]
        ExecuteAction["Execute action a_t"]
        ReceiveReward["Receive (r_t, s_t+1, done)"]
        UpdateHidden["Update hidden_state"]
        StoreTransition["Store transition"]
        
        ObserveState --> MaintainHidden
        MaintainHidden --> NetworkForward
        NetworkForward --> GetQValues
        GetQValues --> EpsilonGreedy
        EpsilonGreedy --> ExecuteAction
        ExecuteAction --> ReceiveReward
        ReceiveReward --> UpdateHidden
        UpdateHidden --> StoreTransition
    end
    
    subgraph "Learning Update"
        CheckInterval{"learn_interval<br/>steps?"}
        SampleSequences["Sample batch of sequences<br/>length=unroll_length"]
        InitHiddenStates["Initialize hidden states"]
        ForwardSequence["Forward pass through sequence"]
        ComputeTarget["Compute target Q-values<br/>from target_network"]
        ComputeLoss["TD loss over sequence"]
        Backprop["Backpropagation through time"]
        UpdateOnline["Update online_network"]
        UpdateTarget{"target_net_update_interval?"}
        
        StoreTransition --> CheckInterval
        CheckInterval -->|"Yes"| SampleSequences
        SampleSequences --> InitHiddenStates
        InitHiddenStates --> ForwardSequence
        ForwardSequence --> ComputeTarget
        ComputeTarget --> ComputeLoss
        ComputeLoss --> Backprop
        Backprop --> UpdateOnline
        UpdateOnline --> UpdateTarget
        UpdateTarget -->|"Yes"| CopyWeights["Copy online to target"]
    end
```

**Key Features:**

1. **Hidden State Management**: Agent maintains LSTM hidden state throughout each episode, resetting at episode boundaries
2. **Sequence Sampling**: During learning, samples sequences of `unroll_length` consecutive transitions
3. **Backpropagation Through Time**: Gradients flow through the entire sequence
4. **Target Network**: Uses a separate target network updated periodically, like standard DQN

**Sources:** [deep_rl_zoo/drqn/run_atari.py:173-190]()

## Training Configuration

### Core Hyperparameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `unroll_length` | 10 | Number of timesteps in each training sequence |
| `batch_size` | 8 | Number of sequences per training batch |
| `replay_capacity` | 20,000 | Maximum transitions stored (much smaller than DQN) |
| `min_replay_size` | 10,000 | Minimum transitions before learning starts |
| `obscure_epsilon` | 0.5 | Probability of blanking observation frame |
| `learning_rate` | 0.00025 | Adam optimizer learning rate |
| `discount` | 0.99 | Discount factor γ |
| `learn_interval` | 4 | Agent steps between network updates |
| `target_net_update_interval` | 2000 | Network updates between target network sync |

### Exploration Schedule

```mermaid
graph LR
    Start["ε = 1.0<br/>Full random"]
    Decay["Linear decay<br/>500,000 steps"]
    End["ε = 0.01<br/>Mostly greedy"]
    
    Start --> Decay
    Decay --> End
```

**Sources:** [deep_rl_zoo/drqn/run_atari.py:45-71]()

## Evaluation Actor: DrqnEpsilonGreedyActor

The evaluation actor maintains its own LSTM hidden state across episode timesteps:

```mermaid
graph TB
    Reset["reset(): New episode"]
    InitHidden["hidden_state = network.get_initial_hidden_state()"]
    
    Step["step(observation)"]
    Forward["network(obs, hidden_state)"]
    UpdateHidden["hidden_state = new_hidden_state"]
    GreedyAction["Select action with ε-greedy"]
    
    Reset --> InitHidden
    InitHidden --> Step
    Step --> Forward
    Forward --> UpdateHidden
    UpdateHidden --> GreedyAction
    GreedyAction --> Step
```

**Key Difference from Training**: During evaluation, the actor maintains a single continuous hidden state throughout each episode, whereas during training the agent samples random sequence segments from the replay buffer.

**Sources:** [deep_rl_zoo/drqn/run_atari.py:193-198]()

## Training Script Structure

The main training script [deep_rl_zoo/drqn/run_atari.py]() follows this flow:

```mermaid
graph TB
    Main["main()"]
    
    Setup["Setup<br/>- Set seeds<br/>- Create device<br/>- Create random_state"]
    
    CreateEnv["Create Environments<br/>- Train env with obscure_epsilon<br/>- Eval env with obscure_epsilon"]
    
    CreateNetwork["Create DrqnConvNet<br/>- state_dim from env<br/>- action_dim from env<br/>- Test forward pass"]
    
    CreateSchedule["Create Schedules<br/>- Exploration epsilon schedule<br/>- Linear decay"]
    
    CreateReplay["Create UniformReplay<br/>- Smaller capacity (20k)<br/>- Optional compression"]
    
    CreateAgent["Create Drqn Agent<br/>- With unroll_length<br/>- Smaller batch_size"]
    
    CreateEval["Create DrqnEpsilonGreedyActor<br/>- For evaluation"]
    
    CreateCheckpoint["Create PyTorchCheckpoint<br/>- Save/load network"]
    
    RunTraining["Run Training Loop<br/>main_loop.run_single_thread_training_iterations"]
    
    Main --> Setup
    Setup --> CreateEnv
    CreateEnv --> CreateNetwork
    CreateNetwork --> CreateSchedule
    CreateSchedule --> CreateReplay
    CreateReplay --> CreateAgent
    CreateAgent --> CreateEval
    CreateEval --> CreateCheckpoint
    CreateCheckpoint --> RunTraining
```

**Sources:** [deep_rl_zoo/drqn/run_atari.py:85-218]()

## Replay Buffer Differences

DRQN uses `UniformReplay` with significantly smaller capacity compared to standard DQN:

| Aspect | DRQN | Standard DQN |
|--------|------|--------------|
| Replay Type | `UniformReplay` | `UniformReplay` or `PrioritizedReplay` |
| Capacity | 20,000 transitions | 1,000,000 transitions |
| Sampling Method | Random sequences of length `unroll_length` | Random individual transitions |
| Memory Usage | ~10GB with compression | ~50-100GB with compression |
| Rationale | Sequences require more memory; smaller buffer is sufficient | Single transitions are memory-efficient |

**Sources:** [deep_rl_zoo/drqn/run_atari.py:45-46](), [deep_rl_zoo/drqn/run_atari.py:164-170]()

## Sequence Unrolling for Learning

The key difference in the learning process is how data is sampled and processed:

```mermaid
graph TB
    subgraph "Standard DQN"
        Sample1["Sample transition<br/>(s, a, r, s')"]
        Forward1["Q(s,a) - single forward"]
        Target1["Target: r + γ max Q'(s',a')"]
        Loss1["MSE Loss"]
    end
    
    subgraph "DRQN"
        Sample2["Sample sequence<br/>[(s_0,a_0,r_0),...,(s_T,a_T,r_T)]"]
        Init2["Initialize hidden_state"]
        Unroll2["Unroll T timesteps<br/>through LSTM"]
        Forward2["Q(s_t,a_t | h_t) for t=0..T"]
        Target2["Targets: r_t + γ max Q'(s_t+1,a' | h'_t+1)"]
        Loss2["MSE Loss over sequence"]
    end
    
    Sample1 --> Forward1
    Forward1 --> Target1
    Target1 --> Loss1
    
    Sample2 --> Init2
    Init2 --> Unroll2
    Unroll2 --> Forward2
    Forward2 --> Target2
    Target2 --> Loss2
```

**Unroll Length**: The `unroll_length=10` parameter means each training batch consists of sequences of 10 consecutive timesteps. This allows the LSTM to learn temporal dependencies within these windows.

**Sources:** [deep_rl_zoo/drqn/run_atari.py:48](), [deep_rl_zoo/drqn/run_atari.py:184]()

## Comparison with DQN and R2D2

| Feature | DQN | DRQN | R2D2 |
|---------|-----|------|------|
| **Network** | CNN + MLP | CNN + LSTM | CNN + LSTM |
| **Observability** | Full | Partial (POMDP) | Partial (POMDP) |
| **Replay Type** | Uniform | Uniform | Prioritized |
| **Training Mode** | Single-thread | Single-thread | Distributed actors |
| **Replay Capacity** | 1M | 20K | Larger sequences |
| **Batch Size** | 32 | 8 | 64 sequences |
| **Burn-in** | None | None | Yes (40 steps) |
| **Target Network** | Copy periodically | Copy periodically | Polyak averaging |
| **Hidden State Storage** | N/A | Reset per sequence | Stored in replay |
| **Complexity** | Low | Medium | High |
| **Use Case** | Fully observable | Basic partial observability | Advanced partial observability |

**When to Use DRQN:**
- Environment has partial observability
- Single-machine training is sufficient
- Simpler alternative to R2D2 is desired
- Memory/compute resources are limited

**Sources:** [deep_rl_zoo/drqn/run_atari.py:1-223](), [deep_rl_zoo/dqn/run_atari.py:1-220]()

## Command-Line Usage

Training DRQN on Atari:

```bash
python -m deep_rl_zoo.drqn.run_atari \
  --environment_name=Breakout \
  --obscure_epsilon=0.5 \
  --unroll_length=10 \
  --batch_size=8 \
  --replay_capacity=20000 \
  --min_replay_size=10000 \
  --num_iterations=100 \
  --num_train_steps=500000 \
  --seed=1
```

**Key Flags:**
- `--obscure_epsilon`: Probability of blanking observations (default: 0.5)
- `--unroll_length`: Sequence length for training (default: 10)
- `--batch_size`: Number of sequences per batch (default: 8)
- `--replay_capacity`: Replay buffer size (default: 20000)

**Sources:** [deep_rl_zoo/drqn/run_atari.py:36-82]()

## Implementation Files

| File | Purpose |
|------|---------|
| `deep_rl_zoo/drqn/run_atari.py` | Main training script for DRQN on Atari |
| `deep_rl_zoo/drqn/agent.py` | `Drqn` agent class with sequence learning |
| `deep_rl_zoo/networks/value.py` | `DrqnConvNet` network architecture |
| `deep_rl_zoo/greedy_actors.py` | `DrqnEpsilonGreedyActor` for evaluation |
| `deep_rl_zoo/replay.py` | `UniformReplay` and `TransitionAccumulator` |
| `deep_rl_zoo/main_loop.py` | `run_single_thread_training_iterations` |

**Sources:** [deep_rl_zoo/drqn/run_atari.py:25-33]()

## Performance Considerations

**Memory Usage:**
- DRQN uses a smaller replay buffer (20K vs 1M) to accommodate sequence storage
- State compression (`compress_state=True`) is recommended to reduce memory footprint
- LSTM hidden states add memory overhead during forward passes

**Training Speed:**
- Backpropagation through time is more computationally expensive than standard backprop
- Smaller batch sizes (8 vs 32) reduce parallelism but are necessary for memory constraints
- Single-threaded execution is simpler but slower than distributed alternatives

**Convergence:**
- DRQN typically requires more training iterations than DQN due to the added complexity of learning temporal dependencies
- The partially observable environment makes the learning problem harder
- Target network updates help stabilize learning, similar to DQN

**Sources:** [deep_rl_zoo/drqn/run_atari.py:42-49]()

---


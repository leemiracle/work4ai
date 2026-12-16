<!-- source: DeepWiki mcp.deepwiki.com · repo michaelnny/deep_rl_zoo · extra page R2D2 (Recurrent Replay Distributed DQN) · fetched 2026-12-07 -->

# R2D2 (Recurrent Replay Distributed DQN)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_rl_zoo/r2d2/run_atari.py](deep_rl_zoo/r2d2/run_atari.py)
- [deep_rl_zoo/r2d2/run_classic.py](deep_rl_zoo/r2d2/run_classic.py)

</details>



## Purpose and Scope

This document describes the R2D2 (Recurrent Experience Replay in Distributed Reinforcement Learning) implementation, a distributed Q-learning algorithm that combines recurrent neural networks (LSTMs) with prioritized experience replay and parallel actor-learner training. R2D2 extends DQN to handle partial observability through recurrence and improves sample efficiency through distributed data collection.

For basic DQN concepts, see [DQN Implementation](#3.1.1). For other recurrent methods, see [DRQN](#3.2.1). For distributed training architecture details, see [Parallel Training](#2.3.2).

**Sources:** [deep_rl_zoo/r2d2/run_atari.py:15-18](), [deep_rl_zoo/r2d2/run_classic.py:15-18]()

## Algorithm Overview

R2D2 addresses two key limitations of standard DQN:

1. **Partial Observability:** Uses LSTM networks to maintain hidden state across timesteps, enabling the agent to learn from temporal dependencies and handle partially observable environments.

2. **Sample Efficiency:** Employs distributed actor-learner architecture with multiple parallel actors collecting experience while a centralized learner performs network updates.

The algorithm stores entire sequences (unrolls) in a prioritized replay buffer and uses a burn-in mechanism to properly initialize LSTM hidden states during learning. This allows stable off-policy learning with recurrent networks.

**Key innovations:**
- Sequence-based experience replay with burn-in period
- Distributed actors with periodic weight synchronization
- Priority computation mixing max and mean TD errors
- Invertible value rescaling for stability

**Sources:** [deep_rl_zoo/r2d2/run_atari.py:59-66](), [deep_rl_zoo/r2d2/run_atari.py:69-75]()

## System Architecture

### High-Level Component Diagram

```mermaid
graph TB
    subgraph "Main Process"
        Main["main()<br/>run_atari.py / run_classic.py"]
        ParallelLoop["main_loop.run_parallel_training_iterations()"]
    end
    
    subgraph "Learner Process"
        Learner["agent.Learner"]
        Network["R2d2DqnConvNet / R2d2DqnMlpNet<br/>+ LSTM"]
        TargetNet["Target Network"]
        Optimizer["torch.optim.Adam"]
        PrioReplay["replay_lib.PrioritizedReplay<br/>time_major=True"]
    end
    
    subgraph "Actor Processes"
        Actor1["agent.Actor<br/>rank=0"]
        Actor2["agent.Actor<br/>rank=1"]
        ActorN["agent.Actor<br/>rank=N-1"]
        
        LocalNet1["Network Copy 1<br/>+ LSTM state"]
        LocalNet2["Network Copy 2<br/>+ LSTM state"]
        LocalNetN["Network Copy N<br/>+ LSTM state"]
        
        Env1["Environment 1"]
        Env2["Environment 2"]
        EnvN["Environment N"]
    end
    
    subgraph "Communication"
        DataQueue["multiprocessing.Queue<br/>Sequence data flow"]
        SharedParams["manager.dict()<br/>{'network': params}"]
    end
    
    subgraph "Evaluation"
        EvalAgent["greedy_actors.R2d2EpsilonGreedyActor"]
        EvalEnv["Evaluation Environment"]
    end
    
    Main --> ParallelLoop
    ParallelLoop --> Learner
    ParallelLoop --> Actor1
    ParallelLoop --> Actor2
    ParallelLoop --> ActorN
    ParallelLoop --> EvalAgent
    
    Learner --> Network
    Learner --> TargetNet
    Learner --> Optimizer
    Learner --> PrioReplay
    
    Actor1 --> LocalNet1
    Actor2 --> LocalNet2
    ActorN --> LocalNetN
    
    Actor1 --> Env1
    Actor2 --> Env2
    ActorN --> EnvN
    
    LocalNet1 -->|"Unrolls"| DataQueue
    LocalNet2 -->|"Unrolls"| DataQueue
    LocalNetN -->|"Unrolls"| DataQueue
    
    DataQueue -->|"Sample batches"| PrioReplay
    PrioReplay -->|"Sequences + priorities"| Learner
    
    Network -->|"Updated params"| SharedParams
    SharedParams -.->|"Sync every actor_update_interval"| LocalNet1
    SharedParams -.->|"Sync every actor_update_interval"| LocalNet2
    SharedParams -.->|"Sync every actor_update_interval"| LocalNetN
    
    EvalAgent --> Network
    EvalAgent --> EvalEnv
```

**Sources:** [deep_rl_zoo/r2d2/run_atari.py:199-253](), [deep_rl_zoo/r2d2/run_classic.py:159-213](), [deep_rl_zoo/r2d2/run_atari.py:256-261]()

## Network Architecture

### R2D2 Network Structure

R2D2 uses specialized recurrent Q-networks that process sequences of observations and maintain LSTM hidden states.

```mermaid
graph LR
    subgraph "Network Input - RnnDqnNetworkInputs"
        St["s_t<br/>(state at time t)"]
        Atm1["a_tm1<br/>(action at t-1)"]
        Rt["r_t<br/>(reward at t)"]
        Hidden["hidden_s<br/>(LSTM hidden state)"]
    end
    
    subgraph "R2d2DqnConvNet / R2d2DqnMlpNet"
        FeatureExtract["Feature Extraction<br/>NatureCNN / MLP"]
        ActionEmbed["Action Embedding"]
        RewardProcess["Reward Processing"]
        Concat["Concatenate"]
        LSTM["LSTM Layer<br/>Recurrent processing"]
        QHead["Q-value Head<br/>Linear layer"]
    end
    
    subgraph "Network Output - RnnDqnNetworkOutputs"
        QValues["q_values<br/>(batch, time, actions)"]
        HiddenOut["hidden_s<br/>(updated LSTM state)"]
    end
    
    St --> FeatureExtract
    Atm1 --> ActionEmbed
    Rt --> RewardProcess
    
    FeatureExtract --> Concat
    ActionEmbed --> Concat
    RewardProcess --> Concat
    Hidden --> LSTM
    
    Concat --> LSTM
    LSTM --> QHead
    
    QHead --> QValues
    LSTM --> HiddenOut
```

**Network variants:**
- `R2d2DqnConvNet` - For image observations (Atari)
- `R2d2DqnMlpNet` - For vector observations (Classic Control)

**Key methods:**
- `get_initial_hidden_state(batch_size)` - Returns zero-initialized LSTM hidden state
- `forward(inputs: RnnDqnNetworkInputs)` - Processes sequence and returns Q-values with updated hidden state

**Sources:** [deep_rl_zoo/r2d2/run_atari.py:34](), [deep_rl_zoo/r2d2/run_atari.py:151-163](), [deep_rl_zoo/r2d2/run_classic.py:34](), [deep_rl_zoo/r2d2/run_classic.py:128-141]()

### Network Input/Output Structure

The network uses specialized input and output structures to handle recurrent processing:

```python
# Input structure
RnnDqnNetworkInputs(
    s_t,         # State tensor: (batch, time, *state_shape)
    a_tm1,       # Previous action: (batch, time)
    r_t,         # Reward: (batch, time)
    hidden_s,    # LSTM hidden state: tuple of (h, c)
)

# Output structure  
RnnDqnNetworkOutputs(
    q_values,    # Q-values: (batch, time, num_actions)
    hidden_s,    # Updated LSTM state: tuple of (h, c)
)
```

**Sources:** [deep_rl_zoo/r2d2/run_atari.py:155-163](), [deep_rl_zoo/r2d2/run_classic.py:133-141]()

## Agent Components

### Learner Component

The `agent.Learner` class implements the centralized learning component that:

1. Samples sequences from prioritized replay buffer
2. Computes n-step TD targets with value rescaling
3. Performs burn-in to initialize LSTM hidden states
4. Computes TD errors and updates priorities
5. Performs gradient descent on Q-network
6. Periodically updates target network
7. Publishes updated parameters to actors

**Key parameters:**

| Parameter | Atari Default | Classic Default | Description |
|-----------|---------------|-----------------|-------------|
| `burn_in` | 40 | 0 | Steps to warm up LSTM before learning |
| `unroll_length` | 80 | 15 | Sequence length stored in replay |
| `n_step` | 5 | 5 | TD n-step bootstrap |
| `batch_size` | 32 | 32 | Number of sequences per batch |
| `target_net_update_interval` | 1500 | 100 | Steps between target network updates |
| `priority_eta` | 0.9 | 0.9 | Mix max/mean TD errors: η×max + (1-η)×mean |
| `rescale_epsilon` | 0.001 | 0.001 | Epsilon for value rescaling |

**Sources:** [deep_rl_zoo/r2d2/run_atari.py:209-225](), [deep_rl_zoo/r2d2/run_classic.py:169-185](), [deep_rl_zoo/r2d2/run_atari.py:59-75]()

### Actor Component

The `agent.Actor` class implements parallel actors that:

1. Interact with environment using local network copy
2. Maintain LSTM hidden state across episode steps
3. Collect sequences of transitions (unrolls)
4. Send completed unrolls to learner via queue
5. Periodically synchronize network weights from learner

Each actor has a rank that determines its exploration strategy (rank 0 most explorative, rank N-1 most exploitative).

**Key parameters:**

| Parameter | Atari Default | Classic Default | Description |
|-----------|---------------|-----------------|-------------|
| `num_actors` | 16 | 16 | Number of parallel actors |
| `actor_update_interval` | 400 | 100 | Steps between weight synchronization |

**Actor workflow:**

```mermaid
graph TB
    Init["Initialize:<br/>- Local network copy<br/>- LSTM hidden state<br/>- Step counter"]
    
    Sync{"Step counter %<br/>actor_update_interval<br/>== 0?"}
    LoadWeights["Load weights from<br/>shared_params dict"]
    
    GetState["Get observation s_t"]
    Forward["Network forward:<br/>input (s_t, a_tm1, r_t, hidden_s)<br/>output (q_values, new_hidden_s)"]
    SelectAction["Select action<br/>(epsilon-greedy based on rank)"]
    Execute["Execute action in environment"]
    StoreTransition["Store (s_t, a_t, r_t, done) in buffer"]
    UpdateHidden["Update LSTM hidden state"]
    
    CheckUnroll{"Unroll complete?<br/>(length == unroll_length)"}
    AddOverlap["Add burn_in steps<br/>from previous unroll"]
    SendQueue["Send unroll sequence<br/>to data_queue"]
    
    ResetCheck{"Episode done?"}
    ResetHidden["Reset LSTM hidden state"]
    Continue["Continue episode"]
    
    Init --> Sync
    Sync -->|"Yes"| LoadWeights
    Sync -->|"No"| GetState
    LoadWeights --> GetState
    
    GetState --> Forward
    Forward --> SelectAction
    SelectAction --> Execute
    Execute --> StoreTransition
    StoreTransition --> UpdateHidden
    UpdateHidden --> CheckUnroll
    
    CheckUnroll -->|"No"| ResetCheck
    CheckUnroll -->|"Yes"| AddOverlap
    AddOverlap --> SendQueue
    SendQueue --> ResetCheck
    
    ResetCheck -->|"Yes"| ResetHidden
    ResetCheck -->|"No"| Continue
    ResetHidden --> Sync
    Continue --> Sync
```

**Sources:** [deep_rl_zoo/r2d2/run_atari.py:238-253](), [deep_rl_zoo/r2d2/run_classic.py:198-213]()

## Sequence-Based Replay System

### Unroll Structure and Burn-in Mechanism

R2D2 stores sequences (unrolls) rather than individual transitions. Each unroll consists of a burn-in period followed by the learning sequence.

```mermaid
graph TB
    subgraph "Unroll Structure"
        direction LR
        
        subgraph "Burn-in Period"
            B1["Step 1"]
            B2["Step 2"]
            Bdots["..."]
            B40["Step 40"]
        end
        
        subgraph "Learning Sequence"
            L1["Step 41"]
            L2["Step 42"]
            Ldots["..."]
            L120["Step 120"]
        end
        
        B1 --> B2 --> Bdots --> B40
        B40 --> L1 --> L2 --> Ldots --> L120
    end
    
    Purpose1["Burn-in Purpose:<br/>Initialize LSTM hidden state<br/>No gradients computed"]
    Purpose2["Learning Purpose:<br/>Compute TD errors and losses<br/>Update network parameters"]
    
    B40 -.-> Purpose1
    L120 -.-> Purpose2
```

**Unroll composition:**
- Total length = `burn_in + unroll_length` steps
- Consecutive unrolls overlap by `burn_in` steps
- Burn-in steps: Used only to initialize LSTM state, no learning
- Learning steps: Used for computing TD targets and losses

**Example (Atari):**
- `burn_in = 40`, `unroll_length = 80`
- Total stored sequence: 120 steps
- First 40 steps warm up LSTM
- Last 80 steps used for Q-learning updates

**Sources:** [deep_rl_zoo/r2d2/run_atari.py:60-66](), [deep_rl_zoo/r2d2/run_classic.py:59-65]()

### Prioritized Sequence Replay

R2D2 uses prioritized experience replay at the sequence level, where priorities are computed from TD errors within each sequence.

**Priority computation:**

```
priority_eta = 0.9  # Mix max and mean

For each sequence:
    td_errors = |Q(s,a) - target_q|  # TD errors for all steps in sequence
    max_error = max(td_errors)
    mean_error = mean(td_errors)
    
    # Priority is mixture of max and mean
    priority = priority_eta * max_error + (1 - priority_eta) * mean_error
```

This mixed priority scheme balances between:
- **Max error:** Ensures high-error steps are revisited
- **Mean error:** Considers overall sequence difficulty

**Replay buffer configuration:**

```mermaid
graph LR
    subgraph "PrioritizedReplay Configuration"
        Cap["capacity<br/>(# of unrolls)"]
        Struct["structure<br/>TransitionStructure"]
        PrioExp["priority_exponent<br/>α = 0.9"]
        ISExp["importance_sampling_exponent<br/>β = 0.6"]
        TimeM["time_major=True<br/>(time, batch, ...)"]
        Encoder["encoder<br/>compress_array"]
        Decoder["decoder<br/>uncompress_array"]
    end
```

| Parameter | Value | Description |
|-----------|-------|-------------|
| `capacity` | 20000 (Atari), 10000 (Classic) | Max unrolls in buffer |
| `priority_exponent` | 0.9 | Exponent α for priority sampling |
| `importance_sampling_exponent` | 0.6 | Exponent β for IS weights |
| `normalize_weights` | True | Normalize IS weights by max |
| `time_major` | True | Store sequences as (time, batch, ...) |

**Sources:** [deep_rl_zoo/r2d2/run_atari.py:69-74](), [deep_rl_zoo/r2d2/run_atari.py:187-197](), [deep_rl_zoo/r2d2/run_classic.py:149-157]()

### State Compression (Atari Only)

For Atari environments, R2D2 compresses states before storing in replay to reduce memory usage:

```python
# Encoder: compress before storing
def encoder(transition):
    return transition._replace(
        s_t=replay_lib.compress_array(transition.s_t),
    )

# Decoder: uncompress when sampling
def decoder(transition):
    return transition._replace(
        s_t=replay_lib.uncompress_array(transition.s_t),
    )
```

This compression is transparent to the learning algorithm and significantly reduces RAM requirements for large replay buffers.

**Sources:** [deep_rl_zoo/r2d2/run_atari.py:49](), [deep_rl_zoo/r2d2/run_atari.py:172-186]()

## Distributed Training Flow

### Complete Data Flow Diagram

```mermaid
graph TB
    subgraph "Actor 0...N-1 (Parallel)"
        ActorStep["1. Environment step:<br/>s_t, a_tm1, r_t → Environment"]
        ActorForward["2. Network forward:<br/>(s_t, a_tm1, r_t, hidden) → (Q, hidden')"]
        ActorSelect["3. Action selection:<br/>ε-greedy based on rank"]
        ActorStore["4. Store transition"]
        ActorCheck{"Unroll complete?"}
        ActorQueue["5. Send to data_queue"]
        ActorSync{"Sync time?"}
        ActorLoad["6. Load weights from<br/>shared_params"]
    end
    
    subgraph "Learner (Single Process)"
        LearnerRecv["7. Receive unrolls<br/>from data_queue"]
        LearnerAdd["8. Add to PrioritizedReplay"]
        LearnerCheck{"Replay size ><br/>min_replay_size?"}
        LearnerSample["9. Sample batch of sequences"]
        LearnerBurnIn["10. Burn-in phase:<br/>Process first burn_in steps"]
        LearnerForward["11. Learning phase:<br/>Process remaining steps"]
        LearnerTarget["12. Compute n-step targets<br/>with value rescaling"]
        LearnerLoss["13. Compute Q-learning loss"]
        LearnerBackward["14. Backward + optimizer step"]
        LearnerPrio["15. Update sequence priorities"]
        LearnerTargetNet{"Update target<br/>network?"}
        LearnerUpdateTarget["16. Copy weights to target"]
        LearnerShare["17. Copy weights to<br/>shared_params"]
    end
    
    ActorStep --> ActorForward
    ActorForward --> ActorSelect
    ActorSelect --> ActorStep
    ActorSelect --> ActorStore
    ActorStore --> ActorCheck
    ActorCheck -->|"Yes"| ActorQueue
    ActorCheck -->|"No"| ActorSync
    ActorQueue --> ActorSync
    ActorSync -->|"Yes"| ActorLoad
    ActorSync -->|"No"| ActorStep
    ActorLoad --> ActorStep
    
    ActorQueue -.->|"multiprocessing.Queue"| LearnerRecv
    
    LearnerRecv --> LearnerAdd
    LearnerAdd --> LearnerCheck
    LearnerCheck -->|"No"| LearnerRecv
    LearnerCheck -->|"Yes"| LearnerSample
    LearnerSample --> LearnerBurnIn
    LearnerBurnIn --> LearnerForward
    LearnerForward --> LearnerTarget
    LearnerTarget --> LearnerLoss
    LearnerLoss --> LearnerBackward
    LearnerBackward --> LearnerPrio
    LearnerPrio --> LearnerTargetNet
    LearnerTargetNet -->|"Yes"| LearnerUpdateTarget
    LearnerTargetNet -->|"No"| LearnerShare
    LearnerUpdateTarget --> LearnerShare
    LearnerShare --> LearnerSample
    
    LearnerShare -.->|"manager.dict()"| ActorLoad
```

**Sources:** [deep_rl_zoo/r2d2/run_atari.py:199-225](), [deep_rl_zoo/r2d2/run_atari.py:238-253]()

### Parameter Synchronization

Network weights flow from learner to actors through a shared dictionary:

```python
# In main process
manager = multiprocessing.Manager()
shared_params = manager.dict({'network': None})

# Learner updates shared_params after each learning step
learner.shared_params['network'] = network.state_dict()

# Actors periodically load from shared_params
if step_counter % actor_update_interval == 0:
    network.load_state_dict(shared_params['network'])
```

This asynchronous synchronization allows actors to continue collecting data while the learner updates the network, improving throughput.

**Sources:** [deep_rl_zoo/r2d2/run_atari.py:203-206](), [deep_rl_zoo/r2d2/run_atari.py:224](), [deep_rl_zoo/r2d2/run_atari.py:250]()

## Key Features

### N-Step Returns with Value Rescaling

R2D2 uses n-step TD targets with invertible value rescaling for stability:

```
# N-step return (n=5 default)
G_t = r_t + γ r_{t+1} + γ² r_{t+2} + ... + γ^{n-1} r_{t+n-1} + γ^n max_a Q_target(s_{t+n}, a)

# Value rescaling (prevents large Q-values)
h(x) = sign(x) * (√(|x| + 1) - 1) + ε * x

# Rescaled target
target = h(G_t)

# Loss
loss = (Q(s_t, a_t) - target)²
```

The rescaling parameter `rescale_epsilon = 0.001` controls the degree of rescaling.

**Sources:** [deep_rl_zoo/r2d2/run_atari.py:74-75]()

### Actor Exploration Strategy

Actors use rank-based epsilon-greedy exploration:

```
For actor with rank i out of N actors:
    epsilon_i = function(i, N)  # Rank 0 most explorative, rank N-1 most exploitative
    
    With probability epsilon_i:
        action = random
    Otherwise:
        action = argmax Q(s, a)
```

This diversity in exploration strategies improves overall data quality.

**Sources:** [deep_rl_zoo/r2d2/run_atari.py:236-237]()

### GPU Distribution

Actors can be distributed across available GPUs for efficient parallel execution:

```python
if torch.cuda.is_available() and FLAGS.actors_on_gpu:
    num_gpus = torch.cuda.device_count()
    actor_devices = [torch.device(f'cuda:{i % num_gpus}') for i in range(num_actors)]
```

This evenly distributes actors across all available GPUs, enabling efficient parallel data collection.

**Sources:** [deep_rl_zoo/r2d2/run_atari.py:231-234](), [deep_rl_zoo/r2d2/run_classic.py:190-194]()

## Training Configurations

### Atari Configuration

Default hyperparameters for Atari games:

```python
environment_frame_skip = 4
environment_frame_stack = 1  # Must be 1 for R2D2
num_actors = 16
replay_capacity = 20000  # unrolls
min_replay_size = 1000  # unrolls
learning_rate = 0.0001
discount = 0.997
unroll_length = 80
burn_in = 40
batch_size = 32
n_step = 5
priority_exponent = 0.9
importance_sampling_exponent = 0.6
priority_eta = 0.9
rescale_epsilon = 0.001
target_net_update_interval = 1500
actor_update_interval = 400
max_grad_norm = 40.0
eval_exploration_epsilon = 0.01
```

**Sources:** [deep_rl_zoo/r2d2/run_atari.py:44-91]()

### Classic Control Configuration

Default hyperparameters for classic control tasks:

```python
num_actors = 16
replay_capacity = 10000  # unrolls
min_replay_size = 1000  # unrolls
learning_rate = 0.0005
discount = 0.997
unroll_length = 15
burn_in = 0  # No burn-in for classic control
batch_size = 32
n_step = 5
priority_exponent = 0.9
importance_sampling_exponent = 0.6
priority_eta = 0.9
rescale_epsilon = 0.001
target_net_update_interval = 100
actor_update_interval = 100
max_grad_norm = 0.5
eval_exploration_epsilon = 0.01
```

**Notable differences:**
- Shorter unroll length (15 vs 80)
- No burn-in period (0 vs 40)
- More frequent updates (100 vs 400/1500)
- Lower gradient clipping (0.5 vs 40.0)
- Smaller replay capacity (10000 vs 20000)

**Sources:** [deep_rl_zoo/r2d2/run_classic.py:44-95]()

## Entry Points and Execution

### Training Scripts

R2D2 provides two main entry points:

```mermaid
graph TB
    subgraph "Entry Points"
        Atari["run_atari.py<br/>Atari environments"]
        Classic["run_classic.py<br/>Classic control tasks"]
    end
    
    subgraph "Setup"
        EnvBuilder["environment_builder()"]
        NetAtari["R2d2DqnConvNet"]
        NetClassic["R2d2DqnMlpNet"]
        Optimizer["torch.optim.Adam"]
        Replay["PrioritizedReplay"]
    end
    
    subgraph "Agent Creation"
        Learner["agent.Learner"]
        Actors["agent.Actor × num_actors"]
        EvalAgent["greedy_actors.R2d2EpsilonGreedyActor"]
    end
    
    subgraph "Communication"
        Queue["multiprocessing.Queue"]
        SharedDict["manager.dict()"]
    end
    
    subgraph "Execution"
        MainLoop["main_loop.run_parallel_training_iterations()"]
        Checkpoint["PyTorchCheckpoint"]
    end
    
    Atari --> EnvBuilder
    Classic --> EnvBuilder
    
    Atari --> NetAtari
    Classic --> NetClassic
    
    NetAtari --> Optimizer
    NetClassic --> Optimizer
    
    EnvBuilder --> Replay
    Optimizer --> Replay
    
    Replay --> Learner
    NetAtari --> Learner
    NetClassic --> Learner
    
    Learner --> Queue
    Learner --> SharedDict
    
    Queue --> Actors
    SharedDict --> Actors
    NetAtari --> Actors
    NetClassic --> Actors
    
    NetAtari --> EvalAgent
    NetClassic --> EvalAgent
    
    Learner --> MainLoop
    Actors --> MainLoop
    EvalAgent --> MainLoop
    MainLoop --> Checkpoint
```

**Command-line execution:**

```bash
# Atari training
python -m deep_rl_zoo.r2d2.run_atari \
    --environment_name=Pong \
    --num_actors=16 \
    --num_iterations=100

# Classic control training
python -m deep_rl_zoo.r2d2.run_classic \
    --environment_name=CartPole-v1 \
    --num_actors=16 \
    --num_iterations=2
```

**Sources:** [deep_rl_zoo/r2d2/run_atari.py:107-289](), [deep_rl_zoo/r2d2/run_classic.py:98-249]()

### Evaluation

Evaluation uses a specialized greedy actor:

```python
eval_agent = greedy_actors.R2d2EpsilonGreedyActor(
    network=network,
    exploration_epsilon=0.01,  # Small epsilon for near-greedy evaluation
    random_state=random_state,
    device=runtime_device,
)
```

The evaluation agent:
- Uses the same network as learner
- Maintains LSTM hidden state across episode
- Uses fixed low epsilon (0.01) for exploration
- Resets hidden state at episode boundaries

**Sources:** [deep_rl_zoo/r2d2/run_atari.py:256-261](), [deep_rl_zoo/r2d2/run_classic.py:216-221]()

## Checkpointing and Model Management

R2D2 uses the standard checkpoint system:

```python
checkpoint = PyTorchCheckpoint(
    environment_name=FLAGS.environment_name,
    agent_name='R2D2',
    save_dir=FLAGS.checkpoint_dir
)
checkpoint.register_pair(('network', network))
```

The checkpoint saves and restores:
- Network parameters (Q-network with LSTM)
- Optimizer state
- Training iteration number

Note: LSTM hidden states are not saved (they are ephemeral during episodes). Replay buffer contents are also not saved.

**Sources:** [deep_rl_zoo/r2d2/run_atari.py:264-265](), [deep_rl_zoo/r2d2/run_classic.py:224-225]()

## Comparison with Related Algorithms

| Feature | DQN | DRQN | R2D2 |
|---------|-----|------|------|
| **Recurrence** | ✗ | ✓ LSTM | ✓ LSTM + burn-in |
| **Distributed** | ✗ | ✗ | ✓ Multi-actor |
| **Replay Type** | Uniform/Prioritized | Uniform | Prioritized sequences |
| **Value Rescaling** | ✗ | ✗ | ✓ Invertible h(x) |
| **Storage Unit** | Transitions | Sequences | Sequences with overlap |
| **Priority** | Per-transition | Per-sequence | Mixed max/mean |
| **Target Network** | ✓ | ✓ | ✓ |
| **N-Step** | Optional | Optional | ✓ (n=5) |

**Key advantages over DRQN:**
1. Burn-in mechanism stabilizes LSTM training
2. Distributed actors improve sample efficiency
3. Mixed priority better handles sequence importance
4. Value rescaling prevents Q-value explosion

For DRQN details, see [DRQN](#3.2.1). For distributed architecture, see [Parallel Training](#2.3.2).

**Sources:** [deep_rl_zoo/r2d2/run_atari.py:1-289](), [deep_rl_zoo/r2d2/run_classic.py:1-249]()

---


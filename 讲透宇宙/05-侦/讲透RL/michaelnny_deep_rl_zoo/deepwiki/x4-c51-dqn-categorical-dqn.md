<!-- source: DeepWiki mcp.deepwiki.com · repo michaelnny/deep_rl_zoo · extra page C51 DQN (Categorical DQN) · fetched 2026-12-07 -->

# C51 DQN (Categorical DQN)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_rl_zoo/c51_dqn/run_atari.py](deep_rl_zoo/c51_dqn/run_atari.py)
- [deep_rl_zoo/dqn/run_atari.py](deep_rl_zoo/dqn/run_atari.py)
- [deep_rl_zoo/drqn/run_atari.py](deep_rl_zoo/drqn/run_atari.py)

</details>



## Purpose and Scope

This document describes the C51 DQN (Categorical DQN) implementation, a distributional reinforcement learning algorithm that models the full distribution of returns rather than just their expected values. C51 DQN represents the return distribution using a discrete categorical distribution with a fixed support of atoms.

This page covers the C51-specific implementation details including the categorical distribution representation, network architecture, and training pipeline. For the foundational DQN algorithm, see [DQN Implementation](#3.1.1). For other distributional RL methods that use different distribution representations, see [QR-DQN](#3.3.2) and [IQN](#3.3.3).

**Sources:** [deep_rl_zoo/c51_dqn/run_atari.py:15-18]()

## Algorithm Overview

C51 DQN extends standard DQN by modeling the full distribution of returns instead of just the expected Q-value. Where traditional DQN learns Q(s,a) = E[Z(s,a)], C51 learns the full random variable Z(s,a) representing the distribution of possible returns.

The key innovation is representing this distribution using a categorical distribution with a fixed number of atoms spanning a support range [v_min, v_max]. This allows the agent to capture the inherent stochasticity and multimodality in return distributions, leading to more robust value estimation.

### Comparison: Standard DQN vs C51 DQN

| Aspect | Standard DQN | C51 DQN |
|--------|--------------|---------|
| Value Representation | Single scalar Q(s,a) | Distribution Z(s,a) with N atoms |
| Network Output | Q-values per action | Probability distribution per action |
| Loss Function | MSE/Huber on Q-values | Cross-entropy on distributions |
| Bellman Update | Point estimate: r + γ max_a' Q(s',a') | Distributional: r + γZ(s',a') projected onto support |
| Replay Type | Uniform or Prioritized | Prioritized (in this implementation) |

**Sources:** [deep_rl_zoo/c51_dqn/run_atari.py:15-18](), [deep_rl_zoo/dqn/run_atari.py:15-18]()

## Categorical Distribution Representation

### Support and Atoms

C51 uses a fixed support of N evenly-spaced atoms to discretize the value distribution. The support is defined by three hyperparameters:

- **num_atoms** (N): Number of discrete support points (default: 51)
- **v_min**: Minimum value in the support (default: -10.0)
- **v_max**: Maximum value in the support (default: 10.0)

The atoms are evenly distributed: `atoms = linspace(v_min, v_max, num_atoms)`.

```mermaid
graph TD
    Support["Support Range [v_min, v_max]"]
    Atoms["Atoms (51 points)<br/>z₀, z₁, ..., z₅₀"]
    Probabilities["Probability Distribution<br/>p₀, p₁, ..., p₅₀<br/>Σpᵢ = 1"]
    
    QValue["Expected Q-value<br/>Q(s,a) = Σᵢ zᵢ × pᵢ"]
    
    Support --> Atoms
    Atoms --> Probabilities
    Probabilities --> QValue
    
    Note["For each action:<br/>- Network outputs logits over atoms<br/>- Softmax gives probabilities<br/>- Atoms are fixed, probabilities learned"]
    
    Probabilities -.-> Note
```

**Diagram: Categorical Distribution Representation**

**Sources:** [deep_rl_zoo/c51_dqn/run_atari.py:62-64](), [deep_rl_zoo/c51_dqn/run_atari.py:137]()

### Network Output Structure

The C51 network outputs logits over atoms for each action, rather than scalar Q-values:

```mermaid
graph LR
    State["State Input<br/>(4, 84, 84)"]
    Network["C51DqnConvNet"]
    Logits["q_logits<br/>(batch, actions, atoms)"]
    Probs["Probabilities<br/>softmax over atoms"]
    QVals["q_values<br/>(batch, actions)<br/>weighted sum"]
    
    State --> Network
    Network --> Logits
    Logits --> Probs
    Logits --> QVals
    
    Note["Output shape:<br/>q_logits: (1, 18, 51)<br/>q_values: (1, 18)"]
    
    Network -.-> Note
```

**Diagram: C51 Network Output Structure**

**Sources:** [deep_rl_zoo/c51_dqn/run_atari.py:139-146]()

## Network Architecture

### C51DqnConvNet

The C51-specific network is implemented in `C51DqnConvNet`, which extends the standard DQN architecture to output distributions.

```mermaid
graph TD
    Input["Input State<br/>(batch, 4, 84, 84)"]
    
    CNN["NatureCnnBackboneNet<br/>3 Conv layers + flatten"]
    
    Features["Feature Vector<br/>(batch, 3136)"]
    
    QLogits["Linear Layer<br/>output: (actions × atoms)"]
    
    Reshape["Reshape<br/>(batch, actions, atoms)"]
    
    Softmax["Softmax over atoms<br/>dim=-1"]
    
    Atoms["Multiply by atom values<br/>Sum over atoms"]
    
    Output["NetworkOutput:<br/>- q_logits: (batch, actions, atoms)<br/>- q_values: (batch, actions)"]
    
    Input --> CNN
    CNN --> Features
    Features --> QLogits
    QLogits --> Reshape
    Reshape --> Softmax
    Reshape --> Atoms
    Softmax -.-> Output
    Atoms --> Output
```

**Diagram: C51DqnConvNet Architecture**

The network is instantiated with the atoms tensor passed as a parameter, which is stored and used for computing expected Q-values from the distribution.

**Sources:** [deep_rl_zoo/c51_dqn/run_atari.py:26](), [deep_rl_zoo/c51_dqn/run_atari.py:139-146]()

## Agent Implementation

### C51Dqn Agent

The `C51Dqn` agent class implements the core distributional learning algorithm. It follows a similar structure to standard DQN but with distributional updates.

```mermaid
graph TB
    Agent["agent.C51Dqn"]
    
    subgraph "Components"
        Network["network: C51DqnConvNet<br/>Main network"]
        TargetNet["target_network: C51DqnConvNet<br/>Periodically synced"]
        Optimizer["optimizer: Adam"]
        Replay["replay: PrioritizedReplay"]
        Accumulator["transition_accumulator:<br/>TransitionAccumulator"]
        Atoms["atoms: Tensor<br/>Fixed support values"]
    end
    
    subgraph "Key Methods"
        Step["step(timestep, is_training)<br/>Select action via ε-greedy"]
        Reset["reset()<br/>Clear episode state"]
        Learn["_learn()<br/>Sample batch, compute loss"]
        ProjectDist["_project_distribution()<br/>Bellman distributional update"]
    end
    
    Agent --> Network
    Agent --> TargetNet
    Agent --> Optimizer
    Agent --> Replay
    Agent --> Accumulator
    Agent --> Atoms
    
    Agent --> Step
    Agent --> Reset
    Agent --> Learn
    Agent --> ProjectDist
    
    Learn --> ProjectDist
```

**Diagram: C51Dqn Agent Architecture**

**Sources:** [deep_rl_zoo/c51_dqn/run_atari.py:27](), [deep_rl_zoo/c51_dqn/run_atari.py:195-212]()

### Key Agent Parameters

The agent is configured with the following key parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `atoms` | linspace(-10, 10, 51) | Fixed support for categorical distribution |
| `batch_size` | 32 | Mini-batch size for learning |
| `min_replay_size` | 50,000 | Minimum transitions before learning |
| `learn_interval` | 4 | Steps between network updates |
| `target_net_update_interval` | 2,500 | Updates between target network syncs |
| `discount` | 0.99 | Discount factor γ |
| `clip_grad` | True | Enable gradient clipping |
| `max_grad_norm` | 10.0 | Maximum gradient norm |

**Sources:** [deep_rl_zoo/c51_dqn/run_atari.py:195-212]()

## Training Pipeline

### Training Script Flow

The training pipeline for C51 DQN follows the standard single-threaded training pattern used by value-based algorithms.

```mermaid
graph TD
    Main["main() function<br/>run_atari.py"]
    
    EnvSetup["Create Atari Environment<br/>gym_env.create_atari_environment<br/>84x84, 4-frame stack"]
    
    NetSetup["Initialize C51DqnConvNet<br/>atoms = linspace(v_min, v_max, num_atoms)"]
    
    ReplaySetup["Create PrioritizedReplay<br/>capacity=1M<br/>priority_exponent=0.6"]
    
    AgentSetup["Create C51Dqn Agent<br/>network, optimizer, replay, atoms"]
    
    EvalSetup["Create EpsilonGreedyActor<br/>for evaluation"]
    
    Schedule["Create LinearSchedule<br/>ε: 1.0 → 0.01 over 1M steps"]
    
    MainLoop["main_loop.run_single_thread_training_iterations<br/>- num_iterations: 100<br/>- num_train_steps: 500K per iter<br/>- num_eval_steps: 20K per iter"]
    
    Main --> EnvSetup
    EnvSetup --> NetSetup
    NetSetup --> ReplaySetup
    ReplaySetup --> AgentSetup
    AgentSetup --> EvalSetup
    AgentSetup --> Schedule
    EvalSetup --> MainLoop
    Schedule --> MainLoop
```

**Diagram: C51 Training Pipeline Setup**

**Sources:** [deep_rl_zoo/c51_dqn/run_atari.py:95-243]()

### Agent Step Cycle with Distributional Learning

```mermaid
graph TD
    Observe["Observe state s_t"]
    
    Forward["Forward pass<br/>network(s_t) → distributions"]
    
    ComputeQ["Compute Q-values<br/>Q(s,a) = Σᵢ zᵢ × pᵢ"]
    
    SelectAction["ε-greedy action selection<br/>based on Q-values"]
    
    Execute["Execute action a_t<br/>Receive r_t, s_t+1, done"]
    
    Store["Store transition<br/>in PrioritizedReplay"]
    
    CheckLearn{"Time to learn?<br/>(every 4 steps,<br/>replay size ≥ 50K)"}
    
    Sample["Sample batch<br/>with priorities"]
    
    TargetForward["Target network forward<br/>target_network(s_t+1)"]
    
    SelectTargetAction["Select greedy action<br/>from target Q-values"]
    
    ProjectBellman["Project distributional Bellman:<br/>Φ(r + γZ(s',a'))<br/>onto support"]
    
    ComputeLoss["Cross-entropy loss<br/>between projected and<br/>current distributions"]
    
    Backward["Backpropagation<br/>+ gradient clipping"]
    
    UpdatePriorities["Update priorities<br/>based on TD-error"]
    
    UpdateTarget{"Update target?<br/>(every 2500 updates)"}
    
    SyncTarget["Sync target network<br/>θ_target ← θ_online"]
    
    Observe --> Forward
    Forward --> ComputeQ
    ComputeQ --> SelectAction
    SelectAction --> Execute
    Execute --> Store
    Store --> CheckLearn
    
    CheckLearn -->|Yes| Sample
    CheckLearn -->|No| Observe
    
    Sample --> TargetForward
    TargetForward --> SelectTargetAction
    SelectTargetAction --> ProjectBellman
    ProjectBellman --> ComputeLoss
    ComputeLoss --> Backward
    Backward --> UpdatePriorities
    UpdatePriorities --> UpdateTarget
    
    UpdateTarget -->|Yes| SyncTarget
    UpdateTarget -->|No| Observe
    SyncTarget --> Observe
```

**Diagram: C51 Agent Step and Learning Cycle**

**Sources:** [deep_rl_zoo/c51_dqn/run_atari.py:195-212]()

## Prioritized Experience Replay

C51 DQN uses prioritized experience replay by default, unlike standard DQN which typically uses uniform replay. This helps the agent focus on the most informative transitions.

### Replay Configuration

```mermaid
graph LR
    Replay["PrioritizedReplay"]
    
    subgraph "Configuration"
        Capacity["capacity: 1,000,000"]
        PriorityExp["priority_exponent: 0.6<br/>(α in paper)"]
        ImportanceExp["importance_sampling_exponent<br/>0.4 → 1.0 (β schedule)"]
        Normalize["normalize_weights: True"]
    end
    
    subgraph "State Compression"
        Encoder["encoder: compress_array<br/>PNG compression for states"]
        Decoder["decoder: uncompress_array<br/>Decompression on sampling"]
    end
    
    Replay --> Capacity
    Replay --> PriorityExp
    Replay --> ImportanceExp
    Replay --> Normalize
    Replay --> Encoder
    Replay --> Decoder
```

**Diagram: Prioritized Replay Configuration for C51**

The importance sampling exponent β is linearly annealed from 0.4 to 1.0 over the course of training to correct for the bias introduced by prioritized sampling.

**Sources:** [deep_rl_zoo/c51_dqn/run_atari.py:57-61](), [deep_rl_zoo/c51_dqn/run_atari.py:158-192]()

## Key Hyperparameters

### Distribution Parameters

The choice of support range and number of atoms significantly impacts C51's performance:

```mermaid
graph TD
    Params["Distribution Hyperparameters"]
    
    NumAtoms["num_atoms: 51<br/>More atoms = finer granularity<br/>But increased computation"]
    
    VMin["v_min: -10.0<br/>Must cover minimum expected return<br/>Too narrow loses information"]
    
    VMax["v_max: 10.0<br/>Must cover maximum expected return<br/>Too wide spreads probability thin"]
    
    Params --> NumAtoms
    Params --> VMin
    Params --> VMax
    
    Note["Choice depends on:<br/>- Reward scale<br/>- Discount factor<br/>- Episode length<br/>Common range for Atari: [-10, 10]"]
    
    Params -.-> Note
```

**Diagram: C51 Distribution Hyperparameters**

**Sources:** [deep_rl_zoo/c51_dqn/run_atari.py:62-64]()

### Training Hyperparameters Comparison

| Hyperparameter | C51 DQN | Standard DQN | Notes |
|----------------|---------|--------------|-------|
| Learning rate | 0.00025 | 0.00025 | Same as DQN |
| Batch size | 32 | 32 | Same as DQN |
| Replay capacity | 1M | 1M | Same as DQN |
| Min replay size | 50K | 50K | Same as DQN |
| Target update interval | 2,500 updates | 2,500 updates | Same as DQN |
| Learn interval | 4 steps | 4 steps | Same as DQN |
| Gradient clipping | On (max=10) | Off | C51 uses clipping |
| Replay type | Prioritized | Uniform | C51 uses prioritized |
| Exploration ε | 1.0 → 0.01 | 1.0 → 0.01 | Same schedule |

**Sources:** [deep_rl_zoo/c51_dqn/run_atari.py:42-82](), [deep_rl_zoo/dqn/run_atari.py:42-71]()

## Integration with Training Infrastructure

### Single-Thread Training Mode

C51 DQN uses the single-threaded training mode via `main_loop.run_single_thread_training_iterations`, which alternates between training and evaluation phases.

```mermaid
graph LR
    RunAtari["run_atari.py"]
    
    MainLoop["main_loop.run_single_thread_training_iterations"]
    
    subgraph "Training Phase"
        TrainAgent["train_agent.step(timestep, is_training=True)"]
        LearnUpdate["Periodic learning updates"]
        StoreTransitions["Store in PrioritizedReplay"]
    end
    
    subgraph "Evaluation Phase"
        EvalAgent["eval_agent.step(timestep, is_training=False)"]
        GreedyPolicy["EpsilonGreedyActor<br/>ε=0.01 fixed"]
        NoLearning["No learning, only acting"]
    end
    
    subgraph "Monitoring"
        TensorBoard["TensorBoard logging"]
        CSV["CSV results file"]
        Checkpoint["PyTorchCheckpoint<br/>Save/load network"]
    end
    
    RunAtari --> MainLoop
    MainLoop --> TrainAgent
    MainLoop --> EvalAgent
    
    TrainAgent --> LearnUpdate
    TrainAgent --> StoreTransitions
    
    EvalAgent --> GreedyPolicy
    EvalAgent --> NoLearning
    
    MainLoop --> TensorBoard
    MainLoop --> CSV
    MainLoop --> Checkpoint
```

**Diagram: C51 Integration with Training Infrastructure**

**Sources:** [deep_rl_zoo/c51_dqn/run_atari.py:230-243]()

### Greedy Evaluation Actor

For evaluation, C51 uses `greedy_actors.EpsilonGreedyActor` with a small fixed exploration rate:

```mermaid
graph TD
    EvalActor["EpsilonGreedyActor"]
    
    Network["Shared C51DqnConvNet<br/>from training"]
    
    Epsilon["exploration_epsilon: 0.01<br/>Fixed (not scheduled)"]
    
    Step["step(timestep, is_training=False)"]
    
    Forward["Forward pass → Q-values"]
    
    Action["Select action:<br/>random with prob ε<br/>greedy otherwise"]
    
    EvalActor --> Network
    EvalActor --> Epsilon
    EvalActor --> Step
    
    Step --> Forward
    Forward --> Action
    
    Note["No learning during evaluation<br/>Only action selection<br/>Shares weights with training network"]
    
    EvalActor -.-> Note
```

**Diagram: C51 Evaluation Actor**

**Sources:** [deep_rl_zoo/c51_dqn/run_atari.py:215-221]()

## File Structure

The C51 DQN implementation is organized as follows:

| File Path | Purpose |
|-----------|---------|
| `deep_rl_zoo/c51_dqn/run_atari.py` | Main training script for Atari environments |
| `deep_rl_zoo/c51_dqn/agent.py` | C51Dqn agent implementation |
| `deep_rl_zoo/networks/value.py` | C51DqnConvNet network architecture |
| `deep_rl_zoo/replay.py` | PrioritizedReplay implementation |
| `deep_rl_zoo/main_loop.py` | Training loop orchestration |
| `deep_rl_zoo/gym_env.py` | Environment creation and preprocessing |
| `deep_rl_zoo/greedy_actors.py` | EpsilonGreedyActor for evaluation |

**Sources:** [deep_rl_zoo/c51_dqn/run_atari.py:1-247]()

## Summary

C51 DQN represents a significant advancement over standard DQN by modeling the full distribution of returns rather than just expected values. Key characteristics:

- **Distributional representation**: Uses 51 atoms to discretize return distributions
- **Categorical distribution**: Fixed support with learned probabilities
- **Prioritized replay**: Focuses learning on high-TD-error transitions
- **Cross-entropy loss**: Trains on distributional Bellman projection
- **Single-threaded training**: Uses the standard sequential training loop
- **Same exploration**: ε-greedy with linear annealing as standard DQN

The distributional approach enables C51 to better handle the inherent uncertainty in returns, leading to more robust value estimates and improved performance on Atari games.

**Sources:** [deep_rl_zoo/c51_dqn/run_atari.py:1-247]()

---


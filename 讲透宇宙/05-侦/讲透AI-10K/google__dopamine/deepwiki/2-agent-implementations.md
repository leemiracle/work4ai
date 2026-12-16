<!-- source: DeepWiki mcp.deepwiki.com · repo google/dopamine · page 2 Agent Implementations · fetched 2026-11-19 -->

# Agent Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dopamine/discrete_domains/run_experiment.py](dopamine/discrete_domains/run_experiment.py)
- [dopamine/jax/agents/dqn/dqn_agent.py](dopamine/jax/agents/dqn/dqn_agent.py)
- [dopamine/jax/agents/implicit_quantile/implicit_quantile_agent.py](dopamine/jax/agents/implicit_quantile/implicit_quantile_agent.py)
- [dopamine/jax/agents/quantile/quantile_agent.py](dopamine/jax/agents/quantile/quantile_agent.py)
- [dopamine/jax/agents/rainbow/rainbow_agent.py](dopamine/jax/agents/rainbow/rainbow_agent.py)
- [dopamine/jax/networks.py](dopamine/jax/networks.py)
- [tests/dopamine/jax/agents/dqn/dqn_agent_test.py](tests/dopamine/jax/agents/dqn/dqn_agent_test.py)
- [tests/dopamine/jax/agents/implicit_quantile/implicit_quantile_agent_test.py](tests/dopamine/jax/agents/implicit_quantile/implicit_quantile_agent_test.py)
- [tests/dopamine/jax/agents/quantile/quantile_agent_test.py](tests/dopamine/jax/agents/quantile/quantile_agent_test.py)
- [tests/dopamine/jax/agents/rainbow/rainbow_agent_test.py](tests/dopamine/jax/agents/rainbow/rainbow_agent_test.py)

</details>



This page provides an overview of the reinforcement learning agent implementations in the Dopamine framework. Dopamine implements several state-of-the-art value-based RL algorithms, primarily focused on discrete action domains with JAX-based implementations. For information about running experiments with these agents, see [Experiment Running](#4).

## Agent Architecture Overview

Dopamine agents follow a common architecture pattern, with DQN serving as the base agent from which more complex agents inherit. All agents implement standard reinforcement learning operations such as observing states, selecting actions, storing transitions, and learning from experience.

```mermaid
graph TD
    subgraph "Agent Inheritance Hierarchy"
        JaxDQNAgent["JaxDQNAgent (Base)"]
        JaxRainbowAgent["JaxRainbowAgent"]
        JaxQuantileAgent["JaxQuantileAgent"]
        JaxImplicitAgent["JaxImplicitQuantileAgent"]
        JaxFullRainbowAgent["JaxFullRainbowAgent"]
        
        JaxDQNAgent --> JaxRainbowAgent
        JaxDQNAgent --> JaxQuantileAgent
        JaxDQNAgent --> JaxImplicitAgent
        JaxDQNAgent --> JaxFullRainbowAgent
    end
    
    subgraph "Legacy Agents"
        DQNAgent["DQNAgent (TF)"]
        RainbowAgent["RainbowAgent (TF)"]
        IQNAgent["ImplicitQuantileAgent (TF)"]
    end
    
    subgraph "Continuous Control"
        PPOAgent["PPOAgent"]
    end
```

Sources: [dopamine/discrete_domains/run_experiment.py:62-132](). [dopamine/jax/agents/dqn/dqn_agent.py:255-269]().

## Agent Component Architecture

Each agent in Dopamine consists of several key components that work together to implement the reinforcement learning algorithm:

```mermaid
graph TD
    subgraph "Agent Components"
        Network["Neural Network (Policy/Value)"]
        ReplayBuffer["Replay Buffer"]
        Optimizer["Optimizer"]
        TrainFn["Train Function"]
        SelectActionFn["Action Selection Function"]
        
        Agent["Agent Class"] --> Network
        Agent --> ReplayBuffer
        Agent --> Optimizer
        Agent --> TrainFn
        Agent --> SelectActionFn
        
        ReplayBuffer --> TransitionAccumulator["Transition Accumulator"]
        ReplayBuffer --> SamplingDistribution["Sampling Distribution"]
        
        SamplingDistribution --> UniformSampling["Uniform Sampling"]
        SamplingDistribution --> PrioritizedSampling["Prioritized Sampling"]
    end
    
    subgraph "Agent Interface"
        BeginEpisode["begin_episode()"]
        Step["step()"]
        EndEpisode["end_episode()"]
        TrainStep["_train_step()"]
        StoreTransition["_store_transition()"]
        
        Agent --> BeginEpisode
        Agent --> Step
        Agent --> EndEpisode
        Agent --> TrainStep
        Agent --> StoreTransition
    end
```

Sources: [dopamine/jax/agents/dqn/dqn_agent.py:400-422](). [dopamine/jax/agents/dqn/dqn_agent.py:551-602]().

## Core Agent: JaxDQNAgent

The `JaxDQNAgent` is the foundation for most agents in Dopamine. It implements the Deep Q-Network algorithm using JAX.

### Initialization and Setup
The agent initializes with network parameters, replay buffer, and other configurations:

```mermaid
sequenceDiagram
    participant Runner as "Runner"
    participant Agent as "JaxDQNAgent"
    participant Network as "Network"
    participant ReplayBuffer as "ReplayBuffer"
    
    Runner->>Agent: __init__(num_actions, ...)
    Agent->>Agent: _build_networks_and_optimizer()
    Agent->>Network: init(rng, x=state)
    Agent->>Agent: _build_replay_buffer()
    Agent->>ReplayBuffer: Create buffer
    Agent->>Agent: Reset state and initialize variables
```

Sources: [dopamine/jax/agents/dqn/dqn_agent.py:258-395](). [dopamine/jax/agents/dqn/dqn_agent.py:400-421]().

### Agent Operation Flow

The core agent operation cycle consists of:

```mermaid
graph TD
    subgraph "Agent Operation Cycle"
        Begin["begin_episode(observation)"] --> Reset["Reset state"]
        Reset --> RecordObs["Record observation"]
        RecordObs --> SelectAction["Select action"]
        SelectAction --> ReturnAction["Return action"]
        
        Step["step(reward, observation)"] --> StoreLast["Store last observation"]
        StoreLast --> RecordNew["Record new observation"]
        RecordNew --> StoreTrans["Store transition"]
        StoreTrans --> Train["Train step"]
        Train --> SelNextAct["Select next action"]
        SelNextAct --> RetNextAct["Return next action"]
        
        End["end_episode(reward)"] --> StoreFinal["Store final transition"]
    end
```

Sources: [dopamine/jax/agents/dqn/dqn_agent.py:460-491](). [dopamine/jax/agents/dqn/dqn_agent.py:492-528](). [dopamine/jax/agents/dqn/dqn_agent.py:529-550]().

### Action Selection

Action selection uses an epsilon-greedy policy that balances exploration and exploitation:

```mermaid
graph TD
    subgraph "Action Selection Process"
        CalcEps["Calculate epsilon"] --> GenRandom["Generate random number p"]
        GenRandom --> Decision{"p <= epsilon?"}
        Decision -->|Yes| Random["Select random action"]
        Decision -->|No| Greedy["Select greedy action (argmax Q)"]
        Random --> Return["Return selected action"]
        Greedy --> Return
    end
```

Sources: [dopamine/jax/agents/dqn/dqn_agent.py:194-251](). [dopamine/jax/agents/dqn/dqn_agent.py:170-191]().

### Training Step

The training step is performed periodically and involves sampling from the replay buffer, computing the loss, and updating the network parameters:

```mermaid
graph TD
    subgraph "Training Process"
        Check{"Replay buffer filled & update period?"}
        Check -->|Yes| Sample["Sample from replay buffer"]
        Sample --> Process["Preprocess states"]
        Process --> TrainFn["Call train function"]
        TrainFn --> Compute["Compute loss"]
        Compute --> Update["Update online parameters"]
        Update --> LogMetrics["Log metrics"]
        LogMetrics --> SyncCheck{"Target update period?"}
        SyncCheck -->|Yes| Sync["Sync target weights"]
        SyncCheck -->|No| Incr["Increment training steps"]
        Sync --> Incr
        Check -->|No| Incr
    end
```

Sources: [dopamine/jax/agents/dqn/dqn_agent.py:551-602](). [dopamine/jax/agents/dqn/dqn_agent.py:110-148]().

## Key Agent Implementations

### JaxDQNAgent

The `JaxDQNAgent` implements the classic DQN algorithm with target networks and experience replay.

Key characteristics:
- Uses a simple Q-network to estimate action values
- Employs target network for stable learning
- Uses epsilon-greedy exploration
- Supports both MSE and Huber loss functions

Sources: [dopamine/jax/agents/dqn/dqn_agent.py:255-738]().

### JaxRainbowAgent

`JaxRainbowAgent` extends `JaxDQNAgent` to include three key Rainbow improvements:

- **Distributional RL**: Models value distribution with categorical distribution
- **Prioritized Replay**: Samples important transitions more frequently
- **N-step returns**: Uses multi-step bootstrap targets

```python
# Key Rainbow parameters
num_atoms: int  # Number of atoms for categorical distribution
vmin: float  # Minimum value of support
vmax: float  # Maximum value of support
replay_scheme: str  # 'prioritized' or 'uniform'
```

Sources: [dopamine/jax/agents/rainbow/rainbow_agent.py:207-532]().

### JaxQuantileAgent

`JaxQuantileAgent` implements Quantile Regression DQN, which uses a different approach to distributional RL:

- Uses quantile regression to directly estimate the quantiles of the value distribution
- Each quantile represents a specific percentile of the return distribution
- Applies the quantile Huber loss for training

```python
# Key Quantile agent parameters
num_atoms: int  # Number of quantiles
kappa: float  # Huber loss cutoff parameter
```

Sources: [dopamine/jax/agents/quantile/quantile_agent.py:131-324]().

### JaxImplicitQuantileAgent

The `JaxImplicitQuantileAgent` implements Implicit Quantile Networks (IQN), which further advances quantile-based distributional RL:

- Samples arbitrary quantile levels during training and evaluation
- Uses a network architecture that learns a quantile embedding
- Provides better approximation of the full value distribution

```python
# Key IQN parameters
num_tau_samples: int  # Number of online quantile samples for loss
num_tau_prime_samples: int  # Number of target quantile samples 
num_quantile_samples: int  # Number of quantile samples for computing Q-values
quantile_embedding_dim: int  # Embedding dimension for quantile input
double_dqn: bool  # Whether to use double DQN for target selection
```

Sources: [dopamine/jax/agents/implicit_quantile/implicit_quantile_agent.py:279-526]().

## Network Architectures

Dopamine provides several network architectures for different agents:

| Network Type | Used By | Description |
|--------------|---------|-------------|
| `NatureDQNNetwork` | DQN | Standard CNN following the Nature DQN paper |
| `RainbowNetwork` | Rainbow | CNN with distributional output (logits, probabilities) |
| `QuantileNetwork` | Quantile | CNN with quantile output representation |
| `ImplicitQuantileNetwork` | IQN | Network with quantile embedding |
| `FullRainbowNetwork` | Full Rainbow | Supports noisy nets, dueling networks, distributional RL |
| `ClassicControlDQNNetwork` | DQN | MLP for classic control problems |

Sources: [dopamine/jax/networks.py:152-179](). [dopamine/jax/networks.py:297-333](). [dopamine/jax/networks.py:432-468](). [dopamine/jax/networks.py:380-428](). [dopamine/jax/networks.py:544-606]().

## Agent Creation and Registration

The `create_agent` function is used to instantiate agents based on a string identifier:

```mermaid
flowchart TD
    subgraph "Agent Creation Process"
        CreateAgent["create_agent()"] --> CheckName{"agent_name?"}
        CheckName -->|"dqn"| CreateDQN["Create DQNAgent"]
        CheckName -->|"rainbow"| CreateRainbow["Create RainbowAgent"]
        CheckName -->|"jax_dqn"| CreateJaxDQN["Create JaxDQNAgent"]
        CheckName -->|"jax_rainbow"| CreateJaxRainbow["Create JaxRainbowAgent"]
        CheckName -->|"jax_quantile"| CreateQuantile["Create JaxQuantileAgent"]
        CheckName -->|"jax_implicit_quantile"| CreateIQN["Create JaxImplicitQuantileAgent"]
        CheckName -->|"full_rainbow"| CreateFullRainbow["Create JaxFullRainbowAgent"]
        CheckName -->|"ppo"| CreatePPO["Create PPOAgent"]
    end
```

Sources: [dopamine/discrete_domains/run_experiment.py:62-132]().

## Loss Functions and Training

Different agents use different loss functions to update their networks:

1. **DQN**: Uses MSE or Huber loss on the TD error
2. **Rainbow**: Uses cross-entropy loss on the distributional output
3. **Quantile**: Uses quantile Huber loss which is asymmetric based on quantile level
4. **IQN**: Uses quantile Huber loss with sampled quantile levels

Training is typically performed using JAX's `jit` compilation for efficiency.

Sources: [dopamine/jax/agents/dqn/dqn_agent.py:110-148](). [dopamine/jax/agents/rainbow/rainbow_agent.py:54-99](). [dopamine/jax/agents/quantile/quantile_agent.py:64-127](). [dopamine/jax/agents/implicit_quantile/implicit_quantile_agent.py:105-205]().

## Action Selection in Different Agents

While all agents use epsilon-greedy exploration during training, the way they compute Q-values differs:

1. **DQN**: Directly uses Q-values from the network
2. **Rainbow**: Computes expected value from the categorical distribution
3. **Quantile**: Takes the mean of quantile values
4. **IQN**: Samples quantiles and takes the mean of the quantile values

Sources: [dopamine/jax/agents/dqn/dqn_agent.py:194-251](). [dopamine/jax/agents/rainbow/rainbow_agent.py:146-204](). [dopamine/jax/agents/quantile/quantile_agent.py:131-324](). [dopamine/jax/agents/implicit_quantile/implicit_quantile_agent.py:208-275]().

## Checkpointing and Metrics

All agents implement standard interfaces for checkpointing and metrics:

```python
# Checkpointing
bundle_and_checkpoint(checkpoint_dir, iteration_number)  # Save agent state
unbundle(checkpoint_dir, iteration_number, bundle_dictionary)  # Load agent state

# Metrics logging
_summary_writer  # TensorFlow summary writer for metrics
collector_dispatcher  # More general metrics collection system
```

Sources: [dopamine/jax/agents/dqn/dqn_agent.py:661-731](). [dopamine/discrete_domains/run_experiment.py:622-639]().

## Future Extensions

Additional agents can be added to Dopamine by:

1. Creating a new agent class, typically inheriting from an existing agent
2. Implementing the necessary network architecture
3. Registering the agent in the `create_agent` function
4. Creating appropriate configuration files

For details on creating custom environments to use with these agents, see [Environments](#3).

---


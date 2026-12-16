<!-- source: DeepWiki mcp.deepwiki.com · repo neardws/Game-Theoretic-Deep-Reinforcement-Learning · extra page MPO · fetched 2026-12-07 -->

# MPO

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agents/DDPG/agent.py](Agents/DDPG/agent.py)
- [Agents/DDPG/learning.py](Agents/DDPG/learning.py)
- [Agents/MPO/agent.py](Agents/MPO/agent.py)
- [Agents/MPO/learning.py](Agents/MPO/learning.py)
- [Experiment/run_ddpg.py](Experiment/run_ddpg.py)
- [Experiment/run_mpo.py](Experiment/run_mpo.py)

</details>



## Purpose and Scope

This document details the Maximum a Posteriori Policy Optimisation (MPO) agent implementation in the Game-Theoretic Deep Reinforcement Learning framework. MPO is a single-agent reinforcement learning algorithm that learns a stochastic policy for task offloading and resource allocation in vehicular edge computing networks. For multi-agent algorithms, see [Multi-Agent Algorithms](#3.1).

## Overview

MPO is an actor-critic algorithm that distinguishes itself from DDPG ([DDPG](#3.2.2)) by learning a stochastic policy rather than a deterministic one. The algorithm optimizes a policy in a two-step process: first by evaluating state-action values, then by updating the policy to match high-value actions while constraining policy changes.

```mermaid
graph TD
    subgraph "MPO Agent Architecture"
        mpoAgent["MPO Agent"]
        reverb["Reverb Server"]
        actor["FeedForwardActor"]
        learner["MPOLearner"]

        mpoAgent -->|"Creates"| reverb
        mpoAgent -->|"Creates"| actor
        mpoAgent -->|"Creates"| learner
        
        reverb -->|"Stores transitions"| replayBuffer["Replay Buffer"]
        actor -->|"Adds experiences"| replayBuffer
        replayBuffer -->|"Provides batches"| learner
    end
    
    subgraph "Networks"
        policyNet["Policy Network"]
        criticNet["Critic Network"]
        obsNet["Observation Network"]
        targetPolicyNet["Target Policy Network"]
        targetCriticNet["Target Critic Network"]
        targetObsNet["Target Observation Network"]
        
        policyNet -->|"Periodically copied to"| targetPolicyNet
        criticNet -->|"Periodically copied to"| targetCriticNet
        obsNet -->|"Periodically copied to"| targetObsNet
    end
    
    actor -->|"Uses"| policyNet
    actor -->|"Uses"| obsNet
    
    learner -->|"Updates"| policyNet
    learner -->|"Updates"| criticNet
    learner -->|"Updates"| obsNet
    learner -->|"Uses"| targetPolicyNet
    learner -->|"Uses"| targetCriticNet
    learner -->|"Uses"| targetObsNet
```

Sources: [Agents/MPO/agent.py:36-191](), [Agents/MPO/learning.py:33-145]()

## Key Components

### MPO Agent

The MPO agent consists of several key components working together:

1. **Policy Network**: Produces action distributions for a given state
2. **Critic Network**: Estimates expected returns (Q-values) for state-action pairs
3. **Observation Network**: Optional transformation of observations before feeding into networks
4. **Target Networks**: Stable copies of the above networks used for learning updates
5. **Replay Buffer**: Stores transitions for experience replay
6. **MPO Learner**: Updates networks based on sampled experiences

```mermaid
classDiagram
    class MPO {
        +__init__(environment_spec, policy_network, critic_network, ...)
        -_server: Reverb Server
        -_iterator: Dataset Iterator
    }
    
    class MPOLearner {
        +__init__(policy_network, critic_network, target_networks, ...)
        +step(): Update networks
        +_step(): TF function for learning
        +get_variables(names): Get network variables
    }
    
    class FeedForwardActor {
        +select_action(observation): Action
        +observe(timestep): Add to buffer
    }
    
    MPO --> FeedForwardActor: creates
    MPO --> MPOLearner: creates
    MPO --> "ReverbServer": creates
```

Sources: [Agents/MPO/agent.py:36-191](), [Agents/MPO/learning.py:33-145]()

### MPO Agent Initialization

The MPO agent is initialized with numerous parameters that control its behavior:

| Parameter | Type | Description |
|-----------|------|-------------|
| `environment_spec` | `specs.EnvironmentSpec` | Specification of actions, observations, etc. |
| `policy_network` | `snt.Module` | The online policy network |
| `critic_network` | `snt.Module` | The online critic network |
| `observation_network` | `types.TensorTransformation` | Optional network to transform observations |
| `discount` | `float` | Discount factor for TD updates (default: 0.99) |
| `batch_size` | `int` | Batch size for updates (default: 256) |
| `target_policy_update_period` | `int` | Steps before updating target policy network (default: 100) |
| `target_critic_update_period` | `int` | Steps before updating target critic network (default: 100) |
| `min_replay_size` | `int` | Minimum replay size before updating (default: 1000) |
| `max_replay_size` | `int` | Maximum replay size (default: 1000000) |
| `num_samples` | `int` | Number of actions to sample for Monte Carlo integration (default: 20) |

Sources: [Agents/MPO/agent.py:46-105]()

## Learning Process

The MPO learning algorithm is implemented in the `MPOLearner` class, which handles the policy and critic updates.

```mermaid
flowchart TD
    subgraph "MPOLearner Step"
        start["Start step()"]
        getData["Get batch from replay buffer"]
        processObs["Process observations through networks"]
        sampleActions["Sample actions from target policy"]
        computeQValues["Compute Q-values with target critic"]
        computeTDTarget["Compute TD target"]
        updateCritic["Update critic with TD learning"]
        computePolicyLoss["Compute policy loss with MPO objective"]
        updatePolicy["Update policy and dual variables"]
        end["End step()"]
        
        start --> getData
        getData --> processObs
        processObs --> sampleActions
        sampleActions --> computeQValues
        computeQValues --> computeTDTarget
        computeTDTarget --> updateCritic
        updateCritic --> computePolicyLoss
        computePolicyLoss --> updatePolicy
        updatePolicy --> end
    end
```

Sources: [Agents/MPO/learning.py:146-264]()

### Learning Update Details

The learning process involves several key steps:

1. **Target Network Updates**: Periodically copy online networks to target networks
2. **TD Learning**: Update critic to minimize TD error between current Q-values and bootstrapped targets
3. **Policy Optimization**: Update policy to maximize Q-values while constraining policy changes
4. **Dual Variable Updates**: Update dual variables for the KL constraints in the MPO algorithm

The core of the learning algorithm is the `_step()` method in MPOLearner, which:

1. Samples a batch of transitions from the replay buffer
2. Processes observations through observation networks
3. Computes critic loss using TD learning
4. Computes policy loss using the MPO objective
5. Updates critic, policy, and dual variables using their respective optimizers

Sources: [Agents/MPO/learning.py:146-264]()

## Integration with Environment

The MPO agent is integrated with the vehicular network environment through the EnvironmentLoop:

```mermaid
sequenceDiagram
    participant Experiment as run_mpo.py
    participant Environment as vehicularNetworkEnv
    participant Agent as MPO
    participant Loop as EnvironmentLoop
    
    Experiment->>Environment: get_default_environment()
    Experiment->>Agent: Initialize with environment_spec, networks
    Experiment->>Loop: Create EnvironmentLoop(environment, agent)
    Loop->>Environment: reset()
    
    loop For specified number of episodes
        Loop->>Agent: select_action(observation)
        Agent-->>Loop: action
        Loop->>Environment: step(action)
        Environment-->>Loop: reward, next_observation
        Loop->>Agent: observe(action, next_observation)
        opt should_update
            Agent->>Agent: update()
        end
    end
```

Sources: [Experiment/run_mpo.py:1-54]()

## Usage Example

To use the MPO agent in an experiment, you need to:

1. Create an environment
2. Build the policy and critic networks
3. Initialize the MPO agent with these components
4. Create an environment loop and run it

Below is how the MPO agent is configured and used in experiments:

```python
# Create environment and get its specification
environment = get_default_environment(flatten_space=True)
env_spec = make_environment_spec(environment)

# Create networks for the agent
agent_networks = make_networks(env_spec.actions)

# Initialize the MPO agent
agent = MPO(
    environment_spec=env_spec,
    policy_network=agent_networks['policy'],
    critic_network=agent_networks['critic'],
)

# Create and run the environment loop
train_loop = EnvironmentLoop(environment, agent, label='train_loop')
train_loop.run(num_episodes=5000)
```

Sources: [Experiment/run_mpo.py:35-54]()

## MPO in System Context

The MPO agent is one of several single-agent reinforcement learning algorithms in the system. It fits into the agent layer of the overall system architecture:

```mermaid
graph TD
    subgraph "Single-Agent Algorithms"
        ddpg["DDPG"]
        d4pg["D4PG"]
        mpo["MPO"]
    end
    
    subgraph "MPO Components"
        policyNet["Policy Network\n(stochastic policy)"]
        criticNet["Critic Network\n(Q-function)"]
        mpoLearner["MPOLearner"]
        replayBuffer["Replay Buffer"]
    end
    
    subgraph "Environment Integration"
        envLoop["EnvironmentLoop"]
        vehicularNetworkEnv["vehicularNetworkEnv"]
    end
    
    mpo --> policyNet
    mpo --> criticNet
    mpo --> mpoLearner
    mpo --> replayBuffer
    
    mpo --> envLoop
    vehicularNetworkEnv --> envLoop
    
    classDef current fill:#f9f,stroke:#333,stroke-width:1px;
    class mpo current;
```

Sources: [Agents/MPO/agent.py:36-191](), [Experiment/run_mpo.py:1-54]()

## Implementation Differences from Other Agents

The MPO agent differs from other single-agent implementations like DDPG in several key ways:

| Feature | MPO | DDPG |
|---------|-----|------|
| Policy type | Stochastic | Deterministic |
| Action selection | Samples from distribution | Deterministic with noise |
| Policy update | Two-step E-M-like process | Deterministic Policy Gradient |
| Target networks | Separate update periods for policy and critic | Single update period for both |
| Policy constraint | KL divergence constraints | None |
| Behavior policy | Direct sampling from policy | Policy with added Gaussian noise |

Sources: [Agents/MPO/agent.py:36-47](), [Agents/DDPG/agent.py:37-44]()

## Internal Implementation

### Networks and Sampling

The MPO agent uses three main networks:

1. **Policy Network**: Outputs a multivariate normal distribution
2. **Critic Network**: Estimates Q-values for state-action pairs
3. **Observation Network**: Processes raw observations

For action selection, the agent creates a behavior network that:
1. Processes observations through the observation network
2. Passes the result to the policy network to get a distribution
3. Samples from this distribution via the `StochasticSamplingHead`

```python
behavior_network = snt.Sequential([
    observation_network,
    policy_network,
    networks.StochasticSamplingHead(),
])
```

Sources: [Agents/MPO/agent.py:144-148]()

### Learning Algorithm

The MPO learning algorithm uses a policy loss module that implements the MPO objective, with parameters like:
- `epsilon`: Controls the KL constraint for the E-step
- `epsilon_mean` and `epsilon_stddev`: Control the KL constraints for the mean and standard deviation in the M-step
- `init_log_temperature`, `init_log_alpha_mean`, `init_log_alpha_stddev`: Initial values for dual variables

The learning algorithm uses three optimizers:
1. **Policy Optimizer**: Updates the policy network
2. **Critic Optimizer**: Updates the critic network
3. **Dual Optimizer**: Updates the Lagrangian multipliers for the constraints

Sources: [Agents/MPO/learning.py:86-98]()

## Conclusion

The MPO agent provides a stochastic policy learning algorithm that is well-suited for environments with continuous action spaces, such as vehicular networks. By using KL divergence constraints during learning, it achieves stable policy updates while maximizing expected returns.

---


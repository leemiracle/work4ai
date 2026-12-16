<!-- source: DeepWiki mcp.deepwiki.com · repo neardws/Game-Theoretic-Deep-Reinforcement-Learning · extra page MAD4PG · fetched 2026-12-07 -->

# MAD4PG

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agents/MAD4PG/__init__.py](Agents/MAD4PG/__init__.py)
- [Agents/MAD4PG/actors.py](Agents/MAD4PG/actors.py)
- [Agents/MAD4PG/actors_test.py](Agents/MAD4PG/actors_test.py)
- [Agents/MAD4PG/agent.py](Agents/MAD4PG/agent.py)
- [Agents/MAD4PG/learning.py](Agents/MAD4PG/learning.py)
- [Agents/MAD4PG/networks.py](Agents/MAD4PG/networks.py)
- [Experiment/process_trajectories.py](Experiment/process_trajectories.py)

</details>



## Purpose and Overview

This document details the Multi-Agent Distributed Deep Deterministic Policy Gradient (MAD4PG) algorithm implementation used in the vehicular edge computing simulation environment. MAD4PG extends the D4PG algorithm to the multi-agent setting, enabling multiple edge servers to learn cooperative offloading and resource allocation policies. For information about single-agent algorithms, see [D4PG](#3.2.1) and [DDPG](#3.2.2).

Sources: [Agents/MAD4PG/agent.py:15-16](), [Agents/MAD4PG/learning.py:15-16]()

## Architecture Overview

MAD4PG adopts an actor-critic reinforcement learning architecture where each agent (edge server) maintains its own actor and critic networks. The algorithm enhances the traditional DDPG approach with distributional value functions and multi-agent coordination mechanisms.

```mermaid
flowchart TD
    subgraph "MAD4PG Architecture"
        env["vehicularNetworkEnv"]
        
        subgraph "Agent 1"
            actor1["policy_network[0]"]
            critic1["critic_network[0]"]
            obs1["observation_network[0]"]
        end
        
        subgraph "Agent 2"
            actor2["policy_network[1]"]
            critic2["critic_network[1]"]
            obs2["observation_network[1]"]
        end
        
        subgraph "Agent n"
            actorN["policy_network[n-1]"]
            criticN["critic_network[n-1]"]
            obsN["observation_network[n-1]"]
        end
        
        replay["Replay Buffer"]
    end
    
    env -->|"observations"| obs1
    env -->|"observations"| obs2
    env -->|"observations"| obsN
    
    obs1 --> actor1
    obs2 --> actor2
    obsN --> actorN
    
    actor1 -->|"actions"| env
    actor2 -->|"actions"| env
    actorN -->|"actions"| env
    
    env -->|"transitions"| replay
    
    replay -->|"samples"| critic1
    replay -->|"samples"| critic2
    replay -->|"samples"| criticN
    
    critic1 -->|"gradients"| actor1
    critic2 -->|"gradients"| actor2
    criticN -->|"gradients"| actorN
```

Sources: [Agents/MAD4PG/agent.py:262-325](), [Agents/MAD4PG/learning.py:37-62]()

## Key Components

### D4PGNetworks

The `D4PGNetworks` dataclass encapsulates the three main network components for each agent:

1. **Policy Network**: Maps observations to actions
2. **Critic Network**: Estimates action-values using categorical distributions
3. **Observation Network**: Preprocesses observations before they are fed to the policy and critic

```mermaid
classDiagram
    class D4PGNetworks {
        policy_network: snt.Module
        critic_network: snt.Module
        observation_network: snt.Module
        init(environment_spec)
        make_policy(environment_spec, sigma)
    }
    
    class PolicyNetwork {
        <<LayerNormMLP>>
        - activation layers
        - TanhToSpec
    }
    
    class CriticNetwork {
        <<Sequential>>
        - CriticMultiplexer
        - LayerNormMLP
        - DiscreteValuedHead
    }
    
    class ObservationNetwork {
        <<batch_concat>>
    }
    
    D4PGNetworks --> PolicyNetwork
    D4PGNetworks --> CriticNetwork
    D4PGNetworks --> ObservationNetwork
```

Sources: [Agents/MAD4PG/agent.py:64-122](), [Agents/MAD4PG/networks.py:28-70]()

### FeedForwardActor

The `FeedForwardActor` implements the action selection logic for MAD4PG. It:

1. Handles non-batched observations and outputs non-batched actions
2. Coordinates multiple policy networks (one per agent)
3. Adds experiences to the replay buffer via an adder
4. Updates policy networks using variables from the learner

Sources: [Agents/MAD4PG/actors.py:35-106]()

### D4PGLearner

The `D4PGLearner` class is responsible for updating the networks using sampled transitions from the replay buffer. Key functions include:

1. Processing batch transitions for critic and policy updates
2. Computing actions for next states using target policy networks
3. Calculating distributional value targets for critic learning
4. Computing policy gradients based on critic evaluations
5. Periodically updating target networks

The learner handles training for all agents simultaneously in a coordinated manner.

Sources: [Agents/MAD4PG/learning.py:37-361]()

## Implementation Details

### Network Initialization

MAD4PG initializes separate networks for each agent, with both online and target versions:

```mermaid
sequenceDiagram
    participant Agent as D4PG
    participant Builder as D4PGBuilder
    participant Networks as D4PGNetworks
    
    Agent->>Networks: Create online_networks[0..n-1]
    Agent->>Networks: Create target_networks[0..n-1] (deep copy)
    Agent->>Networks: Initialize with environment_spec
    Agent->>Builder: make_replay_tables()
    Agent->>Builder: make_actor(policy_networks)
    Agent->>Builder: make_dataset_iterator()
    Agent->>Builder: make_learner(online_networks, target_networks)
```

The default network architecture includes:
- Policy networks: 3 layers of 256 units with layer normalization
- Critic networks: 2 layers of 512 units and 1 layer of 256 units with a categorical value head
- Observation networks: Simple batch concatenation

Sources: [Agents/MAD4PG/agent.py:272-373](), [Agents/MAD4PG/networks.py:29-69]()

### Learning Process

The MAD4PG learning process follows these steps for each batch of transitions:

1. For each agent:
   - Process observations through the observation network
   - Compute next state actions using target policy networks
   - Calculate distributional value targets using target critic networks
   - Compute critic loss based on current and target value distributions
   - Compute policy loss based on critic evaluation of policy actions
   - Update critic and policy networks using their respective optimizers

2. Periodically update target networks by copying parameters from online networks

```mermaid
flowchart TD
    subgraph "MAD4PG Learning Process"
        sample["Sample Batch from Replay Buffer"]
        
        subgraph "For Each Agent i"
            process_obs["Process observations with observation_network[i]"]
            compute_target["Compute target Q-values using target_networks[i]"]
            compute_current["Compute current Q-values using online_networks[i]"]
            
            critic_loss["Compute distributional critic loss"]
            policy_loss["Compute policy loss"]
            
            update_critic["Update critic network"]
            update_policy["Update policy network"]
        end
        
        update_targets["Periodically update target networks"]
    end
    
    sample --> process_obs
    process_obs --> compute_target
    process_obs --> compute_current
    compute_target --> critic_loss
    compute_current --> critic_loss
    critic_loss --> update_critic
    
    process_obs --> policy_loss
    policy_loss --> update_policy
    
    update_critic --> update_targets
    update_policy --> update_targets
```

Sources: [Agents/MAD4PG/learning.py:179-318]()

### Action Selection

When selecting actions, the `FeedForwardActor` processes observations through each agent's policy network and combines the outputs into a joint action:

```
1. For each agent i:
   - Extract agent's observation
   - Add batch dimension
   - Pass through policy_network[i]
   - Sample action if stochastic policy
   
2. Reshape and combine all agent actions
```

Sources: [Agents/MAD4PG/actors.py:71-93]()

## Configuration Options

MAD4PG can be configured with various hyperparameters through the `D4PGConfig` dataclass:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| accelerator | Hardware accelerator type (TPU/GPU/CPU) | Automatically selected |
| discount | Reward discount factor | 0.99 |
| batch_size | Batch size for updates | 256 |
| target_update_period | Steps before target network update | 100 |
| policy_optimizer | Optimizer for policy networks | Adam(1e-4) |
| critic_optimizer | Optimizer for critic networks | Adam(1e-4) |
| min_replay_size | Minimum replay buffer size before learning | 1000 |
| max_replay_size | Maximum replay buffer size | 1000000 |
| n_step | N-step returns for learning | 5 |
| sigma | Exploration noise standard deviation | 0.3 |
| clipping | Whether to clip gradients | True |

Sources: [Agents/MAD4PG/agent.py:43-62](), [Agents/MAD4PG/agent.py:333-354]()

## Integration with Environment

The MAD4PG agent interacts with the [vehicularNetworkEnv](#2.1) through the [EnvironmentLoop](#4.2), observing the environment state, selecting actions, and receiving rewards.

```mermaid
sequenceDiagram
    participant Environment as vehicularNetworkEnv
    participant Actor as FeedForwardActor
    participant Adder as NStepTransitionAdder
    participant ReplayBuffer as ReverbReplayBuffer
    participant Learner as D4PGLearner
    
    Environment->>Actor: timestep (observations)
    Actor->>Actor: select_action(observations)
    Actor->>Environment: actions
    Environment->>Actor: next_timestep (reward, observations)
    Actor->>Adder: observe(actions, next_timestep)
    Adder->>ReplayBuffer: add(transition)
    
    loop Learning
        ReplayBuffer->>Learner: sample batch
        Learner->>Learner: update networks
        Learner->>Actor: update policy variables
    end
```

Sources: [Agents/MAD4PG/agent.py:411-415](), [Agents/MAD4PG/actors.py:88-105]()

## Key Advantages

1. **Multi-Agent Coordination**: Enables multiple agents (edge servers) to collaborate for task offloading and resource allocation.

2. **Distributional Critics**: Uses categorical value distributions instead of point estimates, capturing uncertainty and improving stability.

3. **Scalable Architecture**: Network design scales to arbitrary numbers of agents.

4. **Target Networks**: Employs separate target networks for stable Q-learning.

5. **N-step Returns**: Uses multi-step returns for faster value propagation.

Sources: [Agents/MAD4PG/learning.py:232-237](), [Agents/MAD4PG/agent.py:184-188]()

---


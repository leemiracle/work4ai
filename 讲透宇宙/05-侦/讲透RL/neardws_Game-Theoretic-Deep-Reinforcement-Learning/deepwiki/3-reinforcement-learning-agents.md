<!-- source: DeepWiki mcp.deepwiki.com · repo neardws/Game-Theoretic-Deep-Reinforcement-Learning · page 3 Reinforcement Learning Agents · fetched 2026-12-07 -->

# Reinforcement Learning Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agents/DDPG/agent.py](Agents/DDPG/agent.py)
- [Agents/MAD4PG/agent.py](Agents/MAD4PG/agent.py)
- [Experiment/run_ddpg.py](Experiment/run_ddpg.py)
- [Experiment/run_mad4pg.py](Experiment/run_mad4pg.py)
- [Experiment/run_mpo.py](Experiment/run_mpo.py)
- [Experiment/run_ra.py](Experiment/run_ra.py)

</details>



This page provides an overview of the reinforcement learning agents implemented in the Game-Theoretic Deep Reinforcement Learning repository. These agents are designed to solve joint task offloading and resource optimization problems in NOMA-based vehicular edge computing networks.

For details about the environment these agents interact with, see [Environment](#2). For information about how experiments are orchestrated, see [Experiment Framework](#4).

## Overview

The agents in this system implement various reinforcement learning algorithms to learn optimal policies for task offloading decisions and resource allocation. The system includes both single-agent and multi-agent approaches, as well as baseline comparison algorithms.

```mermaid
graph TD
    subgraph "Agent Categories"
        singleAgent["Single-Agent Algorithms"]
        multiAgent["Multi-Agent Algorithms"]
        baseline["Baseline Algorithms"]
    end
    
    subgraph "Multi-Agent Implementations"
        mad4pg["MAD4PG - Multi-Agent D4PG"]
        maddpg["MADDPG - Multi-Agent DDPG"]
    end
    
    subgraph "Single-Agent Implementations"
        d4pg["D4PG - Distributed DDPG"]
        ddpg["DDPG - Deep Deterministic Policy Gradient"]
        mpo["MPO - Maximum a Posteriori Policy Optimisation"]
    end
    
    subgraph "Baseline Implementations"
        optres["OptRes - Optimal Resource Allocation"]
        ra["RA - Reinforcement Aggregation"]
        random["Random Actor"]
    end
    
    multiAgent --> mad4pg
    multiAgent --> maddpg
    
    singleAgent --> d4pg
    singleAgent --> ddpg
    singleAgent --> mpo
    
    baseline --> optres
    baseline --> ra
    baseline --> random
    
    class multiAgent,mad4pg,maddpg,singleAgent,d4pg,ddpg,mpo,baseline,optres,ra,random note;
```

**Diagram: Reinforcement Learning Agent Hierarchy**

Sources: [Agents/MAD4PG/agent.py:15-419](), [Agents/DDPG/agent.py:15-207](), [Experiment/run_mad4pg.py:73-96](), [Experiment/run_ddpg.py:52-60](), [Experiment/run_mpo.py:44-48](), [Experiment/run_ra.py:42-47]()

## Agent Architecture

Reinforcement learning agents in this system follow a common architectural pattern, though with variations based on the specific algorithm. Each agent typically consists of the following components:

```mermaid
graph TD
    subgraph "Agent Core Components"
        actor["Actor"]
        critic["Critic"]
        learner["Learner"]
        replayBuffer["Replay Buffer"]
    end
    
    subgraph "Network Components"
        policyNetwork["Policy Network"]
        criticNetwork["Critic Network"]
        observationNetwork["Observation Network"]
        targetNetworks["Target Networks"]
    end
    
    subgraph "Environment Interaction"
        envLoop["Environment Loop"]
        observations["Observations"]
        actions["Actions"]
        rewards["Rewards"]
    end
    
    actor --> policyNetwork
    critic --> criticNetwork
    learner --> policyNetwork
    learner --> criticNetwork
    learner --> targetNetworks
    
    replayBuffer --> learner
    actor --> replayBuffer
    
    observations --> actor
    actor --> actions
    actions --> envLoop
    envLoop --> observations
    envLoop --> rewards
    rewards --> replayBuffer
    
    class actor,critic,learner,replayBuffer,policyNetwork,criticNetwork,observationNetwork,targetNetworks,envLoop,observations,actions,rewards note;
```

**Diagram: Reinforcement Learning Agent Architecture**

Sources: [Agents/MAD4PG/agent.py:65-122](), [Agents/MAD4PG/agent.py:222-259](), [Agents/DDPG/agent.py:37-175]()

The key components include:

| Component | Description |
|-----------|-------------|
| **Actor** | Implements the policy for selecting actions based on observations from the environment |
| **Critic** | Evaluates the quality of state-action pairs, providing feedback to improve the policy |
| **Learner** | Updates the policy and critic networks based on experience stored in the replay buffer |
| **Replay Buffer** | Stores transitions (observation, action, reward, next observation) for learning |
| **Environment Loop** | Manages the interaction between the agent and environment |

Sources: [Agents/MAD4PG/agent.py:190-221](), [Agents/DDPG/agent.py:145-168]()

## Agent Types

### Multi-Agent Algorithms

Multi-agent algorithms are designed to handle environments with multiple agents, where each agent needs to learn its own policy while considering the actions of other agents in the system.

#### MAD4PG (Multi-Agent Distributed D4PG)

MAD4PG extends D4PG to the multi-agent setting. It implements a distributed architecture with multiple actors collecting experience in parallel.

```mermaid
graph TD
    subgraph "MAD4PG Components"
        mad4pgAgent["DistributedD4PG"]
        actors["Multiple Actors"]
        learner["D4PGLearner"]
        replayBuffer["Reverb Replay Buffer"]
    end
    
    subgraph "Configuration"
        config["D4PGConfig"]
        networks["D4PGNetworks"]
    end
    
    subgraph "Environment"
        env["vehicularNetworkEnv"]
        spec["EnvironmentSpec"]
    end
    
    mad4pgAgent --> actors
    mad4pgAgent --> learner
    mad4pgAgent --> replayBuffer
    
    config --> mad4pgAgent
    networks --> mad4pgAgent
    
    env --> spec
    spec --> mad4pgAgent
    
    actors --> env
    env --> actors
    
    class mad4pgAgent,actors,learner,replayBuffer,config,networks,env,spec note;
```

**Diagram: MAD4PG Agent Structure**

Key features:
- Each agent has policy and critic networks
- Agents act independently but learn from a centralized critic
- Distributed architecture with multiple actors
- Uses Reverb for experience replay
- Supports both Gaussian noise and parameter noise for exploration

Sources: [Agents/MAD4PG/agent.py:262-419](), [Experiment/run_mad4pg.py:73-96]()

#### MADDPG (Multi-Agent DDPG)

MADDPG is a multi-agent extension of DDPG, where each agent has its own policy but critics have access to all agents' actions and observations.

### Single-Agent Algorithms

Single-agent algorithms treat the environment as having a single decision-maker, even if there are multiple entities being controlled.

#### D4PG (Distributed DDPG)

D4PG is a distributed version of DDPG that uses a distributional critic to estimate the distribution of Q-values rather than just the mean.

Key features:
- Distributional critic (estimates value distribution)
- N-step returns for more efficient learning
- Prioritized experience replay
- Multiple distributed actors
- Target networks for stability

Sources: [Agents/MAD4PG/agent.py:15-262]()

#### DDPG (Deep Deterministic Policy Gradient)

DDPG is an off-policy algorithm that combines ideas from DQN and policy gradients. It's designed for continuous action spaces.

```mermaid
graph TD
    subgraph "DDPG Components"
        ddpgAgent["DDPG Agent"]
        actor["FeedForwardActor"]
        learner["DDPGLearner"]
        replayBuffer["Reverb Table"]
    end
    
    subgraph "Networks"
        policyNetwork["Policy Network"]
        criticNetwork["Critic Network"]
        observationNetwork["Observation Network"]
        targetNetworks["Target Networks"]
    end
    
    subgraph "Environment Interaction"
        envLoop["EnvironmentLoop"]
        environment["vehicularNetworkEnv"]
    end
    
    ddpgAgent --> actor
    ddpgAgent --> learner
    ddpgAgent --> replayBuffer
    
    actor --> policyNetwork
    learner --> policyNetwork
    learner --> criticNetwork
    learner --> targetNetworks
    
    envLoop --> ddpgAgent
    envLoop --> environment
    
    class ddpgAgent,actor,learner,replayBuffer,policyNetwork,criticNetwork,observationNetwork,targetNetworks,envLoop,environment note;
```

**Diagram: DDPG Agent Structure**

Key features:
- Deterministic policy (outputs action directly)
- Actor-critic architecture
- Replay buffer for off-policy learning
- Target networks updated slowly for stability
- Exploration using noise added to actions

Sources: [Agents/DDPG/agent.py:37-175](), [Experiment/run_ddpg.py:52-60]()

#### MPO (Maximum a Posteriori Policy Optimisation)

MPO is an algorithm that uses expectation-maximization to optimize a stochastic policy.

Key features:
- Separation of policy improvement and policy evaluation
- E-step: estimate state-action values
- M-step: update policy to maximize expected value
- KL-constrained policy updates for stability
- Works with continuous action spaces

Sources: [Experiment/run_mpo.py:44-48]()

### Baseline Algorithms

These algorithms serve as comparison points for evaluating the performance of the more sophisticated RL approaches.

#### OptRes (Optimal Resource Allocation)

Provides optimal resource allocation using convex optimization methods. Has two variants:
- **Local**: Optimizes resources locally at each node
- **Edge**: Optimizes resources at the edge server level

#### RA (Reinforcement Aggregation)

A simplified reinforcement learning approach that uses aggregated state information.

```mermaid
graph TD
    subgraph "RA Implementation"
        raActor["FeedForwardActor"]
    end
    
    subgraph "Environment Interaction"
        envLoop["EnvironmentLoop"]
        environment["vehicularNetworkEnv"]
    end
    
    envLoop --> raActor
    envLoop --> environment
    raActor --> environment
    environment --> raActor
    
    class raActor,envLoop,environment note;
```

**Diagram: RA Agent Structure**

Sources: [Experiment/run_ra.py:42-47]()

#### Random Actor

A baseline that selects random actions from the action space.

## Agent-Environment Interaction

All agents interact with the `vehicularNetworkEnv` environment through a standard reinforcement learning loop:

```mermaid
sequenceDiagram
    participant Agent
    participant EnvironmentLoop
    participant Environment
    
    EnvironmentLoop->>Environment: reset()
    Environment-->>EnvironmentLoop: initial_observation
    EnvironmentLoop->>Agent: observe(initial_observation)
    
    loop For each timestep
        EnvironmentLoop->>Agent: select_action(observation)
        Agent-->>EnvironmentLoop: action
        EnvironmentLoop->>Environment: step(action)
        Environment-->>EnvironmentLoop: observation, reward, done
        EnvironmentLoop->>Agent: observe(observation, action, reward)
        
        opt Learning Update
            Agent->>Agent: update()
        end
    end
```

**Diagram: Agent-Environment Interaction Sequence**

Sources: [Agents/MAD4PG/agent.py:190-221](), [Agents/DDPG/agent.py:145-168]()

## Agent Configuration

Agents are configured through a set of hyperparameters that control various aspects of their behavior. The following table shows key parameters used across different agent types:

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `discount` | Discount factor for future rewards | 0.99, 0.996 |
| `batch_size` | Number of samples in each training batch | 256 |
| `target_update_period` | Steps between target network updates | 100 |
| `n_step` | Number of steps for n-step returns | 1, 5 |
| `sigma` | Standard deviation of exploration noise | 0.3 |
| `min_replay_size` | Minimum size of replay buffer before learning | 1000 |
| `max_replay_size` | Maximum size of replay buffer | 1000000 |
| `samples_per_insert` | Samples per insertion for replay ratio | 8.0, 32.0 |

Sources: [Agents/MAD4PG/agent.py:43-62](), [Agents/DDPG/agent.py:45-64](), [Experiment/run_mad4pg.py:80-89](), [Experiment/run_ddpg.py:52-57]()

## Neural Network Architecture

The agents use various neural network architectures for their policy and critic functions:

```mermaid
graph TD
    subgraph "Policy Network"
        policyInput["Observation Input"]
        policyHidden["Hidden Layers (MLP)"]
        policyOutput["Action Output"]
        
        policyInput --> policyHidden
        policyHidden --> policyOutput
    end
    
    subgraph "Critic Network"
        criticObsInput["Observation Input"]
        criticActInput["Action Input"]
        criticConcat["Concatenation"]
        criticHidden["Hidden Layers (MLP)"]
        criticOutput["Q-Value Output"]
        
        criticObsInput --> criticConcat
        criticActInput --> criticConcat
        criticConcat --> criticHidden
        criticHidden --> criticOutput
    end
    
    class policyInput,policyHidden,policyOutput,criticObsInput,criticActInput,criticConcat,criticHidden,criticOutput note;
```

**Diagram: Neural Network Architecture**

The specific network architectures vary by agent type, but generally include:

- **Policy Networks**: Multi-layer perceptrons with tanh or softmax outputs
- **Critic Networks**: Multi-layer perceptrons with observation and action inputs
- **Observation Networks**: Optional preprocessing for observations

Sources: [Agents/MAD4PG/agent.py:95-122](), [Agents/DDPG/agent.py:178-207](), [Experiment/run_mpo.py:13-33]()

## Summary

The reinforcement learning agents in this system provide a range of approaches for solving the vehicular edge computing task offloading and resource allocation problem. From simple baseline methods to sophisticated multi-agent reinforcement learning algorithms, each agent type offers different trade-offs in terms of complexity, performance, and learning efficiency.

For detailed information about specific agent implementations, see:
- [Multi-Agent Algorithms](#3.1)
- [Single-Agent Algorithms](#3.2)
- [Baseline Algorithms](#3.3)

Sources: [Agents/MAD4PG/agent.py:15-419](), [Agents/DDPG/agent.py:15-207](), [Experiment/run_mad4pg.py:73-96](), [Experiment/run_ddpg.py:52-60](), [Experiment/run_mpo.py:44-48](), [Experiment/run_ra.py:42-47]()

---


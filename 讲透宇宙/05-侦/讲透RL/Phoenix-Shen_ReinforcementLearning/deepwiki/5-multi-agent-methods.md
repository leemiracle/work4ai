<!-- source: DeepWiki mcp.deepwiki.com · repo Phoenix-Shen/ReinforcementLearning · page 5 Multi-Agent Methods · fetched 2026-12-07 -->

# Multi-Agent Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MultiAgentDeepDeterministicPolicyGradient/MADDPG.yaml](MultiAgentDeepDeterministicPolicyGradient/MADDPG.yaml)
- [MultiAgentDeepDeterministicPolicyGradient/config.yaml](MultiAgentDeepDeterministicPolicyGradient/config.yaml)
- [MultiAgentDeepDeterministicPolicyGradient/figs/al.jpg](MultiAgentDeepDeterministicPolicyGradient/figs/al.jpg)
- [MultiAgentDeepDeterministicPolicyGradient/figs/cl.jpg](MultiAgentDeepDeterministicPolicyGradient/figs/cl.jpg)
- [MultiAgentDeepDeterministicPolicyGradient/figs/reward.jpg](MultiAgentDeepDeterministicPolicyGradient/figs/reward.jpg)
- [MultiAgentDeepDeterministicPolicyGradient/memory.py](MultiAgentDeepDeterministicPolicyGradient/memory.py)
- [MultiAgentDeepDeterministicPolicyGradient/models.py](MultiAgentDeepDeterministicPolicyGradient/models.py)
- [MultiAgentDeepDeterministicPolicyGradient/predict.py](MultiAgentDeepDeterministicPolicyGradient/predict.py)
- [MultiAgentDeepDeterministicPolicyGradient/readme.md](MultiAgentDeepDeterministicPolicyGradient/readme.md)
- [MultiAgentDeepDeterministicPolicyGradient/train.py](MultiAgentDeepDeterministicPolicyGradient/train.py)
- [MultiAgentDeepDeterministicPolicyGradient/utils.py](MultiAgentDeepDeterministicPolicyGradient/utils.py)

</details>



This page provides an overview of multi-agent reinforcement learning algorithms implemented in the repository, with a focus on the Multi-Agent Deep Deterministic Policy Gradient (MADDPG) algorithm. Multi-agent reinforcement learning extends traditional RL techniques to environments where multiple agents interact, requiring coordination, cooperation, or competition strategies.

For information about single-agent policy gradient methods like DDPG, see [Actor-Critic Methods](#4) and specifically [Deep Deterministic Policy Gradient (DDPG)](#4.3).

## Introduction to Multi-Agent Reinforcement Learning

Multi-agent reinforcement learning (MARL) addresses environments where multiple agents operate simultaneously, each making decisions that affect the environment and other agents. This introduces several challenges not present in single-agent RL:

1. **Non-stationarity**: As other agents learn and change their policies, the environment becomes non-stationary from the perspective of any individual agent
2. **Coordination**: Agents may need to coordinate their actions to achieve common goals
3. **Credit assignment**: Determining which agent's actions contributed to rewards can be difficult
4. **Scalability**: Performance often degrades as the number of agents increases

### Centralized Training with Decentralized Execution

A key paradigm in MARL is "centralized training with decentralized execution" which addresses these challenges by:

- During training, allowing critics to use global information (all agents' observations and actions)
- During execution, having actors use only local information (individual agent's observations)

This approach helps manage non-stationarity while maintaining scalability during execution.

```mermaid
graph TD
    subgraph "MARL Paradigm"
        direction LR
        subgraph "Centralized Training" 
            CTraining["Global Information Available"]
            CTraining --> |"Train Critics"| GlobalInfo["All Agents'\n Observations & Actions"]
        end
        
        subgraph "Decentralized Execution"
            DExecution["Only Local Information"]
            DExecution --> |"Deploy Actors"| LocalInfo["Individual Agent's\n Observations Only"]
        end
    end
```

Sources: [MultiAgentDeepDeterministicPolicyGradient/models.py:1-340]()

## Multi-Agent Deep Deterministic Policy Gradient (MADDPG)

MADDPG extends DDPG to multi-agent settings by using the centralized training with decentralized execution paradigm. The algorithm was introduced in the paper "Multi-Agent Actor-Critic for Mixed Cooperative-Competitive Environments" and is designed to handle environments with continuous action spaces.

### MADDPG Architecture

```mermaid
graph TD
    subgraph "Environment"
        env["Multi-Agent Environment"]
    end
    
    subgraph "Agent System"
        subgraph "Agent 1"
            actor1["Actor Network"]
            critic1["Critic Network"]
            tactor1["Target Actor"]
            tcritic1["Target Critic"]
        end
        
        subgraph "Agent 2"
            actor2["Actor Network"]
            critic2["Critic Network"]
            tactor2["Target Actor"]
            tcritic2["Target Critic"]
        end
        
        buffer["Replay Buffer"]
    end
    
    %% Information flow during execution
    env -- "Observations 1" --> actor1
    env -- "Observations 2" --> actor2
    actor1 -- "Actions 1" --> env
    actor2 -- "Actions 2" --> env
    
    %% Information flow during training
    env -- "Rewards, Next States" --> buffer
    buffer -- "Experience Batches" --> critic1 & critic2
    
    %% Critic evaluates all agents' actions
    actor1 & actor2 -- "Actions" --> critic1 & critic2
    
    %% Update flows
    critic1 -- "Gradients" --> actor1
    critic2 -- "Gradients" --> actor2
    
    %% Soft updates
    actor1 -- "Soft Update" --> tactor1
    critic1 -- "Soft Update" --> tcritic1
    actor2 -- "Soft Update" --> tactor2
    critic2 -- "Soft Update" --> tcritic2
```

Sources: [MultiAgentDeepDeterministicPolicyGradient/models.py:103-339](), [MultiAgentDeepDeterministicPolicyGradient/readme.md:1-26]()

### Key Features of MADDPG

1. **Actor Networks**: Each agent has its own actor network that maps only its observations to actions
2. **Critic Networks**: Each agent has a critic network that evaluates actions of all agents given all observations
3. **Centralized Critics**: During training, critics have access to all agents' observations and actions
4. **Decentralized Actors**: During execution, actors only use their own observations
5. **Experience Replay**: Transitions are stored in a replay buffer and sampled for training
6. **Target Networks**: Each agent has target actor and critic networks for stability

## Implementation Details

The repository implements MADDPG for cooperative multi-agent environments, with a focus on scenarios from the Multi-Agent Particle Environment.

### Code Structure and Components

```mermaid
classDiagram
    class Actor {
        +action_high: float
        +action_dim: int
        +net: Sequential
        +forward(obs)
        +select_action(obs, noise_rate, epsilon)
    }
    
    class Critic {
        +action_high: float
        +net: Sequential
        +forward(obs, actions)
    }
    
    class MADDPG {
        +actors: list[Actor]
        +critics: list[Critic]
        +target_actors: list[Actor]
        +target_critics: list[Critic]
        +buffer: MemoryBuffer
        +learn()
        +_update_policy(transitions)
        +_soft_update_target(i)
        +_evaluate()
        +_save_model()
    }
    
    class MemoryBuffer {
        +capacity: int
        +n_agents: int
        +current_size: int
        +buffer: dict
        +lock: threading.Lock
        +store_transition(o, a, r, o_next)
        +_get_storage_idx(inc)
        +sample(batch_size)
    }
    
    MADDPG o-- Actor: contains
    MADDPG o-- Critic: contains
    MADDPG --> MemoryBuffer: uses
```

Sources: [MultiAgentDeepDeterministicPolicyGradient/models.py:15-63](), [MultiAgentDeepDeterministicPolicyGradient/models.py:66-100](), [MultiAgentDeepDeterministicPolicyGradient/models.py:103-339](), [MultiAgentDeepDeterministicPolicyGradient/memory.py:5-64]()

### Actor Network

The Actor network produces actions given only an agent's local observations:

- **Input**: Agent's observation (obs_dim)
- **Architecture**: 3 hidden layers with 64 neurons each and ReLU activations
- **Output**: Actions with tanh activation scaled by action_high

```python
# Architecture summary from models.py
self.net = nn.Sequential(
    nn.Linear(obs_dim, 64),
    nn.ReLU(),
    nn.Linear(64, 64),
    nn.ReLU(),
    nn.Linear(64, 64),
    nn.ReLU(),
    nn.Linear(64, action_dim),
    nn.Tanh(),
)
```

The Actor also provides a `select_action` method that implements an epsilon-greedy exploration policy with Gaussian noise.

Sources: [MultiAgentDeepDeterministicPolicyGradient/models.py:15-63]()

### Critic Network

The Critic network evaluates actions of all agents given all observations:

- **Input**: Concatenation of all agents' observations and actions
- **Architecture**: 3 hidden layers with 64 neurons each and ReLU activations
- **Output**: Scalar Q-value

```python
# Architecture summary from models.py
self.net = nn.Sequential(
    nn.Linear(sum(obs_dims) + sum(action_dims), 64),
    nn.ReLU(),
    nn.Linear(64, 64),
    nn.ReLU(),
    nn.Linear(64, 64),
    nn.ReLU(),
    nn.Linear(64, 1),
)
```

Sources: [MultiAgentDeepDeterministicPolicyGradient/models.py:66-100]()

### Memory Buffer

The Memory Buffer stores and samples transitions for all agents:

- **Storage**: Dictionary structure with separate arrays for each agent's observations, actions, rewards, and next observations
- **Sampling**: Random batch sampling for experience replay
- **Thread Safety**: Uses threading.Lock to ensure thread-safe operations

Sources: [MultiAgentDeepDeterministicPolicyGradient/memory.py:5-64]()

### Training Process

The MADDPG training process consists of the following steps:

1. Reset the environment and initialize agent observations
2. For each step in an episode:
   - Each agent selects an action using its actor with exploration noise
   - Environment steps forward using all agents' actions
   - Transitions are stored in the replay buffer
3. When enough experience is collected, sample a batch and update policies
4. Periodically evaluate the agents' performance
5. Save the trained model

```mermaid
flowchart TB
    start["Initialize Networks\nand Replay Buffer"]
    collect["Collect Experiences\n(Each agent selects actions)"]
    store["Store Transitions\nin Replay Buffer"]
    sample["Sample Batch\nfrom Replay Buffer"]
    update["Update Critics\nand Actors"]
    soft["Soft Update\nTarget Networks"]
    eval["Periodically\nEvaluate Performance"]
    save["Save Model"]
    
    start --> collect
    collect --> store
    store --> sample
    sample --> update
    update --> soft
    soft --> eval
    eval --> collect
    eval -- "Training Complete" --> save
```

Sources: [MultiAgentDeepDeterministicPolicyGradient/models.py:172-224](), [MultiAgentDeepDeterministicPolicyGradient/train.py:1-34]()

### Policy Update

The policy update is a crucial component of MADDPG:

1. For each agent:
   - Compute Q-targets using the agent's target critic and all agents' target actors
   - Update the critic to minimize the TD error
   - Update the actor to maximize the expected Q-value from the critic
   - Perform soft updates of target networks

The key distinction of MADDPG is that each agent's critic network takes as input all agents' observations and actions, but its actor network only takes its own observations.

Sources: [MultiAgentDeepDeterministicPolicyGradient/models.py:226-276](), [MultiAgentDeepDeterministicPolicyGradient/models.py:278-292]()

## Configuration and Usage

### Key Parameters

MADDPG has several important hyperparameters that can be configured in the `config.yaml` file:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| scenario_name | Name of the multi-agent scenario | simple_tag |
| max_episode_length | Maximum steps per episode | 100 |
| time_steps | Total time steps for training | 2,000,000 |
| lr_actor | Learning rate for actor networks | 0.0001 |
| lr_critic | Learning rate for critic networks | 0.003 |
| epsilon | Initial exploration factor | 0.1 |
| noise_rate | Initial noise rate for exploration | 0.1 |
| gamma | Discount factor | 0.95 |
| tau | Soft update rate | 0.05 |
| batch_size | Batch size for training | 10000 |
| buffer_size | Size of replay buffer | 500000 |
| eval_interval | Interval between evaluations | 1000 |
| eval_episodes | Number of episodes for evaluation | 10 |

Sources: [MultiAgentDeepDeterministicPolicyGradient/config.yaml:1-30]()

### Running MADDPG Training

To train MADDPG agents, use the `train.py` script in the MultiAgentDeepDeterministicPolicyGradient directory. The script:

1. Loads configuration from `config.yaml`
2. Creates the multi-agent environment
3. Initializes the MADDPG agent
4. Starts the learning process

```bash
# Example command to run training
python MultiAgentDeepDeterministicPolicyGradient/train.py
```

Sources: [MultiAgentDeepDeterministicPolicyGradient/train.py:1-34]()

### Environment Setup

The repository uses the Multi-Agent Particle Environment for MADDPG experiments. The `make_env` function in `utils.py` creates and configures the environment:

```python
# Summary of environment setup
scenario = scenarios.load(args["scenario_name"] + ".py").Scenario()
world = scenario.make_world()
env = MultiAgentEnv(world, scenario.reset_world, scenario.reward, scenario.observation)
```

The default scenario is `simple_tag`, where a team of cooperating agents tries to catch a set of adversaries.

Sources: [MultiAgentDeepDeterministicPolicyGradient/utils.py:16-35]()

## Results and Performance

The MADDPG implementation has been tested on multi-agent particle environments, showing increasing reward over time as the agents learn to coordinate.

Training curves from the repository show:
1. Increasing evaluation reward as training progresses
2. Decreasing actor and critic losses

Note that performance can vary depending on the specific scenario and hyperparameters.

Sources: [MultiAgentDeepDeterministicPolicyGradient/readme.md:20-25](), [MultiAgentDeepDeterministicPolicyGradient/figs/reward.jpg](), [MultiAgentDeepDeterministicPolicyGradient/figs/al.jpg]()

## Future Directions

As noted in the repository, potential improvements to the MADDPG implementation include:

1. **Parallelization**: Converting the agent loop to multi-threaded implementation to accelerate training
2. **Advanced Exploration**: Implementing more sophisticated exploration strategies
3. **Prioritized Experience Replay**: Adding prioritization to the replay buffer
4. **Multi-Agent Hierarchical RL**: Implementing hierarchical structures for better coordination

Sources: [MultiAgentDeepDeterministicPolicyGradient/readme.md:15-17]()

---


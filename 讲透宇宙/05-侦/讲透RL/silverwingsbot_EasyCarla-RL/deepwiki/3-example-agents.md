<!-- source: DeepWiki mcp.deepwiki.com · repo silverwingsbot/EasyCarla-RL · page 3 Example Agents · fetched 2026-12-07 -->

# Example Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [example/agents/__init__.py](example/agents/__init__.py)

</details>



This page provides an overview of the example reinforcement learning (RL) agent implementations included in the EasyCarla-RL repository. These agents demonstrate how to build advanced RL algorithms that interface with the CarlaEnv environment. For details about the environment itself, see [EasyCarla Environment](#2).

## Overview

The EasyCarla-RL repository includes example implementations of state-of-the-art reinforcement learning algorithms designed for autonomous driving tasks. These implementations serve as reference models and practical demonstrations of how to build and train agents using the EasyCarla environment.

The repository focuses primarily on diffusion-based reinforcement learning algorithms, which have shown promising results in continuous control tasks like autonomous driving. The included examples demonstrate how to structure agent code, handle observations and actions, and interface with the CarlaEnv environment.

**Agent Architecture Diagram**

```mermaid
graph TD
    subgraph "CarlaEnv"
        obs["Observations"]
        action["Actions"]
        reward["Rewards"]
        cost["Costs"]
    end

    subgraph "Agent Implementations"
        subgraph "DQL"
            actor["Actor (Diffusion Model)"]
            critic["Critic (Q-Network)"]
            dql_training["Training Loop"]
        end
        
        subgraph "BC"
            diffusion_bc["Diffusion BC Model"]
            bc_training["Training Loop"]
        end
    end

    subgraph "Utilities"
        data_sampler["Data Sampler"]
        logger["Logger"]
        pytorch_util["PyTorch Utilities"]
    end

    obs --> DQL
    obs --> BC
    DQL --> action
    BC --> action
    reward --> DQL
    cost --> DQL
    
    data_sampler --> DQL
    data_sampler --> BC
    logger --> DQL
    logger --> BC
    pytorch_util --> DQL
    pytorch_util --> BC
```

Sources: README.md

## Diffusion-Based Agents

The example implementations focus on diffusion-based RL algorithms, a cutting-edge approach that uses diffusion models for policy representation. Diffusion models have shown excellent capabilities in generating high-quality, diverse actions for complex control tasks.

Two primary diffusion-based approaches are implemented:

1. **Diffusion Q-Learning (DQL)** - An actor-critic method that uses a diffusion model as the actor (policy) and a Q-network as the critic for value estimation. For detailed implementation, see [Diffusion Q-Learning](#3.1.1).

2. **Behavior Cloning (BC)** - A supervised learning approach that uses a diffusion model to learn from demonstration data. For detailed implementation, see [Behavior Cloning](#3.1.2).

**Diffusion Model Process Diagram**

```mermaid
flowchart LR
    subgraph "Diffusion Policy"
        init["Initialize with Noise"] --> denoise["Iterative Denoising"]
        denoise --> action["Final Action"]
    end

    subgraph "Optimization"
        loss["Loss Calculation"] --> backprop["Backpropagation"]
        backprop --> update["Model Update"]
    end

    obs["Observation"] --> init
    action --> env["Environment"]
    env --> next_obs["Next Observation"]
    next_obs --> loss
```

Sources: README.md

## Example Usage

The repository includes a practical example of how to use these agents with the EasyCarla environment. The main example script demonstrates loading and running a pre-trained Diffusion Q-Learning agent.

**Agent Execution Flow Diagram**

```mermaid
sequenceDiagram
    participant Script as "run_dql_in_carla.py"
    participant Agent as "DQL Agent"
    participant Env as "CarlaEnv"
    participant CARLA as "CARLA Simulator"
    
    Script->>Agent: Load model checkpoint
    Script->>Env: Create environment
    Env->>CARLA: Initialize simulator
    
    loop Evaluation
        Env->>CARLA: Get state
        CARLA-->>Env: Return state info
        Env-->>Agent: Provide observation
        Agent->>Agent: Process with diffusion model
        Agent-->>Env: Return action
        Env->>CARLA: Apply action
        CARLA-->>Env: Return new state, reward, etc.
    end
    
    Script->>Script: Log performance metrics
```

Sources: README.md

## Implementation Structure

The example agents are structured in a modular way to facilitate understanding and extension. All agent implementations are located in the `example/` directory of the repository.

```
example/                   # Main example directory
├── agents/                # Agent implementations
│   ├── dql/               # Diffusion Q-Learning implementation
│   └── bc/                # Behavior Cloning implementation
├── params_dql/            # Parameters and model checkpoints
├── utils/                 # Utility functions
│   ├── data/              # Data handling utilities
│   ├── logging/           # Logging utilities
│   └── pytorch/           # PyTorch-specific utilities
└── run_dql_in_carla.py    # Example script for running DQL
```

Sources: README.md

## Running the Example Agent

To run the pre-trained Diffusion Q-Learning agent in the EasyCarla environment:

1. Ensure you have a running CARLA simulator
2. Navigate to the example directory
3. Run the example script:

```bash
cd example
python run_dql_in_carla.py
```

This script demonstrates:
- Loading a pre-trained RL model
- Initializing the EasyCarla environment
- Running the agent to evaluate performance
- Collecting and reporting metrics

For detailed information about the model architecture used in these agents, see [Model Architecture](#3.2).

Sources: README.md

## Relationship with Environment

The example agents interface with the EasyCarla environment through the standard OpenAI Gym API. This allows them to be used as reference implementations for developing your own agents.

**Agent-Environment Interaction Diagram**

```mermaid
graph TD
    subgraph "EasyCarla Environment"
        carla_env["CarlaEnv Class"]
        obs_space["Observation Space"]
        act_space["Action Space"]
        reward_func["Reward Function"]
        cost_func["Cost Function"]
    end
    
    subgraph "Example Agent"
        policy["Policy Network"]
        value["Value Network"]
        optimizer["Optimizer"]
        buffer["Experience Buffer"]
    end
    
    carla_env -- "obs_t" --> policy
    policy -- "action_t" --> carla_env
    carla_env -- "obs_t+1, reward, cost, done" --> buffer
    buffer --> optimizer
    optimizer --> policy
    optimizer --> value
```

Sources: README.md

The example implementations provide a practical demonstration of how to build and train reinforcement learning agents for autonomous driving tasks using the EasyCarla-RL framework. These examples can serve as starting points for developing your own agents or as benchmarks for evaluating new algorithms.

---


<!-- source: DeepWiki mcp.deepwiki.com · repo taherfattahi/ppo-rocket-landing · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This wiki provides comprehensive documentation for the PPO Rocket Landing project, a reinforcement learning implementation that trains an agent to successfully hover or land a rocket using the Proximal Policy Optimization (PPO) algorithm. The system simulates rocket physics and allows an agent to learn optimal control strategies through interaction with the environment.

For training details and configuration, see [Training Process](#5). For testing information, see [Testing and Evaluation](#5.2).

## Purpose and Scope

The PPO Rocket Landing project demonstrates the application of reinforcement learning to solve complex control problems. Specifically, it focuses on:

1. Training an agent to control a rocket in two distinct tasks: hovering and landing
2. Implementing the PPO algorithm with actor-critic networks
3. Providing visualization tools to monitor training progress
4. Offering a testing framework to evaluate trained agents

Sources: [README.md:1-5]()

## System Architecture

The system consists of several interconnected components that work together to train and test the rocket landing agent.

```mermaid
graph TD
    subgraph "Entry Points"
        train["train.py: Training Script"]
        test["test.py: Testing Script"]
    end
    
    subgraph "Core Components"
        ppo["PPO.py: PPO Algorithm"]
        rocket["rocket.py: Rocket Environment"]
        utils["utils.py: Utility Functions"]
    end
    
    subgraph "Neural Networks"
        actor["Actor Network"]
        critic["Critic Network"]
    end
    
    subgraph "Storage"
        logs["PPO_logs: Training Logs"]
        models["PPO_preTrained: Model Checkpoints"]
    end
    
    train --> ppo
    train --> rocket
    train --> utils
    train --> logs
    train --> models
    
    test --> ppo
    test --> rocket
    test --> models
    
    ppo --> actor
    ppo --> critic
```

**Key Components:**

- **Training Script** (`train.py`): Entry point for training the agent
- **Testing Script** (`test.py`): Entry point for evaluating trained agents
- **PPO Implementation** (`PPO.py`): Core reinforcement learning algorithm
- **Rocket Environment** (`rocket.py`): Simulation environment with physics
- **Utility Functions** (`utils.py`): Supporting functions for training and visualization

Sources: [README.md:154-163]()

## Reinforcement Learning Approach

The system uses Proximal Policy Optimization (PPO), a policy gradient method that optimizes a "surrogate" objective function while constraining policy updates to prevent destructively large changes.

```mermaid
flowchart TD
    subgraph "PPO Training Process"
        init["Initialize Actor & Critic Networks"]
        collect["Collect Experiences"]
        advantage["Calculate Advantages"]
        update["Update Policy with Clipping"]
        eval["Evaluate Performance"]
    end
    
    init --> collect
    collect --> advantage
    advantage --> update
    update --> eval
    eval -->|"Continue Training"| collect
```

**Core Algorithm Components:**

- **Actor Network**: Learns to select optimal actions based on the state
- **Critic Network**: Estimates the value function to evaluate states
- **Rollout Buffer**: Stores collected experiences for batch updates
- **PPO Clipping**: Constrains policy updates to prevent instability

Sources: [README.md:168-200]()

## State and Action Spaces

The agent interacts with the environment through well-defined state and action spaces.

### State Space (8-dimensional)

```mermaid
graph TD
    subgraph "State Vector Components"
        x["x: Horizontal Position"]
        y["y: Vertical Position"]
        vx["vx: Horizontal Velocity"]
        vy["vy: Vertical Velocity"]
        theta["θ: Rocket Angle"]
        vtheta["vθ: Angular Velocity"]
        t["t: Simulation Time"]
        phi["φ: Nozzle Angle"]
    end
    
    state["State Vector"] --> x & y & vx & vy & theta & vtheta & t & phi
```

### Action Space (9 discrete actions)

| Action | Thrust | Nozzle Angular Velocity |
|--------|--------|-------------------------|
| 0      | 0.2 g  | 0                       |
| 1      | 0.2 g  | +30°/s                  |
| 2      | 0.2 g  | -30°/s                  |
| 3      | 1.0 g  | 0                       |
| 4      | 1.0 g  | +30°/s                  |
| 5      | 1.0 g  | -30°/s                  |
| 6      | 2.0 g  | 0                       |
| 7      | 2.0 g  | +30°/s                  |
| 8      | 2.0 g  | -30°/s                  |

The agent must learn which combination of thrust and nozzle angle adjustments best achieves the hover or landing objective in different states.

Sources: [README.md:10-36](), [README.md:40-53]()

## Training Workflow

The training process follows a typical reinforcement learning workflow:

```mermaid
sequenceDiagram
    participant train as train.py
    participant ppo as PPO.py
    participant env as rocket.py
    participant buffer as Rollout Buffer
    participant utils as utils.py
    
    Note over train: Set hyperparameters
    train->>env: Initialize environment
    train->>ppo: Initialize agent
    
    loop For max_training_timesteps
        train->>env: Reset environment
        loop For each episode step
            env->>ppo: Current state
            ppo->>ppo: Select action
            ppo->>env: Apply action
            env->>env: Simulate physics
            env->>ppo: Next state, reward, done
            ppo->>buffer: Store experience
        end
        
        alt Every update_timestep
            ppo->>ppo: Calculate advantages
            loop For K_epochs
                ppo->>ppo: Update actor & critic
            end
        end
        
        alt Every print_freq
            train->>utils: Log progress
            utils->>utils: Update live plot
        end
        
        alt Every save_model_freq
            train->>train: Save model checkpoint
        end
    end
```

The training process involves:
1. Collecting experiences by interacting with the environment
2. Periodically updating the policy using the PPO algorithm
3. Logging training progress and saving model checkpoints

Sources: [README.md:112-134]()

## Quick Reference Guide

### Installation and Requirements

- Python 3.6+
- PyTorch
- NumPy
- Matplotlib

```bash
git clone https://github.com/taherfattahi/ppo-rocket-landing.git
cd ppo-rocket-landing
pip install torch numpy matplotlib
```

### Basic Usage

**Training:**
```bash
python train.py
```

**Testing:**
```bash
python test.py
```

### Key Hyperparameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `env_name` | Environment name | "RocketLanding" |
| `task` | Task type ('hover' or 'landing') | - |
| `max_ep_len` | Maximum timesteps per episode | - |
| `max_training_timesteps` | Total training timesteps | - |
| `update_timestep` | Timesteps between policy updates | - |
| `K_epochs` | Number of epochs for each PPO update | - |
| `eps_clip` | Clipping parameter for PPO | - |
| `gamma` | Discount factor | - |
| `lr_actor` | Learning rate for actor network | - |
| `lr_critic` | Learning rate for critic network | - |

Sources: [README.md:68-74](), [README.md:77-133](), [README.md:203-224]()

For detailed information on specific components, please refer to the following wiki pages:
- [System Architecture](#2) for a deeper look at system components
- [PPO Algorithm](#3) for details on the reinforcement learning implementation
- [Rocket Environment](#4) for information about the simulation environment
- [Training Process](#5) for in-depth explanation of the training workflow

---


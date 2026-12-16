<!-- source: DeepWiki mcp.deepwiki.com · repo taherfattahi/ppo-rocket-landing · page 2 System Architecture · fetched 2026-12-07 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PPO.py](PPO.py)
- [README.md](README.md)
- [__pycache__/rocket.cpython-311.pyc](__pycache__/rocket.cpython-311.pyc)

</details>



This page provides a high-level overview of the PPO Rocket Landing system's architecture, describing the main components and their relationships. The system is designed using a modular approach with clear separation between the reinforcement learning agent, environment simulation, and training/evaluation processes.

For detailed information about the specific PPO algorithm implementation, see [PPO Algorithm](#3). For in-depth coverage of the rocket environment, see [Rocket Environment](#4).

## High-Level Architecture Overview

The system consists of four primary components that work together to implement the reinforcement learning process for rocket landing:

```mermaid
graph TD
    subgraph "Training System"
        train["train.py"]
        test["test.py"]
    end
    
    subgraph "PPO Agent"
        PPO["PPO class"]
        ActorCritic["ActorCritic class"]
        RolloutBuffer["RolloutBuffer class"]
    end
    
    subgraph "Environment"
        Rocket["Rocket class"]
        Tasks["Hover/Landing Tasks"]
    end
    
    subgraph "Utilities"
        utils["utils.py"]
    end
    
    train --> PPO
    train --> Rocket
    train --> utils
    test --> PPO
    test --> Rocket
    test --> utils
    
    PPO --> ActorCritic
    PPO --> RolloutBuffer
    
    Rocket --> Tasks
```

Sources: [README.md:157-164](), [PPO.py:124-152]()

This modular architecture provides several advantages:
- Clean separation between the RL algorithm and environment
- Reusable components that can be applied to different tasks
- Clear division of responsibilities among modules

## Component Interactions

The system follows the standard reinforcement learning loop, with components interacting in a cycle of observations, actions, and rewards:

```mermaid
sequenceDiagram
    participant Train as train.py
    participant Agent as PPO
    participant Actor as ActorCritic
    participant Buffer as RolloutBuffer
    participant Env as Rocket Environment
    
    Train->>Agent: Initialize
    Train->>Env: Initialize
    
    loop For max_training_timesteps
        Train->>Env: Reset Environment
        Env->>Agent: Initial State
        
        loop For max_ep_len or until done
            Agent->>Actor: Forward State
            Actor->>Agent: Action Probability
            Agent->>Env: Execute Action
            Env->>Env: Simulate Physics
            Env->>Env: Calculate Reward
            Env->>Agent: Next State, Reward, Done
            Agent->>Buffer: Store Experience
        end
        
        alt Every update_timestep
            Agent->>Buffer: Get Experiences
            Agent->>Actor: Update Policy (K_epochs)
        end
        
        Train->>Train: Log Progress & Save Checkpoint
    end
```

Sources: [PPO.py:175-198](), [PPO.py:200-251]()

## Core Components

### PPO Implementation

The Proximal Policy Optimization (PPO) algorithm is implemented through three primary classes:

```mermaid
graph TD
    subgraph "PPO Implementation"
        PPO["PPO Class"]
        ActorCritic["ActorCritic Class"]
        RolloutBuffer["RolloutBuffer Class"]
        
        subgraph "Key Methods"
            select_action["select_action()"]
            update["update()"]
            save_load["save()/load()"]
            act["act()"]
            evaluate["evaluate()"]
        end
    end
    
    PPO --> ActorCritic
    PPO --> RolloutBuffer
    PPO --> select_action
    PPO --> update
    PPO --> save_load
    
    ActorCritic --> act
    ActorCritic --> evaluate
```

Sources: [PPO.py:20-35](), [PPO.py:38-121](), [PPO.py:124-152]()

The PPO implementation includes:
- `RolloutBuffer`: Stores collected experiences (states, actions, rewards, etc.)
- `ActorCritic`: Contains both policy (actor) and value (critic) networks
- `PPO`: Main class that orchestrates the algorithm, including experience collection and policy updates

### Neural Network Architecture

The actor and critic networks share a similar architecture but serve different purposes:

```mermaid
graph TD
    subgraph "Neural Networks"
        subgraph "Actor Network"
            actor_input["State Input (8d)"]
            actor_h1["Hidden Layer 1 (64 units, tanh)"]
            actor_h2["Hidden Layer 2 (64 units, tanh)"]
            actor_output["Output Layer (9 units)"]
            actor_activation["Softmax Activation"]
        end
        
        subgraph "Critic Network"
            critic_input["State Input (8d)"]
            critic_h1["Hidden Layer 1 (64 units, tanh)"]
            critic_h2["Hidden Layer 2 (64 units, tanh)"]
            critic_output["Output Layer (1 unit)"]
        end
    end
    
    actor_input --> actor_h1
    actor_h1 --> actor_h2
    actor_h2 --> actor_output
    actor_output --> actor_activation
    
    critic_input --> critic_h1
    critic_h1 --> critic_h2
    critic_h2 --> critic_output
```

Sources: [PPO.py:48-73]()

Both networks process the 8-dimensional state vector through two hidden layers with 64 units each. The actor network outputs a probability distribution over the 9 possible actions, while the critic network estimates the value of the current state.

### Rocket Environment

The `Rocket` class implements the environment interface and physics simulation:

```mermaid
graph TD
    subgraph "Rocket Environment"
        Rocket["Rocket Class"]
        
        subgraph "State Space (8d)"
            x["x: Horizontal Position"]
            y["y: Vertical Position"]
            vx["vx: Horizontal Velocity"]
            vy["vy: Vertical Velocity"]
            theta["θ: Rocket Angle"]
            vtheta["vθ: Angular Velocity"]
            t["t: Simulation Time"]
            phi["φ: Nozzle Angle"]
        end
        
        subgraph "Methods"
            reset["reset()"]
            step["step()"]
            calculate_reward["calculate_reward()"]
            check_crash["check_crash()"]
            check_landing["check_landing_success()"]
            render["render()"]
        end
        
        subgraph "Tasks"
            hover["Hover Task"]
            landing["Landing Task"]
        end
    end
    
    Rocket --> x
    Rocket --> y
    Rocket --> vx
    Rocket --> vy
    Rocket --> theta
    Rocket --> vtheta
    Rocket --> t
    Rocket --> phi
    
    Rocket --> reset
    Rocket --> step
    Rocket --> calculate_reward
    Rocket --> check_crash
    Rocket --> check_landing
    Rocket --> render
    
    Rocket --> hover
    Rocket --> landing
```

Sources: [README.md:40-52](), [rocket.py]() (inferred from the code structure in pycache)

The Rocket environment:
- Maintains the physical state of the rocket
- Implements the physics simulation for rocket movement
- Provides methods for the agent to interact with the environment
- Calculates rewards based on the task (hover or landing)
- Detects success and failure conditions

## Data Flow

The system's data flow revolves around the core reinforcement learning loop:

```mermaid
flowchart LR
    subgraph "Agent"
        State["State (8d vector)"] --> Actor["Actor Network"]
        Actor --> ActionProbs["Action Probabilities"]
        ActionProbs --> Action["Selected Action (0-8)"]
        
        State --> Critic["Critic Network"]
        Critic --> Value["State Value"]
        
        Experience["Experience Tuple"] --> Buffer["RolloutBuffer"]
    end
    
    subgraph "Environment"
        Physics["Physics Simulation"]
        RewardCalc["Reward Calculation"]
        StateObs["State Observation"]
    end
    
    Action --> Physics
    Physics --> StateObs
    Physics --> RewardCalc
    
    StateObs --> State
    
    State --> Experience
    Action --> Experience
    Value --> Experience
    RewardCalc --> Experience
    
    Buffer --> PolicyUpdate["Policy Update (PPO)"]
    PolicyUpdate --> Actor
    PolicyUpdate --> Critic
```

Sources: [PPO.py:175-198](), [PPO.py:200-251]()

## Action Space

The agent selects from 9 discrete actions, each representing a combination of thrust level and nozzle angular velocity:

| Action | Thrust | Nozzle Angular Velocity |
|--------|--------|-------------------------|
| 0      | 0.2 g  | 0°/s                    |
| 1      | 0.2 g  | +30°/s                  |
| 2      | 0.2 g  | -30°/s                  |
| 3      | 1.0 g  | 0°/s                    |
| 4      | 1.0 g  | +30°/s                  |
| 5      | 1.0 g  | -30°/s                  |
| 6      | 2.0 g  | 0°/s                    |
| 7      | 2.0 g  | +30°/s                  |
| 8      | 2.0 g  | -30°/s                  |

Sources: [README.md:10-36]()

## Training Configuration

The training process is configured through hyperparameters defined in the training script:

```mermaid
graph TD
    subgraph "Hyperparameters"
        env_params["Environment Parameters<br>- env_name<br>- task type<br>- max_ep_len"]
        
        ppo_params["PPO Parameters<br>- update_timestep<br>- K_epochs<br>- eps_clip<br>- gamma<br>- learning rates"]
        
        logging_params["Logging Parameters<br>- print_freq<br>- log_freq<br>- save_model_freq"]
    end
    
    env_params --> Training["Training Process"]
    ppo_params --> Training
    logging_params --> Training
```

Sources: [README.md:204-225]()

## Integration and File Structure

The system integration is reflected in the repository structure:

```mermaid
graph LR
    subgraph "Core Files"
        PPO_py["PPO.py<br>PPO implementation"]
        rocket_py["rocket.py<br>Environment simulation"]
        train_py["train.py<br>Training script"]
        test_py["test.py<br>Evaluation script"]
        utils_py["utils.py<br>Utility functions"]
    end
    
    subgraph "Generated Directories"
        logs["PPO_logs/<br>Training logs"]
        models["PPO_preTrained/<br>Model checkpoints"]
    end
    
    train_py --> PPO_py
    train_py --> rocket_py
    train_py --> utils_py
    train_py --> logs
    train_py --> models
    
    test_py --> PPO_py
    test_py --> rocket_py
    test_py --> utils_py
    test_py --> models
```

Sources: [README.md:157-164]()

## Summary

The PPO Rocket Landing system is built with a modular architecture that clearly separates the reinforcement learning algorithm from the environment. The PPO implementation follows standard practices with actor-critic networks, while the rocket environment provides a realistic physics simulation for the landing and hovering tasks.

The system demonstrates an effective application of modern reinforcement learning techniques to a challenging control problem, with components designed for reusability and clear separation of concerns.

---


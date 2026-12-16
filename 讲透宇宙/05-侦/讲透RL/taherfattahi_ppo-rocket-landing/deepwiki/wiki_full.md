# Page: Overview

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

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This guide provides concise instructions to quickly set up, train, and test a reinforcement learning agent for rocket hovering and landing tasks using Proximal Policy Optimization (PPO). For detailed information about the PPO algorithm, see [PPO Algorithm](#3), and for specifics about the rocket environment, see [Rocket Environment](#4).

## Prerequisites

Before starting, ensure you have the following:

- Python 3.6 or higher
- PyTorch
- NumPy
- Matplotlib
- CUDA-capable GPU (optional, but recommended for faster training)

## Installation

Follow these steps to set up the project environment:

1. Clone the repository:
```bash
git clone https://github.com/taherfattahi/ppo-rocket-landing.git
cd ppo-rocket-landing
```

2. Create and activate a virtual environment (optional but recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows use venv\Scripts\activate
```

3. Install required dependencies:
```bash
pip install torch numpy matplotlib
```

Sources: [README.md:77-97]()

## System Overview

The following diagram illustrates the key components you'll interact with:

```mermaid
flowchart TD
    subgraph "User Interface"
        train["train.py - Training Script"]
        test["test.py - Testing Script"]
    end
    
    subgraph "Core Components"
        ppo["PPO.py - PPO Algorithm"]
        rocket["rocket.py - Rocket Environment"]
    end
    
    subgraph "Storage"
        logs["PPO_logs/ - Training Logs"]
        models["PPO_preTrained/ - Saved Models"]
    end
    
    train --> ppo
    train --> rocket
    test --> ppo
    test --> rocket
    train --> logs
    train --> models
    test --> models
```

Sources: [README.md:155-164]()

## Training the Agent

To start training a rocket landing agent:

1. Run the training script:
```bash
python train.py
```

2. During training:
   - Progress information is displayed in the console
   - A real-time plot shows the moving average reward
   - Logs are saved to the `PPO_logs` directory
   - Model checkpoints are saved to `PPO_preTrained` directory

Sources: [README.md:115-133]()

## Training Process Workflow

```mermaid
sequenceDiagram
    participant User
    participant train.py
    participant PPO
    participant Rocket
    participant Storage
    
    User->>train.py: Execute script
    Note over train.py: Initialize parameters
    train.py->>PPO: Create PPO instance
    train.py->>Rocket: Create environment
    
    loop Training loop
        train.py->>Rocket: Reset environment
        loop Episode
            Rocket->>PPO: State observation
            PPO->>PPO: Select action
            PPO->>Rocket: Execute action
            Rocket->>PPO: Return state, reward, done
            PPO->>PPO: Store experience
        end
        
        train.py->>PPO: Update policy
        train.py->>Storage: Log metrics
        
        alt Every save_model_freq steps
            train.py->>Storage: Save model checkpoint
        end
    end
```

Sources: [README.md:117-129]()

## Testing the Trained Agent

To test a previously trained agent:

1. Ensure you have a trained model in the `PPO_preTrained/RocketLanding/` directory
2. Run the testing script:
```bash
python test.py
```
3. The script will load the model and visualize the agent's performance

Sources: [README.md:135-151]()

## Key Configuration Parameters

You can customize training by modifying these parameters in `train.py`:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `env_name` | Environment name | 'RocketLanding' |
| `task` | Task type ('hover' or 'landing') | 'landing' |
| `max_ep_len` | Maximum timesteps per episode | 1500 |
| `max_training_timesteps` | Total training timesteps | 3e6 |
| `update_timestep` | Timesteps between policy updates | 4000 |
| `K_epochs` | Number of epochs per update | 40 |
| `eps_clip` | PPO clipping parameter | 0.2 |
| `gamma` | Discount factor | 0.99 |
| `lr_actor` | Actor learning rate | 0.0003 |
| `lr_critic` | Critic learning rate | 0.001 |

Sources: [README.md:203-225]()

## Environment and Action Space

The rocket environment provides the following action space:

```mermaid
graph TD
    subgraph "Action Space"
        thrust["Thrust Levels"]
        nozzle["Nozzle Angular Velocities"]
    end
    
    thrust --> low["0.2 × g"]
    thrust --> medium["1.0 × g"] 
    thrust --> high["2.0 × g"]
    
    nozzle --> none["0 (No rotation)"]
    nozzle --> positive["+30°/s"]
    nozzle --> negative["-30°/s"]
    
    subgraph "9 Combined Actions"
        a0["Action 0: 0.2g, 0°/s"]
        a1["Action 1: 0.2g, +30°/s"]
        a2["Action 2: 0.2g, -30°/s"]
        a3["Action 3: 1.0g, 0°/s"]
        a4["Action 4: 1.0g, +30°/s"]
        a5["Action 5: 1.0g, -30°/s"]
        a6["Action 6: 2.0g, 0°/s"]
        a7["Action 7: 2.0g, +30°/s"]
        a8["Action 8: 2.0g, -30°/s"]
    end
```

Sources: [README.md:10-36]()

## Monitoring Training Progress

During training, you can monitor progress through:

1. Console output showing episode rewards and averages
2. Real-time matplotlib plot showing reward trends
3. Log files in the `PPO_logs` directory

Example of expected training progression:

![RewardsChart](images/rewards-timesteps.png)

Sources: [README.md:117-129]()

## Troubleshooting

Common issues and solutions:

- **CUDA Error**: If you encounter CUDA-related errors, ensure PyTorch is properly installed with CUDA support. Verify with:
  ```python
  import torch
  print(torch.cuda.is_available())
  ```
  
- **Missing Dependencies**: If you encounter import errors, ensure all dependencies are installed:
  ```bash
  pip install torch numpy matplotlib
  ```

- **No Saved Model Found**: When testing, ensure a model has been trained and saved in the `PPO_preTrained/RocketLanding/` directory.

Sources: [README.md:98-109]()

## Next Steps

After successfully running the basic training and testing:

- Experiment with different hyperparameters in `train.py`
- Try different tasks ('hover' vs 'landing')
- Explore [Actor-Critic Networks](#3.1) to understand the neural network architecture
- Learn about the [Physics Simulation](#4.3) behind the rocket environment

For in-depth information about the training process, see [Training Process](#5).

Sources: [README.md:133-134](), [README.md:203-225]()

---

# Page: System Architecture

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

# Page: PPO Algorithm

# PPO Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PPO.py](PPO.py)
- [README.md](README.md)
- [__pycache__/PPO.cpython-311.pyc](__pycache__/PPO.cpython-311.pyc)

</details>



This page documents the Proximal Policy Optimization (PPO) algorithm implementation used for training the rocket landing agent. PPO is a policy gradient method that improves upon traditional approaches by using a clipped surrogate objective, making it more stable and sample-efficient.

For details about the specific actor and critic neural network architectures, see [Actor-Critic Networks](#3.1). For information about how experiences are collected during training, see [Rollout Buffer and Experience Collection](#3.2).

## Algorithm Fundamentals

PPO addresses a key challenge in policy gradient methods: determining the appropriate step size for policy updates. Taking steps that are too large can lead to performance collapse, while steps that are too small result in slow learning. PPO solves this by using a clipped surrogate objective function:

```mermaid
graph TD
    subgraph "PPO Core Objective"
        objective["L<sup>CLIP</sup>(θ) = E[min(r<sub>t</sub>(θ)A<sub>t</sub>, clip(r<sub>t</sub>(θ), 1-ε, 1+ε)A<sub>t</sub>)]"]
    end

    subgraph "Probability Ratio"
        ratio["r<sub>t</sub>(θ) = π<sub>θ</sub>(a<sub>t</sub>|s<sub>t</sub>) / π<sub>θ_old</sub>(a<sub>t</sub>|s<sub>t</sub>)"]
    end
    
    objective --> advantage["Advantage Estimation: A<sub>t</sub>"]
    ratio --> objective
    advantage --> final["Policy Update via Gradient Ascent"]
    objective --> final
```

The clipping mechanism restricts the probability ratio to stay within the range [1-ε, 1+ε], preventing excessively large policy updates that might destabilize training.

Sources: [PPO.py:236-240](), [README.md:168-175]()

## Implementation Architecture

The PPO implementation consists of three main components that work together to enable efficient reinforcement learning:

```mermaid
classDiagram
    class PPO {
        -RolloutBuffer buffer
        -ActorCritic policy
        -ActorCritic policy_old
        -float gamma
        -float eps_clip
        -int K_epochs
        -Optimizer optimizer
        +select_action(state)
        +update()
        +save(checkpoint_path)
        +load(checkpoint_path)
    }
    
    class ActorCritic {
        -nn.Sequential actor
        -nn.Sequential critic
        -bool has_continuous_action_space
        -float action_var
        +act(state)
        +evaluate(state, action)
    }
    
    class RolloutBuffer {
        -actions[]
        -states[]
        -logprobs[]
        -rewards[]
        -state_values[]
        -is_terminals[]
        +clear()
    }
    
    PPO --> RolloutBuffer : stores experiences in
    PPO --> ActorCritic : maintains current policy
    PPO --> ActorCritic : maintains old policy
```

This architecture separates experience storage from policy representation and allows for stable policy updates through maintaining both current and old policy networks.

Sources: [PPO.py:20-35](), [PPO.py:38-121](), [PPO.py:124-258]()

## Experience Collection Process

Before updating the policy, the agent must interact with the environment to collect experiences. This process is handled by the `select_action` method:

```mermaid
flowchart LR
    state["Environment State"] --> policy["Policy Network (policy_old)"]
    policy --> distribution["Action Distribution"]
    distribution --> sample["Sample Action"]
    
    subgraph "Store Experience in Buffer"
        state2["State"] --> buffer["RolloutBuffer"]
        action["Action"] --> buffer
        logprob["Action Log Probability"] --> buffer
        value["State Value"] --> buffer
    end
    
    sample --> action
    sample --> logprob
    state --> state2
    policy --> value
```

The agent maintains separate paths for continuous and discrete action spaces:
- For continuous actions: Actor outputs action means, samples from a Multivariate Normal distribution
- For discrete actions: Actor outputs action probabilities, samples from a Categorical distribution

Sources: [PPO.py:175-198](), [PPO.py:86-100]()

## PPO Update Procedure

The core of PPO is its policy update mechanism, which happens after collecting sufficient experiences:

```mermaid
flowchart TD
    buffer["Experiences in RolloutBuffer"]
    buffer --> rewards["1. Calculate Discounted Rewards"]
    rewards --> normalize["2. Normalize Rewards"]
    normalize --> advantages["3. Compute Advantages"]
    
    subgraph "For K_epochs iterations"
        advantages --> evaluate["4. Evaluate Actions with Current Policy"]
        evaluate --> ratios["5. Calculate Probability Ratios"]
        ratios --> clip["6. Apply Clipping"]
        clip --> loss["7. Compute Combined Loss:
        Policy Loss + Value Loss - Entropy Bonus"]
        loss --> gradient["8. Compute Gradients"]
        gradient --> update["9. Update Network Parameters"]
    end
    
    update --> copy["10. Copy Updated Policy to Old Policy"]
    copy --> clear["11. Clear Buffer"]
```

The key steps in this procedure include:

1. **Monte Carlo Reward Calculation**: Compute discounted rewards working backwards through the trajectory
2. **Advantage Estimation**: Calculate advantages as the difference between rewards and value estimates
3. **Policy Evaluation**: Compute log probabilities and values for the collected state-action pairs
4. **Surrogate Loss Calculation**: Apply the clipped objective function to limit policy changes
5. **Policy Update**: Optimize the policy and value networks with the combined loss

Sources: [PPO.py:200-251](), [PPO.py:233-240]()

## Algorithm Implementation Details

Let's examine the specific implementation of key PPO components:

### Policy Ratio and Clipped Objective

The core of PPO is the calculation of probability ratios and the application of clipping:

```
# Finding the ratio (pi_theta / pi_theta_old)
ratios = torch.exp(logprobs - old_logprobs.detach())

# Finding Surrogate Loss  
surr1 = ratios * advantages
surr2 = torch.clamp(ratios, 1-self.eps_clip, 1+self.eps_clip) * advantages

# final loss of clipped objective PPO
loss = -torch.min(surr1, surr2) + 0.5 * self.MseLoss(state_values, rewards) - 0.01 * dist_entropy
```

This implementation follows the PPO paper closely, with the addition of a value function loss term and an entropy bonus for exploration.

Sources: [PPO.py:233-240]()

### Network Architecture

The Actor-Critic networks share a similar structure but with different outputs:

| Network | Architecture | Output Activation | Output Dimension |
|---------|--------------|-------------------|------------------|
| Actor (Discrete) | FC(state_dim, 64) → Tanh → FC(64, 64) → Tanh → FC(64, action_dim) | Softmax | action_dim |
| Actor (Continuous) | FC(state_dim, 64) → Tanh → FC(64, 64) → Tanh → FC(64, action_dim) | Tanh | action_dim |
| Critic | FC(state_dim, 64) → Tanh → FC(64, 64) → Tanh → FC(64, 1) | None | 1 |

These networks are relatively simple feed-forward neural networks with two hidden layers.

Sources: [PPO.py:48-73]()

## PPO Training Flow

The following diagram shows how the PPO algorithm integrates with the overall training process:

```mermaid
sequenceDiagram
    participant Train as train.py
    participant Agent as PPO Agent
    participant Env as Rocket Environment
    participant Buffer as RolloutBuffer
    
    Train->>Agent: Initialize(state_dim, action_dim, hyperparams)
    Train->>Env: Initialize
    
    loop For max_training_timesteps
        Env->>Train: Initial State
        
        loop For timesteps in episode
            Train->>Agent: select_action(state)
            Agent->>Buffer: Store state, action, logprob, value
            Agent->>Train: Return action
            Train->>Env: Step(action)
            Env->>Train: next_state, reward, done
            Train->>Agent: Store reward, done in buffer
        end
        
        alt If update_timestep reached
            Train->>Agent: update()
            Agent->>Agent: Calculate advantages
            loop For K_epochs
                Agent->>Agent: Compute surrogate loss
                Agent->>Agent: Backpropagate and update policy
            end
            Agent->>Agent: Copy policy to policy_old
        end
        
        Train->>Train: Log and save model if needed
    end
```

This sequence shows how the PPO agent integrates with the training loop, collecting experiences and periodically updating its policy.

Sources: [PPO.py:200-251](), [README.md:112-135]()

## Key Hyperparameters

The performance of PPO is influenced by several key hyperparameters:

| Parameter | Description | Typical Value | Impact |
|-----------|-------------|---------------|--------|
| `lr_actor` | Learning rate for actor network | 0.0003 | Controls policy update step size |
| `lr_critic` | Learning rate for critic network | 0.001 | Controls value function learning speed |
| `gamma` | Discount factor | 0.99 | Determines value of future rewards |
| `eps_clip` | Clipping parameter | 0.2 | Limits policy update magnitude |
| `K_epochs` | Policy update iterations | 4-80 | More epochs = more learning from same data |
| `action_std_init` | Initial action std (continuous only) | 0.6 | Controls exploration in continuous spaces |

These hyperparameters must be carefully tuned for specific environments to achieve optimal performance.

Sources: [PPO.py:125-147](), [README.md:213-225]()

## Saving and Loading Models

The PPO implementation provides methods to save trained models and load them for evaluation:

```python
# Saving model
def save(self, checkpoint_path):
    torch.save(self.policy_old.state_dict(), checkpoint_path)

# Loading model
def load(self, checkpoint_path):
    self.policy_old.load_state_dict(torch.load(checkpoint_path, map_location=lambda storage, loc: storage))
    self.policy.load_state_dict(torch.load(checkpoint_path, map_location=lambda storage, loc: storage))
```

This allows for the persistence of trained policies, which can later be used for testing or as starting points for further training.

Sources: [PPO.py:253-258]()

## PPO Advantages for Rocket Landing

PPO offers several advantages for the rocket landing task:

1. **Sample Efficiency**: Makes good use of collected experiences through multiple policy update iterations
2. **Stability**: Clipped objective prevents destructive policy updates
3. **Flexibility**: Handles both discrete action spaces (like the rocket's thrust levels and nozzle angles)
4. **Simplicity**: Relatively straightforward implementation compared to other advanced RL methods

These characteristics make PPO well-suited for complex control tasks like rocket landing, where sample efficiency and stability are critical.

Sources: [README.md:56-64](), [README.md:168-175]()

---

# Page: Actor-Critic Networks

# Actor-Critic Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PPO.py](PPO.py)
- [README.md](README.md)
- [__pycache__/PPO.cpython-311.pyc](__pycache__/PPO.cpython-311.pyc)

</details>



This page documents the Actor-Critic neural network architecture used in the PPO-based rocket landing system. Actor-Critic networks form the core learning components of the PPO algorithm, enabling the agent to both select actions (Actor) and estimate their expected values (Critic). For details about how these networks are used in the training process, see [PPO Algorithm](#3) and [Rollout Buffer and Experience Collection](#3.2).

## Overview

The Actor-Critic architecture combines two neural networks in a single implementation:

1. **Actor Network**: Policy function that maps states to actions (either action probabilities for discrete action spaces or action means for continuous action spaces)
2. **Critic Network**: Value function that estimates the expected return of being in a particular state

Together, these networks enable the agent to both take actions in the environment and learn from the feedback it receives.

```mermaid
flowchart TD
    subgraph "ActorCritic Class"
        subgraph "Actor Network"
            actor_in["Input (state)"]
            actor_h1["Hidden Layer 1 (64 units)"]
            actor_h2["Hidden Layer 2 (64 units)"]
            actor_out["Output Layer (action_dim)"]
            actor_dist["Action Distribution"]
            
            actor_in --> actor_h1
            actor_h1 --> actor_h2
            actor_h2 --> actor_out
            actor_out --> actor_dist
        end
        
        subgraph "Critic Network"
            critic_in["Input (state)"]
            critic_h1["Hidden Layer 1 (64 units)"]
            critic_h2["Hidden Layer 2 (64 units)"]
            critic_out["Output Layer (1 unit)"]
            
            critic_in --> critic_h1
            critic_h1 --> critic_h2
            critic_h2 --> critic_out
        end
    end
```

Sources: [PPO.py:38-73]()

## Network Architecture

### ActorCritic Class

The `ActorCritic` class implements both the actor and critic networks in a single class, allowing for shared training and evaluation.

```mermaid
classDiagram
    class ActorCritic {
        +has_continuous_action_space: bool
        +action_dim: int
        +action_var: tensor
        +actor: Sequential
        +critic: Sequential
        +__init__(state_dim, action_dim, has_continuous_action_space, action_std_init)
        +set_action_std(new_action_std)
        +act(state)
        +evaluate(state, action)
    }
    
    note for ActorCritic "Handles both discrete and continuous action spaces"
```

Sources: [PPO.py:38-121]()

### Network Structures

Both actor and critic networks are implemented as simple feedforward neural networks with two hidden layers of 64 units each and Tanh activation functions.

#### Actor Network (Discrete Action Space)
- Input: State vector (8-dimensional for rocket environment)
- Hidden Layer 1: 64 units with Tanh activation
- Hidden Layer 2: 64 units with Tanh activation
- Output Layer: action_dim units (9 for rocket actions) with Softmax activation
- Output: Action probabilities

```python
nn.Sequential(
    nn.Linear(state_dim, 64),
    nn.Tanh(),
    nn.Linear(64, 64),
    nn.Tanh(),
    nn.Linear(64, action_dim),
    nn.Softmax(dim=-1)
)
```

#### Actor Network (Continuous Action Space)
- Input: State vector
- Hidden Layer 1: 64 units with Tanh activation
- Hidden Layer 2: 64 units with Tanh activation
- Output Layer: action_dim units with Tanh activation
- Output: Action means

```python
nn.Sequential(
    nn.Linear(state_dim, 64),
    nn.Tanh(),
    nn.Linear(64, 64),
    nn.Tanh(),
    nn.Linear(64, action_dim),
    nn.Tanh()
)
```

#### Critic Network
- Input: State vector
- Hidden Layer 1: 64 units with Tanh activation
- Hidden Layer 2: 64 units with Tanh activation
- Output Layer: 1 unit (no activation)
- Output: Estimated state value V(s)

```python
nn.Sequential(
    nn.Linear(state_dim, 64),
    nn.Tanh(),
    nn.Linear(64, 64),
    nn.Tanh(),
    nn.Linear(64, 1)
)
```

Sources: [PPO.py:47-73]()

## Action Distribution Handling

The `ActorCritic` class handles different action spaces by using appropriate probability distributions:

```mermaid
flowchart LR
    subgraph "Action Distribution Handling"
        state["State"]
        
        subgraph "Continuous Action Space"
            action_mean["Action Mean"]
            cov_mat["Covariance Matrix"]
            mvn["MultivariateNormal Distribution"]
            
            action_mean --> mvn
            cov_mat --> mvn
        end
        
        subgraph "Discrete Action Space"
            action_probs["Action Probabilities"]
            cat["Categorical Distribution"]
            
            action_probs --> cat
        end
        
        state --> action_mean
        state --> action_probs
        
        mvn --> sample["Sample Action"]
        cat --> sample
    end
```

For discrete action spaces (used in the rocket landing environment):
1. The actor outputs a probability distribution over the 9 possible actions
2. Actions are sampled from a categorical distribution
3. Each action combines a thrust level and nozzle angular velocity

For continuous action spaces:
1. The actor outputs the mean of a multivariate normal distribution
2. The action variance is maintained as a separate parameter
3. Actions are sampled from this distribution

Sources: [PPO.py:86-101](), [PPO.py:102-121]()

## Key Methods

### act(state)

The `act` method is used during environment interaction to select actions:

```mermaid
sequenceDiagram
    participant PPO as "PPO Agent"
    participant AC as "ActorCritic"
    participant Env as "Environment"
    
    PPO->>AC: select_action(state)
    AC->>AC: act(state)
    
    alt Continuous Action Space
        AC->>AC: actor(state) → action_mean
        AC->>AC: Create MultivariateNormal distribution
        AC->>AC: Sample action
    else Discrete Action Space
        AC->>AC: actor(state) → action_probs
        AC->>AC: Create Categorical distribution
        AC->>AC: Sample action
    end
    
    AC->>AC: critic(state) → state_val
    AC-->>PPO: action, action_logprob, state_val
    PPO->>Env: Execute action
```

This method:
1. Passes the state through the actor network to get action parameters
2. Creates an appropriate distribution based on these parameters
3. Samples an action from this distribution
4. Computes the log probability of the selected action
5. Passes the state through the critic network to get a value estimate
6. Returns the action, its log probability, and the state value

Sources: [PPO.py:86-101](), [PPO.py:175-198]()

### evaluate(state, action)

The `evaluate` method is used during policy updates to evaluate previously taken actions:

```mermaid
sequenceDiagram
    participant PPO as "PPO Agent"
    participant AC as "ActorCritic"
    
    PPO->>AC: update()
    PPO->>AC: evaluate(old_states, old_actions)
    
    alt Continuous Action Space
        AC->>AC: actor(state) → action_mean
        AC->>AC: Create MultivariateNormal distribution
    else Discrete Action Space
        AC->>AC: actor(state) → action_probs
        AC->>AC: Create Categorical distribution
    end
    
    AC->>AC: Compute log_prob(action)
    AC->>AC: Compute entropy()
    AC->>AC: critic(state) → state_values
    AC-->>PPO: action_logprobs, state_values, dist_entropy
```

This method:
1. Evaluates the log probability of actions under the current policy
2. Calculates the entropy of the action distribution
3. Estimates state values using the critic
4. Returns these values for use in the PPO update

Sources: [PPO.py:102-121](), [PPO.py:200-251]()

## Integration with PPO Algorithm

The Actor-Critic networks are integrated into the PPO algorithm in the following ways:

1. **Policy Representation**: The `ActorCritic` class represents the policy π_θ in the PPO algorithm
2. **Action Selection**: During environment interaction, the actor network selects actions
3. **Value Estimation**: The critic network estimates state values for advantage calculation
4. **Policy Clipping**: During updates, the log probabilities from the actor are used in the PPO clipped objective
5. **Value Loss**: The critic network is updated to minimize the mean squared error between predicted values and target returns
6. **Entropy Bonus**: The entropy of the actor's distribution is used as a regularization term in the loss function

```mermaid
flowchart TD
    subgraph "PPO Algorithm"
        subgraph "Data Collection"
            select["select_action(state)"]
            buffer["RolloutBuffer"]
            
            select --> buffer
        end
        
        subgraph "Policy Update"
            advantage["Calculate Advantages"]
            objective["PPO Clipped Objective"]
            value_loss["Value Loss"]
            entropy["Entropy Bonus"]
            total_loss["Total Loss"]
            
            advantage --> objective
            objective --> total_loss
            value_loss --> total_loss
            entropy --> total_loss
        end
    end
    
    subgraph "ActorCritic Networks"
        actor["Actor Network"]
        critic["Critic Network"]
    end
    
    select --> actor
    critic --> advantage
    actor --> objective
    critic --> value_loss
    actor --> entropy
    total_loss --> actor
    total_loss --> critic
```

Sources: [PPO.py:124-251]()

## Policy Maintenance

The PPO algorithm maintains two instances of the `ActorCritic` networks:

1. **Current Policy** (`self.policy`): Used for computing gradients and updated during training
2. **Old Policy** (`self.policy_old`): Used for action selection during environment interaction and for computing policy ratios during updates

After each update, the parameters of the current policy are copied to the old policy:

```python
# Copy new weights into old policy
self.policy_old.load_state_dict(self.policy.state_dict())
```

This mechanism is essential for the stability of the PPO algorithm, as it ensures that the policy used for data collection is only updated after a complete policy optimization step.

Sources: [PPO.py:124-152](), [PPO.py:247-248]()

## Training Process

During training, the Actor-Critic networks are updated as follows:

```mermaid
flowchart TD
    subgraph "PPO Training Process"
        collect["Collect Experiences"]
        process["Process Experiences"]
        update["Update Networks"]
        
        collect --> process
        process --> update
        
        subgraph "Update Loop (K epochs)"
            evaluate["Evaluate Actions"]
            compute_ratio["Compute Policy Ratio"]
            clip_objective["Compute Clipped Objective"]
            value_loss["Compute Value Loss"]
            entropy_bonus["Compute Entropy Bonus"]
            total_loss["Compute Total Loss"]
            backprop["Backpropagate Gradients"]
            
            evaluate --> compute_ratio
            compute_ratio --> clip_objective
            evaluate --> value_loss
            evaluate --> entropy_bonus
            clip_objective --> total_loss
            value_loss --> total_loss
            entropy_bonus --> total_loss
            total_loss --> backprop
        end
    end
    
    subgraph "ActorCritic Networks"
        actor["Actor Network"]
        critic["Critic Network"]
    end
    
    evaluate --> actor
    evaluate --> critic
    backprop --> actor
    backprop --> critic
```

The update includes:

1. Evaluating actions using the current policy
2. Computing policy ratios between new and old policies
3. Calculating the clipped surrogate objective
4. Computing value loss and entropy bonus
5. Backpropagating the total loss to update both networks

The loss function combines three components:
- Clipped surrogate objective for the actor
- Mean squared error for the critic
- Entropy bonus for exploration

```python
loss = -torch.min(surr1, surr2) + 0.5 * self.MseLoss(state_values, rewards) - 0.01 * dist_entropy
```

Sources: [PPO.py:200-246]()

## Conclusion

The Actor-Critic networks form the core of the PPO algorithm's learning capabilities in the rocket landing system. By combining policy and value estimation into a unified architecture, they enable the agent to learn both what actions to take and how valuable different states are. The specific implementation with discrete action spaces allows the agent to learn a probability distribution over the 9 possible rocket control actions, selecting the optimal thrust and nozzle angle adjustments for successful hovering or landing.

---

# Page: Rollout Buffer and Experience Collection

# Rollout Buffer and Experience Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PPO.py](PPO.py)
- [__pycache__/PPO.cpython-311.pyc](__pycache__/PPO.cpython-311.pyc)

</details>



## Purpose and Scope

This document details the Rollout Buffer system and experience collection process in the PPO Rocket Landing implementation. The rollout buffer is a critical component that stores agent experiences during environmental interactions, which are later used for policy updates. This page explains the buffer structure, how experiences are collected, and how they're utilized in the PPO algorithm's learning process.

For information about the Actor-Critic networks that generate these experiences, see [Actor-Critic Networks](#3.1).

## Rollout Buffer Structure

The rollout buffer is implemented as a straightforward data structure that temporarily stores trajectory information collected during agent-environment interactions.

```mermaid
classDiagram
    class RolloutBuffer {
        +List actions
        +List states
        +List logprobs
        +List rewards
        +List state_values
        +List is_terminals
        +__init__()
        +clear()
    }
    
    note for RolloutBuffer "Stores experiences\nfor PPO updates"
```

Sources: [PPO.py:20-35]()

The `RolloutBuffer` class maintains six parallel lists that store different aspects of the agent's experience:

| Field | Type | Description |
|-------|------|-------------|
| `states` | List | States encountered during interaction |
| `actions` | List | Actions taken by the agent |
| `logprobs` | List | Log probabilities of selected actions |
| `rewards` | List | Rewards received from the environment |
| `state_values` | List | Value function estimates for each state |
| `is_terminals` | List | Boolean flags indicating episode termination |

The buffer provides two methods:
- `__init__()`: Initializes empty lists for all experience components
- `clear()`: Removes all stored experiences by deleting list contents

## Experience Collection Flow

The experience collection process involves multiple components working together to gather and store agent-environment interactions.

```mermaid
sequenceDiagram
    participant PPO as "PPO Agent"
    participant Policy as "Policy_old (ActorCritic)"
    participant Buffer as "RolloutBuffer"
    participant Env as "Rocket Environment"
    
    PPO->>Policy: act(state)
    Policy-->>PPO: action, action_logprob, state_val
    PPO->>Buffer: Append state
    PPO->>Buffer: Append action
    PPO->>Buffer: Append action_logprob
    PPO->>Buffer: Append state_val
    PPO->>Env: Execute action
    Env-->>PPO: next_state, reward, done
    PPO->>Buffer: Append reward
    PPO->>Buffer: Append done (is_terminal)
```

Sources: [PPO.py:175-198]()

The central method for experience collection is `select_action` in the PPO class, which:

1. Receives the current state observation from the environment
2. Converts the state to a PyTorch tensor
3. Passes the state to the policy network to obtain:
   - An action to take
   - The log probability of that action
   - The estimated state value
4. Stores these components in the rollout buffer
5. Returns the action to be executed in the environment

The code handles both continuous and discrete action spaces:

```python
# For continuous action spaces
with torch.no_grad():
    state = torch.FloatTensor(state).to(device)
    action, action_logprob, state_val = self.policy_old.act(state)

self.buffer.states.append(state)
self.buffer.actions.append(action)
self.buffer.logprobs.append(action_logprob)
self.buffer.state_values.append(state_val)
```

While not explicitly shown in the provided method, the training loop completes the experience collection by adding rewards and terminal flags to the buffer after each environment step.

## Buffer Integration in PPO Training

The rollout buffer integrates directly into the PPO algorithm's learning process. The following diagram shows how the buffer fits into the broader PPO training system:

```mermaid
flowchart TD
    subgraph "Experience Collection"
        select["select_action()"]
        env["Environment Step"]
        store["Store Experience"]
    end
    
    subgraph "PPO Update"
        disc["Compute Discounted Rewards"]
        adv["Calculate Advantages"]
        ppo["PPO Objective Optimization"]
        clear["Clear Buffer"]
    end
    
    subgraph "RolloutBuffer"
        states["states[]"]
        actions["actions[]"]
        logprobs["logprobs[]"]
        rewards["rewards[]"]
        values["state_values[]"]
        terminals["is_terminals[]"]
    end
    
    select --> |"Generate"|actions & logprobs & values
    env --> |"Produce"|rewards & terminals
    store --> |"Fill"|states
    
    RolloutBuffer --> |"Provide Data"|disc
    disc --> adv
    adv --> ppo
    ppo --> clear
    clear --> |"Reset"|RolloutBuffer
```

Sources: [PPO.py:124-257]()

## Processing Experiences for Learning

When the PPO algorithm updates its policy, it processes the collected experiences in several steps:

1. **Computing Discounted Rewards**: The algorithm calculates discounted rewards using a backward pass through the trajectory.
2. **Normalizing Rewards**: The rewards are normalized to have zero mean and unit variance for training stability.
3. **Converting Buffer Data to Tensors**: The lists in the buffer are converted to PyTorch tensors.
4. **Calculating Advantages**: The algorithm computes advantages as the difference between discounted rewards and state values.

```mermaid
flowchart LR
    subgraph "Buffer Contents"
        buffer["RolloutBuffer Data"]
    end
    
    subgraph "Processing Steps"
        rewards["Calculate Discounted Rewards"]
        normalize["Normalize Rewards"]
        tensors["Convert Lists to Tensors"]
        advantages["Compute Advantages"]
    end
    
    subgraph "PPO Update"
        obj["Compute PPO Objectives"]
        optimize["Optimize Policy"]
        copy["Update Policy Weights"]
    end
    
    buffer --> rewards
    rewards --> normalize
    normalize --> tensors
    tensors --> advantages
    advantages --> obj
    obj --> optimize
    optimize --> copy
```

Sources: [PPO.py:200-251]()

The code for calculating discounted rewards illustrates how terminal states affect reward calculation:

```python
# Monte Carlo estimate of returns
rewards = []
discounted_reward = 0
for reward, is_terminal in zip(reversed(self.buffer.rewards), reversed(self.buffer.is_terminals)):
    if is_terminal:
        discounted_reward = 0
    discounted_reward = reward + (self.gamma * discounted_reward)
    rewards.insert(0, discounted_reward)
```

After processing, the experiences are used to optimize the policy through multiple epochs of updates using the PPO clipped objective function.

## Buffer Lifecycle

The buffer follows a specific lifecycle during training:

1. **Initialization**: The buffer is created with empty lists when the PPO agent is instantiated.
2. **Collection Phase**: Experiences are gradually added as the agent interacts with the environment.
3. **Update Phase**: When enough experiences are collected, they're processed for policy updates.
4. **Clearing**: After the update, the buffer is cleared to make room for new experiences.

This cycle repeats throughout the training process, with the buffer acting as a temporary storage mechanism between experience collection and policy updates.

```python
# Clear buffer after update
self.buffer.clear()
```

## Technical Considerations

- The buffer is memory-efficient, storing only references to PyTorch tensors rather than copying data.
- The buffer is not persistent across training sessions - all data is cleared after each policy update.
- Terminal states trigger resets in the discounted reward calculation, ensuring proper credit assignment at episode boundaries.
- Despite its simplicity, the buffer structure effectively captures all information needed for the PPO algorithm's operation.

Sources: [PPO.py:20-35](), [PPO.py:251]()

The rollout buffer is a fundamental but elegantly simple component that enables the PPO algorithm to learn effectively from the agent's experiences in the rocket landing tasks.

---

# Page: Rocket Environment

# Rocket Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [__pycache__/rocket.cpython-311.pyc](__pycache__/rocket.cpython-311.pyc)

</details>



## Purpose and Overview

The Rocket Environment is a custom simulation environment that models rocket physics for training reinforcement learning agents to perform hovering or landing tasks. This environment provides a realistic yet computationally efficient simulation of rocket dynamics, allowing agents to learn complex control policies through trial and error.

This page covers the implementation details of the rocket environment itself. For information about how the environment integrates with the PPO algorithm, see [PPO Algorithm](#3).

Sources: [README.md:1-65]()

## Environment Architecture

The environment is implemented as a `Rocket` class that follows a gym-like interface, providing standard methods for interacting with reinforcement learning algorithms.

### Core Architecture Diagram

```mermaid
classDiagram
    class Rocket {
        +task: str
        +rocket_type: str
        +g: float
        +dt: float
        +state: dict
        +action_table: list
        +state_dims: int
        +action_dims: int
        +__init__(task, rocket_type, g, dt, path_to_bg_imgs)
        +reset()
        +step(action)
        +create_action_table()
        +create_random_state()
        +check_crash(state)
        +check_landing_success(state)
        +calculate_reward(state)
        +flatten(state)
        +render(window_name, wait_time, with_trajectory, with_camera_tracking)
    }
```

The `Rocket` class provides the foundation for the environment, handling physics simulation, state management, and visualization. The environment can be configured for different tasks (hover or landing) and can use different rocket types (falcon or starship).

Sources: [__pycache__/rocket.cpython-311.pyc:3-6]()

## Environment Interface

The environment follows a standard reinforcement learning interface with these key methods:

### Initialization
The `__init__` method configures the environment with parameters like:
- `task`: "hover" or "landing"
- `rocket_type`: "falcon" or "starship"
- `g`: Gravity constant (default: 9.8 m/s²)
- `dt`: Simulation time step (default: 0.1s)

### Reset
The `reset` method initializes or resets the environment to a starting state and returns the initial observation. For the hover task, it places the rocket at a random position near the target, while for the landing task, it places the rocket above the landing zone.

### Step
The `step` method takes an action as input, advances the simulation by one time step, and returns the new state, reward, and done flag:

```python
new_state, reward, done = env.step(action)
```

Sources: [__pycache__/rocket.cpython-311.pyc:143-197]()

## State and Action Space

### State Representation

The rocket's state is represented as an 8-dimensional vector:

| Component | Description | Units |
|-----------|-------------|-------|
| x | Horizontal position | meters |
| y | Vertical position | meters |
| vx | Horizontal velocity | meters/second |
| vy | Vertical velocity | meters/second |
| θ (theta) | Rocket angle relative to vertical | radians |
| vθ (vtheta) | Angular velocity | radians/second |
| t | Simulation time | steps |
| φ (phi) | Nozzle angle | radians |

The `flatten` method converts the internal state dictionary to this normalized vector representation, which is then passed to the learning agent.

### Action Space Diagram

```mermaid
graph TD
    subgraph "ActionSpace"
        thrustLevels["Thrust Levels"]
        nozzleAngVels["Nozzle Angular Velocities"]
        actionTable["action_table"]
        
        thrustLevels --> |"0.2g, 1.0g, 2.0g"| actionTable
        nozzleAngVels --> |"0, +30°/s, -30°/s"| actionTable
    end
    
    subgraph "Environment"
        step["step(action)"]
        physics["Physics Simulation"]
    end
    
    actionTable --> |"Maps index to controls"| step
    step --> physics
```

The environment uses a discrete action space with 9 possible actions, created by the `create_action_table` method:

| Action | Thrust | Nozzle Angular Velocity |
|--------|--------|-------------------------|
| 0      | 0.2g   | 0                       |
| 1      | 0.2g   | +30°/s                  |
| 2      | 0.2g   | -30°/s                  |
| 3      | 1.0g   | 0                       |
| 4      | 1.0g   | +30°/s                  |
| 5      | 1.0g   | -30°/s                  |
| 6      | 2.0g   | 0                       |
| 7      | 2.0g   | +30°/s                  |
| 8      | 2.0g   | -30°/s                  |

Sources: [README.md:10-36](), [__pycache__/rocket.cpython-311.pyc:43-47]()

## Tasks and Reward Functions

The environment supports two distinct tasks, each with its own reward function:

### Hover Task

In the hover task, the agent must maintain the rocket at a predefined target point while keeping it upright.

The reward function implemented in `calculate_reward` for hover considers:
1. Distance between the rocket and the target point (closer is better)
2. Angle of the rocket body (more upright is better)

### Landing Task

In the landing task, the agent must land the rocket safely at a designated landing point.

The reward function considers:
1. Distance between the rocket and the landing point
2. Angle of the rocket body
3. Speed and angle at touchdown

A successful landing (checked by `check_landing_success`) occurs when:
- The rocket touches the ground
- The touchdown speed is below a safe threshold
- The rocket is nearly upright

### Task Diagram

```mermaid
flowchart TD
    subgraph "RocketEnvironment"
        task["task parameter"]
        hover["Hover Task"]
        landing["Landing Task"]
        
        calcReward["calculate_reward()"]
        checkCrash["check_crash()"]
        checkLanding["check_landing_success()"]
        
        task --> hover
        task --> landing
        
        hover --> calcReward
        landing --> calcReward
        
        landing --> checkLanding
        hover --> checkCrash
        landing --> checkCrash
        
        checkCrash --> |"Done = True"| terminateEpisode["Terminate Episode"]
        checkLanding --> |"Done = True"| terminateEpisode
    end
    
    subgraph "RewardComponents"
        distReward["Distance Reward"]
        orientReward["Orientation Reward"]
        speedReward["Speed Reward (Landing Only)"]
        
        distReward --> totalReward["Total Reward"]
        orientReward --> totalReward
        speedReward --> totalReward
    end
    
    calcReward --> RewardComponents
```

Sources: [README.md:16-25](), [__pycache__/rocket.cpython-311.pyc:69-105]()

## Physics Simulation

The rocket environment implements a simplified physics model that captures the essential dynamics of a rocket while remaining computationally efficient.

### Key Components of the Physics Model

1. **Gravity**: Constant downward force (configurable via the `g` parameter)
2. **Thrust**: Variable force in the direction of the rocket's orientation
3. **Air Resistance**: Proportional to velocity
4. **Rotational Dynamics**: Angular acceleration from off-center thrust

### Physics Update Process

```mermaid
sequenceDiagram
    participant ActionTable as create_action_table()
    participant Step as step(action)
    participant Physics as Physics Update
    participant Reward as calculate_reward()
    participant Check as Termination Checks
    
    Step->>ActionTable: Get thrust and nozzle angular velocity
    Step->>Physics: Apply forces
    Physics->>Physics: Calculate accelerations
    Physics->>Physics: Update velocities
    Physics->>Physics: Update positions
    Physics->>Step: Return new state
    Step->>Reward: Compute reward
    Step->>Check: Check for crash or landing
    Check->>Step: Return done flag
    Step->>Agent: Return state, reward, done
```

The physics update happens in the `step` method:
1. The action index is converted to thrust and nozzle angular velocity values
2. Forces are calculated based on the current state and action
3. Accelerations are computed from the forces
4. Velocities and positions are updated using simple Euler integration
5. The new state is returned along with the reward and done flag

Sources: [__pycache__/rocket.cpython-311.pyc:126-141]()

## Visualization System

The environment includes a visualization system implemented through the `render` method, which displays the rocket, its trajectory, and environment information.

### Rendering Components

```mermaid
graph TD
    subgraph "render()"
        createPolygons["create_polygons()"]
        drawTrajectory["draw_trajectory()"]
        drawText["draw_text()"]
        cropCamera["crop_alongwith_camera()"]
    end
    
    subgraph "VisualElements"
        rocketBody["Rocket Body"]
        engineEffects["Engine Effects"]
        targetZone["Target/Landing Zone"]
        stateInfo["State Information"]
        trajectory["Trajectory (Optional)"]
    end
    
    createPolygons --> |"Creates"| rocketBody
    createPolygons --> |"Creates"| engineEffects
    createPolygons --> |"Creates"| targetZone
    drawTrajectory --> |"Creates"| trajectory
    drawText --> |"Creates"| stateInfo
    
    rocketBody --> finalImage["Final Rendered Image"]
    engineEffects --> finalImage
    targetZone --> finalImage
    stateInfo --> finalImage
    trajectory --> finalImage
    
    cropCamera --> |"Processes"| finalImage
```

The rendering system uses OpenCV for visualization and provides options for:
- Different rocket types (falcon, starship)
- Trajectory display
- Camera tracking
- Debug information

Sources: [__pycache__/rocket.cpython-311.pyc:198-337]()

## Integration with Training System

The Rocket environment integrates with the PPO training system through a standard interface:

```mermaid
flowchart LR
    subgraph "Training"
        train["train.py"]
    end
    
    subgraph "RLAlgorithm"
        ppo["PPO.py"]
        actor["Actor Network"]
        critic["Critic Network"]
    end
    
    subgraph "RocketEnvironment"
        reset["reset()"]
        step["step(action)"]
        render["render()"]
    end
    
    train --> ppo
    ppo --> actor
    ppo --> critic
    
    ppo --> |"1. Initialize"| reset
    reset --> |"2. Initial State"| ppo
    ppo --> |"3. Select Action"| step
    step --> |"4. State, Reward, Done"| ppo
    ppo --> |"5. Update Policy"| ppo
    
    train --> |"Visualization"| render
```

This standardized interface allows the PPO algorithm to interact with the environment in a consistent manner, collecting experiences for training the policy.

Sources: [README.md:114-151]()

## Conclusion

The Rocket Environment provides a realistic yet computationally efficient simulation for training reinforcement learning agents to control rockets. With support for both hovering and landing tasks, it offers a challenging testbed for developing control policies. The environment's modular design, standard interface, and visualization capabilities make it suitable for experimentation with different reinforcement learning algorithms.

For more detailed information about specific aspects of the environment, see:
- [State and Action Space](#4.1) for details on state representation and action definitions
- [Tasks: Hover and Landing](#4.2) for more about the specific tasks
- [Physics Simulation](#4.3) for in-depth coverage of the physics model

---

# Page: State and Action Space

# State and Action Space

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [__pycache__/rocket.cpython-311.pyc](__pycache__/rocket.cpython-311.pyc)

</details>



This page documents the state representation and action space used in the PPO Rocket Landing environment. These components define how the agent perceives the rocket's state and what control actions it can take to achieve the hovering or landing objectives. For details on the physics simulation that processes these states and actions, see [Physics Simulation](#4.3).

## State Representation

The state of the rocket environment is represented as an **8-dimensional vector**, which contains all essential information about the rocket's physical properties. This vector is normalized to facilitate neural network processing during training.

### State Vector Components

```mermaid
graph TD
    subgraph "State Vector"
        x["x: Horizontal Position (m)"]
        y["y: Vertical Position (m)"]
        vx["vx: Horizontal Velocity (m/s)"]
        vy["vy: Vertical Velocity (m/s)"]
        theta["θ: Rocket Angle (rad)"]
        vtheta["vθ: Angular Velocity (rad/s)"]
        t["t: Simulation Time (steps)"]
        phi["φ: Nozzle Angle (rad)"]
    end
    
    subgraph "Physical Meaning"
        pos["Position in 2D Space"]
        vel["Linear Velocity"]
        ang["Angular Properties"]
        time["Time Progression"]
    end
    
    x --> pos
    y --> pos
    vx --> vel
    vy --> vel
    theta --> ang
    vtheta --> ang
    phi --> ang
    t --> time
```

Sources: [README.md:40-52]()

In the `Rocket` class, the state is:
- Initialized in the `create_random_state` method
- Converted to a vector for the agent in the `flatten` method
- Normalized (divided by 100.0) to improve neural network training stability

### State Initialization and Normalization

The `flatten` method in the `Rocket` class converts the state dictionary into a normalized vector:

```python
def flatten(self, state_dict):
    return np.array([
        state_dict['x'], state_dict['y'], 
        state_dict['vx'], state_dict['vy'],
        state_dict['theta'], state_dict['vtheta'], 
        state_dict['t'], state_dict['phi']
    ], dtype=np.float32) / 100.0
```

Sources: [rocket.py:1098-1107]()

## Action Space

The rocket can be controlled through a **discrete action space** consisting of 9 possible actions. Each action is a combination of a thrust level and a nozzle angular velocity.

### Action Structure

```mermaid
flowchart TD
    subgraph "ActionSpace"
        subgraph "ThrustLevels"
            thrust1["0.2g: Low Thrust"]
            thrust2["1.0g: Medium Thrust"]
            thrust3["2.0g: High Thrust"]
        end
        
        subgraph "NozzleVelocities"
            nozzle1["0°/s: No Rotation"]
            nozzle2["+30°/s: Clockwise"]
            nozzle3["-30°/s: Counter-clockwise"]
        end
    end
    
    Combinations["9 Action Combinations (3×3)"]
    
    ThrustLevels --> Combinations
    NozzleVelocities --> Combinations
    
    Combinations --> ActionTable["action_table in Rocket class"]
    ActionTable --> PhysicsSimulation["Physics Simulation in step() method"]
```

Sources: [README.md:10-36](), [rocket.py:44-63]()

The 9 discrete actions are defined in the `create_action_table` method, which constructs a table mapping action indices (0-8) to combinations of thrust levels and nozzle angular velocities:

```python
def create_action_table(self):
    f0 = 0.2 * self.g  # Low thrust
    f1 = 1.0 * self.g  # Medium thrust
    f2 = 2.0 * self.g  # High thrust
    vphi0 = 0          # No rotation
    vphi1 = np.pi / 6  # +30 degrees/s
    vphi2 = -np.pi / 6 # -30 degrees/s
    
    action_table = [
        [f0, vphi0], [f0, vphi1], [f0, vphi2],
        [f1, vphi0], [f1, vphi1], [f1, vphi2],
        [f2, vphi0], [f2, vphi1], [f2, vphi2]
    ]
    
    return action_table
```

Sources: [rocket.py:44-63]()

### Action Mapping Table

The 9 discrete actions are mapped as follows:

| Action | Thrust  | Nozzle Angular Velocity |
|--------|---------|-------------------------|
| 0      | 0.2g    | 0°/s                    |
| 1      | 0.2g    | +30°/s                  |
| 2      | 0.2g    | -30°/s                  |
| 3      | 1.0g    | 0°/s                    |
| 4      | 1.0g    | +30°/s                  |
| 5      | 1.0g    | -30°/s                  |
| 6      | 2.0g    | 0°/s                    |
| 7      | 2.0g    | +30°/s                  |
| 8      | 2.0g    | -30°/s                  |

Sources: [README.md:24-36]()

## State-Action Flow in the System

The following diagram illustrates how states and actions interact within the system:

```mermaid
sequenceDiagram
    participant Agent as "PPO Agent"
    participant Env as "Rocket Environment"
    
    Env->>Agent: "8D State Vector"
    Agent->>Agent: "Process through Actor Network"
    Agent->>Env: "Discrete Action (0-8)"
    Env->>Env: "Apply Action to Physics"
    Env->>Env: "Simulate Physics Step"
    Env->>Env: "Update State"
    Env->>Env: "Calculate Reward"
    Env->>Agent: "New State, Reward, Done flag"
```

Sources: [rocket.py:500-550]()

In the `step` method of the `Rocket` class, the action is processed to update the rocket's state through physics simulation:

1. The action index (0-8) is used to lookup the corresponding thrust and nozzle angular velocity from the `action_table`
2. These values are applied to the physics simulation
3. The state is updated based on the simulation results
4. Termination conditions (landing or crash) are checked
5. The reward is calculated based on the task (hovering or landing)
6. The new state, reward, and done flag are returned to the agent

Sources: [rocket.py:500-600]()

## Integration with PPO Algorithm

The state and action spaces are core components of how the PPO algorithm learns to control the rocket:

```mermaid
graph TB
    subgraph "StateActionInterface"
        State["8D State Vector"] 
        Action["9 Discrete Actions"]
    end
    
    subgraph "PPOComponents"
        Actor["Actor Network"]
        Critic["Critic Network"]
        Buffer["Experience Buffer"]
        Update["Policy Update"]
    end
    
    State --> Actor
    State --> Critic
    Actor --> ActionProb["Action Probabilities"]
    ActionProb --> SelectedAction["Selected Action"]
    SelectedAction --> Action
    
    Action --> Buffer
    State --> Buffer
    Buffer --> Update
    Update --> Actor
    Update --> Critic
```

Sources: PPO architecture based on system architecture diagrams

The PPO algorithm uses the state vector as input to both the actor and critic networks:

1. The actor network outputs probabilities for each of the 9 discrete actions
2. The agent selects an action according to these probabilities
3. The environment processes this action and returns a new state and reward
4. These experiences are stored in the rollout buffer
5. The buffer data is used to update the policy through the PPO algorithm

For more details on the PPO algorithm implementation, see [PPO Algorithm](#3).

## State Bounds and Normalization

The state values are bound and normalized to ensure stable training:

- Position bounds: The rocket operates within the world bounds defined by `world_x_min`, `world_x_max`, `world_y_min`, and `world_y_max`
- Angle normalization: Angles (theta and phi) are typically kept within the range of -π to π
- Velocity constraints: Physics simulation applies realistic constraints to velocities
- Time normalization: Simulation time steps are normalized relative to the maximum episode length

Sources: [rocket.py:25-31]()

This normalization process is crucial for the neural networks to process the input effectively, as it keeps values within ranges that are conducive to gradient-based learning.

---

# Page: Tasks: Hover and Landing

# Tasks: Hover and Landing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [__pycache__/rocket.cpython-311.pyc](__pycache__/rocket.cpython-311.pyc)
- [hover.jpg](hover.jpg)
- [landing.jpg](landing.jpg)

</details>



This page documents the two primary tasks implemented in the Rocket Environment: Hover and Landing. These tasks represent different challenges that the reinforcement learning agent must learn to solve using the Proximal Policy Optimization (PPO) algorithm. For details about the PPO implementation itself, see [PPO Algorithm](#3).

## Overview of Tasks

The rocket environment supports two distinct tasks that can be selected when initializing the environment:

1. **Hover Task**: Train the agent to maintain the rocket at a stable position in the air at a predefined target point while keeping it upright.

2. **Landing Task**: Train the agent to guide the rocket to a predefined landing point and touch down safely with controlled speed and angle.

```mermaid
flowchart TB
    subgraph "Tasks"
        direction TB
        hover["Hover Task"]
        landing["Landing Task"]
    end
    
    subgraph "Task Selection"
        direction TB
        env_init["Environment Initialization"]
        task_param["task parameter ('hover' or 'landing')"]
    end
    
    subgraph "Task Outcomes"
        direction TB
        success["Success"]
        failure["Failure (Crash)"]
    end
    
    env_init --> task_param
    task_param -->|"task='hover'"| hover
    task_param -->|"task='landing'"| landing
    hover --> success
    hover --> failure
    landing --> success
    landing --> failure
```

Sources: [README.md:15-26]()

## Task Initialization

The task is specified during environment initialization through the `task` parameter. It affects various aspects of the environment, including initial state generation, reward calculation, and success conditions.

```mermaid
classDiagram
    class Rocket {
        +String task
        +init(task, rocket_type)
        +reset()
        +create_random_state()
        +check_crash(state)
        +check_landing_success(state)
        +calculate_reward(state)
    }
    
    note for Rocket "task parameter determines\nhow environment behaves"
```

Sources: [README.md:208-210]()

## Hover Task

In the hover task, the agent must learn to control the rocket to maintain a stable position at a target point in the air while keeping the rocket as upright as possible.

### Initialization & Configuration

When the hover task is selected, the environment configures the following:
- Sets a target point in the air
- May initialize the rocket at random positions above the target
- Focuses reward on distance stabilization and upright orientation

### Reward Function

The hover task's reward function is based on two primary factors:

1. **Distance Reward**: Negative reward proportional to the distance between the rocket and the predefined target point
2. **Pose Reward**: Reward for maintaining an upright position (90° angle)

```mermaid
flowchart LR
    subgraph "Hover Task Reward Calculation"
        direction LR
        state["Current State"]
        dist["Calculate Distance\nto Target"]
        angle["Calculate Angle\nDeviation"]
        combine["Combine Rewards"]
        reward["Final Reward"]
    end
    
    state --> dist
    state --> angle
    dist --> combine
    angle --> combine
    combine --> reward
```

Sources: [README.md:16-19]()

## Landing Task

In the landing task, the agent must learn to guide the rocket to a predefined landing point, maintain a near-upright position, and touch down with a controlled speed.

### Initialization & Configuration

When the landing task is selected, the environment:
- Sets a landing point on the ground
- May initialize the rocket at positions above the landing point
- Configures termination conditions based on ground contact

### Reward Function

The landing task's reward is calculated based on three key factors:

1. **Distance Reward**: Negative reward proportional to the distance between the rocket and the landing point
2. **Pose Reward**: Reward for maintaining an upright position during flight
3. **Landing Reward**: Bonus reward for successful landing conditions:
   - Low velocity at touchdown
   - Near-upright orientation at touchdown

```mermaid
flowchart LR
    subgraph "Landing Task Reward Calculation"
        direction LR
        state["Current State"]
        dist["Calculate Distance\nto Landing Point"]
        angle["Calculate Angle\nDeviation"]
        speed["Evaluate Landing\nSpeed"]
        combine["Combine Rewards"]
        reward["Final Reward"]
    end
    
    state --> dist
    state --> angle
    state --> speed
    dist --> combine
    angle --> combine
    speed --> combine
    combine --> reward
```

Sources: [README.md:20-26]()

## Success and Failure Conditions

Both tasks have specific conditions that determine successful completion or failure.

### Hover Task Success
- Maintaining position near the target point
- Keeping an upright orientation
- Not crashing or going out of bounds

### Landing Task Success
- Touching the ground at the landing point
- Having a low velocity at touchdown (below safety threshold)
- Maintaining a near-upright orientation when landing

### Failure Conditions (Both Tasks)
- Crashing (hitting the ground with high velocity or bad angle)
- Moving outside the defined world boundaries
- Exceeding maximum allowed steps

```mermaid
flowchart TD
    subgraph "Task Evaluation"
        direction LR
        check["Check State"]
        crash["check_crash()"]
        land["check_landing_success()"]
        max_steps["check max_steps"]
    end
    
    check --> crash
    check --> land
    check --> max_steps
    
    crash -->|"True"| fail["Task Failed"]
    land -->|"True"| succ["Task Successful"]
    max_steps -->|"Exceeded"| time["Time Limit Reached"]
    
    crash -->|"False"| continue
    land -->|"False"| continue
    max_steps -->|"Not Exceeded"| continue["Continue Episode"]
```

Sources: [README.md:16-26]()

## Implementation Details

### Task Selection
The task is selected when initializing the Rocket environment instance:

```python
# 'hover' or 'landing'
env = Rocket(task='hover')  # For hover task
env = Rocket(task='landing')  # For landing task
```

### Code Implementation

The task implementations are primarily found in the `rocket.py` file, which defines the `Rocket` class that serves as the environment. The following methods are particularly relevant to the tasks:

1. **`__init__`**: Initializes the environment based on the specified task
2. **`create_random_state`**: Generates random initial states appropriate for the task
3. **`check_crash`**: Determines if the rocket has crashed based on position, velocity, and angle
4. **`check_landing_success`**: Evaluates whether a landing is successful (used in the landing task)
5. **`calculate_reward`**: Computes the reward based on the current state and task

### Task-Specific Variables

The following variables in the `Rocket` class are configured differently based on the selected task:

| Variable | Hover Task | Landing Task |
|----------|------------|--------------|
| `target_x`, `target_y` | Position in air | Position on ground |
| `target_r` | Threshold for success | Threshold for landing precision |
| `max_steps` | Maximum steps for hovering | Maximum steps for landing |
| `already_landing` | Not used | Tracks landing state |
| `already_crash` | Tracks crash state | Tracks crash state |

## State Representation

Both tasks use the same 8-dimensional state vector:

```mermaid
classDiagram
    class State {
        +float x
        +float y
        +float vx
        +float vy
        +float theta
        +float vtheta
        +float t
        +float phi
    }
    
    note for State "State vector used in\nboth hover and landing tasks"
```

The state components are:
- **x**: Horizontal position (m)
- **y**: Vertical position (m)
- **vx**: Horizontal velocity (m/s)
- **vy**: Vertical velocity (m/s)
- **θ (theta)**: Rocket's angle relative to the vertical (radians)
- **vθ (vtheta)**: Angular velocity of the rocket (radians/s)
- **t**: Simulation time (steps)
- **φ (phi)**: Nozzle angle (radians)

Sources: [README.md:42-52]()

## Action Space

Both tasks use the same discrete action space consisting of 9 actions formed by combinations of thrust levels and nozzle angular velocities:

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

Sources: [README.md:12-36]()

## Integration with Training

The task selection affects the training process through different reward structures and termination conditions. When training the PPO agent, the task parameter is specified in the training script.

```mermaid
flowchart TD
    subgraph "Training Process"
        train["train.py"]
        init["Initialize Environment\nwith Task"]
        episode["Run Episodes"]
        update["Update Policy"]
    end
    
    train --> init
    init --> episode
    episode --> update
    update --> episode
    
    subgraph "Rocket Environment"
        env["Rocket Environment"]
        task_selection["Task Selection"]
        reward["Reward Calculation"]
        terminal["Terminal Conditions"]
    end
    
    init --> task_selection
    episode --> env
    env --> reward
    env --> terminal
```

Sources: [README.md:117-133]()

## Visualization

Both tasks can be visualized during testing using the environment's rendering capabilities. The visualization shows:

1. The rocket's current position and orientation
2. The target point (for hover task) or landing point (for landing task)
3. Simulation metrics such as time, position, velocity, and angle

```mermaid
sequenceDiagram
    participant Test as test.py
    participant Env as Rocket Environment
    participant Renderer as render()
    
    Test->>Env: Initialize with task
    loop For each episode
        Test->>Env: reset()
        loop Until done
            Test->>Env: step(action)
            Env->>Env: calculate_reward()
            Env->>Env: check_crash() or check_landing_success()
            Test->>Renderer: render()
            Renderer-->>Test: Visual display
        end
    end
```

Sources: [README.md:136-152]()

## Conclusion

The hover and landing tasks provide different challenges for the PPO agent to learn. The hover task focuses on maintaining stability at a fixed point, while the landing task requires navigation to a target and controlled deceleration. Both tasks share the same state and action space but differ in their reward structures and success conditions.

For information about the physics simulation that powers both tasks, see [Physics Simulation](#4.3). For details on how to train and evaluate an agent on these tasks, see [Training Process](#5).

---

# Page: Physics Simulation

# Physics Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__pycache__/rocket.cpython-311.pyc](__pycache__/rocket.cpython-311.pyc)
- [__pycache__/utils.cpython-311.pyc](__pycache__/utils.cpython-311.pyc)

</details>



This page details the physics simulation system used in the rocket landing environment. The physics simulation is a core component that models the rocket's dynamics, processes actions, applies forces, and handles collisions. For information about the state and action space definition, see [State and Action Space](#4.1), and for details about the specific tasks, see [Tasks: Hover and Landing](#4.2).

## Overview

The physics simulation models a simplified rigid body rocket with a thin rod, affected by gravity, thrust forces, and air resistance. The simulation runs in discrete time steps and computes the rocket's motion using basic Newtonian mechanics.

```mermaid
flowchart TD
    subgraph "State Variables"
        position["Position (x, y)"]
        velocity["Velocity (vx, vy)"]
        orientation["Orientation (θ)"]
        angular_velocity["Angular Velocity (vθ)"]
        nozzle["Nozzle Angle (φ)"]
        time["Simulation Time (t)"]
    end

    subgraph "External Forces"
        thrust["Thrust Force"]
        gravity["Gravity Force"]
        air_resistance["Air Resistance"]
    end

    subgraph "Physics Update"
        forces["Force Calculation"]
        acceleration["Acceleration Computation"]
        integration["Euler Integration"]
        collision["Collision Detection"]
    end

    position --> forces
    velocity --> forces
    orientation --> forces
    nozzle --> forces
    
    thrust --> forces
    gravity --> forces
    air_resistance --> forces
    
    forces --> acceleration
    acceleration --> integration
    
    integration --> position
    integration --> velocity
    integration --> orientation
    integration --> angular_velocity
    integration --> nozzle
    
    position --> collision
    velocity --> collision
    orientation --> collision
    
    collision --> reward["Reward Calculation"]
    collision --> terminal["Terminal State Check"]
```

Sources: [rocket.cpython-311.pyc:101-145]()

## State Representation

The physics simulation tracks an 8-dimensional state vector representing the rocket's physical properties:

| State Component | Description | Unit |
|-----------------|-------------|------|
| x | Horizontal position | meters |
| y | Vertical position | meters |
| vx | Horizontal velocity | meters/second |
| vy | Vertical velocity | meters/second |
| θ (theta) | Rocket angle | radians |
| vθ (vtheta) | Angular velocity | radians/second |
| t | Simulation time | seconds |
| φ (phi) | Nozzle angle | radians |

The state vector is initialized with random values within predefined ranges for each task, with the `create_random_state` method.

Sources: [rocket.cpython-311.pyc:47-60]()

## Force and Acceleration Calculation

The physics simulation computes three main forces acting on the rocket:

```mermaid
flowchart LR
    subgraph "Forces"
        thrust["Thrust Force (ft)"]
        gravity["Gravity Force (m*g)"]
        drag["Drag Force (rho*v)"]
    end

    subgraph "Components"
        thrust_components["Components:
        - fx = ft*sin(θ+φ)
        - fy = ft*cos(θ+φ)"]
        
        gravity_components["Components:
        - gx = 0
        - gy = -m*g"]
        
        drag_components["Components:
        - dx = -rho*vx
        - dy = -rho*vy"]
    end

    thrust --> thrust_components
    gravity --> gravity_components
    drag --> drag_components

    thrust_components --> net_force["Net Force"]
    gravity_components --> net_force
    drag_components --> net_force

    net_force --> acceleration["Acceleration (a = F/m)"]
    acceleration --> state_update["State Update"]
```

The force calculation is implemented in the `step` method, where:

1. **Thrust Force**: Magnitude determined by action, direction by rocket and nozzle angle
2. **Gravity Force**: Constant downward force (9.8 m/s²)
3. **Air Resistance**: Proportional to velocity with coefficient `rho`

The total acceleration is computed by summing these forces and dividing by the rocket's mass (which is implicitly set to 1 in the code).

Sources: [rocket.cpython-311.pyc:101-145](), [rocket.cpython-311.pyc:127-136]()

## Numerical Integration

The simulation uses Euler integration to update the rocket's state based on calculated accelerations:

```mermaid
flowchart LR
    subgraph "Current State (t)"
        x_t["x(t)"]
        y_t["y(t)"]
        vx_t["vx(t)"]
        vy_t["vy(t)"]
        theta_t["θ(t)"]
        vtheta_t["vθ(t)"]
        phi_t["φ(t)"]
    end

    subgraph "Accelerations"
        ax["ax = (ft*sin(θ+φ) - rho*vx)/m"]
        ay["ay = (ft*cos(θ+φ) - rho*vy - g)/m"]
        atheta["aθ = moment/I"]
    end

    subgraph "Next State (t+dt)"
        x_next["x(t+dt) = x(t) + vx(t)*dt"]
        y_next["y(t+dt) = y(t) + vy(t)*dt"]
        vx_next["vx(t+dt) = vx(t) + ax*dt"]
        vy_next["vy(t+dt) = vy(t) + ay*dt"]
        theta_next["θ(t+dt) = θ(t) + vθ(t)*dt"]
        vtheta_next["vθ(t+dt) = vθ(t) + aθ*dt"]
        phi_next["φ(t+dt) = φ(t) + vphi*dt"]
    end

    x_t --> x_next
    y_t --> y_next
    vx_t --> vx_next
    vy_t --> vy_next
    theta_t --> theta_next
    vtheta_t --> vtheta_next
    phi_t --> phi_next

    ax --> vx_next
    ay --> vy_next
    atheta --> vtheta_next
```

The `step` method performs these integration calculations with a fixed time step `dt`, which is set to 0.1 seconds by default.

Sources: [rocket.cpython-311.pyc:137-140]()

## Collision Detection and Landing Success

The physics simulation includes mechanisms to detect collisions with the ground and determine if a landing was successful:

```mermaid
flowchart TD
    state["Current State"] --> ground_check["Is y ≤ 0?"]
    
    ground_check -->|No| continue["Continue Simulation"]
    ground_check -->|Yes| landing_or_crash["Landing or Crash?"]
    
    landing_or_crash --> check_velocity["Check Landing Velocity"]
    landing_or_crash --> check_angle["Check Rocket Angle"]
    
    check_velocity --> velocity_threshold["|v| ≤ Safe Threshold?"]
    check_angle --> angle_upright["Is Rocket Upright?"]
    
    velocity_threshold -->|Yes| angle_upright
    velocity_threshold -->|No| crash["Crash"]
    
    angle_upright -->|Yes| success["Successful Landing"]
    angle_upright -->|No| crash
    
    success --> reward_bonus["Apply Landing Reward Bonus"]
    crash --> penalty["Apply Crash Penalty"]
    
    reward_bonus --> terminal["End Episode"]
    penalty --> terminal
```

The code implements these checks in two main methods:
- `check_crash`: Detects if the rocket has crashed due to impact velocity or angle
- `check_landing_success`: Determines if a landing was successful based on velocity and orientation

Sources: [rocket.cpython-311.pyc:67-97]()

## Integration with Reinforcement Learning

The physics simulation integrates with the PPO reinforcement learning system through state transitions and reward calculations:

```mermaid
flowchart LR
    subgraph "Physics Simulation"
        step["step(action)"]
        update_state["Update State"]
        collision_check["Check Collision"]
    end
    
    subgraph "RL Interface"
        state["Current State"]
        reward["Calculate Reward"]
        done["Episode Termination"]
        next_state["Next State"]
    end
    
    action["Action from Agent"] --> step
    step --> update_state
    update_state --> collision_check
    collision_check --> reward
    collision_check --> done
    update_state --> next_state
    
    state --> agent["PPO Agent"]
    agent --> action
    next_state --> state
    reward --> agent
    done --> agent
```

The rewards are calculated based on:
1. Distance from the target position
2. Rocket angle (reward for staying upright)
3. Landing/crash status
4. Task-specific components (hover vs. landing)

The `calculate_reward` method implements these reward calculations, which are used to guide the learning process of the PPO agent.

Sources: [rocket.cpython-311.pyc:69-97](), [rocket.cpython-311.pyc:101-147]()

## Implementation Details

### Time Step and Integration

The physics simulation uses a fixed time step of 0.1 seconds (`dt = 0.1`). While simple Euler integration is used, which is susceptible to numerical instability, the relatively large time step is acceptable due to the simplified physics model and the rocket's relatively slow dynamics.

### Parameter Configuration

The physics simulation is configured with several key parameters:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| g | 9.8 | Gravity acceleration (m/s²) |
| dt | 0.1 | Time step for integration (seconds) |
| world_x_min | -30 | Left boundary of the world |
| world_x_max | 30 | Right boundary of the world |
| world_y_min | -30 | Bottom boundary of the world |
| world_y_max | 30 | Top boundary of the world |
| target_x | 0 | X-coordinate of the target position |
| target_y | 15 | Y-coordinate of the target position |
| rho | 0.3 | Air resistance coefficient |

These parameters can be modified to alter the difficulty and behavior of the physics simulation.

Sources: [rocket.cpython-311.pyc:25-40]()

### Visualization Support

The physics simulation also supports visualization through the `render` method, which draws the rocket, its trajectory, and relevant information. This is useful for debugging and understanding the dynamics of the rocket.

The rendering uses geometric transformations from the `utils` module to convert the rocket's physical state into visual elements.

Sources: [rocket.cpython-311.pyc:160-322](), [utils.cpython-311.pyc:50-60]()

## Conclusion

The physics simulation is a critical component of the rocket landing environment, providing a simplified but realistic model of rocket dynamics. It handles state updates, collision detection, and reward calculation, forming the environment in which the PPO reinforcement learning agent operates.

The simulation balances simplicity with sufficient realism to create a challenging and educational environment for learning rocket landing control strategies.

---

# Page: Training Process

# Training Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PPO.py](PPO.py)
- [README.md](README.md)

</details>



This document explains the training process used in the PPO Rocket Landing project. It covers the complete workflow of training a reinforcement learning agent using the Proximal Policy Optimization (PPO) algorithm to control a rocket for hover or landing tasks. For details about specific hyperparameter configurations, see [Hyperparameter Configuration](#5.1), and for information about testing the trained agent, see [Testing and Evaluation](#5.2).

## Training Workflow Overview

The training process follows an iterative loop where the agent interacts with the environment, collects experiences, and periodically updates its policy. This process continues until a specified number of training timesteps is reached.

```mermaid
flowchart TD
    subgraph "Training Workflow"
        initialize["Initialize PPO Agent and Environment"]
        collect["Collect Experiences"]
        update["Update Policy"]
        checkpoint["Save Checkpoint and Log Progress"]
        terminate["Training Complete"]

        initialize --> collect
        collect --> cond{{"Enough steps for update?"}}
        cond -->|"Yes"| update
        cond -->|"No"| collect
        update --> checkpoint
        checkpoint --> cond2{{"Max timesteps reached?"}}
        cond2 -->|"No"| collect
        cond2 -->|"Yes"| terminate
    end
```

Sources: [README.md:115-128](), [PPO.py:124-152]()

## PPO Components and Data Flow

The PPO implementation consists of key components that work together during the training process.

```mermaid
graph TD
    subgraph "Experience Collection"
        state["State"]
        action["Action"]
        reward["Reward"]
        next_state["Next State"]
        terminal["Terminal Signal"]
    end

    subgraph "PPO Agent"
        actor["Actor Network"]
        critic["Critic Network"]
        buffer["Rollout Buffer"]
        optimizer["Optimizer"]
        policy_old["Old Policy"]
    end

    subgraph "Policy Update"
        compute_returns["Compute Returns"]
        advantage["Calculate Advantages"]
        surrogate_loss["Compute Surrogate Loss"]
        apply_updates["Apply Gradient Updates"]
        copy_weights["Copy New Weights to Old Policy"]
    end

    state --> actor
    actor --> action
    action --> reward
    reward --> buffer
    state --> critic
    critic --> value["State Value"]
    value --> buffer
    action --> buffer
    state --> buffer
    
    buffer --> compute_returns
    compute_returns --> advantage
    advantage --> surrogate_loss
    surrogate_loss --> apply_updates
    apply_updates --> copy_weights
    copy_weights --> policy_old
```

Sources: [PPO.py:20-35](), [PPO.py:38-121](), [PPO.py:124-152]()

## Experience Collection Process

The agent collects experiences through interactions with the environment, storing them in a rollout buffer for later policy updates.

```mermaid
sequenceDiagram
    participant Agent as "PPO Agent"
    participant Env as "Rocket Environment"
    participant Buffer as "Rollout Buffer"
    
    Agent->>Env: Reset environment
    Env->>Agent: Initial state
    
    loop for each episode step
        Agent->>Agent: select_action(state)
        Agent->>Buffer: Store state
        Agent->>Env: Execute action
        Env->>Agent: Next state, reward, done
        Agent->>Buffer: Store action, logprob, reward, done
        
        alt if done or max_ep_len
            Env->>Agent: Reset environment
            Env->>Agent: New initial state
        end
    end
```

Sources: [PPO.py:175-198]()

## Policy Update Process

When enough experiences are collected, the agent updates its policy using the PPO algorithm, which involves computing returns, advantages, and the surrogate loss.

```mermaid
graph TD
    subgraph "PPO Update"
        direction TB
        buffer["Collect experiences in buffer"]
        returns["Compute discounted returns"]
        normalize["Normalize rewards"]
        advantages["Calculate advantages"]
        
        subgraph "K_epochs iterations"
            evaluate["Evaluate actions and values"]
            ratios["Compute probability ratios"]
            surr1["Compute surr1 = ratios * advantages"]
            surr2["Compute surr2 = clipped_ratios * advantages"]
            loss["Compute final PPO loss"]
            gradient["Take gradient step"]
        end
        
        copy["Copy new weights to old policy"]
        clear["Clear buffer"]
    end
    
    buffer --> returns
    returns --> normalize
    normalize --> advantages
    advantages --> evaluate
    evaluate --> ratios
    ratios --> surr1
    ratios --> surr2
    surr1 --> loss
    surr2 --> loss
    loss --> gradient
    gradient -->|"After K epochs"| copy
    copy --> clear
```

Sources: [PPO.py:200-251]()

## Implementation Details

### Core Training Loop

The training process is implemented in `train.py` and follows these steps:

1. Initialize the environment and PPO agent
2. Set training parameters
3. For each episode:
   - Reset the environment
   - For each step in the episode:
     - Select an action using the current policy
     - Execute the action in the environment
     - Collect the reward and next state
     - Store the experience in the rollout buffer
   - If enough experiences are collected, update the policy
   - Log and visualize training progress
   - Save model checkpoints periodically

The core training loop handles both terminated episodes and reaching the maximum episode length. When either happens, the environment is reset to start a new episode while maintaining the overall timestep count.

### RolloutBuffer Implementation

The `RolloutBuffer` class stores experiences collected during training:

```python
class RolloutBuffer:
    def __init__(self):
        self.actions = []
        self.states = []
        self.logprobs = []
        self.rewards = []
        self.state_values = []
        self.is_terminals = []
    
    def clear(self):
        del self.actions[:]
        del self.states[:]
        del self.logprobs[:]
        del self.rewards[:]
        del self.state_values[:]
        del self.is_terminals[:]
```

The buffer accumulates experiences until a policy update is performed, after which it's cleared to collect new experiences.

Sources: [PPO.py:20-35]()

### PPO Update Algorithm

The PPO update is the core of the training process. It optimizes the policy based on collected experiences:

1. Calculate discounted returns (rewards-to-go) for each timestep
2. Normalize the rewards for stability
3. For K_epochs:
   - Evaluate actions and values using the current policy
   - Compute probability ratios (π_θ / π_θ_old)
   - Compute surrogate loss with clipping
   - Compute value function loss and entropy bonus
   - Take a gradient step to minimize the total loss
4. Copy new policy weights to old policy
5. Clear the buffer

The clipped surrogate objective is a key aspect of PPO that helps maintain stable training by preventing too large policy updates.

Sources: [PPO.py:200-251]()

## Hyperparameters

The training process is controlled by several hyperparameters:

| Parameter Category | Parameter Name | Description |
|--------------------|----------------|-------------|
| **Environment Parameters** | `env_name` | Name of the environment ("RocketLanding") |
| | `task` | Task type ('hover' or 'landing') |
| | `max_ep_len` | Maximum timesteps per episode |
| | `max_training_timesteps` | Total training timesteps |
| **PPO Algorithm Parameters** | `update_timestep` | Timesteps between policy updates |
| | `K_epochs` | Number of epochs for each PPO update |
| | `eps_clip` | Clipping parameter for PPO |
| | `gamma` | Discount factor for future rewards |
| | `lr_actor` | Learning rate for the actor network |
| | `lr_critic` | Learning rate for the critic network |
| **Logging Parameters** | `print_freq` | Frequency of printing average reward |
| | `log_freq` | Frequency of logging average reward |
| | `save_model_freq` | Frequency of saving the model |

These hyperparameters can be adjusted in `train.py` to experiment with different training configurations and potentially improve performance.

Sources: [README.md:204-225]()

## Monitoring Training Progress

During training, progress is monitored through several mechanisms:

1. **Console Output**: Training metrics like average episode rewards, episode lengths, and timesteps are printed to the console periodically.

2. **Real-time Plotting**: A live plot shows the moving average reward and reward variability, updating as training progresses.

3. **Logging**: Training metrics are logged to files in the `PPO_logs` directory for later analysis.

4. **Model Checkpoints**: The trained model is saved periodically in the `PPO_preTrained` directory, allowing for training to be resumed or the model to be tested later.

```mermaid
graph LR
    subgraph "Training Progress Monitoring"
        train["train.py"]
        
        subgraph "Outputs"
            console["Console Output"]
            plot["Real-time Plot"]
            logs["Log Files"]
            models["Model Checkpoints"]
        end
    end
    
    train --> console
    train --> plot
    train --> logs
    train --> models
```

The training progress metrics help track the agent's performance improvement over time and identify potential issues in the learning process.

Sources: [README.md:124-128](), [README.md:222-225]()

## Training Outcomes

A successful training process should result in:

1. Increasing average episode rewards over time
2. Decreasing reward variability as the policy becomes more stable
3. A trained model capable of performing the task (hover or landing) effectively
4. Training logs for analysis and visualization
5. Model checkpoints that can be loaded for testing or further training

The final trained model can be evaluated using the `test.py` script to visualize the agent's performance on the task.

Sources: [README.md:230-231]()

---

# Page: Hyperparameter Configuration

# Hyperparameter Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PPO.py](PPO.py)
- [README.md](README.md)

</details>



This page documents the key hyperparameters used in the PPO Rocket Landing project and explains their significance for the training process. The hyperparameters are divided into categories based on their roles in the system, and we provide guidance on how to adjust them for optimal performance. For information about the actual training process, see [Training Process](#5) and for testing methodologies, see [Testing and Evaluation](#5.2).

## Overview of Hyperparameters

The PPO Rocket Landing system uses several hyperparameters that control various aspects of the training process, from environment settings to neural network configurations. These hyperparameters are defined primarily in the training script and PPO implementation.

```mermaid
flowchart TD
    subgraph "Hyperparameter Categories"
        Environment["Environment Parameters"]
        PPO["PPO Algorithm Parameters"]
        Network["Neural Network Parameters"]
        Optimization["Optimization Parameters"]
        Logging["Logging Parameters"]
    end
    
    subgraph "System Components"
        Training["Training Process"]
        PPOImpl["PPO Implementation"]
        RocketEnv["Rocket Environment"]
        ActorCritic["Actor-Critic Networks"]
        LoggingSystem["Logging System"]
    end
    
    Environment --> RocketEnv
    PPO --> PPOImpl
    Network --> ActorCritic
    Optimization --> PPOImpl
    Optimization --> ActorCritic
    Logging --> LoggingSystem
    
    RocketEnv --> Training
    PPOImpl --> Training
    ActorCritic --> PPOImpl
    LoggingSystem --> Training
```

**Diagram: Hyperparameter Categories and Their Relationship to System Components**

Sources: [README.md:205-225](), [PPO.py:125-147]()

## Environment Parameters

These parameters control the rocket environment's behavior and training episode structure:

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `env_name` | Name of the environment | "RocketLanding" |
| `task` | Task type | "hover" or "landing" |
| `max_ep_len` | Maximum timesteps per episode | 1000 |
| `max_training_timesteps` | Total training timesteps | 2,000,000 |

The `task` parameter is particularly important as it determines whether the rocket will be trained for hovering at a specific height or landing on the ground.

Sources: [README.md:207-211]()

## PPO Algorithm Parameters

These parameters configure the PPO algorithm itself:

```mermaid
flowchart LR
    subgraph "PPO_parameters"
        direction TB
        update_timestep["update_timestep: Frequency of policy updates"]
        K_epochs["K_epochs: Optimization iterations per update"]
        eps_clip["eps_clip: PPO clipping parameter"]
        gamma["gamma: Discount factor"]
        has_continuous["has_continuous_action_space: Action space type"]
        action_std["action_std_init: Initial action std (continuous)"]
    end
    
    subgraph "PPO_implementation"
        direction TB
        collect["Experience Collection"]
        calculate["Advantage Calculation"]
        update["Policy Update"]
        surrogate["Surrogate Loss Computation"]
    end
    
    update_timestep --> collect
    gamma --> calculate
    K_epochs --> update
    eps_clip --> surrogate
    has_continuous --> collect
    action_std --> collect
```

**Diagram: PPO Algorithm Parameters and Their Impact on Implementation**

| Parameter | Description | Typical Value | Impact |
|-----------|-------------|---------------|--------|
| `update_timestep` | Timesteps between policy updates | 4000 | Controls how often the policy is updated |
| `K_epochs` | Number of epochs for policy optimization | 80 | More epochs = more thorough optimization but slower training |
| `eps_clip` | Clipping parameter for PPO | 0.2 | Limits policy update magnitude for stability |
| `gamma` | Discount factor for future rewards | 0.99 | Higher values prioritize long-term rewards |
| `has_continuous_action_space` | Whether action space is continuous | False | Determines distribution type for action sampling |
| `action_std_init` | Initial action standard deviation | 0.6 | Controls exploration in continuous action spaces |

The `update_timestep` and `K_epochs` parameters directly affect the training speed and stability. Lower values for `update_timestep` lead to more frequent policy updates, while higher values for `K_epochs` result in more thorough policy optimization at each update.

Sources: [PPO.py:125-147](), [PPO.py:200-251](), [README.md:213-219]()

## Neural Network Parameters

The Actor-Critic networks in the PPO implementation have specific architecture parameters:

```mermaid
flowchart TD
    subgraph "Actor_Network"
        direction TB
        a_input["Input Layer (state_dim)"]
        a_hidden1["Hidden Layer 1 (64 neurons)"]
        a_hidden2["Hidden Layer 2 (64 neurons)"]
        a_output["Output Layer (action_dim)"]
        
        a_input --> |"Tanh"| a_hidden1
        a_hidden1 --> |"Tanh"| a_hidden2
        a_hidden2 --> a_output
        a_output --> |"Softmax (discrete) or Tanh (continuous)"| action["Action Distribution"]
    end
    
    subgraph "Critic_Network"
        direction TB
        c_input["Input Layer (state_dim)"]
        c_hidden1["Hidden Layer 1 (64 neurons)"]
        c_hidden2["Hidden Layer 2 (64 neurons)"]
        c_output["Output Layer (1 neuron)"]
        
        c_input --> |"Tanh"| c_hidden1
        c_hidden1 --> |"Tanh"| c_hidden2
        c_hidden2 --> c_output
        c_output --> value["State Value"]
    end
```

**Diagram: Neural Network Architecture in PPO Implementation**

| Parameter | Description | Value |
|-----------|-------------|-------|
| Actor hidden layer size | Number of neurons in hidden layers | 64 |
| Critic hidden layer size | Number of neurons in hidden layers | 64 |
| Actor activation | Activation function for hidden layers | Tanh |
| Critic activation | Activation function for hidden layers | Tanh |
| Output activation (actor) | Activation function for output layer | Softmax (discrete) or Tanh (continuous) |

These network architecture parameters are defined in the `ActorCritic` class and affect the model's capacity to learn complex policies. Deeper or wider networks may capture more complex relationships but require more data to train effectively.

Sources: [PPO.py:38-121]()

## Optimization Parameters

These parameters control the optimization process for the neural networks:

| Parameter | Description | Typical Value | Impact |
|-----------|-------------|---------------|--------|
| `lr_actor` | Learning rate for actor network | 0.0003 | Controls rate of actor policy updates |
| `lr_critic` | Learning rate for critic network | 0.001 | Controls rate of value function updates |
| Optimizer | Optimization algorithm | Adam | Handles adaptive learning rates |

The learning rates are crucial parameters that control how quickly the models adapt to new information. Too high learning rates can cause instability, while too low rates can make training inefficiently slow.

Sources: [PPO.py:138-142](), [README.md:220-220]()

## Logging Parameters

These parameters control how the training progress is recorded and visualized:

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `print_freq` | Frequency of printing average reward | 2000 |
| `log_freq` | Frequency of logging average reward | 2000 |
| `save_model_freq` | Frequency of saving model checkpoints | 10000 |

These parameters allow for monitoring the training process and saving checkpoints for later evaluation or deployment.

Sources: [README.md:221-224]()

## Hyperparameter Tuning Guidelines

Effective hyperparameter tuning can significantly improve the agent's learning performance. Here are some guidelines for adjusting the most important hyperparameters:

### PPO Algorithm Parameters

1. **Discount Factor (`gamma`)**:
   - Increase (closer to 1.0) to prioritize long-term rewards
   - Decrease if the agent struggles with immediate tasks
   - Range: 0.9 to 0.999

2. **Clipping Parameter (`eps_clip`)**:
   - Start with 0.2 (standard value)
   - Decrease for more conservative policy updates
   - Range: 0.1 to 0.3

3. **Number of Epochs (`K_epochs`)**:
   - Increase for more thorough policy optimization
   - Decrease if training becomes unstable
   - Range: 10 to 100

### Learning Rates

1. **Actor Learning Rate (`lr_actor`)**:
   - Typically lower than critic learning rate
   - Decrease if policy updates seem unstable
   - Range: 1e-5 to 1e-3

2. **Critic Learning Rate (`lr_critic`)**:
   - Can be higher than actor learning rate
   - Adjust based on value estimation accuracy
   - Range: 1e-4 to 1e-2

```mermaid
flowchart LR
    subgraph "Hyperparameter_Tuning_Process"
        direction TB
        init["Initialize with Default Values"]
        train["Train for N Steps"]
        evaluate["Evaluate Performance"]
        adjust["Adjust Hyperparameters"]
        
        init --> train
        train --> evaluate
        evaluate --> adjust
        adjust --> train
    end
    
    subgraph "Performance_Indicators"
        direction TB
        reward["Average Episode Reward"]
        stability["Training Stability"]
        convergence["Convergence Speed"]
    end
    
    evaluate --> Performance_Indicators
```

**Diagram: Hyperparameter Tuning Process**

Sources: [README.md:130-134](), [PPO.py:125-147]()

## Implementation Details

In the PPO implementation, hyperparameters are initialized during the creation of the PPO agent:

```python
# PPO agent initialization with hyperparameters
ppo_agent = PPO(
    state_dim,           # Environment state dimension
    action_dim,          # Environment action dimension
    lr_actor,            # Actor learning rate
    lr_critic,           # Critic learning rate
    gamma,               # Discount factor
    K_epochs,            # Update epochs
    eps_clip,            # Clipping parameter
    has_continuous_action_space,  # Action space type
    action_std_init      # Initial action std deviation
)
```

These hyperparameters directly influence various methods in the PPO class:

1. `gamma` is used in the `update` method for calculating discounted rewards
2. `K_epochs` determines the number of optimization iterations in each update
3. `eps_clip` is used for clipping the surrogate objective in PPO's loss function

Sources: [PPO.py:124-147](), [PPO.py:200-251]()

## Task-Specific Hyperparameter Considerations

The PPO Rocket Landing system supports two tasks: hovering and landing. Depending on the task, certain hyperparameters may need adjustment:

| Task | Hyperparameter Adjustments |
|------|----------------------------|
| Hover | - Higher `gamma` (e.g., 0.99) to maintain stable position<br>- Balanced reward structure between position and velocity |
| Landing | - Slightly lower `gamma` (e.g., 0.98) to focus on landing goal<br>- Progressive reward structure emphasizing final touchdown |

For more complex tasks or to improve learning efficiency, consider the following:

1. Progressive learning rate decay during training
2. Adaptive action standard deviation for continuous action spaces
3. Curriculum learning by gradually increasing task difficulty

Sources: [README.md:207-208]()

## Conclusion

Effective hyperparameter configuration is essential for successful training in the PPO Rocket Landing system. The hyperparameters discussed on this page provide control over various aspects of the training process, from environment settings to optimization parameters. By understanding and properly tuning these hyperparameters, you can significantly improve the learning efficiency and final performance of the rocket landing agent.

For information about the broader training process, see [Training Process](#5) and for evaluation methods, see [Testing and Evaluation](#5.2).

---

# Page: Testing and Evaluation

# Testing and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document explains how to evaluate the performance of a trained PPO agent in the rocket landing environment. It covers the testing process, how to interpret results, and key metrics used for evaluation. For information about the training process itself, see [Training Process](#5).

## Test Script Overview

The `test.py` script allows you to load a pre-trained model and evaluate its performance in the rocket environment without further training. This is essential for assessing whether your trained agent has successfully learned to perform hovering or landing tasks.

```mermaid
flowchart TD
    subgraph "test.py Script Workflow"
        init["Initialize Environment"] --> load["Load Trained Model"]
        load --> config["Configure Test Parameters"]
        config --> run["Run Test Episodes"]
        run --> render["Render Environment"]
        run --> collect["Collect Performance Metrics"]
    end

    subgraph "Parameters"
        env["env_name"]
        task["task (hover/landing)"]
        maxlen["max_ep_len"]
        modelpath["Trained Model Path"]
    end

    env --> init
    task --> init
    maxlen --> run
    modelpath --> load
```

Sources: [README.md:135-151]()

## Running a Test

To evaluate a trained agent, follow these steps:

1. **Ensure a trained model is available** in the `PPO_preTrained/RocketLanding/` directory
2. **Run the test script**:
   ```bash
   python test.py
   ```
3. **Observe the agent's behavior**:
   - The environment will render in real-time
   - Performance metrics will be displayed in the console

The test script loads the trained PPO agent and runs it through multiple episodes in the environment, collecting metrics on its performance without updating the policy.

```mermaid
flowchart LR
    subgraph "Testing Components"
        test["test.py"] --> ppo["PPO Agent"]
        test --> rocket["Rocket Environment"]
        
        ppo --> actor["Actor Network"]
        actor --> actionDist["Action Distribution"]
        
        actionDist --> |"Discrete Action\n(9 options)"| rocket
        rocket --> |"State Observation\n(8D vector)"| actor
        rocket --> |"Performance\nMetrics"| test
    end
```

Sources: [README.md:137-151](), [README.md:6-7]()

## Test Configuration

When running tests, you can configure several parameters in the `test.py` script to customize the evaluation process:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `env_name` | Name of the environment | "RocketLanding" |
| `task` | Task type ('hover' or 'landing') | Based on trained model |
| `max_ep_len` | Maximum timesteps per episode | 1000 |
| `render` | Whether to render the environment | True |
| `seed` | Random seed for reproducibility | 0 |

These parameters allow you to evaluate your agent under different conditions or for specific tasks.

Sources: [README.md:204-212]()

## Evaluation Metrics

The test script reports several key metrics to evaluate the agent's performance:

### 1. Episode Reward

The primary metric is the total reward accumulated during an episode. Higher rewards indicate better performance. The reward functions differ between hover and landing tasks:

- **Hover Task**: Rewards stability at a target position with minimal movement
- **Landing Task**: Rewards touching ground safely with acceptable velocity and orientation

### 2. Success Rate

The percentage of episodes where the agent successfully completes the task. Success criteria depend on the specific task:

```mermaid
flowchart TD
    subgraph "Success Criteria"
        hover["Hover Task"] --> pos["Position within tolerance"]
        hover --> orient["Stable orientation"]
        hover --> fuel["Efficient fuel usage"]
        
        land["Landing Task"] --> vel["Safe landing velocity"]
        land --> vert["Near-vertical orientation"]
        land --> ground["Contact with ground"]
    end
    
    subgraph "State Parameters Involved"
        state["8D State Vector"] --> x["x: Horizontal Position"]
        state --> y["y: Vertical Position"]
        state --> vx["vx: Horizontal Velocity"]
        state --> vy["vy: Vertical Velocity"]
        state --> theta["θ: Rocket Angle"]
        state --> vtheta["vθ: Angular Velocity"]
        state --> t["t: Simulation Time"]
        state --> phi["φ: Nozzle Angle"]
    end
```

Sources: [README.md:44-51](), [README.md:10-36]()

## Visualizing Results

During testing, the rocket environment renders in real-time, allowing you to visually assess the agent's performance. The environment visualization shows:

1. The rocket's position, orientation, and movement
2. The effects of actions taken by the agent
3. Success or failure of the task (hover or landing)

Additionally, performance metrics are displayed in the console after testing, giving a quantitative assessment of the agent's capabilities.

Sources: [README.md:148-151]()

## Comparing to Baseline Results

To assess your agent's performance, you can compare your test results with the baseline performance documented in the repository:

![Rewards Chart](images/rewards-timesteps.png)

The chart shows the reward improvement over time during training. A well-trained agent should achieve similar or better performance during testing.

Sources: [README.md:7](), [README.md:228-231]()

## Test Scenarios

### Hover Task

In the hover task, the agent aims to:
- Maintain the rocket at a specific position
- Keep the rocket stable with minimal oscillation
- Use thrust efficiently

### Landing Task

In the landing task, the agent aims to:
- Guide the rocket from an initial position to the ground
- Touch down with minimal velocity
- Maintain a near-vertical orientation during landing
- Minimize fuel consumption

```mermaid
flowchart TB
    subgraph "test.py Evaluation Flow"
        init["Initialize test environment"] --> load["Load PPO model"]
        load --> task["Select task (hover/landing)"]
        task --> episode["Run test episodes"]
        episode --> action["Get action from actor network"]
        action --> step["Step environment"]
        step --> render["Render environment"]
        step --> reward["Calculate reward"]
        reward --> done["Check if done"]
        done -->|"No"| action
        done -->|"Yes"| next["Next episode or finish"]
        next -->|"More episodes"| episode
        next -->|"Complete"| results["Report test results"]
    end
```

Sources: [README.md:137-151](), [README.md:58-64]()

## Common Issues and Troubleshooting

### Model Loading Issues

If `test.py` fails to load the model, ensure:
- The trained model exists in `PPO_preTrained/RocketLanding/`
- You're using the same environment and task configuration as during training

### Poor Performance

If the agent performs poorly during testing:
- Ensure the model was trained for sufficient timesteps
- Check if the model was overfitted to specific initial conditions
- Consider retraining with adjusted hyperparameters (see [Hyperparameter Configuration](#5.1))

### Rendering Issues

If you encounter rendering problems:
- Ensure your system supports the graphical requirements
- Try running without rendering by modifying the render parameter in `test.py`

Sources: [README.md:139-140](), [README.md:213-225]()

## Extending Evaluation

You can extend the evaluation process by:

1. **Custom test scenarios**: Modify initial conditions in the environment to test robustness
2. **Statistical analysis**: Run multiple tests with different random seeds for more reliable metrics
3. **Visual recording**: Save rendered frames to create videos of successful and failed attempts

These extensions can provide deeper insights into your agent's performance and areas for improvement.

Sources: [README.md:137-151](), [README.md:58-64]()

## Conclusion

Testing and evaluation are crucial steps in the reinforcement learning workflow. Using the `test.py` script, you can assess whether your trained agent has successfully learned to perform the rocket hovering or landing tasks. By analyzing both visual behavior and quantitative metrics, you can determine the effectiveness of your training process and identify areas for potential improvement.

For more information on the training process and hyperparameter configuration, see [Training Process](#5) and [Hyperparameter Configuration](#5.1).

Sources: [README.md:135-151](), [README.md:204-225]()

---

# Page: Visualization

# Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__pycache__/rocket.cpython-311.pyc](__pycache__/rocket.cpython-311.pyc)
- [__pycache__/utils.cpython-311.pyc](__pycache__/utils.cpython-311.pyc)

</details>



This page provides a comprehensive overview of the visualization components in the PPO Rocket Landing system. The visualization system serves two primary purposes: rendering the rocket environment during simulation and displaying training metrics to track learning progress. 

For information about the underlying physics simulation, see [Physics Simulation](#4.3). For details about evaluating trained models, see [Testing and Evaluation](#5.2).

## Visualization Architecture

The visualization system in this codebase is divided into two main components: environment rendering and training metrics visualization. These components work together to provide a complete visual representation of both the rocket's behavior and the training progress.

```mermaid
flowchart TD
    subgraph "Visualization Components"
        direction TB
        env["Environment Rendering"]
        metrics["Training Metrics"]
    end

    subgraph "Environment Rendering Components"
        rocket_render["Rocket.render()"]
        bg_img["Background Images"]
        polygon_creation["Polygon Creation"]
        trajectory["Trajectory Visualization"]
        text_overlay["Text Information"]
    end

    subgraph "Metrics Components"
        rewards["Rewards Plotting"]
        episodes["Episode Statistics"]
    end

    env --> rocket_render
    env --> bg_img
    rocket_render --> polygon_creation
    rocket_render --> trajectory
    rocket_render --> text_overlay
    
    metrics --> rewards
    metrics --> episodes
    
    classDef component stroke-width:2px;
    class env,metrics,rocket_render component;
```

Sources: [__pycache__/rocket.cpython-311.pyc:153-195]()

## Environment Rendering System

The environment rendering system uses OpenCV to create a visual representation of the rocket and its environment. The rendering pipeline transforms world coordinates to pixel coordinates, creates polygons for various objects, and applies visual effects.

```mermaid
sequenceDiagram
    participant Main as Main Script
    participant Rocket as Rocket Class
    participant Utils as Utilities
    participant CV2 as OpenCV
    
    Main->>Rocket: Call render() method
    Rocket->>Rocket: create_polygons()
    Rocket->>Utils: load_bg_img() if needed
    Rocket->>Rocket: draw_trajectory() if enabled
    Rocket->>Rocket: draw_text() for state info
    
    Rocket->>Rocket: wd2pxl() (world to pixel conversion)
    Rocket->>Rocket: draw_a_polygon() for each object
    Rocket->>Rocket: crop_alongwith_camera() if tracking enabled
    
    Rocket->>CV2: imshow() to display frame
    CV2-->>Main: Return rendered frame
```

Sources: [__pycache__/rocket.cpython-311.pyc:163-167](), [__pycache__/utils.cpython-311.pyc:13-22]()

### Coordinate Transformation

The visualization system uses a coordinate transformation from world space (physical simulation) to pixel space (rendering). This is handled by the `wd2pxl` method which maps physical positions to screen coordinates.

```mermaid
flowchart LR
    subgraph "World Coordinates"
        world_state["Physical State"]
        physics["Physics Simulation"]
    end
    
    subgraph "Pixel Coordinates"
        pixels["Screen Pixels"]
        render["Visual Rendering"]
    end
    
    world_state --> physics
    physics --> transform["wd2pxl() Transform"]
    transform --> pixels
    pixels --> render
```

Sources: [__pycache__/rocket.cpython-311.pyc:244-246]()

### Visual Elements

The environment renderer creates various visual elements to represent the rocket, its trajectory, and environmental features.

#### Polygon Creation

The system creates polygons for different visual elements:

1. Rocket body - Represented by polygons based on the rocket type (falcon or starship)
2. Engine fire - Visualized when thrusters are active
3. Landing/target zone - Shown as markers for the desired landing area
4. Trajectory lines - Visualizing the path of the rocket

```mermaid
flowchart TD
    subgraph "Polygon Creation"
        create_polygons["create_polygons()"]
        rocket_type{"Rocket Type"}
        
        create_polygons --> rocket_type
        
        rocket_type -->|"falcon"| falcon["Create Falcon Model"]
        rocket_type -->|"starship"| starship["Create Starship Model"]
        
        falcon --> draw["Draw Polygons"]
        starship --> draw
    end
    
    subgraph "Helper Functions"
        rect["create_rectangle_poly()"]
        circle["create_circle_poly()"]
        ellipse["create_ellipse_poly()"]
    end
    
    draw --> rect
    draw --> circle
    draw --> ellipse
```

Sources: [__pycache__/rocket.cpython-311.pyc:198-236](), [__pycache__/utils.cpython-311.pyc:23-39]()

## Training Metrics Visualization

The training process generates metrics that are visualized to help monitor and evaluate the learning progress. The system tracks and displays metrics including:

1. Episode rewards
2. Average rewards over time
3. Episode lengths
4. Policy loss and value loss

```mermaid
flowchart LR
    subgraph "Training Process"
        training["train.py"]
        ppo["PPO Algorithm"]
        rollout["Rollout Buffer"]
    end
    
    subgraph "Metrics Tracking"
        rewards["Episode Rewards"]
        avg_rewards["Moving Average"]
        losses["Policy/Value Loss"]
    end
    
    subgraph "Visualization"
        plotting["Plotting Functions"]
        display["Display/Save Plots"]
    end
    
    training --> ppo
    ppo --> rollout
    rollout --> rewards
    rewards --> avg_rewards
    ppo --> losses
    
    rewards --> plotting
    avg_rewards --> plotting
    losses --> plotting
    
    plotting --> display
```

Sources: [__pycache__/utils.cpython-311.pyc:7-11]()

### Moving Average for Smoothed Metrics

The visualization system uses a moving average function to smooth out the noisy reward signals, providing a clearer view of the training progress. This is implemented in the `moving_avg` function in `utils.py`.

```mermaid
flowchart LR
    raw["Raw Rewards"] --> moving_avg["moving_avg()"]
    moving_avg --> smoothed["Smoothed Rewards"]
    smoothed --> plot["Plot Generation"]
```

Sources: [__pycache__/utils.cpython-311.pyc:7-11]()

## Implementation Details

### Render Method

The `render` method in the `Rocket` class is the main entry point for environment visualization. It takes several parameters:

| Parameter | Description |
|-----------|-------------|
| `window_name` | Name of the display window |
| `wait_time` | Milliseconds to wait between frames |
| `with_trajectory` | Whether to show trajectory path |
| `with_camera_tracking` | Whether to follow the rocket |

The method creates a canvas, generates polygons for the rocket and environment, draws the trajectory (if enabled), adds text information, and displays the resulting frame.

Sources: [__pycache__/rocket.cpython-311.pyc:163-167]()

### Key Components for Visualization

1. **Background Images**: Loaded using `load_bg_img` for different scenarios (hover vs. landing)

2. **Polygon Drawing**: The process of drawing objects follows these steps:
   - Create polygon vertices in world space
   - Transform vertices to pixel space using `wd2pxl`
   - Draw polygons with OpenCV using `draw_a_polygon`

3. **Text Overlay**: Status information is displayed using `draw_text`, showing:
   - Simulation time
   - Step count
   - Position (x, y)
   - Velocity (vx, vy)
   - Angle and angular velocity

4. **Trajectory Visualization**: The `draw_trajectory` method creates a visual representation of the rocket's path by:
   - Creating a trajectory panel
   - Plotting points from the state buffer
   - Scaling and transforming coordinates

Sources: [__pycache__/rocket.cpython-311.pyc:237-245](), [__pycache__/rocket.cpython-311.pyc:247-286](), [__pycache__/rocket.cpython-311.pyc:287-316]()

### Camera Tracking

When camera tracking is enabled, the `crop_alongwith_camera` method creates a view that follows the rocket:

1. Calculates the rocket's position in pixel space
2. Determines the appropriate region to display
3. Crops the canvas to keep the rocket in view

This gives a more focused view of the rocket as it moves through the environment.

Sources: [__pycache__/rocket.cpython-311.pyc:307-315]()

## Visualization During Training and Testing

During training and testing, visualization is used differently:

1. **Training**: Environment rendering is typically disabled or used sparingly to increase training speed, while metrics visualizations are used to monitor progress.

2. **Testing**: Environment rendering is enabled to observe the trained agent's behavior, with options for trajectory visualization and camera tracking.

The level of visualization detail can be controlled through parameters passed to the `render` method.

```mermaid
flowchart TD
    subgraph "Training Mode"
        train["train.py"]
        metrics_vis["Metrics Visualization"]
        limited_render["Limited Environment Rendering"]
    end
    
    subgraph "Testing Mode"
        test["test.py"]
        full_render["Full Environment Rendering"]
        trajectory["Trajectory Visualization"]
        camera["Camera Tracking"]
    end
    
    train --> metrics_vis
    train -->|"Optional"| limited_render
    
    test --> full_render
    full_render --> trajectory
    full_render --> camera
```

Sources: [__pycache__/rocket.cpython-311.pyc:163-167]()

## Conclusion

The visualization system in the PPO Rocket Landing project provides comprehensive tools for both monitoring the training process and observing the agent's behavior. The environment rendering system creates a visual representation of the rocket and its environment, while the metrics visualization helps track and evaluate the learning progress.

---

# Page: Training Metrics

# Training Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/rewards-episode.png](images/rewards-episode.png)
- [images/rewards-timesteps.png](images/rewards-timesteps.png)

</details>



This page documents the metrics collected and visualized during the training process of the PPO rocket landing agent. It covers how metrics are tracked, displayed, and stored, providing essential information for monitoring training progress and evaluating agent performance. For information about the environment visualization itself, see [Environment Rendering](#6.2).

## Overview of Training Metrics

The PPO Rocket Landing implementation collects various metrics during training to track the agent's learning progress. These metrics are essential for evaluating model performance, diagnosing issues, and determining when the model has converged to an acceptable policy.

```mermaid
flowchart TD
    subgraph "Metrics Collection"
        rewards["Episode Rewards"]
        avg_rewards["Running Average"]
        time_steps["Timestep Tracking"]
        loss_stats["PPO Loss Statistics"]
    end
    
    subgraph "Visualization"
        real_time["Real-time Plotting"]
        console["Console Output"]
        saved_plots["Saved Reward Charts"]
    end
    
    subgraph "Storage"
        log_files["PPO_logs/"]
        checkpoints["PPO_preTrained/"]
    end
    
    rewards --> avg_rewards
    rewards --> real_time
    rewards --> log_files
    avg_rewards --> console
    avg_rewards --> real_time
    time_steps --> real_time
    loss_stats --> log_files
    
    real_time --> saved_plots
    log_files --> post_analysis["Post-training Analysis"]
```

Sources: [README.md:7](), [README.md:123-128]()

## Key Metrics Tracked

The system tracks several important metrics during the training process:

| Metric | Description | Usage |
|--------|-------------|-------|
| Episode Reward | Total cumulative reward for each completed episode | Primary indicator of performance |
| Running Average Reward | Moving average of rewards over recent episodes | Smoothed trend of agent improvement |
| Reward Variability | Statistical variance in rewards | Indicates consistency of agent behavior |
| Training Timesteps | Total environment steps taken | Tracks training progress |
| Episodes Completed | Count of finished episodes | Secondary progress metric |
| PPO Loss Values | Actor loss, critic loss, entropy | Technical metrics for algorithm stability |

Sources: [README.md:223-226]()

## Metric Collection Process

Metrics collection is integrated directly into the training loop, with data gathered at specific frequencies defined by hyperparameters.

```mermaid
sequenceDiagram
    participant Train as train.py
    participant PPO as PPO Algorithm
    participant Env as Rocket Environment
    participant Utils as utils.py
    
    Note over Train: Initialize training parameters
    
    loop For max_training_timesteps
        Train->>Env: Step environment
        Env->>Train: Return (state, reward, done)
        
        alt Episode completed
            Train->>Utils: Log episode reward
            Utils->>Utils: Update running average
        end
        
        alt print_freq reached
            Train->>Utils: Print average reward to console
        end
        
        alt log_freq reached
            Utils->>Utils: Log metrics to files
            Utils->>Utils: Update visualization
        end
        
        alt save_model_freq reached
            Train->>PPO: Get current policy
            Train->>Utils: Save model checkpoint with metrics
        end
    end
```

Sources: [README.md:115-128](), [README.md:223-226]()

## Real-time Visualization

The system provides real-time visualization of training metrics to help monitor progress:

1. **Console Output**: Training progress is displayed in the console at regular intervals (controlled by `print_freq`)
2. **Real-time Plots**: A continuously updated plot shows the moving average reward and variability

The visualization component uses matplotlib to create plots that update during training, showing:
- Reward trend over time (episodes or timesteps)
- Variability bands around the moving average
- Current performance metrics

Sources: [README.md:125-126](), [README.md:7]()

## Metrics Storage

Training metrics are stored for later analysis and reference:

```mermaid
graph TD
    subgraph "Training Process"
        collection["Metrics Collection"] 
    end
    
    subgraph "Storage System"
        logs["PPO_logs/ Directory"]
        checkpoints["PPO_preTrained/ Directory"]
    end
    
    collection -->|"Regular Intervals (log_freq)"|logs
    collection -->|"Checkpoint Intervals (save_model_freq)"|checkpoints
    
    logs -->|"Contains"|reward_logs["Reward History"]
    logs -->|"Contains"|training_params["Hyperparameters"]
    logs -->|"Contains"|progress_stats["Training Statistics"]
    
    checkpoints -->|"Contains"|models["Model States"]
    checkpoints -->|"Contains"|metadata["Performance Metadata"]
```

Sources: [README.md:128](), [README.md:162-163]()

## Hyperparameters Affecting Metrics

Several hyperparameters control how metrics are collected, displayed, and stored:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `print_freq` | Frequency of printing average reward to console | Defined in train.py |
| `log_freq` | Frequency of logging metrics to files | Defined in train.py |
| `save_model_freq` | Frequency of saving model checkpoints with metrics | Defined in train.py |
| `max_ep_len` | Maximum episode length in timesteps | Defined in train.py |
| `max_training_timesteps` | Total training steps to perform | Defined in train.py |

Sources: [README.md:221-224]()

## Reward Visualization Examples

The system generates reward charts that show training progress:

1. **Rewards vs. Timesteps**: Shows the reward trend over environment steps
   - ![RewardsChart](images/rewards-timesteps.png)

2. **Rewards vs. Episodes**: Shows the reward trend over completed episodes
   - Used for analyzing training stability

The reward charts include:
- Running average (solid line)
- Variability range (shaded area)
- Raw reward data points (optional)

Sources: [README.md:7](), [README.md:230]()

## Interpreting Training Metrics

Understanding what metrics indicate about training progress:

1. **Increasing Average Reward**: The agent is improving its policy
2. **Plateauing Reward**: The agent may have reached optimal performance or is stuck
3. **High Variability**: May indicate unstable learning or inconsistent environment dynamics
4. **Sudden Drops**: Could suggest exploration of new strategies or instability

For the rocket landing task specifically:
- Early training typically shows negative rewards as the rocket crashes
- Mid-training shows increasing rewards as the agent learns basic control
- Late training shows stabilization as the agent refines its landing/hovering policy

Sources: [README.md:230-231]()

## Accessing Metrics Programmatically

To access and analyze metrics after training:

1. **Log Files**: Located in the `PPO_logs` directory
2. **Visualization**: The saved plots in the images directory
3. **Loading Checkpoints**: When testing the agent, performance metrics are printed to console

```python
# Example workflow for accessing metrics (pseudocode)
import matplotlib.pyplot as plt
import numpy as np

# Load metrics from log files
metrics = load_metrics_from_logs("PPO_logs/RocketLanding/")

# Plot custom visualization
plt.figure(figsize=(10, 6))
plt.plot(metrics['timesteps'], metrics['avg_rewards'])
plt.fill_between(metrics['timesteps'], 
                metrics['avg_rewards'] - metrics['std_rewards'],
                metrics['avg_rewards'] + metrics['std_rewards'],
                alpha=0.3)
plt.xlabel('Timesteps')
plt.ylabel('Average Reward')
plt.title('Training Progress')
plt.show()
```

Sources: [README.md:128](), [README.md:137-151]()

## Relationship to Other Components

Training metrics interact with several other system components:

```mermaid
graph TD
    subgraph "Core Components"
        ppo["PPO Algorithm"]
        env["Rocket Environment"]
        train["Training Process"]
    end
    
    subgraph "Metrics System"
        collector["Metrics Collector"]
        visualizer["Metrics Visualizer"]
        logger["Metrics Logger"]
    end
    
    subgraph "Storage & Analysis"
        model_storage["Model Checkpoints"]
        logs["Performance Logs"]
        analyzer["Post-training Analysis"]
    end
    
    ppo -->|"Loss Stats"|collector
    env -->|"Rewards"|collector
    train -->|"Episode Stats"|collector
    
    collector -->|"Formatted Data"|visualizer
    collector -->|"Raw Data"|logger
    
    logger -->|"Write"|logs
    train -->|"Save with Metrics"|model_storage
    
    logs -->|"Load"|analyzer
    model_storage -->|"Load"|analyzer
    
    visualizer -->|"Display"|console["Console Output"]
    visualizer -->|"Plot"|charts["Real-time Charts"]
```

Sources: [README.md:155-164]()

## Conclusion

Training metrics are a vital part of the PPO Rocket Landing project, providing insights into agent performance and training progress. By monitoring these metrics, you can:

1. Track the learning progress of the agent
2. Identify potential issues in training
3. Determine when the agent has learned an effective policy
4. Compare performance across different hyperparameter settings

The metrics visualization and logging systems make it easy to monitor training in real-time and analyze results after training is complete.

---

# Page: Environment Rendering

# Environment Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__pycache__/rocket.cpython-311.pyc](__pycache__/rocket.cpython-311.pyc)
- [__pycache__/utils.cpython-311.pyc](__pycache__/utils.cpython-311.pyc)
- [hover.jpg](hover.jpg)
- [images/image1.png](images/image1.png)
- [images/image2.png](images/image2.png)
- [landing.jpg](landing.jpg)

</details>



This page documents the visual rendering system of the rocket environment in the PPO Rocket Landing project. It explains how the rocket simulation is converted into a visual representation, including the rendering pipeline, visual elements, coordinate transformations, and usage options. For information about the physics simulation itself, see [Physics Simulation](#4.3).

## Rendering Overview

The rocket environment's rendering system visualizes the simulation state using OpenCV. It displays the rocket, its trajectory, target points, and provides real-time state information. The rendering system supports different rocket types (falcon, starship) and offers options like camera tracking and trajectory visualization.

The renderer converts the simulation's physical state (positions, velocities, angles) into a visual representation on a 2D canvas.

```mermaid
flowchart TD
    subgraph "Rendering System"
        state["Simulation State"] --> createPolygons["create_polygons()"]
        createPolygons --> drawPolygons["draw_a_polygon()"]
        state --> drawText["draw_text()"]
        state --> drawTrajectory["draw_trajectory()"]
        state --> cropCamera["crop_alongwith_camera()"]
        
        background["Background Image"] --> canvas["Canvas"]
        drawPolygons --> canvas
        drawText --> canvas
        drawTrajectory --> canvas
        cropCamera --> finalFrame["Final Frame"]
        canvas --> finalFrame
    end
    
    finalFrame --> display["Display Window"]
```

Sources:
- [rocket.py:1628-1676]() - `render` method
- [rocket.py:647-1234]() - `create_polygons` method
- [utils.py:20-23]() - `load_bg_img` function

## Rendering Pipeline

The rendering process follows these key steps:

1. **State Access**: The current simulation state (position, velocity, angle, etc.) is accessed.
2. **Polygon Creation**: State data is used to create polygon representations of the rocket and environment elements.
3. **Coordinate Transformation**: World coordinates are converted to pixel coordinates.
4. **Drawing**: Polygons and other elements are drawn on the canvas using OpenCV.
5. **Text Overlay**: State information is added as text overlay.
6. **Optional Processing**: Trajectory visualization and camera tracking are applied if enabled.
7. **Display**: The final frame is displayed in a window.

```mermaid
sequenceDiagram
    participant State as "Simulation State"
    participant Rocket as "Rocket.render()"
    participant Utils as "Utility Functions"
    participant Polygons as "Polygon Creation"
    participant Drawing as "OpenCV Drawing"
    participant Display as "Window Display"
    
    State->>Rocket: Current state values
    Rocket->>Utils: load_bg_img()
    Utils-->>Rocket: Background canvas
    Rocket->>Polygons: create_polygons()
    Polygons-->>Rocket: Polygon points
    Rocket->>Drawing: draw_a_polygon()
    Rocket->>Drawing: draw_text()
    
    alt with_trajectory enabled
        Rocket->>Drawing: draw_trajectory()
    end
    
    alt with_camera_tracking enabled
        Rocket->>Drawing: crop_alongwith_camera()
    end
    
    Drawing-->>Rocket: Composed frame
    Rocket->>Display: cv2.imshow()
    Rocket->>Display: cv2.waitKey()
```

Sources:
- [rocket.py:1628-1676]() - `render` method
- [rocket.py:1282-1625]() - `draw_trajectory` and `crop_alongwith_camera` methods
- [rocket.py:1235-1280]() - `draw_a_polygon` method

## Visual Elements

The rendering system visualizes several key elements:

### Rocket Representation

The rocket is rendered as a set of polygons representing its body and engine. Different rocket types have different visual representations:

- **Falcon** - A simple rocket with body and engine components
- **Starship** - A more complex rocket shape with additional details

The rocket's orientation reflects its current angle, and the engine shows visual feedback when it's activated.

### Environment Elements

- **Target Region** - Circular area indicating the landing or hovering target
- **Background** - Background image loaded from files like `hover.jpg` or `landing.jpg`
- **Trajectory** - Optional line showing the rocket's path over time
- **Text Information** - Overlay showing simulation time, steps, position, velocity, and angle

```mermaid
graph TD
    subgraph "Visual Elements"
        rocket["Rocket
        (falcon or starship)"]
        
        subgraph "Rocket Components"
            body["Body Polygon"]
            engine["Engine Polygon"]
            nozzle["Nozzle"]
        end
        
        subgraph "Environment"
            target["Target Region"]
            background["Background Image"]
            trajectory["Trajectory Path"]
            info["Text Information"]
        end
        
        rocket --- body
        rocket --- engine
        rocket --- nozzle
    end
```

Sources:
- [rocket.py:647-1234]() - `create_polygons` method
- [rocket.py:1398-1625]() - `draw_text` and `draw_trajectory` methods
- [hover.jpg]() - Background image for hover task

## Coordinate Transformations

The rendering system uses a coordinate transformation pipeline to convert from simulation world coordinates to screen pixel coordinates:

1. **World Coordinates** - Physical simulation units (meters)
2. **Pixel Coordinates** - Screen display units (pixels)

The conversion happens primarily in the `wd2pxl` method, which:
- Scales coordinates based on viewport dimensions
- Translates coordinates to the appropriate screen position
- Handles inverted y-axis (world y increases upward, screen y increases downward)

```mermaid
flowchart LR
    subgraph "World Coordinates"
        wx["x (meters)"]
        wy["y (meters)"]
    end
    
    subgraph "Transformation Pipeline"
        scale["Scale by viewport"]
        translate["Translate origin"]
        invert["Invert y-axis"]
    end
    
    subgraph "Pixel Coordinates"
        px["x (pixels)"]
        py["y (pixels)"]
    end
    
    wx --> scale
    wy --> scale
    scale --> translate
    translate --> invert
    invert --> px
    invert --> py
```

Sources:
- [rocket.py:1354-1396]() - `wd2pxl` method
- [rocket.py:1235-1280]() - Coordinate usage in `draw_a_polygon`

## Implementation Details

### Key Rendering Methods

The `Rocket` class implements several methods for rendering:

| Method | Purpose |
|--------|---------|
| `render()` | Main rendering entry point, orchestrates the rendering process |
| `create_polygons()` | Creates polygon representations of visual elements |
| `draw_a_polygon()` | Draws a polygon on the canvas using OpenCV |
| `draw_trajectory()` | Visualizes the rocket's trajectory |
| `draw_text()` | Displays text information on the canvas |
| `crop_alongwith_camera()` | Adjusts view to follow rocket when tracking is enabled |
| `wd2pxl()` | Converts world coordinates to pixel coordinates |

### OpenCV Usage

The rendering system relies heavily on OpenCV for:
- Loading and manipulating images
- Drawing polygons using `fillPoly` and `polylines`
- Adding text with `putText`
- Displaying frames with `imshow` and `waitKey`

```mermaid
graph TD
    subgraph "OpenCV Functions"
        imread["cv2.imread()"]
        fillPoly["cv2.fillPoly()"]
        polylines["cv2.polylines()"]
        putText["cv2.putText()"]
        imshow["cv2.imshow()"]
        waitKey["cv2.waitKey()"]
    end
    
    subgraph "Rendering Methods"
        render["render()"]
        createPolygons["create_polygons()"]
        drawPolygon["draw_a_polygon()"]
        drawText["draw_text()"]
        drawTrajectory["draw_trajectory()"]
    end
    
    imread --> render
    fillPoly --> drawPolygon
    polylines --> drawPolygon
    putText --> drawText
    drawPolygon --> render
    drawText --> render
    drawTrajectory --> render
    imshow --> render
    waitKey --> render
```

Sources:
- [rocket.py:1628-1676]() - OpenCV usage in `render` method
- [rocket.py:1235-1280]() - OpenCV drawing in `draw_a_polygon`
- [utils.py:20-23]() - OpenCV image loading

### Polygon Creation

The rendering system uses several utility functions to create different types of polygons:

- `create_circle_poly` - Creates a circular polygon (used for target regions)
- `create_ellipse_poly` - Creates elliptical polygons
- `create_rectangle_poly` - Creates rectangular polygons

It also uses transformation matrices for rotating and positioning polygons:
- `scale_matrix` - Scales polygon points
- `rotation_matrix` - Rotates polygon points
- `translation_matrix` - Translates polygon points
- `create_pose_matrix` - Combines transformations

Sources:
- [utils.py:28-70]() - Polygon creation utilities
- [utils.py:71-117]() - Transformation matrices

## Usage and Configuration

The render method can be called with several parameters to customize the visualization:

```python
render(window_name="env", wait_time=1, with_trajectory=True, with_camera_tracking=False)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| window_name | string | Name of the display window |
| wait_time | int | Time to wait after displaying frame (ms) |
| with_trajectory | bool | Whether to show trajectory path |
| with_camera_tracking | bool | Whether camera follows rocket |

### Example Rendering Loop

A typical usage of the rendering system in the training or testing loop looks like:

```python
# Initialized environment
env = Rocket(task="hover", rocket_type="falcon")

# Simulation loop
for episode in range(num_episodes):
    state = env.reset()
    for step in range(max_steps):
        action = agent.select_action(state)
        next_state, reward, done = env.step(action)
        
        # Render the current state
        env.render(with_trajectory=True)
        
        if done:
            break
        state = next_state
```

Sources:
- [rocket.py:1628-1676]() - `render` method parameters
- [rocket.py:439-579]() - `step` method that updates state

## Integration with PPO System

The rendering system integrates with the broader PPO Rocket Landing system by visualizing the environment state that the agent interacts with. This visualization is crucial for:

1. **Debugging** - Visually inspecting agent behavior
2. **Training Monitoring** - Observing how the agent improves over time
3. **Demonstration** - Showing the trained agent's performance
4. **Understanding Environment Dynamics** - Visualizing physics and state transitions

```mermaid
graph TD
    subgraph "PPO System"
        agent["PPO Agent"]
        env["Rocket Environment"]
        training["Training Loop"]
        
        subgraph "Environment Components"
            physics["Physics Simulation"]
            render["Rendering System"]
            reward["Reward Calculation"]
        end
    end
    
    training --> agent
    training --> env
    agent --> env
    env --> physics
    physics --> render
    physics --> reward
    render --> training
```

Sources:
- [rocket.py:647-1676]() - Rendering components
- System architecture diagrams from repository overview

## Conclusion

The environment rendering system provides a visual representation of the rocket landing simulation, enabling human observation and understanding of the agent's behavior. Through a combination of OpenCV drawing operations and coordinate transformations, it creates an intuitive visualization of the rocket's state, trajectory, and environment.

The system is flexible, supporting different rocket types, camera tracking options, and trajectory visualization, making it suitable for both training monitoring and demonstration purposes.
<!-- source: DeepWiki mcp.deepwiki.com · repo arrival-ltd/catalyst-rl-tutorial · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [images/logo.png](images/logo.png)
- [requirements.txt](requirements.txt)

</details>



This document provides an introduction to the Catalyst RL Tutorial repository, which demonstrates how to apply Deep Reinforcement Learning (DRL) to robotic assembly tasks. The tutorial focuses on a peg-in-hole insertion task using a simulated UR5 robot and showcases a complete end-to-end pipeline for training the robot in simulation and transferring the learned skills to real-world applications.

For more detailed information about specific components, please refer to [System Architecture](#2) and [Environment](#3).

## Purpose and Scope

The Catalyst RL Tutorial repository serves as an educational resource that illustrates:

1. How to create a reinforcement learning environment using the CoppeliaSim robot simulator
2. How to implement and train a TD3 (Twin Delayed Deep Deterministic Policy Gradient) reinforcement learning agent
3. How to integrate these components into a complete training and inference pipeline
4. How to transfer simulation-trained policies to real robots

The tutorial specifically addresses the peg-in-hole insertion task, a common assembly operation in manufacturing settings, but the approach can be generalized to other robotic manipulation tasks.

Sources: [README.md:5-10]()

## System Overview

The system consists of several interconnected components that work together to train a reinforcement learning agent for the robotic assembly task.

### Key Components

```mermaid
graph TD
    subgraph "Simulation"
        A["CoppeliaSim Simulator"] --- B["PyRep Interface"]
        B --- C["UR5 Robot Scene"]
    end
    
    subgraph "Environment Interface"
        D["CoppeliaSimEnvWrapper"] --- B
    end
    
    subgraph "Reinforcement Learning"
        E["TD3 Agent"] --- F["UR5Actor"]
        E --- G["UR5StateActionCritic"]
        F --- H["Neural Networks"]
        G --- H
    end
    
    subgraph "Training Infrastructure"
        I["Training Pipeline"] --- J["Sampler"]
        I --- K["Trainer"]
        I --- L["MongoDB"]
        I --- M["TensorBoard"]
        J --- D
        K --- E
    end
    
    N["Configuration Files"] --> I
    N --> E
    N --> D
```

**Title: High-Level System Architecture**

Sources: [README.md:13-21](), [README.md:244-247]()

### Main Components

1. **Simulation Environment**: The CoppeliaSim simulator provides a virtual environment containing a UR5 robot with an RG2 gripper, and a peg-in-hole assembly scenario.

2. **Environment Interface**: The `CoppeliaSimEnvWrapper` class provides a standardized gym-compatible interface between the simulator and the reinforcement learning agent.

3. **Reinforcement Learning Agent**: A TD3 agent consisting of an actor network (`UR5Actor`) that selects actions and twin critic networks (`UR5StateActionCritic`) that evaluate state-action pairs.

4. **Training Infrastructure**: Components for sampling experiences, training the agent, storing data, and visualizing training progress.

5. **Configuration System**: YAML files that define the environment parameters, neural network architectures, and training hyperparameters.

Sources: [README.md:22-63](), [README.md:208-242]()

## Reinforcement Learning Approach

The system utilizes the TD3 (Twin Delayed Deep Deterministic Policy Gradient) algorithm, which is particularly well-suited for continuous control tasks like robotic manipulation.

```mermaid
graph TD
    subgraph "Agent Architecture"
        A["Environment State"] --> B["UR5Actor"]
        B --> C["Action"]
        C --> D["Environment"]
        D --> E["Reward"]
        D --> A
        
        F["Replay Buffer"] --> G["Twin Critics"]
        A --> F
        C --> F
        E --> F
        
        G --> H["Policy Update"]
        H --> B
    end
```

**Title: TD3 Agent Learning Process**

Sources: [README.md:208-219]()

### Neural Network Architecture

```mermaid
graph TD
    subgraph "Actor Network"
        A["Camera Image Input"] --> B["CNN Image Network"]
        B --> C["Feature Extraction"]
        C --> D["MLP Network"]
        D --> E["Action Output"]
    end
    
    subgraph "Critic Network"
        F["Camera Image Input"] --> G["CNN Image Network"]
        H["Action Input"] --> I["Action Processing"]
        G --> J["Feature Concatenation"]
        I --> J
        J --> K["MLP Network"]
        K --> L["Q-Value Output"]
    end
```

**Title: Neural Network Architectures for Actor and Critic**

Sources: [README.md:221-242]()

## Training Process

The training process involves:

1. **Environment Exploration**: Samplers interact with the CoppeliaSim environment through the wrapper, collecting experiences based on the current policy.

2. **Experience Collection**: State transitions, actions, and rewards are stored in a database.

3. **Policy Improvement**: The trainer reads experiences and uses them to update the TD3 agent's policy.

4. **Iterative Learning**: As training progresses, the sampler uses increasingly better policies to gather more effective training data.

```mermaid
flowchart LR
    A["Environment\n(CoppeliaSim)"] -->|"States"| B["Actor Policy"]
    B -->|"Actions"| A
    A -->|"States, Rewards"| C["Sampler"]
    C -->|"Experiences"| D["Database"]
    D -->|"Batches"| E["Trainer"]
    E -->|"Policy Updates"| B
    E -->|"Metrics"| F["TensorBoard"]
```

**Title: Data Flow During Training**

Sources: [README.md:244-256]()

## Environment Configuration

The simulation environment is configured to:

1. Randomize the position of the hole (target) for each episode
2. Randomize the colors of objects to encourage visual robustness
3. Provide visual observations from a camera
4. Calculate rewards based on the distance to the goal and successful insertions
5. Detect collisions and episode termination conditions

Sources: [README.md:144-186]()

## Key Files and Components

| Component | File Path | Description |
|-----------|-----------|-------------|
| Environment Wrapper | `src/env.py` | Implements the interface between the RL agent and CoppeliaSim |
| Actor Network | Configuration in YAML files | Determines actions based on environment observations |
| Critic Network | Configuration in YAML files | Evaluates state-action pairs to train the actor |
| Training Script | `scripts/run-training.sh` | Sets up and starts the training process |
| Inference Script | `scripts/run-inference.sh` | Runs a trained model for testing |

Sources: [README.md:24-63](), [README.md:208-256]()

## Running the System

The system can be run in two modes:

1. **Training Mode**: Executing `scripts/run-training.sh` starts the complete training pipeline, including the simulator, MongoDB, TensorBoard, trainer, and samplers.

2. **Inference Mode**: After training, `scripts/run-inference.sh` can be used to run the trained policy, either in simulation or on a real robot.

Progress can be monitored through TensorBoard visualizations showing rewards per episode and other metrics.

Sources: [README.md:250-261]()

---


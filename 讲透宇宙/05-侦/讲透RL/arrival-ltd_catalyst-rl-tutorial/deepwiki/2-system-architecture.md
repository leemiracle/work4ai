<!-- source: DeepWiki mcp.deepwiki.com · repo arrival-ltd/catalyst-rl-tutorial · page 2 System Architecture · fetched 2026-12-07 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/__init__.py](src/__init__.py)

</details>



This document describes the overall architecture of the Catalyst RL tutorial system, which implements a reinforcement learning solution for robotic assembly tasks. We'll cover the key components and their relationships, focusing on how the environment simulator, reinforcement learning algorithms, and training infrastructure work together. For specific details about the TD3 reinforcement learning approach, see [TD3 Reinforcement Learning Approach](#2.1), and for information about the data flow during training, see [Data Flow & Training Process](#2.2).

## System Overview

The Catalyst RL tutorial system is designed to train a UR5 robotic arm to perform peg-in-hole insertion tasks using deep reinforcement learning. The system follows a modular architecture that separates the simulation environment, the reinforcement learning agent, and the training infrastructure.

```mermaid
graph TD
    subgraph "Simulation Environment"
        CoppeliaSim["CoppeliaSim"]
        PyRep["PyRep"]
        Scene["UR5.ttt Scene"]
    end
    
    subgraph "Environment Wrapper"
        EnvWrapper["CoppeliaSimEnvWrapper"]
    end
    
    subgraph "Reinforcement Learning Components"
        Agent["TD3 Agent"]
        Actor["UR5Actor"]
        Critic["UR5StateActionCritic"]
        Networks["Neural Networks"]
    end
    
    subgraph "Training Infrastructure"
        Trainer["Trainer"]
        Sampler["Sampler"]
        MongoDB["MongoDB"]
        TensorBoard["TensorBoard"]
    end
    
    CoppeliaSim --- PyRep
    PyRep --- Scene
    PyRep --- EnvWrapper
    EnvWrapper --- Agent
    Agent --- Actor
    Agent --- Critic
    Actor --- Networks
    Critic --- Networks
    Sampler --- EnvWrapper
    Trainer --- Agent
    Sampler --- MongoDB
    Trainer --- MongoDB
    Trainer --- TensorBoard
```

Sources: [README.md:5-20](), [src/__init__.py:1-10]()

## Key Components

### Simulation Environment

The simulation environment consists of:

1. **CoppeliaSim**: A versatile robot simulation platform that provides the physics engine and robot models.
2. **PyRep**: A toolkit built on top of CoppeliaSim that facilitates Python programming for robot control.
3. **UR5.ttt Scene**: A specific scene file that contains the UR5 robot with an RG2 gripper and the peg-in-hole task setup.

The simulation provides a realistic environment for the robot to learn peg-in-hole insertion tasks without the need for a physical robot during training.

Sources: [README.md:12-20]()

### Environment Wrapper

The `CoppeliaSimEnvWrapper` class serves as an interface between the reinforcement learning agent and the CoppeliaSim simulator. It implements the `EnvironmentSpec` interface from Catalyst RL, which provides a standardized way to interact with the environment.

```mermaid
classDiagram
    class EnvironmentSpec {
        <<abstract>>
        +step(action)
        +reset()
        +observation_space
        +action_space
        +state_space
    }
    
    class CoppeliaSimEnvWrapper {
        -env: PyRep
        -vision_sensor: VisionSensor
        -gripper: Dummy
        -goal: Dummy
        -grasped_STL: Shape
        +step(action): observation, reward, done, info
        +reset(): observation
        -setup_scene()
        -get_observation()
        -distance_to_goal()
        -collision_check()
        -success_check()
        -apply_controls(action)
    }
    
    EnvironmentSpec <|-- CoppeliaSimEnvWrapper
```

The `CoppeliaSimEnvWrapper` handles:
- Initializing the simulation scene
- Processing observations (camera images)
- Calculating rewards based on task progress
- Detecting episode termination conditions (success, collision, timeout)
- Applying control actions to the robot

Sources: [README.md:22-186](), [src/__init__.py:3-7]()

### Reinforcement Learning Components

The reinforcement learning components consist of:

1. **TD3 Agent**: An implementation of the Twin Delayed Deep Deterministic Policy Gradient algorithm, which is suitable for continuous control tasks like robotic manipulation.
2. **UR5Actor**: The policy network that maps states (camera images) to actions (robot movements).
3. **UR5StateActionCritic**: The value network that evaluates state-action pairs.
4. **Neural Networks**: The underlying neural network architectures used by the actor and critic.

```mermaid
classDiagram
    class ActorSpec {
        <<abstract>>
        +forward(state)
        +get_from_params()
    }
    
    class CriticSpec {
        <<abstract>>
        +forward(state, action)
        +get_from_params()
    }
    
    class UR5Actor {
        -image_net: CNN
        -main_net: MLP
        -policy_head: MLP
        +forward(state): action
    }
    
    class UR5StateActionCritic {
        -image_net: CNN
        -action_net: MLP
        -main_net: MLP
        -value_head: MLP
        +forward(state, action): q_value
    }
    
    ActorSpec <|-- UR5Actor
    CriticSpec <|-- UR5StateActionCritic
```

The actor and critic networks are configured through YAML configuration files, which specify the architecture, hyperparameters, and training settings.

Sources: [README.md:208-242](), [src/__init__.py:4-9]()

### Training Infrastructure

The training infrastructure consists of:

1. **Sampler**: Collects experiences by interacting with the environment using the current policy.
2. **Trainer**: Updates the agent's policy using the collected experiences.
3. **MongoDB**: Stores collected experiences for replay buffer.
4. **TensorBoard**: Visualizes training metrics and progress.

The training process is distributed, with separate processes for sampling experiences and training the agent.

Sources: [README.md:246-255]()

## Component Interactions and Data Flow

The system follows a data flow where the sampler collects experiences, which are stored in a database and then used by the trainer to update the agent's policy.

```mermaid
sequenceDiagram
    participant S as Sampler
    participant E as CoppeliaSimEnvWrapper
    participant D as MongoDB
    participant T as Trainer
    participant A as TD3Agent
    
    S->>E: reset()
    E-->>S: initial_observation
    
    loop Until episode ends
        S->>A: get_action(observation)
        A-->>S: action
        S->>E: step(action)
        E-->>S: next_observation, reward, done, info
        S->>D: store_experience(observation, action, reward, next_observation, done)
    end
    
    T->>D: sample_batch()
    D-->>T: batch_of_experiences
    T->>A: update_policy(batch)
    A-->>T: updated_policy
    
    S->>A: update_weights()
```

As the training progresses, the sampler periodically updates its policy with the latest weights from the trainer, allowing it to collect better experiences over time.

Sources: [README.md:246-255]()

## Configuration System

The system uses YAML configuration files to define the environment settings, agent architecture, and training parameters. This provides flexibility to modify the system without changing the code.

| Configuration Section | Description |
|----------------------|-------------|
| `agent` | Specifies the agent type (e.g., `UR5Actor`, `UR5StateActionCritic`) |
| `algorithm` | Sets the reinforcement learning algorithm (e.g., `TD3`) |
| `image_net_params` | Configures the CNN for processing camera images |
| `main_net_params` | Configures the MLP for the actor/critic's main network |
| `action_net_params` | Configures the MLP for processing actions (critic only) |
| `environment` | Sets parameters for the simulation environment |
| `trainer` | Configures training hyperparameters |
| `sampler` | Configures experience collection settings |

Two main configuration files are used:
1. `config.yml`: Used for training
2. `config_inference.yml`: Used for inference with a trained model

Sources: [README.md:223-242](), [README.md:250-262]()

## Execution Flow

The system provides scripts for running both training and inference:

```mermaid
graph TD
    subgraph "Training Mode"
        RunTraining["run-training.sh"]
        Configs["prepare_configs.sh"]
        MongoDB["MongoDB"]
        TensorBoard["TensorBoard"]
        Trainer["catalyst-rl run-trainer"]
        Samplers["catalyst-rl run-samplers"]
    end
    
    subgraph "Inference Mode"
        RunInference["run-inference.sh"]
        InferenceConfigs["prepare_configs.sh"]
        InferenceSamplers["catalyst-rl run-samplers"]
    end
    
    RunTraining --> Configs
    RunTraining --> MongoDB
    RunTraining --> TensorBoard
    RunTraining --> Trainer
    RunTraining --> Samplers
    
    RunInference --> InferenceConfigs
    RunInference --> InferenceSamplers
```

During training, the `run-training.sh` script starts MongoDB, TensorBoard, the trainer, and samplers in a tmux session. For inference, the `run-inference.sh` script starts only the samplers with a trained model specified in the configuration.

Sources: [README.md:255-261]()

## System Modifiability

The modular architecture of the system makes it easily modifiable:

1. **Environment**: You can create custom simulation scenes in CoppeliaSim or connect to a different simulator by implementing a new environment wrapper.
2. **Agent**: You can use different reinforcement learning algorithms or neural network architectures by changing the configuration files.
3. **Task**: You can modify the reward function and task setup in the environment wrapper to train the robot for different tasks.

This flexibility allows the system to be adapted for various robotic assembly tasks beyond peg-in-hole insertion.

Sources: [README.md:187-207]()

---


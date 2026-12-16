<!-- source: DeepWiki mcp.deepwiki.com · repo kscalelabs/ksim-gym · page 2 Training System · fetched 2026-12-07 -->

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [train.py](train.py)

</details>



The Training System is the core component of K-Sim Gym that enables learning effective policies for controlling humanoid robots. This page provides a technical overview of the training architecture, implementation details, and workflow. The system uses Reinforcement Learning (RL) with the Proximal Policy Optimization (PPO) algorithm to train controllers within a physics-based simulation environment.

For details on specific reward components, see [Reward System](#2.3); for observation space information, see [Observation System](#2.4); and for deployment of trained models, see [Model Conversion and Deployment](#3).

## System Architecture

The training system follows a standard actor-critic reinforcement learning architecture with several components that work together to enable efficient training:

```mermaid
graph TD
    subgraph "Training System Core"
        HW["HumanoidWalkingTask"] --> Config["HumanoidWalkingTaskConfig"]
        HW --> Model
        HW --> SimEnv["MuJoCo Simulation"]
        HW --> PPO["PPO Algorithm"]
        
        Model --> Actor
        Model --> Critic
        
        PPO --> Trajectory["Trajectory Collection"]
        PPO --> Optimization["Policy Optimization"]
        PPO --> Curriculum["Curriculum Learning"]
    end
    
    subgraph "Simulation Components"
        SimEnv --> Physics["PhysicsModel"]
        Physics --> Rewards["Reward Components"]
        Physics --> Observations["Observation Components"]
        Physics --> Terminations["Termination Conditions"]
        Physics --> Resets["Reset Components"]
        Physics --> Events["Physics Events"]
    end
    
    subgraph "Output"
        HW --> Checkpoints["Model Checkpoints"]
        Checkpoints --> Visualization["Visualization"]
        Checkpoints --> Conversion["ONNX Conversion"]
    end
```

Sources: [train.py:358-679](), [README.md:1-125]()

## Task and Configuration

The training system is centered around the `HumanoidWalkingTask` class that inherits from `ksim.PPOTask`. It manages the entire training process and is configured through `HumanoidWalkingTaskConfig`.

```mermaid
classDiagram
    class HumanoidWalkingTaskConfig {
        +hidden_size: int
        +depth: int
        +num_mixtures: int
        +var_scale: float
        +use_acc_gyro: bool
        +num_curriculum_levels: int
        +increase_threshold: float
        +decrease_threshold: float
        +min_level_steps: int
        +learning_rate: float
        +adam_weight_decay: float
    }
    
    class HumanoidWalkingTask {
        +get_optimizer()
        +get_mujoco_model()
        +get_mujoco_model_metadata()
        +get_actuators()
        +get_physics_randomizers()
        +get_events()
        +get_resets()
        +get_observations()
        +get_commands()
        +get_rewards()
        +get_terminations()
        +get_curriculum()
        +get_model()
        +run_actor()
        +run_critic()
        +get_ppo_variables()
        +get_initial_model_carry()
        +sample_action()
    }
    
    HumanoidWalkingTaskConfig <-- HumanoidWalkingTask : configures
```

Sources: [train.py:47-90](), [train.py:359-655]()

The `HumanoidWalkingTaskConfig` defines parameters for:
- Model architecture (hidden size, depth, mixture components)
- Curriculum learning (levels, thresholds)
- Optimization (learning rate, weight decay)

The `HumanoidWalkingTask` implements several key methods that define different aspects of the learning environment:

| Method | Purpose |
|--------|---------|
| `get_optimizer` | Creates Adam or AdamW optimizer based on configuration |
| `get_mujoco_model` | Loads the KBot MJCF model for simulation |
| `get_actuators` | Creates position-based actuators for the robot joints |
| `get_physics_randomizers` | Sets up physics randomizers for robust training |
| `get_observations` | Defines observation components visible to the agent |
| `get_rewards` | Defines reward components that shape learning |
| `get_terminations` | Defines conditions that end an episode |
| `get_curriculum` | Sets up the curriculum learning system |
| `get_model` | Creates the actor-critic model |

Sources: [train.py:360-500]()

## Actor-Critic Model Architecture

The model architecture uses a recurrent neural network (RNN) with GRU cells for both the actor and critic networks, enabling the robot to maintain internal state.

```mermaid
graph TD
    subgraph "Model"
        Model["Model"] --> Actor["Actor"]
        Model --> Critic["Critic"]
    end
    
    subgraph "Actor Network"
        Actor --> InputProjA["input_proj: Linear"]
        InputProjA --> RNNsA["rnns: GRUCells"]
        RNNsA --> OutputProjA["output_proj: Linear"]
        OutputProjA --> MoG["MixtureOfGaussians"]
    end
    
    subgraph "Critic Network"
        Critic --> InputProjC["input_proj: Linear"]
        InputProjC --> RNNsC["rnns: GRUCells"]
        RNNsC --> OutputProjC["output_proj: Linear"]
        OutputProjC --> Value["Value Estimate"]
    end
    
    Observations --> Actor
    Observations --> Critic
    Actor --> Actions
    Critic --> ValueEstimate
```

Sources: [train.py:174-356]()

### Actor Network

The actor network takes a subset of the observations and outputs a probabilistic action distribution:

1. **Input Projection**: Maps observations to a hidden dimension of size `hidden_size`
2. **GRU Layers**: Processes the input through `depth` GRU cells to maintain temporal information
3. **Output Projection**: Projects to parameters for a mixture of Gaussians (3 * num_outputs * num_mixtures values)
4. **Distribution**: Constructs a mixture of Gaussians distribution for stochastic action sampling

The output distribution is a mixture of Gaussians with:
- Means for each action dimension and mixture component
- Standard deviations that are passed through softplus and clipped
- Mixture weights as logits

Sources: [train.py:174-258]()

### Critic Network

The critic network has a similar structure but processes more observation features:

1. **Input Projection**: Maps expanded observations to hidden dimension
2. **GRU Layers**: Processes through `depth` GRU cells
3. **Output Projection**: Projects to a single value representing the state value estimate

Sources: [train.py:261-318]()

### Integration into Model

Both actor and critic are integrated into a single `Model` class for joint training. The actor has access to essential observations needed for control, while the critic receives a richer set of observations to better estimate state value.

Sources: [train.py:321-356]()

## Training Workflow

The training process follows the PPO algorithm with modifications for robustness and curriculum learning:

```mermaid
flowchart TD
    Start["Initialize Environment & Model"] --> ParallelSim["Run Parallel Simulations"]
    ParallelSim --> CollectTrajectories["Collect Trajectories"]
    CollectTrajectories --> ComputeAdvantages["Compute Advantages"]
    ComputeAdvantages --> OptimizePolicy["Optimize Policy with PPO"]
    OptimizePolicy --> UpdateCurriculum["Update Curriculum Level"]
    UpdateCurriculum --> SaveCheckpoint["Save Checkpoint"]
    SaveCheckpoint --> ParallelSim
    
    subgraph "Trajectory Collection"
        direction TB
        ObsStep["Get Observations"] --> RunActor["Run Actor Network"]
        RunActor --> SampleAction["Sample Action"]
        SampleAction --> StepEnvironment["Step Environment"]
        StepEnvironment --> ComputeReward["Compute Reward"]
        ComputeReward --> CheckTermination["Check Termination"]
        CheckTermination --> NextObsStep["Next Observation"]
    end
    
    subgraph "PPO Optimization"
        direction TB
        LossComputation["Compute PPO Loss"] --> ActorLoss["Actor Loss"]
        LossComputation --> CriticLoss["Critic Loss"]
        LossComputation --> EntropyLoss["Entropy Loss"]
        ActorLoss --> Gradient["Compute Gradients"]
        CriticLoss --> Gradient
        EntropyLoss --> Gradient
        Gradient --> ClipGradients["Clip Gradients"]
        ClipGradients --> UpdateModel["Update Model"]
    end
```

Sources: [train.py:573-655](), [train.py:358-487]()

Key aspects of the training process:

1. **Parallel Environment Simulation**: Runs multiple environments in parallel (default 2048) for efficient data collection
2. **PPO Algorithm**: Uses clipped surrogate objective with value function loss and entropy bonus
3. **Recurrent State Management**: Manages and resets RNN states during trajectory collection
4. **Curriculum Learning**: Adjusts task difficulty based on agent performance

Sources: [train.py:657-679]()

## Curriculum Learning

The curriculum learning system gradually increases task difficulty as the agent improves:

1. Uses `DistanceFromOriginCurriculum` to track agent progress
2. Increases difficulty when agent exceeds `increase_threshold` performance
3. Decreases difficulty when agent falls below `decrease_threshold` performance
4. Waits at least `min_level_steps` before changing levels

This helps the agent learn progressively more complex behaviors rather than trying to solve the full problem immediately.

Sources: [train.py:483-486](), [train.py:73-89]()

## Physics Simulation and Randomization

The training system leverages physics randomization to ensure policy robustness:

```mermaid
graph TD
    subgraph "Physics Simulation"
        MuJoCo["MuJoCo Physics Engine"] --> PhysicsModel["PhysicsModel"]
        PhysicsModel --> PhysicsState["PhysicsState"]
    end
    
    subgraph "Randomization Components"
        RandomizeFriction["StaticFrictionRandomizer"]
        RandomizeArmature["ArmatureRandomizer"] 
        RandomizeMass["AllBodiesMassMultiplicationRandomizer"]
        RandomizeDamping["JointDampingRandomizer"]
        RandomizeJointZeros["JointZeroPositionRandomizer"]
    end
    
    PhysicsModel --> RandomizeFriction
    PhysicsModel --> RandomizeArmature
    PhysicsModel --> RandomizeMass
    PhysicsModel --> RandomizeDamping
    PhysicsModel --> RandomizeJointZeros
    
    subgraph "Events System"
        PushEvent["PushEvent"]
    end
    
    PhysicsModel --> PushEvent
    
    RandomizeFriction --> RobustPolicy["Robust Policy"]
    RandomizeArmature --> RobustPolicy
    RandomizeMass --> RobustPolicy
    RandomizeDamping --> RobustPolicy
    RandomizeJointZeros --> RobustPolicy
    PushEvent --> RobustPolicy
```

Sources: [train.py:390-411]()

The randomizers include:
- Static friction randomization
- Armature randomization
- Mass randomization (±5%)
- Joint damping randomization
- Joint zero position randomization (±2 degrees)

Additionally, push events are included to train the robot to recover from external forces.

Sources: [train.py:390-411]()

## Command-Line Interface

The training system is accessed primarily through a command-line interface:

| Command | Purpose |
|---------|---------|
| `python -m train` | Start training with default parameters |
| `python -m train max_steps=100` | Train for exactly 100 steps |
| `python -m train run_mode=view load_from_ckpt_path=path/to/ckpt.bin` | View a trained checkpoint in an interactive viewer |

Sources: [README.md:53-69]()

## Integration with Other Components

The training system integrates with other components in the K-Sim Gym ecosystem:

```mermaid
flowchart LR
    TrainingSystem["Training System"] --> CheckpointStorage["Checkpoint Storage"]
    CheckpointStorage --> Conversion["Conversion System"]
    CheckpointStorage --> Visualization["TensorBoard Visualization"]
    Conversion --> Deployment["Deployment System"]
    
    subgraph "Monitoring"
        Visualization --> TrainingCurves["Training Curves"]
        Visualization --> Videos["Policy Videos"]
    end
    
    subgraph "Deployment Formats"
        Conversion --> ONNXModel["ONNX Model"]
        ONNXModel --> KInferModel["KInfer Model"]
    end
    
    subgraph "Deployment Targets"
        KInferModel --> Simulator["KInfer Simulator"]
        KInferModel --> RealRobot["Real Robot"]
    end
```

Sources: [README.md:60-81]()

## Practical Usage

The training system is designed to be accessible while still providing advanced customization options:

1. **Quick Start**: Run `python -m train` to start training with default parameters
2. **Monitoring**: Use TensorBoard to monitor training progress with `tensorboard --logdir humanoid_walking_task`
3. **Checkpointing**: Policies are automatically saved every 60 seconds (configurable)
4. **Visualization**: Visualize trained policies with the interactive viewer
5. **Conversion**: Convert trained checkpoints to deployable models with `python -m convert`

Sources: [README.md:48-79]()

---


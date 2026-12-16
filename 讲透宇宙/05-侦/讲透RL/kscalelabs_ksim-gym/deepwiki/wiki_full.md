# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



K-Sim Gym is a framework for training and deploying humanoid robot controllers using reinforcement learning. With just around 700 lines of Python code, this system provides a complete pipeline to develop walking policies for humanoid robots through simulation and then deploy these policies to either simulation environments or physical robots.

## Purpose and Scope

This document provides a high-level introduction to the K-Sim Gym system, its core components, and the end-to-end workflow from training to deployment. For detailed information about the training system, see [Training System](#2), and for deployment procedures, refer to [Model Conversion and Deployment](#3).

Sources: [README.md:1-17]()

## System Architecture

K-Sim Gym consists of several interconnected components that work together to facilitate the training and deployment process of humanoid robot controllers.

```mermaid
flowchart TD
    subgraph "K-Sim Gym System"
        Training["Training System"] --> ModelStorage["Model Checkpoints"]
        ModelStorage --> Conversion["Conversion System"]
        Conversion --> Deployment["Deployment System"]
        
        Training -->|Monitor| Visualization["TensorBoard Visualization"]
    end
    
    subgraph "Core Components"
        Training --> RL["HumanoidWalkingTask"]
        RL --> PPO["Proximal Policy Optimization"]
        RL --> SimEnv["MuJoCo Simulation"]
        
        Conversion --> ONNX["ONNX Export"]
        Conversion --> KInfer["K-Infer Format"]
        
        Deployment --> RealRobot["Real Robot"]
        Deployment --> KInferSim["kinfer-sim"]
    end
```

Sources: [README.md:48-69](), [README.md:71-81]()

## Training and Deployment Workflow

The typical workflow in K-Sim Gym follows these steps:

```mermaid
flowchart LR
    Start["Initialize Training
    python -m train"] --> Train["Train Policy"]
    Train -->|Iterate| Evaluate["Evaluate"]
    Evaluate -->|Feedback| Train
    Evaluate --> Checkpoint["Save Checkpoint
    ckpt.bin"]
    
    Checkpoint --> LoadCkpt["Load Checkpoint
    python -m convert"]
    LoadCkpt --> Extract["Extract init_fn/step_fn"]
    Extract --> Convert["Convert to ONNX"]
    Convert --> Pack["Pack into K-Infer"]
    Pack --> SaveModel["Save Model
    model.kinfer"]
    
    SaveModel --> Deploy["Deploy"]
    Deploy --> Simulator["K-Infer Simulator
    kinfer-sim model.kinfer kbot"]
    Deploy --> Robot["Real Robot
    Leaderboard Submission"]
```

Sources: [README.md:48-87]()

## Key Components

### HumanoidWalkingTask

The central class that orchestrates the training process. It defines the task environment, reward structure, and coordinates the simulation with the learning algorithm.

### Actor-Critic Model Architecture

The policy is implemented as an actor-critic architecture where:

```mermaid
graph TD
    subgraph "ActorCriticModel"
        Model["ActorCriticModel"] --> Actor["Actor Network"]
        Model --> Critic["Critic Network"]
        
        Actor --> A_Input["Input Projection"]
        A_Input --> A_RNN["GRU Cells"]
        A_RNN --> A_Output["Output Projection"]
        A_Output --> ActionDist["Mixture of Gaussians"]
        
        Critic --> C_Input["Input Projection"]
        C_Input --> C_RNN["GRU Cells"]
        C_RNN --> C_Output["Output Projection"]
        C_Output --> ValueEst["Value Estimate"]
    end
    
    Observations["Observation Space"] --> Model
    ActionDist --> Actions["Robot Joint Torques"]
```

Sources: [README.md:67-69]()

### Observation and Reward Systems

The model receives a comprehensive set of observations and is trained with a multi-component reward function:

| System | Components |
|--------|------------|
| **Observation Space** | Joint positions, Joint velocities, Accelerometer, Gyroscope, Projected gravity, Center of mass info, Base position/orientation |
| **Reward System** | Forward progress rewards, Upright orientation rewards, Stay alive bonuses, Movement penalties, Posture penalties |

For detailed explanations of these systems, see [Reward System](#2.3) and [Observation System](#2.4).

### Conversion System

The conversion process transforms trained model checkpoints into deployable K-Infer format:

```mermaid
flowchart LR
    CheckpointFile["Checkpoint (ckpt.bin)"] --> LoadCheckpoint["Load Checkpoint"]
    LoadCheckpoint --> ExtractFunctions["Extract init_fn & step_fn"]
    ExtractFunctions --> ConvertToONNX["Convert to ONNX"]
    ConvertToONNX --> PackageModel["Package as K-Infer Model"]
    PackageModel --> SaveModel["Save Model (model.kinfer)"]
```

Sources: [README.md:71-75]()

### Deployment Options

Trained and converted models can be deployed in two ways:

1. **K-Infer Simulator**: For visualization and testing in a simulated environment
   ```
   kinfer-sim assets/model.kinfer kbot --start-height 1.2 --save-video video.mp4
   ```

2. **Real Robot Deployment**: Submit to the K-Scale Leaderboard for deployment on physical robots

Sources: [README.md:77-87]()

## Getting Started

To get started with K-Sim Gym:

1. **Training a Policy**:
   ```
   python -m train
   ```

2. **Monitoring Training**:
   ```
   tensorboard --logdir humanoid_walking_task
   ```

3. **Viewing a Trained Policy**:
   ```
   python -m train run_mode=view load_from_ckpt_path=humanoid_walking_task/run_<number>/checkpoints/ckpt.bin
   ```

4. **Converting to K-Infer Format**:
   ```
   python -m convert /path/to/ckpt.bin /path/to/model.kinfer
   ```

5. **Visualizing with K-Infer Simulator**:
   ```
   kinfer-sim assets/model.kinfer kbot --start-height 1.2 --save-video video.mp4
   ```

For more detailed instructions, see [Training a Policy](#4.1), [Monitoring and Visualization](#4.2), and [Converting and Deploying Models](#4.3).

Sources: [README.md:48-87]()

## Learning Approach

K-Sim Gym uses a curriculum learning approach to gradually increase the difficulty of the training task:

```mermaid
flowchart TD
    Start["Initialize with Easy Task"] --> Train["Train Policy"]
    Train --> Evaluate["Evaluate Performance"]
    Evaluate --> Decision{"Performance > Threshold?"}
    Decision -->|Yes| Increase["Increase Difficulty"]
    Decision -->|No| Continue["Continue at Current Level"]
    Increase --> Train
    Continue --> Train
```

For more about curriculum learning, see [Curriculum Learning](#2.5).

Sources: [README.md:94-117]()

## System Requirements

K-Sim Gym requires:
- Python 3.11 or later
- JAX with GPU support (recommended)
- Supporting libraries (MuJoCo, etc.)

On an RTX 4090 GPU, a basic walking policy can be trained in approximately 30 minutes (around 80 training steps).

Sources: [README.md:39-45](), [README.md:48-50]()

---

# Page: Training System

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

# Page: HumanoidWalkingTask

# HumanoidWalkingTask

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)
- [train.ipynb](train.ipynb)
- [train.py](train.py)

</details>



## Purpose and Overview

The `HumanoidWalkingTask` class is the central orchestrator for training humanoid walking policies in the K-Sim Gym framework. It defines and manages all aspects of the reinforcement learning environment including observations, rewards, termination conditions, and the curriculum learning strategy. This class extends `ksim.PPOTask` and implements the necessary methods to create a complete training system for humanoid locomotion.

For specific details about the underlying actor-critic neural network architecture, see [Actor-Critic Architecture](#2.2). For a comprehensive explanation of the reward components, see [Reward System](#2.3).

Sources: [train.py:359-655]()

## Configuration

The `HumanoidWalkingTask` uses a configuration class `HumanoidWalkingTaskConfig` that extends `ksim.PPOConfig` to provide task-specific parameters. These parameters control model architecture, curriculum learning, and optimization settings.

```mermaid
classDiagram
    class HumanoidWalkingTaskConfig {
        <<dataclass>>
        hidden_size: int = 128
        depth: int = 5
        num_mixtures: int = 5
        var_scale: float = 0.5
        use_acc_gyro: bool = True
        num_curriculum_levels: int = 100
        increase_threshold: float = 5.0
        decrease_threshold: float = 1.0
        min_level_steps: int = 1
        learning_rate: float = 3e-4
        adam_weight_decay: float = 1e-5
    }
    
    HumanoidWalkingTaskConfig --|> PPOConfig: extends
```

Key configuration parameters include:

| Parameter Category | Parameters | Description |
|-------------------|------------|-------------|
| Model Architecture | `hidden_size`, `depth`, `num_mixtures`, `var_scale`, `use_acc_gyro` | Control the size and structure of the actor-critic networks |
| Curriculum Learning | `num_curriculum_levels`, `increase_threshold`, `decrease_threshold`, `min_level_steps` | Define how the training difficulty is adjusted over time |
| Optimization | `learning_rate`, `adam_weight_decay` | Control the optimization process during training |

Sources: [train.py:47-99]()

## System Architecture

The `HumanoidWalkingTask` class forms the bridge between the high-level training framework and the specific components needed for humanoid walking.

```mermaid
flowchart TB
    subgraph "HumanoidWalkingTask"
        direction TB
        TaskConfig["HumanoidWalkingTaskConfig"]
        ModelCreation["get_model()"]
        EnvConfig["Environment Configuration
        - get_observations()
        - get_rewards()
        - get_terminations()
        - get_curriculum()"]
        ActionSampling["sample_action()"]
        ModelExecution["run_actor() / run_critic()"]
    end
    
    subgraph "External Components"
        PPOAlgo["ksim.PPO Algorithm"]
        MuJoCo["MuJoCo Physics Engine"]
        ActorCritic["Model (Actor-Critic)"]
        Rewards["Reward Components"]
        Observations["Observation Components"]
    end
    
    TaskConfig --> ModelCreation
    ModelCreation --> ActorCritic
    TaskConfig --> EnvConfig
    EnvConfig --> Rewards
    EnvConfig --> Observations
    EnvConfig --> MuJoCo
    
    PPOAlgo --> ActionSampling
    ActionSampling --> ModelExecution
    ModelExecution --> ActorCritic
    
    class TaskConfig,ModelCreation,EnvConfig,ActionSampling,ModelExecution primary
    class PPOAlgo,MuJoCo,ActorCritic,Rewards,Observations secondary
```

The task implements several key methods that define the training process:

1. **Environment Setup**:
   - `get_mujoco_model()` - Loads the robot model
   - `get_actuators()` - Configures the robot actuators
   - `get_physics_randomizers()` - Sets up domain randomization

2. **Training Components**:
   - `get_observations()` - Defines the observation space
   - `get_rewards()` - Configures the reward system
   - `get_terminations()` - Sets termination conditions
   - `get_curriculum()` - Defines the curriculum learning strategy

3. **Model Functions**:
   - `get_model()` - Creates the actor-critic model
   - `run_actor()` - Processes observations and returns actions
   - `run_critic()` - Estimates value functions
   - `sample_action()` - Samples actions from the policy distribution

Sources: [train.py:359-655]()

## Observations and Inputs

The `HumanoidWalkingTask` uses a rich set of observations to provide the policy with comprehensive information about the robot's state:

```mermaid
flowchart LR
    subgraph "Actor Observations"
        Time["Timestep (sine/cosine)"]
        JointPos["Joint Positions"]
        JointVel["Joint Velocities"]
        ProjGrav["Projected Gravity"]
        IMUAcc["IMU Accelerometer"]
        IMUGyro["IMU Gyroscope"]
    end
    
    subgraph "Critic Observations"
        CriticTime["Timestep (sine/cosine)"]
        CriticJointPos["Joint Positions"]
        CriticJointVel["Joint Velocities"]
        COMInertia["Center of Mass Inertia"]
        COMVel["Center of Mass Velocity"]
        CriticIMUAcc["IMU Accelerometer"]
        CriticIMUGyro["IMU Gyroscope"]
        CriticProjGrav["Projected Gravity"]
        ActForce["Actuator Forces"]
        BasePos["Base Position"]
        BaseOrient["Base Orientation"]
    end
    
    Actor["Actor Network"] --> ActorOut["Action Distribution"]
    Critic["Critic Network"] --> CriticOut["Value Estimate"]
    
    Time --> Actor
    JointPos --> Actor
    JointVel --> Actor
    ProjGrav --> Actor
    IMUAcc --> Actor
    IMUGyro --> Actor
    
    CriticTime --> Critic
    CriticJointPos --> Critic
    CriticJointVel --> Critic
    COMInertia --> Critic
    COMVel --> Critic
    CriticIMUAcc --> Critic
    CriticIMUGyro --> Critic
    CriticProjGrav --> Critic
    ActForce --> Critic
    BasePos --> Critic
    BaseOrient --> Critic
```

The observation system includes:

1. **Basic joint information**:
   - Joint positions and velocities for all robot joints
   
2. **IMU data**:
   - Accelerometer and gyroscope readings
   - Projected gravity vector

3. **Robot state**:
   - Center of mass information
   - Base position and orientation
   - Linear and angular velocities and accelerations

These observations are processed differently for the actor and critic networks, with the actor receiving a more focused subset of observations.

Sources: [train.py:419-450](), [train.py:502-532](), [train.py:534-571]()

## Reward System

The `HumanoidWalkingTask` implements a comprehensive reward system to guide the learning process:

```mermaid
flowchart TD
    subgraph "Reward Components"
        direction TB
        
        subgraph "Positive Rewards"
            Forward["NaiveForwardReward
            Scale: 3.0"]
            ForwardOrient["NaiveForwardOrientationReward
            Scale: 1.0"]
            StayAlive["StayAliveReward
            Scale: 1.0"]
            Upright["UprightReward
            Scale: 0.5"]
        end
        
        subgraph "Movement Penalties"
            AngVel["AngularVelocityPenalty
            Scale: -0.1"]
            LinVel["LinearVelocityPenalty
            Scale: -0.1"]
        end
        
        subgraph "Normalization Penalties"
            AvoidLimits["AvoidLimitsPenalty
            Scale: -0.01"]
            JointAcc["JointAccelerationPenalty
            Scale: -0.01"]
            JointJerk["JointJerkPenalty
            Scale: -0.01"]
            LinkAcc["LinkAccelerationPenalty
            Scale: -0.01"]
            LinkJerk["LinkJerkPenalty
            Scale: -0.01"]
            ActionAcc["ActionAccelerationPenalty
            Scale: -0.01"]
        end
        
        subgraph "Posture Penalties"
            BentArm["BentArmPenalty
            Scale: -0.1"]
            StraightLeg["StraightLegPenalty
            Scale: -0.1"]
        end
    end
    
    TotalReward["Total Reward"]
    
    Forward --> TotalReward
    ForwardOrient --> TotalReward
    StayAlive --> TotalReward
    Upright --> TotalReward
    
    AngVel --> TotalReward
    LinVel --> TotalReward
    
    AvoidLimits --> TotalReward
    JointAcc --> TotalReward
    JointJerk --> TotalReward
    LinkAcc --> TotalReward
    LinkJerk --> TotalReward
    ActionAcc --> TotalReward
    
    BentArm --> TotalReward
    StraightLeg --> TotalReward
```

The reward system includes:

1. **Primary objectives**:
   - Forward progress (move in the forward direction)
   - Maintaining upright orientation
   - Staying alive (not falling)

2. **Movement penalties**:
   - Penalties for excessive angular velocity
   - Penalties for vertical movement

3. **Smoothness penalties**:
   - Joint acceleration and jerk penalties
   - Link acceleration and jerk penalties
   - Action acceleration penalties

4. **Posture penalties**:
   - `BentArmPenalty` - Encourages a specific arm posture
   - `StraightLegPenalty` - Encourages proper leg positioning

Several of these penalties are scaled by the curriculum level, gradually introducing more constraints as training progresses.

Sources: [train.py:102-171](), [train.py:455-475]()

## Model Architecture

The `HumanoidWalkingTask` uses an actor-critic model architecture with recurrent neural networks:

```mermaid
flowchart TD
    subgraph "Model Architecture"
        Model["Model"]
        Actor["Actor"]
        Critic["Critic"]
    end
    
    subgraph "Actor Components"
        ActorInput["input_proj: Linear"]
        ActorRNN["rnns: GRUCell[]"]
        ActorOutput["output_proj: Linear"]
        ActorDist["MixtureOfGaussians Distribution"]
    end
    
    subgraph "Critic Components"
        CriticInput["input_proj: Linear"]
        CriticRNN["rnns: GRUCell[]"]
        CriticOutput["output_proj: Linear"]
        ValueEstimate["Value Estimate"]
    end
    
    Model --> Actor
    Model --> Critic
    
    Actor --> ActorInput
    ActorInput --> ActorRNN
    ActorRNN --> ActorOutput
    ActorOutput --> ActorDist
    
    Critic --> CriticInput
    CriticInput --> CriticRNN
    CriticRNN --> CriticOutput
    CriticOutput --> ValueEstimate
```

Key characteristics of the model:

1. **Actor Network**:
   - Uses a Mixture of Gaussians policy for continuous action spaces
   - Multiple GRU cells for recurrent processing
   - Outputs mean, standard deviation, and mixture weights

2. **Critic Network**:
   - Shares a similar structure to the actor
   - Processes a larger set of observations
   - Outputs a scalar value estimate

3. **Recurrent Architecture**:
   - Both networks maintain an internal state across timesteps
   - Helps model temporal dependencies in the walking task

Sources: [train.py:174-357](), [train.py:488-500]()

## Curriculum Learning

The `HumanoidWalkingTask` implements a distance-based curriculum that gradually increases the difficulty of the task:

```mermaid
flowchart LR
    subgraph "Curriculum Learning System"
        Curriculum["DistanceFromOriginCurriculum"]
        Threshold["Thresholds:
        - increase_threshold: 5.0
        - decrease_threshold: 1.0"]
        Levels["num_curriculum_levels: 100"]
    end
    
    subgraph "Curriculum Effects"
        PenaltyScaling["Scale penalties based on level"]
        TaskDifficulty["Gradually increase task difficulty"]
    end
    
    Agent["Learning Agent"] --> Performance["Performance Evaluation"]
    Performance --> AdjustLevel["Adjust Curriculum Level"]
    
    Curriculum --> AdjustLevel
    Threshold --> AdjustLevel
    
    AdjustLevel --> PenaltyScaling
    AdjustLevel --> TaskDifficulty
    TaskDifficulty --> Agent
```

The curriculum learning system:

1. **Measures performance** based on how far the robot can walk without falling
2. **Adjusts the difficulty level** based on thresholds:
   - Increases level when performance exceeds `increase_threshold`
   - Decreases level when performance falls below `decrease_threshold`
3. **Scales penalties** based on the current curriculum level
4. Gradually makes the task **more challenging** as the agent improves

Sources: [train.py:74-89](), [train.py:483-486]()

## Termination Conditions

The `HumanoidWalkingTask` defines specific conditions that end an episode:

```mermaid
flowchart LR
    subgraph "Termination Conditions"
        BadZ["BadZTermination
        - unhealthy_z_lower: 0.6
        - unhealthy_z_upper: 1.2"]
        
        FarOrigin["FarFromOriginTermination
        - max_dist: 10.0"]
    end
    
    BadZ --> Terminate["End Episode"]
    FarOrigin --> Terminate
```

The termination conditions include:

1. **BadZTermination**:
   - Ends the episode if the robot's height (z position) falls outside the acceptable range
   - Triggered when the robot falls or jumps too high

2. **FarFromOriginTermination**:
   - Ends the episode if the robot moves too far from the origin
   - Prevents the robot from straying too far in training

Sources: [train.py:477-481]()

## Usage Example

To use the `HumanoidWalkingTask`, you typically create a configuration and launch the training process:

```python
HumanoidWalkingTask.launch(
    HumanoidWalkingTaskConfig(
        # Training parameters
        num_envs=2048,
        batch_size=256,
        num_passes=4,
        rollout_length_seconds=8.0,
        
        # Model parameters
        hidden_size=128,
        depth=5,
        num_mixtures=5,
        
        # Curriculum parameters
        num_curriculum_levels=100,
        increase_threshold=5.0,
        decrease_threshold=1.0,
    )
)
```

This launches the training process with the specified configuration. The task handles all aspects of the training process, including:

1. Creating and initializing the environment
2. Setting up the actor-critic model
3. Running the PPO training loop
4. Managing the curriculum learning
5. Saving checkpoints and logging metrics

Sources: [train.py:657-679](), [train.ipynb:879-902]()

---

# Page: Actor-Critic Architecture

# Actor-Critic Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)
- [train.ipynb](train.ipynb)
- [train.py](train.py)

</details>



This page provides a detailed explanation of the Actor-Critic architecture used in K-Sim Gym for training humanoid robot controllers. The Actor-Critic approach is a core component of the training system that enables effective learning of complex locomotion policies. For information about the reward system that shapes the learning process, see [Reward System](#2.3), and for details on the observation space, see [Observation System](#2.4).

## Overview

The Actor-Critic architecture in K-Sim Gym implements a recurrent neural network-based policy and value function approximator for reinforcement learning. The architecture consists of two primary components:

1. **Actor**: Produces a probability distribution over actions given observations
2. **Critic**: Estimates the expected value (return) of states given observations

These two networks work together within the Proximal Policy Optimization (PPO) algorithm to learn optimal control policies for humanoid robots.

```mermaid
flowchart TB
    subgraph "Actor-Critic Model"
        direction TB
        Model["Model Class"] --> Actor["Actor Network"]
        Model --> Critic["Critic Network"]
        
        Actor --> ActionDist["Mixture of Gaussians\nPolicy Distribution"]
        Critic --> ValueEst["Value Estimate"]
    end
    
    Observations --> Model
    ActionDist --> Actions
    ValueEst --> PPOTraining["PPO Training Loop"]
```

Sources: [train.py:174-356]()

## Actor Component

The Actor component is responsible for mapping observations to a probability distribution over actions. It learns a policy that determines which actions to take in different states.

### Architecture and Data Flow

```mermaid
flowchart LR
    subgraph "Actor Network"
        direction TB
        Inputs["Observations\n(joint positions, velocities, etc.)"] --> InputProj["input_proj\nLinear Projection"]
        InputProj --> RNN["rnns\nGRU Cells"]
        RNN --> OutputProj["output_proj\nLinear Projection"]
        OutputProj --> ParamGen["Parameter Generation"]

        ParamGen --> Means["mean_nm"]
        ParamGen --> Stdevs["std_nm"]
        ParamGen --> Logits["logits_nm"]

        Means & Stdevs & Logits --> MoG["MixtureOfGaussians\nDistribution"]
    end
    
    MoG --> Sample["Sample action\nor compute mode"]
    MoG --> LogProb["Compute log probability\nfor PPO updates"]
```

Sources: [train.py:174-235]()

The Actor is implemented in the `Actor` class which consists of:

1. **Input Projection Layer**: Transforms observation vectors to the hidden representation size
2. **Recurrent GRU Cells**: Provide temporal memory across timesteps
3. **Output Projection Layer**: Maps hidden state to parameters for a mixture of Gaussians distribution
4. **Mixture of Gaussians Distribution**: Models a multimodal action distribution

### Implementation Details

The Actor network outputs parameters for a mixture of Gaussians distribution, which provides a rich representation of the action space and allows for multimodal behavior.

Key components of the Actor implementation:

- **Hidden State**: The GRU cells maintain a hidden state across timesteps, allowing the policy to use temporal information
- **Action Distribution**: The `MixtureOfGaussians` distribution models the policy with multiple modes
- **Variance Control**: The network includes parameters like `min_std`, `max_std`, and `var_scale` to control exploration

The Actor's forward pass processes observations and produces a distribution over possible actions:

```python
def forward(self, obs_n: Array, carry: Array) -> tuple[distrax.Distribution, Array]:
    # Process through input projection and RNN layers
    # Generate parameters for mixture of Gaussians
    # Return distribution and updated hidden state
```

Sources: [train.py:236-258]()

## Critic Component

The Critic component estimates the value function, which represents the expected future reward from each state following the current policy.

### Architecture and Data Flow

```mermaid
flowchart LR
    subgraph "Critic Network"
        direction TB
        Inputs["Observations\n(extensive state information)"] --> InputProj["input_proj\nLinear Projection"]
        InputProj --> RNN["rnns\nGRU Cells"]
        RNN --> OutputProj["output_proj\nLinear Projection"]
        OutputProj --> ValueOut["Value Estimate\n(scalar)"]
    end
    
    ValueOut --> Advantage["Compute advantage\nfor PPO updates"]
```

Sources: [train.py:261-318]()

The Critic is implemented in the `Critic` class which has a structure similar to the Actor:

1. **Input Projection Layer**: Transforms observation vectors to the hidden representation size
2. **Recurrent GRU Cells**: Provide temporal memory across timesteps
3. **Output Projection Layer**: Maps hidden state to scalar value estimates

### Implementation Details

The Critic receives a more comprehensive set of observations than the Actor, as it needs to accurately evaluate the current state. While the Actor focuses on information needed to determine actions, the Critic uses additional state information to provide accurate value estimates.

The Critic's forward pass processes observations and produces a scalar value estimate:

```python
def forward(self, obs_n: Array, carry: Array) -> tuple[Array, Array]:
    # Process through input projection and RNN layers
    # Generate scalar value estimate
    # Return value estimate and updated hidden state
```

Sources: [train.py:310-318]()

## Model Integration

The Actor and Critic networks are integrated into a single `Model` class that encapsulates both components. This unified model is used throughout the training process.

```mermaid
classDiagram
    class Model {
        +actor: Actor
        +critic: Critic
        +__init__(key, num_actor_inputs, num_actor_outputs, num_critic_inputs, min_std, max_std, var_scale, hidden_size, num_mixtures, depth)
    }
    
    class Actor {
        +input_proj: Linear
        +rnns: GRUCell[]
        +output_proj: Linear
        +forward(obs_n, carry): (Distribution, Array)
    }
    
    class Critic {
        +input_proj: Linear
        +rnns: GRUCell[]
        +output_proj: Linear
        +forward(obs_n, carry): (Array, Array)
    }
    
    Model --> Actor: contains
    Model --> Critic: contains
```

Sources: [train.py:321-356]()

## Training and Inference Data Flow

The training and inference processes involve several methods from the `HumanoidWalkingTask` class that coordinate the use of the Actor and Critic components.

### Training Flow

```mermaid
flowchart TD
    subgraph "Training Loop"
        direction TB
        Rollout["Collect trajectories\nwith current policy"]
        Process["Process trajectories\ncompute advantages"]
        Update["Update Actor and Critic\nvia PPO objective"]
    end
    
    subgraph "Policy Evaluation"
        direction TB
        RunActor["run_actor\nGet policy distribution"]
        RunCritic["run_critic\nGet value estimates"]
        ComputeLogProb["Compute log probability\nof actions taken"]
    end
    
    Rollout --> RunActor
    RunActor --> ComputeLogProb
    Rollout --> RunCritic
    RunCritic & ComputeLogProb --> Process
    Process --> Update
    Update --> Rollout
```

Sources: [train.py:656-628](), [train.py:646-654]()

### Observation Processing

Both the Actor and Critic networks process observations differently:

1. **Actor Observations**: 
   - Timestep (sine and cosine)
   - Joint positions
   - Joint velocities
   - Projected gravity
   - IMU acceleration and gyroscope (optional)

2. **Critic Observations**:
   - All Actor observations
   - Center of mass inertia
   - Center of mass velocity
   - Actuator forces
   - Base position and orientation
   - Additional sensor data

Sources: [train.py:502-532](), [train.py:534-571]()

## Key Parameters and Configuration

The Actor-Critic architecture is configured through several parameters defined in the `HumanoidWalkingTaskConfig` class:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `hidden_size` | 128 | Hidden dimension size for both Actor and Critic networks |
| `depth` | 5 | Number of stacked GRU cells in both networks |
| `num_mixtures` | 5 | Number of Gaussian components in the mixture distribution |
| `var_scale` | 0.5 | Scaling factor for the variance of the action distribution |
| `use_acc_gyro` | True | Whether to include accelerometer and gyroscope data in Actor observations |

Additional parameters related to the action distribution:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `min_std` | 0.001 | Minimum standard deviation for action distribution |
| `max_std` | 1.0 | Maximum standard deviation for action distribution |

Sources: [train.py:47-99](), [train.py:488-499]()

## Model Initialization and Hidden State Management

The Actor-Critic model maintains a hidden state (carry) across timesteps which is initialized to zeros at the beginning of each episode:

```mermaid
flowchart LR
    subgraph "Hidden State Management"
        Init["get_initial_model_carry\nZeros initialization"] --> Carry["(actor_carry, critic_carry)"]
        Carry --> RunActor["run_actor"]
        Carry --> RunCritic["run_critic"]
        RunActor --> NextActorCarry["next_actor_carry"]
        RunCritic --> NextCriticCarry["next_critic_carry"]
        NextActorCarry & NextCriticCarry --> ResetCheck{"Is episode done?"}
        ResetCheck -->|"Yes"| Init
        ResetCheck -->|"No"| NextCarry["(next_actor_carry, next_critic_carry)"]
        NextCarry --> Carry
    end
```

Sources: [train.py:629-633](), [train.py:572-611]()

The model carry consists of:
- Actor carry: Shape `(depth, hidden_size)`
- Critic carry: Shape `(depth, hidden_size)`

Each carry is reset to zeros at the end of an episode, ensuring that temporal information doesn't leak between episodes.

## Action Sampling and Inference

During inference or rollout collection, actions are sampled from the Actor's distribution using the `sample_action` method:

```mermaid
flowchart TB
    subgraph "Action Sampling"
        Obs["Observations"] --> RunActor["run_actor"]
        RunActor --> ActionDist["action_dist_j\nMixture of Gaussians"]
        ActionDist --> Mode{"argmax?"}
        Mode -->|"Yes"| GetMode["action_dist_j.mode()"]
        Mode -->|"No"| Sample["action_dist_j.sample(seed=rng)"]
        GetMode & Sample --> Action["Return action"]
    end
```

Sources: [train.py:634-654]()

The `argmax` parameter determines whether to sample stochastically from the distribution (used during training) or deterministically take the mode of the distribution (often used during evaluation).

---

# Page: Reward System

# Reward System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)
- [train.ipynb](train.ipynb)
- [train.py](train.py)

</details>



The Reward System in K-Sim Gym provides the reinforcement learning signal that shapes the humanoid robot's behavior during training. It consists of carefully balanced positive rewards and negative penalties that guide the policy towards learning stable, energy-efficient walking gaits. This page explains the components of the reward function, how they interact, and their implementation details.

For information about the Actor-Critic model that uses these rewards, see [Actor-Critic Architecture](#2.2). For details on the curriculum learning approach that affects reward scaling, see [Curriculum Learning](#2.5).

## Reward Components Overview

The reward function in K-Sim Gym is structured as a weighted sum of multiple reward components, each targeting a specific aspect of the desired behavior.

```mermaid
flowchart TD
    subgraph "Reward System"
        direction LR
        RewardSys["Total Reward"] 
        
        subgraph "Standard Rewards"
            FR["Forward Progress"]
            FOR["Forward Orientation"]
            SAR["Stay Alive"]
            UR["Upright Orientation"]
        end
        
        subgraph "Movement Penalties"
            AVP["Angular Velocity Penalty"]
            LVP["Linear Velocity Penalty"]
        end
        
        subgraph "Normalization Penalties"
            ALP["Avoid Limits Penalty"]
            JAP["Joint Acceleration Penalty"]
            JJP["Joint Jerk Penalty"]
            LAP["Link Acceleration Penalty"]
            LJP["Link Jerk Penalty"]
            AAP["Action Acceleration Penalty"]
        end
        
        subgraph "Custom Posture Penalties"
            BAP["Bent Arm Penalty"]
            SLP["Straight Leg Penalty"]
        end
        
        FR --> |+3.0| RewardSys
        FOR --> |+1.0| RewardSys
        SAR --> |+1.0| RewardSys
        UR --> |+0.5| RewardSys
        
        AVP --> |-0.1| RewardSys
        LVP --> |-0.1| RewardSys
        
        ALP --> |-0.01| RewardSys
        JAP --> |-0.01| RewardSys
        JJP --> |-0.01| RewardSys
        LAP --> |-0.01| RewardSys
        LJP --> |-0.01| RewardSys
        AAP --> |-0.01| RewardSys
        
        BAP --> |-0.1| RewardSys
        SLP --> |-0.1| RewardSys
    end
```

Sources: [train.py:456-475]()

### Standard Rewards

These rewards encourage essential behaviors for successful walking:

1. **Forward Progress** (`NaiveForwardReward`): Rewards the robot for moving forward along the x-axis. This is the primary goal of training and carries the highest weight (3.0).

2. **Forward Orientation** (`NaiveForwardOrientationReward`): Rewards the robot for maintaining its body oriented in the forward direction.

3. **Stay Alive** (`StayAliveReward`): Provides a constant positive reward for each timestep the robot remains in a non-terminal state.

4. **Upright Orientation** (`UprightReward`): Rewards the robot for maintaining an upright posture, preventing falling.

Sources: [train.py:458-461]()

### Movement Penalties

These penalties discourage undesired movements that could lead to instability:

1. **Angular Velocity Penalty** (`AngularVelocityPenalty`): Penalizes excessive angular velocity around the x and y axes, discouraging rapid rotations.

2. **Linear Velocity Penalty** (`LinearVelocityPenalty`): Penalizes excessive vertical movement (z-axis), encouraging the robot to maintain a consistent height.

Sources: [train.py:463-464]()

### Normalization Penalties

These penalties promote smooth, stable, and energy-efficient movements:

1. **Avoid Limits Penalty** (`AvoidLimitsPenalty`): Discourages the robot from operating near joint limits.

2. **Joint Acceleration Penalty** (`JointAccelerationPenalty`): Penalizes high joint accelerations.

3. **Joint Jerk Penalty** (`JointJerkPenalty`): Penalizes rapid changes in joint acceleration.

4. **Link Acceleration Penalty** (`LinkAccelerationPenalty`): Penalizes high link accelerations.

5. **Link Jerk Penalty** (`LinkJerkPenalty`): Penalizes rapid changes in link acceleration.

6. **Action Acceleration Penalty** (`ActionAccelerationPenalty`): Penalizes rapid changes in actions.

Sources: [train.py:466-472]()

### Custom Posture Penalties

These penalties discourage specific undesired postures:

1. **Bent Arm Penalty** (`BentArmPenalty`): Penalizes deviations from a specified arm posture, encouraging the robot to maintain a bent arm position.

2. **Straight Leg Penalty** (`StraightLegPenalty`): Penalizes excessive hip roll and yaw, encouraging the robot to keep its legs relatively straight.

Sources: [train.py:473-474]()

## Custom Penalty Implementation

The `BentArmPenalty` and `StraightLegPenalty` are implemented as custom extensions of the `JointPositionPenalty` class, which provides a general framework for penalizing deviations from target joint positions.

```mermaid
classDiagram
    class JointPositionPenalty {
        +create_from_names(names, physics_model, scale, scale_by_curriculum)
    }
    
    class BentArmPenalty {
        +create_penalty(physics_model, scale, scale_by_curriculum)
    }
    
    class StraightLegPenalty {
        +create_penalty(physics_model, scale, scale_by_curriculum)
    }
    
    JointPositionPenalty <|-- BentArmPenalty
    JointPositionPenalty <|-- StraightLegPenalty
    
    note for BentArmPenalty "Targets 10 shoulder, elbow, and wrist joints"
    note for StraightLegPenalty "Targets 4 hip roll and yaw joints"
```

Sources: [train.py:102-171]()

### Target Joint Positions

The penalties use reference values defined in the `ZEROS` constant:

```
ZEROS: list[tuple[str, float]] = [
    ("dof_right_shoulder_pitch_03", 0.0),
    ("dof_right_shoulder_roll_03", math.radians(-10.0)),
    ...
    ("dof_left_ankle_02", math.radians(-30.0)),
]
```

These values define the "zero" or default position for each joint that the custom penalties try to maintain.

Sources: [train.py:23-44]()

## Curriculum-Based Scaling

Several penalties include the parameter `scale_by_curriculum=True`, which means their effect is modulated by the curriculum level. As the robot improves its performance and advances through curriculum levels, these penalties become more influential.

The affected penalties include:
- Joint Acceleration Penalty
- Joint Jerk Penalty
- Link Acceleration Penalty
- Link Jerk Penalty
- Action Acceleration Penalty

This approach allows the robot to focus on basic locomotion at early stages and gradually refine its movement quality as training progresses.

Sources: [train.py:467-472]()

## Reward Calculation and Integration

The reward components are integrated into the learning process through the Proximal Policy Optimization (PPO) algorithm. The reward function affects the value function learned by the critic network, which in turn guides the policy updates.

```mermaid
flowchart TD
    subgraph "Reward Processing in Training Loop"
        direction TB
        
        simstep["Simulation Step"]
        rewards["Calculate Rewards"]
        value["Update Value Function"]
        policy["Update Policy"]
        
        simstep --> observations["Get Observations"]
        observations --> actor["Actor Network"]
        actor --> action["Sample Action"]
        action --> simstep
        
        simstep --> rewards
        rewards --> rewardsum["Sum Weighted Rewards"]
        rewardsum --> total["Total Reward Signal"]
        
        total --> advantage["Calculate Advantages"]
        observations --> critic["Critic Network"]
        critic --> value
        value --> advantage
        
        advantage --> policy
    end
```

Sources: [train.py:574-633]()

## Relationship with Termination Conditions

The reward system works in conjunction with termination conditions to shape learning. There are two primary termination conditions:

1. **Bad Z Termination** (`BadZTermination`): Terminates the episode when the robot's height is outside the acceptable range of 0.6 to 1.2 meters.

2. **Far From Origin Termination** (`FarFromOriginTermination`): Terminates the episode when the robot is more than 10 meters from the origin.

The `StayAliveReward` component provides a positive reward for avoiding these termination conditions, creating an incentive to maintain stability.

Sources: [train.py:478-481]()

## Integration with Curriculum Learning

The reward system is tightly integrated with the curriculum learning approach. The `DistanceFromOriginCurriculum` adjusts the difficulty based on how far the robot can walk from the origin without falling.

```mermaid
flowchart LR
    subgraph "Curriculum and Reward Interaction"
        direction TB
        
        performance["Agent Performance"]
        curriculum["Distance Curriculum"]
        rewards["Reward Components"]
        
        performance --> |"Distance > threshold"| curriculum
        curriculum --> |"Increase Level"| difficulty["Difficulty Level"]
        difficulty --> |"Scale"| penalties["Curriculum-scaled Penalties"]
        penalties --> rewards
        rewards --> |"Shapes"| performance
    end
```

Sources: [train.py:483-486]()

## Implementation in the K-Sim Gym Framework

In the K-Sim Gym codebase, reward components are defined and configured in the `get_rewards` method of the `HumanoidWalkingTask` class:

```python
def get_rewards(self, physics_model: ksim.PhysicsModel) -> list[ksim.Reward]:
    return [
        # Standard rewards.
        ksim.NaiveForwardReward(clip_max=1.25, in_robot_frame=False, scale=3.0),
        ksim.NaiveForwardOrientationReward(scale=1.0),
        ksim.StayAliveReward(scale=1.0),
        ksim.UprightReward(scale=0.5),
        # Avoid movement penalties.
        ksim.AngularVelocityPenalty(index=("x", "y"), scale=-0.1),
        ksim.LinearVelocityPenalty(index=("z"), scale=-0.1),
        # Normalization penalties.
        ksim.AvoidLimitsPenalty.create(physics_model, scale=-0.01),
        ksim.JointAccelerationPenalty(scale=-0.01, scale_by_curriculum=True),
        ksim.JointJerkPenalty(scale=-0.01, scale_by_curriculum=True),
        ksim.LinkAccelerationPenalty(scale=-0.01, scale_by_curriculum=True),
        ksim.LinkJerkPenalty(scale=-0.01, scale_by_curriculum=True),
        ksim.ActionAccelerationPenalty(scale=-0.01, scale_by_curriculum=True),
        # Bespoke rewards.
        BentArmPenalty.create_penalty(physics_model, scale=-0.1),
        StraightLegPenalty.create_penalty(physics_model, scale=-0.1),
    ]
```

This modular approach allows for easy modification of the reward function by adding, removing, or adjusting the weight of individual components.

Sources: [train.py:456-475]()

## Typical Reward Values and Performance Metrics

During training, the agent learns to maximize the combined reward. Typical reward values observed in successful training sessions show:

| Reward Component | Typical Value Range | Relative Contribution |
| --- | --- | --- |
| Forward Progress | 0.0 to 3.75 | High |
| Forward Orientation | 0.0 to 1.0 | Medium |
| Stay Alive | 1.0 | Medium |
| Upright Orientation | 0.0 to 0.5 | Medium |
| Movement Penalties | -0.5 to 0.0 | Low-Medium |
| Normalization Penalties | -0.2 to 0.0 | Low |
| Posture Penalties | -0.5 to 0.0 | Low-Medium |
| **Total Reward** | 0.0 to 5.0 | - |

A robot that can walk successfully in a straight line with a stable gait typically achieves a consistent reward above 3.0.

Sources: [train.py:456-475]()

---

# Page: Observation System

# Observation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)
- [train.ipynb](train.ipynb)
- [train.py](train.py)

</details>



The Observation System is a critical component of K-Sim Gym that provides sensory information from the simulated environment to the reinforcement learning agent. It collects data about the robot's state, including joint positions, velocities, IMU readings, and other proprioceptive feedback, enabling the agent to perceive its environment and make informed decisions.

## Observation Components

The Observation System is implemented as a collection of modular observation components, each responsible for gathering specific types of sensor data:

### Diagram: Observation Components Hierarchy

```mermaid
graph TD
    Observation["ksim.Observation"] --> Timestep["ksim.TimestepObservation"]
    Observation --> JointPos["ksim.JointPositionObservation"]
    Observation --> JointVel["ksim.JointVelocityObservation"]
    Observation --> ActForce["ksim.ActuatorForceObservation"]
    Observation --> CoM["Center of Mass Observations"]
    Observation --> Base["Base Observations"]
    Observation --> ActAcc["ksim.ActuatorAccelerationObservation"]
    Observation --> Sensor["ksim.SensorObservation"]
    Observation --> ProjGrav["ksim.ProjectedGravityObservation"]

    CoM --> CoMInertia["ksim.CenterOfMassInertiaObservation"]
    CoM --> CoMVel["ksim.CenterOfMassVelocityObservation"]

    Base --> BasePos["ksim.BasePositionObservation"]
    Base --> BaseOri["ksim.BaseOrientationObservation"]
    Base --> BaseLinVel["ksim.BaseLinearVelocityObservation"]
    Base --> BaseAngVel["ksim.BaseAngularVelocityObservation"]
    Base --> BaseLinAcc["ksim.BaseLinearAccelerationObservation"]
    Base --> BaseAngAcc["ksim.BaseAngularAccelerationObservation"]

    Sensor --> IMUAcc["Sensor(imu_acc)"]
    Sensor --> IMUGyro["Sensor(imu_gyro)"]
```

Sources: [train.py:419-450]()

K-Sim Gym's `HumanoidWalkingTask` implements the following observation components:

| Observation Component | Description | Configuration |
|--------------------------|-------------|--------------|
| `TimestepObservation` | Current simulation timestep | - |
| `JointPositionObservation` | Current joint positions | 2° noise |
| `JointVelocityObservation` | Current joint velocities | 10° noise |
| `ActuatorForceObservation` | Forces applied by actuators | - |
| `CenterOfMassInertiaObservation` | Robot's center of mass inertia | - |
| `CenterOfMassVelocityObservation` | Velocity of center of mass | - |
| `BasePositionObservation` | Position of the base link | - |
| `BaseOrientationObservation` | Orientation of the base link | - |
| `BaseLinearVelocityObservation` | Linear velocity of the base link | - |
| `BaseAngularVelocityObservation` | Angular velocity of the base link | - |
| `BaseLinearAccelerationObservation` | Linear acceleration of the base | - |
| `BaseAngularAccelerationObservation` | Angular acceleration of the base | - |
| `ActuatorAccelerationObservation` | Actuator acceleration | - |
| `ProjectedGravityObservation` | Gravity vector in robot's frame | 1° noise, 0-0.1s lag |
| `SensorObservation(imu_acc)` | IMU accelerometer readings | 1.0 noise |
| `SensorObservation(imu_gyro)` | IMU gyroscope readings | 10° noise |

Sources: [train.py:419-450]()

These components are registered in the `get_observations` method:

```python
def get_observations(self, physics_model: ksim.PhysicsModel) -> list[ksim.Observation]:
    return [
        ksim.TimestepObservation(),
        ksim.JointPositionObservation(noise=math.radians(2)),
        ksim.JointVelocityObservation(noise=math.radians(10)),
        ksim.ActuatorForceObservation(),
        # ... more observations ...
    ]
```

## Observation Configuration

The observation system can be configured through the `HumanoidWalkingTaskConfig` class. A key configuration parameter is `use_acc_gyro`, which determines whether IMU acceleration and gyroscope observations are included in the actor's input:

```python
use_acc_gyro: bool = xax.field(
    value=True,
    help="Whether to use the IMU acceleration and gyroscope observations.",
)
```

Sources: [train.py:68-71]()

This configuration allows for experimentation with different sensory inputs to determine the optimal set for the task.

## Actor's Observation Processing

The actor network uses a subset of the available observations, focusing on those most relevant for action selection:

### Diagram: Actor's Observation Flow

```mermaid
graph TD
    subgraph "Observation Dictionary"
        Timestep["timestep_observation"]
        JointPos["joint_position_observation"]
        JointVel["joint_velocity_observation"]
        ProjGrav["projected_gravity_observation"]
        IMUAcc["sensor_observation_imu_acc"]
        IMUGyro["sensor_observation_imu_gyro"]
    end

    subgraph "Actor Input Processing"
        SinTime["jnp.sin(time_1)"]
        CosTime["jnp.cos(time_1)"]
        JointPosProc["joint_pos_n"]
        JointVelProc["joint_vel_n"]
        ProjGravProc["proj_grav_3"]
        IMUAccProc["imu_acc_3 (if use_acc_gyro=True)"]
        IMUGyroProc["imu_gyro_3 (if use_acc_gyro=True)"]
    end

    Concat["jnp.concatenate(obs, axis=-1)"]
    ActorNN["Actor Neural Network"]

    Timestep --> SinTime
    Timestep --> CosTime
    JointPos --> JointPosProc
    JointVel --> JointVelProc
    ProjGrav --> ProjGravProc
    IMUAcc --> IMUAccProc
    IMUGyro --> IMUGyroProc

    SinTime --> Concat
    CosTime --> Concat
    JointPosProc --> Concat
    JointVelProc --> Concat
    ProjGravProc --> Concat
    IMUAccProc --> Concat
    IMUGyroProc --> Concat

    Concat --> ActorNN
```

Sources: [train.py:502-532]()

The actor's observation processing is implemented in the `run_actor` method:

```python
def run_actor(self, model: Actor, observations: xax.FrozenDict[str, Array], 
              commands: xax.FrozenDict[str, Array], carry: Array) -> tuple[distrax.Distribution, Array]:
    time_1 = observations["timestep_observation"]
    joint_pos_n = observations["joint_position_observation"]
    joint_vel_n = observations["joint_velocity_observation"]
    proj_grav_3 = observations["projected_gravity_observation"]
    imu_acc_3 = observations["sensor_observation_imu_acc"]
    imu_gyro_3 = observations["sensor_observation_imu_gyro"]

    obs = [
        jnp.sin(time_1),
        jnp.cos(time_1),
        joint_pos_n,  # NUM_JOINTS
        joint_vel_n,  # NUM_JOINTS
        proj_grav_3,  # 3
    ]
    if self.config.use_acc_gyro:
        obs += [
            imu_acc_3,  # 3
            imu_gyro_3,  # 3
        ]

    obs_n = jnp.concatenate(obs, axis=-1)
    action, carry = model.forward(obs_n, carry)

    return action, carry
```

Sources: [train.py:502-532]()

The actor uses 51 inputs when `use_acc_gyro=True` or 45 inputs when `use_acc_gyro=False`, as defined in the model initialization:

```python
def get_model(self, key: PRNGKeyArray) -> Model:
    return Model(
        key,
        num_actor_inputs=51 if self.config.use_acc_gyro else 45,
        num_actor_outputs=len(ZEROS),
        # ... other parameters ...
    )
```

Sources: [train.py:487-500]()

## Critic's Observation Processing

The critic network uses a more comprehensive set of observations to accurately estimate the value function:

### Diagram: Critic's Observation Flow

```mermaid
graph TD
    subgraph "Observation Dictionary"
        Timestep["timestep_observation"]
        JointPos["joint_position_observation"]
        JointVel["joint_velocity_observation"]
        CoMInertia["center_of_mass_inertia_observation"]
        CoMVel["center_of_mass_velocity_observation"]
        IMUAcc["sensor_observation_imu_acc"]
        IMUGyro["sensor_observation_imu_gyro"]
        ProjGrav["projected_gravity_observation"]
        ActForce["actuator_force_observation"]
        BasePos["base_position_observation"]
        BaseOri["base_orientation_observation"]
    end

    subgraph "Critic Input Processing"
        SinTime["jnp.sin(time_1)"]
        CosTime["jnp.cos(time_1)"]
        JointPosProc["dh_joint_pos_j"]
        JointVelProc["dh_joint_vel_j / 10.0"]
        CoMInertiaProc["com_inertia_n"]
        CoMVelProc["com_vel_n"]
        IMUAccProc["imu_acc_3"]
        IMUGyroProc["imu_gyro_3"]
        ProjGravProc["proj_grav_3"]
        ActForceProc["act_frc_obs_n / 100.0"]
        BasePosProc["base_pos_3"]
        BaseOriProc["base_quat_4"]
    end

    Concat["jnp.concatenate([...], axis=-1)"]
    CriticNN["Critic Neural Network"]

    Timestep --> SinTime
    Timestep --> CosTime
    JointPos --> JointPosProc
    JointVel --> JointVelProc
    CoMInertia --> CoMInertiaProc
    CoMVel --> CoMVelProc
    IMUAcc --> IMUAccProc
    IMUGyro --> IMUGyroProc
    ProjGrav --> ProjGravProc
    ActForce --> ActForceProc
    BasePos --> BasePosProc
    BaseOri --> BaseOriProc

    SinTime --> Concat
    CosTime --> Concat
    JointPosProc --> Concat
    JointVelProc --> Concat
    CoMInertiaProc --> Concat
    CoMVelProc --> Concat
    IMUAccProc --> Concat
    IMUGyroProc --> Concat
    ProjGravProc --> Concat
    ActForceProc --> Concat
    BasePosProc --> Concat
    BaseOriProc --> Concat

    Concat --> CriticNN
```

Sources: [train.py:534-571]()

The critic's observation processing is implemented in the `run_critic` method:

```python
def run_critic(self, model: Critic, observations: xax.FrozenDict[str, Array], 
               commands: xax.FrozenDict[str, Array], carry: Array) -> tuple[Array, Array]:
    time_1 = observations["timestep_observation"]
    dh_joint_pos_j = observations["joint_position_observation"]
    dh_joint_vel_j = observations["joint_velocity_observation"]
    com_inertia_n = observations["center_of_mass_inertia_observation"]
    com_vel_n = observations["center_of_mass_velocity_observation"]
    imu_acc_3 = observations["sensor_observation_imu_acc"]
    imu_gyro_3 = observations["sensor_observation_imu_gyro"]
    proj_grav_3 = observations["projected_gravity_observation"]
    act_frc_obs_n = observations["actuator_force_observation"]
    base_pos_3 = observations["base_position_observation"]
    base_quat_4 = observations["base_orientation_observation"]

    obs_n = jnp.concatenate(
        [
            jnp.sin(time_1),
            jnp.cos(time_1),
            dh_joint_pos_j,  # NUM_JOINTS
            dh_joint_vel_j / 10.0,  # NUM_JOINTS
            com_inertia_n,  # 160
            com_vel_n,  # 96
            imu_acc_3,  # 3
            imu_gyro_3,  # 3
            proj_grav_3,  # 3
            act_frc_obs_n / 100.0,  # NUM_JOINTS
            base_pos_3,  # 3
            base_quat_4,  # 4
        ],
        axis=-1,
    )

    return model.forward(obs_n, carry)
```

Sources: [train.py:534-571]()

The critic uses a total of 446 inputs, as specified in the model initialization:

```python
def get_model(self, key: PRNGKeyArray) -> Model:
    return Model(
        key,
        num_actor_inputs=51 if self.config.use_acc_gyro else 45,
        num_actor_outputs=len(ZEROS),
        num_critic_inputs=446,
        # ... other parameters ...
    )
```

Sources: [train.py:487-500]()

## Observation Integration in Training Loop

The observation system is integrated into the PPO training loop through the `get_ppo_variables` and `sample_action` methods:

### Diagram: Observation Integration in Training

```mermaid
graph TD
    PhysicsState["Physics State"]
    ObsSystem["Observation System"]
    ObsDict["Observation Dictionary"]
    ActionSampling["sample_action()"]
    ActionDist["Action Distribution"]
    PPOVars["get_ppo_variables()"]
    PPOLoop["PPO Training Loop"]
    
    PhysicsState --> ObsSystem
    ObsSystem --> ObsDict
    ObsDict --> ActionSampling
    ActionSampling --> ActionDist
    ActionDist --> PhysicsState
    
    ObsDict --> PPOVars
    PPOVars --> PPOLoop
    PPOLoop --> ActionSampling
```

Sources: [train.py:574-611](), [train.py:613-627](), [train.py:633-654]()

The `sample_action` method uses the observation dictionary to sample actions during rollouts:

```python
def sample_action(self, model: Model, model_carry: tuple[Array, Array], 
                  physics_model: ksim.PhysicsModel, physics_state: ksim.PhysicsState,
                  observations: xax.FrozenDict[str, Array], commands: xax.FrozenDict[str, Array],
                  rng: PRNGKeyArray, argmax: bool) -> ksim.Action:
    actor_carry_in, critic_carry_in = model_carry
    action_dist_j, actor_carry = self.run_actor(
        model=model.actor,
        observations=observations,
        commands=commands,
        carry=actor_carry_in,
    )
    action_j = action_dist_j.mode() if argmax else action_dist_j.sample(seed=rng)
    return ksim.Action(action=action_j, carry=(actor_carry, critic_carry_in))
```

Sources: [train.py:633-654]()

## Preprocessing and Normalization

Several observations undergo preprocessing and normalization before being fed to the neural networks:

1. **Timestep Encoding**: The timestep is encoded using sine and cosine functions to capture cyclic patterns.
   ```python
   jnp.sin(time_1),
   jnp.cos(time_1),
   ```

2. **Velocity Normalization**: Joint velocities are normalized by dividing by 10.0 in the critic's input.
   ```python
   dh_joint_vel_j / 10.0,  # NUM_JOINTS
   ```

3. **Force Normalization**: Actuator forces are normalized by dividing by 100.0.
   ```python
   act_frc_obs_n / 100.0,  # NUM_JOINTS
   ```

Sources: [train.py:502-532](), [train.py:534-571]()

## Observation System in Relation to Other Components

The Observation System connects the physics simulation to the learning system:

### Diagram: System Context

```mermaid
graph TD
    subgraph "Physics Simulation"
        PhysicsModel["ksim.PhysicsModel"]
        PhysicsState["ksim.PhysicsState"]
    end
    
    subgraph "Observation System"
        ObsComponents["Observation Components"]
        ObsDict["Observation Dictionary"]
    end
    
    subgraph "Actor-Critic Model"
        Actor["Actor Network"]
        Critic["Critic Network"]
        ModelCarry["Model Carry State"]
    end
    
    subgraph "Training System"
        PPO["PPO Algorithm"]
        RewardSystem["Reward System"]
        Curriculum["Curriculum Learning"]
    end
    
    PhysicsModel --> ObsComponents
    PhysicsState --> ObsComponents
    ObsComponents --> ObsDict
    ObsDict --> Actor
    ObsDict --> Critic
    Actor --> ModelCarry
    Critic --> ModelCarry
    ModelCarry --> Actor
    ModelCarry --> Critic
    Actor --> PPO
    Critic --> PPO
    PPO --> Actor
    PPO --> Critic
    RewardSystem --> PPO
    Curriculum --> PPO
```

Sources: [train.py:419-450](), [train.py:455-475](), [train.py:483-486](), [train.py:502-532](), [train.py:534-571](), [train.py:574-611]()

## Summary

The Observation System in K-Sim Gym provides the sensory foundation for reinforcement learning with a humanoid robot. It collects data from various "sensors" in the simulation environment, preprocesses this data, and feeds it to the actor and critic networks. The actor uses a focused subset of observations for action selection, while the critic uses a comprehensive set for value estimation.

The system's design mirrors real-world robotic sensors, including joint encoders, IMU sensors, and proprioceptive feedback, helping to ensure that learned policies can transfer effectively to real robots. By configuring the observation system appropriately, users can experiment with different sensory inputs and find the optimal configuration for their specific task.

For information about how these observations influence the agent's learning through rewards, see the [Reward System](#2.3) page.

Sources: [train.py:419-450](), [train.py:502-532](), [train.py:534-571]()

---

# Page: Curriculum Learning

# Curriculum Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)
- [train.ipynb](train.ipynb)
- [train.py](train.py)

</details>



## Purpose and Scope

This page documents the curriculum learning system in K-Sim Gym, which dynamically adjusts training difficulty based on agent performance. Curriculum learning is a technique that structures reinforcement learning training to progressively increase task complexity as the agent improves, similar to how human education progresses from simple to complex concepts. For information about the rewards that work with curriculum learning, see [Reward System](#2.3).

Sources: [train.py:73-85]()

## Curriculum Learning Overview

Curriculum learning in K-Sim Gym performs the following functions:

1. **Progressive Difficulty**: Adapts training difficulty based on agent performance
2. **Performance Monitoring**: Tracks metrics to determine when to adjust difficulty
3. **Reward Scaling**: Modifies penalty magnitudes based on current curriculum level
4. **Training Stabilization**: Prevents premature exposure to challenging scenarios

```mermaid
flowchart TD
    subgraph "Curriculum Learning System"
        direction LR
        AgentPerformance["Agent Performance"] --> ThresholdCheck["Threshold Evaluation"]
        ThresholdCheck -->|"Performance > Increase Threshold"| IncreaseDifficulty["Increase Difficulty"]
        ThresholdCheck -->|"Performance < Decrease Threshold"| DecreaseDifficulty["Decrease Difficulty"]
        ThresholdCheck -->|"Between Thresholds"| MaintainDifficulty["Maintain Current Level"]
        
        IncreaseDifficulty --> CurriculumLevel["Current Curriculum Level"]
        DecreaseDifficulty --> CurriculumLevel
        MaintainDifficulty --> CurriculumLevel
        
        CurriculumLevel --> RewardAdjustment["Reward/Penalty Scaling"]
        CurriculumLevel --> TrainingEnvironment["Training Environment"]
    end
```

Sources: [train.py:74-85](), [train.py:483-486]()

## Implementation in K-Sim Gym

The curriculum learning system is implemented through the `DistanceFromOriginCurriculum` class from the ksim framework. This curriculum tracks how far the agent can travel from its starting position as a measure of performance.

### Curriculum Configuration

The HumanoidWalkingTaskConfig class defines several parameters for configuring the curriculum:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `num_curriculum_levels` | 100 | Total number of difficulty levels |
| `increase_threshold` | 5.0 | Performance threshold to increase difficulty |
| `decrease_threshold` | 1.0 | Performance threshold to decrease difficulty |
| `min_level_steps` | 1 | Minimum steps before changing curriculum level |

Sources: [train.py:73-85]()

### Curriculum Creation

The curriculum is created in the `get_curriculum` method of the `HumanoidWalkingTask` class:

```mermaid
classDiagram
    class HumanoidWalkingTask {
        +get_curriculum(physics_model)
    }
    
    class DistanceFromOriginCurriculum {
        +min_level_steps
    }
    
    HumanoidWalkingTask --> DistanceFromOriginCurriculum : creates
```

Sources: [train.py:483-486]()

## Curriculum Adaptation Process

The curriculum level determines the difficulty of the learning task. As the agent progresses, the system adjusts this level according to the agent's performance:

```mermaid
sequenceDiagram
    participant Agent
    participant Environment
    participant CurriculumManager
    participant RewardSystem

    Agent->>Environment: Perform Actions
    Environment->>CurriculumManager: Report Distance Traveled
    
    CurriculumManager->>CurriculumManager: Compare to Thresholds
    
    alt Distance > increase_threshold
        CurriculumManager->>CurriculumManager: Increase Level (if steps > min_level_steps)
    else Distance < decrease_threshold
        CurriculumManager->>CurriculumManager: Decrease Level (if steps > min_level_steps)
    else Between Thresholds
        CurriculumManager->>CurriculumManager: Maintain Current Level
    end
    
    CurriculumManager->>RewardSystem: Update Penalty Scaling
    RewardSystem->>Agent: Provide Scaled Rewards/Penalties
    Environment->>Agent: Provide Next Observation
```

Sources: [train.py:73-85](), [train.py:483-486]()

## Reward Scaling with Curriculum

Several penalties in the reward system are scaled based on the current curriculum level using the `scale_by_curriculum=True` parameter:

| Penalty | Scaling | Purpose |
|---------|---------|---------|
| JointAccelerationPenalty | `scale_by_curriculum=True` | Penalizes rapid joint movements |
| JointJerkPenalty | `scale_by_curriculum=True` | Penalizes abrupt changes in joint acceleration |
| LinkAccelerationPenalty | `scale_by_curriculum=True` | Penalizes rapid link movements |
| LinkJerkPenalty | `scale_by_curriculum=True` | Penalizes abrupt changes in link acceleration |
| ActionAccelerationPenalty | `scale_by_curriculum=True` | Penalizes rapid changes in actions |

This scaling typically reduces penalties at lower curriculum levels, allowing the agent more freedom to explore. As the curriculum level increases, penalties become more stringent, encouraging more refined movements.

```mermaid
graph LR
    subgraph "Reward Calculation"
        direction TB
        TotalReward["Total Reward"]
        
        ForwardReward["Forward Progress Reward"] --> TotalReward
        UprightReward["Upright Orientation Reward"] --> TotalReward
        StayAliveReward["Stay Alive Reward"] --> TotalReward
        
        subgraph "Curriculum-Scaled Penalties"
            JointAccPenalty["JointAccelerationPenalty"]
            JointJerkPenalty["JointJerkPenalty"]
            LinkAccPenalty["LinkAccelerationPenalty"]
            LinkJerkPenalty["LinkJerkPenalty"]
            ActionAccPenalty["ActionAccelerationPenalty"]
            
            CurriculumLevel["Current Curriculum Level"] --> ScalingFactor["Penalty Scaling Factor"]
            ScalingFactor --> JointAccPenalty
            ScalingFactor --> JointJerkPenalty
            ScalingFactor --> LinkAccPenalty
            ScalingFactor --> LinkJerkPenalty
            ScalingFactor --> ActionAccPenalty
        end
        
        JointAccPenalty --> TotalReward
        JointJerkPenalty --> TotalReward
        LinkAccPenalty --> TotalReward
        LinkJerkPenalty --> TotalReward
        ActionAccPenalty --> TotalReward
    end
```

Sources: [train.py:467-471]()

## Distance-Based Curriculum

The `DistanceFromOriginCurriculum` class uses the agent's ability to travel distance from the origin as the key performance metric. This approach makes sense for a walking task, as progression in walking ability can be measured by how far the agent can travel before falling or otherwise failing.

```mermaid
graph TD
    subgraph "DistanceFromOriginCurriculum"
        direction TB
        AgentPosition["Agent Position"] --> DistanceCalculation["Calculate Distance from Origin"]
        DistanceCalculation --> CompareThreshold["Compare to Thresholds"]
        CompareThreshold -->|"Distance > increase_threshold"| LevelUp["Increase Level"]
        CompareThreshold -->|"Distance < decrease_threshold"| LevelDown["Decrease Level"]
        LevelUp --> UpdateLevel["Update Curriculum Level"]
        LevelDown --> UpdateLevel
        UpdateLevel --> ScalePenalties["Scale Penalties"]
    end
```

Sources: [train.py:483-486]()

## Integration with Training Loop

The curriculum learning system is tightly integrated with the PPO training loop. After each rollout, the agent's performance is evaluated, and the curriculum level is adjusted accordingly.

```mermaid
flowchart TD
    subgraph "Training Process with Curriculum"
        direction TB
        InitializeModel["Initialize Model"]
        InitializeEnvironment["Initialize Environment"]
        InitializeCurriculum["Initialize Curriculum Level = 0"]
        
        InitializeModel --> Training
        InitializeEnvironment --> Training
        InitializeCurriculum --> Training
        
        subgraph Training
            direction TB
            Rollout["Collect Experience"] --> EvaluatePerformance["Evaluate Performance"]
            EvaluatePerformance --> AdjustCurriculum["Adjust Curriculum Level"]
            AdjustCurriculum --> UpdateRewards["Update Reward Scaling"]
            UpdateRewards --> UpdatePolicy["Update Policy"]
            UpdatePolicy --> Rollout
        end
        
        Training --> SaveModel["Save Trained Model"]
    end
```

Sources: [train.py:73-85](), [train.py:483-486]()

## Practical Considerations

When working with the curriculum learning system, consider the following:

1. **Thresholds**: The `increase_threshold` and `decrease_threshold` values determine how quickly the curriculum adapts. Wider gaps between thresholds create more stable levels.

2. **Level Count**: The `num_curriculum_levels` parameter (default 100) determines the granularity of difficulty progression. More levels allow for more gradual progression.

3. **Min Steps**: The `min_level_steps` parameter prevents rapid oscillation between levels due to momentary performance fluctuations.

4. **Reward Balance**: Curriculum-scaled penalties (`scale_by_curriculum=True`) should be balanced with non-scaled rewards to ensure effective learning at all difficulty levels.

Sources: [train.py:73-85]()

## Example Configuration

Here's an example of how to configure the curriculum learning system in a task:

```python
@dataclass
class CustomTaskConfig(ksim.PPOConfig):
    # Curriculum parameters
    num_curriculum_levels: int = xax.field(value=150, help="Use more levels for finer progression")
    increase_threshold: float = xax.field(value=6.0, help="Require better performance to advance")
    decrease_threshold: float = xax.field(value=2.0, help="Be more forgiving before decreasing level")
    min_level_steps: int = xax.field(value=3, help="Require more stable performance before changes")
```

Sources: [train.py:73-85]()

---

# Page: Model Conversion and Deployment

# Model Conversion and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README.md](README.md)
- [convert.py](convert.py)

</details>



This page provides an overview of how trained models in K-Sim Gym are converted from their checkpoint format to a deployable format, and the options available for deploying these models. For detailed explanations of the conversion process, see [Converting Checkpoints to K-Infer](#3.1). For more information about deployment options, see [Deployment Options](#3.2).

## Purpose and Workflow

The model conversion and deployment system serves as the bridge between the training environment and the execution environment, allowing trained policies to run on both simulated and real robots. This system transforms complex JAX models with their training-specific components into optimized, portable formats that can be efficiently executed on different hardware platforms.

```mermaid
flowchart LR
    Training["Training System"] --> Checkpoint["Model Checkpoint (.bin)"]
    Checkpoint --> Conversion["Conversion System"]
    Conversion --> KInferModel["K-Infer Model (.kinfer)"]
    KInferModel --> Deployment["Deployment System"]
    Deployment --> SimulatedRobot["Simulated Robot"]
    Deployment --> PhysicalRobot["Physical Robot"]
```

Sources: [README.md:71-86](). [convert.py:1-104]()

## Model Conversion Process

The conversion process extracts the essential components from the trained neural network policy and transforms them into a standardized format that can be deployed on various platforms. The `convert.py` script handles this process by:

1. Loading the trained checkpoint
2. Extracting the policy model
3. Creating deployable functions
4. Converting to ONNX format
5. Packaging into the K-Infer format

```mermaid
flowchart TD
    subgraph "Conversion Process"
        Checkpoint["Checkpoint (.bin)"] --> LoadTask["HumanoidWalkingTask.load_task()"]
        LoadTask --> LoadModel["task.load_ckpt()"]
        LoadModel --> Model["JAX Policy Model"]
        
        Model --> Functions["Extract Functions"]
        Functions --> InitFn["init_fn()"]
        Functions --> StepFn["step_fn()"]
        
        InitFn --> InitONNX["Convert to ONNX (init)"]
        StepFn --> StepONNX["Convert to ONNX (step)"]
        
        JointNames["Joint Names from MuJoCo Model"] --> Pack["Pack into K-Infer"]
        InitONNX --> Pack
        StepONNX --> Pack
        
        Pack --> KInferModel["K-Infer Model (.kinfer)"]
    end
```

Sources: [convert.py:17-99]()

### Core Components

The conversion process extracts two key functions from the trained model:

1. **Initialization Function (`init_fn`)**: Creates the initial recurrent state (carry) for the policy.
2. **Step Function (`step_fn`)**: Takes sensor inputs and current state, and outputs joint position targets.

These functions are converted to ONNX format for platform independence and then packaged into a single K-Infer model file along with metadata like joint names.

```mermaid
flowchart TD
    subgraph "K-Infer Model Structure"
        KInferModel["K-Infer Model (.kinfer)"]
        KInferModel --> InitFunction["init_fn: Initialize RNN state"]
        KInferModel --> StepFunction["step_fn: Compute actions"]
        KInferModel --> Metadata["Metadata (joint names, etc.)"]
        
        StepFunction --> Inputs["Input Sensors"]
        Inputs --> JointPos["Joint Positions"]
        Inputs --> JointVel["Joint Velocities"]
        Inputs --> ProjGravity["Projected Gravity"]
        Inputs --> Accel["Accelerometer"]
        Inputs --> Gyro["Gyroscope"]
        Inputs --> Time["Time"]
        Inputs --> Carry["RNN Carry State"]
        
        StepFunction --> Outputs["Outputs"]
        Outputs --> Actions["Target Joint Positions"]
        Outputs --> NewCarry["Updated RNN State"]
    end
```

Sources: [convert.py:47-76]()

### Key Code Components

The central conversion functionality is implemented in the following components:

| Component | Purpose |
|-----------|---------|
| `make_export_model()` | Creates a function that extracts deterministic actions from the policy |
| `init_fn()` | Initializes the recurrent state for the policy network |
| `step_fn()` | Processes observations and outputs actions |
| `export_fn()` | Converts JAX functions to ONNX format |
| `pack()` | Packages ONNX models and metadata into K-Infer format |

Sources: [convert.py:17-26](), [convert.py:48-76](), [convert.py:77-94]()

## Deployment Options

Once converted to the K-Infer format, models can be deployed in two primary environments:

```mermaid
flowchart LR
    KInferModel["K-Infer Model (.kinfer)"] --> Deployment["Deployment Options"]
    
    Deployment --> KInferSim["K-Infer Simulator"]
    KInferSim --> Visualization["Interactive Visualization"]
    KInferSim --> VideoRecord["Video Recording"]
    
    Deployment --> RealRobot["Real Robot Deployment"]
    RealRobot --> KBot["K-Bot Physical Robot"]
    RealRobot --> Leaderboard["K-Scale Leaderboard"]
```

### K-Infer Simulator

The K-Infer simulator allows for testing and visualization of the converted models before deploying to physical hardware. It provides:

- Physics simulation of robot dynamics
- Visualization of model behavior
- Ability to record videos for documentation or submission

### Real Robot Deployment

Converted models can be deployed to physical robots like K-Bot. This requires:

1. Converting the model to K-Infer format
2. Submitting the model for evaluation on physical hardware
3. Integration with the robot's control system

Sources: [README.md:77-86]()

## Command-Line Interface

The system provides simple command-line interfaces for both conversion and deployment:

### Converting a Model

```bash
python -m convert /path/to/ckpt.bin /path/to/model.kinfer
```

This command loads the checkpoint file, converts the model, and saves it in K-Infer format.

### Deploying to K-Infer Simulator

```bash
kinfer-sim assets/model.kinfer kbot --start-height 1.2 --save-video video.mp4
```

This command loads the converted model into the K-Infer simulator, specifying:
- The model file path
- The robot type (kbot)
- Initial conditions (starting height)
- Video recording options

Sources: [README.md:71-80]()

## Leaderboard Submission Process

After successfully converting and testing a model, it can be submitted to the K-Scale Leaderboard:

1. Commit the converted K-Infer model to your repository
2. Record a video of the model running in the simulator
3. Make your repository public
4. Submit your repository link to the K-Scale team
5. The K-Scale team will test your model on a physical robot
6. Upon successful deployment, your submission will appear on the leaderboard

Sources: [README.md:82-87]()

## Summary

The model conversion and deployment system transforms complex trained policies into portable, efficient models that can run on both simulated and physical robots. The conversion process extracts the essential components of the policy, converts them to a standardized format, and packages them for deployment. The resulting models can be tested in simulation before being deployed to physical robots, providing a seamless pipeline from training to real-world execution.

---

# Page: Converting Checkpoints to K-Infer

# Converting Checkpoints to K-Infer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README.md](README.md)
- [convert.py](convert.py)

</details>



This page explains the process of converting trained policy checkpoints to the K-Infer format for deployment. After training a policy (as described in [Training a Policy](#4.1)), the trained model needs to be converted to a format that can be deployed on real robots or in the K-Infer simulator. This conversion process transforms JAX model checkpoints into the optimized K-Infer format.

## Conversion Process Overview

The conversion process takes a trained checkpoint file (.bin) and transforms it into a deployable K-Infer model file (.kinfer). This conversion involves several steps, including extracting the policy functions, converting them to ONNX format, and packaging everything into the K-Infer model format.

```mermaid
flowchart LR
    subgraph "Conversion Process"
        direction TB
        Input["Checkpoint (.bin)"] --> LoadModel["Load Checkpoint"]
        LoadModel --> ExtractModel["Extract Model"]
        ExtractModel --> InitFn["Extract init_fn"]
        ExtractModel --> StepFn["Extract step_fn"]
        InitFn --> ConvertInit["Convert to ONNX"]
        StepFn --> ConvertStep["Convert to ONNX"]
        ConvertInit --> Package["Package into K-Infer"]
        ConvertStep --> Package
        ExtractModel --> JointNames["Extract Joint Names"]
        JointNames --> Package
        Package --> Output["K-Infer Model (.kinfer)"]
    end

    classDef files fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef process fill:#f9f9f9,stroke:#333,stroke-width:1px;
    
    class Input,Output files;
    class LoadModel,ExtractModel,InitFn,StepFn,ConvertInit,ConvertStep,Package,JointNames process;
```

Sources: [convert.py:28-100](), [README.md:71-75]()

## Using the Conversion Script

The repository provides a simple command-line script for converting checkpoints to K-Infer models.

### Command Syntax

```
python -m convert <checkpoint_path> <output_path>
```

### Parameters

| Parameter | Description |
|-----------|-------------|
| `checkpoint_path` | Path to the saved checkpoint (.bin file) |
| `output_path` | Destination path for the K-Infer model (.kinfer file) |

### Example Usage

```bash
python -m convert humanoid_walking_task/run_1/checkpoints/ckpt.bin model.kinfer
```

Sources: [convert.py:28-33](), [README.md:71-75]()

## Implementation Details

### Model Function Components

The conversion process extracts two critical functions from the policy model:

```mermaid
flowchart TD
    subgraph "Key Model Functions"
        direction TB
        InitFn["init_fn()
        Returns initial hidden state"]
        
        StepFn["step_fn(joint_angles, 
        joint_velocities, 
        gravity, accelerometer, 
        gyroscope, time, carry)
        Returns actions & updated state"]
    end
    
    subgraph "Conversion Pipeline"
        InitFn --> ExportInit["ONNX Export"]
        StepFn --> ExportStep["ONNX Export"]
        ExportInit --> Package["K-Infer Packaging"]
        ExportStep --> Package
        JointNames["Joint Names"] --> Package
        Package --> Model["K-Infer Model"]
    end
```

Sources: [convert.py:48-76]()

### Function Definitions

1. **Initialization Function (`init_fn`)**
   - Creates the initial hidden state (carry) for the recurrent neural network
   - Returns zeros with shape determined by model depth and hidden size

2. **Step Function (`step_fn`)**
   - Takes current robot state observations
   - Processes them through the policy network
   - Returns action values (joint targets) and updated hidden state

The conversion process:
1. Loads the saved checkpoint using the `HumanoidWalkingTask.load_task()` method
2. Extracts the model from the checkpoint
3. Creates JIT-compiled versions of `init_fn` and `step_fn`
4. Converts both functions to ONNX format using the `export_fn` utility from K-Infer
5. Packages the ONNX models with joint information into a single K-Infer model file

Sources: [convert.py:37-99]()

### Input/Output Specification

The step function processes these inputs:

| Input | Description | Shape |
|-------|-------------|-------|
| `joint_angles` | Current joint positions | `(num_joints,)` |
| `joint_angular_velocities` | Current joint velocities | `(num_joints,)` |
| `projected_gravity` | Gravity vector in robot frame | `(3,)` |
| `accelerometer` | Linear acceleration measurements | `(3,)` |
| `gyroscope` | Angular velocity measurements | `(3,)` |
| `time` | Current time (used for periodic features) | `(1,)` |
| `carry` | Hidden state from previous step | `(depth, hidden_size)` |

And produces these outputs:

| Output | Description | Shape |
|--------|-------------|-------|
| `actions` | Target joint positions | `(num_joints,)` |
| `new_carry` | Updated hidden state | `(depth, hidden_size)` |

Sources: [convert.py:53-76]()

### ONNX Export and Packaging

The conversion uses K-Infer's export utilities:

1. `export_fn`: Converts JAX functions to ONNX format
2. `pack`: Packages the exported functions with metadata (joint names) into a single binary file

```mermaid
flowchart LR
    subgraph "ONNX Export Process"
        ExportInit["export_fn(init_fn)"] --> InitOnnx["init_fn.onnx"]
        ExportStep["export_fn(step_fn)"] --> StepOnnx["step_fn.onnx"]
    end
    
    subgraph "K-Infer Packaging"
        InitOnnx --> Pack["pack()"]
        StepOnnx --> Pack
        Metadata["Joint Names & Metadata"] --> Pack
        Pack --> KInferModel["K-Infer Model"]
    end
```

Sources: [convert.py:77-99]()

## Using Converted Models

After conversion, the K-Infer model can be:

1. Visualized using the K-Infer simulator:
   ```bash
   kinfer-sim model.kinfer kbot --start-height 1.2 --save-video video.mp4
   ```

2. Deployed to real robots (see [Deployment Options](#3.2) for details)

3. Submitted to the K-Scale Leaderboard (see [Submitting to the Leaderboard](#4.4))

Sources: [README.md:77-87]()

## Technical Implementation Details

The conversion process carefully preserves the structure of the policy network while optimizing it for deployment:

1. Only the actor network is exported (the critic is only needed during training)
2. The distribution output is converted to deterministic mode output (using `dist.mode()`)
3. The conversion automatically handles batched inputs through `jax.vmap`
4. Joint names are extracted from the MuJoCo model to ensure correct mapping to robot joints

The converted model maintains the same neural network architecture but is optimized for inference performance on deployment hardware.

Sources: [convert.py:17-25](), [convert.py:37-46]()

---

# Page: Deployment Options

# Deployment Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document describes the available options for deploying trained humanoid robot controllers in K-Sim Gym. After training a policy and converting it to the K-Infer format (see [Converting Checkpoints to K-Infer](#3.1)), you can deploy your model either in the K-Infer simulator for testing or on physical robot hardware for real-world operation.

## Deployment Workflow

The deployment process follows a structured pipeline from training to execution:

```mermaid
flowchart LR
    Training["Training System"] --> Checkpoint["Model Checkpoint (.bin)"]
    Checkpoint --> Conversion["Conversion Process"]
    Conversion --> KInferModel["K-Infer Model (.kinfer)"]
    
    KInferModel --> KInferSim["K-Infer Simulator"]
    KInferModel --> RealRobot["Real Robot"]
    
    subgraph "SimulatedDeployment"
        KInferSim --> SimVis["Visualization"]
        KInferSim --> SimEval["Performance Evaluation"]
        KInferSim --> SimDebug["Debugging"]
    end
    
    subgraph "RealWorldDeployment"
        RealRobot --> RobotHardware["Hardware Interface"]
        RealRobot --> RobotMonitor["Monitoring"]
        RealRobot --> RobotTelemetry["Telemetry"]
    end
```

Sources: README.md:70-81

## K-Infer Simulator Deployment

The K-Infer Simulator provides a physics-based environment for testing converted models before deploying to physical hardware. This intermediate testing step helps validate performance and identify potential issues.

### Using the K-Infer Simulator

```mermaid
flowchart TD
    KInferModel["K-Infer Model (.kinfer)"] --> KInferSimCommand["kinfer-sim Command"]
    
    KInferSimCommand --> CommandSyntax["kinfer-sim <model_path> <robot_type> [options]"]
    
    CommandSyntax --> ModelPath["model_path: Path to .kinfer file"]
    CommandSyntax --> RobotType["robot_type: e.g., kbot"]
    CommandSyntax --> Options["Options:"]
    
    Options --> StartHeight["--start-height: Initial robot height"]
    Options --> SaveVideo["--save-video: Record simulation"]
    
    KInferSimCommand --> OutputTypes["Output Types"]
    OutputTypes --> Visualization["Interactive 3D Visualization"]
    OutputTypes --> VideoFile["MP4 Video (if --save-video specified)"]
```

Example command for visualization:

```
kinfer-sim assets/model.kinfer kbot --start-height 1.2 --save-video video.mp4
```

### Benefits of Simulator Deployment

| Feature | Description |
|---------|-------------|
| Risk-free Testing | Test policies without risk of hardware damage |
| Repeatability | Run identical tests multiple times for comparison |
| Accessibility | No physical hardware required |
| Video Generation | Create videos for documentation or submission |
| Debugging | Observe full system state not available in hardware |

Sources: README.md:77-81, README.md:101-105

## Real Robot Deployment

Deploying to a physical robot is the ultimate goal of K-Sim Gym's training pipeline. The K-Infer runtime on the robot hardware executes the trained policy in real-time.

```mermaid
flowchart TD
    KInferModel["K-Infer Model (.kinfer)"] --> RobotDeployment["Robot Deployment"]
    
    subgraph "RobotSystem"
        RobotDeployment --> KInferRuntime["K-Infer Runtime"]
        KInferRuntime --> SensorProcessing["Sensor Processing"]
        SensorProcessing --> ModelExecution["Model Execution"]
        ModelExecution --> MotorCommands["Motor Commands"]
        
        SensorProcessing --> SensorInputs["Robot Sensors:
        - IMU (Accel/Gyro)
        - Joint Encoders
        - Cameras (optional)"]
        
        MotorCommands --> Actuators["Robot Actuators:
        - Servo Motors
        - Brushless DC Motors"]
    end
    
    subgraph "DeploymentMethods"
        KInferModel --> DirectTransfer["Direct Transfer"]
        KInferModel --> LeaderboardSubmission["K-Scale Leaderboard Submission"]
    end
```

### Leaderboard Submission Process

K-Sim Gym offers a unique feature: submitting your models to be tested on real robot hardware by the K-Scale team.

Submission workflow:
1. Convert your checkpoint to K-Infer format
2. Test the model in the K-Infer simulator
3. Record a demonstration video
4. Commit both model and video to your repository
5. Submit your repository link on the K-Scale Discord
6. The K-Scale team will test your model on real hardware

For detailed submission instructions, see [Submitting to the Leaderboard](#4.4).

Sources: README.md:82-87

## Simulation vs. Real-World Deployment

Understanding the differences between simulation and reality helps prepare for successful deployment:

| Aspect | K-Infer Simulator | Real Robot |
|--------|-------------------|------------|
| Physics | Idealized MuJoCo physics | Real-world dynamics with friction and compliance |
| Sensors | Perfect sensor readings | Noise, delays, calibration issues |
| Actuators | Immediate, consistent response | Motor limitations, backlash, temperature effects |
| Robustness | Limited unexpected scenarios | Many unpredictable environmental factors |
| Debugging | Full state observation | Limited telemetry |
| Failure cost | Restart simulation | Potential hardware damage |
| Iteration speed | Fast | Slower (setup time, safety considerations) |

### Deployment Recommendations

1. **Start with simulation**: Thoroughly test in the K-Infer simulator first
2. **Evaluate robustness**: Test with different starting conditions and perturbations
3. **Record baseline performance**: Create videos of expected behavior for comparison
4. **Monitor execution**: When deploying to hardware, closely monitor all telemetry
5. **Iterate**: Use real-world observations to refine your policy if needed

Sources: README.md:11-17, README.md:82-87

## Command Reference

| Command | Purpose | Example |
|---------|---------|---------|
| `python -m convert` | Convert checkpoint to K-Infer | `python -m convert humanoid_walking_task/run_1/checkpoints/ckpt.bin model.kinfer` |
| `kinfer-sim` | Run model in simulator | `kinfer-sim model.kinfer kbot --start-height 1.2` |
| `kinfer-sim` with video | Record simulation video | `kinfer-sim model.kinfer kbot --save-video video.mp4` |

Sources: README.md:70-81

## Troubleshooting

Common deployment issues:
- **Conversion errors**: Ensure checkpoint format is compatible
- **Simulator crashes**: Verify kinfer-sim installation and compatibility
- **Poor real-world performance**: Consider retraining with more robust rewards or curriculum

For additional assistance, consult the [K-Sim documentation](https://docs.kscale.dev/docs/ksim#/) or reach out on Discord.

Sources: README.md:89-91

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This guide provides comprehensive instructions for training, monitoring, converting, and deploying humanoid robot controllers using K-Sim Gym. The guide covers the complete workflow from setting up your environment to submitting your model to the K-Scale Leaderboard. For specific details about the training system architecture, see [Training System](#2), and for information about model conversion and deployment architecture, see [Model Conversion and Deployment](#3).

## Environment Setup

Before using K-Sim Gym, you'll need to set up your environment properly.

### Prerequisites

- Python 3.11 or later
- CUDA-compatible GPU (recommended)
- Git

### Installation

1. Clone the repository:
```bash
git clone git@github.com:<YOUR USERNAME>/ksim-gym.git
cd ksim-gym
```

2. Create a Python environment (conda recommended):
```bash
conda create -n ksim-gym python=3.11
conda activate ksim-gym
```

3. Install dependencies:
```bash
pip install -r requirements.txt
pip install 'jax[cuda12]'  # For GPU support
```

4. Verify GPU detection:
```bash
python -c "import jax; print(jax.default_backend())"  # Should print "gpu"
```

Sources: [README.md:33-46]()

## Training Workflow

The diagram below illustrates the standard training workflow in K-Sim Gym:

```mermaid
flowchart LR
    Start["Start Training
    python -m train"] --> Training["Training Process
    (HumanoidWalkingTask)"]
    Training -->|"Log metrics"| TensorBoard["Monitor with TensorBoard
    tensorboard --logdir humanoid_walking_task"]
    Training -->|"Save checkpoints"| Checkpoints["Checkpoint Files
    humanoid_walking_task/run_*/checkpoints/ckpt.bin"]
    Checkpoints -->|"View model"| Viewer["Interactive Viewer
    python -m train run_mode=view load_from_ckpt_path=..."]
    Checkpoints -->|"Convert model"| Conversion["Convert to K-Infer
    python -m convert ckpt.bin model.kinfer"]
    Conversion --> KInferSim["Visualization with kinfer-sim
    kinfer-sim model.kinfer kbot"]
    KInferSim --> Deployment["Submit to Leaderboard"]
```

Sources: [README.md:48-87]()

### Basic Training Command

To start training with default parameters:

```bash
python -m train
```

Training runs indefinitely until you either:
- Press `Ctrl+C` to stop it
- Set the `max_steps` parameter (e.g., `python -m train max_steps=100`)

The model typically begins to demonstrate walking behavior within approximately 80 training steps (about 30 minutes on an RTX 4090 GPU).

Sources: [README.md:48-59]()

### Training Command Options

To see all available command-line options:

```bash
python -m train --help
```

Common options include:

| Option | Description | Example |
|--------|-------------|---------|
| `max_steps` | Maximum number of training steps | `python -m train max_steps=100` |
| `run_mode` | Run mode (train or view) | `python -m train run_mode=view` |
| `load_from_ckpt_path` | Path to load checkpoint from | `python -m train load_from_ckpt_path=assets/ckpt.bin` |
| `batch_size` | Batch size for training | `python -m train batch_size=128` |
| `num_envs` | Number of parallel environments | `python -m train num_envs=1024` |

Sources: [README.md:95-99]()

## Monitoring Training Progress

### Using TensorBoard

K-Sim Gym automatically logs training metrics and videos to TensorBoard, which you can access by running:

```bash
tensorboard --logdir humanoid_walking_task
```

This command opens a web interface (typically at http://localhost:6006) where you can monitor:

- Learning metrics (reward, loss, curriculum level)
- Environment videos
- Model parameters

```mermaid
flowchart TD
    subgraph "TensorBoard Monitoring"
        TB["TensorBoard Server"] --- Metrics["Learning Metrics"]
        TB --- Videos["Environment Videos"]
        TB --- Histograms["Parameter Distributions"]
        
        Metrics --- Reward["Total Reward"]
        Metrics --- CurriculumLevel["Curriculum Level"]
        Metrics --- Loss["Policy Loss"]
        
        Videos --- TrainingVids["Training Videos"]
        Videos --- EvalVids["Evaluation Videos"]
    end
```

Sources: [README.md:60-63]()

## Interactive Model Visualization

After training, you can visualize your trained model in an interactive 3D viewer:

```bash
python -m train run_mode=view load_from_ckpt_path=humanoid_walking_task/run_<number>/checkpoints/ckpt.bin
```

Viewer controls:
- Use the mouse to move the camera
- Hold `Ctrl` and double-click to select a robot body
- Left or right click to apply forces to the selected body

Sources: [README.md:64-69]()

## Converting Models for Deployment

### Checkpoint to K-Infer Conversion

To deploy your model on a real robot or in the K-Infer simulator, convert your checkpoint to the K-Infer format:

```bash
python -m convert /path/to/ckpt.bin /path/to/model.kinfer
```

This conversion process extracts the needed functions from the model and converts them to ONNX format, then packages them into a K-Infer model.

```mermaid
flowchart LR
    Checkpoint["JAX Checkpoint
    (ckpt.bin)"] -->|"python -m convert"| Extractor["Function Extractor"]
    Extractor --> InitFn["init_fn"]
    Extractor --> StepFn["step_fn"]
    InitFn --> ONNXConverter1["ONNX Conversion"]
    StepFn --> ONNXConverter2["ONNX Conversion"]
    ONNXConverter1 --> Packager["K-Infer Packager"]
    ONNXConverter2 --> Packager
    Packager --> KInferModel["K-Infer Model
    (model.kinfer)"]
```

Sources: [README.md:71-75]()

## Visualizing with K-Infer Simulator

To visualize your converted model in the K-Infer simulator:

```bash
kinfer-sim assets/model.kinfer kbot --start-height 1.2 --save-video video.mp4
```

Key K-Infer simulator options:

| Option | Description | Example |
|--------|-------------|---------|
| `--start-height` | Initial robot height | `--start-height 1.2` |
| `--save-video` | Save simulation to video | `--save-video output.mp4` |
| `--duration` | Simulation duration (seconds) | `--duration 10.0` |

Sources: [README.md:77-81]()

## Submitting to the Leaderboard

To submit your model to the K-Scale Leaderboard:

1. Convert your best checkpoint to K-Infer format and record a demonstration video
2. Commit the K-Infer model and the recorded video to your repository
3. Make your repository public (use Git LFS if needed for large files)
4. Share your repository link in the KScale Discord #submissions channel
5. A KScale team member will test your model on a real robot and add it to the leaderboard

```mermaid
flowchart TD
    Convert["Convert to K-Infer"] --> Record["Record Demo Video"]
    Record --> Commit["Commit to Repository"]
    Commit --> Share["Share on Discord"]
    Share --> Testing["KScale Team Testing"]
    Testing --> Leaderboard["Added to Leaderboard"]
```

Sources: [README.md:82-87]()

## Advanced Usage

### Using Pre-trained Models

You can initialize training from a pre-trained checkpoint:

```bash
python -m train load_from_ckpt_path=assets/ckpt.bin
```

You can also directly visualize a pre-trained model:

```bash
python -m train load_from_ckpt_path=assets/ckpt.bin run_mode=view
```

Sources: [README.md:107-117]()

### Using Jupyter Notebook

The repository includes a Jupyter notebook version of the training code which can be run in Google Colab:

- Access the notebook at: [https://colab.research.google.com/github/kscalelabs/ksim-gym/blob/master/train.ipynb](https://colab.research.google.com/github/kscalelabs/ksim-gym/blob/master/train.ipynb)

If working locally with the notebook, you can use pre-commit to clean notebooks before committing:

```bash
pip install pre-commit
pre-commit install
```

Sources: [README.md:24-26](), [README.md:119-124]()

## Troubleshooting

If you encounter issues:

1. Check the [KSim documentation](https://docs.kscale.dev/docs/ksim#/)
2. Ensure your GPU is properly detected by JAX
3. Verify you're using Python 3.11 or later
4. Check that your environment has all required dependencies
5. Reach out on the [KScale Discord](https://url.kscale.dev/discord) for help

Sources: [README.md:89-91]()

---

# Page: Training a Policy

# Training a Policy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [train.py](train.py)

</details>



This document provides a comprehensive guide to training a humanoid walking policy using K-Sim Gym. It covers the training process workflow, configuration options, and best practices for effective training. For information about monitoring training progress, see [Monitoring and Visualization](#4.2), and for deploying trained models, see [Converting and Deploying Models](#4.3).

## Overview of the Training Process

Training a policy in K-Sim Gym involves using Proximal Policy Optimization (PPO) to teach a humanoid robot to walk. The process is orchestrated by the `HumanoidWalkingTask` class, which manages the simulation environment, reward system, and neural network architecture.

```mermaid
flowchart TB
    subgraph "Training Process Flow"
        Start["Initialize Training
        Config & Environment"] --> Train["Train Policy
        (PPO Algorithm)"]
        Train -->|"Every n steps"| Evaluate["Evaluate Policy"]
        Evaluate -->|"Metrics & Videos"| Monitor["Monitor Progress
        (TensorBoard)"]
        Evaluate -->|"Performance metrics"| Curriculum["Update Curriculum
        Difficulty"]
        Curriculum --> Train
        Evaluate -->|"Every 60 seconds"| Save["Save Checkpoint"]
    end
```

Sources: [README.md:46-55](), [train.py:358-572]()

## Training Commands

To start training a policy, use the `train.py` script with the appropriate configuration:

```bash
# Basic training command with default settings
python -m train

# Training with custom parameters
python -m train max_steps=1000 num_envs=4096

# Continue training from a checkpoint
python -m train load_from_ckpt_path=humanoid_walking_task/run_1/checkpoints/ckpt.bin
```

Sources: [README.md:53-59]()

## Training System Architecture

The training system in K-Sim Gym follows an actor-critic architecture for reinforcement learning, specifically implementing PPO.

```mermaid
flowchart TB
    subgraph "Training System Components"
        Config["HumanoidWalkingTaskConfig"] --> Task["HumanoidWalkingTask"]
        Task --> Model["Model"]
        Model --> Actor["Actor Network"]
        Model --> Critic["Critic Network"]
        
        subgraph "Simulation Environment"
            Physics["Physics Model (MuJoCo)"]
            Rewards["Reward Components"]
            Observations["Observation System"]
            Terminations["Termination Conditions"]
            Curriculum["Curriculum Learning"]
        end
        
        Task --> Simulation["Simulation Environment"]
        Task --> PPO["PPO Algorithm"]
        
        Physics --> Observations
        Observations --> Actor
        Actor --> Actions["Action Distribution"]
        Actions --> Physics
        Physics --> Rewards
        Rewards --> PPO
        Observations --> Critic
        Critic --> ValueEst["Value Estimates"]
        ValueEst --> PPO
    end
```

Sources: [train.py:47-100](), [train.py:174-357](), [train.py:359-654]()

## Model Architecture

The policy model consists of two main components: an Actor network that outputs actions, and a Critic network that estimates value functions.

```mermaid
graph TB
    subgraph "Actor-Critic Architecture"
        direction TB
        Model["Model"] --> Actor["Actor Network"]
        Model --> Critic["Critic Network"]
        
        Actor --> A_Input["Input Projection
        (Linear)"]
        A_Input --> A_RNN["GRU Cells
        (Recurrent Layer)"]
        A_RNN --> A_Output["Output Projection
        (Linear)"]
        A_Output --> ActionDist["Mixture of Gaussians
        Distribution"]
        
        Critic --> C_Input["Input Projection
        (Linear)"]
        C_Input --> C_RNN["GRU Cells
        (Recurrent Layer)"]
        C_RNN --> C_Output["Output Projection
        (Linear)"]
        C_Output --> ValueEst["Value Estimate"]
    end
```

Sources: [train.py:174-319](), [train.py:321-357]()

## Training Configuration Options

The training process is controlled by the `HumanoidWalkingTaskConfig` class, which provides various configuration options:

| Category | Parameter | Default | Description |
|----------|-----------|---------|-------------|
| **Model Parameters** | `hidden_size` | 128 | Hidden dimension size for the neural networks |
| | `depth` | 5 | Number of GRU cells in the recurrent layers |
| | `num_mixtures` | 5 | Number of Gaussian mixtures for the actor distribution |
| | `var_scale` | 0.5 | Scale factor for action distribution variance |
| | `use_acc_gyro` | True | Whether to use IMU acceleration and gyroscope data |
| **Training Parameters** | `num_envs` | 2048 | Number of parallel environments for training |
| | `batch_size` | 256 | Batch size for optimization |
| | `rollout_length_seconds` | 8.0 | Duration of each rollout in seconds |
| | `learning_rate` | 3e-4 | Learning rate for the optimizer |
| | `adam_weight_decay` | 1e-5 | Weight decay for the Adam optimizer |
| **Curriculum Parameters** | `num_curriculum_levels` | 100 | Number of difficulty levels |
| | `increase_threshold` | 5.0 | Threshold to increase difficulty |
| | `decrease_threshold` | 1.0 | Threshold to decrease difficulty |
| | `min_level_steps` | 1 | Minimum steps before changing curriculum level |
| **Simulation Parameters** | `dt` | 0.002 | Simulation timestep in seconds |
| | `ctrl_dt` | 0.02 | Control timestep in seconds |
| | `action_latency_range` | (0.003, 0.01) | Range of action latency to simulate |
| | `drop_action_prob` | 0.05 | Probability of dropping an action |

You can override these parameters when launching training:

```bash
python -m train hidden_size=256 learning_rate=1e-4 num_envs=4096
```

Sources: [train.py:47-100](), [train.py:657-679]()

## Step-by-Step Training Workflow

### 1. Environment Initialization

When you start training, the system:
- Creates the MuJoCo simulation environment with the KBot humanoid model
- Initializes the reward system, observation space, and termination conditions
- Sets up the curriculum learning system
- Initializes the Actor-Critic model

Sources: [train.py:359-369](), [train.py:370-377]()

### 2. Training Loop

The training loop consists of these main steps:
1. Rolling out trajectories in parallel environments
2. Computing advantages using the critic network
3. Optimizing the policy using PPO
4. Updating the curriculum difficulty based on performance
5. Periodically saving checkpoints and logging metrics

Sources: [train.py:573-627](), [train.py:645-654]()

### 3. Observation System

The observation space includes various sensors and state information:

| Observation Type | Description |
|------------------|-------------|
| Joint Positions | Current angles of all robot joints |
| Joint Velocities | Angular velocities of all joints |
| Actuator Forces | Forces applied by actuators |
| Center of Mass | Information about the robot's center of mass |
| Base Position/Orientation | Position and orientation of the robot's base |
| Projected Gravity | Gravity vector projected in the robot's frame |
| IMU Data | Accelerometer and gyroscope readings |

Sources: [train.py:419-450](), [train.py:507-530](), [train.py:541-571]()

### 4. Reward System

The reward function is a combination of several components:

| Reward Component | Description |
|------------------|-------------|
| Forward Progress | Reward for moving forward |
| Upright Orientation | Reward for maintaining upright posture |
| Stay Alive | Reward for not terminating |
| Movement Penalties | Penalties for unnecessary movements |
| Posture Penalties | Penalties for poor posture (e.g., bent arms, straight legs) |

Sources: [train.py:455-475](), [train.py:102-171]()

### 5. Curriculum Learning

The training uses curriculum learning to gradually increase task difficulty:

```mermaid
flowchart LR
    subgraph "Curriculum Learning Process"
        Init["Initialize at
        Level 0"] --> Evaluate["Evaluate Agent
        Performance"]
        
        Evaluate -->|"Performance > increase_threshold"| Increase["Increase Level
        (Harder)"]
        Evaluate -->|"Performance < decrease_threshold"| Decrease["Decrease Level
        (Easier)"]
        
        Increase --> Train["Continue Training"]
        Decrease --> Train
        Train --> Evaluate
    end
```

The curriculum controls the maximum distance the robot is expected to walk before termination. As the robot performs better, the curriculum level increases, requiring the robot to walk farther.

Sources: [train.py:73-89](), [train.py:483-486]()

## Monitor Training Progress

To monitor your training progress:

1. Access TensorBoard logs during or after training:
```bash
tensorboard --logdir humanoid_walking_task
```

2. View training metrics including:
   - Reward components
   - Episode lengths
   - Curriculum level
   - Training videos

For more details on monitoring, see [Monitoring and Visualization](#4.2).

Sources: [README.md:60-63]()

## Visualize Trained Policy

To visualize your trained policy:

```bash
python -m train run_mode=view load_from_ckpt_path=humanoid_walking_task/run_<number>/checkpoints/ckpt.bin
```

This opens an interactive viewer where you can:
- Use the mouse to move the camera
- Hold Ctrl and double-click to select a body
- Left or right click to apply forces to a selected body

Sources: [README.md:64-69]()

## Best Practices for Training

1. **Hardware Requirements**: Use a GPU for faster training. An RTX 4090 can train a walking policy in approximately 30 minutes.

2. **Training Duration**: A basic walking behavior typically emerges within ~80 training steps.

3. **Configuration Tuning**:
   - Increase `num_envs` if you have sufficient GPU memory for faster training
   - Adjust `hidden_size` and `depth` to balance model capacity and training speed
   - Modify reward scales if the robot is focusing too much on one aspect of the task

4. **Continuing Training**: To continue training from a checkpoint:
   ```bash
   python -m train load_from_ckpt_path=humanoid_walking_task/run_<number>/checkpoints/ckpt.bin
   ```

5. **Physics Randomization**: The system automatically applies physics randomization to ensure robustness:
   - Joint friction variations
   - Mass variations
   - Joint damping randomization
   - Initial position randomization

Sources: [README.md:46-59](), [train.py:390-397]()

## Extending the Training System

To extend or customize the training system, you can modify the following aspects:

1. **Reward Components**: Add or modify rewards in the `get_rewards` method of `HumanoidWalkingTask`

2. **Observation Space**: Customize observations in the `get_observations` method

3. **Model Architecture**: Modify the `Actor` and `Critic` classes to experiment with different neural network architectures

4. **Curriculum**: Implement a custom curriculum by creating a new class that inherits from `ksim.Curriculum`

Sources: [train.py:455-475](), [train.py:419-450](), [train.py:174-319](), [train.py:483-486]()

## Next Steps

After successfully training a policy, you can:

1. Convert it to a K-Infer model for deployment (see [Converting and Deploying Models](#4.3))
2. Submit it to the leaderboard (see [Submitting to the Leaderboard](#4.4))
3. Deploy it on a real robot

Sources: [README.md:71-87]()

---

# Page: Monitoring and Visualization

# Monitoring and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [train.py](train.py)

</details>



This documentation provides detailed information on how to monitor training progress and visualize results in K-Sim Gym. Effective monitoring is essential for understanding model performance, identifying issues, and making informed decisions during training. For instructions on starting the training process, see [Training a Policy](#4.1), and for deployment visualization options, see [Converting and Deploying Models](#4.3).

## Overview of Monitoring and Visualization Tools

K-Sim Gym offers several tools for monitoring training progress and visualizing trained policies:

1. **TensorBoard**: Primary tool for real-time monitoring of training metrics and viewing videos
2. **Interactive Viewer**: For visualizing and testing trained policies with interactive controls
3. **K-Infer Simulator**: For visualizing converted models in a deployment-ready environment

The following diagram shows how these tools integrate into the K-Sim Gym workflow:

```mermaid
flowchart TD
    subgraph "Training Process"
        Train["Train Policy
        python -m train"]
        Ckpt["Checkpoint
        *.bin files"]
        Train --> |"Generates metrics
        and videos"| Ckpt
        Train --> |"Logs"| TBLogs["TensorBoard Logs
        humanoid_walking_task/"]
    end

    subgraph "Monitoring Tools"
        TB["TensorBoard
        tensorboard --logdir humanoid_walking_task"]
        IV["Interactive Viewer
        python -m train run_mode=view ..."]
        TBLogs --> TB
        Ckpt --> IV
    end

    subgraph "Deployment Process"
        Convert["Convert
        python -m convert *.bin *.kinfer"]
        KIS["K-Infer Simulator
        kinfer-sim *.kinfer kbot"]
        Ckpt --> Convert
        Convert --> KIS
    end

    class Train,Ckpt,Convert emphasis
    class TB,IV,KIS highlight
```

Sources: [README.md:52-63](), [README.md:64-69](), [README.md:101-105]()

## TensorBoard Integration

TensorBoard is the primary tool for monitoring training progress in K-Sim Gym. It provides real-time visualization of metrics, rewards, and sample videos of the robot's performance.

### Accessing TensorBoard

During training, a TensorBoard link is automatically provided in the terminal. You can also launch TensorBoard manually with:

```bash
tensorboard --logdir humanoid_walking_task
```

This command will display all your training runs in a unified dashboard.

### Key Metrics and Visualizations

TensorBoard in K-Sim Gym provides the following information:

| Category | Metrics | Description |
|----------|---------|-------------|
| Rewards | Total Reward | Combined reward value |
| | Component Rewards | Individual reward components (forward progress, upright orientation, etc.) |
| Training | Loss | Actor and critic loss values |
| | Policy Entropy | Measure of policy randomness |
| | Learning Rate | Current optimizer learning rate |
| Curriculum | Curriculum Level | Current difficulty level (0-100) |
| | Episode Length | Average episode duration |
| Videos | Environment Renders | Sample videos of the robot's performance |

```mermaid
graph TD
    subgraph "TensorBoard Data Flow"
        PPO["PPO Training Loop"] --> |"Generates"| Metrics["Training Metrics"]
        PPO --> |"Captures"| Videos["Environment Videos"]
        
        Metrics --> |"Writes to"| TBWriter["TensorBoard Writer"]
        Videos --> |"Writes to"| TBWriter
        
        TBWriter --> |"Stores in"| TBLogs["Log Directory
        humanoid_walking_task/run_<number>/"]
        
        TBLogs --> |"Read by"| TensorBoard["TensorBoard Server"]
        TensorBoard --> |"Displays"| Dashboard["Web Dashboard"]
    end
```

Sources: [README.md:52-63](), [train.py:657-679]()

### Interpreting TensorBoard Data

When monitoring your training, pay attention to these key indicators:

1. **Total Reward**: Should increase over time, indicating policy improvement
2. **Curriculum Level**: Progression through levels (0-100) indicates the agent's mastery of the task
3. **Component Rewards**: Monitor individual reward components to identify specific areas of improvement:
   - Forward progress reward
   - Upright orientation reward
   - Stay alive reward
   - Various penalties (joint acceleration, jerking, etc.)
4. **Videos**: Visual confirmation of the robot's behavior and stability

## Interactive Viewer

The interactive viewer allows you to visualize and test trained policies in a dynamic simulation environment.

### Launching the Interactive Viewer

To visualize a trained checkpoint in the interactive viewer:

```bash
python -m train run_mode=view load_from_ckpt_path=humanoid_walking_task/run_<number>/checkpoints/ckpt.bin
```

To visualize the latest state of your current training:

```bash
python -m train run_mode=view
```

### Viewer Controls

The interactive viewer provides the following controls:

| Control | Action |
|---------|--------|
| Mouse movement | Move camera around the scene |
| Ctrl + double-click | Select a body on the robot |
| Left-click on selected body | Apply force in positive direction |
| Right-click on selected body | Apply force in negative direction |

```mermaid
sequenceDiagram
    participant User
    participant Viewer as "Interactive Viewer"
    participant Model as "Trained Policy"
    participant Simulation as "MuJoCo Simulation"
    
    User->>Viewer: Launch with run_mode=view
    Viewer->>Model: Load checkpoint
    Viewer->>Simulation: Initialize environment
    loop Visualization
        Simulation->>Model: Get observations
        Model->>Simulation: Predict actions
        Simulation->>Viewer: Update state
        Viewer->>User: Render frame
        opt User Interaction
            User->>Viewer: Select body (Ctrl+double-click)
            User->>Viewer: Apply force (left/right click)
            Viewer->>Simulation: Add external force
        end
    end
```

Sources: [README.md:64-69](), [README.md:114-117]()

## K-Infer Simulator Visualization

After converting your trained model to the K-Infer format, you can visualize it in the K-Infer simulator environment, which provides a deployment-ready visualization.

### Visualizing with K-Infer Simulator

To visualize a converted model:

```bash
kinfer-sim <model_path>.kinfer kbot --start-height 1.2 --save-video video.mp4
```

The K-Infer simulator allows you to:

1. Test the converted model in a realistic simulation environment
2. Record videos of the model's performance
3. Evaluate the model's behavior before deployment to hardware

```mermaid
graph TD
    subgraph "K-Infer Visualization Flow"
        Ckpt["Checkpoint
        *.bin file"] --> |"Converted by
        python -m convert"| KInfer["K-Infer Model
        *.kinfer file"]
        
        KInfer --> |"Loaded by"| KISim["K-Infer Simulator
        kinfer-sim"]
        
        KISim --> |"Outputs"| Live["Live Visualization"]
        KISim --> |"Outputs"| Video["Saved Video
        video.mp4"]
    end
```

Sources: [README.md:70-81]()

## Comparing Visualization Methods

Each visualization method serves different purposes in the K-Sim Gym workflow:

| Tool | Purpose | Best Used For |
|------|---------|---------------|
| TensorBoard | Training monitoring | Tracking metrics, watching progress videos, comparing runs |
| Interactive Viewer | Policy testing and debugging | Testing robustness by applying external forces, observing detailed behaviors |
| K-Infer Simulator | Deployment validation | Validating converted models before hardware deployment |

## Best Practices

For effective monitoring and visualization:

1. **Regular TensorBoard Checking**: Monitor TensorBoard metrics every few minutes during early training
2. **Component Analysis**: Watch individual reward components to identify specific issues
3. **Curriculum Progression**: Ensure curriculum level increases steadily; stagnation may indicate learning problems
4. **Visual Validation**: Always validate metrics with visual observation of the policy behavior
5. **Force Testing**: Use the interactive viewer to apply forces to the robot to test its robustness
6. **Record Key Videos**: Save videos of significant breakthroughs or issues for documentation and comparison

```mermaid
graph TD
    subgraph "Monitoring Workflow"
        Start["Start Training"] --> Monitor["Monitor TensorBoard"]
        Monitor --> |"Issue detected"| Debug["Debug with Interactive Viewer"]
        Monitor --> |"Progress looks good"| Continue["Continue Training"]
        Debug --> |"Adjust parameters"| Restart["Restart Training"]
        Debug --> |"Fix identified"| Continue
        Continue --> |"Training complete"| Convert["Convert to K-Infer"]
        Convert --> |"Validate"| KISim["Visualize in K-Infer Simulator"]
        KISim --> |"Ready for deployment"| Deploy["Deploy to Hardware"]
    end
```

Sources: [README.md:52-63](), [README.md:64-69](), [README.md:70-81]()

---

# Page: Converting and Deploying Models

# Converting and Deploying Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README.md](README.md)
- [convert.py](convert.py)

</details>



This guide provides step-by-step instructions for converting trained K-Sim Gym checkpoints into deployable K-Infer models and deploying these models to either the K-Infer simulator or a real robot. For information about training a policy, see [Training a Policy](#4.1), and for information about monitoring the training process, see [Monitoring and Visualization](#4.2).

## Overview of the Conversion and Deployment Process

Converting a trained policy for deployment involves transforming the JAX model from a training checkpoint into an optimized format suitable for real-time control on robots.

```mermaid
flowchart LR
    subgraph "Conversion Process"
        direction TB
        Checkpoint["Checkpoint (.bin)"] --> ConvertScript["convert.py"]
        ConvertScript --> KInferModel["K-Infer Model (.kinfer)"]
    end

    subgraph "Deployment Options"
        KInferModel --> KInferSim["K-Infer Simulator"]
        KInferModel --> RealRobot["Real Robot"]
    end
```

Sources: [convert.py:1-104](), [README.md:71-87]()

## Converting Checkpoints to K-Infer Models

The conversion process extracts the policy from a trained checkpoint, converts it to ONNX format, and packages it as a K-Infer model that can be deployed on robots.

### How the Conversion Works

The conversion process involves these key steps:

1. Loading the trained policy from a checkpoint
2. Extracting the model's initial state function (`init_fn`)
3. Extracting the model's step function (`step_fn`)
4. Converting both functions to ONNX format
5. Packaging them with joint information into a K-Infer model

```mermaid
flowchart TB
    subgraph "Conversion Detail"
        CheckpointFile["Checkpoint File"] --> LoadTask["Load Task"]
        LoadTask --> ExtractModel["Extract Model"]
        ExtractModel --> CreateFunctions["Create Functions"]
        
        CreateFunctions --> InitFn["init_fn()"]
        CreateFunctions --> StepFn["step_fn()"]
        
        InitFn --> ConvertInitONNX["Convert to ONNX"]
        StepFn --> ConvertStepONNX["Convert to ONNX"]
        
        ConvertInitONNX --> PackModel["Pack Model"]
        ConvertStepONNX --> PackModel
        JointNames["Joint Names"] --> PackModel
        
        PackModel --> SaveModel["Save .kinfer File"]
    end
```

Sources: [convert.py:28-100]()

### Step Function Signature

The core of the converted model is the `step_fn` function, which processes sensor inputs to produce joint commands:

```mermaid
flowchart LR
    subgraph "Step Function Inputs"
        JointAngles["Joint Angles"]
        JointVelocities["Joint Angular Velocities"]
        ProjectedGravity["Projected Gravity"]
        Accelerometer["Accelerometer"]
        Gyroscope["Gyroscope"]
        Time["Time"]
        Carry["RNN State (Carry)"]
    end

    subgraph "Step Function"
        Process["Process Observations"]
    end

    subgraph "Step Function Outputs"
        Actions["Joint Commands"]
        NewCarry["Updated RNN State"]
    end

    JointAngles --> Process
    JointVelocities --> Process
    ProjectedGravity --> Process
    Accelerometer --> Process
    Gyroscope --> Process
    Time --> Process
    Carry --> Process

    Process --> Actions
    Process --> NewCarry
```

Sources: [convert.py:53-75]()

### Converting a Model

To convert a trained checkpoint to a K-Infer model, use the `convert.py` script:

```bash
python -m convert /path/to/ckpt.bin /path/to/output.kinfer
```

Example:
```bash
python -m convert humanoid_walking_task/run_42/checkpoints/ckpt.bin models/humanoid_model.kinfer
```

The script takes two required arguments:
1. `checkpoint_path`: Path to the checkpoint file (.bin) to convert
2. `output_path`: Path where the converted K-Infer model (.kinfer) should be saved

Sources: [convert.py:28-33](), [README.md:71-75]()

## Deploying Models

After converting your model, you can deploy it to either the K-Infer simulator or a real robot.

### Deployment with K-Infer Simulator

The K-Infer simulator allows you to test your model in a controlled environment before deploying to a real robot.

To visualize your converted model in the K-Infer simulator:

```bash
kinfer-sim /path/to/model.kinfer kbot --start-height 1.2 --save-video video.mp4
```

Example:
```bash
kinfer-sim models/humanoid_model.kinfer kbot --start-height 1.2 --save-video walking_demo.mp4
```

Arguments:
- First argument: Path to the K-Infer model file
- Second argument: Robot type (e.g., `kbot`)
- `--start-height`: Initial height to drop the robot from
- `--save-video`: Path to save a video recording of the simulation

The K-Infer simulator provides a 3D visualization of your model's performance, allowing you to identify any issues before deploying to a real robot.

Sources: [README.md:77-81]()

### Deploying to a Real Robot

To deploy your model to a real robot, you'll need to:

1. Create a K-Infer model as described above
2. Submit your model to the K-Scale leaderboard

```mermaid
flowchart LR
    subgraph "Real Robot Deployment Process"
        Model["K-Infer Model"] --> SubmitRepo["Submit to Repository"]
        SubmitRepo --> ShareDiscord["Share on Discord"]
        ShareDiscord --> KScaleTeam["K-Scale Team Evaluation"]
        KScaleTeam --> RobotDeployment["Deployment on Real Robot"]
        RobotDeployment --> Leaderboard["Add to Leaderboard"]
    end
```

For detailed instructions on submitting your model to the leaderboard, see [Submitting to the Leaderboard](#4.4).

Sources: [README.md:82-87]()

## Common Use Cases and Examples

Here are some common use cases for model conversion and deployment:

| Use Case | Command | Description |
|----------|---------|-------------|
| Basic Conversion | `python -m convert humanoid_walking_task/run_1/checkpoints/ckpt.bin models/model.kinfer` | Convert your latest checkpoint to a K-Infer model |
| Simulation Testing | `kinfer-sim models/model.kinfer kbot --start-height 1.2` | Test your model in the simulator |
| Record Demo Video | `kinfer-sim models/model.kinfer kbot --save-video demo.mp4` | Create a video of your model's performance |
| Alternative Visualization | `python -m train run_mode=view load_from_ckpt_path=humanoid_walking_task/run_1/checkpoints/ckpt.bin` | Visualize your model using the training environment viewer |

Sources: [README.md:77-117]()

## Troubleshooting

Here are some common issues that may arise during the conversion and deployment process:

| Issue | Possible Solution |
|-------|-------------------|
| FileNotFoundError | Ensure the checkpoint path is correct and the file exists |
| Model performs poorly in the simulator | Try a different checkpoint from your training run |
| Simulator crashes | Ensure your K-Infer installation is up to date |
| Unstable robot behavior | Consider additional training with adjustments to your reward function |

If you encounter issues not covered here, consult the [K-Sim documentation](https://docs.kscale.dev/docs/ksim#/) or reach out to the community on Discord.

Sources: [README.md:89-91]()

## Summary

Converting and deploying models in K-Sim Gym involves:

1. Training a policy to learn locomotion behavior
2. Converting the trained checkpoint to a K-Infer model
3. Testing the model in the K-Infer simulator
4. Optionally deploying to a real robot via the leaderboard submission process

This workflow enables efficient development and testing of robot control policies in simulation before real-world deployment.

Sources: [README.md:1-87](), [convert.py:1-104]()

---

# Page: Submitting to the Leaderboard

# Submitting to the Leaderboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose

This document provides step-by-step instructions for submitting your trained humanoid robot controller to the K-Scale Leaderboard. The leaderboard showcases successfully trained models that have been tested on real robots and allows you to compare your approach with others in the community. For information about training your policy, see [Training a Policy](#4.1), and for converting models for deployment, see [Converting and Deploying Models](#4.3).

## Submission Process Overview

```mermaid
flowchart LR
    subgraph "Local Development"
        Train["Train Policy"] --> Checkpoint["Trained Checkpoint"]
        Checkpoint --> Convert["Convert to K-Infer"]
        Convert --> Test["Test in K-Infer Simulator"]
        Test --> Record["Record Demo Video"]
    end

    subgraph "Submission"
        GitRepo["Push to GitHub Repository"] --> DiscordSubmit["Submit Link on Discord"]
        DiscordSubmit --> TeamEval["K-Scale Team Evaluation"]
        TeamEval --> RealRobot["Testing on Real Robot"]
        RealRobot --> Leaderboard["Addition to Leaderboard"]
    end

    Record --> GitRepo
```

Sources: [README.md:70-87]()

## Prerequisites for Submission

Before submitting to the leaderboard, ensure you have:

| Requirement | Description |
|-------------|-------------|
| Trained model | A successfully trained humanoid walking policy |
| Converted model | Model converted to K-Infer format (.kinfer file) |
| Demonstration video | Video of your model performing in simulation |
| Public GitHub repository | Repository containing your code and model |

Sources: [README.md:70-87]()

## Step-by-Step Submission Guide

### 1. Convert Your Trained Checkpoint

Convert your best performing checkpoint to a K-Infer model using the conversion tool:

```bash
python -m convert /path/to/ckpt.bin /path/to/model.kinfer
```

This converts your JAX model to a format that can be deployed on real robots.

Sources: [README.md:71-75]()

### 2. Validate Your Model in the Simulator

Before submission, it's essential to verify that your converted model performs well in the K-Infer simulator:

```mermaid
flowchart TB
    subgraph "Model Validation Process"
        ConvertedModel["Converted .kinfer Model"] --> KInferSim["Run in kinfer-sim"]
        KInferSim --> Performance["Assess Performance"]
        KInferSim --> RecordVideo["Record Demo Video"]
        Performance -- "Satisfactory" --> Submission["Proceed to Submission"]
        Performance -- "Unsatisfactory" --> Revise["Return to Training"]
        Revise --> ConvertedModel
    end
```

Run the model in the simulator and record a video demonstration:

```bash
kinfer-sim assets/model.kinfer kbot --start-height 1.2 --save-video video.mp4
```

Sources: [README.md:77-81]()

### 3. Prepare Your Repository

Your public GitHub repository should include:

1. Your trained K-Infer model (may require Git LFS for large files)
2. The recorded demonstration video
3. Any modifications you made to the training code
4. Documentation of your approach (optional but recommended)

```mermaid
graph TD
    subgraph "Repository Structure"
        Repo["GitHub Repository"] --> Code["Code"]
        Repo --> Assets["Assets"]
        Repo --> Docs["Documentation"]
        
        Code --> TrainingCode["Modified Training Code"]
        Code --> ConfigFiles["Configuration Files"]
        
        Assets --> Model["model.kinfer"]
        Assets --> Video["demonstration.mp4"]
        
        Docs --> Approach["Approach Description"]
        Docs --> Results["Training Results"]
    end
```

Sources: [README.md:82-85]()

### 4. Submit Your Model

The submission process involves:

1. Push your code, model, and video to your public GitHub repository
2. Join the [K-Scale Discord](https://url.kscale.dev/discord)
3. Post a message with a link to your repository in the "【🧠】submissions" channel
4. Wait for the K-Scale team to evaluate and test your model on a real robot

After successful testing on a real robot, your submission will be added to the [leaderboard](https://kscale.dev/benchmarks).

Sources: [README.md:83-87]()

## Evaluation Process

```mermaid
flowchart LR
    subgraph "Evaluation Pipeline"
        Submission["Discord Submission"] --> InitialReview["Initial Code Review"]
        InitialReview --> KInferTest["K-Infer Simulation Test"]
        KInferTest --> RobotTest["Physical Robot Test"]
        RobotTest --> Performance["Performance Measurement"]
        Performance --> Leaderboard["Leaderboard Addition"]
    end
```

The K-Scale team will:

1. Review your code and model
2. Test your model in their simulation environment
3. Deploy your model on a real robot
4. Measure performance metrics such as walking distance and stability
5. Add your submission to the leaderboard with appropriate ranking

Sources: [README.md:85-87]()

## Leaderboard Ranking

The leaderboard ranks submissions based on real-world performance metrics. While the exact evaluation criteria may evolve, they typically include:

- Forward walking speed
- Stability and robustness
- Energy efficiency
- Natural movement quality

## Tips for Successful Submissions

1. **Test thoroughly** before submission - ensure your model performs consistently in the simulator
2. **Keep your repository clean** and well-organized
3. **Document your approach** - describe any modifications or innovations
4. **Be patient** - testing on physical robots may take time
5. **Use Git LFS** for large model files

Sources: [README.md:82-87]()

## Troubleshooting

If you encounter issues during the submission process:

- Ensure your model file is properly committed (check Git LFS if needed)
- Verify that your repository is public and accessible
- Make sure your video demonstrates the performance clearly
- Reach out on the [K-Scale Discord](https://url.kscale.dev/discord) if you don't receive feedback after a few days

Sources: [README.md:89-91]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [train.py](train.py)

</details>



This document provides a guide to setting up and working with the development environment for K-Sim Gym. It covers dependency installation, development tools, code quality checks, and common development workflows. For information about using the training system itself, see [Training System](#2), and for details about model conversion and deployment, see [Model Conversion and Deployment](#3).

## Environment Setup

K-Sim Gym requires several dependencies for training, inference, and development. The project uses a standard Python environment with additional libraries for reinforcement learning, simulation, and model deployment.

### Required Dependencies

The project's dependencies are specified in `requirements.txt` and can be categorized as follows:

| Category | Dependencies |
| -------- | ------------ |
| Training | ksim, xax, mujoco-scenes |
| Inference | kinfer[jax] |
| Development | jupyter, ipykernel, pre-commit |

Sources: [requirements.txt:1-14]()

### Installation

The installation process is simplified through Make commands:

```bash
# Install runtime dependencies
make install

# Install development dependencies
make install-dev
```

These commands will install all the necessary packages to run and develop the codebase.

Sources: [Makefile:5-11]()

## Development Tools and Configuration

K-Sim Gym uses several tools to ensure code quality and maintainability.

### Code Quality Tools

```mermaid
flowchart LR
    subgraph "Code Quality Tools"
        Ruff["Ruff"] --> Formatting["Code Formatting"]
        Ruff --> Linting["Linting"]
        MyPy["MyPy"] --> TypeChecking["Type Checking"]
        PreCommit["Pre-commit Hooks"] --> AutomaticChecks["Automatic Code Checks"]
    end

    subgraph "File Types"
        PyFiles["Python Files (.py)"]
        ConfigFiles["Configuration Files (.toml)"]
        NotebookFiles["Jupyter Notebooks (.ipynb)"]
    end
    
    Formatting --> PyFiles
    Linting --> PyFiles
    TypeChecking --> PyFiles
    AutomaticChecks --> PyFiles
    AutomaticChecks --> ConfigFiles
    AutomaticChecks --> NotebookFiles
```

Sources: [Makefile:13-22](), [pyproject.toml:10-83]()

### Tool Configuration

The project uses `pyproject.toml` to configure code quality tools:

1. **MyPy** - Strict type checking with the following settings:
   - Disallow untyped definitions
   - Strict equality checking
   - Show error context and codes

2. **Ruff** - All-in-one linting and formatting tool:
   - Line length: 120 characters
   - Python target version: 3.10
   - Selected rule sets: ANN, D, E, F, G, I, N, PGH, PLC, PLE, PLR, PLW, W
   - Format with double quotes and Google-style docstrings

3. **Pytest** - Testing framework:
   - Configured to show test summary
   - Has markers for slow tests

Sources: [pyproject.toml:1-82]()

## Development Workflow

The development workflow for K-Sim Gym involves several common tasks that are streamlined using Make commands.

```mermaid
flowchart TD
    Start["Start Development"] --> Install["Install Dependencies
    make install
    make install-dev"]
    
    Install --> Development["Development Cycle"]
    
    subgraph "Development Cycle"
        direction LR
        Edit["Edit Code"] --> Format["Format Code
        make format"]
        Format --> Check["Static Checks
        make static-checks"]
        Check --> Test["Run Tests
        pytest"]
        Test --> Edit
    end
    
    Development --> Notebook["Use Jupyter Notebook
    make notebook"]
```

Sources: [Makefile:5-26]()

### Common Development Tasks

| Task | Command | Description |
| ---- | ------- | ----------- |
| Install dependencies | `make install` | Installs runtime dependencies |
| Install dev tools | `make install-dev` | Installs development dependencies |
| Format code | `make format` | Formats Python files using ruff |
| Run static checks | `make static-checks` | Runs ruff and mypy on Python files |
| Run Jupyter notebook | `make notebook` | Starts a Jupyter notebook server |

Sources: [Makefile:5-26]()

## Component Integration

The following diagram shows how the development environment components integrate with the K-Sim Gym system components:

```mermaid
flowchart TD
    subgraph "Development Environment"
        Make["Makefile Commands"] --> InstallCommand["make install
        make install-dev"]
        Make --> FormatCommand["make format"]
        Make --> CheckCommand["make static-checks"]
        Make --> NotebookCommand["make notebook"]
        
        DevTools["Development Tools"] --> Ruff["ruff"]
        DevTools --> MyPy["mypy"]
        DevTools --> Pytest["pytest"]
        DevTools --> Jupyter["jupyter"]
        
        Config["Tool Configuration"] --> PyProject["pyproject.toml"]
        Config --> Requirements["requirements.txt"]
    end
    
    subgraph "K-Sim Gym Components"
        Training["Training System
        (HumanoidWalkingTask)"] 
        Conversion["Conversion System"]
        Deployment["Deployment System"]
    end
    
    InstallCommand --> Training
    InstallCommand --> Conversion
    InstallCommand --> Deployment
    
    FormatCommand -.-> Training
    CheckCommand -.-> Training
    NotebookCommand -.-> Training
```

Sources: [Makefile:1-26](), [requirements.txt:1-14](), [train.py:1-680]()

## Code Structure and Tooling Relationships

The following diagram illustrates how the tools in the development environment interact with different parts of the codebase:

```mermaid
flowchart LR
    subgraph "Tools & Commands"
        MakeInstall["make install"]
        MakeFormat["make format"]
        MakeCheck["make static-checks"]
        MakeNotebook["make notebook"]
    end
    
    subgraph "Development Tools"
        Ruff["ruff"]
        MyPy["mypy"]
        Jupyter["jupyter"]
    end
    
    subgraph "Code Files"
        TrainPy["train.py"]
        OtherPy["Other .py files"]
        IPython["Notebooks (.ipynb)"]
    end
    
    MakeInstall --> Dependencies["Install Dependencies"]
    Dependencies --> TrainPy
    Dependencies --> OtherPy
    Dependencies --> IPython
    
    MakeFormat --> Ruff
    Ruff --> |"format"| TrainPy
    Ruff --> |"format"| OtherPy
    
    MakeCheck --> Ruff
    MakeCheck --> MyPy
    Ruff --> |"check"| TrainPy
    Ruff --> |"check"| OtherPy
    MyPy --> TrainPy
    MyPy --> OtherPy
    
    MakeNotebook --> Jupyter
    Jupyter --> IPython
```

Sources: [Makefile:1-26](), [pyproject.toml:1-82]()

## Common Development Scenarios

### Setting Up a New Development Environment

To set up a new development environment:

1. Clone the repository
2. Install dependencies with `make install`
3. Install development tools with `make install-dev`
4. Install pre-commit hooks (recommended for automatic checks)

### Making Code Changes

When making code changes:

1. Format your code with `make format`
2. Run static checks with `make static-checks`
3. Fix any issues identified by the tools
4. Run tests to ensure functionality works correctly

### Using Jupyter Notebooks

For interactive development and experimentation:

1. Run `make notebook` to start a Jupyter server
2. Open the notebook interface in your browser
3. Navigate to the notebook you want to work with

See [Using Jupyter Notebooks](#5.2) for more details on working with notebooks.

### Type Safety

K-Sim Gym uses type annotations extensively. The MyPy configuration in `pyproject.toml` is set to enforce strict type checking, which helps catch type-related errors early.

Sources: [pyproject.toml:10-42]()

### Formatting and Style Guidelines

The code follows a consistent style enforced by Ruff:
- 120 character line length
- Double quotes for strings
- Google-style docstrings
- Organized imports

Sources: [pyproject.toml:43-83]()

## Continuous Integration

The pre-commit hooks configuration helps ensure that code meets quality standards before being committed. These hooks automatically run the formatting and linting tools on changed files.

For more details on development tools and configuration, see [Development Tools and Configuration](#5.1).

Sources: [requirements.txt:12-14]()

---

# Page: Development Tools and Configuration

# Development Tools and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [pyproject.toml](pyproject.toml)

</details>



This page provides a comprehensive guide to the development tools, code quality standards, and configuration files used in the K-Sim Gym project. For information about using Jupyter notebooks for development, see [Using Jupyter Notebooks](#5.2).

## Overview

K-Sim Gym employs a standardized development environment with a collection of tools to ensure code quality, maintain consistency, and streamline the development workflow. This document covers the tools, their configuration, and how they integrate into the development process.

```mermaid
flowchart LR
    subgraph "Development Environment"
        Make["Makefile Commands"] --> Install["install/install-dev"]
        Make --> Format["format"]
        Make --> Check["static-checks"]
        Make --> Notebook["notebook"]
        
        PyProj["pyproject.toml"] --> Ruff["Ruff Configuration"]
        PyProj --> MyPy["MyPy Configuration"]
        PyProj --> PyTest["PyTest Configuration"]
        
        GitHub["GitHub Workflows"] --> CI["Continuous Integration"]
        CI --> TestJob["run-base-tests job"]
    end
    
    Developer["Developer"] -- "1. Clone repo" --> Repo["Repository"]
    Developer -- "2. Setup" --> Make
    Developer -- "3. Write Code" --> Code["Source Code"]
    Code -- "4. Check Quality" --> Format
    Code -- "5. Validate" --> Check
    Developer -- "6. PR" --> GitHub
```

Sources: [Makefile](), [.github/workflows/test.yml](), [pyproject.toml]()

## Development Setup

### Installation

The project provides two Makefile targets for setting up the development environment:

```bash
# Install production dependencies
make install

# Install development tools
make install-dev
```

These commands install the required dependencies and development tools, setting up a consistent development environment.

Sources: [Makefile:5-11]()

### Development Tools

The primary development tools used in K-Sim Gym are:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| ruff | Code linting and formatting | `pyproject.toml` |
| mypy | Static type checking | `pyproject.toml` |
| pytest | Unit testing | `pyproject.toml` |
| Jupyter | Interactive development | Started via `make notebook` |

Sources: [Makefile:9-10](), [Makefile:24-26](), [pyproject.toml:1-82]()

## Code Quality Standards

K-Sim Gym maintains code quality through a combination of linting, formatting, and type checking tools, all configured in `pyproject.toml`.

```mermaid
flowchart TD
    subgraph "Code Quality Pipeline"
        Code["Source Code"] --> Format["Code Formatting"]
        Code --> Lint["Code Linting"]
        Code --> TypeCheck["Type Checking"]
        
        Format --> Ruff["ruff format"]
        Lint --> RuffLint["ruff check"]
        TypeCheck --> MyPy["mypy"]
        
        Ruff --> FormatRules["Formatting Rules:
        - 120 character line length
        - Double quotes
        - Format docstring code"]
        
        RuffLint --> LintRules["Linting Rules:
        - Error checks (E)
        - Style guides (I, N)
        - Logic checks (PL*)
        - and more"]
        
        MyPy --> TypeRules["Type Rules:
        - Disallow untyped defs
        - Strict equality
        - Show error codes"]
    end
    
    Manual["Manual Check:
    make format
    make static-checks"] --> Code
    
    CI["CI Pipeline"] --> Code
```

Sources: [pyproject.toml:10-82](), [Makefile:13-22]()

### Code Formatting

The project uses ruff for code formatting with the following key configurations:

- 120 character line length
- Python 3.10+ compatibility
- Google-style docstrings
- Double quotes for strings

Formatting can be applied with:

```bash
make format
```

Sources: [Makefile:13-16](), [pyproject.toml:48-56]()

### Linting

Linting is handled by ruff with rules configured to enforce coding standards:

- Import sorting (`I`)
- Error checking (`E`, `F`)
- Naming conventions (`N`)
- Style guidelines (`PL*`)

The project specifically ignores certain rules for pragmatic development, such as some documentation requirements and complexity metrics.

Sources: [pyproject.toml:58-79]()

### Type Checking

Static type checking is performed with mypy, configured to:

- Disallow untyped function definitions
- Enforce strict equality
- Show detailed error context and codes
- Track incremental builds for performance

Third-party libraries without type annotations are explicitly allowed.

Sources: [pyproject.toml:10-42]()

## Continuous Integration

The repository uses GitHub Actions to run automatic checks on pull requests and pushes to the main branch.

```mermaid
flowchart TD
    subgraph "GitHub Actions Workflow"
        PR["Pull Request
        or Push to master"] --> Trigger["Trigger Workflow"]
        
        Trigger --> Job["run-base-tests Job"]
        
        Job --> Checkout["Checkout Repository"]
        Checkout --> SetupPy["Setup Python 3.12"]
        SetupPy --> Cache["Restore Dependency Cache"]
        Cache --> Install["Install Dependencies:
        make install
        make install-dev"]
        
        Install --> StaticChecks["Run Static Checks:
        make static-checks"]
        
        StaticChecks --> Success["Success/Failure Reported"]
        
        StaticChecks --> SaveCache["Save Cache
        (only on master branch)"]
    end
    
    Developer["Developer"] -- "Create PR" --> PR
    Success -- "Feedback" --> Developer
```

Sources: [.github/workflows/test.yml:1-62]()

The CI workflow:

1. Is triggered on push to master or pull request events
2. Uses concurrency controls to avoid redundant runs
3. Sets up Python 3.12
4. Leverages caching to speed up dependency installation
5. Runs the static checks via `make static-checks`
6. Reports results back to the PR

Sources: [.github/workflows/test.yml:3-61]()

## Project Configuration Files

The repository includes several configuration files that control different aspects of the development environment:

| File | Purpose |
|------|---------|
| `.gitignore` | Specifies files to exclude from version control |
| `pyproject.toml` | Configures Python tools (mypy, ruff, pytest) |
| `Makefile` | Defines common commands and workflows |
| `.github/workflows/test.yml` | Configures GitHub Actions CI |

### File Exclusions

The `.gitignore` file specifies patterns for files that should not be tracked by Git:

- Python bytecode and cache files (`*.py[oc]`, `__pycache__/`)
- Type checking cache (`.mypy_cache/`, `.ruff_cache/`)
- Jupyter notebook checkpoints (`.ipynb_checkpoints/`)
- Build artifacts (`build/`, `dist/`, `*.so`)
- Logs and rollout data (`rollouts/`)

Sources: [.gitignore:1-29]()

## Using the Makefile

The project's `Makefile` provides several useful commands to streamline development:

```bash
# Install dependencies
make install           # Install required packages
make install-dev       # Install development tools

# Code quality
make format            # Format code with ruff
make static-checks     # Run linting and type checking

# Development
make notebook          # Start Jupyter notebook server
```

These commands help maintain a consistent development workflow and reduce the barrier to following project standards.

Sources: [Makefile:1-27]()

## Best Practices

When contributing to K-Sim Gym, follow these best practices:

1. Run `make format` before committing changes to ensure consistent code style
2. Validate code with `make static-checks` to catch issues early
3. Use type annotations for all function definitions
4. Follow Google-style docstrings for documentation
5. Keep the CI pipeline green by addressing all static check issues
6. Use Jupyter notebooks for exploration but move production code to proper Python modules

This approach ensures that code contributions maintain the project's quality standards and remain maintainable.

Sources: [Makefile:13-22](), [pyproject.toml:10-82]()

---

# Page: Using Jupyter Notebooks

# Using Jupyter Notebooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [train.ipynb](train.ipynb)

</details>



K-Sim Gym provides Jupyter notebooks as an interactive alternative to the command-line interface for training humanoid robot controllers. This page explains how to set up and use the provided notebooks, with a focus on the `train.ipynb` notebook that implements the complete training workflow for humanoid walking policies. For information about the actual training process and algorithms, see [Training System](#2).

## Setting Up the Jupyter Environment

K-Sim Gym includes a Makefile target to easily launch a Jupyter notebook server:

```bash
make notebook
```

This command starts a Jupyter server that listens on all network interfaces (0.0.0.0) at port 8888, making it accessible both locally and remotely when needed.

Sources: [Makefile:24-26]()

Alternatively, you can run the notebooks in Google Colab, which provides GPU resources for training. The `train.ipynb` notebook is designed to work in Colab with minimal modifications.

## Structure of train.ipynb

The `train.ipynb` notebook provides a complete implementation for training a humanoid walking policy. Let's examine its structure:

```mermaid
flowchart TD
    subgraph "train.ipynb"
        Intro["Introduction"]
        Dependencies["Dependencies and Configuration"]
        Rewards["Custom Rewards"]
        Model["Actor-Critic Architecture"]
        Config["Task Configuration"]
        Task["HumanoidWalkingTask Implementation"]
        TensorBoard["TensorBoard Integration"]
        Experiment["Experiment Launch"]
    end
    
    Intro --> Dependencies
    Dependencies --> Rewards
    Rewards --> Model
    Model --> Config
    Config --> Task
    Task --> TensorBoard
    TensorBoard --> Experiment
```

Sources: [train.ipynb:1-904]()

### Introduction and Setup

The notebook begins with an introduction to the K-Scale Humanoid Benchmark and installs the necessary dependencies:

```python
!pip install ksim==0.1.2 xax==0.3.0 mujoco-scenes
```

It also configures the MuJoCo environment variable for proper rendering:

```python
%env MUJOCO_GL=egl
```

Sources: [train.ipynb:9-17](), [train.ipynb:44-47](), [train.ipynb:62-64]()

### Model Architecture

The notebook defines an Actor-Critic architecture with recurrent neural networks (GRUs):

1. The `Actor` class generates a mixture of Gaussians distribution over actions
2. The `Critic` class estimates the value function
3. The `Model` class combines both components

This architecture enables the agent to learn temporal patterns in the humanoid walking task.

Sources: [train.ipynb:246-428]()

### Task Configuration

The `HumanoidWalkingTaskConfig` dataclass extends the base `ksim.PPOConfig` and defines training parameters including:

- Model parameters (hidden size, depth, mixtures)
- Curriculum learning parameters
- Optimizer configuration

Sources: [train.ipynb:452-504]()

### Training Implementation

The `HumanoidWalkingTask` class implements the full reinforcement learning task:

- Physics model configuration
- Observation space definition
- Reward components
- Action sampling logic
- PPO training loop integration

Sources: [train.ipynb:528-823]()

## Training Workflow with Jupyter

The following diagram illustrates how the Jupyter notebook integrates with the K-Sim Gym training system:

```mermaid
flowchart TD
    subgraph "Jupyter Interface"
        NB["train.ipynb"]
        TB["TensorBoard Integration"]
    end
    
    subgraph "Training Process"
        Config["HumanoidWalkingTaskConfig"]
        Task["HumanoidWalkingTask"]
        PPO["PPO Training Loop"]
        Model["Actor-Critic Model"]
        Env["MuJoCo Environment"]
        Rewards["Custom Rewards"]
        Observations["Observation System"]
    end
    
    subgraph "Output"
        Ckpt["Model Checkpoints"]
        Metrics["Training Metrics"]
    end
    
    NB -->|"Configures"| Config
    NB -->|"Implements"| Task
    NB -->|"Monitors via"| TB
    
    Config --> Task
    Task --> PPO
    Task -->|"Defines"| Rewards
    Task -->|"Defines"| Observations
    Task -->|"Creates"| Model
    Task -->|"Configures"| Env
    
    PPO -->|"Trains"| Model
    PPO -->|"Interacts with"| Env
    PPO -->|"Generates"| Ckpt
    PPO -->|"Logs"| Metrics
    
    Metrics --> TB
```

Sources: [train.ipynb:528-823](), [train.ipynb:834-848](), [train.ipynb:879-902]()

## Working with TensorBoard

The notebook integrates TensorBoard for visualizing training metrics. It loads the TensorBoard extension and configures it to monitor the training directory:

```python
%load_ext tensorboard
%tensorboard --logdir humanoid_walking_task
```

After launching an experiment, wait approximately 5 minutes for the training to start before checking the metrics. You can click the reload button in TensorBoard or enable automatic reloading.

Sources: [train.ipynb:834-848]()

## Launching Training Experiments

The notebook provides a simple way to launch training experiments using the `HumanoidWalkingTask.launch()` method:

```python
HumanoidWalkingTask.launch(
    HumanoidWalkingTaskConfig(
        num_envs=2048,
        batch_size=256,
        # Other parameters...
    ),
    use_cli=False,
)
```

Setting `use_cli=False` ensures that the configuration is taken directly from the notebook rather than command-line arguments.

Sources: [train.ipynb:879-902]()

## Best Practices and Tips

When working with the Jupyter notebooks in K-Sim Gym, keep the following in mind:

1. **JIT Compilation Delays**: The first execution will trigger JAX's just-in-time compilation, which may appear to disconnect your notebook. Be patient during this initial compilation phase.

2. **Resource Requirements**: The default configuration (`num_envs=2048`) requires significant computational resources. Adjust these parameters based on your available hardware.

3. **Checkpointing Frequency**: By default, checkpoints are saved every 60 seconds. You can adjust this with the `save_every_n_seconds` parameter.

4. **Task Path Warning**: You may see a warning like "Could not resolve task path for task_name" which can be safely ignored in the notebook environment.

5. **Custom Rewards**: The notebook demonstrates how to create custom rewards (like `BentArmPenalty` and `StraightLegPenalty`) that you can use as templates for your own reward functions.

Sources: [train.ipynb:14-16](), [train.ipynb:153-222](), [train.ipynb:863-864](), [train.ipynb:899-900]()

## Notebook vs. Command-Line Interface

The following table compares using Jupyter notebooks versus the command-line interface:

| Feature | Jupyter Notebook | Command-Line Interface |
|---------|-----------------|------------------------|
| Interactivity | High - can modify and rerun cells | Low - requires editing files and rerunning |
| Visualization | Integrated (TensorBoard in-notebook) | Separate window/browser |
| Documentation | Markdown cells with explanations | Comments in code |
| Iteration Speed | Quick for parameter tuning | Better for production runs |
| Resource Monitoring | Can monitor in same interface | Requires separate tools |
| Version Control | Less convenient (JSON format) | More convenient (Python files) |

Sources: [train.ipynb:1-904]()

## From Notebook to Deployment

After successfully training a model in the notebook, you can convert the checkpoint to a deployable format using the conversion process described in [Converting Checkpoints to K-Infer](#3.1).

---

# Page: License and Attribution

# License and Attribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page details the licensing terms for K-Sim Gym, proper attribution requirements, and related intellectual property considerations. For information about setting up the development environment, see [Development Environment](#5).

## License Overview

K-Sim Gym is licensed under the MIT License, a permissive free software license that allows for extensive freedom to use, modify, and distribute the software while requiring minimal obligations from users.

```mermaid
flowchart TD
    subgraph "License Structure"
        MIT["MIT License"] --> Rights["User Rights"]
        MIT --> Conditions["Conditions"]
        MIT --> Disclaimer["Disclaimers"]
        
        Rights --> Use["Use"]
        Rights --> Modify["Modify"]
        Rights --> Distribute["Distribute"]
        Rights --> Sublicense["Sublicense"]
        Rights --> Sell["Sell"]
        
        Conditions --> Notice["Include License & Copyright Notice"]
        
        Disclaimer --> Warranty["No Warranty"]
        Disclaimer --> Liability["No Liability"]
    end
```

Sources: [LICENSE:1-21]()

### MIT License Terms

The MIT License grants you the following rights:

- Use the software for any purpose
- Modify the source code
- Distribute the original or modified code
- Include the code in commercial products
- Sublicense the code

The only condition is that you must include the original copyright notice and license text in all copies or substantial portions of the software.

The full text of the MIT License can be found in the [LICENSE]() file in the repository root.

Sources: [LICENSE:1-21]()

## Copyright Information

K-Sim Gym is copyrighted by K-Scale Labs. The copyright notice in the LICENSE file states:

```
Copyright (c) 2025 K-Scale Labs
```

Sources: [LICENSE:3]()

## Attribution Requirements

When using K-Sim Gym in your own projects, proper attribution is required as specified by the MIT License.

### Proper Attribution Guidelines

1. **Include the original license**: Keep the LICENSE file or include the license text in your documentation
2. **Preserve copyright notices**: Maintain the K-Scale Labs copyright notice
3. **Document usage**: Clearly indicate which portions of your project use K-Sim Gym

For academic or research usage, please cite K-Sim Gym as follows:

```
K-Scale Labs. (2023). K-Sim Gym: Train and deploy humanoid robot controllers in Python. GitHub repository. https://github.com/kscalelabs/ksim-gym
```

```mermaid
flowchart LR
    subgraph "Attribution Flow"
        Original["K-Sim Gym
        (MIT License)"] --> Derived["Your Project"]
        Derived --> Attribution["Required Attribution:
        - Include License
        - Preserve Copyright
        - Document Usage"]
    end
```

Sources: [LICENSE:1-21](), [README.md:1-4]()

## Submitting to the Leaderboard

When submitting models to the K-Scale Labs leaderboard, you maintain ownership of your models and implementations, but grant K-Scale Labs permission to run, evaluate, and showcase your models.

The submission process described in the README requires:

1. Training your model
2. Converting it to a K-Infer model
3. Committing the model and video to your repository
4. Making your repository public
5. Submitting a link to your repository through Discord

```mermaid
flowchart TD
    subgraph "Leaderboard Submission IP Flow"
        Train["Train Model"] --> Convert["Convert to K-Infer"]
        Convert --> Submit["Submit to Leaderboard"]
        Submit --> Evaluate["K-Scale Evaluation"]
        Evaluate --> Showcase["Leaderboard Display"]
        
        OwnerYou["Ownership: You"] --- Train
        OwnerYou --- Convert
        OwnerYou --- Submit
        
        PermissionKScale["Permission to Run: K-Scale"] --- Evaluate
        PermissionKScale --- Showcase
    end
```

Sources: [README.md:73-87]()

## Related Repositories and Components

K-Sim Gym is part of a larger ecosystem of tools developed by K-Scale Labs. The related components include:

- [K-Sim Examples](https://github.com/kscalelabs/ksim/tree/master/examples)
- [K-Bot Joystick](https://github.com/kscalelabs/kbot-joystick)

These related components may have their own licensing terms, so it's important to check their respective LICENSE files when using them in conjunction with K-Sim Gym.

Sources: [README.md:9-10]()

## Third-Party Dependencies

K-Sim Gym relies on several third-party libraries, such as JAX, MuJoCo, and TensorBoard, each with their own licenses. When using K-Sim Gym, you are also bound by the license terms of these dependencies.

Key dependencies include:

| Dependency | Purpose | License Type |
|------------|---------|--------------|
| JAX | Machine learning framework | Apache 2.0 |
| MuJoCo | Physics simulator | Apache 2.0 |
| TensorBoard | Visualization tool | Apache 2.0 |

While the K-Sim Gym code itself is MIT licensed, be aware that when you use the full system, you must comply with all the licenses of the included dependencies.

Sources: [README.md:44-45](), [README.md:61-63]()

## Using Pre-Commit for Contributions

If you're contributing to K-Sim Gym or creating a fork, it's recommended to use pre-commit hooks to ensure clean code submissions:

```bash
pip install pre-commit
pre-commit install
```

This helps maintain code quality and removes sensitive or unnecessary information from notebooks before committing.

Sources: [README.md:119-124]()

## Contact Information

For questions regarding licensing or attribution, the README suggests reaching out through:

- [K-Scale Discord](https://url.kscale.dev/discord)
- The documentation at [docs.kscale.dev](https://docs.kscale.dev/docs/quick-start#/)

Sources: [README.md:5-7](), [README.md:91]()
<!-- source: DeepWiki mcp.deepwiki.com · repo kscalelabs/ksim-gym · page 1 Overview · fetched 2026-12-07 -->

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


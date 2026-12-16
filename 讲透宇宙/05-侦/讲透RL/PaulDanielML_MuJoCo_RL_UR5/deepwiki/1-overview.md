<!-- source: DeepWiki mcp.deepwiki.com · repo PaulDanielML/MuJoCo_RL_UR5 · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



This page provides a high-level introduction to the MuJoCo_RL_UR5 repository, a reinforcement learning framework for robotic grasping using the Universal Robots UR5 arm in the MuJoCo physics simulation environment.

## Purpose and Scope

MuJoCo_RL_UR5 was developed to train reinforcement learning agents for robotic pick and place tasks using purely visual observations. The system is characterized by:

- Visual observations through RGB-D camera images
- Pixel-based action space for grasp point selection
- Binary reward structure (success/failure)
- Support for both online and offline reinforcement learning

This framework provides a complete pipeline from simulation environment setup to agent training and evaluation. For environment installation instructions, see [Environment Setup](#2).

Sources: [README.md:3-6]()

## System Architecture

The system follows a modular architecture with clear separation of concerns. The diagram below shows the primary components and their relationships:

**High-Level Architecture Overview**

```mermaid
graph TD
    subgraph "Core Components"
        GraspEnv["GraspEnv (Gym Environment)"]
        MJ_Controller["MJ_Controller (Robot Control)"]
    end

    subgraph "Agent Options"
        DQN["DQN Agent"]
        REINFORCE["REINFORCE Agent"]
        Multidiscrete["Multidiscrete Agent"]
    end

    subgraph "Neural Networks"
        RESNET["RESNET"]
        MULTIDISCRETE_RESNET["MULTIDISCRETE_RESNET"]
    end

    subgraph "MuJoCo Simulation"
        XML_Models["XML Robot Models"]
        MuJoCo_Engine["MuJoCo Physics Engine"]
    end

    subgraph "Offline Learning"
        DataGen["generate_data.py"]
        Dataset["Grasping Dataset"]
        Train["train.py"]
    end
    
    XML_Models --> MuJoCo_Engine
    MuJoCo_Engine --> MJ_Controller
    MJ_Controller --> GraspEnv
    GraspEnv --> DQN
    GraspEnv --> REINFORCE
    GraspEnv --> Multidiscrete
    RESNET --> DQN
    RESNET --> REINFORCE
    MULTIDISCRETE_RESNET --> Multidiscrete
    DQN --> DataGen
    REINFORCE --> DataGen
    Multidiscrete --> DataGen
    DataGen --> Dataset
    Dataset --> Train
```

Sources: [README.md:22-36]()

## Main Components

### 1. MJ_Controller

The `MJ_Controller` class provides low-level control of the UR5 robot in MuJoCo, serving as the interface between high-level commands and the simulation. It handles:

- Inverse kinematics for end-effector positioning
- Gripper control for grasping objects
- Image processing and coordinate transformations
- Point cloud generation from depth images

**MJ_Controller Key Operations**

```mermaid
graph TD
    subgraph "MJ_Controller"
        move_ee["move_ee(xyz)"]
        ik["ik(target_position)"]
        grasp["grasp()"]
        open_gripper["open_gripper()"]
        get_image["get_image_data()"]
        pixel_2_world["pixel_2_world(x, y, depth)"]
        world_2_pixel["world_2_pixel(xyz)"]
    end
    
    move_ee --> ik
    ik --> joint_target["move_group_to_joint_target()"]
    joint_target --> PID["PID Controllers"]
    PID --> Simulation["MuJoCo Simulation"]
    grasp --> Simulation
    open_gripper --> Simulation
    Simulation --> get_image
    pixel_2_world --> Transformation["3D Coordinate Transformation"]
    world_2_pixel --> Transformation
```

Sources: [README.md:25-28](), [README.md:82-91](), [README.md:112-118]()

### 2. GraspEnv

`GraspEnv` is a Gym-compatible environment that provides a reinforcement learning interface for the grasping task. It manages:

- State/observation space (RGB-D images)
- Action space (pixel coordinates for grasp points)
- Reward calculation (binary success/failure)
- Episode management (reset, step)

**GraspEnv Structure**

```mermaid
graph TD
    subgraph "GraspEnv"
        reset["reset()"]
        step["step(action)"]
        move_and_grasp["move_and_grasp(pixel_x, pixel_y)"]
    end
    
    Environment["External RL Environment"] --> action["Action (x, y coordinates)"]
    action --> step
    step --> move_and_grasp
    move_and_grasp --> MJ_Controller["MJ_Controller.move_ee()"]
    move_and_grasp --> MJ_Controller2["MJ_Controller.grasp()"]
    MJ_Controller --> success_check["Check grasp success"]
    MJ_Controller2 --> success_check
    success_check --> reward["Calculate reward (0 or 1)"]
    reward --> observation["Generate observation (RGB-D)"]
    observation --> Environment
    
    reset --> shuffle["Shuffle objects"]
    shuffle --> initial_obs["Generate initial observation"]
    initial_obs --> Environment
```

Sources: [README.md:29-31](), [README.md:62-74]()

### 3. Neural Network Architectures

The system implements advanced neural network architectures for processing visual inputs and predicting grasp success:

- `RESNET`: Residual network architecture for processing RGB-D images
- `MULTIDISCRETE_RESNET`: Extended architecture for multi-discrete action spaces that include rotation

These networks transform visual observations into action probabilities or Q-values to guide the grasping policy.

Sources: [README.md:66]()

### 4. Reinforcement Learning Agents

The repository provides multiple agent implementations:

- **DQN Agent**: Deep Q-Network implementation for pixel-wise grasp success prediction
- **REINFORCE Agent**: Policy gradient implementation
- **Multidiscrete Agent**: Handles expanded action space including rotation

Each agent interacts with the `GraspEnv`, receiving RGB-D observations and selecting actions (pixel coordinates) to maximize grasp success.

**Agent-Environment Interaction**

```mermaid
graph LR
    subgraph "Reinforcement Learning Loop"
        Agent["RL Agent (DQN/REINFORCE)"]
        Env["GraspEnv"]
        Network["Neural Network (RESNET)"]
    end
    
    Agent -- "Select action (x,y)" --> Env
    Env -- "Execute grasp" --> Robot["MJ_Controller"]
    Robot -- "Success/Failure" --> Env
    Env -- "Reward (0/1)" --> Agent
    Env -- "RGB-D Observation" --> Agent
    Agent -- "Process observation" --> Network
    Network -- "Action values/probabilities" --> Agent
```

Sources: [README.md:66-67](), [README.md:62-74]()

### 5. Offline Reinforcement Learning

The repository includes a complete pipeline for offline reinforcement learning:

- **Data Generation**: Scripts to generate and collect grasp attempts
- **Dataset Management**: Filtering and organizing transition data
- **Offline Training**: Learning from pre-collected datasets

This approach allows training agents without continuous interaction with the simulation, which can be more efficient for large-scale learning.

**Offline RL Pipeline**

```mermaid
graph TD
    subgraph "Offline RL Process"
        generate["generate_data.py"]
        extract["extract_positives.py"]
        unite["unite_data.py"]
        dataset["Grasping_Dataset"]
        train["train.py"]
        evaluate["Model Evaluation"]
    end
    
    generate -- "Generate transitions" --> raw["Raw (s,a,r) Data"]
    raw -- "Filter successful grasps" --> extract
    extract -- "Positive transitions" --> unite
    raw -- "All transitions" --> unite
    unite -- "Combined dataset" --> dataset
    dataset -- "Training data" --> train
    train -- "Trained model" --> evaluate
    evaluate -- "Performance metrics" --> feedback["Update model/hyperparameters"]
    feedback --> train
```

Sources: [README.md:96-97]()

## Key Features and Capabilities

| Feature | Description |
|---------|-------------|
| **Visual Observations** | RGB-D images used as state representation instead of traditional state vectors |
| **Pixel-wise Actions** | Agents learn to select pixel coordinates corresponding to grasp points |
| **Multi-discrete Action Space** | Support for extended action space including rotation angle for grasping |
| **Binary Rewards** | Simple success/failure reward structure to guide learning |
| **Object Randomization** | Objects shuffled between episodes to improve generalization |
| **Point Cloud Generation** | Conversion between pixel coordinates and 3D world coordinates |
| **Image Normalization** | Tools for normalizing visual inputs to improve learning stability |
| **Grasp Recording** | Ability to capture successful grasps for quality control |
| **Joint Plotting** | Diagnostic tools for analyzing joint trajectories |

Sources: [README.md:93-123]()

## Recent Developments

The repository has gone through several iterations of improvements:

1. **Offline RL**: Added capabilities for generating datasets and training from offline data
2. **New Gripper Model**: Implemented a less bulky 2-finger gripper for better grasping
3. **Image Normalization**: Added tools for normalizing visual inputs
4. **Object Shuffling**: Enhanced randomization during environment resets
5. **Multi-discrete Action Space**: Extended to include rotation as part of the action

Sources: [README.md:14-20](), [README.md:96-123]()

## System Requirements

The system requires:
- MuJoCo physics engine (with valid license)
- Python environment with dependencies listed in requirements.txt
- Support packages: mujoco-py, simple-pid, ikpy

For detailed installation instructions, see [Environment Setup](#2).

Sources: [README.md:39-56]()

---


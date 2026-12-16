# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Introduction to RLBench

RLBench is a large-scale benchmark and learning environment designed for vision-guided manipulation research. It facilitates research in several areas including reinforcement learning, imitation learning, multi-task learning, geometric computer vision, and particularly few-shot learning.

The system provides a comprehensive framework built around CoppeliaSim (formerly V-REP) and PyRep for robotics simulation, featuring over 100 predefined manipulation tasks with tools for creating new tasks, generating datasets, and collecting demonstrations.

Sources: [README.md:5-9]()

## System Architecture

### High-Level Components

The following diagram illustrates the primary components of RLBench and their relationships:

```mermaid
graph TD
    subgraph "User Interface"
        User["User/Client"]
    end
    
    subgraph "Core System"
        Environment["Environment"]
        TaskEnvironment["TaskEnvironment"]
        Scene["Scene"]
        Task["Task"]
        ObsConfig["ObservationConfig"]
        ActionMode["ActionMode"]
    end
    
    subgraph "Simulation"
        PyRep["PyRep"]
        CoppeliaSim["CoppeliaSim"]
    end
    
    subgraph "Robot"
        Arm["Robot Arm"]
        Gripper["Gripper"]
    end
    
    User --> |"uses"| Environment
    Environment --> |"instantiates"| TaskEnvironment
    Environment --> |"configures"| ObsConfig
    Environment --> |"configures"| ActionMode
    Environment --> |"launches"| PyRep
    TaskEnvironment --> |"loads"| Task
    TaskEnvironment --> |"manages"| Scene
    Scene --> |"interfaces with"| PyRep
    PyRep --> |"controls"| CoppeliaSim
    PyRep --> |"manipulates"| Arm
    PyRep --> |"manipulates"| Gripper
    Task --> |"uses"| Scene
```

Sources: [README.md:5-9]()

### Core Component Relationships

The following diagram shows the relationship between the main classes in RLBench:

```mermaid
classDiagram
    class Environment {
        -PyRep _pyrep
        -Robot _robot
        -Scene _scene
        -ActionMode _action_mode
        -ObservationConfig _obs_config
        +launch()
        +shutdown()
        +get_task()
    }
    
    class TaskEnvironment {
        -PyRep pyrep
        -Robot robot
        -Scene scene
        -Task task
        -ActionMode action_mode
        +reset()
        +step(action)
        +get_demos()
    }
    
    class Task {
        +init_task()
        +init_episode(index)
        +variation_count()
        +success()
        +register_success_conditions()
        +register_graspable_objects()
    }
    
    class Observation {
        +joint_positions
        +joint_velocities
        +gripper_open
        +camera_images
        +get_low_dim_data()
    }
    
    class ActionMode {
        +arm_action_mode
        +gripper_action_mode
        +action(scene, action)
        +action_shape(scene)
    }
    
    Environment --> TaskEnvironment: creates
    Environment --> ActionMode: configures
    TaskEnvironment --> Task: loads
    TaskEnvironment --> ActionMode: uses
    Scene --> Observation: generates
```

Sources: [README.md:63-85]()

## Key Use Cases

RLBench supports several research areas through specialized interfaces and task organization:

### Few-Shot Learning and Meta Learning

RLBench provides predefined task sets (FS10_V1, FS25_V1, FS50_V1, FS95_V1) with training and test tasks. Each set contains X training tasks and 5 test tasks, where X can be 10, 25, 50, or 95.

```python
from rlbench.tasks import FS10_V1

train_tasks = FS10_V1['train']  # 10 training tasks
test_tasks = FS10_V1['test']    # 5 test tasks
```

Sources: [README.md:146-173]()

### Reinforcement Learning

The environment supports standard reinforcement learning approaches with customizable observation and action spaces.

Sources: [README.md:177-201]()

### Sim-to-Real Transfer

Domain randomization capabilities facilitate sim-to-real transfer research by randomizing visual properties, textures, lighting, and camera parameters.

Sources: [README.md:204-234]()

### Imitation Learning

The system provides tools for generating and using demonstrations that can be leveraged for behavioral cloning or other imitation learning approaches.

Sources: [README.md:236-269]()

### Multi-Task Learning

Like the few-shot learning sets, RLBench offers multi-task learning sets (MT15_V1, MT30_V1, MT55_V1, MT100_V1) containing X training tasks, where X can be 15, 30, 55, or 100.

Sources: [README.md:273-301]()

## Task System

The task system is a core component of RLBench, organizing over 100 manipulation tasks into meaningful sets.

### Task Organization

```mermaid
graph TD
    subgraph "Task Organization"
        TS["Task Sets"]
        FSSETS["Few-Shot Learning Sets"]
        MTSETS["Multi-Task Learning Sets"]
    end
    
    FSSETS --> FS10["FS10_V1"]
    FSSETS --> FS25["FS25_V1"]
    FSSETS --> FS50["FS50_V1"]
    FSSETS --> FS95["FS95_V1"]
    
    MTSETS --> MT15["MT15_V1"]
    MTSETS --> MT30["MT30_V1"]
    MTSETS --> MT55["MT55_V1"]
    MTSETS --> MT100["MT100_V1"]
    
    FS10 --> |"train"| TASKS1["10 Training Tasks"]
    FS10 --> |"test"| TASKS2["5 Test Tasks"]
    MT15 --> TASKS3["15 Training Tasks"]
    
    TASKS1 --> T1["e.g., ReachTarget"]
    TASKS1 --> T2["e.g., StackBlocks"]
    TASKS1 --> T3["e.g., OpenDrawer"]
```

Sources: [README.md:146-173](), [README.md:273-301]()

### Task Implementation

Each task in RLBench consists of two components:

1. A Python implementation file that defines task behavior, success criteria, and variations
2. A `.ttm` model file that contains the scene objects and demonstration waypoints

Task implementations inherit from the base Task class and define specific behaviors for each manipulation scenario.

Sources: [README.md:373-385]()

## Action System

The action system in RLBench determines how commands are sent to the robot arm and gripper.

```mermaid
classDiagram
    class ActionMode {
        +action(scene, action)
        +action_shape(scene)
        +action_bounds()
    }
    
    class ArmActionMode {
        +action(scene, action)
        +action_shape(scene)
    }
    
    class GripperActionMode {
        +action(scene, action)
        +action_shape(scene)
    }
    
    class MoveArmThenGripper {
        -arm_action_mode
        -gripper_action_mode
        +action(scene, action)
    }
    
    class JointVelocity {
        +action(scene, action)
    }
    
    class JointPosition {
        +action(scene, action)
    }
    
    class EndEffectorPoseViaPlanning {
        +action(scene, action)
    }
    
    class Discrete {
        +action(scene, action)
    }
    
    ActionMode <|-- MoveArmThenGripper
    ArmActionMode <|-- JointVelocity
    ArmActionMode <|-- JointPosition
    ArmActionMode <|-- EndEffectorPoseViaPlanning
    GripperActionMode <|-- Discrete
    MoveArmThenGripper --> ArmActionMode: uses
    MoveArmThenGripper --> GripperActionMode: uses
```

Sources: [README.md:152-156](), [README.md:181-185]()

## Observation System

The observation system defines what information is captured from the simulation environment.

```mermaid
classDiagram
    class ObservationConfig {
        +left_shoulder_camera
        +right_shoulder_camera
        +wrist_camera
        +overhead_camera
        +front_camera
        +joint_velocities
        +joint_positions
        +gripper_open
        +set_all(value)
        +set_all_high_dim(value)
        +set_all_low_dim(value)
    }
    
    class CameraConfig {
        +rgb
        +depth
        +point_cloud
        +mask
        +image_size
        +set_all(value)
    }
    
    class Observation {
        +left_shoulder_rgb
        +left_shoulder_depth
        +wrist_rgb
        +joint_positions
        +joint_velocities
        +gripper_open
        +task_low_dim_state
        +get_low_dim_data()
    }
    
    ObservationConfig "1" --> "5" CameraConfig: contains
    ObservationConfig --> Observation: configures
    Scene --> Observation: generates
```

Sources: [README.md:387-404]()

## Integration with Other Systems

RLBench integrates with common reinforcement learning frameworks, particularly the Gymnasium (formerly Gym) API, allowing researchers to use familiar interfaces.

| Integration | Description |
|-------------|-------------|
| Gymnasium API | Allows using RLBench tasks as standard gym environments |
| Custom Robots | Support for different robot arms (Franka, Mico, Jaco, Sawyer, UR5) |
| PyRep | Direct interface to CoppeliaSim simulation engine |
| Domain Randomization | Visual and physical randomization for sim-to-real research |

Sources: [README.md:302-331](), [README.md:333-363]()

## Available Tools

RLBench includes several utility tools to support research workflows:

1. **Task Builder**: Interface for creating new tasks
2. **Dataset Generator**: Tool for generating datasets from task demonstrations
3. **Cinematic Recorder**: Utility for creating videos of task demonstrations

Sources: [README.md:372-385]()

## Related Wiki Pages

For more detailed information about specific aspects of RLBench, refer to these dedicated pages:

- [Installation](#1.1): Setup guide and requirements
- [Getting Started](#1.2): Basic usage examples and patterns
- [Repository Structure](#1.3): Organization of the codebase
- [Tasks](#3): Detailed explanation of the task system
- [Observation System](#4): In-depth coverage of observations
- [Action Modes](#5): Details on controlling the robot
- [Tools](#7): Guides for using the included utilities

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.py](setup.py)
- [tests/unit/test_environment.py](tests/unit/test_environment.py)

</details>



This page provides detailed instructions for installing RLBench, a large-scale benchmark and learning environment for vision-guided manipulation research. RLBench is built on top of CoppeliaSim and PyRep, so we'll need to install those components first. For getting started with using RLBench after installation, see [Getting Started](#1.2).

## System Overview

RLBench consists of three primary components that need to be properly installed:

```mermaid
flowchart TD
    subgraph "RLBench System"
        RL["RLBench Package"]
        PR["PyRep"]
        CS["CoppeliaSim"]
    end
    
    RL --> PR
    PR --> CS
    
    U["User Code"] --> RL
```

Sources: [README.md:61-84]()

## Prerequisites

Before installing RLBench, ensure your system meets the following requirements:

- **Operating System**: Linux (Ubuntu 20.04 recommended)
- **Python**: Python 3.6 or higher
- **Graphics**: A graphics card with OpenGL support for rendering (headless GPU setup is also supported)

## Installation Process

The installation consists of three main steps:

```mermaid
flowchart LR
    A["1. Install CoppeliaSim"] --> B["2. Configure Environment Variables"]
    B --> C["3. Install RLBench"]
    
    subgraph "Optional Components"
        D["Install Gymnasium for Gym API"]
    end
    
    C --> D
```

Sources: [README.md:61-84]()

### 1. Installing CoppeliaSim

CoppeliaSim (formerly V-REP) is the simulation environment that RLBench uses. Install version 4.1.0:

```bash
# Download CoppeliaSim Edu v4.1.0
wget https://downloads.coppeliarobotics.com/V4_1_0/CoppeliaSim_Edu_V4_1_0_Ubuntu20_04.tar.xz

# Create installation directory and extract
mkdir -p $HOME/CoppeliaSim
tar -xf CoppeliaSim_Edu_V4_1_0_Ubuntu20_04.tar.xz -C $HOME/CoppeliaSim --strip-components 1

# Clean up downloaded archive
rm -rf CoppeliaSim_Edu_V4_1_0_Ubuntu20_04.tar.xz
```

Sources: [README.md:68-76]()

### 2. Setting Environment Variables

Set up the necessary environment variables for CoppeliaSim:

```bash
# Add these to your ~/.bashrc file for persistent configuration
echo 'export COPPELIASIM_ROOT=$HOME/CoppeliaSim' >> ~/.bashrc
echo 'export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:$COPPELIASIM_ROOT' >> ~/.bashrc
echo 'export QT_QPA_PLATFORM_PLUGIN_PATH=$COPPELIASIM_ROOT' >> ~/.bashrc

# Apply the changes to current session
source ~/.bashrc
```

Sources: [README.md:69-72]()

### 3. Installing RLBench

You can install RLBench directly from GitHub using pip:

```bash
pip install git+https://github.com/stepjam/RLBench.git
```

This will automatically install all required dependencies including PyRep.

Sources: [README.md:80-82](), [setup.py:35-55]()

## RLBench Dependencies

The following diagram shows the dependency structure of RLBench:

```mermaid
flowchart TD
    subgraph "RLBench Package Dependencies"
        RLB["rlbench"]
        PYREP["pyrep (from GitHub)"]
        NP["numpy"]
        PIL["Pillow"]
        PYQ["pyquaternion"]
        SCP["scipy"]
        NAT["natsort"]
    end
    
    subgraph "Optional Dependencies"
        GYM["gymnasium (for Gym API)"]
        PT["pytest (for development)"]
    end
    
    RLB --> PYREP
    RLB --> NP
    RLB --> PIL
    RLB --> PYQ
    RLB --> SCP
    RLB --> NAT
    RLB -.-> GYM
    RLB -.-> PT
```

Sources: [setup.py:26-47]()

## Installation Options

### Installing Optional Components

To install RLBench with Gymnasium support for the Gym API:

```bash
pip install "git+https://github.com/stepjam/RLBench.git#egg=rlbench[gym]"
```

To install with development tools:

```bash
pip install "git+https://github.com/stepjam/RLBench.git#egg=rlbench[dev]"
```

To install with both:

```bash
pip install "git+https://github.com/stepjam/RLBench.git#egg=rlbench[gym,dev]"
```

Sources: [setup.py:44-47]()

## Verifying Installation

After installation, you can verify that RLBench is working correctly by running a simple example:

```python
import numpy as np
from rlbench.environment import Environment
from rlbench.action_modes.action_mode import MoveArmThenGripper
from rlbench.action_modes.arm_action_modes import JointVelocity
from rlbench.action_modes.gripper_action_modes import Discrete
from rlbench.tasks import ReachTarget

# Initialize action mode
action_mode = MoveArmThenGripper(
    arm_action_mode=JointVelocity(),
    gripper_action_mode=Discrete()
)

# Create and launch environment
env = Environment(action_mode)
env.launch()

# Load a task
task = env.get_task(ReachTarget)

# Reset the task and get initial observations
descriptions, obs = task.reset()

# Take a random action
obs, reward, terminate = task.step(np.random.normal(size=env.action_shape))

# Cleanup
env.shutdown()
```

Sources: [README.md:180-197](), [tests/unit/test_environment.py:19-75]()

## Running Headless

For running RLBench on machines without a display (e.g., cloud servers, compute clusters), follow these steps:

### Initial Setup (One-time)

```bash
# Configure X server
sudo nvidia-xconfig -a --use-display-device=None --virtual=1280x1024
echo -e 'Section "ServerFlags"\n\tOption "MaxClients" "2048"\nEndSection\n' \
    | sudo tee /etc/X11/xorg.conf.d/99-maxclients.conf
```

### Running X Server

```bash
# Start X server in the background
sudo nohup X :99 & disown

# Test with glxgears
DISPLAY=:99 glxgears

# For specific GPU (if you have multiple)
DISPLAY=:99.<gpu_id> glxgears
```

### Running Without Sudo

To run X server without sudo privileges:

```bash
# Edit /etc/X11/Xwrapper.config
# Replace 'allowed_users=console' with:
allowed_users=anybody
needs_root_rights=yes
```

Sources: [README.md:87-137]()

## Troubleshooting

### Common Issues

1. **Environment variable not set correctly**
   - Ensure that COPPELIASIM_ROOT, LD_LIBRARY_PATH, and QT_QPA_PLATFORM_PLUGIN_PATH are set correctly
   - Verify with `echo $COPPELIASIM_ROOT` and other variables

2. **PyRep installation failing**
   - Make sure CoppeliaSim is installed before installing PyRep
   - Check if environment variables are set correctly

3. **Display issues with headless setup**
   - Ensure X server is running with `ps aux | grep X`
   - Set DISPLAY environment variable before running RLBench: `export DISPLAY=:99`

4. **CoppeliaSim version mismatch**
   - Ensure you're using CoppeliaSim v4.1.0 specifically, as other versions may not be compatible

Sources: [README.md:87-137]()

## Integration with External Frameworks

After installing RLBench, you can integrate it with other frameworks:

### Gymnasium Integration

RLBench provides a Gym-compatible interface. Install with the gym extra:

```bash
pip install "git+https://github.com/stepjam/RLBench.git#egg=rlbench[gym]"
```

Basic Gym usage:

```python
import gym
import rlbench

# Create a gym environment for a specific task
env = gym.make('reach_target-state-v0')  # For state observations
# env = gym.make('reach_target-vision-v0')  # For vision observations

obs = env.reset()
for _ in range(100):
    action = env.action_space.sample()
    obs, reward, done, info = env.step(action)
    if done:
        obs = env.reset()

env.close()
```

Sources: [README.md:302-329](), [setup.py:44-47]()

## Next Steps

After successfully installing RLBench, you may want to:

1. Learn about the basic usage patterns in the [Getting Started](#1.2) guide
2. Understand the different action modes available in the [Action Mode System](#5.1)
3. Explore the various built-in tasks in the [Tasks](#3) section
4. Learn how to create your own tasks in the [Task System](#3.1) section

Sources: [README.md:11-28]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [rlbench/environment.py](rlbench/environment.py)

</details>



This guide provides a comprehensive overview of how to begin using RLBench, a vision-guided manipulation research benchmark and learning environment. It covers the essential components, initialization, and basic usage patterns to help you start working with the framework. For installation instructions, see [Installation](#1.1). For a detailed explanation of the repository structure, see [Repository Structure](#1.3).

## Basic System Architecture

Before diving into code, it's helpful to understand the high-level architecture of RLBench and how the main components interact:

```mermaid
graph TD
    subgraph "User Interface"
        APP["User Application"]
    end
    
    subgraph "RLBench"
        ENV["Environment"]
        TE["TaskEnvironment"]
        TASK["Task"]
        SCENE["Scene"]
        ROBOT["Robot"]
        ACT["ActionMode"]
        OBS["ObservationConfig"]
    end
    
    subgraph "Simulation"
        PYREP["PyRep"]
        CSIM["CoppeliaSim"]
    end
    
    APP --> |"instantiates"| ENV
    ENV --> |"creates"| TE
    ENV --> |"initializes"| SCENE
    ENV --> |"configures"| ROBOT
    ENV --> |"uses"| ACT
    ENV --> |"uses"| OBS
    TE --> |"loads"| TASK
    SCENE --> |"controls"| PYREP
    PYREP --> |"interfaces with"| CSIM
```

Sources: [rlbench/environment.py:27-205](), [README.md:139-341]()

## Creating and Launching an Environment

The first step in using RLBench is to create an `Environment` object and launch the simulation:

```mermaid
sequenceDiagram
    participant U as "User Code"
    participant E as "Environment"
    participant P as "PyRep"
    participant R as "Robot"
    participant S as "Scene"
    
    U->>E: "Create Environment(action_mode, obs_config)"
    U->>E: "launch()"
    activate E
    E->>P: "launch(TTT_FILE)"
    E->>R: "Create Robot(arm, gripper)"
    E->>S: "Create Scene(pyrep, robot, obs_config)"
    E->>+U: "Return"
    U->>E: "get_task(TaskClass)"
    E->>U: "Return TaskEnvironment"
    deactivate E
```

Sources: [rlbench/environment.py:27-146]()

### Basic Environment Initialization

```python
from rlbench.environment import Environment
from rlbench.action_modes.action_mode import MoveArmThenGripper
from rlbench.action_modes.arm_action_modes import JointVelocity
from rlbench.action_modes.gripper_action_modes import Discrete
from rlbench.observation_config import ObservationConfig

# Create action mode
action_mode = MoveArmThenGripper(
    arm_action_mode=JointVelocity(),
    gripper_action_mode=Discrete()
)

# Create observation config (optional, will use default if not specified)
obs_config = ObservationConfig()
obs_config.set_all(True)  # Enable all observations

# Create and launch environment
env = Environment(action_mode, obs_config=obs_config)
env.launch()
```

Sources: [README.md:151-165](), [rlbench/environment.py:30-45]()

## Key Components for Getting Started

### Action Modes

Action modes define how your agent will control the robot. RLBench provides several options:

| Action Mode Type | Description | Common Use Case |
|------------------|-------------|----------------|
| JointVelocity | Control joint velocities directly | Low-level control |
| JointPosition | Control joint positions directly | Position-based tasks |
| EndEffectorPoseViaPlanning | Control end effector position/orientation | High-level control |
| MoveArmThenGripper | Combination of arm and gripper control | Most tasks |

Example of configuring an action mode:

```python
from rlbench.action_modes.action_mode import MoveArmThenGripper
from rlbench.action_modes.arm_action_modes import JointVelocity
from rlbench.action_modes.gripper_action_modes import Discrete

action_mode = MoveArmThenGripper(
    arm_action_mode=JointVelocity(),
    gripper_action_mode=Discrete()
)
```

Sources: [README.md:151-165](), [README.md:179-197]()

### Observation Configuration

ObservationConfig allows you to specify which camera views and sensor data you want to receive from the environment:

```python
from rlbench.observation_config import ObservationConfig

obs_config = ObservationConfig()
# Enable RGB camera observations
obs_config.left_shoulder_camera.rgb = True
obs_config.right_shoulder_camera.rgb = True
obs_config.wrist_camera.rgb = True
# Enable proprioceptive observations
obs_config.joint_positions = True
obs_config.joint_velocities = True
obs_config.gripper_open = True
```

Sources: [rlbench/environment.py:33]()

## Basic Usage Patterns

### Loading a Single Task

```python
from rlbench.environment import Environment
from rlbench.action_modes.action_mode import MoveArmThenGripper
from rlbench.action_modes.arm_action_modes import JointVelocity
from rlbench.action_modes.gripper_action_modes import Discrete
from rlbench.tasks import ReachTarget
import numpy as np

# Create and launch environment
action_mode = MoveArmThenGripper(
    arm_action_mode=JointVelocity(),
    gripper_action_mode=Discrete()
)
env = Environment(action_mode)
env.launch()

# Load a task
task = env.get_task(ReachTarget)

# Reset the task to get initial observations
descriptions, obs = task.reset()

# Step through the environment
action = np.random.normal(size=env.action_shape)
obs, reward, terminate = task.step(action)
```

Sources: [README.md:179-197]()

### Getting Demonstrations

RLBench provides demonstrations for imitation learning. To use them, specify a dataset root when creating the environment:

```python
# Initialize with a dataset path
env = Environment(action_mode, dataset_root='PATH/TO/YOUR/DATASET')
env.launch()

task = env.get_task(ReachTarget)

# Get demonstrations
demos = task.get_demos(2)  # Get 2 demonstrations
```

Sources: [README.md:246-267]()

## Common Usage Scenarios

### Few-Shot Learning and Meta-Learning

RLBench provides task sets for few-shot learning, where you can train on a set of tasks and test on unseen tasks:

```python
from rlbench.tasks import FS10_V1  # 10 training tasks, 5 test tasks

# Get training and test task classes
train_tasks = FS10_V1['train']
test_tasks = FS10_V1['test']

# Choose a random training task
task_to_train = np.random.choice(train_tasks, 1)[0]
task = env.get_task(task_to_train)

# Sample a random variation of the task
task.sample_variation()
```

Sources: [README.md:151-173]()

### Reinforcement Learning with Domain Randomization

For sim-to-real transfer, you can enable domain randomization:

```python
from rlbench import RandomizeEvery
from rlbench import VisualRandomizationConfig

# Configure visual randomization
rand_config = VisualRandomizationConfig(
    image_directory='path/to/textures')

# Enable randomization every episode
env = Environment(
    action_mode,
    randomize_every=RandomizeEvery.EPISODE,
    frequency=1,
    visual_randomization_config=rand_config
)
```

Sources: [README.md:205-232]()

### Using RLBench with Gymnasium

RLBench provides integration with the Gymnasium API:

```python
import gym
import rlbench

# Create a gym environment for a specific task
# Use 'state' for low-dimensional observations
env = gym.make('reach_target-state-v0')

# Alternatively, for vision-based observations
# env = gym.make('reach_target-vision-v0')

# Standard gym interface
obs = env.reset()
obs, reward, terminate, info = env.step(env.action_space.sample())
```

Sources: [README.md:302-331]()

## Task Interaction Workflow

The typical workflow for interacting with a task in RLBench follows this pattern:

```mermaid
flowchart TD
    A["Create Environment"] --> B["Launch Environment"]
    B --> C["Get Task"]
    C --> D["Reset Task"]
    D --> E["Get Observation"]
    E --> F["Compute Action"]
    F --> G["Step Environment"]
    G --> H{{"Task Complete?"}}
    H -- "No" --> E
    H -- "Yes" --> I["Get New Task or End"]
```

Sources: [README.md:179-197](), [README.md:246-267]()

## Swapping Robot Arms

RLBench supports multiple robot arms that can be swapped in:

| Robot Setup | Description |
|-------------|-------------|
| franka | Franka Panda arm with Franka gripper (default) |
| mico | Mico arm with Mico gripper |
| jaco | Jaco arm with 3-finger Jaco gripper |
| sawyer | Sawyer arm with Baxter gripper |
| ur5 | UR5 arm with Robotiq 85 gripper |

To use a different robot arm:

```python
# Use the Sawyer robot instead of the default Franka
env = Environment(action_mode=action_mode, robot_setup='sawyer')
```

Sources: [README.md:333-363]()

## Important Considerations

When getting started with RLBench, be aware of these important points:

1. **Low-Dimensional Observations**: While available, using low-dimensional observations should be done with caution, as they don't handle out-of-distribution scenarios well (e.g., objects falling off the table).

2. **Image Size**: The default image observation size is 128x128. If you change this, you may need to recollect demonstrations to avoid resizing artifacts.

3. **Headless Mode**: For running on servers without displays, configure X as described in the README.

Sources: [README.md:386-404](), [README.md:87-137]()

## Next Steps

After getting familiar with the basic usage patterns, you may want to:

1. Explore the available [Tasks](#3) and their variations
2. Learn about configuring the [Observation System](#4) in detail
3. Understand the [Action Mode System](#5) for more control options
4. Experiment with different [Integration](#6) options like Gymnasium

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.py](setup.py)
- [tests/unit/test_environment.py](tests/unit/test_environment.py)

</details>



This page provides an overview of the RLBench repository organization, detailing the key directories, modules, and files that make up the codebase. For information about installation and basic usage, see [Installation](#1.1) and [Getting Started](#1.2).

## Overview

RLBench is structured as a Python package with a modular architecture. The repository is organized to separate concerns between environment management, task definitions, observation systems, and action modes. This documentation will help you navigate the codebase and understand how different components fit together.

Sources: [setup.py:1-55](), [README.md:1-428]()

## High-Level Directory Structure

```mermaid
graph TD
    subgraph "RLBench Repository"
        rlbench["rlbench/"]
        examples["examples/"]
        tests["tests/"]
        tutorials["tutorials/"]
        setup["setup.py"]
        readme["README.md"]
    end

    rlbench --> core["rlbench/core/"]
    rlbench --> tasks["rlbench/tasks/"]
    rlbench --> action_modes["rlbench/action_modes/"]
    rlbench --> backend["rlbench/backend/"]
    rlbench --> assets["rlbench/assets/"]
    rlbench --> gym["rlbench/gym/"]
    rlbench --> tools["rlbench/tools/"]

    tests --> unit["tests/unit/"]
    tests --> task_tests["tests/tasks/"]
}
```

The repository is organized into the following main directories:

| Directory | Description |
|-----------|-------------|
| `rlbench/` | Core package containing all RLBench functionality |
| `examples/` | Example scripts demonstrating RLBench usage patterns |
| `tests/` | Unit and task tests to verify functionality |
| `tutorials/` | Documentation for creating new tasks |

Sources: [README.md:1-428]()

## Core Package Structure

The `rlbench` package contains several key modules and subpackages:

```mermaid
graph TD
    subgraph "rlbench Package"
        env["environment.py"]
        task_env["task_environment.py"]
        obs_config["observation_config.py"]
        scene["scene.py"] 
        robot["robot.py"]
        obs["observation.py"]
        demo["demo.py"]
        datasets["datasets.py"]
        constants["constants.py"]
        dataset_gen["dataset_generator.py"]
    end

    subgraph "Subpackages"
        tasks["tasks/"]
        action_modes["action_modes/"]
        backend["backend/"]
        assets["assets/"]
        gym["gym/"]
        tools["tools/"]
    end

    env --- task_env
    env --- obs_config
    env --- scene
    task_env --- obs
    scene --- robot
    dataset_gen --- env
```

### Key Modules

| Module | Description |
|--------|-------------|
| `environment.py` | Contains the `Environment` class, the primary entry point for RLBench |
| `task_environment.py` | Implements `TaskEnvironment` which connects tasks to the simulation |
| `observation_config.py` | Defines observation configuration options |
| `scene.py` | Manages the simulation scene and objects |
| `robot.py` | Robot model management and control |
| `observation.py` | Defines the observation structure returned from the environment |
| `dataset_generator.py` | Tool for generating task demonstration datasets |

Sources: [tests/unit/test_environment.py:1-360]()

## Task Organization

Tasks are a central concept in RLBench and are organized in a specific structure:

```mermaid
classDiagram
    class Task {
        +init_task()
        +init_episode(index)
        +variation_count()
        +success()
        +register_success_conditions()
        +register_graspable_objects()
    }
    
    class TaskSets {
        +FS10_V1
        +FS25_V1
        +FS50_V1
        +FS95_V1
        +MT15_V1
        +MT30_V1
        +MT55_V1
        +MT100_V1
    }
    
    class SpecificTask {
        +init_task()
        +init_episode()
        +variation_count()
    }
    
    Task <|-- SpecificTask
    TaskSets --> Task : organizes
```

The `tasks/` directory contains:

1. **Base Task Classes**: Abstract definitions for task behavior
2. **Specific Task Implementations**: Individual task files (e.g., `reach_target.py`, `stack_blocks.py`)
3. **Task Sets**: Predefined collections of tasks for specific research needs:
   - Few-Shot Learning Sets (FS10_V1, FS25_V1, etc.)
   - Multi-Task Learning Sets (MT15_V1, MT30_V1, etc.)
4. **Task Assets**: TTM model files for visual representation of tasks

Each task consists of both a Python file that defines the task behavior and a TTM (CoppeliaSim model) file that contains the 3D scene components.

Sources: [README.md:366-368](), [README.md:372-385]()

## Action Modes Structure

The action modes system provides flexible control interfaces for the robot:

```mermaid
classDiagram
    class ActionMode {
        +action(scene, action)
        +action_shape(scene)
        +action_bounds()
    }
    
    class MoveArmThenGripper {
        -arm_action_mode
        -gripper_action_mode
        +action(scene, action)
    }
    
    class ArmActionMode {
        +action(scene, action)
        +action_shape(scene)
    }
    
    class GripperActionMode {
        +action(scene, action)
        +action_shape(scene)
    }
    
    class JointVelocity {
        +action(scene, action)
    }
    
    class JointPosition {
        +action(scene, action)
    }
    
    class EndEffectorPoseViaPlanning {
        +action(scene, action)
    }
    
    ActionMode <|-- MoveArmThenGripper
    MoveArmThenGripper o-- ArmActionMode
    MoveArmThenGripper o-- GripperActionMode
    ArmActionMode <|-- JointVelocity
    ArmActionMode <|-- JointPosition
    ArmActionMode <|-- EndEffectorPoseViaPlanning
```

The `action_modes/` directory contains:

1. **Base Action Mode Classes**: Abstract definitions for action types
2. **Arm Action Modes**: Controls for the robot arm (joint velocity, position, etc.)
3. **Gripper Action Modes**: Controls for the gripper (discrete, continuous)
4. **Compound Action Modes**: Combined modes like `MoveArmThenGripper`

Sources: [tests/unit/test_environment.py:8-11]()

## Observation System

The observation system defines what data is collected from the environment:

```mermaid
classDiagram
    class ObservationConfig {
        +left_shoulder_camera
        +right_shoulder_camera
        +wrist_camera
        +overhead_camera
        +front_camera
        +joint_velocities
        +joint_positions
        +gripper_open
        +set_all(value)
        +set_all_high_dim(value)
        +set_all_low_dim(value)
    }
    
    class CameraConfig {
        +rgb
        +depth
        +point_cloud
        +mask
        +image_size
        +set_all(value)
    }
    
    class Observation {
        +left_shoulder_rgb
        +left_shoulder_depth
        +wrist_rgb
        +joint_positions
        +joint_velocities
        +gripper_open
        +task_low_dim_state
        +get_low_dim_data()
    }
    
    ObservationConfig "1" --> "5" CameraConfig
    ObservationConfig --> Observation : configures
```

Sources: [tests/unit/test_environment.py:12]()

## External Integrations

RLBench integrates with several external frameworks and libraries:

```mermaid
graph TD
    subgraph "RLBench"
        ENV["Environment"]
        TASK["Task"]
    end
    
    subgraph "External Libraries"
        PYREP["PyRep"]
        CSIM["CoppeliaSim"]
        GYM["Gymnasium"]
    end
    
    ENV --> PYREP
    PYREP --> CSIM
    ENV <--> GYM
```

Key integrations include:

1. **PyRep**: Interface to the CoppeliaSim simulator
2. **Gymnasium**: RL framework integration
3. **CoppeliaSim**: Robot simulation platform

Sources: [setup.py:26-32](), [setup.py:44-46]()

## Tools and Utilities

RLBench includes several utility tools:

| Tool | Description | Location |
|------|-------------|----------|
| Dataset Generator | Creates datasets from task demonstrations | `rlbench/dataset_generator.py` |
| Task Builder | Helps with creating new tasks | `rlbench/tools/task_builder.py` |
| Cinematic Recorder | Records videos of task demonstrations | `rlbench/tools/cinematic_recorder.py` |
| Swap Arm | Tool for changing the robot arm in simulation | `rlbench/tools/swap_arm.py` |

Sources: [README.md:374-379](), [setup.py:51-53]()

## Package Configuration

The `setup.py` file defines the package configuration, including:

1. Dependencies
   - Core: PyRep, numpy, Pillow, pyquaternion, scipy, natsort
   - Optional: gymnasium, pytest
   
2. Package data: .ttm and .obj files for task models
   
3. Entry points: `rlbench-generate-dataset` command-line tool

Sources: [setup.py:26-54]()

## Version Structure

RLBench uses semantic versioning with specific meaning:

- X (Major): Different scene, platform, etc.
- Y (Minor): New tasks, major changes to existing tasks
- Z (Patch): Small changes to tasks, bug fixes

Sources: [setup.py:6-9]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlbench/backend/scene.py](rlbench/backend/scene.py)
- [rlbench/demo.py](rlbench/demo.py)
- [rlbench/environment.py](rlbench/environment.py)
- [rlbench/task_environment.py](rlbench/task_environment.py)

</details>



The Core Architecture of RLBench defines the fundamental components that make up the simulation environment, how they interact, and how data flows between them. This page explains the primary architectural elements and their relationships, providing a foundation for understanding how RLBench operates internally.

For specific information on individual components like Tasks, refer to [Tasks](#3), Action Modes, refer to [Action Modes](#5), or Observation configuration, refer to [Observation System](#4).

## Overview of the Core Architecture

RLBench's core architecture consists of several main components that work together to provide a flexible robotics simulation environment. These components are organized hierarchically, with the Environment serving as the main entry point and coordinator for the system.

```mermaid
classDiagram
    class "Environment" {
        -PyRep _pyrep
        -Robot _robot
        -Scene _scene
        -ActionMode _action_mode
        -ObservationConfig _obs_config
        +launch()
        +shutdown()
        +get_task()
    }
    
    class "TaskEnvironment" {
        -PyRep pyrep
        -Robot robot
        -Scene scene
        -Task task
        -ActionMode action_mode
        +reset()
        +step(action)
        +get_demos()
    }
    
    class "Scene" {
        -PyRep pyrep
        -Robot robot
        -Task task
        -ObservationConfig obs_config
        +load(task)
        +unload()
        +get_observation()
        +step()
    }
    
    class "Demo" {
        -List~Observation~ _observations
        -random_seed
        -num_reset_attempts
    }
    
    "Environment" --> "TaskEnvironment" : creates
    "Environment" --> "Scene" : manages
    "TaskEnvironment" --> "Scene" : uses
    "TaskEnvironment" --> "Demo" : generates
```

Sources: [rlbench/environment.py:27-205](), [rlbench/task_environment.py:23-169](), [rlbench/backend/scene.py:25-562](), [rlbench/demo.py:6-21]()

## Initialization Flow

The following diagram illustrates how the RLBench system is initialized and how the main components are created and connected.

```mermaid
sequenceDiagram
    participant "User Code" as User
    participant "Environment" as Env
    participant "PyRep" as PyRep
    participant "Robot" as Robot
    participant "Scene" as Scene
    participant "TaskEnvironment" as TaskEnv
    participant "Task" as Task

    User->>Env: create Environment(action_mode, obs_config)
    User->>Env: launch()
    Env->>PyRep: launch(TTT_FILE)
    Env->>Robot: create Robot(arm, gripper)
    Env->>Scene: create Scene(pyrep, robot, obs_config)
    Env->>Robot: set control mode
    User->>Env: get_task(task_class)
    Env->>Task: create task_class(pyrep, robot)
    Env->>TaskEnv: create TaskEnvironment(pyrep, robot, scene, task, ...)
    Env-->>User: return TaskEnvironment
    User->>TaskEnv: reset()
    TaskEnv->>Scene: reset()
    TaskEnv->>Scene: init_episode(variation_number)
    Scene-->>TaskEnv: return descriptions, observation
    TaskEnv-->>User: return descriptions, observation
```

Sources: [rlbench/environment.py:97-154](), [rlbench/task_environment.py:75-90]()

## Core Components

### Environment

The `Environment` class is the main entry point for RLBench. It manages the PyRep simulation environment, creates and configures the robot, scene, and task environments. It provides methods for launching the simulation, loading tasks, and shutting down the environment.

Key responsibilities:
- Initializing the PyRep simulation
- Setting up the robot and scene
- Loading tasks and creating task environments
- Managing domain randomization if enabled

```mermaid
flowchart TD
    subgraph "Environment Class"
        ENV["Environment"] -->|"initializes"| PR["PyRep"]
        ENV -->|"creates"| ROB["Robot"]
        ENV -->|"creates"| SC["Scene / DomainRandomizationScene"]
        ENV -->|"loads"| TASK["Task"]
        ENV -->|"creates"| TE["TaskEnvironment"]
    end
    
    subgraph "Configuration"
        AM["ActionMode"] -->|"configures"| ENV
        OC["ObservationConfig"] -->|"configures"| ENV
        DR["Domain Randomization Config"] -.->|"optional"| ENV
    end
    
    ENV -->|"returns"| TE
```

Sources: [rlbench/environment.py:27-205]()

### Scene

The `Scene` class controls what is currently in the simulation scene. It is responsible for:
- Loading and unloading tasks
- Initializing episodes for tasks with different variations
- Positioning tasks in the workspace
- Managing the camera system and observations
- Getting demonstrations

The Scene plays a crucial role as the bridge between the high-level task environment and the low-level PyRep simulation.

```mermaid
flowchart TD
    subgraph "Scene Class"
        SC["Scene"] -->|"manages"| CAM["Cameras"]
        SC -->|"works with"| WS["Workspace"]
        SC -->|"loads"| TSK["Task"]
        SC -->|"produces"| OBS["Observation"]
    end
    
    subgraph "Cameras"
        CAM --> LS["Left Shoulder Camera"]
        CAM --> RS["Right Shoulder Camera"]
        CAM --> OH["Overhead Camera"]
        CAM --> WR["Wrist Camera"]
        CAM --> FR["Front Camera"]
    end
    
    SC -->|"get_observation()"| OBS
    SC -->|"get_demo()"| DEMO["Demo"]
```

Sources: [rlbench/backend/scene.py:25-562]()

### TaskEnvironment

The `TaskEnvironment` class represents a specific task instance within the environment. It provides the interface for interacting with a loaded task, including:
- Resetting the environment to start a new episode
- Stepping through the environment with actions
- Retrieving observations
- Getting demonstrations (either stored or live)
- Managing task variations

```mermaid
flowchart TD
    subgraph "TaskEnvironment Class"
        TE["TaskEnvironment"] -->|"uses"| SC["Scene"]
        TE -->|"executes"| TSK["Task"]
        TE -->|"applies"| ACT["ActionMode"]
    end
    
    TE -->|"reset()"| RST["New Episode"]
    TE -->|"step(action)"| STP["Execute Action"]
    TE -->|"get_demos()"| DEM["Demonstrations"]
    
    RST --> OBS1["Initial Observation"]
    STP --> OBS2["Next Observation"]
    STP --> RWD["Reward"]
    STP --> TERM["Termination Signal"]
```

Sources: [rlbench/task_environment.py:23-169]()

## Data Flow

The following diagram illustrates the data flow during a typical interaction cycle with RLBench:

```mermaid
flowchart LR
    subgraph "User Code"
        RESET["reset()"]
        ACTION["action"]
        STEP["step(action)"]
    end
    
    subgraph "Task Environment"
        RESET --> TE_RESET["TaskEnvironment.reset()"]
        STEP --> TE_STEP["TaskEnvironment.step()"]
        TE_RESET --> SC_RESET["Scene.reset()"]
        TE_RESET --> SC_INIT["Scene.init_episode()"]
        TE_STEP --> AM_ACT["ActionMode.action()"]
        TE_STEP --> TSK_SUC["Task.success()"]
    end
    
    subgraph "Scene"
        SC_RESET
        SC_INIT
        SC_OBS["Scene.get_observation()"]
    end
    
    subgraph "Observation"
        SC_OBS --> OBS["Observation"]
        OBS --> CAM_DATA["Camera Data"]
        OBS --> ROBOT_DATA["Robot State"]
        OBS --> TASK_DATA["Task State"]
    end
    
    TE_RESET --> SC_OBS
    TE_STEP --> SC_OBS
    SC_OBS --> OBS
    
    OBS --> USER_OBS["Observation (to user)"]
    TSK_SUC --> USER_RWD["Reward (to user)"]
    TSK_SUC --> USER_TERM["Termination (to user)"]
```

Sources: [rlbench/task_environment.py:75-109](), [rlbench/backend/scene.py:173-312]()

## Component Relationships

This diagram shows the key class relationships and how they interact with each other:

```mermaid
classDiagram
    class "Environment" {
        -PyRep _pyrep
        -Robot _robot
        -Scene _scene
        -ActionMode _action_mode
        -ObservationConfig _obs_config
        +launch()
        +shutdown()
        +get_task()
    }
    
    class "TaskEnvironment" {
        -PyRep pyrep
        -Robot robot
        -Scene scene
        -Task task
        -ActionMode action_mode
        +reset()
        +step(action)
        +get_demos()
    }
    
    class "Scene" {
        -PyRep pyrep
        -Robot robot
        -Task task
        -ObservationConfig obs_config
        +load(task)
        +unload()
        +get_observation()
        +step()
    }
    
    class "Task" {
        +init_task()
        +init_episode(index)
        +success()
    }
    
    class "Robot" {
        -Arm arm
        -Gripper gripper
    }
    
    class "Observation" {
        +camera_images
        +joint_positions
        +gripper_open
    }
    
    class "ActionMode" {
        +action(scene, action)
        +action_shape(scene)
    }
    
    "Environment" --> "PyRep" : uses
    "Environment" --> "Robot" : creates
    "Environment" --> "Scene" : creates
    "Environment" --> "TaskEnvironment" : creates
    "TaskEnvironment" --> "Scene" : uses
    "TaskEnvironment" --> "Task" : executes
    "TaskEnvironment" --> "ActionMode" : applies
    "Scene" --> "PyRep" : interfaces with
    "Scene" --> "Robot" : controls
    "Scene" --> "Task" : loads
    "Scene" --> "Observation" : generates
    "Robot" --> "Arm" : has
    "Robot" --> "Gripper" : has
```

Sources: [rlbench/environment.py:27-154](), [rlbench/task_environment.py:23-109](), [rlbench/backend/scene.py:25-312]()

## Key Processes

### Task Loading Process

```mermaid
flowchart TD
    ENV["Environment"] -->|"get_task(Task)"| UNLOAD["Scene.unload()"]
    UNLOAD --> CREATE["Create Task"]
    CREATE --> TE["Create TaskEnvironment"]
    TE --> SC_LOAD["Scene.load(task)"]
    SC_LOAD --> CENTER["Center task in workspace"]
    CENTER --> SAVE["Save initial task state"]
```

Sources: [rlbench/environment.py:141-154](), [rlbench/backend/scene.py:82-96]()

### Episode Initialization Process

```mermaid
flowchart TD
    TE["TaskEnvironment"] -->|"reset()"| SC_RESET["Scene.reset()"]
    SC_RESET --> INIT_EP["Scene.init_episode(variation)"]
    INIT_EP --> INIT_TASK["Task.init_task() if needed"]
    INIT_TASK --> TASK_INIT_EP["Task.init_episode(index)"]
    TASK_INIT_EP --> PLACE["Place task if not static"]
    PLACE --> VALIDATE["Task.validate()"]
    VALIDATE --> PHYSICS["Run physics steps"]
    PHYSICS --> OBS["Get observation"]
```

Sources: [rlbench/task_environment.py:75-90](), [rlbench/backend/scene.py:108-151]()

## Conclusion

The core architecture of RLBench provides a flexible and extensible framework for robotics tasks and reinforcement learning research. The hierarchical design separates concerns between environment management, task definition, observation collection, and action execution, making it easy to define new tasks, customize observation formats, and implement different control schemes.

This architecture allows researchers to focus on their specific research questions while the system handles the complexities of robot simulation, task setup, and data collection.

---

# Page: Environment

# Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlbench/environment.py](rlbench/environment.py)

</details>



The Environment class is the central interface to the RLBench simulation framework. It handles the initialization and management of simulation components, robot setup, and provides access to tasks for reinforcement learning experimentation. This page documents the Environment class, its responsibilities, and how to interact with it.

For information about the Scene and TaskEnvironment classes, see [Scene and Task Environment](#2.2).

## Overview

The Environment class serves as the main entry point to RLBench. It creates and manages the underlying simulation, configures the robot arm and gripper, and establishes the scene where tasks will be executed. It also provides methods to:

- Launch and shutdown the simulation
- Load tasks into the environment
- Retrieve stored demonstrations
- Access scene and camera data

```mermaid
graph TD
    subgraph "Environment Responsibilities"
        A["Initialize Simulation"] --> B["Configure Robot"]
        B --> C["Setup Scene"]
        C --> D["Load Tasks"]
        D --> E["Get Demonstrations"]
        D --> F["Execute Tasks"]
    end
```

Sources: [rlbench/environment.py:27-36](), [rlbench/environment.py:97-102]()

## Class Structure

The Environment class interacts with several key components in the RLBench system:

```mermaid
classDiagram
    class Environment {
        -PyRep _pyrep
        -Robot _robot
        -Scene _scene
        -ActionMode _action_mode
        -ObservationConfig _obs_config
        +launch()
        +shutdown()
        +get_task(task_class)
        +get_demos(task_name, amount)
        +get_scene_data()
    }
    
    class PyRep {
        +launch()
        +shutdown()
        +import_model()
    }
    
    class Robot {
        -Arm arm
        -Gripper gripper
    }
    
    class Scene {
        +load()
        +unload()
        +init_task()
        +get_observation()
    }
    
    class TaskEnvironment {
        +reset()
        +step(action)
        +get_observation()
    }
    
    class Task {
        +init_task()
        +init_episode()
        +get_success_conditions()
    }
    
    Environment --> PyRep : "initializes"
    Environment --> Robot : "configures"
    Environment --> Scene : "manages"
    Environment --> TaskEnvironment : "creates"
    TaskEnvironment --> Task : "loads"
```

Sources: [rlbench/environment.py:27-79](), [rlbench/environment.py:141-154]()

## Initialization

The Environment class is initialized with configuration parameters that determine the simulation setup, observation types, and action modes.

### Constructor Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `action_mode` | ActionMode | Defines how actions are interpreted and executed |
| `dataset_root` | str | Path to the root directory for storing/loading demonstrations |
| `obs_config` | ObservationConfig | Configuration of observations (cameras, sensors, etc.) |
| `headless` | bool | Whether to run the simulation without a visible GUI |
| `static_positions` | bool | Whether objects have fixed positions across episodes |
| `robot_setup` | str | Which robot to use (e.g., 'panda', 'ur5', 'jaco') |
| `randomize_every` | RandomizeEvery | Frequency of domain randomization |
| `frequency` | int | Update frequency for domain randomization |
| `visual_randomization_config` | VisualRandomizationConfig | Configuration for visual domain randomization |
| `dynamics_randomization_config` | DynamicsRandomizationConfig | Configuration for dynamics domain randomization |
| `attach_grasped_objects` | bool | Whether to automatically attach grasped objects to the gripper |
| `shaped_rewards` | bool | Whether to use shaped rewards instead of sparse rewards |
| `arm_max_velocity` | float | Maximum velocity of the robot arm |
| `arm_max_acceleration` | float | Maximum acceleration of the robot arm |

Sources: [rlbench/environment.py:30-45]()

### Initialization Example

```python
from rlbench.environment import Environment
from rlbench.action_modes.action_mode import MoveArmThenGripper
from rlbench.action_modes.arm_action_modes import JointVelocity
from rlbench.action_modes.gripper_action_modes import Discrete
from rlbench.observation_config import ObservationConfig

# Create an observation configuration
obs_config = ObservationConfig()
obs_config.set_all(True)

# Create an action mode
action_mode = MoveArmThenGripper(
    arm_action_mode=JointVelocity(),
    gripper_action_mode=Discrete()
)

# Initialize the environment
env = Environment(
    action_mode=action_mode,
    obs_config=obs_config,
    headless=False
)
```

## Key Methods

The Environment class provides several key methods for interacting with the RLBench framework.

### launch()

Initializes the PyRep simulation environment and sets up the robot and scene.

```python
env = Environment(action_mode, obs_config)
env.launch()  # Start the simulation
```

The `launch()` method:
1. Initializes the PyRep simulation
2. Loads the appropriate robot arm and gripper
3. Creates the Scene instance
4. Sets the control mode for the robot

If the simulation is already running, calling `launch()` again will raise a RuntimeError.

Sources: [rlbench/environment.py:97-134]()

### shutdown()

Shuts down the PyRep simulation.

```python
env.shutdown()  # Stop the simulation
```

Sources: [rlbench/environment.py:136-139]()

### get_task(task_class)

Loads a task into the environment and returns a TaskEnvironment instance for interacting with the task.

```python
from rlbench.tasks.reach_target import ReachTarget

task_env = env.get_task(ReachTarget)
```

This method:
1. Implicitly calls `launch()` if the simulation hasn't been started
2. Unloads the current scene
3. Initializes the task with PyRep and the robot
4. Creates and returns a TaskEnvironment instance

Sources: [rlbench/environment.py:141-154]()

### get_demos(task_name, amount, variation_number=0, ...)

Retrieves pre-recorded demonstrations for a specific task.

```python
demos = env.get_demos('reach_target', amount=10)
```

Parameters:
- `task_name`: Name of the task
- `amount`: Number of demonstrations to retrieve
- `variation_number`: Specific variation of the task (default=0)
- `image_paths`: Whether to include image paths instead of actual images
- `random_selection`: Whether to randomly select demos
- `from_episode_number`: Episode number to start from

Returns a list of Demo objects containing observations from the demonstrations.

Sources: [rlbench/environment.py:160-171]()

### get_scene_data()

Retrieves camera and scene information.

```python
scene_data = env.get_scene_data()
```

Returns a dictionary containing intrinsic and extrinsic camera parameters for each camera in the scene.

Sources: [rlbench/environment.py:173-205]()

## Environment Initialization Flow

The following diagram illustrates how the Environment class initializes the simulation components:

```mermaid
sequenceDiagram
    participant User
    participant Environment
    participant PyRep
    participant Robot
    participant Scene
    
    User->>Environment: Create Environment(action_mode, obs_config)
    User->>Environment: launch()
    Environment->>PyRep: PyRep()
    Environment->>PyRep: launch(TTT_FILE)
    Environment->>Environment: Create robot arm and gripper
    Environment->>Robot: Robot(arm, gripper)
    
    alt Domain randomization enabled
        Environment->>Scene: DomainRandomizationScene(pyrep, robot, obs_config)
    else Domain randomization disabled
        Environment->>Scene: Scene(pyrep, robot, obs_config)
    end
    
    Environment->>Environment: Set robot control mode
    Environment-->>User: Environment ready
```

Sources: [rlbench/environment.py:97-134]()

## Task Execution Flow

This diagram shows how tasks are loaded and executed using the Environment:

```mermaid
sequenceDiagram
    participant User
    participant Environment
    participant TaskEnvironment
    participant Task
    participant Scene
    
    User->>Environment: get_task(TaskClass)
    
    alt Simulation not started
        Environment->>Environment: launch()
    end
    
    Environment->>Scene: unload()
    Environment->>Task: TaskClass(pyrep, robot)
    Environment->>TaskEnvironment: TaskEnvironment(pyrep, robot, scene, task, ...)
    Environment-->>User: task_env
    
    User->>TaskEnvironment: reset()
    TaskEnvironment->>Task: init_task()
    TaskEnvironment->>Task: init_episode()
    TaskEnvironment-->>User: observations
    
    loop Task execution
        User->>TaskEnvironment: step(action)
        TaskEnvironment->>Scene: step()
        TaskEnvironment->>Task: check success conditions
        TaskEnvironment-->>User: observations, reward, done, info
    end
```

Sources: [rlbench/environment.py:141-154]()

## Supported Robots

The Environment class supports multiple robot configurations through the `robot_setup` parameter:

| Robot Setup | Arm Class | Gripper Class |
|-------------|-----------|---------------|
| panda | Panda | PandaGripper |
| jaco | Jaco | JacoGripper |
| ur3 | UR3 | Robotiq85Gripper |
| ur5 | UR5 | Robotiq85Gripper |
| ur5e | UR5e | Robotiq85Gripper |
| mico | Mico | MicoGripper |

Sources: [rlbench/environment.py:103-121]()

## Domain Randomization

The Environment class supports domain randomization for sim-to-real transfer:

```mermaid
graph TD
    subgraph "Domain Randomization Options"
        A["RandomizeEvery"] --> B["ON_RESET"]
        A --> C["ON_EPISODE"]
        A --> D["ON_STEP"]
    end
    
    subgraph "Randomization Types"
        E["Visual Randomization"] --> E1["Textures"]
        E --> E2["Colors"]
        E --> E3["Lighting"]
        
        F["Dynamics Randomization"] --> F1["Mass"]
        F --> F2["Friction"]
        F --> F3["Joint Properties"]
    end
```

To enable domain randomization, specify the following parameters when creating the Environment:
- `randomize_every`: When to apply randomization (RandomizeEvery enum)
- `frequency`: How often to apply randomization
- `visual_randomization_config`: Configuration for visual randomization
- `dynamics_randomization_config`: Configuration for dynamics randomization

Sources: [rlbench/environment.py:54-58](), [rlbench/environment.py:124-132]()

## Usage Example

Here's a complete example of using the Environment class to run a task:

```python
from rlbench.environment import Environment
from rlbench.action_modes.action_mode import MoveArmThenGripper
from rlbench.action_modes.arm_action_modes import JointVelocity
from rlbench.action_modes.gripper_action_modes import Discrete
from rlbench.observation_config import ObservationConfig
from rlbench.tasks.reach_target import ReachTarget

# Configure observations
obs_config = ObservationConfig()
obs_config.set_all(True)

# Configure action mode
action_mode = MoveArmThenGripper(
    arm_action_mode=JointVelocity(),
    gripper_action_mode=Discrete()
)

# Create environment
env = Environment(
    action_mode=action_mode,
    obs_config=obs_config,
    headless=False
)

# Get task
task_env = env.get_task(ReachTarget)

# Reset task to get initial observations
descriptions, obs = task_env.reset()

# Execute random actions
for _ in range(10):
    action = task_env.action_space.sample()
    obs, reward, done, info = task_env.step(action)
    if done:
        break

# Clean up
env.shutdown()
```

Sources: [rlbench/environment.py]()

---

# Page: Scene and Task Environment

# Scene and Task Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlbench/backend/scene.py](rlbench/backend/scene.py)
- [rlbench/demo.py](rlbench/demo.py)
- [rlbench/task_environment.py](rlbench/task_environment.py)

</details>



This page documents the `Scene` and `TaskEnvironment` classes, which form the core simulation infrastructure in RLBench. These components manage the simulation environment, task execution, observation collection, and robot control. For information about the overall environment system, see [Environment](#2.1). For details on how RLBench interfaces with the underlying CoppeliaSim simulator, see [PyRep Integration](#2.3).

## 1. Overview

The Scene and TaskEnvironment classes work together to create a complete task execution environment:

```mermaid
flowchart TD
    subgraph "TaskEnvironment"
        TE["TaskEnvironment\n(task_environment.py)"]
        reset["reset()"]
        step["step(action)"]
        get_demos["get_demos()"]
    end
    
    subgraph "Scene"
        SC["Scene\n(scene.py)"]
        load["load(task)"]
        init_episode["init_episode(index)"]
        get_observation["get_observation()"]
        step_scene["step()"]
        get_demo["get_demo()"]
    end
    
    TE --> SC : "uses"
    reset --> init_episode
    step --> step_scene
    step --> get_observation
    get_demos --> get_demo
```

Sources: [rlbench/backend/scene.py:25-561](), [rlbench/task_environment.py:23-169]()

## 2. Scene Class

The `Scene` class manages the actual simulation state, including the robot, cameras, and task components within the CoppeliaSim environment.

### 2.1 Responsibilities

- Loading and unloading tasks
- Initializing task episodes with specific variations
- Managing the robot and workspace boundaries
- Generating observations from multiple cameras and sensors
- Recording demonstrations
- Managing the simulation steps

### 2.2 Key Components

```mermaid
classDiagram
    class Scene {
        -PyRep pyrep
        -Robot robot
        -Task task
        -ObservationConfig obs_config
        -SpawnBoundary workspace_boundary
        -VisionSensor cameras[5]
        +load(task)
        +unload()
        +init_task()
        +init_episode(index)
        +reset()
        +get_observation()
        +step()
        +get_demo()
    }
    
    Scene --> "1" PyRep : uses
    Scene --> "1" Robot : controls
    Scene --> "0..1" Task : executes
    Scene --> "1" ObservationConfig : configures
    Scene --> "5" VisionSensor : manages
```

Sources: [rlbench/backend/scene.py:25-75]()

### 2.3 Initialization and Configuration

The Scene is initialized with the following dependencies:

1. **PyRep**: Interface to CoppeliaSim 
2. **Robot**: The robot model with arm and gripper
3. **ObservationConfig**: Configuration for observations (cameras, sensor data)
4. **Robot Setup**: The robot type (default: 'panda')

During initialization, the Scene also:
- Configures camera sensors based on observation config
- Sets up workspace boundaries for task placement
- Initializes tracking variables for task state

Sources: [rlbench/backend/scene.py:30-81]()

### 2.4 Task Loading and Episode Management

The Scene handles task loading and episode initialization:

```mermaid
sequenceDiagram
    participant TE as TaskEnvironment
    participant S as Scene
    participant T as Task
    
    TE->>S: load(task)
    S->>T: load()
    S->>T: get_base().set_position()
    Note over S: Position task at workspace center
    
    TE->>S: init_episode(variation_index)
    S->>S: init_task() (if not already done)
    S->>T: init_episode(variation_index)
    S->>S: _place_task() (if randomized placement)
    Note over S: Let physics stabilize
```

Sources: [rlbench/backend/scene.py:82-151]()

### 2.5 Observation Generation

The Scene generates comprehensive observations of the environment state:

```mermaid
flowchart TD
    subgraph "get_observation()"
        getObs["Get Observation"]
        getRobot["Get Robot State\n- Joint positions\n- Joint velocities\n- Gripper state"]
        getCam["Get Camera Data\n- RGB images\n- Depth maps\n- Point clouds\n- Masks"]
        createObs["Create Observation object"]
        decorate["Task-specific decoration"]
    end
    
    getObs --> getRobot
    getObs --> getCam
    getRobot --> createObs
    getCam --> createObs
    createObs --> decorate
    decorate --> return["Return Observation"]
```

The observation includes:
- Camera images from multiple viewpoints (RGB, depth, point cloud, segmentation)
- Robot state (joint positions, velocities, forces)
- Gripper state (open/closed, pose, touch forces)
- Task-specific state information

Sources: [rlbench/backend/scene.py:173-312]()

### 2.6 Demo Recording

The Scene supports recording demonstrations by stepping through predefined waypoints:

1. Retrieves task waypoints
2. For each waypoint:
   - Computes a path to the waypoint
   - Executes the path while recording observations
   - Executes gripper actions (open/close) when specified
3. Verifies task success

Sources: [rlbench/backend/scene.py:323-453]()

## 3. TaskEnvironment Class

The `TaskEnvironment` class provides a higher-level interface to the Scene, handling action processing and episode lifecycle.

### 3.1 Responsibilities

- Initializing and managing the simulation Scene
- Processing actions through the ActionMode system
- Handling episode resets and task variations
- Computing rewards and success conditions
- Managing demonstration collection

### 3.2 Structure and Components

```mermaid
classDiagram
    class TaskEnvironment {
        -PyRep pyrep
        -Robot robot
        -Scene scene
        -Task task
        -ActionMode action_mode
        -ObservationConfig obs_config
        +reset()
        +step(action)
        +get_observation()
        +get_demos()
        +sample_variation()
        +set_variation(v)
    }
    
    TaskEnvironment --> "1" PyRep : uses
    TaskEnvironment --> "1" Robot : references
    TaskEnvironment --> "1" Scene : manages
    TaskEnvironment --> "1" Task : references
    TaskEnvironment --> "1" ActionMode : uses
```

Sources: [rlbench/task_environment.py:23-56]()

### 3.3 Initialization

The TaskEnvironment is initialized with:

1. **PyRep**: Interface to CoppeliaSim
2. **Robot**: The robot model
3. **Scene**: The simulation scene
4. **Task**: The task to perform
5. **ActionMode**: How actions are interpreted
6. **Dataset Root**: Path to stored demonstrations
7. **ObservationConfig**: Configuration for observations
8. **Static Positions**: Whether to use fixed task positions
9. **Shaped Rewards**: Whether to use custom reward functions

During initialization, it loads the task into the scene and starts the simulation.

Sources: [rlbench/task_environment.py:25-56]()

### 3.4 Episode Lifecycle

The TaskEnvironment manages the full episode lifecycle:

```mermaid
flowchart TB
    subgraph "Episode Lifecycle"
        reset["reset()\n- Reset scene\n- Initialize episode with variation\n- Return initial observation"]
        step["step(action)\n- Apply action through action_mode\n- Check task success\n- Calculate reward\n- Return observation, reward, done"]
        obs["get_observation()\n- Get current observation from scene"]
    end
    
    reset --> step
    step --> step
    step --> obs
```

Sources: [rlbench/task_environment.py:75-109]()

### 3.5 Variation Management

The TaskEnvironment handles task variations:

- **sample_variation()**: Randomly selects a variation
- **set_variation(v)**: Sets a specific variation
- **variation_count()**: Returns the number of available variations

Sources: [rlbench/task_environment.py:60-73]()

### 3.6 Demo Management

The TaskEnvironment provides methods to:

1. Get stored demonstrations from the dataset
2. Generate live demonstrations
3. Reset environment to match a demonstration state

Sources: [rlbench/task_environment.py:111-169]()

## 4. Interaction Flow

This diagram shows the typical interaction flow between components during task execution:

```mermaid
sequenceDiagram
    participant User
    participant TE as TaskEnvironment
    participant SC as Scene
    participant AM as ActionMode
    participant T as Task
    
    User->>TE: reset()
    TE->>SC: reset()
    TE->>SC: init_episode(variation_number)
    SC->>T: init_episode(variation_number)
    SC->>SC: _place_task()
    SC->>TE: return observation
    TE->>User: return descriptions, observation
    
    loop Until done
        User->>TE: step(action)
        TE->>AM: action(scene, action)
        AM->>SC: Apply action to robot
        TE->>T: success()
        T->>TE: success, terminate
        TE->>TE: Calculate reward
        TE->>SC: get_observation()
        SC->>TE: observation
        TE->>User: return observation, reward, done
    end
```

Sources: [rlbench/task_environment.py:75-109](), [rlbench/backend/scene.py:173-319]()

## 5. Demo Object

The Demo class stores sequences of observations representing demonstrations:

```mermaid
classDiagram
    class Demo {
        -List~Observation~ _observations
        -random_seed
        -num_reset_attempts
        +__len__()
        +__getitem__(i)
        +restore_state()
    }
    
    Demo o-- "many" Observation : contains
```

The Demo object:
- Stores a sequence of Observations
- Records the random seed used during demonstration creation
- Records the number of reset attempts needed
- Provides methods to access observations and restore state

Sources: [rlbench/demo.py:6-21]()

## 6. Common Usage Patterns

### 6.1 Basic Task Execution

```python
# Create task environment
task_env = TaskEnvironment(pyrep, robot, scene, task, action_mode, dataset_root, obs_config)

# Set variation
task_env.set_variation(0)

# Reset environment and get initial observation
descriptions, obs = task_env.reset()

# Execute steps
done = False
while not done:
    action = ... # Generate action
    obs, reward, done = task_env.step(action)
```

### 6.2 Collecting Demonstrations

```python
# Get stored demonstrations
demos = task_env.get_demos(amount=5)

# Generate live demonstrations
live_demos = task_env.get_demos(amount=3, live_demos=True)

# Reset to match a specific demonstration
descriptions, obs = task_env.reset_to_demo(demos[0])
```

Sources: [rlbench/task_environment.py:75-169]()

## 7. Key Methods Summary

| Class | Method | Description |
|-------|--------|-------------|
| Scene | load(task) | Loads a task into the scene |
| Scene | unload() | Removes the current task |
| Scene | init_task() | Initializes the loaded task |
| Scene | init_episode(index) | Sets up an episode with specific variation |
| Scene | reset() | Resets the robot and task state |
| Scene | get_observation() | Gets current observation |
| Scene | step() | Steps the simulation forward |
| Scene | get_demo() | Records a demonstration |
| TaskEnvironment | reset() | Resets the environment for a new episode |
| TaskEnvironment | step(action) | Applies action and gets result |
| TaskEnvironment | get_observation() | Gets current observation |
| TaskEnvironment | get_demos() | Gets demonstrations |
| TaskEnvironment | sample_variation() | Randomly selects a variation |
| TaskEnvironment | set_variation(v) | Sets specific variation |

Sources: [rlbench/backend/scene.py:82-453](), [rlbench/task_environment.py:75-169]()

---

# Page: PyRep Integration

# PyRep Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlbench/backend/scene.py](rlbench/backend/scene.py)
- [rlbench/demo.py](rlbench/demo.py)
- [rlbench/environment.py](rlbench/environment.py)
- [rlbench/task_environment.py](rlbench/task_environment.py)

</details>



## Purpose and Scope

This document details how RLBench interfaces with PyRep and CoppeliaSim to provide a robust robotics simulation environment. It covers the initialization of PyRep, how simulation scenes are managed, and the interaction between RLBench components and the underlying simulation engine. For information about the overall environment architecture, see [Core Architecture](#2).

## Overview of PyRep in RLBench

PyRep serves as the bridge between RLBench and the CoppeliaSim simulator. It provides Python bindings for CoppeliaSim's functionality, allowing RLBench to manipulate robotic scenes, control robots, and collect observations from the simulation.

```mermaid
flowchart TD
    subgraph "RLBench Framework"
        ENV["Environment"]
        SCENE["Scene"]
        TASK_ENV["TaskEnvironment"]
        ROBOT["Robot"]
    end
    
    subgraph "Simulation Layer"
        PYREP["PyRep"]
        COPPELIA["CoppeliaSim Simulator"]
    end
    
    ENV --> |"initializes\npyrep = PyRep()"| PYREP
    ENV --> |"launches simulator\npyrep.launch()"| PYREP
    SCENE --> |"uses for simulation\ncontrol"| PYREP
    TASK_ENV --> |"steps simulation\npyrep.step()"| PYREP
    PYREP --> |"controls"| COPPELIA
    ROBOT --> |"interfaces with"| PYREP
```

Sources: [rlbench/environment.py:98-101](), [rlbench/backend/scene.py:30-35](), [rlbench/task_environment.py:37-39]()

## PyRep Initialization

PyRep is initialized in the `Environment` class when the `launch()` method is called. This creates a new PyRep instance and launches the CoppeliaSim simulator with the appropriate scene file.

```mermaid
sequenceDiagram
    participant User
    participant Environment
    participant PyRep
    participant CoppeliaSim
    
    User->>Environment: launch()
    Note over Environment: Check if PyRep already initialized
    Environment->>PyRep: "self._pyrep = PyRep()"
    Environment->>PyRep: "pyrep.launch(TTT_FILE, headless)"
    PyRep->>CoppeliaSim: Start simulator with scene
    CoppeliaSim-->>PyRep: Simulator ready
    PyRep-->>Environment: Launch complete
    Environment->>Environment: Initialize Robot and Scene
```

Sources: [rlbench/environment.py:97-132]()

The initialization process in `Environment.launch()` involves:

1. Creating a new PyRep instance
2. Launching CoppeliaSim with a specified scene file (TTT_FILE)
3. Optionally running in headless mode (no visualization)
4. Setting up the robot according to the specified configuration
5. Creating a Scene object that uses PyRep for interaction with the simulator

## Scene Management Through PyRep

The `Scene` class is the primary interface between RLBench and PyRep. It manages the current state of the simulation, including:

1. Robot positioning
2. Task setup
3. Camera configurations
4. Object placement
5. Simulation stepping

### Scene and PyRep Relationship

```mermaid
classDiagram
    class Scene {
        -PyRep pyrep
        -Robot robot
        -Task task
        -ObservationConfig obs_config
        +load(task)
        +unload()
        +init_task()
        +init_episode(index)
        +reset()
        +get_observation()
        +step()
    }
    
    class PyRep {
        +launch(scene_file, headless)
        +shutdown()
        +step()
        +start()
        +import_model(model_path)
        +set_configuration_tree(config)
    }
    
    Scene --> PyRep: uses
```

Sources: [rlbench/backend/scene.py:25-76]()

## Key PyRep Functions Used in RLBench

The following table outlines the main PyRep functions utilized by RLBench:

| Function | Purpose | Usage Location |
|----------|---------|----------------|
| `PyRep()` | Create a new PyRep instance | Environment.launch() |
| `launch()` | Start the simulator with a specified scene | Environment.launch() |
| `shutdown()` | Close the simulator | Environment.shutdown() |
| `step()` | Advance the simulation by one timestep | Scene.step(), TaskEnvironment.step() |
| `import_model()` | Load a model into the scene | Environment.launch() (for robot arms) |
| `get_objects_in_tree()` | Retrieve objects from the scene | Scene initialization, Robot initialization |

Sources: [rlbench/environment.py:97-139](), [rlbench/backend/scene.py:314-318]()

## Observation Collection via PyRep

RLBench uses PyRep to access sensors in the simulation (such as cameras) and collect observations. The `get_observation()` method in the `Scene` class extensively uses PyRep functionality to capture RGB images, depth maps, and other sensor data.

```mermaid
flowchart TD
    subgraph "Scene"
        GET_OBS["get_observation()"]
        VISION["Vision Sensor Handling"]
        ROBOT_STATE["Robot State Collection"]
    end
    
    subgraph "PyRep"
        SENSORS["VisionSensor"]
        ROBOT_API["Robot API"]
    end
    
    GET_OBS --> VISION
    GET_OBS --> ROBOT_STATE
    VISION --> |"handle_explicitly()\ncapture_rgb()\ncapture_depth()"| SENSORS
    ROBOT_STATE --> |"get_joint_positions()\nget_joint_velocities()"| ROBOT_API
```

Sources: [rlbench/backend/scene.py:173-312]()

The observation collection process involves:

1. Handling vision sensors explicitly via PyRep
2. Capturing RGB, depth, and mask data as configured
3. Applying noise models if specified
4. Collecting robot state information (joint positions, velocities, etc.)
5. Packaging everything into an Observation object

## Task Execution Flow

When executing tasks in RLBench, PyRep is responsible for advancing the simulation and managing the interaction between tasks and the simulated environment.

```mermaid
sequenceDiagram
    participant User
    participant TaskEnvironment
    participant Scene
    participant PyRep
    participant Task
    
    User->>TaskEnvironment: step(action)
    TaskEnvironment->>Scene: action_mode.action(scene, action)
    Note over Scene: Apply action to robot
    TaskEnvironment->>Task: success(), reward()
    TaskEnvironment->>Scene: get_observation()
    Scene->>PyRep: step()
    PyRep-->>Scene: Simulation advanced
    Scene->>Task: step()
    Scene->>Scene: Collect observation data
    Scene-->>TaskEnvironment: Observation
    TaskEnvironment-->>User: observation, reward, done
```

Sources: [rlbench/task_environment.py:95-109](), [rlbench/backend/scene.py:314-318]()

## Demo Collection and PyRep

For collecting demonstrations, RLBench uses PyRep to control the robot through predefined paths and capture the resulting observations. This involves:

1. Loading a task into the scene
2. Executing waypoints using PyRep's path planning
3. Capturing observations at each step
4. Managing gripper actions and object interactions

```mermaid
flowchart TD
    subgraph "Demo Collection"
        GET_DEMO["get_demo()"]
        WAYPOINTS["Process Waypoints"]
        PATH["Path Planning"]
        GRIPPER["Gripper Actions"]
    end
    
    subgraph "PyRep"
        CONFIG_PATH["ConfigurationPath"]
        STEP["step()"]
        OBJECTS["Object Interaction"]
    end
    
    GET_DEMO --> WAYPOINTS
    WAYPOINTS --> PATH
    WAYPOINTS --> GRIPPER
    PATH --> |"get_path()"| CONFIG_PATH
    PATH --> |"path.step()"| CONFIG_PATH
    GET_DEMO --> |"step()"| STEP
    GRIPPER --> |"grasp(object)"| OBJECTS
```

Sources: [rlbench/backend/scene.py:323-453]()

## PyRep Shutdown

When RLBench is finished, it properly shuts down PyRep and the CoppeliaSim simulator using the `shutdown()` method in the `Environment` class.

Sources: [rlbench/environment.py:136-139]()

## Integration Points Summary

PyRep is tightly integrated with RLBench's core components:

1. **Environment**: Initializes PyRep and launches the simulator
2. **Scene**: Uses PyRep to manage the simulator state and objects
3. **TaskEnvironment**: Coordinates task execution through PyRep
4. **Robot**: Interfaces with PyRep to control the simulated robot
5. **Observation System**: Uses PyRep to access sensors and collect data

This integration allows RLBench to provide a high-level interface for reinforcement learning while leveraging the powerful physics simulation capabilities of CoppeliaSim through PyRep.

Sources: [rlbench/environment.py:27-205](), [rlbench/backend/scene.py:25-562](), [rlbench/task_environment.py:23-169]()

---

# Page: Tasks

# Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlbench/backend/conditions.py](rlbench/backend/conditions.py)
- [rlbench/backend/task.py](rlbench/backend/task.py)
- [rlbench/task_ttms/open_washing_machine.ttm](rlbench/task_ttms/open_washing_machine.ttm)
- [rlbench/task_ttms/stack_chairs.ttm](rlbench/task_ttms/stack_chairs.ttm)
- [rlbench/tasks/__init__.py](rlbench/tasks/__init__.py)
- [rlbench/tasks/beat_the_buzz.py](rlbench/tasks/beat_the_buzz.py)
- [rlbench/tasks/open_washing_machine.py](rlbench/tasks/open_washing_machine.py)
- [rlbench/tasks/stack_chairs.py](rlbench/tasks/stack_chairs.py)

</details>



This page provides a comprehensive overview of the task system in RLBench. Tasks are the core building blocks that define robotic manipulation challenges within the simulation environment. Each task has specific success conditions, initialization procedures, and can be configured with multiple variations to support a wide range of research paradigms.

For information about how tasks are executed within the environment, see [Environment](#2.1) and [Scene and Task Environment](#2.2).

## Task System Overview

The RLBench task system is designed to be extensible and modular, allowing researchers to create custom robotic manipulation challenges or use the 100+ pre-implemented tasks. Each task is defined by:

1. A physical setup (using CoppeliaSim TTM files)
2. Success/failure conditions
3. Variations that modify the task parameters
4. Task descriptions for human/agent understanding

```mermaid
graph TD
    Task["Task Abstract Class"] --> |"extends"| CustomTask["Custom Tasks (100+)"]
    Task --> |"defines"| Methods["Core Methods:
    - init_task()
    - init_episode()
    - variation_count()"]
    Task --> |"uses"| TTMFile["TTM Scene File"]
    Task --> |"registers"| SuccessCond["Success Conditions"]
    Task --> |"registers"| FailCond["Failure Conditions"]
    Task --> |"registers"| Graspable["Graspable Objects"]
    
    SuccessCond --> Condition["Condition System"]
    FailCond --> Condition
    
    CustomTask --> |"organizes into"| TaskSets["Task Sets"]
    TaskSets --> FSsets["Few-Shot Sets:
    - FS10_V1
    - FS25_V1
    - FS50_V1
    - FS95_V1"]
    TaskSets --> MTsets["Multi-Task Sets:
    - MT15_V1
    - MT30_V1
    - MT55_V1
    - MT100_V1"]
```

Sources: [rlbench/backend/task.py](), [rlbench/tasks/__init__.py]()

## Task Base Class

All tasks in RLBench extend the abstract `Task` class, which defines the interface for task implementation. The lifecycle of a task involves loading its TTM file, initializing the task, and handling episode resets with variations.

### Key Methods

| Method | Purpose | Implementation Requirement |
|--------|---------|----------------------------|
| `init_task()` | Initialize the task once when loaded | Required |
| `init_episode(index)` | Initialize each episode with variation | Required |
| `variation_count()` | Return number of variations | Required |
| `get_low_dim_state()` | Return state of objects | Provided |
| `step()` | Called each simulation step | Optional override |
| `cleanup()` | Called at episode end | Optional override |
| `success()` | Check if task is successful | Provided |

Sources: [rlbench/backend/task.py:53-167]()

### Task Registration Methods

The base `Task` class provides several methods to register important components of a task:

```mermaid
graph TD
    Task["Task Class"] --> |"provides"| register["Registration Methods"]
    register --> success["register_success_conditions()"]
    register --> fail["register_fail_conditions()"]
    register --> grasp["register_graspable_objects()"]
    register --> waypoint1["register_waypoint_ability_start()"]
    register --> waypoint2["register_waypoint_ability_end()"]
    register --> waypoint3["register_waypoints_should_repeat()"]
    
    success --> |"takes"| Condition["Condition objects"]
    fail --> |"takes"| Condition
    grasp --> |"takes"| Objects["PyRep Objects"]
```

Sources: [rlbench/backend/task.py:180-259]()

## Condition System

Tasks define success and failure criteria using a system of `Condition` objects. These conditions are checked during task execution to determine if the task has been completed or failed.

### Base Condition Types

| Condition Type | Purpose | Example Use |
|----------------|---------|-------------|
| `DetectedCondition` | Checks if an object is detected by a sensor | Detecting an object has reached a target location |
| `JointCondition` | Checks if a joint has moved enough | Verifying a door or drawer has been opened |
| `NothingGrasped` | Checks if the gripper is empty | Ensuring the robot has released an object |
| `GraspedCondition` | Checks if a specific object is grasped | Verifying the robot is holding the correct object |
| `ConditionSet` | Combines multiple conditions (AND) | Creating complex success criteria |
| `OrConditions` | Combines conditions with OR logic | Providing alternative success paths |

Sources: [rlbench/backend/conditions.py:10-194]()

### Custom Conditions

Tasks can define custom conditions by extending the `Condition` class. For example, the `StackChairs` task defines a custom condition to check if chairs are properly oriented:

```mermaid
classDiagram
    class Condition {
        +condition_met() bool, bool
        +reset()
    }
    
    class CustomCondition {
        +condition_met() bool, bool
    }
    
    class ChairsOrientedCondition {
        -objs: List[Object]
        -error: float
        +condition_met() bool, bool
    }
    
    Condition <|-- CustomCondition
    Condition <|-- ChairsOrientedCondition
```

Sources: [rlbench/tasks/stack_chairs.py:15-25](), [rlbench/backend/conditions.py:10-16]()

## Task Implementations

RLBench includes over 100 pre-implemented tasks, ranging from simple tasks like reaching a target to complex multi-step tasks like preparing meals or organizing objects.

### Example: Simple Task Implementation

Here's how the `OpenWashingMachine` task is implemented:

```mermaid
graph TD
    initTask["init_task()"] --> |"gets"| joint["door_joint"]
    initTask --> |"registers"| success["JointCondition (door opened 40°)"]
    
    initEp["init_episode(index)"] --> |"returns"| descriptions["Task descriptions"]
    
    variation["variation_count()"] --> |"returns"| count["1 (single variation)"]
```

Sources: [rlbench/tasks/open_washing_machine.py:13-32]()

### Example: Complex Task with Custom Condition

The `StackChairs` task demonstrates a more complex implementation with custom success criteria:

```mermaid
graph TD
    initTask["init_task()"] --> |"gets"| chairs["chair1, chair2, chair3"]
    initTask --> |"gets"| cushions["cushions1, cushions2, cushions3"]
    initTask --> |"creates"| boundary["SpawnBoundary"]
    initTask --> |"gets"| detector["success ProximitySensor"]
    
    initTask --> |"registers"| conditions["Success Conditions:
    - chair1 detected
    - chair2 detected
    - Nothing grasped
    - Chairs properly oriented"]
    
    initEp["init_episode(index)"] --> |"sets"| colors["Random cushion colors"]
    initEp --> |"arranges"| positions["Random chair positions"]
    
    customCond["ChairsOrientedCondition"] --> conditions
```

Sources: [rlbench/tasks/stack_chairs.py:27-74]()

## Task Sets

RLBench organizes tasks into predefined sets to support different learning paradigms. Two main categories exist:

1. **Few-Shot Learning Sets (FS)**: Include both training and test tasks
2. **Multi-Task Learning Sets (MT)**: Include only training tasks

### Few-Shot Sets

| Set Name | Training Tasks | Test Tasks | Purpose |
|----------|----------------|------------|---------|
| FS10_V1 | 10 | 5 | Small few-shot learning set |
| FS25_V1 | 20 | 5 | Medium few-shot learning set |
| FS50_V1 | 45 | 5 | Large few-shot learning set |
| FS95_V1 | 95 | 5 | Comprehensive few-shot learning set |

### Multi-Task Sets

| Set Name | Training Tasks | Purpose |
|----------|----------------|---------|
| MT15_V1 | 15 | Small multi-task learning set |
| MT30_V1 | 30 | Medium multi-task learning set |
| MT55_V1 | 55 | Large multi-task learning set |
| MT100_V1 | 100 | Comprehensive multi-task learning set |

Sources: [rlbench/tasks/__init__.py:114-257]()

## Task Loading and Execution

Tasks are loaded from TTM files (CoppeliaSim model files) that define the physical setup. The task file itself defines the logic, success conditions, and variations.

```mermaid
sequenceDiagram
    participant User
    participant Env as Environment
    participant TE as TaskEnvironment
    participant Task
    participant TTM as "TTM File"
    participant SIM as "CoppeliaSim"
    
    User->>Env: get_task(task_class)
    Env->>Task: instantiate
    Task->>TTM: load()
    TTM->>SIM: import_model()
    Task->>Task: init_task()
    Env->>TE: create
    User->>TE: reset()
    TE->>Task: init_episode(variation_index)
    Task-->>TE: task descriptions
    User->>TE: step(action)
    TE->>Task: success()
    Task-->>TE: success status
```

Sources: [rlbench/backend/task.py:302-312](), [rlbench/backend/task.py:287-300]()

## Creating Custom Tasks

To create a custom task, you must extend the `Task` class and implement at least the three required methods. Here's a summary of the steps:

1. Create a class extending `Task`
2. Implement `init_task()`, `init_episode(index)`, and `variation_count()`
3. Create a TTM file defining the physical setup
4. Register success conditions, graspable objects, etc.

### Required Implementation Pattern

```mermaid
classDiagram
    class Task {
        +init_task()*
        +init_episode(index)*
        +variation_count()*
        +get_low_dim_state()
        +step()
        +cleanup()
        +success()
    }
    
    class CustomTask {
        +init_task()
        +init_episode(index)
        +variation_count()
    }
    
    Task <|-- CustomTask
```

Sources: [rlbench/backend/task.py:25-168]()

### Best Practices for Task Creation

1. Register all objects you want to be graspable with `register_graspable_objects([objects])`
2. Define clear success conditions using `register_success_conditions([conditions])`
3. If needed, define failure conditions using `register_fail_conditions([conditions])`
4. Provide clear task descriptions in `init_episode` that explain the task in natural language
5. Structure your TTM file with properly named objects for easy reference

## Conclusion

The RLBench task system provides a flexible and extensible framework for defining robotic manipulation challenges. With over 100 pre-implemented tasks and the ability to create custom tasks, it supports a wide range of research paradigms from few-shot learning to multi-task learning.

For more information on task success conditions, see [Success Conditions](#3.3). To understand how to use tasks with the environment system, see [Environment](#2.1).

---

# Page: Task System

# Task System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlbench/backend/conditions.py](rlbench/backend/conditions.py)
- [rlbench/backend/task.py](rlbench/backend/task.py)
- [rlbench/tasks/beat_the_buzz.py](rlbench/tasks/beat_the_buzz.py)

</details>



The Task System is a core component of RLBench that allows users to define robotic manipulation tasks. It provides the infrastructure for specifying task behaviors, success conditions, and episode variations. This document explains the architecture of the Task class, how to implement custom tasks, and the relationship between tasks and conditions.

For information about predefined task sets used in few-shot and multi-task learning, see [Task Sets](#3.2).

## Task Class Architecture

The Task class serves as the base class for all robotic manipulation tasks in RLBench. It defines the interface for task initialization, episode management, and success/failure evaluation.

```mermaid
classDiagram
    class Task {
        -PyRep pyrep
        -Robot robot
        -String name
        -List~Condition~ _success_conditions
        -List~Condition~ _fail_conditions
        -List~Object~ _graspable_objects
        -Dict _waypoint_abilities_start
        -Dict _waypoint_abilities_end
        +init_task()
        +init_episode(index)
        +variation_count()
        +success()
        +register_success_conditions(conditions)
        +register_fail_conditions(conditions)
        +register_graspable_objects(objects)
        +get_waypoints()
    }
    
    class Condition {
        +condition_met()
        +reset()
    }
    
    class DetectedCondition {
        -Object _obj
        -ProximitySensor _detector
        +condition_met()
    }
    
    class NothingGrasped {
        -Gripper _gripper
        +condition_met()
    }
    
    class ConditionSet {
        -List~Condition~ _conditions
        +condition_met()
        +reset()
    }
    
    class CustomTask {
        +init_task()
        +init_episode(index)
        +variation_count()
    }
    
    Task <|-- CustomTask : extends
    Task --> "0..*" Condition : uses
    Condition <|-- DetectedCondition
    Condition <|-- NothingGrasped
    Condition <|-- ConditionSet
```

Task Class Relationships

Sources: [rlbench/backend/task.py:25-416](), [rlbench/backend/conditions.py:10-194]()

## Task Lifecycle

The lifecycle of a task in RLBench involves several stages, from initialization to episode execution and cleanup.

```mermaid
sequenceDiagram
    participant User
    participant Environment as "Environment"
    participant TaskEnv as "TaskEnvironment"
    participant Task as "Task Class"
    participant Conditions as "Conditions"

    User->>Environment: get_task(task_name)
    Environment->>Task: load()
    Task-->>Environment: base_object
    Environment->>TaskEnv: create(task)
    TaskEnv->>Task: init_task()
    Task->>Conditions: register_success_conditions()
    Task->>Conditions: register_fail_conditions()
    Task->>Task: register_graspable_objects()
    
    User->>TaskEnv: reset()
    TaskEnv->>Task: init_episode(index)
    Task-->>TaskEnv: descriptions
    
    loop During Episode
        User->>TaskEnv: step(action)
        TaskEnv->>Task: success()
        Task->>Conditions: condition_met()
        Conditions-->>Task: status
        Task-->>TaskEnv: success_status
    end
    
    User->>TaskEnv: reset()
    TaskEnv->>Task: cleanup_()
    Task->>Conditions: reset()
```

Task Execution Flow

Sources: [rlbench/backend/task.py:53-74](), [rlbench/backend/task.py:287-300](), [rlbench/backend/task.py:319-323]()

## Task Required Methods

When implementing a custom task by extending the `Task` class, there are three abstract methods that must be implemented:

| Method | Description | Return Type |
|--------|-------------|-------------|
| `init_task()` | Called once when the task is loaded. Used to grab references to objects, set success conditions, and register graspable objects. | None |
| `init_episode(index)` | Called each time the scene is reset. Defines how the task changes across variations. | List[str] (task descriptions) |
| `variation_count()` | Specifies the number of variations for the task. | int |

Sources: [rlbench/backend/task.py:53-82]()

## Success and Failure Conditions System

The Task System uses a flexible condition system to determine when a task has been successfully completed or has failed. Conditions are objects that implement the `Condition` interface.

```mermaid
classDiagram
    class Condition {
        +condition_met() tuple
        +reset() void
    }
    
    class DetectedCondition {
        -Object _obj
        -ProximitySensor _detector
        -bool _negated
        +condition_met() tuple
    }
    
    class JointCondition {
        -Joint _joint
        -float _original_pos
        -float _pos
        +condition_met() tuple
    }
    
    class NothingGrasped {
        -Gripper _gripper
        +condition_met() tuple
    }
    
    class GraspedCondition {
        -Gripper _gripper
        -int _object_handle
        +condition_met() tuple
    }
    
    class ConditionSet {
        -List~Condition~ _conditions
        -bool _order_matters
        -bool _simultaneously_met
        -int _current_condition_index
        +condition_met() tuple
        +reset() void
    }
    
    class OrConditions {
        -List~Condition~ _conditions
        +condition_met() tuple
        +reset() void
    }
    
    Condition <|-- DetectedCondition
    Condition <|-- JointCondition
    Condition <|-- NothingGrasped
    Condition <|-- GraspedCondition
    Condition <|-- ConditionSet
    Condition <|-- OrConditions
    
    ConditionSet --> "1..*" Condition : contains
    OrConditions --> "1..*" Condition : contains
```

Condition Class Hierarchy

Sources: [rlbench/backend/conditions.py:10-194](), [rlbench/backend/task.py:180-199]()

Tasks register success and failure conditions through the following methods:

```python
# Register success conditions
self.register_success_conditions([condition1, condition2, ...])

# Register failure conditions
self.register_fail_conditions([condition1, condition2, ...])
```

The task is considered successful when all the registered success conditions are met. Similarly, the task is considered failed when all the registered failure conditions are met.

Sources: [rlbench/backend/task.py:180-199](), [rlbench/backend/task.py:287-300]()

## Waypoint System

Tasks in RLBench use waypoints to define the path that the robot should follow during demonstrations. Waypoints are defined in the task's TTM file and are used to guide the robot's movements.

```mermaid
graph TD
    subgraph "Waypoint System"
        Task["Task"]
        Waypoint["Waypoint"]
        Point["Point"]
        PredefinedPath["PredefinedPath"]
        WaypointAbility["Waypoint Abilities"]
    end
    
    Task -->|"get_waypoints()"| Waypoint
    Waypoint -->|"extends"| Point
    Waypoint -->|"extends"| PredefinedPath
    Task -->|"register_waypoint_ability_start()"| WaypointAbility
    Task -->|"register_waypoint_ability_end()"| WaypointAbility
    WaypointAbility -->|"executes at"| Waypoint
```

Waypoint System

Sources: [rlbench/backend/task.py:215-251](), [rlbench/backend/task.py:371-415]()

Waypoints in the task scene are named sequentially as `waypoint0`, `waypoint1`, etc. The Task system automatically collects these waypoints and creates a list of `Waypoint` objects.

Tasks can register abilities to be executed at specific waypoints:

```python
# Register a function to be called before moving to a waypoint
self.register_waypoint_ability_start(waypoint_index, function)

# Register a function to be called after moving to a waypoint
self.register_waypoint_ability_end(waypoint_index, function)
```

These functions are useful for implementing complex behaviors at specific points in the task demonstration.

Sources: [rlbench/backend/task.py:215-239]()

## Implementing Custom Tasks

Creating a custom task involves extending the `Task` class and implementing the required methods. Here's an example using the BeatTheBuzz task:

```mermaid
classDiagram
    class Task {
        +init_task()
        +init_episode(index)
        +variation_count()
        +register_success_conditions(conditions)
        +register_fail_conditions(conditions)
        +register_graspable_objects(objects)
    }
    
    class BeatTheBuzz {
        +init_task()
        +init_episode(index)
        +variation_count()
    }
    
    Task <|-- BeatTheBuzz
```

Custom Task Implementation

Sources: [rlbench/tasks/beat_the_buzz.py:1-36]()

In the `init_task()` method, the task typically:
1. Gets references to objects in the scene
2. Registers graspable objects
3. Sets up success and failure conditions

In the `init_episode(index)` method, the task:
1. Sets up the scene for the specific variation
2. Returns a list of task descriptions

In the `variation_count()` method, the task simply returns the number of variations.

Example (from BeatTheBuzz):

```python
def init_task(self) -> None:
    middle_sensor = ProximitySensor('middle_sensor')
    right_sensor = ProximitySensor('right_sensor')
    wand = Shape('wand')
    self.register_graspable_objects([wand])
    self.register_fail_conditions(
        [DetectedCondition(wand, middle_sensor)])
    self.register_success_conditions(
        [DetectedCondition(wand, right_sensor),
         NothingGrasped(self.robot.gripper)])
```

Sources: [rlbench/tasks/beat_the_buzz.py:10-19]()

## Task State Management

Tasks in RLBench can manage and restore their state, which is useful for resetting the environment between episodes or for capturing the state at specific points in time.

```mermaid
sequenceDiagram
    participant TaskEnv as "TaskEnvironment"
    participant Task as "Task"
    participant Base as "Base Object"
    
    TaskEnv->>Task: get_state()
    Task->>Base: get_objects_in_tree()
    Base-->>Task: objects
    Task->>Base: get_configuration_tree()
    Base-->>Task: configuration_tree
    Task-->>TaskEnv: (configuration_tree, object_count)
    
    TaskEnv->>Task: restore_state(state)
    Task->>Base: get_objects_in_tree()
    Base-->>Task: objects
    Task->>PyRep: set_configuration_tree(state[0])
```

Task State Management Flow

Sources: [rlbench/backend/task.py:338-349]()

The `get_state()` method captures the current state of all objects in the task, while the `restore_state()` method restores a previously captured state.

## Integration with Environment System

The Task System integrates closely with the Environment and TaskEnvironment classes in RLBench.

```mermaid
graph TD
    subgraph "Core System Integration"
        Environment["Environment"]
        TaskEnv["TaskEnvironment"]
        Task["Task Class"]
        Scene["Scene"]
        Robot["Robot"]
        Observation["Observation"]
    end
    
    Environment -->|"creates"| TaskEnv
    TaskEnv -->|"manages"| Task
    TaskEnv -->|"uses"| Scene
    Task -->|"uses"| Robot
    Scene -->|"loads"| Task
    Scene -->|"generates"| Observation
    Task -->|"decorates"| Observation
```

System Integration

The Environment class is responsible for loading tasks, creating a TaskEnvironment instance, and setting up the Scene. The TaskEnvironment manages the interaction between the Task and Scene, handling the execution of steps and the collection of observations.

The Task class can also decorate observations through its `decorate_observation()` method, allowing tasks to add task-specific information to the observation.

## Summary

The Task System in RLBench provides a flexible framework for defining robotic manipulation tasks. By extending the Task class and implementing the required methods, users can create a wide variety of tasks with custom behaviors and success conditions.

Key features of the Task System include:
- A declarative approach to specifying success and failure conditions
- Support for waypoints and waypoint abilities
- Flexible episode variations
- State management for task reset and replay
- Integration with the broader RLBench environment

For more information on specific task implementations, see [Example Tasks](#3.4).

---

# Page: Task Sets

# Task Sets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [rlbench/task_ttms/open_washing_machine.ttm](rlbench/task_ttms/open_washing_machine.ttm)
- [rlbench/task_ttms/stack_chairs.ttm](rlbench/task_ttms/stack_chairs.ttm)
- [rlbench/tasks/__init__.py](rlbench/tasks/__init__.py)
- [rlbench/tasks/open_washing_machine.py](rlbench/tasks/open_washing_machine.py)
- [rlbench/tasks/stack_chairs.py](rlbench/tasks/stack_chairs.py)

</details>



This page describes the predefined task sets provided by RLBench for facilitating few-shot learning and multi-task learning research. Task sets are organized collections of robotic manipulation tasks designed to enable systematic evaluation of learning algorithms. For details on individual task implementation, see [Task System](#3.1).

## Overview

RLBench provides two types of task sets:

1. **Few-Shot Learning (FS) Task Sets**: Collections containing both training and test tasks, designed for evaluating how well policies trained on one set of tasks generalize to new, unseen tasks.

2. **Multi-Task Learning (MT) Task Sets**: Collections containing only training tasks, designed for developing a single policy that can perform multiple tasks.

## Task Set Organization

The following diagram illustrates the organization and relationships between the different task sets:

```mermaid
graph TD
    subgraph "Few-Shot Learning Task Sets"
        FS10["FS10_V1<br>10 train + 5 test tasks"]
        FS25["FS25_V1<br>25 train + 5 test tasks"]
        FS50["FS50_V1<br>50 train + 5 test tasks"]
        FS95["FS95_V1<br>95 train + 5 test tasks"]
        
        FS10 -->|"includes all tasks from"| FS25
        FS25 -->|"includes all tasks from"| FS50
        FS50 -->|"includes all tasks from"| FS95
    end
    
    subgraph "Multi-Task Learning Task Sets"
        MT15["MT15_V1<br>15 tasks from FS10"]
        MT30["MT30_V1<br>30 tasks from FS25"]
        MT55["MT55_V1<br>55 tasks from FS50"]
        MT100["MT100_V1<br>100 tasks from FS95"]
        
        MT15 -->|"subset of"| MT30
        MT30 -->|"subset of"| MT55
        MT55 -->|"subset of"| MT100
    end
    
    FS10 -->|"train+test tasks"| MT15
    FS25 -->|"train+test tasks"| MT30
    FS50 -->|"train+test tasks"| MT55
    FS95 -->|"train+test tasks"| MT100
```

Sources: [rlbench/tasks/__init__.py:114-257]()

## Implementation Details

The task sets are implemented as Python dictionaries in the RLBench codebase. Each dictionary contains keys for 'train' and 'test' (for FS sets) or just 'train' (for MT sets), with values being lists of task classes.

```mermaid
classDiagram
    class "FS Task Set" {
        train: List[TaskClass]
        test: List[TaskClass]
    }
    
    class "MT Task Set" {
        train: List[TaskClass]
    }
    
    class "Task Classes" {
        ReachTarget
        StackBlocks
        OpenDoor
        etc...
    }
    
    "FS Task Set" --> "Task Classes" : references
    "MT Task Set" --> "Task Classes" : references
```

Sources: [rlbench/tasks/__init__.py:114-257]()

### Few-Shot Learning Task Sets

RLBench provides four Few-Shot Learning Task Sets of increasing size:

- **FS10_V1**: 10 training tasks + 5 test tasks
- **FS25_V1**: 25 training tasks + 5 test tasks
- **FS50_V1**: 50 training tasks + 5 test tasks
- **FS95_V1**: 95 training tasks + 5 test tasks

Each larger set includes all the tasks from the smaller sets, plus additional tasks, creating a continuum of complexity for research. The test tasks are intended to evaluate how well a policy trained on the training tasks can generalize to unseen tasks.

### Multi-Task Learning Task Sets

RLBench provides four Multi-Task Learning Task Sets:

- **MT15_V1**: 15 training tasks (all training and test tasks from FS10_V1)
- **MT30_V1**: 30 training tasks (all training and test tasks from FS25_V1)
- **MT55_V1**: 55 training tasks (all training and test tasks from FS50_V1)
- **MT100_V1**: 100 training tasks (all training and test tasks from FS95_V1)

Multi-Task Learning sets combine both training and test tasks from the corresponding Few-Shot Learning sets into a single training set, since the goal is to master all tasks rather than generalize to new ones.

## Code Structure

Here's how task sets are defined in the codebase:

```python
# Example: FS10_V1 definition
FS10_V1 = {
    'train': [
        ReachTarget,
        CloseBox,
        CloseMicrowave,
        # ...more task classes
    ],
    'test': [
        OpenBox,
        OpenMicrowave,
        # ...more task classes
    ]
}

# Example: How MT15_V1 derives from FS10_V1
MT15_V1 = {
    'train': FS10_V1['train'] + FS10_V1['test']
}
```

Sources: [rlbench/tasks/__init__.py:114-134](), [rlbench/tasks/__init__.py:242-244]()

## Usage Examples

### Using Few-Shot Learning Task Sets

```python
from rlbench.action_modes.action_mode import MoveArmThenGripper
from rlbench.action_modes.arm_action_modes import JointVelocity
from rlbench.action_modes.gripper_action_modes import Discrete
from rlbench.environment import Environment
from rlbench.tasks import FS10_V1

# Set up the environment
action_mode = MoveArmThenGripper(
  arm_action_mode=JointVelocity(),
  gripper_action_mode=Discrete()
)
env = Environment(action_mode)
env.launch()

# Get the train and test task classes
train_tasks = FS10_V1['train']
test_tasks = FS10_V1['test']

# Sample usage: Training on a random training task
import numpy as np
task_to_train = np.random.choice(train_tasks, 1)[0]
task = env.get_task(task_to_train)
task.sample_variation()  # Random variation
descriptions, obs = task.reset()
```

Sources: [README.md:151-173]()

### Using Multi-Task Learning Task Sets

```python
from rlbench.action_modes.action_mode import MoveArmThenGripper
from rlbench.action_modes.arm_action_modes import JointVelocity
from rlbench.action_modes.gripper_action_modes import Discrete
from rlbench.environment import Environment
from rlbench.tasks import MT15_V1

# Set up the environment
action_mode = MoveArmThenGripper(
  arm_action_mode=JointVelocity(),
  gripper_action_mode=Discrete()
)
env = Environment(action_mode)
env.launch()

# Get the training task classes
train_tasks = MT15_V1['train']

# Sample usage: Training on a random task from the set
import numpy as np
task_to_train = np.random.choice(train_tasks, 1)[0]
task = env.get_task(task_to_train)
task.sample_variation()  # Random variation
descriptions, obs = task.reset()
```

Sources: [README.md:277-297]()

## Task Set Composition

### FS10_V1 Task Set

| Training Tasks | Test Tasks |
|----------------|------------|
| ReachTarget | OpenBox |
| CloseBox | OpenMicrowave |
| CloseMicrowave | UnplugCharger |
| PlugChargerInPowerSupply | ToiletSeatUp |
| ToiletSeatDown | OpenFridge |
| TakeUmbrellaOutOfUmbrellaStand | |
| PutUmbrellaInUmbrellaStand | |
| SlideCabinetOpen | |
| CloseFridge | |
| PickAndLift | |

Sources: [rlbench/tasks/__init__.py:114-134]()

### FS25_V1 Task Set

This set includes all tasks from FS10_V1, plus:

| Additional Training Tasks | Test Tasks |
|---------------------------|------------|
| TurnTap | LightBulbOut |
| LightBulbIn | TvOn |
| BasketballInHoop | OpenOven |
| OpenWindow | OpenDoor |
| CloseDoor | TakeItemOutOfDrawer |
| PushButton | |
| PutItemInDrawer | |
| OpenDrawer | |
| CloseDrawer | |
| TurnOvenOn | |

Sources: [rlbench/tasks/__init__.py:136-156]()

For FS50_V1, FS95_V1, and the MT task sets, the pattern of construction is the same: each builds upon the previous sets.

## Task Example

To illustrate what a task looks like, here's an example of the `OpenWashingMachine` task:

```python
class OpenWashingMachine(Task):
    def init_task(self) -> None:
        self.joint = Joint('door_joint')
        self.register_success_conditions([
            JointCondition(self.joint, np.deg2rad(40))
        ])

    def init_episode(self, index: int) -> List[str]:
        return ['open washing machine',
                'open the washing machine door',
                'pull the washing machine door open']

    def variation_count(self) -> int:
        return 1
```

Sources: [rlbench/tasks/open_washing_machine.py:13-27]()

Each task in the task sets follows a similar pattern, defining:
1. Success conditions
2. Natural language descriptions
3. Variations (if any)

This task structure allows for the creation of diverse task sets that can be used for few-shot learning and multi-task learning research.

---

# Page: Success Conditions

# Success Conditions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlbench/backend/conditions.py](rlbench/backend/conditions.py)
- [rlbench/backend/task.py](rlbench/backend/task.py)
- [rlbench/tasks/beat_the_buzz.py](rlbench/tasks/beat_the_buzz.py)

</details>



This page documents the success condition system in RLBench, which allows task developers to define specific criteria that must be met for a task to be considered successfully completed. Success conditions form a crucial part of task definition, enabling automatic evaluation of task completion during training and testing of robotic agents.

For information about defining complete tasks, see [Task System](#3.1). For details on task variations, see [Task Sets](#3.2).

## 1. Overview of the Condition System

Success conditions in RLBench provide a framework for specifying when a task has been successfully completed. This allows for automatic evaluation of agent performance without human intervention. The condition system is built around the `Condition` base class and its various implementations.

```mermaid
graph TD
    subgraph "Task"
        T["Task Class"] --> |"registers"| SC["Success Conditions"]
        T --> |"registers"| FC["Fail Conditions"]
        T --> |"checks"| S["success()"]
    end

    subgraph "Condition System"
        C["Condition Base Class"] --> |"implements"| DC["DetectedCondition"]
        C --> |"implements"| JC["JointCondition"]
        C --> |"implements"| NG["NothingGrasped"]
        C --> |"implements"| GC["GraspedCondition"]
        C --> |"implements"| CS["ConditionSet"]
        C --> |"implements"| OC["OrConditions"]
        C --> |"implements"| EC["EmptyCondition"]
        C --> |"implements"| FC["FollowCondition"]
    end

    SC --> |"uses"| C
    FC --> |"uses"| C
```

The condition system enables tasks to define both success and failure criteria. Each condition type implements the `condition_met()` method, which returns whether the condition is satisfied at the current timestep.

Sources: [rlbench/backend/conditions.py:10-16](). [rlbench/backend/task.py:180-193]()

## 2. Condition Base Class

All conditions inherit from the `Condition` base class, which defines the common interface:

```mermaid
classDiagram
    class Condition {
        +condition_met() tuple[bool, bool]
        +reset() void
    }
    
    class SubclassedCondition {
        -_specific_attributes
        +condition_met() tuple[bool, bool]
        +reset() void
    }
    
    Condition <|-- SubclassedCondition
```

The `condition_met()` method returns a tuple of two booleans:
1. The first boolean indicates whether the condition is currently met
2. The second boolean indicates whether the task should terminate (typically for failure conditions)

The `reset()` method is used to clear any state stored by conditions between episodes.

Sources: [rlbench/backend/conditions.py:10-16]()

## 3. Registering Conditions in Tasks

Tasks register success and failure conditions during initialization using the `register_success_conditions()` and `register_fail_conditions()` methods:

```mermaid
sequenceDiagram
    participant Task
    participant SuccessConditions
    participant FailConditions
    
    Note over Task: init_task() method
    Task->>Task: Create condition instances
    Task->>SuccessConditions: register_success_conditions([conditions])
    Task->>FailConditions: register_fail_conditions([conditions])
    
    Note over Task: During episode execution
    loop Each timestep
        Task->>SuccessConditions: Check if all success conditions met
        Task->>FailConditions: Check if any fail conditions met
        alt Any fail condition met
            Task->>Task: Task fails and terminates
        else All success conditions met
            Task->>Task: Task succeeds and terminates
        else Otherwise
            Task->>Task: Task continues
        end
    end
```

When registering conditions, they are provided as a list, and the task will only be considered successful when all success conditions are met (logical AND). Similarly, a task will fail if any of the fail conditions are met.

Sources: [rlbench/backend/task.py:180-193](), [rlbench/backend/task.py:287-300]()

## 4. Condition Types

RLBench provides several condition types to cover common scenarios in robotic manipulation tasks.

### 4.1 DetectedCondition

Checks if an object is detected by a proximity sensor:

```python
DetectedCondition(obj, detector, negated=False)
```

- `obj`: The object that should be detected
- `detector`: The proximity sensor
- `negated`: If True, the condition is met when the object is NOT detected

### 4.2 JointCondition

Checks if a joint has moved by a certain amount from its original position:

```python
JointCondition(joint, position)
```

- `joint`: The joint to monitor
- `position`: The threshold amount of movement (in radians for revolute joints, meters for prismatic joints)

### 4.3 NothingGrasped

Checks if the gripper is not grasping any objects:

```python
NothingGrasped(gripper)
```

- `gripper`: The robot's gripper

### 4.4 GraspedCondition

Checks if a specific object is being grasped:

```python
GraspedCondition(gripper, object)
```

- `gripper`: The robot's gripper
- `object`: The object that should be grasped

### 4.5 DetectedSeveralCondition

Checks if a minimum number of objects are detected by a proximity sensor:

```python
DetectedSeveralCondition(objects, detector, number_needed)
```

- `objects`: List of objects to check
- `detector`: The proximity sensor
- `number_needed`: Minimum number of objects that need to be detected

### 4.6 EmptyCondition

Checks if a container is empty:

```python
EmptyCondition(container)
```

- `container`: A list that should be empty

### 4.7 FollowCondition

Checks if an object follows a specified path:

```python
FollowCondition(obj, points, relative_to=None, delta_limit=0.01, start_after_first=True)
```

- `obj`: The object to track
- `points`: List of points defining the path
- `relative_to`: Optional reference frame
- `delta_limit`: Maximum allowed distance from path
- `start_after_first`: If True, only starts checking after reaching first point

Sources: [rlbench/backend/conditions.py:19-145]()

## 5. Combining Conditions

RLBench provides two ways to combine multiple conditions:

### 5.1 ConditionSet

Combines multiple conditions with logical AND or sequentially:

```python
ConditionSet(conditions, order_matters=False, simultaneously_met=True)
```

- `conditions`: List of conditions to combine
- `order_matters`: If True, conditions must be met in the order provided
- `simultaneously_met`: If True, all conditions must be met at the same time

### 5.2 OrConditions

Combines multiple conditions with logical OR:

```python
OrConditions(conditions)
```

- `conditions`: List of conditions, where only one needs to be met

Sources: [rlbench/backend/conditions.py:146-194]()

## 6. Task Success Evaluation

The `success()` method in the `Task` class evaluates all registered success and fail conditions:

```mermaid
flowchart TD
    Start["Task.success()"] --> CheckFail["Check fail conditions"]
    CheckFail --> FailDecision{"Any fail\ncondition met?"}
    FailDecision -->|"Yes"| ReturnFail["Return (False, True)"]
    FailDecision -->|"No"| CheckSuccess["Check success conditions"]
    CheckSuccess --> SuccessDecision{"All success\nconditions met?"}
    SuccessDecision -->|"Yes"| ReturnSuccess["Return (True, True)"]
    SuccessDecision -->|"No"| ReturnContinue["Return (False, False)"]
```

The `success()` method returns a tuple of two booleans:
1. Whether the task is currently successful
2. Whether the task should terminate (either from success or failure)

Sources: [rlbench/backend/task.py:287-300]()

## 7. Example: Registering Conditions

Here's an example from the "Beat The Buzz" task, which demonstrates how to register both success and fail conditions:

```python
def init_task(self) -> None:
    middle_sensor = ProximitySensor('middle_sensor')
    right_sensor = ProximitySensor('right_sensor')
    wand = Shape('wand')
    self.register_graspable_objects([wand])
    self.register_fail_conditions(
        [DetectedCondition(wand, middle_sensor)])
    self.register_success_conditions(
        [DetectedCondition(wand, right_sensor),
         NothingGrasped(self.robot.gripper)])
```

In this task:
- The task fails if the wand touches the middle sensor
- The task succeeds if the wand is detected by the right sensor AND the gripper is not grasping anything

Sources: [rlbench/tasks/beat_the_buzz.py:10-19]()

## 8. Best Practices

When implementing success conditions for tasks:

1. **Define clear success criteria**: Each task should have well-defined conditions that mark completion.

2. **Consider fail conditions**: For tasks where certain actions should cause immediate failure, register them as fail conditions.

3. **Combine conditions when necessary**: Use `ConditionSet` or `OrConditions` to create more complex success criteria.

4. **Register conditions in init_task()**: Always register your conditions in the `init_task()` method, not in `init_episode()`.

5. **Keep performance in mind**: Conditions are checked every timestep, so ensure they are computationally efficient.

6. **Clear state between episodes**: If your conditions maintain state, implement the `reset()` method.

Sources: [rlbench/backend/task.py:53-60](), [rlbench/backend/conditions.py:146-194]()

---

# Page: Example Tasks

# Example Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlbench/backend/waypoints.py](rlbench/backend/waypoints.py)
- [rlbench/task_ttms/hang_frame_on_hanger.ttm](rlbench/task_ttms/hang_frame_on_hanger.ttm)
- [rlbench/task_ttms/lift_numbered_block.ttm](rlbench/task_ttms/lift_numbered_block.ttm)
- [rlbench/task_ttms/stack_blocks.ttm](rlbench/task_ttms/stack_blocks.ttm)
- [rlbench/tasks/block_pyramid.py](rlbench/tasks/block_pyramid.py)
- [rlbench/tasks/hang_frame_on_hanger.py](rlbench/tasks/hang_frame_on_hanger.py)
- [rlbench/tasks/lamp_off.py](rlbench/tasks/lamp_off.py)
- [rlbench/tasks/lamp_on.py](rlbench/tasks/lamp_on.py)
- [rlbench/tasks/lift_numbered_block.py](rlbench/tasks/lift_numbered_block.py)
- [rlbench/tasks/open_oven.py](rlbench/tasks/open_oven.py)
- [rlbench/tasks/stack_blocks.py](rlbench/tasks/stack_blocks.py)
- [rlbench/tasks/stack_wine.py](rlbench/tasks/stack_wine.py)
- [rlbench/tasks/take_off_weighing_scales.py](rlbench/tasks/take_off_weighing_scales.py)
- [tests/demos/test_demos.py](tests/demos/test_demos.py)

</details>



This page provides an in-depth look at the example tasks included in RLBench. These tasks serve as concrete implementations of the Task class framework discussed in [Task System](#3.1) and demonstrate how to create diverse manipulation tasks of varying complexity. They can be used as templates when creating your own custom tasks.

## Task Structure Overview

All tasks in RLBench inherit from the base `Task` class and implement a common set of methods. A typical task structure contains:

```mermaid
classDiagram
    class Task {
        +init_task()
        +init_episode(index)
        +variation_count()
        +step()
        +base_rotation_bounds()
        +is_static_workspace()
    }
    
    class ExampleTask {
        -task_objects
        -success_detectors
        +init_task()
        +init_episode(index)
        +variation_count()
        +step()
        +custom_helper_methods()
    }
    
    Task <|-- ExampleTask
```

The essential methods that custom tasks must implement:

- **init_task()**: Called once when the task is initialized. Used to set up task-specific objects, register graspable objects, and define waypoints.
- **init_episode(index)**: Called at the start of each episode. Sets up task variations, object positions, and returns a list of textual descriptions of the task.
- **variation_count()**: Returns the number of task variations available.

Optional methods include:
- **step()**: Called during each simulation step. Can be used to implement dynamic behavior.
- **base_rotation_bounds()**: Defines the allowable rotation range for the robot base.
- **is_static_workspace()**: Indicates if the workspace is static or changes between episodes.

Sources: [rlbench/backend/task.py](), [rlbench/tasks/stack_blocks.py](), [rlbench/tasks/lamp_on.py]()

## Common Task Patterns

Example tasks in RLBench follow several common patterns:

### 1. Object Initialization and Registration

Tasks typically initialize objects by accessing them through their names in the simulation:

```mermaid
flowchart TD
    A["Task Initialization"] --> B["Create Shape/Proximity Sensor References"]
    B --> C["Register Graspable Objects"]
    C --> D["Register Waypoints (if needed)"]
    D --> E["Set up Success Conditions"]
```

### 2. Success Conditions

Tasks use various types of conditions to define when they are successfully completed:

```mermaid
flowchart TD
    A["Success Conditions"] --> B["DetectedCondition"]
    A --> C["GraspedCondition"]
    A --> D["NothingGrasped"]
    A --> E["JointCondition"]
    A --> F["DetectedSeveralCondition"]
    A --> G["ConditionSet (Combines Multiple)"]
    
    B["DetectedCondition (Object detected by sensor)"]
    C["GraspedCondition (Object is grasped)"]
    D["NothingGrasped (Gripper is empty)"]
    E["JointCondition (Joint at specific position)"]
    F["DetectedSeveralCondition (Several objects detected)"]
    G["ConditionSet (Combines Multiple)"]
```

### 3. Episode Variation Handling

Tasks implement variations through the `init_episode` method, typically using the `index` parameter to select which variation to use:

```mermaid
flowchart TD
    A["init_episode(index)"] --> B["Determine Variation Parameters"]
    B --> C["Configure Objects for Variation"]
    C --> D["Set Object Positions/Colors"]
    D --> E["Register Success Conditions"]
    E --> F["Return Task Descriptions"]
```

Sources: [rlbench/backend/conditions.py](), [rlbench/tasks/stack_blocks.py:36-73](), [rlbench/tasks/lamp_on.py:16-24]()

## Example Task: Stack Blocks

The `StackBlocks` task is a comprehensive example that demonstrates many core RLBench features. The task requires stacking a specific number of colored blocks on top of each other.

### Task Structure

```mermaid
classDiagram
    class StackBlocks {
        -blocks_stacked: int
        -target_blocks: List[Shape]
        -distractors: List[Shape]
        -boundaries: List[Shape]
        -blocks_to_stack: int
        +init_task()
        +init_episode(index)
        +variation_count()
        -_move_above_next_target()
        -_move_above_drop_zone()
        -_is_last()
        -_repeat()
    }
    
    class Task {
        +init_task()
        +init_episode(index)
        +variation_count()
        +register_graspable_objects()
        +register_success_conditions()
        +register_waypoint_ability_start()
        +register_waypoints_should_repeat()
    }
    
    Task <|-- StackBlocks
```

### Key Components

1. **Task Initialization**:
   - The task creates references to target blocks, distractor blocks, and boundaries
   - It registers target blocks and distractors as graspable objects
   - It sets up waypoints with specific abilities for block movement

2. **Episode Initialization**:
   - Determines how many blocks to stack (2-4) based on the index
   - Sets the color of the target blocks based on the index
   - Spawns blocks within boundaries with minimum distances
   - Sets up success conditions using `DetectedSeveralCondition` and `NothingGrasped`

3. **Success Condition**:
   - The task is successful when the specified number of blocks are detected by the success sensor and nothing is grasped

4. **Waypoint System**:
   - Uses custom helper methods to dynamically position waypoints based on the current block being stacked
   - Implements a repeating sequence for stacking multiple blocks

### Implementation Details

- The stacking sequence is controlled through waypoint abilities registered in `init_task()`:
  ```python
  self.register_waypoint_ability_start(0, self._move_above_next_target)
  self.register_waypoint_ability_start(3, self._move_above_drop_zone)
  self.register_waypoint_ability_start(5, self._is_last)
  self.register_waypoints_should_repeat(self._repeat)
  ```

- The task has multiple variations based on color and number of blocks:
  ```python
  def variation_count(self) -> int:
      return len(colors) * MAX_STACKED_BLOCKS
  ```

- Task provides multiple description phrases for the same task variation:
  ```python
  return ['stack %d %s blocks' % (self.blocks_to_stack, color_name),
          'place %d of the %s cubes on top of each other'
          % (self.blocks_to_stack, color_name),
          '...and more descriptions...']
  ```

Sources: [rlbench/tasks/stack_blocks.py](), [rlbench/backend/waypoints.py]()

## Example Task: Lift Numbered Block

The `LiftNumberedBlock` task demonstrates a simpler interaction pattern. The task requires locating and lifting a specific numbered block.

### Task Structure

```mermaid
flowchart TD
    A["LiftNumberedBlock Task"] --> B["Initialize blocks, anchor points,\nboundary, and success detector"]
    B --> C["Set up success condition for\nspecific numbered block"]
    C --> D["Position waypoint above\ntarget block"]
    D --> E["Detect when block is\ngrasped and lifted"]
```

### Key Components

1. **Task Initialization**:
   - Creates references to blocks with numbers 1-3
   - Sets up anchor points corresponding to each block
   - Creates a spawn boundary for randomizing block positions
   - Registers blocks as graspable objects

2. **Episode Initialization**:
   - Selects a specific block based on the index
   - Randomizes the position of all blocks within the boundary
   - Positions a waypoint above the target block
   - Sets up success conditions for the specific block

3. **Success Condition**:
   - Combines `GraspedCondition` and `DetectedCondition`
   - Block must be both grasped and detected in a specific area

### Implementation Details

The task combines multiple conditions for success - the block must be grasped and lifted to a specific height:

```python
self.register_success_conditions([
    GraspedCondition(self.robot.gripper, target_block),
    DetectedCondition(target_block, self._success_detector)
])
```

Each block has a corresponding anchor point that helps position the waypoint:

```python
self._w1.set_pose(self._anchor[index].get_pose())
```

Sources: [rlbench/tasks/lift_numbered_block.py]()

## Example Task: Lamp Control

The `LampOn` and `LampOff` tasks demonstrate how to use joint conditions and dynamic visual feedback.

### Task Structure

```mermaid
classDiagram
    class Task {
        +init_task()
        +init_episode(index)
        +variation_count()
        +step()
    }
    
    class LampOn {
        -bulb_glass_visual: Shape
        -joint: Joint
        -condition: JointCondition
        +init_task()
        +init_episode(index)
        +variation_count()
        +step()
    }
    
    class LampOff {
        -bulb_glass_visual: Shape
        -joint: Joint
        -condition: JointCondition
        +init_task()
        +init_episode(index)
        +variation_count()
        +step()
    }
    
    Task <|-- LampOn
    Task <|-- LampOff
```

### Key Components

1. **Visual Feedback**:
   - The lamp bulb color changes based on the task state
   - `LampOn` starts with a black bulb and turns white when successful
   - `LampOff` starts with a white bulb and turns black when successful

2. **Joint Condition**:
   - Uses a `JointCondition` to detect when a button is pressed
   - Different from object detection used in other tasks

3. **Dynamic Behavior**:
   - Uses the `step()` method to update the visual appearance based on the current state

### Implementation Details

The `step()` method continuously checks the joint condition and updates the lamp appearance:

```python
def step(self) -> None:
    if self.condition.condition_met()[0]:
        self.bulb_glass_visual.set_color([1, 1, 1])  # For LampOn
        # Or [0, 0, 0] for LampOff
```

This demonstrates how tasks can have dynamic visual feedback during execution.

Sources: [rlbench/tasks/lamp_on.py](), [rlbench/tasks/lamp_off.py]()

## Complex Example: Take Off Weighing Scales

This task demonstrates more advanced dynamics and object interactions, requiring the robot to take specific peppers off a weighing scale.

### Key Components

1. **Dynamic Scale Needle**:
   - The scale's needle moves based on the weight on the scale
   - Implemented in the `step()` method to update continuously

2. **Object Selection**:
   - Different variations target different colored peppers

3. **Waypoint Positioning**:
   - Waypoints are positioned relative to the target object

### Implementation Details

The `step()` method calculates the position of the scale needle based on the weight on the scale:

```python
def step(self) -> None:
    _, _, pos_z = self.top_plate.get_position()
    dz = self.top_plate_starting_z - pos_z
    d_alpha = -130 * dz
    new_needle_ori = [self.needle_starting_ori[0] + d_alpha,
                      self.needle_starting_ori[1],
                      self.needle_starting_ori[2]]

    self.needle.set_orientation(new_needle_ori,
                                relative_to=self.needle_pivot,
                                reset_dynamics=False)
```

This example shows how to create realistic physical interactions and dynamic visual feedback.

Sources: [rlbench/tasks/take_off_weighing_scales.py]()

## Creating Custom Tasks

To create a new task in RLBench, follow these steps:

1. **Create a .ttm Scene File**:
   - Design your task scene in CoppeliaSim
   - Save it as a .ttm file in `rlbench/task_ttms/`

2. **Implement the Task Class**:
   - Create a new Python file in `rlbench/tasks/`
   - Inherit from the `Task` base class
   - Implement the required methods

3. **Define Success Conditions**:
   - Use the appropriate condition classes from `rlbench.backend.conditions`
   - Register them in `init_episode()`

4. **Test Your Task**:
   - Use the task validator tool
   - Ensure all variations can be completed

```mermaid
flowchart TD
    A["Create .ttm Scene in CoppeliaSim"] --> B["Implement Task Class"]
    B --> C["Define Objects and Registration"]
    C --> D["Implement Success Conditions"]
    D --> E["Handle Variations"]
    E --> F["Test with Task Validator"]
```

Sources: [tests/demos/test_demos.py](), [rlbench/backend/task.py]()

## Task Variety in RLBench

RLBench includes a diverse range of example tasks to demonstrate different manipulation capabilities:

| Task Category | Example Tasks | Key Features |
|---------------|---------------|--------------|
| Stacking | StackBlocks, BlockPyramid | Multi-step sequences, waypoint abilities |
| Picking | LiftNumberedBlock | Object selection, grasp conditions |
| Placing | HangFrameOnHanger, StackWine | Precise placement, orientation control |
| Button Interaction | LampOn, LampOff | Joint conditions, visual feedback |
| Articulated Objects | OpenOven | Interaction with hinged objects |
| Dynamic Objects | TakeOffWeighingScales | Physics interactions, continuous feedback |

This variety showcases the flexibility of the RLBench framework for creating diverse manipulation tasks.

Sources: [rlbench/tasks/stack_blocks.py](), [rlbench/tasks/lift_numbered_block.py](), [rlbench/tasks/lamp_on.py](), [rlbench/tasks/hang_frame_on_hanger.py](), [rlbench/tasks/take_off_weighing_scales.py](), [rlbench/tasks/open_oven.py]()

---

# Page: Observation System

# Observation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlbench/backend/const.py](rlbench/backend/const.py)
- [rlbench/backend/observation.py](rlbench/backend/observation.py)
- [rlbench/backend/utils.py](rlbench/backend/utils.py)
- [rlbench/observation_config.py](rlbench/observation_config.py)
- [rlbench/task_design.ttt](rlbench/task_design.ttt)
- [rlbench/utils.py](rlbench/utils.py)

</details>



The Observation System in RLBench provides the foundation for collecting, configuring, and accessing sensory data during robotic task execution. It defines what information agents receive about the environment state, allowing for flexible configuration of visual data (from multiple camera angles) and proprioceptive data (robot joint states, gripper state, etc.).

For information on how to configure observations specifically, see [Observation Configuration](#4.1). For information on loading demonstration data, see [Demo Loading](#4.3).

## Core Components

The observation system consists of three principal classes:

1. `Observation` - A container class that stores all sensory data collected during task execution
2. `ObservationConfig` - Controls which types of observations to collect
3. `CameraConfig` - Configures specific aspects of camera observations

### Component Relationship Diagram

```mermaid
classDiagram
    class ObservationConfig {
        +left_shoulder_camera: CameraConfig
        +right_shoulder_camera: CameraConfig
        +overhead_camera: CameraConfig
        +wrist_camera: CameraConfig
        +front_camera: CameraConfig
        +joint_velocities: bool
        +joint_positions: bool
        +joint_forces: bool
        +gripper_open: bool
        +gripper_pose: bool
        +set_all(value)
        +set_all_high_dim(value)
        +set_all_low_dim(value)
    }
    
    class CameraConfig {
        +rgb: bool
        +depth: bool
        +point_cloud: bool
        +mask: bool
        +image_size: tuple
        +rgb_noise: NoiseModel
        +depth_noise: NoiseModel
        +set_all(value)
    }
    
    class Observation {
        +left_shoulder_rgb: ndarray
        +left_shoulder_depth: ndarray
        +left_shoulder_mask: ndarray
        +left_shoulder_point_cloud: ndarray
        +joint_velocities: ndarray
        +joint_positions: ndarray
        +gripper_open: float
        +task_low_dim_state: ndarray
        +get_low_dim_data()
    }
    
    ObservationConfig "1" --> "5" CameraConfig : contains
    ObservationConfig --> Observation : configures
    Scene --> ObservationConfig : uses
    Scene --> Observation : creates
```

Sources:
- [rlbench/observation_config.py:35-108]()
- [rlbench/backend/observation.py:4-67]()

## Observation Class

The `Observation` class serves as a container for all sensory data collected during a single step of task execution. It provides a structured way to access different observation types.

### Available Observation Types

| Category | Observation Type | Description | Field Name |
|----------|-----------------|-------------|------------|
| **Visual** | RGB Images | Color images from cameras | `{camera}_rgb` |
| | Depth Maps | Distance to objects | `{camera}_depth` |
| | Segmentation Masks | Object instance masks | `{camera}_mask` |
| | Point Clouds | 3D point data | `{camera}_point_cloud` |
| **Proprioceptive** | Joint Positions | Robot joint angles | `joint_positions` |
| | Joint Velocities | Robot joint speeds | `joint_velocities` |
| | Joint Forces | Forces on robot joints | `joint_forces` |
| | Gripper Open | Whether gripper is open (float) | `gripper_open` |
| | Gripper Pose | Position and orientation | `gripper_pose` |
| | Gripper Matrix | Transformation matrix | `gripper_matrix` |
| | Gripper Joint Positions | Positions of gripper joints | `gripper_joint_positions` |
| | Gripper Touch Forces | Force sensor readings | `gripper_touch_forces` |
| **Task** | Low-Dim State | Task-specific state | `task_low_dim_state` |
| **Other** | Miscellaneous | Auxiliary data | `misc` |

Note: `{camera}` can be `left_shoulder`, `right_shoulder`, `overhead`, `wrist`, or `front`.

Sources:
- [rlbench/backend/observation.py:7-67]()

### Accessing Low-Dimensional Data

The `Observation` class provides a `get_low_dim_data()` method that concatenates all available low-dimensional observations into a single numpy array:

```mermaid
flowchart TD
    OBS["Observation"] --> GET["get_low_dim_data()"]
    GET --> ARRAY["Concatenated numpy array"]
    
    subgraph "Components included if available"
        GRIP["gripper_open"]
        JVEL["joint_velocities"]
        JPOS["joint_positions"]
        JF["joint_forces"]
        GPOS["gripper_pose"]
        GJP["gripper_joint_positions"]
        GTF["gripper_touch_forces"]
        TASK["task_low_dim_state"]
    end
    
    GET --> GRIP
    GET --> JVEL
    GET --> JPOS
    GET --> JF
    GET --> GPOS
    GET --> GJP
    GET --> GTF
    GET --> TASK
```

Sources:
- [rlbench/backend/observation.py:69-81]()

## ObservationConfig Class

The `ObservationConfig` class allows users to specify which observations should be collected during task execution. This is important for:

1. Reducing computational overhead by only collecting needed data
2. Tailoring the observation space to match the requirements of learning algorithms
3. Configuring noise models for domain randomization

### Configuration Structure

```mermaid
graph TD
    OBS_CONFIG["ObservationConfig"]
    
    OBS_CONFIG --> CAMERAS["Camera Configurations"]
    OBS_CONFIG --> JOINT_DATA["Joint Data"]
    OBS_CONFIG --> GRIPPER_DATA["Gripper Data"]
    OBS_CONFIG --> OTHER["Other Options"]
    
    CAMERAS --> LSC["left_shoulder_camera: CameraConfig"]
    CAMERAS --> RSC["right_shoulder_camera: CameraConfig"] 
    CAMERAS --> OHC["overhead_camera: CameraConfig"]
    CAMERAS --> WC["wrist_camera: CameraConfig"]
    CAMERAS --> FC["front_camera: CameraConfig"]
    
    JOINT_DATA --> JV["joint_velocities: bool"]
    JOINT_DATA --> JP["joint_positions: bool"]
    JOINT_DATA --> JF["joint_forces: bool"]
    
    GRIPPER_DATA --> GO["gripper_open: bool"]
    GRIPPER_DATA --> GP["gripper_pose: bool"]
    GRIPPER_DATA --> GM["gripper_matrix: bool"]
    
    OTHER --> TLS["task_low_dim_state: bool"]
```

Sources:
- [rlbench/observation_config.py:35-85]()

### Helper Methods

The `ObservationConfig` class provides methods to quickly configure multiple observation types:

- `set_all(value)`: Sets all observation types to the given boolean value
- `set_all_high_dim(value)`: Sets all camera-related observations to the given value
- `set_all_low_dim(value)`: Sets all low-dimensional observations to the given value

Sources:
- [rlbench/observation_config.py:87-108]()

## CameraConfig Class

The `CameraConfig` class controls specific aspects of camera observations including visual data types, image properties, and noise models.

### Camera Configuration Options

```mermaid
graph TD
    CC["CameraConfig"]
    
    CC --> VISUAL["Visual Observation Types"]
    CC --> PROPS["Image Properties"]
    CC --> NOISE["Noise Models"]
    
    VISUAL --> RGB["rgb: bool"]
    VISUAL --> DEPTH["depth: bool"]
    VISUAL --> PC["point_cloud: bool"]
    VISUAL --> MASK["mask: bool"]
    
    PROPS --> SIZE["image_size: tuple"]
    PROPS --> MODE["render_mode: RenderMode"]
    PROPS --> MASKS1C["masks_as_one_channel: bool"]
    PROPS --> DIM["depth_in_meters: bool"]
    
    NOISE --> RGBN["rgb_noise: NoiseModel"]
    NOISE --> DEPTHN["depth_noise: NoiseModel"]
```

Sources:
- [rlbench/observation_config.py:5-32]()

## Observation Flow

The following diagram illustrates how the observation system integrates with the rest of RLBench:

```mermaid
sequenceDiagram
    participant User
    participant TaskEnv as "TaskEnvironment"
    participant Scene
    participant ObsConfig as "ObservationConfig"
    participant Obs as "Observation"
    
    User->>TaskEnv: reset() or step(action)
    TaskEnv->>Scene: reset() or step()
    Scene->>ObsConfig: checks what to collect
    Scene->>Obs: creates with collected data
    Scene-->>TaskEnv: returns observation
    TaskEnv-->>User: returns observation
    
    Note over Obs: Contains camera images and robot state
```

Sources:
- [rlbench/observation_config.py]()
- [rlbench/backend/observation.py]()

## Demo Storage Structure

RLBench stores demonstrations as sequences of observations. When loading previously recorded demonstrations, the system filters and processes observations based on the provided `ObservationConfig`.

```mermaid
graph TD
    DR["Dataset Root"]
    DR --> TN["Task Name Folder"]
    TN --> VF["Variation Folder (variation0)"]
    VF --> EF["Episodes Folder"]
    EF --> EPF["Episode Folders (episode0, episode1, ...)"]
    
    EPF --> PKL["low_dim_obs.pkl (proprioceptive data)"]
    EPF --> CAMS["Camera Folders"]
    
    CAMS --> LSR["left_shoulder_rgb/"]
    CAMS --> LSD["left_shoulder_depth/"]
    CAMS --> LSM["left_shoulder_mask/"]
    CAMS --> RSR["right_shoulder_rgb/"]
    CAMS --> RSD["right_shoulder_depth/"]
    CAMS --> OHR["overhead_rgb/"]
    CAMS --> WR["wrist_rgb/"]
    CAMS --> FR["front_rgb/"]
    
    LSR --> IMGS["Image sequence (0.png, 1.png, ...)"]
```

Sources:
- [rlbench/backend/const.py:1-27]()
- [rlbench/utils.py:41-310]()

When loading demonstrations, the system:
1. Loads low-dimensional data from pickle files
2. Filters observations based on the provided ObservationConfig
3. Either returns file paths to images or loads the images into memory
4. Optionally applies processing to the loaded data (resizing, noise, etc.)

Sources:
- [rlbench/utils.py:41-310]()

## Depth Image Processing

RLBench includes utilities for processing depth images:

1. Converting floating-point depth arrays to RGB or grayscale images for storage
2. Converting RGB or grayscale images back to floating-point depth arrays
3. Converting RGB-encoded object masks to numeric handle IDs

Sources:
- [rlbench/backend/utils.py:42-232]()

---

# Page: Observation Configuration

# Observation Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlbench/backend/const.py](rlbench/backend/const.py)
- [rlbench/backend/observation.py](rlbench/backend/observation.py)
- [rlbench/backend/utils.py](rlbench/backend/utils.py)
- [rlbench/observation_config.py](rlbench/observation_config.py)
- [rlbench/task_design.ttt](rlbench/task_design.ttt)
- [rlbench/utils.py](rlbench/utils.py)

</details>



This page documents the observation configuration system in RLBench, which controls what data is collected during task execution. The observation configuration determines which camera feeds, sensor readings, and robot state information are included in each observation returned by the environment.

For information about how cameras are set up and positioned, see [Camera Configuration](#4.2). For details on loading demonstrations with specific observation configurations, see [Demo Loading](#4.3).

## Overview

The observation configuration system centers around the `ObservationConfig` class, which allows researchers to precisely control what information is included in the observation space. This configuration determines:

1. Which camera views are active (left shoulder, right shoulder, overhead, wrist, front)
2. What data types are collected from each camera (RGB, depth, point cloud, mask)
3. Which low-dimensional robot states are tracked (joint positions, velocities, gripper state, etc.)

```mermaid
classDiagram
    class "ObservationConfig" {
        +left_shoulder_camera: CameraConfig
        +right_shoulder_camera: CameraConfig
        +overhead_camera: CameraConfig
        +wrist_camera: CameraConfig
        +front_camera: CameraConfig
        +joint_velocities: bool
        +joint_positions: bool
        +gripper_open: bool
        +task_low_dim_state: bool
        +set_all(value)
        +set_all_high_dim(value)
        +set_all_low_dim(value)
    }
    
    class "CameraConfig" {
        +rgb: bool
        +depth: bool
        +point_cloud: bool
        +mask: bool
        +image_size: tuple
        +render_mode: RenderMode
        +set_all(value)
    }
    
    class "Observation" {
        +left_shoulder_rgb: np.ndarray
        +left_shoulder_depth: np.ndarray
        +joint_velocities: np.ndarray
        +joint_positions: np.ndarray
        +gripper_open: float
        +task_low_dim_state: np.ndarray
        +get_low_dim_data()
    }
    
    "ObservationConfig" "1" --o "5" "CameraConfig" : contains
    "ObservationConfig" ..> "Observation" : configures
```

**Diagram: Relationship between ObservationConfig, CameraConfig, and Observation classes**

Sources: [rlbench/observation_config.py:35-108](), [rlbench/observation_config.py:5-32](), [rlbench/backend/observation.py:4-81]()

## ObservationConfig Class

The `ObservationConfig` class is the primary interface for configuring what data is collected during task execution or demonstration.

### Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| left_shoulder_camera | CameraConfig | Enabled | Configuration for the left shoulder camera |
| right_shoulder_camera | CameraConfig | Enabled | Configuration for the right shoulder camera |
| overhead_camera | CameraConfig | Enabled | Configuration for the overhead camera |
| wrist_camera | CameraConfig | Enabled | Configuration for the camera on the robot's wrist |
| front_camera | CameraConfig | Enabled | Configuration for the front-facing camera |
| joint_velocities | bool | True | Whether to include joint velocities in observations |
| joint_positions | bool | True | Whether to include joint positions in observations |
| joint_forces | bool | True | Whether to include joint forces in observations |
| gripper_open | bool | True | Whether to include gripper open state in observations |
| gripper_pose | bool | True | Whether to include gripper pose in observations |
| gripper_matrix | bool | False | Whether to include gripper transformation matrix |
| gripper_joint_positions | bool | False | Whether to include gripper joint positions |
| gripper_touch_forces | bool | False | Whether to include gripper touch forces |
| wrist_camera_matrix | bool | False | Whether to include wrist camera matrix |
| record_gripper_closing | bool | False | Whether to record additional frames during gripper closing |
| task_low_dim_state | bool | False | Whether to include task-specific low-dimensional state |

Sources: [rlbench/observation_config.py:35-85]()

### Helper Methods

The `ObservationConfig` class provides helper methods to quickly enable or disable groups of observations:

- `set_all(value)`: Sets all observation types (both high-dimensional and low-dimensional) to the specified boolean value
- `set_all_high_dim(value)`: Sets all camera-related observations to the specified boolean value
- `set_all_low_dim(value)`: Sets all low-dimensional observations to the specified boolean value

Sources: [rlbench/observation_config.py:87-108]()

## Camera Configuration

Each camera in the environment can be individually configured using the `CameraConfig` class. This allows for fine-grained control over which cameras are active and what data they collect.

### Camera Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| rgb | bool | True | Whether to include RGB images |
| rgb_noise | NoiseModel | Identity() | Noise model to apply to RGB images |
| depth | bool | True | Whether to include depth maps |
| depth_noise | NoiseModel | Identity() | Noise model to apply to depth maps |
| point_cloud | bool | True | Whether to generate point clouds from depth maps |
| mask | bool | True | Whether to include segmentation masks |
| image_size | tuple | (128, 128) | Resolution of images (width, height) |
| render_mode | RenderMode | OPENGL3 | Rendering mode for the camera |
| masks_as_one_channel | bool | True | Whether to represent masks as one channel |
| depth_in_meters | bool | False | Whether depth values are in meters |

Sources: [rlbench/observation_config.py:5-26]()

### Available Camera Positions

RLBench provides five camera positions by default:

```mermaid
graph TD
    subgraph "Robot with Cameras"
        ROBOT["Robot"]
        LEFT["Left Shoulder Camera"]
        RIGHT["Right Shoulder Camera"]
        OVERHEAD["Overhead Camera"]
        WRIST["Wrist Camera"]
        FRONT["Front Camera"]
        
        ROBOT --- LEFT
        ROBOT --- RIGHT
        ROBOT --- WRIST
        OVERHEAD --- ROBOT
        FRONT --- ROBOT
    end
```

**Diagram: Camera positions available in RLBench**

Sources: [rlbench/observation_config.py:37-41]()

## The Observation Object

The `Observation` class stores data collected based on the observation configuration. The fields in an observation object directly correspond to the settings in the `ObservationConfig`.

### Observation Structure

For each enabled observation type in the configuration, the `Observation` object will contain the corresponding data. For example:

- If `obs_config.left_shoulder_camera.rgb = True`, then `observation.left_shoulder_rgb` will contain an RGB image
- If `obs_config.joint_positions = True`, then `observation.joint_positions` will contain the robot's joint positions

```mermaid
flowchart LR
    CONFIG["ObservationConfig"]
    ENV["Environment"]
    SCENE["Scene"]
    OBS["Observation"]
    
    CONFIG -->|"configures"| ENV
    ENV -->|"uses"| SCENE
    SCENE -->|"creates"| OBS
    CONFIG -->|"determines fields in"| OBS
    
    subgraph "Observation Fields"
        RGB["RGB Images"]
        DEPTH["Depth Maps"]
        POINT["Point Clouds"]
        MASKS["Segmentation Masks"]
        JOINTS["Joint States"]
        GRIPPER["Gripper States"]
        TASK["Task State"]
    end
    
    OBS --- RGB
    OBS --- DEPTH
    OBS --- POINT
    OBS --- MASKS
    OBS --- JOINTS
    OBS --- GRIPPER
    OBS --- TASK
```

**Diagram: Observation generation flow**

Sources: [rlbench/backend/observation.py:4-67]()

### Low-Dimensional Data Access

The `Observation` class provides a `get_low_dim_data()` method that combines all low-dimensional data into a single numpy array. This is useful for creating state representations for RL algorithms.

```python
def get_low_dim_data(self) -> np.ndarray:
    """Gets a 1D array of all the low-dimensional observations.
    
    :return: 1D array of observations.
    """
    # Implementation details...
```

Sources: [rlbench/backend/observation.py:69-81]()

## Usage Examples

### Basic Configuration

To use a basic observation configuration with RGB images from all cameras and standard robot state:

```python
from rlbench.observation_config import ObservationConfig

# Default configuration includes RGB, depth, point clouds, and masks for all cameras
# and all low-dimensional observations
obs_config = ObservationConfig()

# Create an environment with this configuration
env = Environment(
    action_mode=action_mode,
    obs_config=obs_config,
    headless=True
)
```

### Minimal Configuration

For a minimal observation space with only RGB from the wrist camera and essential robot state:

```python
from rlbench.observation_config import ObservationConfig, CameraConfig

# Start with no observations
obs_config = ObservationConfig()
obs_config.set_all(False)

# Enable only what we need
obs_config.wrist_camera = CameraConfig()
obs_config.wrist_camera.set_all(False)
obs_config.wrist_camera.rgb = True
obs_config.joint_positions = True
obs_config.gripper_open = True
```

### Computer Vision Configuration

For computer vision research, you might want high-resolution RGB and depth images:

```python
from rlbench.observation_config import ObservationConfig, CameraConfig
from pyrep.const import RenderMode

# Configure high-resolution cameras
high_res_config = CameraConfig(
    rgb=True,
    depth=True,
    point_cloud=False,
    mask=False,
    image_size=(512, 512),
    render_mode=RenderMode.OPENGL3
)

# Apply to all cameras
obs_config = ObservationConfig(
    left_shoulder_camera=high_res_config,
    right_shoulder_camera=high_res_config,
    overhead_camera=high_res_config,
    wrist_camera=high_res_config,
    front_camera=high_res_config
)

# Disable low-dimensional observations
obs_config.set_all_low_dim(False)
```

## Integration with RLBench

The observation configuration integrates with several key components of RLBench:

```mermaid
flowchart TD
    USER["User Code"] -->|"creates"| CONFIG["ObservationConfig"]
    CONFIG -->|"passed to"| ENV["Environment"]
    ENV -->|"initializes with"| TASK_ENV["TaskEnvironment"]
    TASK_ENV -->|"uses during"| RESET["reset()"]
    TASK_ENV -->|"uses during"| STEP["step(action)"]
    RESET -->|"returns"| OBS["Observation"]
    STEP -->|"returns"| OBS
    CONFIG -->|"determines fields in"| OBS
    
    subgraph "Used by Demo Loading"
        CONFIG -->|"filters"| DEMO["Demo Loading"]
        DEMO -->|"returns"| OBS_SEQ["Sequence of Observations"]
    end
```

**Diagram: ObservationConfig integration in RLBench**

Sources: [rlbench/observation_config.py:35-108](), [rlbench/utils.py:41-311]()

### System Integration Points

1. **Environment Initialization**: The observation configuration is passed to the `Environment` constructor
2. **Task Initialization**: When a task is loaded, the observation configuration determines what data the task environment will collect
3. **Step Function**: During each environment step, observations are collected according to the configuration
4. **Demo Loading**: When loading demonstrations, the observation configuration filters which data is loaded from disk

Sources: [rlbench/utils.py:41-311]()

## Noise Models

The observation configuration supports applying noise models to sensor readings, which is useful for sim-to-real transfer and robustness testing.

### Built-in Noise Models

- `Identity`: No noise applied (default)
- Custom noise models can be implemented by extending the `NoiseModel` class

Example of configuring noise:

```python
from rlbench.observation_config import ObservationConfig, CameraConfig
from rlbench.noise_model import GaussianNoise

# Add Gaussian noise to depth observations
depth_noise = GaussianNoise(mean=0.0, std=0.01)
obs_config = ObservationConfig()
obs_config.left_shoulder_camera.depth_noise = depth_noise
```

Sources: [rlbench/observation_config.py:8-9]()

## Performance Considerations

The observation configuration has a significant impact on performance:

1. **Memory Usage**: Enabling all observations (especially high-resolution images and point clouds) significantly increases memory usage
2. **Computation Time**: Point cloud generation and mask processing are computationally expensive
3. **Storage Requirements**: When saving demonstrations, larger observation spaces require more disk space

It's recommended to only enable the observations needed for your specific research question to optimize performance.

---

# Page: Camera Configuration

# Camera Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlbench/backend/const.py](rlbench/backend/const.py)
- [rlbench/backend/observation.py](rlbench/backend/observation.py)
- [rlbench/backend/utils.py](rlbench/backend/utils.py)
- [rlbench/observation_config.py](rlbench/observation_config.py)
- [rlbench/task_design.ttt](rlbench/task_design.ttt)
- [rlbench/utils.py](rlbench/utils.py)

</details>



This document explains how to configure and use the camera system in RLBench, a benchmark for vision-guided robot manipulation research. The camera configuration system allows users to customize which cameras are active, what types of visual data they capture, and how that data is processed.

For information on the broader observation system, including non-visual sensor data like joint positions, see [Observation Configuration](#4.1).

## Camera System Overview

RLBench provides five cameras positioned strategically around the robot and workspace, each offering a different perspective for observing manipulation tasks:

```mermaid
graph TD
    R["Robot_Arm"]
    W["Workspace"]
    LSC["Left_Shoulder_Camera"]
    RSC["Right_Shoulder_Camera"]
    OC["Overhead_Camera"]
    WC["Wrist_Camera"]
    FC["Front_Camera"]
    
    LSC -->|"angled view from left"| W
    RSC -->|"angled view from right"| W
    OC -->|"top-down view"| W
    WC -->|"manipulator perspective"| R
    FC -->|"frontal view"| W
    
    R -->|"operates in"| W
```

Each camera can be individually configured to capture different types of visual data (modalities):
- RGB images (color)
- Depth images (distance information)
- Point clouds (3D data derived from depth)
- Segmentation masks (object identification)

Sources: [rlbench/observation_config.py:36-108](), [rlbench/backend/observation.py:4-67]()

## Configuration Architecture

The camera configuration system consists of two main classes:

```mermaid
classDiagram
    class ObservationConfig {
        +CameraConfig left_shoulder_camera
        +CameraConfig right_shoulder_camera
        +CameraConfig overhead_camera
        +CameraConfig wrist_camera
        +CameraConfig front_camera
        +set_all(bool)
        +set_all_high_dim(bool)
        +set_all_low_dim(bool)
    }
    
    class CameraConfig {
        +bool rgb
        +NoiseModel rgb_noise
        +bool depth
        +NoiseModel depth_noise
        +bool point_cloud
        +bool mask
        +tuple image_size
        +RenderMode render_mode
        +bool masks_as_one_channel
        +bool depth_in_meters
        +set_all(bool)
    }
    
    ObservationConfig "1" --> "5" CameraConfig : contains
```

The `ObservationConfig` class maintains configuration objects for all five cameras, while each individual `CameraConfig` instance controls the settings for a single camera.

Sources: [rlbench/observation_config.py:5-33](), [rlbench/observation_config.py:36-108]()

## CameraConfig Class

The `CameraConfig` class defines the configuration for a single camera. It allows you to specify which visual modalities to enable and set parameters like image size and noise models.

### Key Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `rgb` | bool | True | Enable RGB images |
| `rgb_noise` | NoiseModel | Identity() | Noise model applied to RGB images |
| `depth` | bool | True | Enable depth images |
| `depth_noise` | NoiseModel | Identity() | Noise model applied to depth images |
| `point_cloud` | bool | True | Enable point cloud generation |
| `mask` | bool | True | Enable segmentation masks |
| `image_size` | tuple | (128, 128) | Size of captured images (width, height) |
| `render_mode` | RenderMode | OPENGL3 | Rendering method |
| `masks_as_one_channel` | bool | True | Convert RGB-encoded masks to single channel |
| `depth_in_meters` | bool | False | Whether depth values are in meters or normalized |

### Methods

- `set_all(value: bool)`: Sets all modalities (RGB, depth, point cloud, mask) to the specified boolean value

Sources: [rlbench/observation_config.py:5-33]()

## Camera Modalities

Each camera can capture several types of visual data:

```mermaid
graph TD
    Camera["Camera"]
    RGB["RGB_Image\n(Color information)"]
    Depth["Depth_Image\n(Distance information)"]
    PointCloud["Point_Cloud\n(3D representation)"]
    Mask["Segmentation_Mask\n(Object identification)"]
    
    Camera -->|"captures"| RGB
    Camera -->|"captures"| Depth
    Depth -->|"converted to"| PointCloud
    Camera -->|"captures"| Mask
```

### RGB
Standard color images with three channels (red, green, blue). RGB images are stored as NumPy arrays with shape (height, width, 3) and values in the range [0, 255].

### Depth
Depth images represent the distance from the camera to objects in the scene. They are stored as single-channel floating-point arrays. By default, depth values are normalized to the range [0, 1], but can be represented in meters by setting `depth_in_meters=True`.

### Point Clouds
3D representations derived from depth images. Each point has X, Y, Z coordinates in 3D space. Point clouds provide a more complete spatial understanding than 2D images alone.

### Masks
Segmentation masks identify different objects in the scene. Each pixel corresponds to an object handle, allowing for object-level reasoning. In RLBench, masks are encoded using RGB values and can be converted to a single-channel representation.

Sources: [rlbench/backend/observation.py:4-67](), [rlbench/backend/utils.py:62-208]()

## Configuring Cameras via ObservationConfig

The `ObservationConfig` class is used to configure all five cameras and is passed to the `Environment` when it is created.

### Basic Configuration Example

```python
from rlbench.observation_config import ObservationConfig

# Create default observation config
obs_config = ObservationConfig()

# Configure left shoulder camera
obs_config.left_shoulder_camera.rgb = True
obs_config.left_shoulder_camera.depth = True
obs_config.left_shoulder_camera.image_size = (256, 256)

# Configure wrist camera
obs_config.wrist_camera.rgb = True
obs_config.wrist_camera.point_cloud = True

# Disable front camera
obs_config.front_camera.set_all(False)
```

### Convenience Methods

`ObservationConfig` provides methods for enabling or disabling all cameras at once:

- `set_all_high_dim(value: bool)`: Sets all camera modalities to the given boolean value
- `set_all_low_dim(value: bool)`: Sets all non-camera observations to the given boolean value
- `set_all(value: bool)`: Sets all observations (both camera and non-camera) to the given boolean value

```python
# Disable all cameras
obs_config.set_all_high_dim(False)

# Enable only RGB for all cameras
obs_config.set_all_high_dim(False)
obs_config.left_shoulder_camera.rgb = True
obs_config.right_shoulder_camera.rgb = True
obs_config.overhead_camera.rgb = True
obs_config.wrist_camera.rgb = True
obs_config.front_camera.rgb = True
```

Sources: [rlbench/observation_config.py:87-108]()

## Camera Data Flow

The camera data flows through the RLBench system as follows:

```mermaid
graph TD
    CC["CameraConfig\n(Configuration)"]
    OC["ObservationConfig\n(Contains camera configs)"]
    ENV["Environment\n(Uses config)"]
    SCENE["Scene\n(Captures images)"]
    PYREP["PyRep/CoppeliaSim\n(Simulation)"]
    OBS["Observation\n(Stores camera data)"]
    
    CC -->|"configured in"| OC
    OC -->|"passed to"| ENV
    ENV -->|"configures"| SCENE
    SCENE -->|"renders in"| PYREP
    PYREP -->|"generates images"| SCENE
    SCENE -->|"populates"| OBS
    OBS -->|"accessed by"| USER["User Code"]
```

The camera configuration determines what data is captured during simulation. This data is then stored in an `Observation` object, which is returned when running the environment.

Sources: [rlbench/observation_config.py:5-108](), [rlbench/backend/observation.py:4-67]()

## Accessing Camera Data

Camera data is accessed through the `Observation` class, which has fields for each camera and modality:

```python
# Get observation from task
obs = task.get_observation()

# Access RGB images
left_rgb = obs.left_shoulder_rgb
wrist_rgb = obs.wrist_rgb

# Access depth images
overhead_depth = obs.overhead_depth

# Access point clouds
wrist_point_cloud = obs.wrist_point_cloud

# Access masks
front_mask = obs.front_mask
```

If a modality is disabled in the configuration, the corresponding field will be `None`.

Sources: [rlbench/backend/observation.py:4-67]()

## Complete Example

Here's a complete example showing how to configure cameras and access their data:

```python
from rlbench.environment import Environment
from rlbench.action_modes import ArmActionMode, ActionMode
from rlbench.observation_config import ObservationConfig, CameraConfig
from rlbench.tasks import ReachTarget

# Create custom camera configurations
hires_rgb = CameraConfig(
    rgb=True,
    depth=False,
    point_cloud=False,
    mask=False,
    image_size=(512, 512)
)

depth_pc = CameraConfig(
    rgb=False,
    depth=True,
    point_cloud=True,
    mask=False,
    image_size=(128, 128),
    depth_in_meters=True
)

# Create observation config with custom camera configs
obs_config = ObservationConfig()
obs_config.left_shoulder_camera = hires_rgb
obs_config.overhead_camera = depth_pc
obs_config.right_shoulder_camera.set_all(False)  # Disabled
obs_config.wrist_camera = hires_rgb
obs_config.front_camera.set_all(False)  # Disabled

# Create environment with this config
action_mode = ActionMode(ArmActionMode.ABS_JOINT_VELOCITY)
env = Environment(action_mode=action_mode, obs_config=obs_config)
env.launch()

# Get a task
task = env.get_task(ReachTarget)
task.reset()

# Get observation with camera data
obs = task.get_observation()
left_rgb = obs.left_shoulder_rgb  # High-res RGB image
overhead_depth = obs.overhead_depth  # Depth image in meters
overhead_pc = obs.overhead_point_cloud  # Point cloud
wrist_rgb = obs.wrist_rgb  # High-res RGB image
```

## Summary

RLBench's camera configuration system provides a flexible way to customize the visual observations available to your robot learning algorithms. Key points to remember:

1. Five cameras provide different viewpoints of the robot workspace
2. Each camera can be configured to capture RGB, depth, point clouds, and masks
3. The `CameraConfig` class configures individual cameras
4. The `ObservationConfig` class manages all five cameras together
5. Camera data is accessed through the `Observation` class

By properly configuring the cameras, you can optimize the visual data for your specific task requirements, balancing information richness against computational efficiency.

Sources: [rlbench/observation_config.py:5-108](), [rlbench/backend/observation.py:4-67]()

---

# Page: Demo Loading

# Demo Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlbench/backend/const.py](rlbench/backend/const.py)
- [rlbench/backend/observation.py](rlbench/backend/observation.py)
- [rlbench/backend/scene.py](rlbench/backend/scene.py)
- [rlbench/backend/utils.py](rlbench/backend/utils.py)
- [rlbench/demo.py](rlbench/demo.py)
- [rlbench/observation_config.py](rlbench/observation_config.py)
- [rlbench/task_design.ttt](rlbench/task_design.ttt)
- [rlbench/task_environment.py](rlbench/task_environment.py)
- [rlbench/utils.py](rlbench/utils.py)

</details>



This page provides a detailed explanation of how demonstrations are structured, generated, stored, and loaded in RLBench. Demonstrations are pre-recorded sequences of successful task completions that can be used for imitation learning, reinforcement learning, or analyzing task execution. For information about observation configuration, see [Observation Configuration](#4.1).

## Demo Class Structure

The `Demo` class serves as a container for a sequence of observations collected during a successful task execution. It provides array-like access to individual observations and maintains metadata about how the demo was generated.

```mermaid
classDiagram
    class Demo {
        -List[Observation] _observations
        -random_seed
        -num_reset_attempts
        +__len__()
        +__getitem__(i)
        +restore_state()
    }
    
    class Observation {
        +left_shoulder_rgb
        +left_shoulder_depth
        +right_shoulder_rgb
        +joint_positions
        +joint_velocities
        +gripper_open
        +task_low_dim_state
        +misc
        +get_low_dim_data()
    }
    
    Demo "1" o-- "many" Observation
```

Sources: [rlbench/demo.py:6-21](), [rlbench/backend/observation.py:4-81]()

Key properties of the `Demo` class:
- `_observations`: List of `Observation` objects representing states at each timestep
- `random_seed`: The random seed used during demo generation (for reproducibility)
- `num_reset_attempts`: Number of attempts needed to successfully record the demo

## Demo Storage Format

Demonstrations are stored on disk in a structured directory hierarchy. The low-dimensional observations are serialized to a pickle file, while high-dimensional data like camera images are stored as individual PNG files.

```mermaid
graph TD
    subgraph "Dataset Structure"
        DS["dataset_root/"]
        TF["task_name/"]
        VF["variation{N}/"]
        EF["episodes/"]
        EP["episode{M}/"]
        PK["low_dim_obs.pkl"]
        
        subgraph "Camera Folders"
            LSR["left_shoulder_rgb/"]
            LSD["left_shoulder_depth/"]
            RSR["right_shoulder_rgb/"]
            WR["wrist_rgb/"]
            OTH["(other camera folders)"]
        end
        
        subgraph "Image Files"
            I0["0.png"]
            I1["1.png"]
            I2["2.png"]
            DOT["..."]
        end
    end
    
    DS --> TF
    TF --> VF
    VF --> EF
    EF --> EP
    EP --> PK
    EP --> LSR
    EP --> LSD
    EP --> RSR
    EP --> WR
    EP --> OTH
    LSR --> I0
    LSR --> I1
    LSR --> I2
    LSR --> DOT
    LSD --> I0
    LSD --> I1
    LSD --> DOT
```

Sources: [rlbench/backend/const.py:1-28](), [rlbench/utils.py:41-312]()

## Generating Live Demonstrations

Live demonstrations are created by executing a task in the simulation and recording observations at each step. The `get_demo` method in the `Scene` class handles this process.

```mermaid
sequenceDiagram
    participant TE as TaskEnvironment
    participant S as Scene
    participant T as Task
    participant P as Path
    participant O as Observation
    participant D as Demo
    
    TE->>S: get_demo()
    S->>T: get_waypoints()
    T-->>S: waypoints
    S->>S: get_observation()
    
    loop For each waypoint
        S->>P: get_path()
        loop Until path completed
            S->>P: step()
            S->>S: step()
            S->>S: get_observation()
            S->>S: _demo_record_step()
        end
        S->>T: success()
    end
    
    S->>D: Create Demo object
    S-->>TE: Return Demo
```

Sources: [rlbench/backend/scene.py:323-453](), [rlbench/task_environment.py:111-163]()

The demonstration generation process:
1. Task waypoints are retrieved from the task definition
2. For each waypoint, a path is planned and executed
3. Observations are recorded at each step
4. The process continues until all waypoints are completed successfully
5. The observations are compiled into a `Demo` object

## Loading Stored Demonstrations

The `get_stored_demos` function loads previously recorded demonstrations from disk. This function is called by the `TaskEnvironment.get_demos` method when `live_demos` is set to `False`.

```mermaid
flowchart TD
    A["get_stored_demos()"] --> B{"Find task directory"}
    B -->|"Not found"| C["Raise RuntimeError"]
    B -->|"Found"| D["Find variation directory"]
    D --> E["Select episodes based on amount parameter"]
    E --> F{"Random selection?"}
    F -->|"Yes"| G["Randomly choose episodes"]
    F -->|"No"| H["Choose episodes sequentially"]
    G --> I["Process selected episodes"]
    H --> I
    
    subgraph "For each episode"
        I --> J["Load low_dim_obs.pkl"]
        J --> K["Identify image file paths"]
        K --> L{"image_paths=True?"}
        L -->|"Yes"| M["Store paths in observations"]
        L -->|"No"| N["Load and process images"]
        M --> O["Apply ObservationConfig filters"]
        N --> O
    end
    
    O --> P["Return Demo objects"]
```

Sources: [rlbench/utils.py:41-312](), [rlbench/task_environment.py:111-139]()

Key points about demo loading:
- Demos can be selected randomly or sequentially from available episodes
- The `ObservationConfig` determines which observation components are loaded
- Images can be loaded as file paths (for efficiency) or as numpy arrays
- The function returns a list of `Demo` objects, each containing observations from a separate episode

## Using Loaded Demonstrations

The `reset_to_demo` method allows you to initialize the environment to a state from a demonstration. This is particularly useful for learning from demonstrations.

```mermaid
sequenceDiagram
    participant User
    participant TE as TaskEnvironment
    participant S as Scene
    participant D as Demo
    
    User->>TE: get_demos(amount=1, live_demos=False)
    TE->>TE: get_stored_demos()
    TE-->>User: demo
    
    User->>TE: reset_to_demo(demo)
    TE->>D: restore_state()
    Note over D: Sets random state to match demo
    
    TE->>TE: set_variation(variation_index)
    Note over TE: Uses variation from demo
    
    TE->>S: reset()
    TE->>S: init_episode(variation_number, place_demo=True, ...)
    Note over S: Attempts to match demo initial conditions
    
    S-->>TE: observation
    TE-->>User: observation
```

Sources: [rlbench/task_environment.py:165-169](), [rlbench/demo.py:19-21]()

The `reset_to_demo` process:
1. Restores the random state from the demo
2. Sets the task variation to match the demo
3. Resets the environment, using the demo's metadata to ensure proper initialization
4. Returns the initial observation

## Demo Loading in the Training Pipeline

The following diagram illustrates how demo loading fits into a typical training workflow in RLBench:

```mermaid
graph TD
    A["Initialize Environment"] --> B["Configure ObservationConfig"]
    B --> C["Create TaskEnvironment"]
    C --> D{"Training Mode?"}
    
    D -->|"Learning from Demonstrations"| E["Load stored demos"]
    D -->|"Reinforcement Learning"| F["Generate new episodes"]
    
    E --> G["Process demonstrations"]
    G --> H["Train policy network"]
    F --> H
    
    H --> I["Evaluate policy"]
    I --> J{"Performance satisfactory?"}
    J -->|"No"| H
    J -->|"Yes"| K["Deploy policy"]
```

Sources: [rlbench/task_environment.py:111-139](), [rlbench/task_environment.py:75-90]()

## Practical Example: Loading Demonstrations

Here's a practical example of loading demonstrations for a task:

```python
from rlbench.environment import Environment
from rlbench.action_modes import ArmActionMode, ActionMode
from rlbench.observation_config import ObservationConfig
from rlbench.tasks import ReachTarget

# Configure observations (only what's needed)
obs_config = ObservationConfig()
obs_config.set_all(False)
obs_config.right_shoulder_camera.rgb = True
obs_config.joint_positions = True
obs_config.gripper_open = True

# Create environment
env = Environment(
    action_mode=ActionMode(), 
    obs_config=obs_config,
    dataset_root='path/to/dataset'
)
env.launch()

# Load task
task = env.get_task(ReachTarget)

# Load 5 demonstrations for variation 0
demos = task.get_demos(
    amount=5,               # Number of demos to load
    live_demos=False,       # Load from disk, not generate new
    image_paths=False,      # Load actual images, not just paths
    random_selection=True   # Select random episodes
)

# Use the first demonstration to initialize the environment
descriptions, obs = task.reset_to_demo(demos[0])
```

Sources: [rlbench/task_environment.py:111-169]()

## Advanced Features

### Multiple Reset Attempts

When demonstrations are recorded, the system may need multiple attempts to successfully place objects in the scene. This information is stored in the `num_reset_attempts` property of the `Demo` object and is used by `reset_to_demo` to ensure proper initialization.

```mermaid
flowchart TD
    A["Scene.get_demo()"] --> B["Record Observations"]
    B --> C["Store num_reset_attempts"]
    C --> D["Create Demo Object"]
    
    E["TaskEnvironment.reset_to_demo()"] --> F["Check if demo has num_reset_attempts"]
    F -->|"Yes"| G["Use demo.num_reset_attempts"]
    F -->|"No"| H["Use _MAX_RESET_ATTEMPTS"]
    G --> I["Scene.init_episode()"]
    H --> I
    I --> J["Place task with correct number of attempts"]
```

Sources: [rlbench/backend/scene.py:450-452](), [rlbench/task_environment.py:75-86]()

### Random State Management

To ensure reproducibility, the random state used during demo generation is stored in the `random_seed` property of the `Demo` object. This state is restored when calling `reset_to_demo`, ensuring that the environment is initialized with the same random state that was used to create the demo.

Sources: [rlbench/demo.py:19-21](), [rlbench/task_environment.py:165-166]()

## Summary

Demo loading in RLBench provides a powerful mechanism for working with demonstrations of robotic tasks. Whether generating new demonstrations through simulation or loading pre-recorded ones from disk, the system offers flexibility and configurability to suit various learning approaches. The combination of low-dimensional state information and high-dimensional sensory data enables rich representations of task demonstrations that can be used for imitation learning, reinforcement learning, or task analysis.

---

# Page: Action Modes

# Action Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlbench/action_modes/action_mode.py](rlbench/action_modes/action_mode.py)
- [rlbench/action_modes/arm_action_modes.py](rlbench/action_modes/arm_action_modes.py)
- [rlbench/action_modes/gripper_action_modes.py](rlbench/action_modes/gripper_action_modes.py)

</details>



Action Modes in RLBench define how control commands are interpreted and executed by the robot. They provide an abstraction layer between a reinforcement learning agent's output actions and the actual robot control mechanisms. This page explains the architecture of the action mode system, available action modes, and how to select or create custom action modes.

For information about observation configuration, refer to [Observation System](#4).

## Action Mode Architecture

The action mode system in RLBench is designed to be modular and extensible, separating the control of the robot arm from the control of the gripper. This separation allows for flexible combinations of different arm and gripper control strategies.

```mermaid
classDiagram
    class ActionMode {
        +arm_action_mode: ArmActionMode
        +gripper_action_mode: GripperActionMode
        +action(scene, action)
        +action_shape(scene)
        +action_bounds()
    }
    
    class ArmActionMode {
        +action(scene, action)
        +action_shape(scene)
        +set_control_mode(robot)
    }
    
    class GripperActionMode {
        +action(scene, action)
        +action_shape(scene)
        +action_bounds()
    }
    
    ActionMode o-- ArmActionMode : contains
    ActionMode o-- GripperActionMode : contains
    
    class MoveArmThenGripper {
        +action(scene, action)
        +action_shape(scene)
    }
    
    class JointPositionActionMode {
        +action(scene, action)
        +action_shape(scene)
        +action_bounds()
    }
    
    ActionMode <|-- MoveArmThenGripper
    ActionMode <|-- JointPositionActionMode
```

Sources: [rlbench/action_modes/action_mode.py:10-29](), [rlbench/action_modes/arm_action_modes.py:45-66](), [rlbench/action_modes/gripper_action_modes.py:16-37]()

At the core of the action mode system are three main abstract classes:

1. **ActionMode**: The base class that combines an arm action mode with a gripper action mode.
2. **ArmActionMode**: Defines how to control the robot arm.
3. **GripperActionMode**: Defines how to control the robot gripper.

Each action mode must implement at minimum:
- `action(scene, action)`: Applies the action to the robot
- `action_shape(scene)`: Returns the shape of the action vector
- `action_bounds()`: Returns the minimum and maximum values for the action vector (for `ActionMode` and `GripperActionMode`)

## Arm Action Modes

RLBench provides several arm action modes that offer different levels of control abstraction, from low-level joint control to high-level end-effector positioning.

```mermaid
classDiagram
    class ArmActionMode {
        +action(scene, action)
        +action_shape(scene)
        +set_control_mode(robot)
    }
    
    class JointVelocity {
        +action_pre_step(scene, action)
        +action_step(scene, action)
        +action_post_step(scene, action)
    }
    
    class JointPosition {
        +action_pre_step(scene, action)
        +action_step(scene, action)
        +action_post_step(scene, action)
    }
    
    class JointTorque {
        +action_pre_step(scene, action)
        +action_step(scene, action)
        +action_post_step(scene, action)
    }
    
    class EndEffectorPoseViaPlanning {
        +action(scene, action)
    }
    
    class EndEffectorPoseViaIK {
        +action(scene, action)
    }
    
    class ERJointViaIK {
        +action(scene, action)
    }
    
    class RelativeFrame {
        WORLD
        EE
    }
    
    ArmActionMode <|-- JointVelocity
    ArmActionMode <|-- JointPosition
    ArmActionMode <|-- JointTorque
    ArmActionMode <|-- EndEffectorPoseViaPlanning
    ArmActionMode <|-- EndEffectorPoseViaIK
    ArmActionMode <|-- ERJointViaIK
    
    EndEffectorPoseViaPlanning -- RelativeFrame
    EndEffectorPoseViaIK -- RelativeFrame
    ERJointViaIK -- RelativeFrame
```

Sources: [rlbench/action_modes/arm_action_modes.py:45-506]()

### Joint-Level Control Modes

1. **JointVelocity**: Controls the joint velocities of the arm. Action vector is a list of velocities for each joint.
   - Shape: (number of joints,) - typically 7 for a 7-DOF arm
   - Similar to continuous control spaces in many OpenAI Gym environments

2. **JointPosition**: Controls the target joint positions of the arm.
   - Can operate in absolute mode (target positions) or delta mode (changes to current positions)
   - Shape: (number of joints,) - typically 7 for a 7-DOF arm

3. **JointTorque**: Controls the joint torques of the arm.
   - Shape: (number of joints,) - typically 7 for a 7-DOF arm

Sources: [rlbench/action_modes/arm_action_modes.py:68-166]()

### End-Effector Level Control Modes

1. **EndEffectorPoseViaPlanning**: High-level action mode where a target pose is given and reached via path planning.
   - Action shape: (7,) - representing position (x,y,z) and orientation (quaternion)
   - Uses path planning to find a collision-free path to the target pose
   - Can operate in different reference frames (world or end-effector)
   - Used in the paper "Q-attention: Enabling Efficient Learning for Vision-based Robotic Manipulation"

2. **EndEffectorPoseViaIK**: Similar to the above, but uses inverse kinematics (IK) directly without path planning.
   - Action shape: (7,) - representing position (x,y,z) and orientation (quaternion)
   - Faster but may fail if the target pose is too far from the current pose
   - No collision avoidance guarantees

3. **ERJointViaIK**: Controls both end-effector pose and specific joint angles (like elbow position) simultaneously.
   - Action shape: (7 + number of commanded joints,)
   - Useful for more precise control of redundant manipulators

Sources: [rlbench/action_modes/arm_action_modes.py:172-506]()

## Gripper Action Modes

RLBench provides two main gripper action modes:

```mermaid
classDiagram
    class GripperActionMode {
        +action(scene, action)
        +action_shape(scene)
        +action_bounds()
    }
    
    class Discrete {
        +action(scene, action)
        +action_shape(scene)
        +action_bounds()
    }
    
    class GripperJointPosition {
        +action_pre_step(scene, action)
        +action_step(scene, action)
        +action_post_step(scene, action)
    }
    
    GripperActionMode <|-- Discrete
    GripperActionMode <|-- GripperJointPosition
```

Sources: [rlbench/action_modes/gripper_action_modes.py:16-154]()

1. **Discrete**: Controls the gripper in a binary manner (open/closed).
   - Action shape: (1,)
   - Values > 0.5 are interpreted as "open", values <= 0.5 as "closed"
   - Can automatically handle object grasping and releasing

2. **GripperJointPosition**: Controls the target joint positions of the gripper.
   - Action shape: (1,)
   - Can operate in absolute mode (target positions) or delta mode (changes to current positions)
   - Similar to `JointPosition` for the arm, but specific to the gripper

Sources: [rlbench/action_modes/gripper_action_modes.py:40-154]()

## Combined Action Modes

RLBench provides ways to combine arm and gripper action modes:

1. **MoveArmThenGripper**: First applies the arm action, then the gripper action.
   - This is a sequential execution of the arm and gripper actions
   - Action shape: Combined shape of arm and gripper actions

2. **JointPositionActionMode**: A pre-defined action mode that:
   - Uses `JointPosition` in delta mode for the arm
   - Uses `GripperJointPosition` in absolute mode for the gripper
   - Applies arm and gripper actions simultaneously

Sources: [rlbench/action_modes/action_mode.py:31-80]()

## Action Execution Flow

The action mode system follows a specific flow when executing actions:

```mermaid
sequenceDiagram
    participant Agent as "Agent/Policy"
    participant ActionMode as "ActionMode"
    participant ArmActionMode as "ArmActionMode"
    participant GripperActionMode as "GripperActionMode"
    participant Scene as "Scene"
    participant Robot as "Robot"
    
    Agent->>ActionMode: action(scene, action)
    
    alt MoveArmThenGripper
        ActionMode->>ArmActionMode: action(scene, arm_action)
        ArmActionMode->>ArmActionMode: action_pre_step(scene, arm_action)
        ArmActionMode->>Scene: step()
        ArmActionMode->>ArmActionMode: action_post_step(scene, arm_action)
        ActionMode->>GripperActionMode: action(scene, gripper_action)
    else JointPositionActionMode
        ActionMode->>ArmActionMode: action_pre_step(scene, arm_action)
        ActionMode->>GripperActionMode: action_pre_step(scene, gripper_action)
        ActionMode->>Scene: step()
        ActionMode->>ArmActionMode: action_post_step(scene, arm_action)
        ActionMode->>GripperActionMode: action_post_step(scene, gripper_action)
    end
    
    Scene->>Robot: Apply control commands
```

Sources: [rlbench/action_modes/action_mode.py:31-80](), [rlbench/action_modes/arm_action_modes.py:47-59](), [rlbench/action_modes/gripper_action_modes.py:22-29]()

## Selecting an Action Mode

When initializing your RLBench environment, you need to specify which action mode to use. Here's a table summarizing the available action modes and their characteristics:

| Action Mode | Description | Pros | Cons | Action Shape |
|-------------|-------------|------|------|-------------|
| JointVelocity | Controls joint velocities | Direct, low-level control | Requires continuous control | (num_joints,) |
| JointPosition | Controls joint positions | More stable than velocity | Less dynamic | (num_joints,) |
| JointTorque | Controls joint torques | Direct force control | Complex dynamics | (num_joints,) |
| EndEffectorPoseViaPlanning | Plans path to target pose | Collision-free paths | Slow, may fail | (7,) |
| EndEffectorPoseViaIK | IK to target pose | Fast | No collision checking | (7,) |
| ERJointViaIK | IK with specific joint constraints | Control redundant DOFs | Complex | (7+n,) |
| Discrete (Gripper) | Binary gripper control | Simple | Limited precision | (1,) |
| GripperJointPosition | Controls gripper joint positions | Precise control | More complex | (1,) |

Sources: [rlbench/action_modes/arm_action_modes.py:68-506](), [rlbench/action_modes/gripper_action_modes.py:40-154]()

## Creating Custom Action Modes

To create custom action modes, you can extend the base classes provided by RLBench:

1. For custom arm actions, extend `ArmActionMode` and implement:
   - `action(scene, action)`
   - `action_shape(scene)`
   - Optionally override `set_control_mode(robot)`

2. For custom gripper actions, extend `GripperActionMode` and implement:
   - `action(scene, action)`
   - `action_shape(scene)`
   - `action_bounds()`

3. For custom combined action modes, extend `ActionMode` and implement:
   - `action(scene, action)`
   - `action_shape(scene)`
   - `action_bounds()`

Custom action modes can be useful for task-specific control strategies or for implementing specialized robot control methods.

Sources: [rlbench/action_modes/action_mode.py:10-29](), [rlbench/action_modes/arm_action_modes.py:45-66](), [rlbench/action_modes/gripper_action_modes.py:16-37]()

---

# Page: Action Mode System

# Action Mode System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [rlbench/action_modes/action_mode.py](rlbench/action_modes/action_mode.py)
- [rlbench/action_modes/arm_action_modes.py](rlbench/action_modes/arm_action_modes.py)
- [rlbench/action_modes/gripper_action_modes.py](rlbench/action_modes/gripper_action_modes.py)

</details>



## Purpose and Overview

The Action Mode System in RLBench provides a flexible interface for controlling robotic manipulators by defining how actions are represented and processed. It separates the control mechanisms for the robot arm and gripper, allowing for modular composition of different control strategies. This separation enables researchers to experiment with various action representations while keeping the rest of the environment consistent.

This page focuses on the architecture and components of the action mode system. For specific details about arm action modes and gripper action modes, see [Arm Action Modes](#5.2) and [Gripper Action Modes](#5.3) respectively.

Sources: [rlbench/action_modes/action_mode.py:10-29](), [rlbench/action_modes/arm_action_modes.py:45-66](), [rlbench/action_modes/gripper_action_modes.py:16-37]()

## Core Architecture

The Action Mode System consists of three primary components:

1. **ActionMode**: The base class that combines arm and gripper action modes
2. **ArmActionMode**: The base class for all arm control strategies
3. **GripperActionMode**: The base class for all gripper control strategies

### Class Hierarchy

```mermaid
classDiagram
    class ActionMode {
        +arm_action_mode: ArmActionMode
        +gripper_action_mode: GripperActionMode
        +action(scene, action)
        +action_shape(scene)
        +action_bounds()
    }
    
    class ArmActionMode {
        +action(scene, action)
        +action_step(scene, action)
        +action_pre_step(scene, action)
        +action_post_step(scene, action)
        +action_shape(scene)
        +set_control_mode(robot)
    }
    
    class GripperActionMode {
        +action(scene, action)
        +action_step(scene, action)
        +action_pre_step(scene, action)
        +action_post_step(scene, action)
        +action_shape(scene)
        +action_bounds()
    }
    
    class MoveArmThenGripper {
        +action(scene, action)
        +action_shape(scene)
    }
    
    class JointPositionActionMode {
        +action(scene, action)
        +action_shape(scene)
        +action_bounds()
    }
    
    ActionMode <|-- MoveArmThenGripper
    ActionMode <|-- JointPositionActionMode
    
    ActionMode --> ArmActionMode : contains
    ActionMode --> GripperActionMode : contains
```

Sources: [rlbench/action_modes/action_mode.py:10-80](), [rlbench/action_modes/arm_action_modes.py:45-66](), [rlbench/action_modes/gripper_action_modes.py:16-37]()

### Action Flow

The action mode system processes actions through a sequence of steps, allowing for fine-grained control over the execution process.

```mermaid
sequenceDiagram
    participant Client
    participant ActionMode as "ActionMode<br>(MoveArmThenGripper)"
    participant ArmAction as "ArmActionMode"
    participant GripperAction as "GripperActionMode"
    participant Scene
    
    Client->>ActionMode: action(scene, action_array)
    ActionMode->>ActionMode: Split action array
    ActionMode->>ArmAction: action(scene, arm_action)
    ArmAction->>ArmAction: action_pre_step(scene, arm_action)
    ArmAction->>Scene: step()
    ArmAction->>ArmAction: action_post_step(scene, arm_action)
    ActionMode->>GripperAction: action(scene, gripper_action)
    GripperAction->>GripperAction: action_pre_step(scene, gripper_action)
    GripperAction->>Scene: step()
    GripperAction->>GripperAction: action_post_step(scene, gripper_action)
    ActionMode-->>Client: return
```

Sources: [rlbench/action_modes/action_mode.py:31-46](), [rlbench/action_modes/arm_action_modes.py:69-87](), [rlbench/action_modes/gripper_action_modes.py:123-143]()

## Core Action Mode Components

### ActionMode Base Class

The `ActionMode` class serves as the foundation of the action mode system. It combines an arm action mode and a gripper action mode to provide a complete interface for controlling the robot.

Key methods:
- `action(scene, action)`: Abstract method to execute the action
- `action_shape(scene)`: Abstract method to get the shape of the action array
- `action_bounds()`: Method to get the bounds of the action

Sources: [rlbench/action_modes/action_mode.py:10-29]()

### Arm Action Mode Base Class

The `ArmActionMode` class defines the interface for controlling the robot arm. It provides methods for executing actions and handling control modes.

Key methods:
- `action(scene, action)`: Execute the arm action
- `action_step(scene, action)`: Execute a single step of the action
- `action_pre_step(scene, action)`: Prepare for the action
- `action_post_step(scene, action)`: Clean up after the action
- `action_shape(scene)`: Get the shape of the action
- `set_control_mode(robot)`: Set the control mode of the robot

Sources: [rlbench/action_modes/arm_action_modes.py:45-66]()

### Gripper Action Mode Base Class

The `GripperActionMode` class defines the interface for controlling the robot gripper, with methods similar to those in `ArmActionMode`.

Key methods:
- `action(scene, action)`: Execute the gripper action
- `action_shape(scene)`: Get the shape of the action
- `action_bounds()`: Get the bounds of the action

Sources: [rlbench/action_modes/gripper_action_modes.py:16-37]()

## Concrete Action Modes

### MoveArmThenGripper

The `MoveArmThenGripper` class is a concrete implementation of `ActionMode` that first applies the arm action, then the gripper action. This is the most commonly used action mode.

```python
# Usage example
from rlbench.action_modes.action_mode import MoveArmThenGripper
from rlbench.action_modes.arm_action_modes import JointVelocity
from rlbench.action_modes.gripper_action_modes import Discrete

action_mode = MoveArmThenGripper(
    arm_action_mode=JointVelocity(),
    gripper_action_mode=Discrete()
)
```

Sources: [rlbench/action_modes/action_mode.py:31-46](), [README.md:159-161]()

### JointPositionActionMode

The `JointPositionActionMode` class is a preset action mode that applies arm and gripper actions simultaneously. It uses delta joint positions for the arm and absolute positions for the gripper.

```python
# Usage example
from rlbench.action_modes.action_mode import JointPositionActionMode

action_mode = JointPositionActionMode()
```

Sources: [rlbench/action_modes/action_mode.py:53-79]()

## Integration with RLBench

The Action Mode System is a core component of RLBench, interacting closely with the Environment, Scene, and Task classes.

```mermaid
graph TD
    subgraph "Core RLBench"
        ENV["Environment"]
        TASKENV["TaskEnvironment"]
        SCENE["Scene"]
        TASK["Task"]
    end
    
    subgraph "Action Mode System"
        AM["ActionMode"]
        ARM["ArmActionMode"]
        GRIP["GripperActionMode"]
    end
    
    ENV -->|"creates"| TASKENV
    TASKENV -->|"uses"| SCENE
    TASKENV -->|"contains"| TASK
    TASKENV -->|"contains"| AM
    AM -->|"contains"| ARM
    AM -->|"contains"| GRIP
    
    TASKENV -->|"step(action)"| AM
    AM -->|"action(scene, action)"| SCENE
    ARM -->|"action(scene, arm_action)"| SCENE
    GRIP -->|"action(scene, gripper_action)"| SCENE
```

Sources: [README.md:153-156](), [rlbench/action_modes/action_mode.py:31-46]()

## Action Mode Parameters

When creating an action mode, various parameters can be configured to customize the behavior:

### Arm Action Mode Parameters

| Parameter | Description | Applicable Classes |
|-----------|-------------|-------------------|
| `absolute_mode` | Whether to use absolute or delta (relative) positions/poses | JointPosition, EndEffectorPoseViaPlanning, EndEffectorPoseViaIK |
| `frame` | Reference frame (WORLD or EE) for end-effector actions | EndEffectorPoseViaPlanning, EndEffectorPoseViaIK |
| `collision_checking` | Whether to enable collision checking during planning | EndEffectorPoseViaPlanning, EndEffectorPoseViaIK |

Sources: [rlbench/action_modes/arm_action_modes.py:108-113](), [rlbench/action_modes/arm_action_modes.py:191-205](), [rlbench/action_modes/arm_action_modes.py:301-313]()

### Gripper Action Mode Parameters

| Parameter | Description | Applicable Classes |
|-----------|-------------|-------------------|
| `attach_grasped_objects` | Whether to attach grasped objects to the gripper | Discrete, GripperJointPosition |
| `detach_before_open` | Whether to detach objects before opening the gripper | Discrete, GripperJointPosition |
| `absolute_mode` | Whether to use absolute or delta joint positions | GripperJointPosition |

Sources: [rlbench/action_modes/gripper_action_modes.py:47-50](), [rlbench/action_modes/gripper_action_modes.py:115-121]()

## Action Shapes and Bounds

The action shape and bounds determine the format and valid range of action arrays that can be passed to the action mode.

### Action Shapes

The shape of an action array depends on the specific arm and gripper action modes used:

- `JointVelocity`: Number of robot joints
- `JointPosition`: Number of robot joints
- `JointTorque`: Number of robot joints
- `EndEffectorPoseViaPlanning`: 7 (position [x,y,z] and quaternion [qx,qy,qz,qw])
- `EndEffectorPoseViaIK`: 7 (position [x,y,z] and quaternion [qx,qy,qz,qw])
- `Discrete`: 1
- `GripperJointPosition`: 1

The total action shape for a combined action mode is the sum of the arm and gripper action shapes.

Sources: [rlbench/action_modes/arm_action_modes.py:89-90](), [rlbench/action_modes/arm_action_modes.py:133-134](), [rlbench/action_modes/arm_action_modes.py:165-166](), [rlbench/action_modes/arm_action_modes.py:282-283](), [rlbench/action_modes/arm_action_modes.py:346-347](), [rlbench/action_modes/gripper_action_modes.py:88-89](), [rlbench/action_modes/gripper_action_modes.py:145-146]()

### Action Bounds

Action bounds define the valid range of values for each element of the action array:

- `JointPositionActionMode`: Min = [-0.1, -0.1, -0.1, -0.1, -0.1, -0.1, -0.1, 0.0], Max = [0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.04]
- `Discrete`: Min = [0], Max = [1]
- `GripperJointPosition`: Min = [0], Max = [0.04]

For other action modes, bounds must be defined manually based on the specific requirements of the task.

Sources: [rlbench/action_modes/action_mode.py:77-79](), [rlbench/action_modes/gripper_action_modes.py:91-96](), [rlbench/action_modes/gripper_action_modes.py:148-153]()

## Error Handling

The Action Mode System includes error handling mechanisms to validate actions and detect invalid operations:

- `assert_action_shape`: Checks if the action array has the expected shape
- `assert_unit_quaternion`: Ensures quaternions have unit length
- `InvalidActionError`: Raised when an action is invalid or cannot be executed

Sources: [rlbench/action_modes/arm_action_modes.py:18-27](), [rlbench/action_modes/gripper_action_modes.py:9-13](), [rlbench/action_modes/arm_action_modes.py:220-272]()

## Usage Examples

The Action Mode System is typically used when creating an Environment instance:

```python
from rlbench.environment import Environment
from rlbench.action_modes.action_mode import MoveArmThenGripper
from rlbench.action_modes.arm_action_modes import JointVelocity
from rlbench.action_modes.gripper_action_modes import Discrete
from rlbench.tasks import ReachTarget

# Create an action mode
action_mode = MoveArmThenGripper(
    arm_action_mode=JointVelocity(),
    gripper_action_mode=Discrete()
)

# Create an environment with the action mode
env = Environment(action_mode)
env.launch()

# Get a task
task = env.get_task(ReachTarget)
descriptions, obs = task.reset()

# Take a step using the action mode
import numpy as np
action = np.random.normal(size=env.action_shape)
obs, reward, terminate = task.step(action)
```

Sources: [README.md:159-196]()

---

# Page: Arm Action Modes

# Arm Action Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlbench/action_modes/action_mode.py](rlbench/action_modes/action_mode.py)
- [rlbench/action_modes/arm_action_modes.py](rlbench/action_modes/arm_action_modes.py)
- [rlbench/action_modes/gripper_action_modes.py](rlbench/action_modes/gripper_action_modes.py)

</details>



This page documents the available arm action modes in RLBench, which control how robot arm movements are executed in the simulation. For information about gripper action modes, see [Gripper Action Modes](#5.3), and for the overall action mode system, see [Action Mode System](#5.1).

## Introduction

Arm action modes define how robot arm movements are specified and executed within the RLBench environment. These modes range from low-level joint control to high-level end-effector positioning, offering flexibility for different control paradigms and research requirements.

Each arm action mode implements a specific way to interpret action vectors and convert them into robot movements. This abstraction allows users to select an appropriate control paradigm for their specific tasks without modifying the underlying environment code.

Sources: [rlbench/action_modes/arm_action_modes.py:45-66]()

## Arm Action Mode Hierarchy

```mermaid
classDiagram
    class ArmActionMode {
        <<abstract>>
        +action(scene, action)*
        +action_step(scene, action)
        +action_pre_step(scene, action)
        +action_post_step(scene, action)
        +action_shape(scene)*
        +set_control_mode(robot)
    }
    
    class JointVelocity {
        +action(scene, action)
        +action_shape(scene)
        +set_control_mode(robot)
    }
    
    class JointPosition {
        -_absolute_mode: bool
        +action(scene, action)
        +action_shape(scene)
    }
    
    class JointTorque {
        +action(scene, action)
        +action_shape(scene)
        +set_control_mode(robot)
    }
    
    class EndEffectorPoseViaPlanning {
        -_absolute_mode: bool
        -_frame: RelativeFrame
        -_collision_checking: bool
        +action(scene, action)
        +action_shape(scene)
    }
    
    class EndEffectorPoseViaIK {
        -_absolute_mode: bool
        -_frame: RelativeFrame
        -_collision_checking: bool
        +action(scene, action)
        +action_shape(scene)
    }
    
    class ERJointViaIK {
        -_absolute_mode: bool
        -_frame: RelativeFrame
        -_collision_checking: bool
        -_excl_j_idx: List[int]
        +action(scene, action)
        +action_shape(scene)
    }
    
    ArmActionMode <|-- JointVelocity
    ArmActionMode <|-- JointPosition
    ArmActionMode <|-- JointTorque
    ArmActionMode <|-- EndEffectorPoseViaPlanning
    ArmActionMode <|-- EndEffectorPoseViaIK
    ArmActionMode <|-- ERJointViaIK
```

Sources: [rlbench/action_modes/arm_action_modes.py:45-505]()

## Base ArmActionMode Interface

The `ArmActionMode` is an abstract base class that defines the interface for all arm action modes:

```mermaid
classDiagram
    class ArmActionMode {
        <<abstract>>
        +action(scene: Scene, action: np.ndarray)*
        +action_step(scene: Scene, action: np.ndarray)
        +action_pre_step(scene: Scene, action: np.ndarray)
        +action_post_step(scene: Scene, action: np.ndarray)
        +action_shape(scene: Scene)*
        +set_control_mode(robot: Robot)
    }
```

The key methods in this interface are:

- `action()`: Abstract method that executes the action in the simulation
- `action_step()`, `action_pre_step()`, `action_post_step()`: Hooks for the action execution process
- `action_shape()`: Abstract method that returns the expected shape of the action vector
- `set_control_mode()`: Configures the robot's control mode appropriately for this action mode

Sources: [rlbench/action_modes/arm_action_modes.py:45-66]()

## Joint-Based Action Modes

These action modes directly control the joint parameters of the robot arm.

### JointVelocity

Controls the joint velocities of the arm, similar to the action space in many continuous control OpenAI Gym environments.

**Key Features:**
- Takes a vector of joint velocities as input
- Sets the target velocities for each joint
- Returns to zero velocity after step execution

**Method Implementations:**
- `action_pre_step()`: Sets the joint target velocities
- `action_step()`: Steps the simulation
- `action_post_step()`: Resets velocities to zero
- `set_control_mode()`: Disables control loop and locks motors at zero velocity

**Shape:** Number of arm joints (depends on robot model)

Sources: [rlbench/action_modes/arm_action_modes.py:68-95]()

### JointPosition

Controls the target joint positions of the arm, operating in either absolute or delta mode.

**Key Features:**
- Can operate in absolute mode (setting exact joint positions) or delta mode (changing current positions)
- The robot uses a simple control loop to reach the desired positions
- Can be used for precise positioning of the robot arm

**Constructor Parameters:**
- `absolute_mode` (bool): Whether to set absolute joint positions or delta changes

**Method Implementations:**
- `action_pre_step()`: Sets the joint target positions
- `action_step()`: Steps the simulation
- `action_post_step()`: Updates target positions to current positions

**Shape:** Number of arm joints (depends on robot model)

Sources: [rlbench/action_modes/arm_action_modes.py:97-134]()

### JointTorque

Controls the joint torques of the arm.

**Key Features:**
- Applies torque directly to the robot joints
- Uses velocity control combined with force limits to achieve torque control
- Useful for force-based control tasks

**Method Implementations:**
- `_torque_action()`: Helper method that sets joint velocities and forces
- `action_pre_step()`: Applies the torque action
- `action_step()`: Steps the simulation
- `action_post_step()`: Resets velocities to zero
- `set_control_mode()`: Disables the control loop

**Shape:** Number of arm joints (depends on robot model)

Sources: [rlbench/action_modes/arm_action_modes.py:137-170]()

## End-Effector-Based Action Modes

These action modes specify end-effector poses rather than individual joint parameters.

### EndEffectorPoseViaPlanning

High-level action mode where a target pose is given and reached via path planning.

**Key Features:**
- Takes a 7D vector representing position (x,y,z) and orientation (quaternion)
- Plans a path to the target pose using either linear planning or sample-based planning
- Can enable collision checking to ensure collision-free paths
- Can operate in absolute mode or delta mode, and in world frame or end-effector frame

**Constructor Parameters:**
- `absolute_mode` (bool): Whether to set absolute poses or delta changes
- `frame` (RelativeFrame): WORLD or EE frame
- `collision_checking` (bool): Whether to check for collisions during planning

**Method Implementations:**
- `action()`: Plans and executes a path to the target pose
- `_quick_boundary_check()`: Verifies target is within workspace

**Shape:** 7 (position [3] + quaternion orientation [4])

Sources: [rlbench/action_modes/arm_action_modes.py:172-284]()

### EndEffectorPoseViaIK

High-level action mode where a target pose is given and reached via inverse kinematics (IK).

**Key Features:**
- Takes a 7D vector representing position (x,y,z) and orientation (quaternion)
- Uses Jacobian-based IK to solve for joint positions
- Target must be close to current pose for successful solving
- Can operate in absolute mode or delta mode, and in world frame or end-effector frame

**Constructor Parameters:**
- `absolute_mode` (bool): Whether to set absolute poses or delta changes
- `frame` (RelativeFrame): WORLD or EE frame
- `collision_checking` (bool): Whether to check for collisions

**Method Implementations:**
- `action()`: Solves IK and moves to the target pose
- Terminates when target is reached or arm stops moving

**Shape:** 7 (position [3] + quaternion orientation [4])

Sources: [rlbench/action_modes/arm_action_modes.py:286-347]()

### ERJointViaIK

Advanced action mode that combines end-effector pose control with explicit control of specific joint angles (typically the elbow).

**Key Features:**
- Takes a vector representing end-effector pose plus specific joint angles
- Allows more precise control of arm configuration while maintaining end-effector pose
- Useful for avoiding obstacles or optimizing arm posture
- Can operate in absolute mode or delta mode, and in world frame or end-effector frame

**Constructor Parameters:**
- `absolute_mode` (bool): Whether to set absolute poses/angles or delta changes
- `frame` (RelativeFrame): WORLD or EE frame
- `collision_checking` (bool): Whether to check for collisions
- `commanded_joints` (List[int]): Indices of joints to explicitly control
- `eps` (float): Error tolerance for joint positioning
- `delta_angle` (bool): Whether to use delta angles for commanded joints

**Method Implementations:**
- `action()`: Solves constrained IK with specific joint constraints
- Handles special cases for joint 0 (base) and joint 6 (wrist)

**Shape:** 7 + number of commanded joints (typically 8 for pose + elbow angle)

Sources: [rlbench/action_modes/arm_action_modes.py:349-506]()

## Reference Frames

Several arm action modes (particularly end-effector-based ones) support different reference frames for specifying positions and orientations:

```mermaid
classDiagram
    class RelativeFrame {
        <<enum>>
        WORLD
        EE
    }
```

- `WORLD`: Positions and orientations are specified in the world coordinate frame
- `EE`: Positions and orientations are specified relative to the current end-effector pose

The choice of reference frame greatly affects how actions are interpreted:
- World frame is useful for absolute positioning
- End-effector frame is useful for incremental movements relative to current position

Sources: [rlbench/action_modes/arm_action_modes.py:40-42]()

## Integration with Action Mode System

Arm action modes are typically used in conjunction with gripper action modes through the `ActionMode` system:

```mermaid
graph TD
    subgraph "Action Mode System"
        AM["ActionMode"]
        MATG["MoveArmThenGripper"]
        JPAM["JointPositionActionMode"]
    end
    
    subgraph "Arm Action Modes"
        ARM["ArmActionMode"]
        JV["JointVelocity"]
        JP["JointPosition"]
        JT["JointTorque"]
        EEVP["EndEffectorPoseViaPlanning"]
        EEVIK["EndEffectorPoseViaIK"]
        ERJVIK["ERJointViaIK"]
    end
    
    subgraph "Gripper Action Modes"
        GAM["GripperActionMode"]
        GD["Discrete"]
        GJP["GripperJointPosition"]
    end
    
    AM --> ARM
    AM --> GAM
    MATG -.-> AM
    JPAM -.-> AM
    
    ARM --> JV
    ARM --> JP
    ARM --> JT
    ARM --> EEVP
    ARM --> EEVIK
    ARM --> ERJVIK
    
    GAM --> GD
    GAM --> GJP
    
    MATG --> ARM
    MATG --> GAM
    JPAM --> JP
    JPAM --> GJP
```

The `ActionMode` class combines an arm action mode with a gripper action mode to provide a complete action interface for the robot. The most common implementation is `MoveArmThenGripper`, which applies the arm action followed by the gripper action.

Sources: [rlbench/action_modes/action_mode.py:10-47](), [rlbench/action_modes/arm_action_modes.py:45-66]()

## Usage Examples

### Basic Usage with JointPosition

```python
from rlbench.action_modes.arm_action_modes import JointPosition
from rlbench.action_modes.gripper_action_modes import Discrete
from rlbench.action_modes.action_mode import MoveArmThenGripper

# Create a delta joint position action mode
arm_action_mode = JointPosition(absolute_mode=False)

# Create a discrete gripper action mode
gripper_action_mode = Discrete(attach_grasped_objects=True)

# Combine them into a single action mode
action_mode = MoveArmThenGripper(arm_action_mode, gripper_action_mode)

# When setting up the environment
env = Environment(action_mode=action_mode, ...)
```

### EndEffectorPoseViaPlanning with Collision Checking

```python
from rlbench.action_modes.arm_action_modes import EndEffectorPoseViaPlanning, RelativeFrame
from rlbench.action_modes.gripper_action_modes import Discrete
from rlbench.action_modes.action_mode import MoveArmThenGripper

# Create an end-effector pose action mode with collision checking
arm_action_mode = EndEffectorPoseViaPlanning(
    absolute_mode=True,
    frame=RelativeFrame.WORLD,
    collision_checking=True
)

# Create a discrete gripper action mode
gripper_action_mode = Discrete(attach_grasped_objects=True)

# Combine them into a single action mode
action_mode = MoveArmThenGripper(arm_action_mode, gripper_action_mode)

# When setting up the environment
env = Environment(action_mode=action_mode, ...)
```

## Action Mode Selection Guide

The following table provides guidance on when to use each arm action mode:

| Action Mode | Best Used For | Considerations |
|-------------|---------------|----------------|
| `JointVelocity` | Dynamic tasks requiring smooth motion | Less precise for static positioning |
| `JointPosition` | Precise joint control, robot-centric tasks | Requires knowledge of robot kinematics |
| `JointTorque` | Force-sensitive tasks, compliance | More complex dynamics, less precise positioning |
| `EndEffectorPoseViaPlanning` | Complex movements in cluttered spaces | Slower execution due to planning |
| `EndEffectorPoseViaIK` | Efficient end-effector positioning | May fail if target is too far from current pose |
| `ERJointViaIK` | Specific arm configurations while maintaining end-effector pose | More complex to configure and use |

Sources: [rlbench/action_modes/arm_action_modes.py:68-506]()

---

# Page: Gripper Action Modes

# Gripper Action Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlbench/action_modes/action_mode.py](rlbench/action_modes/action_mode.py)
- [rlbench/action_modes/arm_action_modes.py](rlbench/action_modes/arm_action_modes.py)
- [rlbench/action_modes/gripper_action_modes.py](rlbench/action_modes/gripper_action_modes.py)

</details>



This document explains the gripper action modes in RLBench, which define how robot grippers can be controlled within the simulation environment. Gripper action modes provide an abstraction layer for controlling the opening and closing of a robot's gripper during manipulation tasks. For information about arm action modes, see [Arm Action Modes](#5.2).

## Overview

Gripper action modes in RLBench define how actions are translated into gripper movements in the simulation. The system supports different control schemes, including discrete open/close actions and continuous joint position control.

```mermaid
classDiagram
    class GripperActionMode {
        +action(scene, action)
        +action_step(scene, action)
        +action_pre_step(scene, action)
        +action_post_step(scene, action)
        +action_shape(scene)
        +action_bounds()
    }
    
    class Discrete {
        -_attach_grasped_objects: bool
        -_detach_before_open: bool
        +action(scene, action)
        +action_shape(scene)
        +action_bounds()
    }
    
    class GripperJointPosition {
        -_attach_grasped_objects: bool
        -_detach_before_open: bool
        -_absolute_mode: bool
        -_control_mode_set: bool
        +action(scene, action)
        +action_pre_step(scene, action)
        +action_step(scene, action)
        +action_post_step(scene, action)
        +action_shape(scene)
        +action_bounds()
    }
    
    GripperActionMode <|-- Discrete
    GripperActionMode <|-- GripperJointPosition
```

Sources: [rlbench/action_modes/gripper_action_modes.py:16-38](), [rlbench/action_modes/gripper_action_modes.py:40-97](), [rlbench/action_modes/gripper_action_modes.py:99-154]()

## Base Interface

The `GripperActionMode` class is an abstract base class that defines the interface for all gripper action modes. It requires implementing:

- `action(scene, action)`: Execute a gripper action
- `action_shape(scene)`: Return the shape of the action vector
- `action_bounds()`: Return the min and max bounds of the action

Additionally, it provides helper methods that can be implemented for more fine-grained control:
- `action_pre_step`: Preparation before simulation step
- `action_step`: Execute a simulation step
- `action_post_step`: Operations after simulation step

Sources: [rlbench/action_modes/gripper_action_modes.py:16-38]()

## Discrete Gripper Action Mode

The `Discrete` gripper action mode provides binary control over the gripper (open or closed). This is the simplest and most commonly used gripper action mode.

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `attach_grasped_objects` | bool | `True` | Whether to automatically attach grasped objects to the gripper |
| `detach_before_open` | bool | `True` | Whether to detach objects before opening the gripper |

### Action Format

- Action shape: (1,)
- Action range: [0, 1]
- Values > 0.5 are interpreted as "open" (1.0)
- Values ≤ 0.5 are interpreted as "close" (0.0)

### Behavior

```mermaid
flowchart TD
    A["Input: Action Value"] --> B{"Value > 0.5?"}
    B -->|"Yes"| C["Discretize to 1.0 (Open)"]
    B -->|"No"| D["Discretize to 0.0 (Close)"]
    C --> E{"Current State?"}
    D --> F{"Current State?"}
    E -->|"Already Open"| Z["No Action"]
    E -->|"Closed"| G["Release Objects"]
    F -->|"Already Closed"| Z
    F -->|"Open"| H["Close Gripper"]
    H --> I{"Attach Objects?"}
    I -->|"Yes"| J["Attempt to Grasp Objects"]
    I -->|"No"| Z
    G --> K["Actuate Gripper to Open"]
    J --> L["Actuate Gripper to Close"]
    K --> Z["End"]
    L --> Z
```

Sources: [rlbench/action_modes/gripper_action_modes.py:40-97]()

## GripperJointPosition Action Mode

The `GripperJointPosition` action mode allows for more fine-grained control of the gripper by directly setting joint positions. It can operate in absolute mode (setting exact positions) or delta mode (changing positions relative to current state).

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `attach_grasped_objects` | bool | `True` | Whether to automatically attach grasped objects to the gripper |
| `detach_before_open` | bool | `True` | Whether to detach objects before opening the gripper |
| `absolute_mode` | bool | `True` | If `True`, action values are treated as absolute joint positions; if `False`, they are treated as deltas from current positions |

### Action Format

- Action shape: (1,)
- Action range: [0, 0.04] (where 0 is fully closed and 0.04 is fully open)
- The same action is applied to both gripper joints

### Behavior

The `GripperJointPosition` mode follows these steps:
1. Ensures control loop is enabled on the gripper
2. Processes the action value (either as absolute or delta)
3. Sets joint target positions for both gripper joints
4. Steps the simulation
5. Updates joint target positions to current positions to prevent drift

Sources: [rlbench/action_modes/gripper_action_modes.py:99-154]()

## Integration with Action Mode System

Gripper action modes are typically used in conjunction with arm action modes to create a complete robot control interface. The `ActionMode` class combines an arm action mode and a gripper action mode.

```mermaid
classDiagram
    class ActionMode {
        +arm_action_mode: ArmActionMode
        +gripper_action_mode: GripperActionMode
        +action(scene, action)
        +action_shape(scene)
        +action_bounds()
    }
    
    class MoveArmThenGripper {
        +action(scene, action)
        +action_shape(scene)
    }
    
    class JointPositionActionMode {
        +action(scene, action)
        +action_shape(scene)
        +action_bounds()
    }
    
    class ArmActionMode {
        +action(scene, action)
        +action_shape(scene)
    }
    
    class GripperActionMode {
        +action(scene, action)
        +action_shape(scene)
        +action_bounds()
    }
    
    ActionMode <|-- MoveArmThenGripper
    ActionMode <|-- JointPositionActionMode
    ActionMode --> ArmActionMode
    ActionMode --> GripperActionMode
```

Sources: [rlbench/action_modes/action_mode.py:10-29](), [rlbench/action_modes/action_mode.py:31-46](), [rlbench/action_modes/action_mode.py:53-80]()

### Example Usage: MoveArmThenGripper

The `MoveArmThenGripper` class is a common action mode that:
1. First applies the arm action
2. Then applies the gripper action

This sequential approach ensures that the arm is in position before the gripper acts, which is often desired in manipulation tasks.

When using this mode, the action vector is split into two parts:
- The first part (of size determined by `arm_action_mode.action_shape()`) controls the arm
- The second part (of size determined by `gripper_action_mode.action_shape()`) controls the gripper

Sources: [rlbench/action_modes/action_mode.py:31-46]()

### Example Usage: JointPositionActionMode

The `JointPositionActionMode` is a pre-configured action mode that:
- Uses delta joint position control for the arm (`JointPosition(False)`)
- Uses absolute joint position control for the gripper (`GripperJointPosition(True)`)
- Applies arm and gripper actions simultaneously

This action mode provides reasonable defaults for many manipulation tasks, with action bounds defined as:
- Arm: [-0.1, 0.1] for each of the 7 joints
- Gripper: [0.0, 0.04] for the opening amount

Sources: [rlbench/action_modes/action_mode.py:53-80]()

## Common Use Cases

### Basic Open/Close Control

For tasks that only require binary gripper control (e.g., pick and place tasks), the `Discrete` gripper action mode is recommended. This simplifies the control problem by reducing the action space to a binary decision.

### Precise Manipulation

For tasks requiring more precise control of the gripper (e.g., manipulating small objects or objects with varying sizes), the `GripperJointPosition` mode in absolute mode provides fine-grained control.

### Force Control Simulation

When the task requires simulating different gripping forces, the `GripperJointPosition` mode can be used to control the gripper aperture, indirectly simulating different grip strengths.

Sources: [rlbench/action_modes/gripper_action_modes.py:40-97](), [rlbench/action_modes/gripper_action_modes.py:99-154]()

## Implementation Details

### Object Attachment and Detachment

Both gripper action modes have parameters to control:
1. Whether to automatically attach grasped objects to the gripper (`attach_grasped_objects`)
2. Whether to detach objects before opening the gripper (`detach_before_open`)

In the `Discrete` mode, when closing the gripper (`action = 0.0`) and `attach_grasped_objects` is `True`, the system:
1. Checks for objects registered as "graspable" in the task
2. Attempts to grasp these objects if they are within the gripper

When opening the gripper (`action = 1.0`), any attached objects are released if `detach_before_open` is `True`.

Sources: [rlbench/action_modes/gripper_action_modes.py:40-97]()

### Action Validation

Both gripper action modes include validation to ensure actions have the correct shape and are within bounds. The `assert_action_shape` function is used to verify that the provided action matches the expected shape, throwing an `InvalidActionError` if the shape is incorrect.

Sources: [rlbench/action_modes/gripper_action_modes.py:9-14]()

---

# Page: Custom Action Modes

# Custom Action Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [rlbench/action_modes/action_mode.py](rlbench/action_modes/action_mode.py)
- [rlbench/action_modes/arm_action_modes.py](rlbench/action_modes/arm_action_modes.py)
- [rlbench/action_modes/gripper_action_modes.py](rlbench/action_modes/gripper_action_modes.py)

</details>



This page provides a guide on how to create custom action modes in RLBench. Action modes define how the robot's movements are controlled through user-provided actions. RLBench allows users to create custom action modes to suit specific research needs by extending the existing action mode framework. For general information about the action mode system and built-in action modes, see [Action Mode System](#5.1), [Arm Action Modes](#5.2), and [Gripper Action Modes](#5.3).

## Action Mode Architecture Overview

The action mode system in RLBench follows a hierarchical design pattern:

```mermaid
classDiagram
    class ActionMode {
        +arm_action_mode
        +gripper_action_mode
        +action(scene, action)
        +action_shape(scene)
        +action_bounds()
    }

    class ArmActionMode {
        +action(scene, action)
        +action_shape(scene)
        +action_pre_step(scene, action)
        +action_step(scene, action)
        +action_post_step(scene, action)
        +set_control_mode(robot)
    }

    class GripperActionMode {
        +action(scene, action)
        +action_shape(scene)
        +action_pre_step(scene, action)
        +action_step(scene, action)
        +action_post_step(scene, action)
        +action_bounds()
    }

    ActionMode --> ArmActionMode : uses
    ActionMode --> GripperActionMode : uses
```

Sources: [rlbench/action_modes/action_mode.py:10-29](), [rlbench/action_modes/arm_action_modes.py:45-66](), [rlbench/action_modes/gripper_action_modes.py:16-37]()

This design allows you to:
1. Create custom arm action modes for controlling the robot arm
2. Create custom gripper action modes for controlling the gripper
3. Create custom action modes that combine arm and gripper actions in specific ways

## Creating a Custom Action Mode

A custom action mode combines an arm action mode and a gripper action mode and defines how they should be used together. To create a custom action mode, you need to extend the `ActionMode` base class and implement at least the `action()` and `action_shape()` methods.

### Base Class Requirements

```mermaid
classDiagram
    class ActionMode {
        +arm_action_mode: ArmActionMode
        +gripper_action_mode: GripperActionMode
        +action(scene, action)*
        +action_shape(scene)*
        +action_bounds()
    }
    
    class CustomActionMode {
        +action(scene, action)
        +action_shape(scene)
        +action_bounds()
    }
    
    ActionMode <|-- CustomActionMode : extends
```

Sources: [rlbench/action_modes/action_mode.py:10-29]()

### Required Methods to Implement

1. **`action(scene, action)`**: This method defines how the input action vector is processed and applied to the robot.
   - Input `action` is a numpy array provided by the user/agent
   - You need to determine how to split and apply this action to the arm and gripper

2. **`action_shape(scene)`**: This method returns the shape of the action vector expected by this action mode.
   - Usually combines the shapes of arm and gripper action modes

3. **`action_bounds()`** (optional but recommended): Returns the min and max bounds of the action space.

### Example Implementation Pattern

The most common pattern when implementing a custom action mode is to:

1. Divide the input action vector into arm and gripper components
2. Apply the arm and gripper actions in a specific sequence
3. Define how scene steps are executed around these actions

Here is an example pattern based on the existing `MoveArmThenGripper` implementation:

```python
class MyCustomActionMode(ActionMode):
    def __init__(self, arm_action_mode, gripper_action_mode):
        super().__init__(arm_action_mode, gripper_action_mode)
        
    def action(self, scene, action):
        # 1. Split the action vector
        arm_act_size = np.prod(self.arm_action_mode.action_shape(scene))
        arm_action = action[:arm_act_size]
        gripper_action = action[arm_act_size:]
        
        # 2. Apply actions in custom sequence
        # For example, prepare arm movement
        self.arm_action_mode.action_pre_step(scene, arm_action)
        
        # Apply gripper pre-action
        self.gripper_action_mode.action_pre_step(scene, gripper_action)
        
        # Step the scene (simulate)
        scene.step()
        
        # Apply post-step actions
        self.arm_action_mode.action_post_step(scene, arm_action)
        self.gripper_action_mode.action_post_step(scene, gripper_action)
        
    def action_shape(self, scene):
        arm_shape = np.prod(self.arm_action_mode.action_shape(scene))
        gripper_shape = np.prod(self.gripper_action_mode.action_shape(scene))
        return arm_shape + gripper_shape
        
    def action_bounds(self):
        # Define appropriate bounds for your action space
        # For example:
        return np.array([-0.1, -0.1, -0.1, 0.0]), np.array([0.1, 0.1, 0.1, 1.0])
```

Sources: [rlbench/action_modes/action_mode.py:31-47](), [rlbench/action_modes/action_mode.py:53-80]()

## Creating Custom Arm Action Modes

Custom arm action modes allow you to define how actions are translated into robot arm movements. This can be particularly useful for research requiring specialized control schemes.

### ArmActionMode Interface

To create a custom arm action mode, extend the `ArmActionMode` abstract class:

```mermaid
classDiagram
    class ArmActionMode {
        +action(scene, action)*
        +action_pre_step(scene, action)
        +action_step(scene, action)
        +action_post_step(scene, action)
        +action_shape(scene)*
        +set_control_mode(robot)
    }
    
    class CustomArmActionMode {
        +action(scene, action)
        +action_pre_step(scene, action)
        +action_step(scene, action)
        +action_post_step(scene, action)
        +action_shape(scene)
        +set_control_mode(robot)
    }
    
    ArmActionMode <|-- CustomArmActionMode : extends
```

Sources: [rlbench/action_modes/arm_action_modes.py:45-66]()

### Required Methods to Implement

1. **`action(scene, action)`**: Main method that processes the arm action
2. **`action_shape(scene)`**: Returns the expected shape of the arm action vector
3. **`action_pre_step(scene, action)`**: (optional) Setup before scene step
4. **`action_step(scene, action)`**: (optional) Called during the step
5. **`action_post_step(scene, action)`**: (optional) Cleanup after scene step
6. **`set_control_mode(robot)`**: (optional) Configure control loop settings

### Implementation Strategy

When implementing a custom arm action mode, you typically follow this pattern:

1. Process and validate the input action
2. Apply the action to the robot arm
3. Handle simulation stepping appropriately
4. Clean up after execution

Looking at existing arm action modes like `JointVelocity`, `JointPosition`, or `EndEffectorPoseViaIK` provides good examples:

```python
class MyCustomArmActionMode(ArmActionMode):
    def __init__(self, custom_parameter=1.0):
        self._custom_parameter = custom_parameter
        
    def action(self, scene, action):
        self.action_pre_step(scene, action)
        self.action_step(scene, action)
        self.action_post_step(scene, action)
        
    def action_pre_step(self, scene, action):
        # Validate action shape
        assert_action_shape(action, self.action_shape(scene))
        
        # Process action and apply to robot
        processed_action = self._process_action(action)
        scene.robot.arm.set_joint_target_positions(processed_action)
        
    def action_step(self, scene, action):
        # Execute simulation step
        scene.step()
        
    def action_post_step(self, scene, action):
        # Clean up
        scene.robot.arm.set_joint_target_positions(
            scene.robot.arm.get_joint_positions())
            
    def _process_action(self, action):
        # Custom action processing logic
        return action * self._custom_parameter
        
    def action_shape(self, scene):
        # Return expected action shape based on robot configuration
        return (scene.robot.arm.get_joint_count(),)
        
    def set_control_mode(self, robot):
        # Configure robot control mode
        robot.arm.set_control_loop_enabled(True)
```

Sources: [rlbench/action_modes/arm_action_modes.py:68-95](), [rlbench/action_modes/arm_action_modes.py:97-135]()

## Creating Custom Gripper Action Modes

Custom gripper action modes define how actions control the robot's gripper. This section explains how to implement your own gripper control scheme.

### GripperActionMode Interface

To create a custom gripper action mode, extend the `GripperActionMode` abstract class:

```mermaid
classDiagram
    class GripperActionMode {
        +action(scene, action)*
        +action_pre_step(scene, action)
        +action_step(scene, action)
        +action_post_step(scene, action)
        +action_shape(scene)*
        +action_bounds()*
    }
    
    class CustomGripperActionMode {
        +action(scene, action)
        +action_pre_step(scene, action)
        +action_step(scene, action)
        +action_post_step(scene, action)
        +action_shape(scene)
        +action_bounds()
    }
    
    GripperActionMode <|-- CustomGripperActionMode : extends
```

Sources: [rlbench/action_modes/gripper_action_modes.py:16-37]()

### Required Methods to Implement

1. **`action(scene, action)`**: Main method that processes the gripper action
2. **`action_shape(scene)`**: Returns the expected shape of the gripper action vector
3. **`action_bounds()`**: Returns the min and max bounds of the gripper action space
4. **`action_pre_step(scene, action)`**: (optional) Setup before scene step
5. **`action_step(scene, action)`**: (optional) Called during the step
6. **`action_post_step(scene, action)`**: (optional) Cleanup after scene step

### Implementation Example

A typical implementation for a custom gripper action mode might follow this pattern:

```python
class MyCustomGripperMode(GripperActionMode):
    def __init__(self, attach_objects=True):
        self._attach_objects = attach_objects
        
    def action(self, scene, action):
        # Validate action
        assert_action_shape(action, self.action_shape(scene))
        
        # Process action
        processed_action = self._process_action(action)
        
        # Apply to gripper
        scene.robot.gripper.set_joint_target_positions(processed_action)
        
        # Check for object grasping/releasing if needed
        if self._attach_objects:
            self._handle_grasping(scene, processed_action)
            
    def _process_action(self, action):
        # Custom processing logic
        return action
        
    def _handle_grasping(self, scene, action):
        # Logic to attach/detach objects
        pass
        
    def action_shape(self, scene):
        return (1,)  # Most gripper actions are 1-dimensional
        
    def action_bounds(self):
        return np.array([0.0]), np.array([1.0])
```

Sources: [rlbench/action_modes/gripper_action_modes.py:40-96](), [rlbench/action_modes/gripper_action_modes.py:99-153]()

## Combining Custom Components

The real power of RLBench's action mode system comes from the ability to mix and match custom components. Let's see how to combine custom arm and gripper action modes:

```mermaid
graph TD
    subgraph "Custom Action Mode System"
        CAM["CustomActionMode"]
        CARM["CustomArmActionMode"]
        CGM["CustomGripperActionMode"]
        
        CAM --> CARM
        CAM --> CGM
    end
    
    subgraph "Usage in Environment"
        ENV["Environment"]
        TE["TaskEnvironment"]
        TASK["Task"]
        
        ENV --> |"instantiates with"| CAM
        ENV --> TE
        TE --> |"uses"| CAM
        TE --> TASK
    end
```

Sources: [rlbench/action_modes/action_mode.py:10-29](), [README.md:151-172]()

### Example: Creating and Using a Custom Action Mode System

1. **Define your custom components**:
   ```python
   class MyArmMode(ArmActionMode):
       # Implementation...
       
   class MyGripperMode(GripperActionMode):
       # Implementation...
       
   class MyCombinedActionMode(ActionMode):
       # Implementation...
   ```

2. **Instantiate and use in the environment**:
   ```python
   # Create custom action mode components
   arm_mode = MyArmMode()
   gripper_mode = MyGripperMode()
   
   # Combine them
   action_mode = MyCombinedActionMode(arm_mode, gripper_mode)
   
   # Use in environment
   env = Environment(action_mode=action_mode)
   env.launch()
   ```

## Best Practices for Custom Action Modes

### 1. Action Validation

Always validate actions to ensure they match the expected shape and are within bounds:

```python
def action_pre_step(self, scene, action):
    # Check action shape
    assert_action_shape(action, self.action_shape(scene))
    
    # Check action bounds if applicable
    if np.any(action < lower_bounds) or np.any(action > upper_bounds):
        raise InvalidActionError('Action outside allowed bounds')
```

Sources: [rlbench/action_modes/arm_action_modes.py:18-22](), [rlbench/action_modes/gripper_action_modes.py:9-13]()

### 2. Proper Error Handling

Use RLBench's built-in exceptions for consistent error reporting:

```python
from rlbench.backend.exceptions import InvalidActionError

# Later in code
if some_condition_fails:
    raise InvalidActionError('Meaningful error message about what went wrong')
```

Sources: [rlbench/action_modes/arm_action_modes.py:12](), [rlbench/action_modes/gripper_action_modes.py:5]()

### 3. Performance Considerations

- Avoid excessive simulation steps, as they significantly impact performance
- Consider using the three-phase action pattern (pre_step, step, post_step) for more control
- Clean up after actions (e.g., resetting target positions) to avoid unwanted robot behavior

### 4. Testing Custom Action Modes

Test your custom action modes with simple tasks first:

```python
from rlbench.environment import Environment
from rlbench.tasks import ReachTarget

# Use your custom action mode
env = Environment(action_mode=your_custom_action_mode)
env.launch()

# Try with a simple task
task = env.get_task(ReachTarget)
task.reset()

# Test with various actions
actions = [...]  # Your test actions
for action in actions:
    obs, reward, terminate = task.step(action)
```

## Real-World Example: Simultaneous Arm and Gripper Control

Here's a complete example of a custom action mode that applies arm and gripper actions simultaneously, unlike the default `MoveArmThenGripper` which applies them sequentially:

```python
class SimultaneousArmGripperMode(ActionMode):
    """Action mode that applies arm and gripper actions simultaneously.
    
    Unlike MoveArmThenGripper, this mode executes both arm and gripper
    movements in a single simulation step.
    """
    
    def __init__(self, arm_action_mode, gripper_action_mode):
        super().__init__(arm_action_mode, gripper_action_mode)
    
    def action(self, scene, action):
        # Split action
        arm_size = np.prod(self.arm_action_mode.action_shape(scene))
        arm_action = action[:arm_size]
        gripper_action = action[arm_size:]
        
        # Apply pre-steps
        self.arm_action_mode.action_pre_step(scene, arm_action)
        self.gripper_action_mode.action_pre_step(scene, gripper_action)
        
        # Execute simulation step
        scene.step()
        
        # Apply post-steps
        self.arm_action_mode.action_post_step(scene, arm_action)
        self.gripper_action_mode.action_post_step(scene, gripper_action)
    
    def action_shape(self, scene):
        arm_shape = np.prod(self.arm_action_mode.action_shape(scene))
        gripper_shape = np.prod(self.gripper_action_mode.action_shape(scene))
        return arm_shape + gripper_shape
    
    def action_bounds(self):
        # Combine arm and gripper bounds
        arm_min, arm_max = self.arm_action_mode.action_bounds()
        grip_min, grip_max = self.gripper_action_mode.action_bounds()
        return np.concatenate([arm_min, grip_min]), np.concatenate([arm_max, grip_max])
```

Sources: [rlbench/action_modes/action_mode.py:53-80]()

## Conclusion

Creating custom action modes in RLBench provides a powerful way to tailor the robot control interface to your specific research needs. By extending the base classes and implementing the required methods, you can define exactly how actions should be interpreted and applied to the robot.

Remember these key points:
- Extend `ActionMode` to create custom combined action modes
- Extend `ArmActionMode` for custom arm control behaviors
- Extend `GripperActionMode` for custom gripper control behaviors
- Properly validate actions and handle errors
- Consider performance when implementing simulation steps

For further reading, refer to the existing action mode implementations in the codebase to understand the patterns and best practices employed.

---

# Page: Integration

# Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/rlbench_gym.py](examples/rlbench_gym.py)
- [tests/unit/test_gym.py](tests/unit/test_gym.py)

</details>



This page documents how to integrate RLBench with other frameworks and libraries, particularly reinforcement learning frameworks. RLBench is designed to work seamlessly with external tools to facilitate research and development in robotic manipulation. For information about specific tools included with RLBench, see [Tools](#7).

## Integration Architecture

RLBench is designed with a modular architecture that enables integration with popular reinforcement learning and robotics frameworks. The core integration approach involves exposing RLBench's task environments through standardized interfaces that other frameworks can consume.

```mermaid
graph TD
    subgraph "RLBench Core"
        ENV["Environment"]
        TASK_ENV["TaskEnvironment"]
        TASK["Task"]
        OBS["Observation"]
        ACT["ActionMode"]
    end

    subgraph "Integration Layer"
        GYM_ENV["Gymnasium Environment Wrapper"]
        OTHER["Other Framework Adapters"]
    end

    subgraph "External Frameworks"
        GYM["Gymnasium"]
        OTHER_FRAMEWORKS["Other RL/Robotics Frameworks"]
    end

    ENV --> TASK_ENV
    TASK_ENV --> TASK
    TASK_ENV --> OBS
    TASK_ENV --> ACT
    
    TASK_ENV --> GYM_ENV
    TASK_ENV --> OTHER
    
    GYM_ENV --> GYM
    OTHER --> OTHER_FRAMEWORKS
```

Sources: [examples/rlbench_gym.py]()

## Gymnasium Integration

RLBench provides built-in integration with the Gymnasium (formerly Gym) reinforcement learning framework, allowing you to use RLBench environments with standard Gymnasium-compatible RL algorithms and tools.

### Environment Registration

RLBench tasks are registered as Gymnasium environments following a consistent naming pattern:

```
rlbench/{task_name}-{observation_mode}-v0
```

Where:
- `task_name`: The name of the RLBench task (e.g., "reach_target", "stack_blocks")
- `observation_mode`: The type of observations provided by the environment (e.g., "state", "vision")
- `v0`: Version number of the environment

```mermaid
classDiagram
    class "gym.Env" {
        +reset()
        +step(action)
        +render()
        +close()
    }

    class "RLBenchEnv" {
        -task_env: TaskEnvironment
        -observation_mode: str
        -action_mode: ActionMode
        +reset()
        +step(action)
        +render()
        +close()
    }

    class "TaskEnvironment" {
        +reset()
        +step(action)
        +get_observation()
    }

    "gym.Env" <|-- "RLBenchEnv"
    "RLBenchEnv" --> "TaskEnvironment"
```

Sources: [tests/unit/test_gym.py:1-14](), [examples/rlbench_gym.py:1-5]()

### Using RLBench with Gymnasium

To use a RLBench task with Gymnasium, simply use the `gym.make()` function with the appropriate environment ID:

```python
import gymnasium as gym
import rlbench

# Create a RLBench environment with state-based observations
env = gym.make('rlbench/reach_target-state-v0')

# Or with vision-based observations
env = gym.make('rlbench/reach_target-vision-v0', render_mode="rgb_array")
```

Once created, you can interact with the environment using the standard Gymnasium interface:

```python
obs, info = env.reset()
action = env.action_space.sample()  # Random action
obs, reward, terminated, truncated, info = env.step(action)
```

Sources: [examples/rlbench_gym.py](), [tests/unit/test_gym.py:9-24]()

### Available Observation Modes

RLBench Gymnasium environments support different observation modes:

| Mode | Description | Observation Space |
|------|-------------|------------------|
| `state` | Low-dimensional state representation | Dict containing joint positions, gripper state, and task-specific low-dim state |
| `vision` | Vision-based observations | Dict containing camera images and low-dim state |

### Example: Basic Training Loop

Here's an example of a basic training loop using RLBench with Gymnasium:

```mermaid
sequenceDiagram
    participant Agent
    participant GymEnv as Gymnasium Environment
    participant RLBench as RLBench TaskEnvironment
    
    Agent->>GymEnv: gym.make('rlbench/reach_target-vision-v0')
    GymEnv->>RLBench: Create TaskEnvironment
    
    loop Training Loop
        Agent->>GymEnv: reset()
        GymEnv->>RLBench: reset()
        RLBench-->>GymEnv: observation
        GymEnv-->>Agent: observation
        
        loop Episode
            Agent->>Agent: policy(observation)
            Agent->>GymEnv: step(action)
            GymEnv->>RLBench: step(action)
            RLBench-->>GymEnv: observation, reward, terminated
            GymEnv-->>Agent: observation, reward, terminated, truncated, info
            
            alt terminated or truncated
                Agent->>GymEnv: reset()
                GymEnv->>RLBench: reset()
                RLBench-->>GymEnv: observation
                GymEnv-->>Agent: observation
            end
        end
    end
```

Sources: [examples/rlbench_gym.py:8-21]()

## Performance Considerations

When integrating RLBench with external frameworks, consider these performance aspects:

1. **Rendering**: Rendering increases step time, which may impact training speed
2. **Observation modes**: Vision-based observations require more computation than state-based ones
3. **Parallel environments**: Consider using parallel environments for faster training

The example below demonstrates how to benchmark the performance of a RLBench Gymnasium environment:

```python
from gymnasium.utils.performance import benchmark_step
fps = benchmark_step(env, target_duration=10)
print(f"FPS: {fps:.2f}")
```

Sources: [examples/rlbench_gym.py:19-20]()

## Integration with Other Frameworks

While Gymnasium integration is provided out-of-the-box, RLBench's modular design allows for integration with other frameworks by:

1. Creating a wrapper class that translates between RLBench's TaskEnvironment API and the target framework's interface
2. Handling observation and action space conversions between systems
3. Managing environment lifecycle (creation, reset, stepping, and closing)

```mermaid
graph TD
    subgraph "Your Integration"
        WRAPPER["Custom Framework Wrapper"]
        CONVERTERS["Observation/Action Converters"]
    end
    
    subgraph "RLBench"
        TASK_ENV["TaskEnvironment"]
        OBS_CONFIG["ObservationConfig"]
        ACTION_MODE["ActionMode"]
    end
    
    subgraph "Target Framework"
        FRAMEWORK["Framework Environment Interface"]
        AGENTS["Learning Agents"]
    end
    
    WRAPPER --> TASK_ENV
    WRAPPER --> OBS_CONFIG
    WRAPPER --> ACTION_MODE
    WRAPPER --> CONVERTERS
    WRAPPER --> FRAMEWORK
    FRAMEWORK --> AGENTS
```

The key components for creating custom integrations include:

1. **Environment Creation**: Initializing the RLBench Environment and TaskEnvironment
2. **Observation Space Definition**: Mapping RLBench observations to the target framework's format
3. **Action Space Definition**: Converting actions from the target framework to RLBench-compatible format
4. **Step and Reset Logic**: Managing environment stepping and reset operations

Sources: [examples/rlbench_gym.py]()

## Testing Integrations

RLBench includes tests for verifying the correctness of its Gymnasium integration, which can serve as a template for testing custom integrations:

```python
# Key aspects to test in an integration:
# 1. Environment creation
# 2. Reset functionality (including seed reproduction)
# 3. Step functionality
# 4. Rendering
# 5. Action and observation space compatibility
```

Sources: [tests/unit/test_gym.py:9-24]()

---

# Page: Gymnasium Integration

# Gymnasium Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/rlbench_gym.py](examples/rlbench_gym.py)
- [tests/unit/test_gym.py](tests/unit/test_gym.py)

</details>



## Purpose and Scope

This document explains how to use RLBench with the Gymnasium reinforcement learning framework (previously known as OpenAI Gym). RLBench provides a fully compliant Gymnasium interface, allowing researchers to use RLBench tasks as standard Gymnasium environments. This integration facilitates the use of RLBench with existing reinforcement learning algorithms and libraries that support the Gymnasium API.

For information about integrating RLBench with other frameworks, see [Other Frameworks](#6.2).

## Integration Architecture

The Gymnasium integration in RLBench wraps the core RLBench environment to provide a standard Gymnasium-compatible interface. This allows RLBench tasks to be used directly with reinforcement learning algorithms built for Gymnasium.

```mermaid
flowchart TD
    subgraph "Gymnasium API"
        GymMake["gym.make()"]
        GymEnv["Gymnasium Environment"]
        GymStep["step()"]
        GymReset["reset()"]
        GymRender["render()"]
        GymClose["close()"]
    end

    subgraph "RLBench Implementation"
        RLBEnv["Environment"]
        TaskEnv["TaskEnvironment"]
        Task["Task (e.g., ReachTarget)"]
        ObsConfig["ObservationConfig"]
        ActionMode["ActionMode"]
    end

    GymMake --> |"creates"| GymEnv
    GymEnv --> |"wraps"| RLBEnv
    GymStep --> TaskEnv
    GymReset --> TaskEnv
    GymRender --> TaskEnv
    GymClose --> RLBEnv
    
    RLBEnv --> TaskEnv
    TaskEnv --> Task
    TaskEnv --> ObsConfig
    TaskEnv --> ActionMode
```

Sources: [tests/unit/test_gym.py:9-15](), [examples/rlbench_gym.py:5-21]()

## Environment IDs

RLBench tasks are registered as Gymnasium environments with a specific naming convention. The environment ID follows this pattern:

```
rlbench/[task_name]-[observation_mode]-v0
```

Where:
- `task_name`: The name of the RLBench task (e.g., "reach_target")
- `observation_mode`: The observation mode, either "state" or "vision"
- "v0": Version number of the environment

```mermaid
graph LR
    subgraph "Environment ID Structure"
        ID["rlbench/reach_target-vision-v0"]
        Prefix["rlbench/"] --> TaskName["reach_target"]
        TaskName --> Hyphen1["-"]
        Hyphen1 --> ObsMode["vision"]
        ObsMode --> Hyphen2["-"]
        Hyphen2 --> Version["v0"]
    end
```

Sources: [tests/unit/test_gym.py:9](), [examples/rlbench_gym.py:5]()

## Observation Modes

RLBench Gymnasium environments support two primary observation modes:

| Observation Mode | Description | Environment ID Example |
|------------------|-------------|------------------------|
| State-based      | Returns low-dimensional state observations including joint positions and task-specific state | `rlbench/reach_target-state-v0` |
| Vision-based     | Returns visual observations from cameras in addition to state information | `rlbench/reach_target-vision-v0` |

Sources: [tests/unit/test_gym.py:9](), [examples/rlbench_gym.py:5]()

## Using RLBench Gymnasium Environments

### Basic Usage

The following steps outline the typical workflow when using RLBench through the Gymnasium interface:

```mermaid
sequenceDiagram
    participant Client as "User Code"
    participant Gym as "Gymnasium"
    participant RLB as "RLBench Environment"
    
    Client->>Gym: gym.make('rlbench/task-mode-v0', render_mode="rgb_array")
    Gym->>RLB: Create and initialize environment
    Gym-->>Client: Return environment instance
    
    Client->>RLB: env.reset(seed=seed)
    RLB-->>Client: Return initial observation
    
    loop For each step
        Client->>RLB: env.step(action)
        RLB-->>Client: Return (observation, reward, terminated, truncated, info)
        opt Rendering
            Client->>RLB: env.render()
            RLB-->>Client: Return rendered frame
        end
    end
    
    Client->>RLB: env.close()
```

Sources: [examples/rlbench_gym.py:5-21](), [tests/unit/test_gym.py:10-24]()

### Initialization

To create a RLBench Gymnasium environment:

```python
import gymnasium as gym
import rlbench

# Create a state-based environment
env = gym.make('rlbench/reach_target-state-v0')

# Or create a vision-based environment with rendering
env = gym.make('rlbench/reach_target-vision-v0', render_mode="rgb_array")
```

Sources: [examples/rlbench_gym.py:5](), [tests/unit/test_gym.py:11]()

### Reset and Step

The environment follows the standard Gymnasium interface:

```python
# Reset the environment and get initial observation
observation, info = env.reset(seed=42)

# Take a step in the environment
action = env.action_space.sample()  # Random action
observation, reward, terminated, truncated, info = env.step(action)
```

Sources: [examples/rlbench_gym.py:13-14](), [tests/unit/test_gym.py:19-20]()

### Observation Space

Observations from RLBench Gymnasium environments are returned as dictionaries with the following potential keys:

| Key | Description | Mode |
|-----|-------------|------|
| `joint_positions` | Robot joint positions | Both |
| `task_low_dim_state` | Task-specific low-dimensional state | Both |
| `left_shoulder_rgb` | RGB image from left shoulder camera | Vision |
| `right_shoulder_rgb` | RGB image from right shoulder camera | Vision |
| `wrist_rgb` | RGB image from wrist camera | Vision |
| `front_rgb` | RGB image from front camera | Vision |
| `overhead_rgb` | RGB image from overhead camera | Vision |
| *Additional camera modalities* | Depth, point cloud, or segmentation masks if configured | Vision |

The exact observation space depends on the observation mode and configuration.

Sources: [tests/unit/test_gym.py:21-22]()

### Rendering

RLBench Gymnasium environments support rendering through the standard Gymnasium interface:

```python
# Render the current state
frame = env.render()  # Returns an RGB array when render_mode="rgb_array"
```

Note that rendering is only available if a render mode was specified when creating the environment.

Sources: [examples/rlbench_gym.py:15](), [tests/unit/test_gym.py:13-14]()

## Example: Basic Training Loop

Here's a complete example of using a RLBench Gymnasium environment in a basic training loop:

```python
import gymnasium as gym
import rlbench

# Create environment
env = gym.make('rlbench/reach_target-vision-v0', render_mode="rgb_array")

# Training parameters
training_steps = 120
episode_length = 40

# Training loop
for i in range(training_steps):
    if i % episode_length == 0:
        print('Reset Episode')
        obs, info = env.reset()
        
    # Take random action (replace with your policy)
    action = env.action_space.sample()
    obs, reward, terminated, truncated, info = env.step(action)
    
    # Optional: render the environment
    env.render()
    
    # Check if episode is done
    if terminated or truncated:
        obs, info = env.reset()

# Clean up
env.close()
```

Sources: [examples/rlbench_gym.py:5-21]()

## Advanced Usage

### Reproducibility with Seeding

RLBench Gymnasium environments support seeding for reproducible experiments:

```python
# Reset with a specific seed
observation, info = env.reset(seed=42)

# Running with the same seed should give the same initial state
observation2, info2 = env.reset(seed=42)
# observation and observation2 should be identical
```

Sources: [tests/unit/test_gym.py:18-22]()

### Performance Benchmarking

Gymnasium provides utilities for benchmarking environment performance:

```python
from gymnasium.utils.performance import benchmark_step

# Benchmark step performance
fps = benchmark_step(env, target_duration=10)
print(f"FPS: {fps:.2f}")
```

Sources: [examples/rlbench_gym.py:19-20]()

### Environment Validation

Gymnasium provides a utility to verify that an environment follows the Gymnasium API specification:

```python
from gymnasium.utils.env_checker import check_env

# Validate the environment
check_env(env, skip_render_check=True, skip_close_check=True)
```

Sources: [tests/unit/test_gym.py:12]()

## Common Issues and Troubleshooting

- **Observation Space Mismatch**: Ensure your learning algorithm can handle dictionary observation spaces.
- **Action Space Compatibility**: Check that your algorithm supports the action space of the specific task.
- **Performance Issues**: Vision-based environments are more computationally intensive than state-based ones. For faster training, consider using state-based environments.
- **Memory Usage**: When using vision-based environments, be mindful of memory usage, especially when collecting experience.

## Conclusion

The Gymnasium integration in RLBench provides a standardized interface for using RLBench tasks with reinforcement learning algorithms developed for the Gymnasium framework. This integration enables researchers to leverage existing RL libraries while utilizing RLBench's rich set of manipulation tasks and observation options.

---

# Page: Other Frameworks

# Other Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/rlbench_gym.py](examples/rlbench_gym.py)
- [tests/unit/test_gym.py](tests/unit/test_gym.py)

</details>



This document details the integration options between RLBench and other reinforcement learning and robotics frameworks beyond Gymnasium. For specific information about Gymnasium integration, see [Gymnasium Integration](#6.1).

## Integration Architecture

RLBench provides a flexible architecture that can be integrated with various reinforcement learning and robotics frameworks. The key integration points are the Environment and TaskEnvironment classes, which provide the necessary interfaces for observation collection, action execution, and task management.

```mermaid
flowchart TB
    subgraph "RLBench Core"
        ENV["Environment"]
        TASK_ENV["TaskEnvironment"]
        TASK["Task"]
        OBS["Observation"]
    end
    
    subgraph "Integration Interfaces"
        INT_LAYER["Framework Integration Layer"]
        WRAPPER["Environment Wrapper"]
    end
    
    subgraph "External Frameworks"
        RL_FW["RL Frameworks"]
        ROB_FW["Robotics Frameworks"]
        DL_FW["Deep Learning Frameworks"]
    end
    
    ENV --> TASK_ENV
    TASK_ENV --> TASK
    TASK_ENV --> OBS
    
    INT_LAYER --> ENV
    WRAPPER --> ENV
    
    RL_FW --> INT_LAYER
    ROB_FW --> INT_LAYER
    DL_FW --> WRAPPER
```

Sources: [README.md:155-196](). [README.md:302-331]()

## Integration with Reinforcement Learning Frameworks

RLBench can be integrated with various reinforcement learning frameworks through adapter patterns. Unlike the built-in Gymnasium support, other framework integrations require custom wrappers.

### Integration Pattern

The general pattern for integrating RLBench with other RL frameworks involves:

1. Creating a wrapper class that adapts RLBench's Environment to the target framework's environment interface
2. Converting observations from RLBench format to the framework's expected format (e.g., tensors)
3. Converting actions from the framework's format to RLBench's expected format

```mermaid
sequenceDiagram
    participant "RL Algorithm" as RL
    participant "Framework Wrapper" as FW
    participant "RLBench Environment" as ENV
    
    RL->>FW: "initialize()"
    FW->>ENV: "launch()"
    FW->>ENV: "get_task(task_name)"
    
    RL->>FW: "reset()"
    FW->>ENV: "reset()"
    ENV-->>FW: "observations"
    FW-->>RL: "converted observations"
    
    loop Training
        RL->>FW: "step(action)"
        FW->>ENV: "step(converted_action)"
        ENV-->>FW: "observations, reward, terminate"
        FW-->>RL: "converted observations, reward, terminate"
    end
    
    RL->>FW: "close()"
    FW->>ENV: "shutdown()"
```

Sources: [README.md:155-196](). [README.md:302-331]()

## Deep Learning Framework Integration

### PyTorch Integration

RLBench observations can be easily converted to PyTorch tensors for integration with PyTorch-based RL algorithms:

```python
# Example PyTorch wrapper (conceptual)
import torch
import numpy as np
from rlbench.environment import Environment
from rlbench.action_modes.action_mode import MoveArmThenGripper
from rlbench.action_modes.arm_action_modes import JointVelocity
from rlbench.action_modes.gripper_action_modes import Discrete

class PyTorchRLBenchWrapper:
    def __init__(self, task_class, device='cuda'):
        self.device = device
        self.action_mode = MoveArmThenGripper(
            arm_action_mode=JointVelocity(),
            gripper_action_mode=Discrete()
        )
        self.env = Environment(action_mode=self.action_mode)
        self.env.launch()
        self.task = self.env.get_task(task_class)
        
    def reset(self):
        descriptions, obs = self.task.reset()
        return self._convert_obs_to_torch(obs)
        
    def step(self, action):
        # Convert PyTorch tensor to numpy
        np_action = action.cpu().numpy()
        obs, reward, terminate = self.task.step(np_action)
        torch_obs = self._convert_obs_to_torch(obs)
        return torch_obs, torch.tensor([reward], device=self.device), torch.tensor([terminate], device=self.device)
        
    def _convert_obs_to_torch(self, obs):
        # Convert observation to PyTorch tensors
        torch_obs = {}
        if hasattr(obs, 'left_shoulder_rgb'):
            torch_obs['left_shoulder_rgb'] = torch.tensor(obs.left_shoulder_rgb, device=self.device).float() / 255.0
        if hasattr(obs, 'joint_positions'):
            torch_obs['joint_positions'] = torch.tensor(obs.joint_positions, device=self.device).float()
        # Add other observation components as needed
        return torch_obs
    
    def close(self):
        self.env.shutdown()
```

### TensorFlow Integration

Similarly, RLBench can be integrated with TensorFlow using a wrapper pattern:

```python
# Example TensorFlow wrapper (conceptual)
import tensorflow as tf
import numpy as np
from rlbench.environment import Environment
from rlbench.action_modes.action_mode import MoveArmThenGripper
from rlbench.action_modes.arm_action_modes import JointVelocity
from rlbench.action_modes.gripper_action_modes import Discrete

class TensorFlowRLBenchWrapper:
    def __init__(self, task_class):
        self.action_mode = MoveArmThenGripper(
            arm_action_mode=JointVelocity(),
            gripper_action_mode=Discrete()
        )
        self.env = Environment(action_mode=self.action_mode)
        self.env.launch()
        self.task = self.env.get_task(task_class)
        
    def reset(self):
        descriptions, obs = self.task.reset()
        return self._convert_obs_to_tf(obs)
        
    def step(self, action):
        # Convert TensorFlow tensor to numpy
        np_action = action.numpy()
        obs, reward, terminate = self.task.step(np_action)
        tf_obs = self._convert_obs_to_tf(obs)
        return tf_obs, tf.constant([reward]), tf.constant([terminate])
        
    def _convert_obs_to_tf(self, obs):
        # Convert observation to TensorFlow tensors
        tf_obs = {}
        if hasattr(obs, 'left_shoulder_rgb'):
            tf_obs['left_shoulder_rgb'] = tf.convert_to_tensor(obs.left_shoulder_rgb, dtype=tf.float32) / 255.0
        if hasattr(obs, 'joint_positions'):
            tf_obs['joint_positions'] = tf.convert_to_tensor(obs.joint_positions, dtype=tf.float32)
        # Add other observation components as needed
        return tf_obs
    
    def close(self):
        self.env.shutdown()
```

Sources: [README.md:155-196](). [README.md:197-266]()

## Robotics Framework Integration

### ROS Integration

RLBench can be integrated with the Robot Operating System (ROS) to enable real-robot deployment and distributed robotics applications.

```mermaid
flowchart LR
    subgraph "ROS Ecosystem"
        ROSCORE["ROS Core"]
        ROSTOPICS["ROS Topics"]
        ROSSERVICES["ROS Services"]
        ROSACTION["ROS Action Server"]
    end
    
    subgraph "RLBench-ROS Bridge"
        BRIDGE["RLBench-ROS Bridge"]
        SUB["ROS Subscribers"]
        PUB["ROS Publishers"]
        SERVICE["Service Handlers"]
    end
    
    subgraph "RLBench"
        ENV["Environment"]
        TASK["Task"]
        OBS["Observation"]
        ACTION["Action"]
    end
    
    ROSCORE --- ROSTOPICS
    ROSCORE --- ROSSERVICES
    ROSCORE --- ROSACTION
    
    SUB --> ROSTOPICS
    PUB --> ROSTOPICS
    SERVICE --> ROSSERVICES
    
    BRIDGE --> SUB
    BRIDGE --> PUB
    BRIDGE --> SERVICE
    
    BRIDGE --> ENV
    ENV --> TASK
    TASK --> OBS
    ACTION --> TASK
    BRIDGE --> ACTION
```

The ROS integration would typically involve:

1. Creating ROS topics for robot state (joint positions, images)
2. Creating ROS services or action servers for task control (reset, step)
3. A bridge node that connects RLBench and ROS

This would allow:
- Using ROS tools for visualization and debugging
- Integrating with real robot hardware through ROS drivers
- Leveraging ROS ecosystem (navigation, perception, etc.)

### Simulation Framework Integration

RLBench can also be integrated with other simulation frameworks:

| Framework | Integration Approach | Benefits |
|-----------|----------------------|----------|
| MuJoCo | Create a custom MuJoCo environment that mirrors the RLBench task | Advanced physics simulation, faster runtime |
| PyBullet | Create a PyBullet environment with RLBench task definitions | Open-source physics, multi-body dynamics |
| NVIDIA Isaac | Create an extension that connects RLBench tasks to Isaac Sim | Photo-realistic rendering, GPU acceleration |

Sources: [README.md:334-363]()

## Custom Integration Considerations

When integrating RLBench with external frameworks, consider the following aspects:

1. **Observation Conversion**: Convert RLBench observations to appropriate data formats for the target framework.

2. **Action Space Mapping**: Map the action space of the target framework to RLBench's action modes.

3. **Task Variation Handling**: Properly handle task variations when integrating with frameworks that expect fixed environments.

4. **Performance Optimization**: Consider performance implications of data conversion between frameworks.

5. **Multi-Task Learning**: For frameworks that support multi-task learning, develop interfaces for task switching and common feature representation.

```mermaid
flowchart TD
    subgraph "Integration Design Considerations"
        OBS["Observation Format Conversion"]
        ACT["Action Space Mapping"]
        VARIATION["Task Variation Handling"]
        PERF["Performance Optimization"]
        MULTITASK["Multi-Task Learning Support"]
    end
    
    subgraph "RLBench Compatibility"
        ENV["Environment"]
        TASK["Task"]
        DEMO["Demonstrations"]
        RANDOMIZE["Domain Randomization"]
    end
    
    subgraph "Framework Requirements"
        INTERFACE["Framework Interface"]
        TRAIN["Training Loop"]
        MODEL["Model Architecture"]
        DIST["Distribution/Parallelization"]
    end
    
    OBS --> ENV
    OBS --> INTERFACE
    
    ACT --> ENV
    ACT --> INTERFACE
    
    VARIATION --> TASK
    VARIATION --> TRAIN
    
    PERF --> ENV
    PERF --> DIST
    
    MULTITASK --> TASK
    MULTITASK --> MODEL
    
    DEMO --> TRAIN
    RANDOMIZE --> TRAIN
```

Sources: [README.md:146-303]()

## Implementation Best Practices

When integrating RLBench with other frameworks, follow these best practices:

1. **Lazy initialization**: Only launch the RLBench environment when needed to avoid resource overhead.

2. **Resource management**: Properly handle shutdown of CoppeliaSim/PyRep resources.

3. **Observation caching**: Cache observations when appropriate to avoid redundant rendering.

4. **Batch processing**: When possible, batch process observations for frameworks that support it.

5. **Error handling**: Implement proper error handling for simulation crashes or unexpected behavior.

6. **Compatibility testing**: Test the integration across different versions of both RLBench and the target framework.

Sources: [README.md:387-404](). [tests/unit/test_gym.py:1-24]()

---

# Page: Tools

# Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/rlbench_gym_vector.py](examples/rlbench_gym_vector.py)
- [examples/swap_arm.py](examples/swap_arm.py)
- [rlbench/__init__.py](rlbench/__init__.py)
- [rlbench/assets/__init__.py](rlbench/assets/__init__.py)
- [rlbench/dataset_generator.py](rlbench/dataset_generator.py)
- [rlbench/gym.py](rlbench/gym.py)
- [rlbench/robot_ttms/jaco.ttm](rlbench/robot_ttms/jaco.ttm)
- [rlbench/robot_ttms/mico.ttm](rlbench/robot_ttms/mico.ttm)
- [rlbench/robot_ttms/panda.ttm](rlbench/robot_ttms/panda.ttm)
- [rlbench/robot_ttms/sawyer.ttm](rlbench/robot_ttms/sawyer.ttm)
- [rlbench/task_ttms/insert_onto_square_peg.ttm](rlbench/task_ttms/insert_onto_square_peg.ttm)
- [rlbench/task_ttms/take_lid_off_saucepan.ttm](rlbench/task_ttms/take_lid_off_saucepan.ttm)
- [rlbench/tasks/insert_onto_square_peg.py](rlbench/tasks/insert_onto_square_peg.py)
- [rlbench/tasks/reach_target.py](rlbench/tasks/reach_target.py)
- [rlbench/tasks/take_lid_off_saucepan.py](rlbench/tasks/take_lid_off_saucepan.py)
- [tools/cinematic_recorder.py](tools/cinematic_recorder.py)
- [tools/task_builder.py](tools/task_builder.py)

</details>



This page provides documentation on the utility tools included with RLBench to assist with dataset creation, task development, visualization, and robot arm configuration. These tools complement the core RLBench functionality by enabling researchers and developers to create custom tasks, generate training datasets, record visualizations, and modify robot configurations.

## Overview of RLBench Tools

RLBench includes several utility tools that work with the core environment:

```mermaid
graph TD
    subgraph "RLBench Core System"
        ENV["rlbench.Environment"]
        TASKENV["TaskEnvironment"]
        TASK["Task Classes"]
        OBSCONFIG["ObservationConfig"]
        ACTION["ActionMode"]
    end

    subgraph "Tools"
        DG["dataset_generator.py"]
        TB["task_builder.py"]
        CR["cinematic_recorder.py"]
        SA["swap_arm.py"]
    end

    DG -->|uses| ENV
    DG -->|collects| DEMOS["Demonstrations"]
    DG -->|configures| OBSCONFIG

    TB -->|creates/edits| TASK
    TB -->|saves| TTM[".ttm model files"]
    TB -->|creates| PYFILE["Task Python Files"]

    CR -->|records| ENV
    CR -->|configures| CAM["VisionSensor"]
    CR -->|visualizes| TASK

    SA -->|configures| ENV
    SA -->|selects| ROBOT["Robot (Panda/Sawyer/etc)"]

    ENV --> TASKENV
    TASKENV --> TASK
    ENV --> ACTION
```

Sources: [rlbench/dataset_generator.py](). [tools/task_builder.py](). [tools/cinematic_recorder.py](). [examples/swap_arm.py]()

## Dataset Generator

The Dataset Generator is a utility for creating training datasets from RLBench tasks. It collects demonstrations of tasks in various variations and saves them in a structured format that can be used for training machine learning models.

### Architecture and Data Flow

```mermaid
graph TD
    MAIN["main() function"]
    PARSE["parse_args() function"]
    RUN["run() function"]
    SAVE["save_demo() function"]
    ENV["Environment class"]
    TASK["Task class"]

    MAIN --> PARSE
    PARSE --> MAIN
    MAIN --> RUN
    RUN --> ENV
    ENV --> TASK
    TASK --> DEMOS["get_demos()"]
    DEMOS --> SAVE
    
    subgraph "Output Structure"
        ROOT["save_path/"]
        TASK_DIR["task_name/"]
        VAR_DIR["variations_x/"]
        EP_DIR["episodes_y/"]
        DATA["RGB, Depth, Masks, Low-dim pickle"]
    end
    
    ROOT --- TASK_DIR
    TASK_DIR --- VAR_DIR
    VAR_DIR --- EP_DIR
    EP_DIR --- DATA
    
    SAVE --> ROOT
```

Sources: [rlbench/dataset_generator.py]()

### Configuration Options

The Dataset Generator provides several configuration options to control the data collection process:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--save_path` | Directory to save the dataset | `/tmp/rlbench_data/` |
| `--tasks` | List of tasks to collect (empty means all tasks) | `[]` |
| `--image_size` | Image resolution for cameras | `[128, 128]` |
| `--renderer` | Renderer to use (`opengl` or `opengl3`) | `opengl3` |
| `--processes` | Number of parallel processes | `1` |
| `--episodes_per_task` | Number of episodes to collect per task | `10` |
| `--variations` | Number of variations to collect per task (-1 for all) | `-1` |
| `--arm_max_velocity` | Maximum arm velocity for motion planning | `1.0` |
| `--arm_max_acceleration` | Maximum arm acceleration for planning | `4.0` |

Sources: [rlbench/dataset_generator.py:283-294]()

### Usage

The Dataset Generator can be run as a script to collect demonstrations:

```bash
python -m rlbench.dataset_generator --tasks reach_target stack_blocks --episodes_per_task 20 --save_path /path/to/dataset
```

The tool will:
1. Initialize the environment with specified settings
2. For each task, collect the specified number of episodes for each variation
3. Save demonstration data to disk in a structured format

Sources: [rlbench/dataset_generator.py:297-336]()

### Data Storage Format

For each demonstration, the following data is saved:

- RGB images from all cameras (left_shoulder, right_shoulder, wrist, overhead, front)
- Depth maps from all cameras
- Segmentation masks from all cameras
- Low-dimensional state data (joint positions, gripper state, etc.)

The data is organized hierarchically:
```
save_path/
  └── task_name/
      └── variations_x/
          ├── variation_descriptions.pkl
          └── episodes/
              └── episode_y/
                  ├── left_shoulder_rgb/
                  ├── left_shoulder_depth/
                  ├── wrist_rgb/
                  ...
                  └── low_dim_obs.pkl
```

Sources: [rlbench/dataset_generator.py:26-145]()

## Task Builder

The Task Builder is an interactive tool for creating and editing RLBench tasks. It provides a UI for developing new tasks and testing them within the simulation environment.

### Components and Workflow

```mermaid
graph TD
    MAIN["main() in task_builder.py"]
    PYREP["PyRep"]
    LOADED["LoadedTask class"]
    ROBOT["Robot class"]
    SCENE["Scene class"]
    
    MAIN --> PYREP
    MAIN --> ROBOT
    MAIN --> SCENE
    MAIN --> LOADED
    
    subgraph "LoadedTask Methods"
        NEW["new_task()"]
        RELOAD["reload_python()"]
        SAVE["save_task()"]
        DEMO["new_demo()"]
        VALIDATE["run_task_validator()"]
        EPISODE["new_episode()"]
        VARIATION["new_variation()"]
    end
    
    LOADED --> NEW
    LOADED --> RELOAD
    LOADED --> SAVE
    LOADED --> DEMO
    LOADED --> VALIDATE
    LOADED --> EPISODE
    LOADED --> VARIATION
    
    NEW --> TTM[".ttm file in task_ttms/"]
    NEW --> PY[".py file in tasks/"]
```

Sources: [tools/task_builder.py]()

### Key Features

The Task Builder provides the following key functionality:

1. **Create new tasks**: Generate task files from templates
2. **Edit existing tasks**: Modify task behavior and appearance
3. **Test variations**: Try different variations of a task
4. **Generate demonstrations**: Test if the task can be completed
5. **Validate tasks**: Ensure the task meets certain requirements
6. **Save task models**: Create the `.ttm` files needed for tasks

Sources: [tools/task_builder.py:52-266]()

### Interactive Interface

The Task Builder provides a command-line interface with the following options:

| Command | Description |
|---------|-------------|
| `q` | Quit the task builder |
| `+` | Start/stop the simulator |
| `v` | Try a different task variation |
| `e` | Try a new episode of the same variation |
| `d` | Run a demonstration |
| `p` | Run the simulator for 100 steps |
| `!` | Run the task validator |
| `n` | Create a new task |
| `s` | Save the task's `.ttm` file |
| `r` | Rename the task |
| `u` | Duplicate/copy the task |

Sources: [tools/task_builder.py:269-357]()

### Usage

To launch the Task Builder:

```bash
python tools/task_builder.py
```

The Task Builder will present an interactive interface for creating and editing tasks. It allows you to:

1. Select an existing task to edit or create a new one
2. Modify the task's 3D model and behaviors
3. Test different variations and episodes
4. Generate demonstrations to verify task completion
5. Save the task model for use in RLBench

Sources: [tools/task_builder.py:269-358]()

## Cinematic Recorder

The Cinematic Recorder tool allows you to create high-quality videos of task demonstrations. This is useful for documentation, presentations, or visualization purposes.

### Architecture and Workflow

```mermaid
graph TD
    MAIN["main() in cinematic_recorder.py"]
    CONFIG["ObservationConfig"]
    ENV["Environment class"]
    CAMERA["VisionSensor"]
    MOTION["CircleCameraMotion class"]
    RECORDER["TaskRecorder class"]
    
    MAIN --> CONFIG
    MAIN --> ENV
    MAIN --> CAMERA
    MAIN --> MOTION
    MAIN --> RECORDER
    
    ENV --> TASK["Task class"]
    RECORDER --> TASK
    
    subgraph "TaskRecorder Methods"
        SNAP["take_snap()"]
        RECORD["record_task()"]
        SAVE_VIDEO["save()"]
    end
    
    RECORDER --> SNAP
    RECORDER --> RECORD
    RECORDER --> SAVE_VIDEO
    
    RECORD --> DEMOS["task.get_demos()"]
    SAVE_VIDEO --> VIDEO[".avi/.mp4 output"]
```

Sources: [tools/cinematic_recorder.py]()

### Configuration Options

The Cinematic Recorder provides several command-line options:

| Flag | Description | Default |
|------|-------------|---------|
| `--save_dir` | Directory to save videos | `/tmp/rlbench_videos/` |
| `--tasks` | List of tasks to record (empty means all) | `[]` |
| `--individual` | Whether to save each task as a separate video | `True` |
| `--domain_randomization` | Apply domain randomization to the scene | `False` |
| `--textures_path` | Path to textures for domain randomization | `''` |
| `--headless` | Run without visualization | `True` |
| `--camera_resolution` | Resolution of the camera | `[1280, 720]` |

Sources: [tools/cinematic_recorder.py:21-37]()

### Camera Motion

The recorder uses a `CircleCameraMotion` class to create smooth, circular motion around the task scene during recording:

```python
class CircleCameraMotion(CameraMotion):
    def __init__(self, cam: VisionSensor, origin: Dummy, speed: float):
        super().__init__(cam)
        self.origin = origin
        self.speed = speed  # in radians

    def step(self):
        self.origin.rotate([0, 0, self.speed])
```

Sources: [tools/cinematic_recorder.py:54-64]()

### Usage

To record videos of task demonstrations:

```bash
python tools/cinematic_recorder.py --tasks reach_target stack_blocks --save_dir /path/to/videos --camera_resolution 1920 1080
```

The tool will:
1. Set up the environment with the specified configuration
2. Create a camera with the specified resolution
3. For each task, record a demonstration
4. Save the videos to the specified directory

Sources: [tools/cinematic_recorder.py:109-156]()

## Swap Arm

The Swap Arm utility demonstrates how to configure RLBench to use different robot arms. By default, RLBench uses the Panda robotic arm, but it can be configured to use other arms like Sawyer, Jaco, or Mico.

### Configuration

```mermaid
graph TD
    AGENT["Agent class"]
    CONFIG["ObservationConfig"]
    ACTION["MoveArmThenGripper"]
    ENV["Environment with robot_setup"]
    TASK["Task e.g. ReachTarget"]
    
    CONFIG --> ENV
    ACTION --> ENV
    ENV --> TASK
    AGENT --> TASK
    
    subgraph "Robot Options"
        PANDA["Panda - default"]
        SAWYER["Sawyer - swap_arm.py"]
        JACO["Jaco - in robot_ttms/"]
        MICO["Mico - in robot_ttms/"]
    end
    
    ENV --> ROBOT["robot_setup parameter"]
    ROBOT --> PANDA
    ROBOT --> SAWYER
    ROBOT --> JACO
    ROBOT --> MICO
```

Sources: [examples/swap_arm.py](). [rlbench/robot_ttms/jaco.ttm](). [rlbench/robot_ttms/mico.ttm](). [rlbench/robot_ttms/sawyer.ttm]()

### Available Robots

RLBench includes several robot arm models that can be used:

| Robot | File | Notes |
|-------|------|-------|
| Panda | (default) | Default robot arm |
| Sawyer | `rlbench/robot_ttms/sawyer.ttm` | Used in the swap_arm example |
| Jaco | `rlbench/robot_ttms/jaco.ttm` | Alternative robot arm |
| Mico | `rlbench/robot_ttms/mico.ttm` | Alternative robot arm |

Sources: [rlbench/robot_ttms/jaco.ttm](). [rlbench/robot_ttms/mico.ttm](). [rlbench/robot_ttms/sawyer.ttm]()

### Usage

To use a different robot arm, specify the `robot_setup` parameter when creating the Environment:

```python
from rlbench.environment import Environment
from rlbench.action_modes.action_mode import MoveArmThenGripper
from rlbench.action_modes.arm_action_modes import JointVelocity
from rlbench.action_modes.gripper_action_modes import Discrete
from rlbench.observation_config import ObservationConfig

# Set up observation configuration
obs_config = ObservationConfig()
obs_config.set_all(True)

# Create action mode
action_mode = MoveArmThenGripper(
    arm_action_mode=JointVelocity(), gripper_action_mode=Discrete())

# Create environment with Sawyer robot
env = Environment(
    action_mode, obs_config=obs_config, headless=False,
    robot_setup='sawyer')  # Change robot arm here
env.launch()
```

Note that different robots have different joint configurations, so the action space will change accordingly.

Sources: [examples/swap_arm.py:26-31]()

## Tool Integration with Gymnasium

RLBench tools can be used alongside the Gymnasium integration for reinforcement learning. For more details on using RLBench with Gymnasium, see [Integration](#6).

```mermaid
graph TD
    subgraph "RLBench Tools"
        DG["Dataset Generator"]
        TB["Task Builder"]
        CR["Cinematic Recorder"]
        SA["Swap Arm"]
    end
    
    subgraph "Gymnasium Integration"
        GYM["RLBenchEnv (Gym wrapper)"]
        VECTOR["VectorEnv wrapper"]
    end
    
    subgraph "ML Training"
        DATASET["Generated Datasets"]
        TRAIN["Training Scripts"]
        MODEL["Trained Models"]
    end
    
    DG --> DATASET
    TB --> TASKS["Custom Tasks"]
    TASKS --> GYM
    SA --> GYM
    DATASET --> TRAIN
    GYM --> TRAIN
    VECTOR --> TRAIN
    TRAIN --> MODEL
    MODEL --> CR
```

Sources: [rlbench/gym.py](). [examples/rlbench_gym_vector.py]()

---

# Page: Dataset Generator

# Dataset Generator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/rlbench_gym_vector.py](examples/rlbench_gym_vector.py)
- [rlbench/__init__.py](rlbench/__init__.py)
- [rlbench/assets/__init__.py](rlbench/assets/__init__.py)
- [rlbench/dataset_generator.py](rlbench/dataset_generator.py)
- [rlbench/gym.py](rlbench/gym.py)

</details>



The Dataset Generator is a utility tool within RLBench designed to collect and store robot task demonstrations. It allows users to systematically generate datasets from task demonstrations for training machine learning models, particularly for reinforcement learning, imitation learning, or computer vision applications.

## Purpose and Overview

The Dataset Generator automates the process of:
1. Loading RLBench tasks
2. Collecting multiple demonstrations across task variations
3. Saving observations (camera images, sensor data) in a structured format
4. Supporting parallel data collection to increase efficiency

The tool is implemented as a command-line utility that can be easily configured to collect data from specific tasks with various parameters.

Sources: [rlbench/dataset_generator.py:1-20]()

## Architecture

The Dataset Generator follows a multiprocessing architecture to efficiently collect demonstrations from multiple tasks and variations simultaneously.

```mermaid
graph TD
    User["User"] -->|"runs"| DG["dataset_generator.py"]
    DG -->|"parses"| Args["parse_args()"]
    DG -->|"spawns"| Procs["Multiple Processes"]
    Procs -->|"initialize"| Env["Environment objects"]
    Env -->|"load"| Tasks["Task instances"]
    Tasks -->|"generate"| Demos["get_demos()"]
    Demos -->|"saved by"| SaveDemo["save_demo()"]
    SaveDemo -->|"writes to"| Dir["Directory Structure"]
    
    Dir -->|"contains"| ImgData["Camera Images"]
    Dir -->|"contains"| LowDim["LOW_DIM_PICKLE"]
```

The main components include:

1. **Main Coordinator (`main` function)**: Initializes the collection process, sets up multiprocessing, and coordinates worker processes
2. **Worker Processes (`run` function)**: Each process collects demonstrations for specific task variations
3. **Data Saver (`save_demo` function)**: Handles the storage of collected demonstrations in the file system
4. **ObservationConfig**: Configures which camera views and sensor data to collect

Sources: [rlbench/dataset_generator.py:147-282](), [rlbench/dataset_generator.py:26-144](), [rlbench/dataset_generator.py:297-336]()

## Command-Line Interface

The Dataset Generator is primarily used through its command-line interface, which provides various options for customizing the data collection process.

```bash
python -m rlbench.dataset_generator [options]
```

### Command-Line Arguments

| Argument | Description | Default |
|----------|-------------|---------|
| `--save_path` | Directory where demonstrations will be saved | `/tmp/rlbench_data/` |
| `--tasks` | Space-separated list of tasks to collect (if empty, all tasks are collected) | `[]` |
| `--image_size` | Width and height of saved images in pixels | `[128, 128]` |
| `--renderer` | Rendering engine to use (`opengl` or `opengl3`) | `opengl3` |
| `--processes` | Number of parallel data collection processes | `1` |
| `--episodes_per_task` | Number of episodes to collect per task variation | `10` |
| `--variations` | Number of variations to collect per task (-1 for all available variations) | `-1` |
| `--arm_max_velocity` | Maximum velocity for robot arm movements | `1.0` |
| `--arm_max_acceleration` | Maximum acceleration for robot arm movements | `4.0` |

Sources: [rlbench/dataset_generator.py:283-294]()

## Data Collection Process

```mermaid
sequenceDiagram
    participant User as "User"
    participant Main as "main()"
    participant Worker as "run() Worker Process"
    participant Env as "Environment"
    participant Task as "Task"
    participant Saver as "save_demo()"
    
    User->>Main: Execute with arguments
    Main->>Main: Parse task files
    Main->>Main: Set up multiprocessing
    Main->>Worker: Start multiple workers
    
    loop For each assigned task/variation
        Worker->>Worker: Configure observation
        Worker->>Env: Create environment
        Worker->>Env: Get task
        Worker->>Task: Set variation
        Worker->>Task: get_demos(live_demos=True)
        Task-->>Worker: Return demonstrations
        Worker->>Saver: Save demonstration
        Saver-->>Worker: Confirm save complete
    end
    
    Worker-->>Main: Report completion
    Main-->>User: Display results
```

The collection process involves:

1. The main process parses command-line arguments and creates worker processes
2. Each worker process is assigned task variations to collect
3. Workers initialize environments, load tasks, and collect demonstrations
4. Demonstrations are saved to disk in a structured format
5. Workers report any issues back to the main process

Sources: [rlbench/dataset_generator.py:147-282]()

## Dataset Structure

The Dataset Generator creates a standardized directory structure for storing demonstrations:

```mermaid
graph TD
    Root["Root Directory (--save_path)"]
    Task["Task Directory (task_name)"]
    Var["Variation Directory (variation_X)"]
    Desc["variation_descriptions.pkl"]
    Episodes["episodes"]
    Episode["episode_Y"]
    Cameras["Camera Directories"]
    LowDim["low_dim_obs.pkl"]
    
    Root --> Task
    Task --> Var
    Var --> Desc
    Var --> Episodes
    Episodes --> Episode
    Episode --> Cameras
    Episode --> LowDim
    
    Cameras --> LShoulder["left_shoulder"]
    Cameras --> RShoulder["right_shoulder"] 
    Cameras --> Overhead["overhead"]
    Cameras --> Wrist["wrist"]
    Cameras --> Front["front"]
    
    LShoulder --> LSRGB["rgb"]
    LShoulder --> LSDepth["depth"]
    LShoulder --> LSMask["mask"]
```

Within each camera directory, images are stored as sequentially numbered PNG files (e.g., `0.png`, `1.png`, etc.).

The `low_dim_obs.pkl` file contains a pickled list of `Observation` objects with their image fields set to `None` (since the images are stored separately as files).

Sources: [rlbench/dataset_generator.py:26-144]()

## Integration with RLBench Components

The Dataset Generator integrates with several core RLBench components:

```mermaid
graph TD
    DG["dataset_generator.py"]
    Env["Environment class"]
    ObsConf["ObservationConfig"]
    ActMode["MoveArmThenGripper"]
    Tasks["Task classes"]
    JV["JointVelocity"]
    Disc["Discrete"]
    
    DG -->|"creates"| Env
    DG -->|"configures"| ObsConf
    DG -->|"uses"| ActMode
    Env -->|"loads"| Tasks
    ActMode -->|"arm_action_mode"| JV
    ActMode -->|"gripper_action_mode"| Disc
    
    ObsConf -->|"configures"| LShoulderCam["left_shoulder_camera"]
    ObsConf -->|"configures"| RShoulderCam["right_shoulder_camera"]
    ObsConf -->|"configures"| OverheadCam["overhead_camera"]
    ObsConf -->|"configures"| WristCam["wrist_camera"]
    ObsConf -->|"configures"| FrontCam["front_camera"]
```

Key integration points:

1. Uses the `Environment` class to create and control simulation environments
2. Configures an `ObservationConfig` object to specify which camera views and data to collect
3. Uses `MoveArmThenGripper` action mode with `JointVelocity` arm control and `Discrete` gripper control
4. Loads and executes specific `Task` classes to generate demonstrations
5. Accesses task variations and collects demonstrations through the task interface

Sources: [rlbench/dataset_generator.py:155-200]()

## Usage Examples

### Collecting Data from All Available Tasks

To collect data from all tasks with default settings:

```bash
python -m rlbench.dataset_generator --save_path /path/to/dataset
```

### Collecting Data from Specific Tasks

To collect data only from the `reach_target` and `stack_blocks` tasks:

```bash
python -m rlbench.dataset_generator --save_path /path/to/dataset --tasks reach_target stack_blocks
```

### Collecting Data with Multiple Processes

To speed up data collection using 4 parallel processes:

```bash
python -m rlbench.dataset_generator --save_path /path/to/dataset --processes 4
```

### Collecting Higher Resolution Images

To save higher resolution (256×256) camera images:

```bash
python -m rlbench.dataset_generator --save_path /path/to/dataset --image_size 256 256
```

### Collecting Specific Number of Task Variations

To collect only the first 5 variations of each task:

```bash
python -m rlbench.dataset_generator --save_path /path/to/dataset --variations 5
```

Sources: [rlbench/dataset_generator.py:297-336]()

## Error Handling

The Dataset Generator includes basic error handling for common failure cases:

1. It attempts to collect demonstrations up to 10 times before giving up on a particular task/variation
2. It reports detailed error messages for failed collections
3. It continues collection for other tasks/variations even if some fail
4. The main process aggregates and reports all errors at the end of collection

Sources: [rlbench/dataset_generator.py:251-277]()

---

# Page: Task Builder

# Task Builder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlbench/task_ttms/take_lid_off_saucepan.ttm](rlbench/task_ttms/take_lid_off_saucepan.ttm)
- [rlbench/tasks/reach_target.py](rlbench/tasks/reach_target.py)
- [rlbench/tasks/take_lid_off_saucepan.py](rlbench/tasks/take_lid_off_saucepan.py)
- [tools/task_builder.py](tools/task_builder.py)

</details>



The Task Builder is a tool for creating, editing, and testing robotic manipulation tasks in RLBench. It provides an interactive environment for task development with real-time testing and validation capabilities. This page covers how to use the Task Builder, its architecture, and the workflow for developing custom tasks.

For information about generating datasets from tasks, see [Dataset Generator](#7.1).

## Architecture

The Task Builder integrates with PyRep and CoppeliaSim to provide a visual development environment for robotic tasks.

```mermaid
graph TD
    TB["Task Builder"] --> PR["PyRep"]
    TB --> RT["Robot"]
    TB --> SC["Scene"]
    TB --> LT["LoadedTask"]
    
    PR --> CS["CoppeliaSim"]
    RT --> ARM["Robot Arm (Panda)"]
    RT --> GRIP["Robot Gripper"]
    
    LT --> NT["New Task"]
    LT --> ET["Edit Task"]
    LT --> TT["Test Task"]
    LT --> ST["Save Task"]
    
    NT --> TF["Task Python File"]
    ST --> TTM[".ttm File"]
    TT --> TV["Task Validator"]
```

Sources: [tools/task_builder.py:269-290]()

## Core Components

The Task Builder is built around the `LoadedTask` class which manages the interactions between tasks, the simulator, and user commands.

```mermaid
classDiagram
    class LoadedTask {
        -pr: PyRep
        -scene: Scene
        -robot: Robot
        -task: Task
        -task_class
        -task_file
        -_variation_index: int
        +new_task()
        +reload_python()
        +new_variation()
        +new_episode()
        +new_demo()
        +save_task()
        +run_task_validator()
        +rename()
        +duplicate_task()
    }
    
    class PyRep {
        +launch()
        +start()
        +stop()
        +step()
    }
    
    class Scene {
        +load(task)
        +unload()
        +init_episode(index)
        +get_demo()
        +reset()
    }
    
    class Task {
        +init_task()
        +init_episode(index)
        +variation_count()
        +success()
    }
    
    LoadedTask --> PyRep: uses
    LoadedTask --> Scene: uses
    LoadedTask --> Task: manages
```

Sources: [tools/task_builder.py:52-267]()

## Using the Task Builder

### Starting the Task Builder

To start the Task Builder, run:

```bash
python tools/task_builder.py
```

This initializes:
- PyRep and CoppeliaSim
- A Panda robot arm and gripper
- A scene with configured cameras
- A user interface for task development

Sources: [tools/task_builder.py:269-297]()

### Interactive Interface

The Task Builder provides a command-line interface with the following options:

| When Simulator is Stopped | Function |
|---------------------------|----------|
| `+` | Run the simulator |
| `n` | Create a new task |
| `s` | Save the task (.ttm file) |
| `!` | Run task validator |
| `r` | Rename the task |
| `u` | Duplicate/copy the task |

| When Simulator is Running | Function |
|---------------------------|----------|
| `+` | Stop the simulator |
| `v` | Test task variation |
| `e` | Test episode of same variation |
| `d` | Create a demo |
| `p` | Run sim for 100 steps |

Sources: [tools/task_builder.py:300-354]()

### Creating a New Task

To create a new task:

1. Enter `n` when prompted (with simulator stopped)
2. Enter the name of the task (e.g., `stack_blocks`)
3. If the task doesn't exist, the Task Builder will create it using a template
4. Edit the Python file to define task behavior

The Task Builder generates a Python file in the `rlbench/tasks` directory with all required methods for a valid task.

Sources: [tools/task_builder.py:76-93](), [tools/task_builder.py:95-104]()

## Task Structure

Every task in RLBench must implement the following methods:

```mermaid
classDiagram
    class Task {
        +init_task()
        +init_episode(index)
        +variation_count()
        +reward()
        +register_success_conditions()
        +register_graspable_objects()
    }
    
    class CustomTask {
        +init_task()
        +init_episode(index)
        +variation_count()
        +reward()
    }
    
    Task <|-- CustomTask
```

Sources: [rlbench/tasks/reach_target.py:11-56](), [rlbench/tasks/take_lid_off_saucepan.py:11-39]()

### Required Methods

| Method | Purpose | Implementation Details |
|--------|---------|------------------------|
| `init_task()` | Initialize task objects and success conditions | Define shapes, sensors, and register success conditions |
| `init_episode(index)` | Set up a specific variation | Position objects, set properties, return task descriptions |
| `variation_count()` | Return the number of variations | Return integer representing variation count |
| `reward()` | Define the reward function | Calculate rewards based on task state |

Sources: [rlbench/tasks/reach_target.py:13-55]()

### Example: ReachTarget Task

Here's an example of a simple task created with the Task Builder:

```python
class ReachTarget(Task):
    def init_task(self) -> None:
        self.target = Shape('target')
        self.distractor0 = Shape('distractor0')
        self.distractor1 = Shape('distractor1')
        self.boundaries = Shape('boundary')
        success_sensor = ProximitySensor('success')
        self.register_success_conditions(
            [DetectedCondition(self.robot.arm.get_tip(), success_sensor)])

    def init_episode(self, index: int) -> List[str]:
        color_name, color_rgb = colors[index]
        self.target.set_color(color_rgb)
        # Position objects using spawn boundary
        b = SpawnBoundary([self.boundaries])
        for ob in [self.target, self.distractor0, self.distractor1]:
            b.sample(ob, min_distance=0.2,
                     min_rotation=(0, 0, 0), max_rotation=(0, 0, 0))
        return ['reach the %s target' % color_name]

    def variation_count(self) -> int:
        return len(colors)

    def reward(self) -> float:
        return -np.linalg.norm(self.target.get_position() -
                               self.robot.arm.get_tip().get_position())
```

Sources: [rlbench/tasks/reach_target.py:11-56]()

## Task Development Workflow

The typical workflow for developing a task using the Task Builder is:

```mermaid
graph TD
    A["Start Task Builder"] --> B["Create/Load Task"]
    B --> C["Edit Task Python File"]
    C --> D["Run Simulator (+)"]
    D --> E["Test Variations (v)"]
    E --> F["Test Episodes (e)"]
    F --> G["Create Demos (d)"]
    G --> H["Stop Simulator (+)"]
    H --> I["Save Task (s)"]
    I --> J["Validate Task (!)"]
    J --> |"Issues found"| C
    J --> |"Task works correctly"| K["Finalize Task"]
```

Sources: [tools/task_builder.py:300-354]()

### Testing Variations and Episodes

Tasks in RLBench can have multiple variations. The Task Builder allows you to:

1. Test different variations with the `v` command (when simulator is running)
2. Test episodes of the same variation with the `e` command
3. Create demonstrations with the `d` command

Sources: [tools/task_builder.py:130-162]()

### Saving Tasks

Tasks are saved as TTM files (Task Template Models) in the `rlbench/task_ttms` directory:

```python
def save_task(self):
    ttm_path = join(CURRENT_DIR, '../rlbench/task_ttms',
                    self.task_file.replace('.py', '.ttm'))
    self.task.get_base().save_model(ttm_path)
    print('Task saved to:', ttm_path)
```

Sources: [tools/task_builder.py:165-169]()

## Advanced Features

### Task Validation

The Task Builder includes a task validator that checks if tasks function correctly:

```python
def run_task_validator(self):
    print('About to perform task validation.')
    print("What variation to test? Pick int in range: 0 to %d, or -1 to "
          "test all. Or press 'e' to exit."
          % self.task.variation_count())
    inp = input()
    if inp == 'e':
        return
    self.pr.start()
    try:
        v = int(inp)
        v = v if v < 0 else v % self.task.variation_count()
        task_smoke(self.task, self.scene, variation=v)
    except TaskValidationError as e:
        traceback.print_exc()
    self.pr.stop()
```

Sources: [tools/task_builder.py:171-186]()

### Renaming and Duplicating Tasks

The Task Builder provides functionality to rename or duplicate tasks:

- **Rename**: Uses the `r` command to change the name of the Python file, class name, and TTM file
- **Duplicate**: Uses the `u` command to create a copy of the task with a new name

These operations update all relevant files and class names automatically.

Sources: [tools/task_builder.py:188-266]()

## Integration with RLBench

Tasks created with the Task Builder are fully integrated with the RLBench system:

```mermaid
graph TD
    TB["Task Builder"] --> TPY["Task Python Files"]
    TB --> TTM["Task TTM Models"]
    
    TPY --> ENV["RLBench Environment"]
    TTM --> ENV
    
    ENV --> DS["Task Datasets"]
    ENV --> TR["Training"]
    ENV --> EV["Evaluation"]
    
    DS --> DG["Dataset Generator"]
```

Tasks created with the Task Builder can be:
1. Used directly in RLBench environments
2. Included in task sets for few-shot or multi-task learning
3. Used to generate datasets for offline learning
4. Evaluated using standard metrics

Sources: [tools/task_builder.py:269-358]()

## Common Success Conditions

When building tasks, you'll often use these success conditions:

| Condition | Usage | Example |
|-----------|-------|---------|
| `DetectedCondition` | Detects when objects are close to each other | `DetectedCondition(robot.arm.get_tip(), success_sensor)` |
| `GraspedCondition` | Checks if an object is grasped | `GraspedCondition(robot.gripper, object)` |
| `ConditionSet` | Combines multiple conditions | `ConditionSet([cond1, cond2])` |

Sources: [rlbench/tasks/reach_target.py:18-20](), [rlbench/tasks/take_lid_off_saucepan.py:17-21]()

## Conclusion

The Task Builder is a powerful tool for creating, testing, and refining robotic manipulation tasks in RLBench. By following the task development workflow and leveraging the features of the Task Builder, you can create complex, realistic manipulation tasks for robot learning research.

---

# Page: Cinematic Recorder

# Cinematic Recorder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlbench/task_ttms/insert_onto_square_peg.ttm](rlbench/task_ttms/insert_onto_square_peg.ttm)
- [rlbench/tasks/insert_onto_square_peg.py](rlbench/tasks/insert_onto_square_peg.py)
- [tools/cinematic_recorder.py](tools/cinematic_recorder.py)

</details>



The Cinematic Recorder is a utility tool in RLBench that enables the creation of high-quality videos of robotic task demonstrations. It allows researchers and developers to capture visual recordings of robot movements during task execution with configurable camera angles and motion patterns. These recordings can be used for documentation, presentations, debugging, or visualization purposes.

## Overview

The Cinematic Recorder sets up a dedicated camera in the simulation environment that can move around the scene (e.g., circle around the robot) while capturing frames of task demonstrations. These frames are then compiled into video files. The tool supports recording individual videos for each task or creating a single combined video of multiple tasks.

```mermaid
flowchart TD
    subgraph "Cinematic Recorder System"
        CR["CinematicRecorder Tool"]
        CM["CameraMotion"]
        CCM["CircleCameraMotion"]
        TR["TaskRecorder"]
    end

    subgraph "RLBench Core"
        ENV["Environment"]
        TASK["Task"]
        DEMO["Task Demonstrations"]
    end

    CR --> ENV
    CR --> CCM
    CR --> TR
    
    CCM --> |"inherits from"| CM
    TR --> |"records"| TASK
    TR --> |"uses"| CCM
    ENV --> |"loads"| TASK
    TASK --> |"provides"| DEMO
    TR --> |"captures"| DEMO
```

Sources: [tools/cinematic_recorder.py:1-157]()

## Key Components

The Cinematic Recorder consists of several key components that work together to capture and save videos of task demonstrations:

### 1. CameraMotion

`CameraMotion` is an abstract base class that defines the interface for camera movement patterns during recording. It provides methods to step the camera's position, save camera poses, and restore previous poses.

### 2. CircleCameraMotion

`CircleCameraMotion` is a concrete implementation of `CameraMotion` that rotates the camera around a specified origin point at a configured speed. This creates a cinematic circling effect while recording task demonstrations.

### 3. TaskRecorder

`TaskRecorder` is the main component responsible for capturing frames during task demonstrations and compiling them into video files. It leverages the camera motion system to move the camera while recording.

```mermaid
classDiagram
    class CameraMotion {
        +cam: VisionSensor
        +step()
        +save_pose()
        +restore_pose()
    }
    
    class CircleCameraMotion {
        +origin: Dummy
        +speed: float
        +step()
    }
    
    class TaskRecorder {
        -_env: Environment
        -_cam_motion: CameraMotion
        -_fps: int
        -_snaps: list
        -_current_snaps: list
        +take_snap(obs)
        +record_task(task)
        +save(path)
    }
    
    CameraMotion <|-- CircleCameraMotion
    TaskRecorder --> CameraMotion: uses
```

Sources: [tools/cinematic_recorder.py:40-106]()

## Recording Process Flow

The Cinematic Recorder follows a specific workflow to record and save videos of task demonstrations:

```mermaid
sequenceDiagram
    participant User
    participant CinematicRecorder as "Cinematic Recorder"
    participant Environment as "RLBench Environment"
    participant Camera as "Camera System"
    participant Task as "Task"
    participant Video as "Video Output"
    
    User->>CinematicRecorder: Run with parameters
    CinematicRecorder->>Environment: Launch
    CinematicRecorder->>Camera: Create and position camera
    CinematicRecorder->>Camera: Configure camera motion
    
    loop For each task
        CinematicRecorder->>Task: Load task
        CinematicRecorder->>Camera: Save initial camera pose
        
        loop During demonstration
            Task->>Environment: Execute action
            Environment->>Task: Update state
            CinematicRecorder->>Camera: Step camera position
            Camera->>CinematicRecorder: Capture RGB frame
            CinematicRecorder->>CinematicRecorder: Store frame
        end
        
        alt Individual videos enabled
            CinematicRecorder->>Video: Save task video
        end
    end
    
    alt Combined video enabled
        CinematicRecorder->>Video: Save combined video
    end
    
    CinematicRecorder->>Environment: Shutdown
```

Sources: [tools/cinematic_recorder.py:65-106](), [tools/cinematic_recorder.py:109-152]()

## Usage

The Cinematic Recorder is implemented as a command-line tool that can be configured with various parameters. Here are the key options available:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--save_dir` | `/tmp/rlbench_videos/` | Directory to save generated videos |
| `--tasks` | [] (all tasks) | List of specific tasks to record |
| `--individual` | True | Save individual videos per task vs. one combined video |
| `--domain_randomization` | False | Apply domain randomization during recording |
| `--textures_path` | '' | Path to textures for domain randomization |
| `--headless` | True | Run in headless mode (no visualization) |
| `--camera_resolution` | [1280, 720] | Camera resolution for the recordings |

Sources: [tools/cinematic_recorder.py:21-37]()

### Example Command

To record videos of specific tasks with custom settings:

```bash
python -m tools.cinematic_recorder --save_dir=/path/to/videos --tasks=reach_target,stack_blocks --camera_resolution=1920,1080 --individual=True
```

## Implementation Details

### Camera Setup

The Cinematic Recorder creates a dedicated camera in the scene that is separate from the standard observation cameras used during task execution. This camera is positioned based on a placeholder dummy object in the scene and follows a motion pattern (currently circular) defined by the `CircleCameraMotion` class.

```mermaid
flowchart TD
    subgraph "Camera System"
        CP["cam_cinematic_placeholder<br>(Dummy)"]
        CB["cam_cinematic_base<br>(Dummy)"]
        CAM["Vision Sensor<br>Camera"]
        CM["CircleCameraMotion"]
    end
    
    subgraph "Recording Process"
        TR["TaskRecorder"]
        FRAMES["RGB Frames"]
        VIDEO["Video File"]
    end
    
    CP --> |"positions"| CAM
    CB --> |"rotation origin for"| CM
    CM --> |"controls movement of"| CAM
    CAM --> |"captures"| FRAMES
    TR --> |"collects"| FRAMES
    FRAMES --> |"compiled into"| VIDEO
```

Sources: [tools/cinematic_recorder.py:128-134]()

### Recording Mechanism

The recording process leverages the task demonstration system of RLBench. The `TaskRecorder` class calls `get_demos()` on each task with the `live_demos=True` parameter, which executes the task while providing observations at each step. The `take_snap()` method is passed as a callable to be executed at each step, which captures the current RGB frame from the camera and stores it.

Once all frames are captured for a task, they are converted to a video file using OpenCV. The video is encoded using the MP4V codec at the specified frame rate (default 30 FPS).

Sources: [tools/cinematic_recorder.py:74-106]()

### Error Handling

The recorder includes basic error handling to deal with cases where a task demonstration fails. If a runtime error occurs during demonstration, the camera is restored to its initial position, the current frames are discarded, and another attempt is made to record the task.

Sources: [tools/cinematic_recorder.py:79-92]()

## Integration with RLBench

The Cinematic Recorder integrates with the RLBench system primarily through the `Environment` class and the task demonstration system. Here's how it fits into the broader RLBench architecture:

```mermaid
flowchart TD
    subgraph "RLBench System"
        ENV["Environment"]
        TASK["Task"]
        SCENE["Scene"]
        OBS["Observation System"]
        ACTION["Action Mode"]
    end
    
    subgraph "Cinematic Recorder"
        CR["cinematic_recorder.py"]
        TR["TaskRecorder"]
        CAM["Camera System"]
        VID["Video Output"]
    end
    
    subgraph "External"
        OPENCV["OpenCV"]
    end
    
    CR --> |"creates"| ENV
    CR --> |"sets up"| CAM
    CR --> |"initializes"| TR
    
    TR --> |"records"| TASK
    TR --> |"uses"| CAM
    TR --> |"saves to"| VID
    
    ENV --> |"loads"| TASK
    ENV --> |"initializes"| SCENE
    ENV --> |"configures"| OBS
    ENV --> |"uses"| ACTION
    
    TASK --> |"provides demos"| TR
    TR --> |"uses"| OPENCV
```

Sources: [tools/cinematic_recorder.py:109-152]()

## Configuration Example

When running the Cinematic Recorder, you can configure various aspects of the recording process. Here's an example of how different configuration options affect the recording:

| Configuration | Effect |
|---------------|--------|
| Low resolution | Faster recording, smaller file size |
| High resolution | Higher quality videos, larger file size |
| Individual=True | Separate video file for each task |
| Individual=False | Single combined video file for all tasks |
| Domain randomization | Varied visual appearance in recordings (useful for sim-to-real) |
| Specific task list | Record only selected tasks instead of all |

## Limitations and Considerations

1. **Camera Motion**: Currently only circular camera motion is implemented. The system is designed to be extendable with other motion patterns.

2. **Headless Mode**: Running in headless mode (default) is faster but doesn't allow viewing the recording in real-time.

3. **Memory Usage**: Recording many tasks at high resolution can consume significant memory as frames are stored before being written to disk.

4. **Task Failures**: If a task consistently fails to demonstrate, the recorder will get stuck in a retry loop. There's no maximum attempt limit implemented.

## Related Tools

- For generating datasets from RLBench tasks, see [Dataset Generator](#7.1)
- For creating new tasks that can be recorded, see [Task Builder](#7.2)
- For changing the robot arm used in simulation, see [Swap Arm](#7.4)

---

# Page: Swap Arm

# Swap Arm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/swap_arm.py](examples/swap_arm.py)
- [rlbench/robot_ttms/jaco.ttm](rlbench/robot_ttms/jaco.ttm)
- [rlbench/robot_ttms/mico.ttm](rlbench/robot_ttms/mico.ttm)
- [rlbench/robot_ttms/panda.ttm](rlbench/robot_ttms/panda.ttm)
- [rlbench/robot_ttms/sawyer.ttm](rlbench/robot_ttms/sawyer.ttm)

</details>



This page documents how to change the robot arm used in RLBench simulations. RLBench supports multiple robot arm models, each with different physical characteristics and control properties. Understanding how to swap between different robot arms is essential for researchers who want to test their algorithms across different robotic platforms or who need a specific arm for their experiments.

## Overview of Robot Arm Swapping

RLBench allows users to specify which robot arm to use when creating the environment. This is done through the `robot_setup` parameter in the `Environment` constructor. By changing this parameter, you can switch between different robot arms without modifying your task logic or learning algorithms.

## Available Robot Arms

RLBench includes support for multiple robot arms. Each robot arm has its own characteristics, including:

- Different degrees of freedom (DoF)
- Different joint limits and ranges
- Different end-effector types
- Different kinematics and dynamics

Currently, the following robot arms are supported:

| Robot Arm | Description | DoF | File Location |
|-----------|-------------|-----|--------------|
| Sawyer    | Single-arm collaborative robot by Rethink Robotics | 7 | Built-in |
| Jaco      | Robotic arm by Kinova designed for assistive applications | 6 | `rlbench/robot_ttms/jaco.ttm` |
| Mico      | Compact robotic arm by Kinova | 6 | `rlbench/robot_ttms/mico.ttm` |
| Panda     | Collaborative robot arm by Franka Emika | 7 | Built-in |

Sources: [examples/swap_arm.py:29-30](), [rlbench/robot_ttms/jaco.ttm](), [rlbench/robot_ttms/mico.ttm]()

## How to Swap Arms

### Robot Arm Selection Process

```mermaid
graph TD
    A["Create ObservationConfig"] --> B["Set up ActionMode"]
    B --> C["Initialize Environment with desired robot_setup"]
    C --> D["Launch Environment"]
    D --> E["Get Task"]
    E --> F["Execute Task with selected robot"]
    
    C -->|"robot_setup='sawyer'"| G["Sawyer Arm"]
    C -->|"robot_setup='jaco'"| H["Jaco Arm"]
    C -->|"robot_setup='mico'"| I["Mico Arm"]
    C -->|"robot_setup='panda'"| J["Panda Arm"]
```

To swap the robot arm in your RLBench environment:

1. Specify the desired robot arm using the `robot_setup` parameter when creating the `Environment` object:

```python
# Import necessary modules
from rlbench.environment import Environment
from rlbench.observation_config import ObservationConfig
from rlbench.action_modes.action_mode import MoveArmThenGripper
from rlbench.action_modes.arm_action_modes import JointVelocity
from rlbench.action_modes.gripper_action_modes import Discrete

# Set up observation configuration
obs_config = ObservationConfig()
obs_config.set_all(True)

# Set up action mode
action_mode = MoveArmThenGripper(
    arm_action_mode=JointVelocity(), 
    gripper_action_mode=Discrete()
)

# Create environment with the desired robot arm
env = Environment(
    action_mode, 
    obs_config=obs_config, 
    headless=False,
    robot_setup='jaco'  # Specify robot arm here
)

# Launch the environment
env.launch()
```

Sources: [examples/swap_arm.py:22-31]()

## Robot Arm Integration with RLBench

```mermaid
classDiagram
    class Environment {
        -PyRep _pyrep
        -Robot _robot
        -Scene _scene
        -ActionMode _action_mode
        -ObservationConfig _obs_config
        +launch()
        +shutdown()
        +get_task()
    }
    
    class Robot {
        -String robot_name
        -PyRep pyrep
        -Object arm
        -Object gripper
        +get_arm_joint_positions()
        +get_arm_joint_velocities()
        +set_joint_target_velocities()
    }
    
    class ArmActionMode {
        +action(scene, action)
        +action_shape(scene)
        +set_control_mode(robot)
    }
    
    class JointVelocity {
        +action(scene, action)
    }
    
    class JointPosition {
        +action(scene, action)
    }
    
    Environment --> Robot : creates based on robot_setup
    Robot --> "Arm TTM File" : loads
    Robot --> ArmActionMode : is controlled by
    ArmActionMode <|-- JointVelocity
    ArmActionMode <|-- JointPosition
```

Sources: [examples/swap_arm.py:26-30]()

## Considerations When Swapping Arms

When changing robot arms, several key considerations must be taken into account:

### 1. Action Space Dimensionality

Different robot arms have different degrees of freedom (DoF), which affects the dimensionality of your action space:

```mermaid
graph LR
    A["Robot Arm"] --> B["Action Space"]
    
    subgraph "Action Space Dimensionality"
        C["Sawyer: 7 DoF + Gripper"]
        D["Jaco: 6 DoF + Gripper"]
        E["Mico: 6 DoF + Gripper"]
        F["Panda: 7 DoF + Gripper"]
    end
    
    B --> C
    B --> D
    B --> E
    B --> F
```

To handle this, retrieve the action shape from the environment after initialization:

```python
agent = Agent(env.action_shape)  # Automatically adjusted for the robot arm
```

Sources: [examples/swap_arm.py:35]()

### 2. Joint Limits and Control Properties

Different robot arms have different joint limits, velocity constraints, and control characteristics. When using joint position or velocity control, be aware that the same action values may produce different behaviors on different arms.

### 3. Task Compatibility

Some tasks might be optimized for specific robot arms and may require adjustments when using a different arm. Always test your tasks with each arm you plan to support.

## Example: Complete Robot Arm Swap

The following example demonstrates how to set up an environment with a swapped robot arm (in this case, Sawyer) and run a simple task:

```python
import numpy as np

from rlbench.action_modes.action_mode import MoveArmThenGripper
from rlbench.action_modes.arm_action_modes import JointVelocity
from rlbench.action_modes.gripper_action_modes import Discrete
from rlbench.environment import Environment
from rlbench.observation_config import ObservationConfig
from rlbench.tasks import ReachTarget


class Agent(object):

    def __init__(self, action_shape):
        self.action_shape = action_shape

    def act(self, obs):
        arm = np.random.normal(0.0, 0.1, size=(self.action_shape[0] - 1,))
        gripper = [1.0]  # Always open
        return np.concatenate([arm, gripper], axis=-1)


obs_config = ObservationConfig()
obs_config.set_all(True)
obs_config.gripper_touch_forces = False

action_mode = MoveArmThenGripper(
    arm_action_mode=JointVelocity(), gripper_action_mode=Discrete())
env = Environment(
    action_mode, obs_config=obs_config, headless=False,
    robot_setup='sawyer')  # Specify robot arm here
env.launch()

task = env.get_task(ReachTarget)

agent = Agent(env.action_shape)  # Action shape adjusted for Sawyer (7 DoF + 1 for gripper)

training_steps = 120
episode_length = 40
obs = None
for i in range(training_steps):
    if i % episode_length == 0:
        descriptions, obs = task.reset()
    action = agent.act(obs)
    obs, reward, terminate = task.step(action)

env.shutdown()
```

Sources: [examples/swap_arm.py:1-50]()

## Best Practices for Arm Swapping

1. **Dynamic Action Space Handling**: Always retrieve the action space dimensions from `env.action_shape` after initialization to accommodate different robot arms.

2. **Test Tasks with Each Arm**: Tasks may behave differently with different robot arms. Validate your tasks with each arm you plan to support.

3. **Consider Control Modes**: Some control modes may be more suitable for certain robot arms. For example, end-effector pose control might be more consistent across different arms than joint-level control.

4. **Environment Reset**: When switching between different robot arms in the same script (not common), ensure you fully shut down the environment before reinitializing with a new robot arm:

```python
# Using first arm
env = Environment(action_mode, obs_config=obs_config, robot_setup='sawyer')
env.launch()
# Run tasks...
env.shutdown()

# Switch to second arm
env = Environment(action_mode, obs_config=obs_config, robot_setup='jaco')
env.launch()
# Run tasks...
env.shutdown()
```

Sources: [examples/swap_arm.py:30-31](), [examples/swap_arm.py:49-50]()

## Troubleshooting

If you encounter issues when swapping robot arms:

1. **Missing Robot Model**: If you get an error about a missing robot model, ensure that the corresponding `.ttm` file exists in the `rlbench/robot_ttms/` directory.

2. **Action Space Mismatch**: If your agent's actions don't match the robot's degrees of freedom, check that you're using `env.action_shape` to determine the action space size.

3. **Task Compatibility**: If tasks fail with a specific robot arm, verify that the task's success conditions and demonstrations are compatible with that arm's workspace and capabilities.

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/task_tests.yml](.github/workflows/task_tests.yml)
- [.github/workflows/unit_tests.yml](.github/workflows/unit_tests.yml)
- [setup.py](setup.py)
- [tests/unit/test_environment.py](tests/unit/test_environment.py)

</details>



This page provides technical information for developers contributing to RLBench. It covers development environment setup, testing infrastructure, continuous integration workflows, and domain randomization. For task creation, refer to [Task Builder](#7.2), and for dataset generation, see [Dataset Generator](#7.1).

## Development Environment Setup

To set up a development environment for RLBench, install the package with development dependencies.

```bash
pip install -e ".[gym,dev]"
```

This installs RLBench in development mode with the optional dependencies for gym integration and development/testing tools.

```mermaid
graph TD
    subgraph "Development Dependencies"
        RLBench --> PyRep["PyRep (GitHub repo)"]
        RLBench --> NumPy["numpy"]
        RLBench --> Pillow["Pillow"]
        RLBench --> PyQuaternion["pyquaternion"]
        RLBench --> SciPy["scipy"]
        RLBench --> Natsort["natsort"]
        RLBench -- "dev extra" --> PyTest["pytest"]
        RLBench -- "gym extra" --> Gymnasium["gymnasium==1.0.0a2"]
    end
```

Sources: [setup.py:26-47]()

## Testing Infrastructure

RLBench uses pytest for testing. The test suite is divided into unit tests and task-specific tests.

### Test Organization

```mermaid
graph TD
    Tests --> UnitTests["Unit Tests (/tests/unit)"]
    Tests --> TaskTests["Task Tests (/tests/demos)"]
    
    UnitTests --> EnvTests["Environment Tests"]
    UnitTests --> ActionTests["Action Mode Tests"]
    UnitTests --> ObsTests["Observation Tests"]
    
    TaskTests --> TaskDemos["Task Demonstration Tests"]
```

### Unit Tests

Unit tests verify the core functionality of RLBench components including:

1. Environment initialization, task loading, and reset operations
2. Action mode functionality (JointVelocity, JointPosition, EndEffectorPose, etc.)
3. Observation system configuration and output
4. Task environment interactions and success conditions

The `TestEnvironment` class in `test_environment.py` contains test methods for various environment functionalities:

| Test Method | Purpose |
|-------------|---------|
| `test_get_task` | Tests task initialization |
| `test_reset` | Tests environment reset functionality |
| `test_get_all_camera_observations` | Tests camera observations configuration |
| `test_step` | Tests environment step functionality |
| `test_get_demos` | Tests demonstration loading |
| `test_action_mode_*` | Tests different action modes (joint velocity, position, etc.) |
| `test_swap_arm` | Tests arm swapping functionality |

Sources: [tests/unit/test_environment.py:19-359]()

### Running Tests Locally

To run the unit tests locally:

```bash
pytest -v tests/unit
```

To run the task tests:

```bash
pytest -v tests/demos
```

For faster test execution with parallel testing:

```bash
pip install pytest-xdist
pytest -v -n auto tests/unit
```

## Continuous Integration

RLBench uses GitHub Actions for continuous integration to automatically run tests when changes are pushed or pull requests are created.

### GitHub Actions Workflows

```mermaid
graph TD
    subgraph "GitHub Actions CI System"
        Trigger["Trigger:\n- push\n- pull_request\n- workflow_dispatch"] --> Workflows
        Workflows --> UnitWorkflow["Unit Tests Workflow"]
        Workflows --> TaskWorkflow["Task Tests Workflow"]
    end
    
    subgraph "Test Environment Setup"
        Setup["Setup Ubuntu 20.04 with DISPLAY=:0"] --> InstallDeps["Install:\n- xvfb\n- Qt dependencies"]
        InstallDeps --> SetupDisplay["Start Xvfb display"]
        SetupDisplay --> InstallSim["Download and extract CoppeliaSim"]
        InstallSim --> ConfigEnv["Configure environment variables:\n- COPPELIASIM_ROOT\n- LD_LIBRARY_PATH\n- QT_QPA_PLATFORM_PLUGIN_PATH"]
        ConfigEnv --> InstallRLBench["Install RLBench with [gym,dev]"]
        InstallRLBench --> InstallTestTools["Install pytest-xdist"]
    end
    
    UnitWorkflow --> Setup
    TaskWorkflow --> Setup
    
    InstallTestTools --> RunUnitTests["Run: pytest -v -n auto tests/unit"]
    InstallTestTools --> RunTaskTests["Run: pytest -v -n auto tests/demos"]
    
    UnitWorkflow -.-> RunUnitTests
    TaskWorkflow -.-> RunTaskTests
```

The CI workflows set up the necessary environment for testing:

1. Install system dependencies (xvfb, Qt)
2. Configure a virtual display
3. Download and extract CoppeliaSim
4. Set up environment variables
5. Install RLBench with development dependencies
6. Run tests in parallel

Sources: [.github/workflows/unit_tests.yml:1-43](), [.github/workflows/task_tests.yml:1-43]()

## Development Best Practices

### Test Coverage

When adding new features to RLBench, ensure they are covered by appropriate tests:

1. For new action modes: Add tests verifying correct behavior with different action inputs
2. For observation changes: Add tests ensuring observation dimensions and types are correct
3. For robot interactions: Test both success and failure cases

### Example: Testing Action Modes

The following pattern is used to test action modes:

1. Initialize the environment with the specific action mode
2. Reset the environment
3. Execute actions
4. Verify the robot state matches expectations

```python
def test_action_mode_X():
    # 1. Create task with specific action mode
    task = get_task(TaskClass, ActionModeClass())
    
    # 2. Reset environment
    _, obs = task.reset()
    
    # 3. Execute actions
    new_action = [...] # Define test action
    obs, reward, term = task.step(new_action)
    
    # 4. Verify expectations
    assert_close(expected_value, actual_value)
```

## Domain Randomization

Domain randomization is implemented to make trained policies more robust and aid in sim-to-real transfer. For details, see [Domain Randomization](#8.2).

## Custom Task Development

When developing custom tasks for RLBench:

1. Create a class that inherits from `Task`
2. Implement required methods: `init_task()`, `init_episode()`, `variation_count()` 
3. Register success conditions with `register_success_conditions()`
4. Add unit tests to verify behavior

For detailed guidance on task creation, refer to [Task System](#3.1) and [Example Tasks](#3.4).

## Adding New Action Modes

To extend RLBench with custom action modes:

1. Subclass `ArmActionMode` or `GripperActionMode`
2. Implement required methods:
   - `action(scene, action)`
   - `action_shape(scene)`
   - `action_bounds()`
3. Add unit tests for the new action mode

See [Action Mode System](#5.1) for detailed architecture information.

## CoppeliaSim Integration for Development

RLBench uses PyRep to interface with CoppeliaSim. When developing, ensure:

1. CoppeliaSim environment variables are correctly set
2. The version of CoppeliaSim is compatible (V4.1.0 recommended)
3. PyRep is correctly installed from the specified GitHub repository

For integration details, see [PyRep Integration](#2.3).

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/task_tests.yml](.github/workflows/task_tests.yml)
- [.github/workflows/unit_tests.yml](.github/workflows/unit_tests.yml)
- [rlbench/task_ttms/hang_frame_on_hanger.ttm](rlbench/task_ttms/hang_frame_on_hanger.ttm)
- [rlbench/tasks/hang_frame_on_hanger.py](rlbench/tasks/hang_frame_on_hanger.py)
- [rlbench/tasks/take_off_weighing_scales.py](rlbench/tasks/take_off_weighing_scales.py)
- [tests/demos/test_demos.py](tests/demos/test_demos.py)

</details>



This page documents the testing infrastructure and methodology used in RLBench. It covers how to run existing tests, understand test results, and write new tests for both the core framework and custom tasks.

## Testing Infrastructure

RLBench employs a two-tier testing approach: unit tests for core components and task-specific tests to validate that robot tasks are properly defined and can be executed successfully. All tests are automated through GitHub Actions for continuous integration.

```mermaid
flowchart TD
    subgraph "CI/CD System"
        GH["GitHub Actions"]
        UW["Unit Tests Workflow"]
        TW["Task Tests Workflow"]
    end

    subgraph "Test Categories"
        UT["Unit Tests"]
        TT["Task Tests"]
    end

    subgraph "Test Dependencies"
        PYT["PyTest"]
        XDIST["pytest-xdist"]
        CS["CoppeliaSim"]
        PYREP["PyRep"]
    end

    subgraph "Test Structure"
        UDIR["tests/unit/"]
        TDIR["tests/demos/"]
        TV["task_validator.py"]
    end

    GH --> UW
    GH --> TW
    UW --> UT
    TW --> TT
    UT --- UDIR
    TT --- TDIR
    TT --> TV
    PYT --- UT
    PYT --- TT
    XDIST --- PYT
    CS --- TT
    PYREP --- TT
```

Sources: [.github/workflows/unit_tests.yml:1-44](), [.github/workflows/task_tests.yml:1-43](), [tests/demos/test_demos.py:1-62]()

### CI/CD Configuration

RLBench uses GitHub Actions to run tests automatically on each push and pull request. Two separate workflows are defined:

1. **Unit Tests**: Tests the core functionality
2. **Task Tests**: Tests task implementations by running demos

Both workflows set up a similar environment:

```mermaid
flowchart TD
    START["Start Workflow"] --> PKG["Install System Packages\nxvfb, qt, etc."]
    PKG --> XVFB["Start Xvfb Display"]
    XVFB --> CSIM["Download & Extract\nCoppeliaSim"]
    CSIM --> ENV["Set Environment Variables\nCOPPELIASIM_ROOT, etc."]
    ENV --> DEPS["Install Python Dependencies\n'.[gym,dev]' and 'pytest-xdist'"]
    DEPS --> TEST["Run Tests with PyTest"]
    TEST --> END["End Workflow"]
```

Sources: [.github/workflows/unit_tests.yml:14-43](), [.github/workflows/task_tests.yml:14-42]()

### Environment Variables

The following environment variables need to be set when running tests:

| Variable | Description | Example Value |
|----------|-------------|---------------|
| COPPELIASIM_ROOT | Path to CoppeliaSim installation | /path/to/CoppeliaSim_Edu_V4_1_0_Ubuntu20_04 |
| LD_LIBRARY_PATH | Path to CoppeliaSim libraries | $LD_LIBRARY_PATH:$COPPELIASIM_ROOT:$COPPELIASIM_ROOT/platforms |
| QT_QPA_PLATFORM_PLUGIN_PATH | Path to Qt plugins | $COPPELIASIM_ROOT |
| DISPLAY | X display to use (for UI) | :0 |

Sources: [.github/workflows/unit_tests.yml:34-39](), [.github/workflows/task_tests.yml:33-38]()

## Unit Tests

Unit tests verify the core functionality of RLBench, including the environment, observation system, action modes, and other low-level components.

### Running Unit Tests

To run unit tests:

```bash
pytest -v -n auto tests/unit
```

The `-n auto` flag enables parallelization using pytest-xdist, which significantly speeds up test execution.

Sources: [.github/workflows/unit_tests.yml:43]()

## Task Tests

Task tests validate that task implementations meet the expected behavior. These tests ensure that:

1. Tasks can be properly loaded
2. Tasks can be initialized with varying parameters
3. Task variations can be executed
4. Success conditions function correctly

```mermaid
flowchart TD
    subgraph "Task Testing Process"
        START["Start Test"] --> LOAD["Load Task File"]
        LOAD --> SIM["Initialize Simulation"]
        SIM --> ROBOT["Create Robot Instance"]
        ROBOT --> SCENE["Set Up Scene"]
        SCENE --> TASK["Instantiate Task"]
        TASK --> SMOKE["Run task_smoke Validation"]
        SMOKE --> RESULT{"Test Result"}
        RESULT -- "Success" --> SUCCESS["Task Validated"]
        RESULT -- "Failure" --> FAILURE["Task Failed Validation"]
    end
```

### Task Validation Process

The task validation process uses the `task_smoke` function from the task validator to:

1. Initialize the task
2. Test specific variations (or randomly selected ones)
3. Check if the task can be completed successfully
4. Handle potential failures

Sources: [tests/demos/test_demos.py:9-62]()

### Running Task Tests

To run task tests:

```bash
pytest -v -n auto tests/demos
```

Sources: [.github/workflows/task_tests.yml:42]()

### Handling Flaky Tasks

Some tasks are marked as "flaky" in the test code, meaning they work but frequently fail during automated testing. These tasks are skipped during CI runs to prevent false negatives.

```python
# Tasks that work but fail demos often
FLAKY_TASKS = ['put_all_groceries_in_cupboard', 'take_cup_out_from_cabinet',
               'slide_cabinet_open_and_place_cups', 'slide_cabinet_open']
```

If you're developing a task that's particularly complex or relies on precise timing, consider whether it might be flaky in testing environments.

Sources: [tests/demos/test_demos.py:19-21]()

## Task Smoke Testing

The task smoke testing mechanism is the core of RLBench's task validation system. It attempts to run a task through variations and determine if it can be successfully completed.

```mermaid
graph TD
    subgraph "Task Smoke Testing Flow"
        INIT["Initialize Task"] --> VARI["Select Variation\n(specific or random)"]
        VARI --> EPISODE["Initialize Episode"]
        EPISODE --> STEPS["Run Simulation Steps"]
        STEPS --> CHECK{"Check Success\nConditions"}
        CHECK -- "Success" --> PASS["Variation Passed"]
        CHECK -- "Failure\n(timeout)" --> NEXT{"Try Next\nVariation?"}
        NEXT -- "Yes" --> VARI
        NEXT -- "No" --> FAIL["Task Test Failed"]
        PASS --> DONE["Task Test Passed"]
    end
```

The task smoke test executes with the following parameters:

| Parameter | Description | Default/Example |
|-----------|-------------|----------------|
| `variation` | Specific variation to test (-1 for random) | -1 |
| `max_variations` | Maximum number of variations to test | 2 |
| `success` | Success threshold (proportion needed to pass) | 0.25 |

Sources: [tests/demos/test_demos.py:53-56]()

## Test Environment Setup

Setting up the test environment requires:

1. Installing the RLBench package with development dependencies
2. Setting up CoppeliaSim
3. Configuring environment variables

The unit and task tests are run in headless mode for CI, but can be run with a visible UI for local debugging.

```mermaid
graph TD
    subgraph "Test Environment Setup"
        INSTALL["Install RLBench\nwith Dev Dependencies"] --> SIM["Download & Install\nCoppeliaSim v4.1.0+"]
        SIM --> ENV["Set Environment\nVariables"]
        ENV --> RUN["Run Tests"]
    end
```

Sources: [.github/workflows/unit_tests.yml:29-43](), [.github/workflows/task_tests.yml:28-42]()

## Writing New Tests

### Task Tests

When creating a new task, you should ensure it passes the task smoke test. The test framework will automatically discover and test new tasks based on their presence in the `rlbench/backend/tasks` directory.

A typical task should:

1. Properly define `init_task()` with success conditions
2. Implement `init_episode()` for each variation
3. Define `variation_count()` accurately
4. Register graspable objects and success conditions

Example of success conditions in a task:

```python
# From hang_frame_on_hanger.py
self.register_success_conditions(
    [DetectedCondition(frame_detector, success_sensor),
     NothingGrasped(self.robot.gripper)])
```

Sources: [rlbench/tasks/hang_frame_on_hanger.py:10-17]()

### Common Test Issues

When writing task tests, be aware of common issues:

1. **Unreliable physics**: Tasks that require precise physical interactions may be flaky
2. **Timing issues**: Tasks with tight timing requirements may fail in CI environments
3. **Initialization problems**: Ensure objects are properly placed and don't start in collision
4. **Success conditions**: Verify that success conditions are correctly defined and attainable

## Running Tests Locally

To run tests locally:

1. Install development dependencies:
   ```bash
   pip install ".[gym,dev]"
   pip install "pytest-xdist[psutil]"
   ```

2. Set environment variables:
   ```bash
   export COPPELIASIM_ROOT="/path/to/CoppeliaSim"
   export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:$COPPELIASIM_ROOT:$COPPELIASIM_ROOT/platforms
   export QT_QPA_PLATFORM_PLUGIN_PATH=$COPPELIASIM_ROOT
   ```

3. Run tests:
   ```bash
   # For unit tests
   pytest -v tests/unit
   
   # For task tests
   pytest -v tests/demos
   
   # For a specific task
   pytest -v tests/demos/test_demos.py::TestTasks::test_run_task_validator -k "task=reach_target"
   ```

Sources: [.github/workflows/unit_tests.yml:41-43](), [.github/workflows/task_tests.yml:40-42]()

## CI Test Configuration

The GitHub Actions workflows are configured to run on Ubuntu 20.04 with a virtual display (Xvfb). Test artifacts and logs are stored as GitHub Actions artifacts for debugging failures.

The unit tests run faster than task tests, as they don't require simulating full task executions. Both test suites use parallelization through pytest-xdist to improve performance.

Sources: [.github/workflows/unit_tests.yml:17-18](), [.github/workflows/task_tests.yml:17-18]()

---

# Page: Domain Randomization

# Domain Randomization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlbench/sim2real/domain_randomization.py](rlbench/sim2real/domain_randomization.py)
- [rlbench/sim2real/domain_randomization_scene.py](rlbench/sim2real/domain_randomization_scene.py)

</details>



## Purpose and Overview

Domain randomization is a technique used to improve sim-to-real transfer in robotic learning. In RLBench, it enables the randomization of visual appearances and physical dynamics of objects in simulation, helping trained agents to be more robust when deployed in real-world environments with different lighting, textures, and physical properties.

This page documents the domain randomization system in RLBench, explaining its components, configuration options, and usage patterns. For information on the core Scene system that this extends, see [Scene and Task Environment](#2.2).

Sources: [rlbench/sim2real/domain_randomization.py:1-86](), [rlbench/sim2real/domain_randomization_scene.py:1-102]()

## Core Components

The domain randomization system in RLBench consists of several key components that work together to provide customizable randomization capabilities:

```mermaid
classDiagram
    class RandomizeEvery {
        <<enum>>
        EPISODE
        VARIATION
        TRANSITION
    }
    
    class Distributions {
        +apply(val: np.ndarray): np.ndarray
    }
    
    class Gaussian {
        -_variance
        +apply(val: np.ndarray): np.ndarray
    }
    
    class Uniform {
        -_min
        -_max
        +apply(val: np.ndarray): np.ndarray
    }
    
    class RandomizationConfig {
        -whitelist: List[str]
        -blacklist: List[str]
        -randomize_arm: bool
        +should_randomize(obj_name: str): bool
    }
    
    class DynamicsRandomizationConfig {
    }
    
    class VisualRandomizationConfig {
        -_image_directory: str
        -_imgs: np.ndarray
        +sample(samples: int): np.ndarray
    }
    
    class DomainRandomizationScene {
        -_randomize_every: RandomizeEvery
        -_frequency: int
        -_visual_rand_config
        -_dynamics_rand_config
        -_scene_objects: List[Shape]
        +init_episode(index: int)
        +step()
        -_randomize()
        -_should_randomize_episode(index: int): bool
    }
    
    Distributions <|-- Gaussian
    Distributions <|-- Uniform
    RandomizationConfig <|-- DynamicsRandomizationConfig
    RandomizationConfig <|-- VisualRandomizationConfig
    DomainRandomizationScene --> RandomizeEvery
    DomainRandomizationScene --> VisualRandomizationConfig
    DomainRandomizationScene --> DynamicsRandomizationConfig
```

Sources: [rlbench/sim2real/domain_randomization.py:8-85](), [rlbench/sim2real/domain_randomization_scene.py:22-53]()

## Randomization Frequency

The `RandomizeEvery` enum controls when randomization is applied:

| Value | Description |
|-------|-------------|
| `EPISODE` | Randomize at the beginning of each episode |
| `VARIATION` | Randomize whenever the task variation changes |
| `TRANSITION` | Randomize at each step/transition in the environment |

The frequency can also be adjusted with a multiplier to control how often randomization occurs (e.g., every 5 episodes).

Sources: [rlbench/sim2real/domain_randomization.py:8-11](), [rlbench/sim2real/domain_randomization_scene.py:54-62](), [rlbench/sim2real/domain_randomization_scene.py:93-98]()

## Distribution Types

RLBench provides two distribution types for generating random values:

1. **Gaussian Distribution**: Generates values with normal distribution around a mean value with specified variance.
2. **Uniform Distribution**: Generates values uniformly distributed between specified minimum and maximum values.

These distributions can be used to randomize various aspects of the simulation environment.

```mermaid
graph LR
    subgraph "Randomization Distributions"
        G["Gaussian"] --> |"apply(value)"| G_out["value + normal_noise(variance)"]
        U["Uniform"] --> |"apply(value)"| U_out["random_uniform(min, max)"]
    end
```

Sources: [rlbench/sim2real/domain_randomization.py:14-36]()

## Randomization Configuration

### Base Configuration

The `RandomizationConfig` class provides base functionality for controlling which objects are randomized:

- **Whitelist**: Only objects in this list will be randomized
- **Blacklist**: Objects in this list will not be randomized
- **Randomize Arm**: Controls whether the robot arm should be randomized

The `should_randomize()` method determines if a given object should be randomized based on these settings.

Sources: [rlbench/sim2real/domain_randomization.py:42-56]()

### Visual Randomization

`VisualRandomizationConfig` extends the base configuration to handle visual randomization:

- Requires a directory of images to use as textures
- Randomly samples these images to apply to objects in the scene
- Inherits whitelist/blacklist functionality from the base class

Sources: [rlbench/sim2real/domain_randomization.py:63-85]()

### Dynamics Randomization

`DynamicsRandomizationConfig` is provided as a placeholder for future implementation of physics dynamics randomization, but is not currently implemented in the codebase.

Sources: [rlbench/sim2real/domain_randomization.py:59-60](), [rlbench/sim2real/domain_randomization_scene.py:41-44]()

## Domain Randomization Scene

The `DomainRandomizationScene` class extends the core `Scene` class to implement domain randomization:

```mermaid
classDiagram
    class Scene {
        +init_task()
        +init_episode(index: int)
        +step()
        +reset()
    }
    
    class DomainRandomizationScene {
        -_randomize_every: RandomizeEvery
        -_frequency: int
        -_visual_rand_config
        -_dynamics_rand_config
        -_scene_objects: List[Shape]
        -_count: int
        -_previous_index: int
        +init_task()
        +init_episode(index: int)
        +step()
        +reset()
        -_randomize()
        -_should_randomize_episode(index: int): bool
    }
    
    Scene <|-- DomainRandomizationScene
```

Key functionality:

1. **Object Collection**: On initialization, it collects all relevant objects that can be randomized, including scene objects and robot components.

2. **Randomization Timing**: Based on the `RandomizeEvery` setting, it determines when to perform randomization:
   - During episode initialization (for `EPISODE` and `VARIATION`)
   - During environment steps (for `TRANSITION`)

3. **Texture Application**: For visual randomization, it applies randomly sampled textures to objects in the scene.

Sources: [rlbench/sim2real/domain_randomization_scene.py:22-102]()

## Randomization Process

The randomization process in `DomainRandomizationScene` follows this sequence:

```mermaid
graph TD
    subgraph "Visual Randomization Process"
        A["Environment calls init_episode or step"] --> B{"Check if should randomize"}
        B -->|"Yes"| C["Call _randomize()"]
        B -->|"No"| G["Continue without randomizing"]
        
        C --> D["Get all objects in task and scene"]
        D --> E["Sample random textures from configured directory"]
        E --> F["Apply textures to each qualifying object"]
        F --> G
    end
```

For each object, the system:
1. Checks if it should be randomized (using whitelist/blacklist)
2. Creates a texture from a randomly sampled image
3. Applies the texture to the object
4. Handles complex objects by ungrouping, applying textures, and regrouping

Sources: [rlbench/sim2real/domain_randomization_scene.py:64-80](), [rlbench/sim2real/domain_randomization_scene.py:85-91]()

## Usage Example

To use domain randomization in RLBench, you would:

1. Create a randomization configuration
2. Pass it when initializing the scene

```python
# Create a visual randomization configuration
visual_config = VisualRandomizationConfig(
    image_directory="/path/to/texture/images",
    whitelist=["table", "target_object"],  # Optional: specify objects to randomize
    randomize_arm=True  # Whether to randomize the robot arm appearance
)

# Initialize environment with domain randomization
env = Environment(
    action_mode=action_mode,
    obs_config=obs_config,
    # Use the domain randomization scene instead of regular scene
    scene_kwargs={
        "scene_class": DomainRandomizationScene,
        "randomize_every": RandomizeEvery.EPISODE,
        "frequency": 1,  # Randomize every episode
        "visual_randomization_config": visual_config,
        # dynamics_randomization_config is not yet implemented
    }
)
```

This configuration randomizes the visual appearance of objects at the beginning of each episode, helping trained agents generalize better to different visual conditions.

Sources: [rlbench/sim2real/domain_randomization_scene.py:22-36]()

## System Integration

Domain randomization fits into the larger RLBench system architecture as follows:

```mermaid
graph TD
    subgraph "RLBench System"
        ENV["Environment"] --> |"instantiates"| TE["TaskEnvironment"]
        ENV --> |"loads"| ROBOT["Robot"]
        ENV --> |"configures"| SCENE["Scene"]
        
        SCENE --> |"extends to"| DRS["DomainRandomizationScene"]
        
        DRS --> |"randomizes"| OBJECTS["Task Objects"]
        DRS --> |"randomizes"| ROBOTVIS["Robot Visuals"]
        DRS --> |"randomizes"| ENVOBJS["Environment Objects"]
        
        OBJECTS --> TASK["Task"]
        ROBOTVIS --> ROBOT
    end
    
    subgraph "Configuration"
        VRC["VisualRandomizationConfig"] --> DRS
        DRC["DynamicsRandomizationConfig (future)"] --> DRS
        FREQ["RandomizeEvery Enum"] --> DRS
    end
```

The domain randomization system operates as an extension to the standard Scene class, intercepting key methods like `init_episode()` and `step()` to apply randomization at the appropriate times.

Sources: [rlbench/sim2real/domain_randomization_scene.py:22-102]()

## Limitations and Future Work

The current implementation has some limitations:

1. **Dynamics Randomization**: Not yet implemented, but the class structure is in place for future development.
2. **Limited to CoppeliaSim Features**: Visual randomization is limited to texture mapping supported by the underlying simulator.
3. **Performance Impact**: Frequent randomization can impact simulation performance, especially with `RandomizeEvery.TRANSITION`.

Future work as indicated in the codebase includes implementing dynamics randomization for more comprehensive sim-to-real transfer.

Sources: [rlbench/sim2real/domain_randomization_scene.py:41-44]()
# Page: Overview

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

# Page: Environment Setup

# Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gym_grasper/__init__.py](gym_grasper/__init__.py)
- [gym_grasper/envs/__init__.py](gym_grasper/envs/__init__.py)
- [gym_grasper/version.py](gym_grasper/version.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page provides detailed instructions for setting up the MuJoCo_RL_UR5 repository on your system. It covers the installation of MuJoCo physics engine, repository configuration, and Python dependencies required to run the robotic grasping simulation environment. For information about using the environment after setup, see [Grasping Environment](#3).

## Prerequisites

Before beginning the setup process, ensure your system has:
- Python 3.x installed
- Git installed
- Internet connection for downloading packages
- Sufficient disk space for MuJoCo and dependencies

## 1. MuJoCo Installation

MuJoCo (Multi-Joint dynamics with Contact) is the physics engine that powers the robotic simulation environment.

1. Download MuJoCo from the official website: https://www.roboti.us/index.html
2. Set up and activate a license: https://www.roboti.us/license.html
3. Follow the installation instructions for your operating system to properly configure MuJoCo

Sources: [README.md:39-41]()

## 2. Repository Setup

1. Clone the MuJoCo_RL_UR5 repository:
   ```bash
   git clone https://github.com/PaulDanielML/MuJoCo_RL_UR5.git
   ```

2. Navigate to the repository directory:
   ```bash
   cd MuJoCo_RL_UR5/
   ```

Sources: [README.md:43-49]()

## 3. Python Environment Setup

Setting up a virtual environment is optional but recommended to avoid conflicts with other Python packages:

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

Sources: [README.md:51-52]()

## 4. Installing Dependencies

The required Python packages are listed in `requirements.txt`. Install them using pip:

```bash
pip install -r requirements.txt
```

This installs the following packages:
- `mujoco_py`: Python bindings for MuJoCo
- `numpy`: For numerical operations
- `simple_pid`: For PID controllers
- `termcolor`: For colored terminal output
- `ikpy`: For inverse kinematics
- `pyquaternion`: For quaternion operations
- `opencv-python`: For image processing
- `matplotlib`: For plotting
- `gym`: For reinforcement learning environments

Sources: [requirements.txt:1-9](), [README.md:53-55]()

## 5. Installing the Gym Environment Package

The repository includes a custom Gym environment package that needs to be installed:

```bash
pip install -e .
```

This command installs the `gym_grasper` package in development mode, registering the `Grasper-v0` environment with Gym.

Sources: [setup.py:1-7](), [gym_grasper/__init__.py:1-7]()

## 6. Verifying the Installation

To verify that your setup is working correctly:

1. Run one of the example scripts:
   ```bash
   python example.py
   ```

2. The first time you run a script that uses the `MJ_Controller` class, additional setup might occur, which can take a few moments.

3. If the script runs without errors and displays a MuJoCo simulation window, your setup is complete.

Sources: [README.md:55-56]()

## Setup Process Overview

```mermaid
graph TD
    A["Install MuJoCo"] --> B["Activate MuJoCo License"]
    B --> C["Clone Repository"]
    C --> D["Create Virtual Environment (Optional)"]
    D --> E["pip install -r requirements.txt"]
    E --> F["pip install -e ."]
    F --> G["Run example.py"]
    G --> H["Setup Complete"]
```

Sources: [README.md:39-56]()

## Components and Dependencies

```mermaid
graph TD
    A["MuJoCo Physics Engine"] --> B["mujoco_py Python Bindings"]
    B --> C["MJ_Controller Class"]
    C --> D["GraspEnv Gym Environment"]
    
    E["requirements.txt"] -->|"installs"| F["Python Dependencies"]
    F --> B
    F --> C
    
    G["setup.py"] -->|"installs"| H["gym_grasper Package"]
    H -->|"registers"| I["Grasper-v0"]
    I -->|"implements"| D
```

Sources: [requirements.txt:1-9](), [setup.py:1-7](), [gym_grasper/__init__.py:1-7](), [gym_grasper/envs/__init__.py:1-2]()

## Package and Registration Flow

```mermaid
graph TD
    A["setup.py"] -->|"defines"| B["gym_grasper"]
    B --> C["gym_grasper/__init__.py"]
    C -->|"register"| D["Gym Registry"]
    
    B --> E["gym_grasper/envs/__init__.py"]
    E -->|"imports"| F["GraspEnv"]
    
    B --> G["gym_grasper/envs/GraspingEnv.py"]
    G -->|"defines"| F
    
    D -->|"entry_point"| F
```

Sources: [setup.py:1-7](), [gym_grasper/__init__.py:1-7](), [gym_grasper/envs/__init__.py:1-2](), [gym_grasper/version.py:1-3]()

## 7. Troubleshooting Common Issues

### MuJoCo-related Issues
- **Missing license file**: Ensure the license file is in the correct location.
- **MuJoCo version mismatch**: Verify you have the version compatible with mujoco_py.

### Python Package Issues
- **Compilation errors with mujoco_py**: Make sure you have the necessary build tools installed.
- **ImportError for any package**: Try reinstalling the specific package.

### Gym Environment Issues
- **Environment not found**: Ensure the `gym_grasper` package is properly installed.
- **Controller initialization failure**: Check MuJoCo installation and paths.

## What This Setup Provides

After completing the setup, you will have:

1. **A Gym-compatible Grasping Environment**: The `Grasper-v0` environment provides a reinforcement learning interface for robotic grasping tasks.

2. **MuJoCo Robot Controller**: The `MJ_Controller` class offers methods for controlling the UR5 robot arm and gripper in MuJoCo simulation.

3. **Example Scripts**: The repository includes example scripts that demonstrate the use of the environment and controller.

4. **Reinforcement Learning Components**: Implementations of RL agents for training on the grasping task.

This environment is designed for:
- Training reinforcement learning agents to perform pick and place tasks
- Experimenting with vision-based robotic control
- Testing grasping strategies in a simulated environment before deploying to real robots

Sources: [README.md:3-7](), [README.md:23-35](), [README.md:62-73]()

---

# Page: Grasping Environment

# Grasping Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gym_grasper/envs/GraspingEnv.py](gym_grasper/envs/GraspingEnv.py)

</details>



## Purpose and Scope

The Grasping Environment provides a reinforcement learning compatible interface for training agents to perform robotic pick and place tasks using visual observations. This page documents the `GraspEnv` class, which is a custom Gym environment that handles the observation-action loop, reward calculation, and interaction with the MuJoCo physics simulation through the MJ_Controller. For information about the low-level control mechanisms, see [MuJoCo Controller](#3.1).

## Overview

The Grasping Environment is the bridge between reinforcement learning agents and the simulated robotic arm. It provides an interface consistent with OpenAI Gym standards while abstracting the complexities of robotic control.

```mermaid
graph TD
    subgraph "GraspEnv Class Components"
        Init["__init__()"]
        Step["step()"]
        Reset["reset_model()"]
        GetObs["get_observation()"]
        MoveGrasp["move_and_grasp()"]
        ActionSpace["_set_action_space()"]
    end

    subgraph "External Components"
        Agent["RL Agent"]
        MJController["MJ_Controller"]
        MuJocoSim["MuJoCo Simulation"]
    end

    Agent --"action (pixel coordinates + rotation)"--> Step
    Step --"move robot to grasp position"--> MoveGrasp
    MoveGrasp --"control commands"--> MJController
    MJController --"low-level control"--> MuJocoSim
    MuJocoSim --"simulation state"--> MJController
    Step --"request observation"--> GetObs
    GetObs --"capture camera images"--> MJController
    Reset --"reset simulation state"--> MuJocoSim
    Reset --"request initial observation"--> GetObs
    Step --"observation, reward, done, info"--> Agent
    Init --"initialize"--> ActionSpace
    Init --"create controller"--> MJController
```

Sources: [gym_grasper/envs/GraspingEnv.py:24-57](gym_grasper/envs/GraspingEnv.py:24-57)

## Environment Configuration

The Grasping Environment can be configured with various parameters to suit different experimental needs.

### Initialization Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `file` | XML model file path for MuJoCo simulation | `/UR5+gripper/UR5gripper_2_finger_many_objects.xml` |
| `image_width` | Width of observation images (pixels) | 200 |
| `image_height` | Height of observation images (pixels) | 200 |
| `show_obs` | Whether to display observations in a window | True |
| `demo` | Run in demo mode (affects waiting times) | False |
| `render` | Whether to render the simulation | False |

The `file` parameter specifies which MuJoCo XML model to load, determining the robot configuration and objects present in the scene. The image dimensions affect both the observation space and the precision of the action space.

Sources: [gym_grasper/envs/GraspingEnv.py:28-37](gym_grasper/envs/GraspingEnv.py:28-37)

## Observation Space

The environment provides RGB-D (color + depth) observations representing a top-down view of the workspace.

```mermaid
graph LR
    subgraph "Observation Dictionary"
        RGB["rgb: [height, width, 3]<br>RGB image array"]
        Depth["depth: [height, width]<br>Depth image array in meters"]
    end

    GetObs["get_observation()"] --"captures images"--> Controller["controller.get_image_data()"]
    Controller --"returns raw images"--> Process["Process images"]
    Process --"rgb and depth values"--> RGB
    Process --"processed depth values"--> Depth
    RGB --"combined into observation"--> ObsDict["Observation Dictionary"]
    Depth --"combined into observation"--> ObsDict
```

The observation is a dictionary with two keys:
- `rgb`: A numpy array of shape `(image_height, image_width, 3)` containing RGB pixel values
- `depth`: A numpy array of shape `(image_height, image_width)` containing depth values in meters

The depth values are converted from normalized MuJoCo depth values to meters using the `depth_2_meters` method of the MJ_Controller.

Sources: [gym_grasper/envs/GraspingEnv.py:389-406](gym_grasper/envs/GraspingEnv.py:389-406)

## Action Space

The environment supports two types of action spaces:

1. **Discrete Action Space**: A single integer representing a pixel coordinate in the observation image.
   - Size: `image_width * image_height` (e.g., 40,000 for 200×200 images)
   - The integer is converted to x-y coordinates using modulo and division operations

2. **Multidiscrete Action Space**: A tuple of two values:
   - First value: Pixel coordinate (as in the discrete case)
   - Second value: Rotation angle selection from the predefined set: 0°, 30°, 60°, 90°, -30°, -60°

The action space is set using the `_set_action_space` method:

```mermaid
graph TD
    subgraph "Action Space Configuration"
        ActionSpace["_set_action_space()"]
        DiscreteAS["spaces.Discrete<br>(width * height)"]
        MultiDiscreteAS["spaces.MultiDiscrete<br>([width * height, num_rotations])"]
    end

    ActionSpace --"if action_space_type == 'discrete'"--> DiscreteAS
    ActionSpace --"if action_space_type == 'multidiscrete'"--> MultiDiscreteAS
    
    subgraph "Step Method Processing"
        Action["Agent Action"]
        ProcessDiscrete["x = action % width<br>y = action // width"]
        ProcessMulti["x = action[0] % width<br>y = action[0] // width<br>rotation = action[1]"]
        WorldCoords["Convert to World Coordinates<br>pixel_2_world(x, y, depth)"]
    end
    
    Action --"if discrete"--> ProcessDiscrete
    Action --"if multidiscrete"--> ProcessMulti
    ProcessDiscrete --"get x,y coordinates"--> WorldCoords
    ProcessMulti --"get x,y coordinates and rotation"--> WorldCoords
```

Sources: [gym_grasper/envs/GraspingEnv.py:158-167](gym_grasper/envs/GraspingEnv.py:158-167), [gym_grasper/envs/GraspingEnv.py:90-97](gym_grasper/envs/GraspingEnv.py:90-97)

## Reward Structure

The Grasping Environment uses a binary reward structure:

- **0**: Given when the grasp attempt fails (no object is successfully grasped and lifted)
- **1**: Given when the grasp attempt succeeds (an object is successfully grasped and lifted)

The success of a grasp is determined by checking if an object remains between the gripper fingers after executing the grasp sequence and moving to the drop location.

Sources: [gym_grasper/envs/GraspingEnv.py:142-142](gym_grasper/envs/GraspingEnv.py:142-142), [gym_grasper/envs/GraspingEnv.py:323-327](gym_grasper/envs/GraspingEnv.py:323-327)

## Core Functionality

### Step Method Workflow

The `step` method is the central function of the environment that processes actions and returns the next observation, reward, done flag, and information dictionary.

```mermaid
flowchart TD
    Start["step(action)"] --> CheckInit{"Is environment<br>initialized?"}
    CheckInit --"No"--> ReturnZeros["Return zero observation<br>and reward"]
    CheckInit --"Yes"--> ProcessAction["Process action into<br>pixel coordinates and rotation"]
    ProcessAction --> GetDepth["Get depth value at<br>selected pixel"]
    GetDepth --> PixelToWorld["Convert pixel to<br>world coordinates"]
    PixelToWorld --> CheckDepth{"Check if depth<br>value is valid"}
    CheckDepth --"Invalid"--> ReturnZero["Return 0 reward"]
    CheckDepth --"Valid"--> MoveGrasp["Execute move_and_grasp<br>with coordinates and rotation"]
    MoveGrasp --> CheckGrasp{"Was grasp<br>successful?"}
    CheckGrasp --"Yes"--> ReturnOne["Return 1 reward"]
    CheckGrasp --"No"--> ReturnZeroR["Return 0 reward"]
    ReturnOne --> GetNewObs["Get new observation"]
    ReturnZeroR --> GetNewObs
    ReturnZero --> GetNewObs
    GetNewObs --> Return["Return observation,<br>reward, done, info"]
```

The step method:
1. Processes the action into pixel coordinates (and rotation if multidiscrete)
2. Extracts the depth value at the selected pixel
3. Converts the pixel coordinates to world coordinates
4. Checks if the depth value is valid for grasping
5. Executes the move and grasp sequence with the specified coordinates and rotation
6. Determines if the grasp was successful
7. Returns the new observation, reward, done flag, and info dictionary

Sources: [gym_grasper/envs/GraspingEnv.py:62-156](gym_grasper/envs/GraspingEnv.py:62-156)

### Move and Grasp Procedure

The `move_and_grasp` method implements the full grasping sequence:

```mermaid
flowchart TD
    Start["move_and_grasp(coordinates, rotation)"] --> MoveAbove["Move above target<br>coordinates_1 = [x, y, 1.1]"]
    MoveAbove --"Success"--> RotateGripper["Rotate gripper to<br>specified angle"]
    MoveAbove --"Failure"--> MoveCenter["Move to center position<br>[0.0, -0.6, 1.1]"]
    MoveCenter --> RotateGripper
    RotateGripper --> OpenGripper["Open gripper halfway"]
    OpenGripper --> MoveToGrasp["Move to grasp height<br>z = max(TABLE_HEIGHT, z - 0.01)"]
    MoveToGrasp --"Success"--> Wait["Stay for 100 steps"]
    MoveToGrasp --"Failure"--> SetGraspFail["Set grasp_result = False"]
    Wait --> CloseGripper["Close gripper (grasp)"]
    CloseGripper --> MoveBackCenter["Move back to center<br>[0.0, -0.6, 1.1]"]
    SetGraspFail --> MoveBackCenter
    MoveBackCenter --> MoveToDrop["Move to drop position<br>[0.6, 0.0, 1.15]"]
    MoveToDrop --> CheckGrasp{"Check if object<br>in gripper"}
    CheckGrasp --"Object present"--> SetGraspSuccess["Set grasped_something = True"]
    CheckGrasp --"No object"--> SetGraspFailure["Set grasped_something = False"]
    SetGraspSuccess --> OpenGripperAgain["Open gripper"]
    SetGraspFailure --> OpenGripperAgain
    OpenGripperAgain --> RotateBack["Rotate back to 0 degrees"]
    RotateBack --> Return["Return grasped_something"]
```

This method executes a complete pick and place sequence:
1. Move above the target position
2. Rotate the gripper to the specified angle
3. Open the gripper halfway
4. Move down to the grasping height
5. Attempt to grasp by closing the gripper
6. Move to the center and then to the drop position
7. Check if an object was successfully grasped
8. Open the gripper to release the object (if any)
9. Return the gripper to its default rotation

Sources: [gym_grasper/envs/GraspingEnv.py:205-386](gym_grasper/envs/GraspingEnv.py:205-386)

### Reset Method

The `reset_model` method resets the environment to a new episode state:

1. Sets the robot arm to a default position (typically up and away from the workspace)
2. Randomizes the positions of objects in the workspace
3. Simulates physics for a number of steps to let objects settle
4. Returns an initial observation

Objects are placed at random positions on the table with random orientations to create varied training scenarios.

Sources: [gym_grasper/envs/GraspingEnv.py:408-477](gym_grasper/envs/GraspingEnv.py:408-477)

## Integration with MJ_Controller

The Grasping Environment relies on the MJ_Controller for all low-level robot control and image processing. The controller is initialized in the environment's constructor and provides methods for:

- Moving the end effector to specific positions
- Performing inverse kinematics
- Opening and closing the gripper
- Capturing RGB-D images from the virtual camera
- Converting between pixel coordinates and world coordinates

The environment provides a high-level interface to these functions, handling the decision-making logic about when and how to use them based on the agent's actions.

```mermaid
graph TD
    subgraph "GraspEnv"
        Step["step()"]
        MoveGrasp["move_and_grasp()"]
        GetObs["get_observation()"]
        Reset["reset_model()"]
    end

    subgraph "MJ_Controller"
        MoveEE["move_ee()"]
        IK["ik()"]
        GraspMethod["grasp()"]
        OpenGripper["open_gripper()"]
        GetImage["get_image_data()"]
        Pixel2World["pixel_2_world()"]
    end

    Step --"uses"--> MoveGrasp
    MoveGrasp --"calls"--> MoveEE
    MoveGrasp --"calls"--> GraspMethod
    MoveGrasp --"calls"--> OpenGripper
    Step --"uses"--> Pixel2World
    GetObs --"calls"--> GetImage
    Reset --"calls"--> MJ_Controller
    MoveEE --"uses"--> IK
```

Sources: [gym_grasper/envs/GraspingEnv.py:51-51](gym_grasper/envs/GraspingEnv.py:51-51), [gym_grasper/envs/GraspingEnv.py:205-386](gym_grasper/envs/GraspingEnv.py:205-386)

## Usage Example

The environment follows the standard Gym interface:

```python
import gym
import gym_grasper  # This registers the custom environment

# Create the environment
env = gym.make('Grasper-v0')

# Reset to get initial observation
observation = env.reset()

# Main interaction loop
for _ in range(episodes):
    action = agent.choose_action(observation)  # Agent provides action
    observation, reward, done, info = env.step(action)  # Environment processes action
    agent.learn(observation, reward, done)  # Agent learns from outcome
```

In this environment:
- The agent receives RGB-D images as observations
- The agent selects a pixel location (and possibly rotation) as its action
- The environment converts this to a real-world grasp attempt
- The agent receives a reward of 1 for successful grasps, 0 otherwise

Sources: [README.md:60-67](README.md:60-67)

## Performance Considerations

The Grasping Environment is computationally intensive due to:

1. Physics simulation with many objects
2. Rendering for RGB-D observations
3. Inverse kinematics calculations
4. Multi-step grasp sequences

For faster training, consider:
- Setting `render=False` during training
- Adjusting image resolution (smaller `image_width` and `image_height`)
- Running multiple environments in parallel for data collection

Sources: [gym_grasper/envs/GraspingEnv.py:47-50](gym_grasper/envs/GraspingEnv.py:47-50), [README.md:74-74](README.md:74-74)

---

# Page: MuJoCo Controller

# MuJoCo Controller

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UR5+gripper/UR5gripper_reacher.xml](UR5+gripper/UR5gripper_reacher.xml)
- [gym_grasper/controller/MujocoController.py](gym_grasper/controller/MujocoController.py)

</details>



The MuJoCo Controller (`MJ_Controller` class) provides low-level control of the UR5 robot arm in the MuJoCo physics simulation. It serves as the critical bridge between high-level reinforcement learning commands from the GraspEnv and the underlying physics engine. This controller handles precise joint movements, inverse kinematics, gripper actions, camera interfacing, and coordinate transformations required for robotic manipulation tasks.

For information about the overall grasping environment that uses this controller, see [Grasping Environment](#3).

## System Architecture

The following diagram illustrates how the MuJoCo Controller fits into the overall system architecture:

```mermaid
graph TD
    subgraph "GraspEnv"
        step["step()"]
        reset["reset_model()"]
        move["move_and_grasp()"]
    end
    
    subgraph "MJ_Controller"
        moveEE["move_ee()"]
        ik["ik()"]
        joint["move_group_to_joint_target()"]
        grasp["grasp()"]
        open["open_gripper()"]
        close["close_gripper()"]
        getImage["get_image_data()"]
        pixel2world["pixel_2_world()"]
        world2pixel["world_2_pixel()"]
    end
    
    subgraph "MuJoCo Physics Engine"
        sim["sim.step()"]
        render["sim.render()"]
        model["mjModel"]
        data["mjData"]
    end
    
    step --> moveEE
    move --> moveEE
    move --> grasp
    moveEE --> ik
    ik --> joint
    grasp --> close
    joint --> sim
    getImage --> render
    
    style MJ_Controller fill:#f9f9f9,stroke:#333
```

Sources: [gym_grasper/controller/MujocoController.py:21-51]()

## Initialization and Configuration

When initialized, the `MJ_Controller` class:

1. Loads the UR5 robot model (unless provided)
2. Sets up MuJoCo simulation and viewer instances
3. Creates control groups for joint management
4. Initializes PID controllers for each joint
5. Configures inverse kinematics for the robot arm

```mermaid
graph TD
    init["__init__()"]
    loadModel["Load UR5 XML Model"]
    setupSim["Create MuJoCo Simulation"]
    createLists["create_lists()"]
    createGroups["Define Joint Groups"]
    ikSetup["Set up IK Chain"]
    
    init --> loadModel
    init --> setupSim
    init --> createLists
    init --> createGroups
    init --> ikSetup
    
    createLists --> pidSetup["Configure PID Controllers"]
```

Sources: [gym_grasper/controller/MujocoController.py:29-51](), [gym_grasper/controller/MujocoController.py:136-254]()

### Control Groups

The controller organizes joints into logical control groups:

```mermaid
graph TD
    allJoints["groups['All'] - All joints"]
    armJoints["groups['Arm'] - Joints 0-4 (Arm only)"]
    gripperJoints["groups['Gripper'] - Joint 6 (Gripper)"]
    
    allJoints --> armJoints
    allJoints --> gripperJoints
```

Sources: [gym_grasper/controller/MujocoController.py:40-42](), [gym_grasper/controller/MujocoController.py:53-77]()

### PID Controller Configuration

Each joint is controlled by a PID controller with specific parameters:

| Joint | P Value | I Value | D Value | Output Limits | Sample Time |
|-------|---------|---------|---------|---------------|-------------|
| Shoulder Pan | 7.0 | 0.0 | 1.1 | (-2, 2) | 0.0001 |
| Shoulder Lift | 10.0 | 0.0 | 1.0 | (-2, 2) | 0.0001 |
| Elbow | 5.0 | 0.0 | 0.5 | (-2, 2) | 0.0001 |
| Wrist 1 | 7.0 | 0.0 | 0.1 | (-1, 1) | 0.0001 |
| Wrist 2 | 5.0 | 0.0 | 0.1 | (-1, 1) | 0.0001 |
| Wrist 3 | 5.0 | 0.0 | 0.1 | (-1, 1) | 0.0001 |
| Gripper | 2.5 | 0.0 | 0.0 | (-1, 1) | 0.0001 |

Sources: [gym_grasper/controller/MujocoController.py:166-236]()

## Joint Control System

The core of the controller is the joint control system, which moves joint groups to target positions:

```mermaid
flowchart TD
    moveGroup["move_group_to_joint_target(group, target, tolerance)"]
    setTarget["Set controller.current_target_joint_values"]
    updatePID["Update PID setpoints"]
    whileLoop["While not reached_target"]
    getCurrentPos["Get current_joint_values"]
    calculatePID["Calculate PID outputs"]
    applyControl["Apply to sim.data.ctrl"]
    checkDelta["Check if max(deltas) < tolerance"]
    simStep["sim.step()"]
    
    moveGroup --> setTarget
    setTarget --> updatePID
    updatePID --> whileLoop
    whileLoop --> getCurrentPos
    getCurrentPos --> calculatePID
    calculatePID --> applyControl
    applyControl --> checkDelta
    checkDelta -->|"No"| simStep
    simStep --> whileLoop
    checkDelta -->|"Yes"| success["Return 'success'"]
```

Sources: [gym_grasper/controller/MujocoController.py:269-393]()

## End-Effector Control and Inverse Kinematics

To move the end-effector to a specific position in 3D space, the controller uses inverse kinematics:

```mermaid
flowchart TD
    moveEE["move_ee(ee_position)"]
    callIK["joint_angles = ik(ee_position)"]
    moveJoint["move_group_to_joint_target('Arm', joint_angles)"]
    
    subgraph "ik(ee_position)"
        worldToBase["Convert world coordinates to base coordinates"]
        solveIK["Use ee_chain.inverse_kinematics()"]
        validateSolution["Check solution error"]
        returnAngles["Return joint angles"]
    end
    
    moveEE --> callIK
    callIK --> worldToBase
    worldToBase --> solveIK
    solveIK --> validateSolution
    validateSolution -->|"Error <= 0.02"| returnAngles
    validateSolution -->|"Error > 0.02"| failIK["Return None"]
    returnAngles --> moveJoint
    failIK --> failMove["Return failure message"]
```

Sources: [gym_grasper/controller/MujocoController.py:446-465](), [gym_grasper/controller/MujocoController.py:467-518]()

## Gripper Control

The controller provides specialized methods for gripper control:

```mermaid
flowchart TD
    openGripper["open_gripper(half=False)"]
    closeGripper["close_gripper()"]
    graspMethod["grasp()"]
    
    openGripper -->|"half=False"| fullOpen["move_group_to_joint_target('Gripper', [0.4])"]
    openGripper -->|"half=True"| halfOpen["move_group_to_joint_target('Gripper', [0.0])"]
    
    closeGripper --> close["move_group_to_joint_target('Gripper', [-0.4])"]
    
    graspMethod --> closeGrip["close_gripper(max_steps=300)"]
    closeGrip --> returnSuccess["Return whether grasp succeeded"]
```

Sources: [gym_grasper/controller/MujocoController.py:408-444]()

## Camera Interface and Coordinate Transformations

The controller provides methods for getting camera images and transforming between pixel and world coordinates:

```mermaid
flowchart TD
    getImage["get_image_data(camera, width, height)"]
    render["sim.render(camera_name, depth=True)"]
    processImages["Process RGB and depth arrays"]
    
    getImage --> render
    render --> processImages
    processImages --> returnImages["Return rgb, depth arrays"]
    
    pixel2world["pixel_2_world(pixel_x, pixel_y, depth)"]
    world2pixel["world_2_pixel(world_coordinate)"]
    createCamData["create_camera_data(width, height, camera)"]
    
    pixel2world -->|"First call"| createCamData
    world2pixel -->|"First call"| createCamData
    
    createCamData --> camMatrix["Calculate camera matrix and parameters"]
    
    pixel2world --> pixelToWorld["Convert pixel coordinates to world space"]
    pixelToWorld --> returnWorld["Return world coordinates"]
    
    world2pixel --> worldToPixel["Convert world coordinates to pixel space"]
    worldToPixel --> returnPixel["Return pixel coordinates"]
```

Sources: [gym_grasper/controller/MujocoController.py:708-740](), [gym_grasper/controller/MujocoController.py:742-805]()

## Diagnostic and Visualization Tools

The controller includes several tools for debugging and visualization:

1. `show_model_info()`: Displays information about bodies, joints, actuators, and their properties
2. `display_current_values()`: Shows the current state of joints and actuators
3. `create_joint_angle_plot()`: Creates plots of joint trajectories during movement
4. `add_marker()`: Adds visual markers to the simulation

Sources: [gym_grasper/controller/MujocoController.py:79-134](), [gym_grasper/controller/MujocoController.py:540-602](), [gym_grasper/controller/MujocoController.py:654-706](), [gym_grasper/controller/MujocoController.py:808-825]()

## Robot Model Structure

The controller interfaces with a UR5 robot model defined in XML:

```mermaid
graph TD
    baseLink["base_link"]
    shoulderLink["shoulder_link"]
    upperArmLink["upper_arm_link"]
    forearmLink["forearm_link"]
    wrist1Link["wrist_1_link"]
    wrist2Link["wrist_2_link"]
    wrist3Link["wrist_3_link"]
    eeLink["ee_link"]
    gripperpalm["gripperpalm"]
    fingerLinks["Finger Links"]
    
    baseLink --> shoulderLink
    shoulderLink --> upperArmLink
    upperArmLink --> forearmLink
    forearmLink --> wrist1Link
    wrist1Link --> wrist2Link
    wrist2Link --> wrist3Link
    wrist3Link --> eeLink
    wrist3Link --> gripperpalm
    gripperpalm --> fingerLinks
```

Sources: [UR5+gripper/UR5gripper_reacher.xml:138-248]()

## Usage Examples

Here are typical usage patterns for the MuJoCo Controller:

```python
# Initialize the controller
controller = MJ_Controller()

# Move the end-effector to a position
controller.move_ee([0.2, -0.1, 0.5])

# Perform a grasp sequence
controller.open_gripper()
controller.move_ee([0.2, -0.1, 0.3])  # Move to object position
success = controller.grasp()           # Try to grasp

# Get camera images
rgb, depth = controller.get_image_data(camera="top_down")

# Convert between coordinate spaces
world_pos = controller.pixel_2_world(100, 100, depth[100, 100])
pixel_x, pixel_y = controller.world_2_pixel([0.2, -0.1, 0.5])
```

## Summary

The MuJoCo Controller (`MJ_Controller` class) provides a comprehensive interface for controlling a UR5 robot with a gripper in MuJoCo simulation. It handles all aspects of robot control necessary for reinforcement learning applications, including joint control, end-effector positioning, gripper actions, and camera interfacing. The PID-based control system ensures smooth and stable movements, while the inverse kinematics solver enables intuitive positioning of the end-effector.

---

# Page: Robot Models

# Robot Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UR5+gripper/UR5gripper_2_finger.xml](UR5+gripper/UR5gripper_2_finger.xml)
- [UR5+gripper/UR5gripper_2_finger_many_objects.xml](UR5+gripper/UR5gripper_2_finger_many_objects.xml)
- [UR5+gripper/UR5gripper_3_finger.xml](UR5+gripper/UR5gripper_3_finger.xml)
- [UR5+gripper/UR5gripper_reacher.xml](UR5+gripper/UR5gripper_reacher.xml)
- [UR5+gripper/UR5gripper_v3.xml](UR5+gripper/UR5gripper_v3.xml)
- [UR5+gripper/objects.xml](UR5+gripper/objects.xml)
- [UR5+gripper/ur5_gripper.urdf](UR5+gripper/ur5_gripper.urdf)
- [media/overlay.png](media/overlay.png)

</details>



This page documents the various MuJoCo XML models of the UR5 robot and gripper configurations used in the MuJoCo_RL_UR5 repository. These models serve as the foundation for the simulation environment in which reinforcement learning agents operate. For information about controlling the robot models through the MuJoCo controller interface, see [MuJoCo Controller](#3.1).

## Overview of Robot Models

The repository includes several XML-based robot model configurations designed for different purposes:

| Model File | Description | Primary Use |
|------------|-------------|-------------|
| UR5gripper_2_finger.xml | UR5 arm with a 2-finger gripper | Standard grasping tasks |
| UR5gripper_2_finger_many_objects.xml | UR5 with 2-finger gripper and multiple objects | Multi-object grasping scenarios |
| UR5gripper_3_finger.xml | UR5 arm with a 3-finger gripper | Complex grasping tasks requiring more fingers |
| UR5gripper_reacher.xml | Simplified UR5 model for reaching tasks | Reaching tasks without grasping |
| ur5_gripper.urdf | URDF representation of the UR5 with gripper | Compatibility with ROS-based systems |

All MuJoCo XML models share similar structural components but differ in their gripper configurations or the objects present in the environment.

Sources: [UR5+gripper/UR5gripper_2_finger.xml](), [UR5+gripper/UR5gripper_2_finger_many_objects.xml](), [UR5+gripper/UR5gripper_3_finger.xml](), [UR5+gripper/UR5gripper_reacher.xml](), [UR5+gripper/ur5_gripper.urdf]()

## Robot Structure

### UR5 Arm Structure

The UR5 robot arm is composed of multiple links connected by revolute joints. The model follows the standard UR5 design with six degrees of freedom.

```mermaid
graph TD
    subgraph "Joint Hierarchy"
        box_link["box_link (Base Platform)"]
        base_link["base_link"]
        shoulder_link["shoulder_link"]
        upper_arm_link["upper_arm_link"]
        forearm_link["forearm_link"]
        wrist_1_link["wrist_1_link"]
        wrist_2_link["wrist_2_link"]
        wrist_3_link["wrist_3_link"]
        ee_link["ee_link (End Effector)"]
        
        box_link --> base_link
        base_link --> |"shoulder_pan_joint"| shoulder_link
        shoulder_link --> |"shoulder_lift_joint"| upper_arm_link
        upper_arm_link --> |"elbow_joint"| forearm_link
        forearm_link --> |"wrist_1_joint"| wrist_1_link
        wrist_1_link --> |"wrist_2_joint"| wrist_2_link
        wrist_2_link --> |"wrist_3_joint"| wrist_3_link
        wrist_3_link --> ee_link
    end
```

Sources: [UR5+gripper/UR5gripper_2_finger.xml:156-185](), [UR5+gripper/ur5_gripper.urdf:41-242]()

### Gripper Configurations

The repository includes models with both 2-finger and 3-finger gripper configurations:

#### 2-Finger Gripper (Robotiq)

```mermaid
graph TD
    subgraph "2-Finger Gripper Structure"
        ee_link["ee_link"]
        robotiq_base["robotiq_85_base_link"]
        left_knuckle["left_inner_knuckle"]
        right_knuckle["right_inner_knuckle"]
        left_finger["left_inner_finger"]
        right_finger["right_inner_finger"]
        
        ee_link --> robotiq_base
        robotiq_base --> |"base_to_lik joint"| left_knuckle
        robotiq_base --> |"base_to_rik joint"| right_knuckle
        left_knuckle --> left_finger
        right_knuckle --> right_finger
    end
```

Sources: [UR5+gripper/UR5gripper_2_finger.xml:186-214]()

#### 3-Finger Gripper (Robotiq S-Model)

The 3-finger gripper adds an additional finger and more complex articulation, allowing for more versatile grasping.

```mermaid
graph TD
    subgraph "3-Finger Gripper Structure"
        tool0["tool0"]
        gripperpalm["gripperpalm"]
        finger1_link0["gripperfinger_1_link_0"]
        finger2_link0["gripperfinger_2_link_0"]
        middle_link0["gripperfinger_middle_link_0"]
        finger1_link1["gripperfinger_1_link_1"]
        finger2_link1["gripperfinger_2_link_1"]
        middle_link1["gripperfinger_middle_link_1"]
        
        tool0 --> gripperpalm
        gripperpalm --> finger1_link0
        gripperpalm --> finger2_link0
        gripperpalm --> middle_link0
        finger1_link0 --> |"joint_1"| finger1_link1
        finger2_link0 --> |"joint_1"| finger2_link1
        middle_link0 --> |"joint_1"| middle_link1
    end
```

Sources: [UR5+gripper/UR5gripper_3_finger.xml:179-197]()

## Environment Components

The robot models include several environmental elements that support the reinforcement learning tasks:

```mermaid
graph TD
    subgraph "Environment Components"
        floor["floor (base plane)"]
        box_link["box_link (Robot Platform)"]
        pick_box["pick_box (Source Container)"]
        drop_box["drop_box (Target Container)"]
        objects["objects (Graspable Items)"]
        
        floor --> box_link
        floor --> pick_box
        floor --> drop_box
        pick_box --> objects
    end
```

Sources: [UR5+gripper/UR5gripper_2_finger.xml:117-144](), [UR5+gripper/UR5gripper_2_finger_many_objects.xml:119-144]()

## Object Models

The repository includes a variety of objects for the robot to interact with, defined in the `objects.xml` file. These include:

| Object Type | Count | Size Range | Properties |
|-------------|-------|------------|------------|
| Spheres | 10 | 0.02-0.03m | Various colors, free joint movement |
| Boxes | 10 | 0.015-0.025m | Various colors and dimensions |
| Cylinders | 10 | 0.015-0.025m radius, 0.035-0.05m height | Various colors |
| Capsules | 10 | 0.015-0.025m radius, 0.04-0.05m height | Various colors |

Each object has a free joint that allows it to move dynamically in the simulation when interacted with by the robot.

Sources: [UR5+gripper/objects.xml:1-171]()

## Joint Configuration and Limits

The UR5 robot arm has six revolute joints with specific limits:

| Joint Name | Axis | Range (rad) | Class | Damping |
|------------|------|-------------|-------|---------|
| shoulder_pan_joint | [0,0,1] | -3.14159 to 3.14159 | UR5 | 65 |
| shoulder_lift_joint | [0,1,0] | -3.14159 to 0 | UR5 | 65 |
| elbow_joint | [0,1,0] | -3.14159 to 3.14159 | UR5 | 65 |
| wrist_1_joint | [0,1,0] | -3.14159 to 3.14159 | UR5e | 45 |
| wrist_2_joint | [0,0,1] | -3.14159 to 3.14159 | UR5e | 45 |
| wrist_3_joint | [0,1,0] | -3.14159 to 3.14159 | UR5e | 45 |

The gripper joints have different properties depending on the gripper model:

**2-Finger Gripper Joints:**
- base_to_lik: Range -1 to 1 rad, damping 5
- base_to_rik: Range -1 to 1 rad, damping 5
- These joints are coupled through an equality constraint

Sources: [UR5+gripper/UR5gripper_2_finger.xml:163-182](), [UR5+gripper/UR5gripper_2_finger.xml:195-208](), [UR5+gripper/UR5gripper_2_finger.xml:30-39]()

## Actuator Configuration

The model includes actuators for controlling the robot arm and gripper:

```mermaid
graph TD
    subgraph "Actuator System"
        shoulder_pan["shoulder_pan_T"]
        shoulder_lift["shoulder_lift_T"]
        elbow["forearm_T"]
        wrist_1["wrist_1_T"]
        wrist_2["wrist_2_T"]
        wrist_3["wrist_3_T"]
        gripper["gripper_motor"]
        
        shoulder_pan --> |"controls"| shoulder_pan_joint[("shoulder_pan_joint")]
        shoulder_lift --> |"controls"| shoulder_lift_joint[("shoulder_lift_joint")]
        elbow --> |"controls"| elbow_joint[("elbow_joint")]
        wrist_1 --> |"controls"| wrist_1_joint[("wrist_1_joint")]
        wrist_2 --> |"controls"| wrist_2_joint[("wrist_2_joint")]
        wrist_3 --> |"controls"| wrist_3_joint[("wrist_3_joint")]
        gripper --> |"controls"| gripper_joint[("base_to_lik")]
    end
```

Each actuator has control limits and gear ratios to simulate the actual robot's capabilities:

| Actuator Name | Control Range | Gear Ratio | Joint Controlled |
|---------------|---------------|------------|------------------|
| shoulder_pan_T | -2 to 2 | 101 | shoulder_pan_joint |
| shoulder_lift_T | -2 to 2 | 101 | shoulder_lift_joint |
| forearm_T | -2 to 2 | 101 | elbow_joint |
| wrist_1_T | -1 to 1 | 101 | wrist_1_joint |
| wrist_2_T | -1 to 1 | 101 | wrist_2_joint |
| wrist_3_T | -1 to 1 | 101 | wrist_3_joint |
| gripper_motor | -1 to 1 | 101 | base_to_lik |

Sources: [UR5+gripper/UR5gripper_2_finger.xml:347-358]()

## Camera Configurations

The models include several predefined camera viewpoints for visualization:

| Camera Name | Mode | Target | Position | Orientation |
|-------------|------|--------|----------|-------------|
| main1 | fixed | ee_link | [2, 2, 2.7] | axisangle [2, 2, -2, 1] |
| top_down | fixed | ee_link | [0, -0.6, 2.0] | axisangle [2, 2, 2, 0] |
| side | fixed | ee_link | [0.8, -0.6, 1.0] | quat [0.5, 0.5, 0.5, 0.5] |

Sources: [UR5+gripper/UR5gripper_2_finger.xml:110-115]()

## Integration with Reinforcement Learning

The robot models form the foundation of the simulation environment used for reinforcement learning. Key aspects that facilitate this integration include:

1. **Observation Data**: The model includes camera definitions that provide visual data to the reinforcement learning agents.

2. **Action Space**: The actuators defined in the model correspond to the action space of the reinforcement learning environment.

3. **Object Interaction**: The contact physics and object definitions enable realistic grasping scenarios for training.

4. **Task Definition**: The pick and drop boxes establish a clear task structure for reinforcement learning algorithms.

The MuJoCo Controller (`MJ_Controller` class) acts as an intermediary between the reinforcement learning algorithms and these robot models, translating high-level commands into the low-level joint controls defined in the model files.

## Using the Models

To use these robot models, you need to:

1. Load the appropriate XML file based on your task requirements:
   - For standard grasping: `UR5gripper_2_finger.xml`
   - For multi-object scenarios: `UR5gripper_2_finger_many_objects.xml`
   - For complex grasping: `UR5gripper_3_finger.xml`
   - For reaching tasks: `UR5gripper_reacher.xml`

2. The model files are loaded by the MuJoCo Controller, which provides methods for controlling the robot and retrieving state information.

3. Customization can be achieved by modifying the XML files to change robot parameters, environment layout, or object properties.

The `MJ_Controller` class takes a path to the model file as input and handles the loading and initialization of the simulation environment.

Sources: [UR5+gripper/UR5gripper_2_finger.xml](), [UR5+gripper/UR5gripper_2_finger_many_objects.xml](), [UR5+gripper/UR5gripper_3_finger.xml](), [UR5+gripper/UR5gripper_reacher.xml]()

---

# Page: Neural Network Architecture

# Neural Network Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Modules.py](Modules.py)

</details>



This document details the neural network architectures used for reinforcement learning in the MuJoCo_RL_UR5 robotic grasping system. It covers the core network designs, their components, and how they're structured to process visual input and determine optimal grasping actions.

For information about how these networks are used within specific reinforcement learning agents, see [Reinforcement Learning Agents](#5).

## 1. Architecture Overview

The system employs a specialized neural network architecture inspired by ResNet, adapted specifically for visual-based robotic grasping. The architecture follows a modular design with two main components:

1. **Perception Module**: Processes RGB-D images to extract high-level visual features
2. **Grasping Module**: Transforms these features into action predictions (pixel coordinates and rotation)

```mermaid
flowchart TD
    subgraph "Neural Network Architecture"
        Input["Input: RGB-D Image<br>(4 channels)"] --> PM["Perception_Module"]
        PM --> GM["Grasping_Module"]
        GM --> Output["Output: Action Map<br>(pixel coordinates + rotation)"]
    end
    
    style Input fill:white,stroke:black
    style Output fill:white,stroke:black
    style PM fill:white,stroke:black
    style GM fill:white,stroke:black
```

The architecture has three main variants, each serving different purposes within the reinforcement learning system:

| Network Variant | Purpose | Output Type |
|----------------|---------|-------------|
| `RESNET()` | Standard Q-Network | Sigmoid activation (0-1 values) |
| `POLICY_RESNET()` | Policy network | Raw values (no activation) |
| `MULTIDISCRETE_RESNET(n)` | Multi-discrete action space | Multiple action channels |

Sources: [Modules.py:300-311]()

## 2. Perception Module

The Perception Module is responsible for extracting meaningful features from the input RGB-D images. It progressively reduces spatial dimensions while increasing the feature channels, effectively compressing the visual information into a rich feature representation.

```mermaid
flowchart LR
    Input["RGB-D<br>Input"] --> C1["Conv 3×3<br>(4→64)"]
    C1 --> MP1["MaxPool<br>3×3"]
    MP1 --> RB1["ResBlock<br>(64→128)"]
    RB1 --> MP2["MaxPool<br>3×3"]
    MP2 --> RB2["ResBlock<br>(128→256)"]
    RB2 --> RB3["ResBlock<br>(256→512)"]
    RB3 --> Output["Feature Map<br>(512 channels)"]
    
    style Input fill:white,stroke:black
    style Output fill:white,stroke:black
```

### Implementation Details

The Perception Module consists of:
- An initial 3×3 convolutional layer that expands the 4-channel input (RGB-D) to 64 feature channels
- Max pooling layers to reduce spatial dimensions
- Three residual blocks that progressively increase the feature depth from 64 to 512 channels

Sources: [Modules.py:159-193]()

## 3. Grasping Module

The Grasping Module transforms the feature representation from the Perception Module into action predictions. It expands the spatial dimensions back to a resolution suitable for pixel-wise prediction while reducing the feature depth.

### Standard Grasping Module

```mermaid
flowchart LR
    Input["Feature Map<br>(512 channels)"] --> RB1["ResBlock<br>(512→256)"]
    RB1 --> RB2["ResBlock<br>(256→128)"]
    RB2 --> UP1["Upsample<br>(2×)"]
    UP1 --> RB3["ResBlock<br>(128→64)"]
    RB3 --> UP2["Upsample<br>(2×)"]
    UP2 --> C1["Conv 1×1<br>(64→1)"]
    C1 --> SIG["Sigmoid<br>(optional)"]
    SIG --> Output["Action Map<br>(1 channel)"]
    
    style Input fill:white,stroke:black
    style Output fill:white,stroke:black
```

This module takes the dense feature representation (512 channels) and:
- Gradually reduces feature depth through residual blocks
- Increases spatial dimensions with bilinear upsampling
- Produces a single-channel output map that represents grasp quality scores for each pixel
- Optionally applies sigmoid activation to constrain values between 0 and 1

Sources: [Modules.py:196-240]()

### Multi-Discrete Grasping Module

The multi-discrete variant is similar to the standard module but produces multiple output channels to handle discrete action spaces for different grasp parameters:

```mermaid
flowchart LR
    Input["Feature Map<br>(512 channels)"] --> RB1["ResBlock<br>(512→256)"]
    RB1 --> RB2["ResBlock<br>(256→128)"]
    RB2 --> UP1["Upsample<br>(2×)"]
    UP1 --> RB3["ResBlock<br>(128→64)"]
    RB3 --> UP2["Upsample<br>(2×)"]
    UP2 --> C1["Conv 1×1<br>(64→N)"]
    C1 --> SIG["Sigmoid<br>(optional)"]
    SIG --> Output["Action Maps<br>(N channels)"]
    
    style Input fill:white,stroke:black
    style Output fill:white,stroke:black
```

The key difference is that the final convolutional layer outputs N channels instead of 1, where N corresponds to the number of discrete action dimensions (e.g., different rotation angles).

Sources: [Modules.py:243-298]()

## 4. Residual Block Implementation

Both the Perception and Grasping Modules utilize residual blocks based on the ResNet architecture. These blocks help with training deeper networks by allowing gradient flow through skip connections.

```mermaid
flowchart LR
    Input["Input"] --> |"Main Path"| C1["Conv 3×3"]
    C1 --> BN1["BatchNorm"]
    BN1 --> RELU1["ReLU"]
    RELU1 --> C2["Conv 3×3"]
    C2 --> BN2["BatchNorm"]
    
    Input --> |"Skip Path"| SKP{"inplanes != planes?"}
    SKP -->|"Yes"| C3["Conv 1×1"]
    SKP -->|"No"| ID["Identity"]
    
    C3 --> ADD["Addition"]
    ID --> ADD
    BN2 --> ADD
    
    ADD --> RELU2["ReLU"]
    RELU2 --> Output["Output"]
    
    style Input fill:white,stroke:black
    style Output fill:white,stroke:black
```

Each BasicBlock consists of:
- Two 3×3 convolutional layers with batch normalization and ReLU activation
- A skip connection that either passes the input directly or transforms it with a 1×1 convolution when the number of channels changes
- Addition of the main path and skip path followed by ReLU activation

Sources: [Modules.py:92-142](), [Modules.py:145-156]()

## 5. Network Variants and Factory Functions

The codebase provides three factory functions that assemble complete networks from the modular components:

### Relationship to Code Components

```mermaid
classDiagram
    class Perception_Module {
        +C1: Conv2d(4, 64)
        +MP1: MaxPool2d
        +RB1: BasicBlock(64, 128)
        +MP2: MaxPool2d
        +RB2: BasicBlock(128, 256)
        +RB3: BasicBlock(256, 512)
        +forward(x, verbose)
    }
    
    class Grasping_Module {
        +RB1: BasicBlock(512, 256)
        +RB2: BasicBlock(256, 128)
        +UP1: UpsamplingBilinear2d
        +RB3: BasicBlock(128, 64)
        +UP2: UpsamplingBilinear2d
        +C1: Conv2d(64, 1)
        +forward(x, verbose)
    }
    
    class Grasping_Module_multidiscrete {
        +RB1: BasicBlock(512, 256)
        +RB2: BasicBlock(256, 128)
        +UP1: UpsamplingBilinear2d
        +RB3: BasicBlock(128, 64)
        +UP2: UpsamplingBilinear2d
        +C1: Conv2d(64, act_dim_2)
        +forward(x, verbose)
    }
    
    class FactoryFunctions {
        +RESNET()
        +POLICY_RESNET()
        +MULTIDISCRETE_RESNET(n)
    }
    
    FactoryFunctions --> Perception_Module : uses
    FactoryFunctions --> Grasping_Module : uses
    FactoryFunctions --> Grasping_Module_multidiscrete : uses
```

The factory functions provide a convenient way to instantiate complete network architectures:

1. **RESNET()**: Creates a network with sigmoid activation for Q-learning
   ```python
   def RESNET():
       return nn.Sequential(Perception_Module(), Grasping_Module())
   ```

2. **POLICY_RESNET()**: Creates a network without sigmoid activation for policy gradient methods
   ```python
   def POLICY_RESNET():
       return nn.Sequential(Perception_Module(), Grasping_Module(output_activation=None))
   ```

3. **MULTIDISCRETE_RESNET(n)**: Creates a network with multiple output channels for multi-discrete action spaces
   ```python
   def MULTIDISCRETE_RESNET(number_actions_dim_2):
       return nn.Sequential(
           Perception_Module(), 
           Grasping_Module_multidiscrete(act_dim_2=number_actions_dim_2)
       )
   ```

Sources: [Modules.py:300-311]()

## 6. Processing Pipeline

The neural networks in this system transform a 4-channel RGB-D image into action predictions through a series of data transformations:

```mermaid
flowchart TD
    Input["RGB-D Image<br>(H×W×4)"] --> Norm["Normalize<br>(Transform_Image)"]
    Norm --> PM["Perception_Module"]
    PM --> FM["Feature Map<br>(H/4×W/4×512)"]
    FM --> GM["Grasping_Module"]
    GM --> Out["Action Map<br>(H×W×N)"]
    Out --> Act["Action Selection<br>(argmax or sampling)"]
    Act --> XYR["(x, y, rotation)<br>coordinates"]
    
    style Input fill:white,stroke:black
    style XYR fill:white,stroke:black
```

The full pipeline includes:
1. Image normalization using precalculated means and standard deviations
2. Feature extraction by the Perception Module
3. Action prediction by the Grasping Module
4. Action selection based on the predicted quality map

Sources: [Modules.py:16-17](), [Modules.py:20-25]()

## 7. Network Parameters and Size

The neural network architecture is relatively lightweight for a vision-based system but still contains millions of parameters. The `count_parameters` utility function provides a breakdown of parameters per module:

```python
def count_parameters(model):
    table = PrettyTable(["Modules", "Parameters"])
    total_params = 0
    for name, parameter in model.named_parameters():
        if not parameter.requires_grad:
            continue
        param = parameter.numel()
        table.add_row([name, param])
        total_params += param
    print(table)
    print(f"Total Trainable Params: {total_params} ({total_params/1000000:.2f}M)")
```

A typical RESNET() model contains approximately 6-8 million trainable parameters, with most parameters concentrated in the residual blocks of the Perception Module.

Sources: [Modules.py:314-324]()

## 8. Relationship with RL Agents

These neural network architectures serve as function approximators within the reinforcement learning agents. The specific network variant used depends on the RL algorithm:

| Agent Type | Network Used | Purpose |
|------------|--------------|---------|
| DQN Agent | RESNET() | Approximates Q-values for state-action pairs |
| REINFORCE Agent | POLICY_RESNET() | Represents policy for selecting actions |
| Multidiscrete Agent | MULTIDISCRETE_RESNET(n) | Handles multiple discrete action dimensions |

For more details on how these networks are integrated into the respective RL agents, see [Reinforcement Learning Agents](#5).

Sources: [Modules.py:300-311]()

---

# Page: Reinforcement Learning Agents

# Reinforcement Learning Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



## Purpose

This page provides an overview of the reinforcement learning (RL) agents implemented in the MuJoCo_RL_UR5 repository. These agents are designed to learn robotic pick and place tasks using purely visual observations in a simulated environment. For detailed explanations of specific agents, see [DQN Grasping Agent](#5.1), and for practical usage instructions, see [Using the Agents](#5.2).

## Agent Architecture Overview

The repository implements several types of reinforcement learning agents to tackle the challenging grasping task. The agents share a common approach of processing RGB-D image data to make grasping decisions but differ in their action space representation and learning algorithms.

```mermaid
graph TD
    subgraph "Agent Types"
        DQN["DQN_Agent"]
        REINFORCE["REINFORCE_Agent"]
        Multidiscrete["Multidiscrete_Agent"]
    end

    subgraph "Common Components"
        ReplayBuffer["ReplayBuffer"]
        EpsilonGreedy["epsilon_greedy"]
        Transform["transform_observation"]
    end

    subgraph "Neural Networks"
        RESNET["RESNET"]
        MULTIDISCRETE_RESNET["MULTIDISCRETE_RESNET"]
    end

    subgraph "Environment Interface"
        GraspEnv["GraspEnv"]
        Observation["RGB-D Images (200x200)"]
        Action["Pixel Coordinates + Rotation"]
        Reward["Binary Reward (0/1)"]
    end

    GraspEnv --> Observation
    Observation --> Transform
    Transform --> RESNET
    Transform --> MULTIDISCRETE_RESNET
    RESNET --> DQN
    RESNET --> REINFORCE
    MULTIDISCRETE_RESNET --> Multidiscrete
    
    DQN --> Action
    REINFORCE --> Action
    Multidiscrete --> Action
    Action --> GraspEnv
    GraspEnv --> Reward
    Reward --> ReplayBuffer
    ReplayBuffer --> DQN
    
    DQN --> EpsilonGreedy
    Multidiscrete --> EpsilonGreedy
```

Sources: README.md

## Key Agent Types

The repository implements three main types of reinforcement learning agents:

| Agent Type | Action Space | Learning Algorithm | Network Architecture |
|------------|--------------|-------------------|---------------------|
| DQN | Discrete pixel selection | Deep Q-Learning with experience replay | RESNET |
| REINFORCE | Discrete pixel selection | Policy gradient with REINFORCE algorithm | RESNET |
| Multidiscrete | Discrete pixel selection + discrete rotation | Deep Q-Learning with factorized action space | MULTIDISCRETE_RESNET |

### DQN Agent

The Deep Q-Network (DQN) agent treats the grasping problem as a value-based reinforcement learning task. It learns to predict the expected reward (grasp success probability) for each possible pixel location in the image.

Key characteristics:
- Uses experience replay to break correlations between consecutive samples
- Employs epsilon-greedy exploration strategy
- Learns to estimate Q-values (expected future rewards) for each action
- Outputs a dense pixel-wise "grasp quality map"

### REINFORCE Agent

The REINFORCE agent applies policy gradient methods to directly learn a policy that maps observations to actions.

Key characteristics:
- Policy-based approach rather than value-based
- Updates policy parameters using gradient ascent on expected rewards
- No replay buffer (typically uses on-policy learning)
- Often requires more samples than DQN but can learn stochastic policies

### Multidiscrete Agent

The Multidiscrete agent extends the action space to include both position (x,y pixel coordinates) and rotation angle. This allows for more complex grasping strategies.

Key characteristics:
- Handles factorized action space (position × rotation)
- Uses specialized MULTIDISCRETE_RESNET architecture
- Supports multiple discrete action dimensions
- Can learn orientation-specific grasping strategies

Sources: README.md

## Observation and Action Spaces

```mermaid
graph TD
    subgraph "Observation Space"
        RGB["RGB Image (200x200x3)"]
        Depth["Depth Image (200x200x1)"]
    end
    
    subgraph "Processing"
        Normalization["normalize.py"]
        ResNet["ResNet Backbone"]
        FeatureExtraction["Feature Extraction"]
    end
    
    subgraph "Action Space"
        PixelSpace["Pixel Space (200x200)"]
        Rotation["Rotation Angle (IT5+)"]
    end
    
    subgraph "Execution"
        PixelToWorld["pixel_2_world"]
        MoveAndGrasp["move_and_grasp"]
    end
    
    RGB --> Normalization
    Depth --> Normalization
    Normalization --> ResNet
    ResNet --> FeatureExtraction
    FeatureExtraction --> PixelSpace
    FeatureExtraction --> Rotation
    PixelSpace --> PixelToWorld
    Rotation --> MoveAndGrasp
    PixelToWorld --> MoveAndGrasp
```

### Observation Space

All agents receive RGB-D visual data as observations:
- RGB image (200×200×3)
- Depth image (200×200×1)

Before processing, images are normalized using channel-specific mean and standard deviation values calculated by the `normalize.py` script. This ensures consistent input ranges for the neural networks.

### Action Space

The action space has evolved through several iterations:
- **IT1-IT4**: Discrete pixel space (200×200), representing a grasp position on the table
- **IT5+**: Multi-discrete action space combining pixel position and rotation angle

With a 200×200 pixel resolution, there are 40,000 possible pixel positions to choose from, corresponding to a picking accuracy of approximately 4mm in the simulated environment.

Sources: README.md:68-72

## Neural Network Architectures

The agents use two primary neural network architectures:

### RESNET

Used by DQN and REINFORCE agents, this architecture processes RGB-D images and outputs a pixel-wise "grasp quality map" indicating the predicted success probability for grasping at each pixel location.

### MULTIDISCRETE_RESNET

An extension of the RESNET architecture designed for the multidiscrete action space, it outputs both position and rotation predictions. This architecture enables the agent to learn rotation-specific grasping strategies.

Both architectures follow a similar structure with perception and grasping modules:

```mermaid
graph TD
    subgraph "Neural Network Components"
        Input["Input: RGB-D Images"]
        
        subgraph "Perception_Module"
            Conv1["Convolutional Layers"]
            ResBlocks["Residual Blocks"]
            Features["Feature Maps"]
        end
        
        subgraph "Grasping_Module"
            Upsample["Upsampling Layers"]
            PolicyHead["Policy Head"]
            ValueHead["Value Head (DQN only)"]
        end
        
        Output["Output: Pixel-wise Grasp Quality / Action Probabilities"]
    end
    
    Input --> Conv1
    Conv1 --> ResBlocks
    ResBlocks --> Features
    Features --> Upsample
    Upsample --> PolicyHead
    Upsample --> ValueHead
    PolicyHead --> Output
    ValueHead --> Output
```

Sources: README.md

## Agent Learning Flow

The learning process for the agents follows this general pattern:

```mermaid
sequenceDiagram
    participant Agent as "RL Agent"
    participant Env as "GraspEnv"
    participant Memory as "ReplayBuffer"
    participant NN as "Neural Network"
    
    Agent->>Env: reset()
    Env->>Agent: initial observation (RGB-D)
    
    loop Training Loop
        Agent->>NN: forward(observation)
        NN->>Agent: action probabilities/values
        Agent->>Agent: select action (e.g., epsilon-greedy)
        Agent->>Env: step(action)
        Env->>Env: move_and_grasp(pixel_coords, rotation)
        Env->>Agent: next_observation, reward, done, info
        Agent->>Memory: store(observation, action, reward, next_observation, done)
        
        alt DQN Agent
            Agent->>Memory: sample batch
            Agent->>NN: update using TD learning
        else REINFORCE Agent
            alt Episode Ended
                Agent->>Agent: calculate returns
                Agent->>NN: update using policy gradient
            end
        end
        
        Agent->>Agent: observation = next_observation
        
        alt done
            Agent->>Env: reset()
            Env->>Agent: new initial observation
        end
    end
```

Sources: README.md:65-66

## Exploration Strategies

The agents implement exploration strategies to balance exploration and exploitation:

### Epsilon-Greedy

Used primarily by the DQN and Multidiscrete agents, this strategy:
- Selects a random action with probability ε
- Selects the best action according to the current policy with probability 1-ε
- Gradually decreases ε over time (annealing)

### Policy Entropy

Used by the REINFORCE agent, this approach:
- Maintains stochasticity in the policy
- Adds an entropy bonus to encourage exploration
- Gradually decreases the entropy weight during training

Sources: README.md

## Reward Structure

All agents operate with a binary reward structure:
- **0** for choosing a pixel that does not lead to a successful grasp
- **+1** for choosing a pixel that leads to a successful grasp

This sparse reward structure makes the learning task particularly challenging as the agent receives meaningful feedback only upon successful grasps, which are rare especially early in training.

Sources: README.md:70-72

## Offline Reinforcement Learning

The repository also supports offline reinforcement learning, where agents learn from pre-collected datasets rather than direct environment interaction. This approach can be more sample-efficient in high-cost environments like robotic grasping.

```mermaid
graph LR
    subgraph "Data Collection"
        RandomAgent["Random/Heuristic Agent"]
        GraspEnv["GraspEnv"]
        DataStorage["generate_data.py"]
    end
    
    subgraph "Dataset Processing"
        RawData["Raw Transitions"]
        FilterPositives["extract_positives.py"]
        CombineDatasets["unite_data.py"]
        FinalDataset["Grasping_Dataset"]
    end
    
    subgraph "Offline Training"
        TrainScript["train.py"]
        TrainedPolicy["Trained Policy"]
    end
    
    RandomAgent -->|"Interacts with"| GraspEnv
    GraspEnv -->|"Transitions"| DataStorage
    DataStorage --> RawData
    RawData --> FilterPositives
    FilterPositives -->|"Success Examples"| CombineDatasets
    RawData -->|"All Examples"| CombineDatasets
    CombineDatasets --> FinalDataset
    FinalDataset --> TrainScript
    TrainScript --> TrainedPolicy
```

For more detailed information about offline reinforcement learning in this repository, see [Offline Reinforcement Learning](#6).

Sources: README.md:96-97

## Key Implementation Considerations

When working with these agents, several important considerations should be kept in mind:

1. **High-dimensional action space**: With 40,000 possible positions (and additional rotation options in IT5+), the action space is extraordinarily large for RL problems.

2. **Sample efficiency**: Real-world robotic control has high sample costs, so the agents and training procedures are designed to be sample-efficient.

3. **Visual observations**: Unlike many RL benchmarks that use low-dimensional state vectors, these agents work directly with high-dimensional visual observations.

4. **Binary rewards**: The sparse, binary reward structure makes exploration and credit assignment particularly challenging.

5. **Evaluation metrics**: Success rate (percentage of successful grasps) is the primary metric for evaluating agent performance.

Sources: README.md:6, README.md:70-72

For detailed implementation of the DQN agent, see [DQN Grasping Agent](#5.1). For practical usage examples, see [Using the Agents](#5.2).

---

# Page: DQN Grasping Agent

# DQN Grasping Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Grasping_Agent_multidiscrete.py](Grasping_Agent_multidiscrete.py)
- [UR5+gripper/UR5gripper_2_finger.xml](UR5+gripper/UR5gripper_2_finger.xml)
- [media/overlay.png](media/overlay.png)

</details>



This document explains the Deep Q-Network (DQN) grasping agent implementation in the MuJoCo_RL_UR5 repository. The agent learns to grasp objects using deep reinforcement learning with visual input from the simulated environment. For information about other reinforcement learning agents in the system, see [Reinforcement Learning Agents](#5).

## 1. Overview

The DQN Grasping Agent is a reinforcement learning agent that learns to pick and place objects by processing RGB-D (color and depth) images. It uses a Deep Q-Network architecture to estimate the value of pixel-wise grasp locations and orientations, enabling end-to-end learning from visual inputs to robotic grasping actions.

Key features of the agent include:
- Processing RGB-D observations from a simulated camera
- Learning grasp positions and orientations through trial and error
- Storing experiences in a replay buffer for offline learning
- Using an epsilon-greedy policy for exploration-exploitation balance
- Tracking and visualizing training progress through TensorBoard

Sources: [Grasping_Agent_multidiscrete.py:1-45]()

## 2. Agent Architecture

The agent is implemented in the `Grasp_Agent` class, which contains all the required components for DQN-based reinforcement learning.

```mermaid
classDiagram
    class Grasp_Agent {
        +policy_net: MULTIDISCRETE_RESNET
        +target_net: MULTIDISCRETE_RESNET
        +memory: ReplayBuffer
        +optimizer: SGD/Adam
        +env: GraspEnv
        +transform_observation()
        +epsilon_greedy()
        +greedy()
        +learn()
        +update_tensorboard()
    }
    
    class ReplayBuffer {
        +push()
        +sample()
    }
    
    class MULTIDISCRETE_RESNET {
        +forward()
    }
    
    class GraspEnv {
        +reset()
        +step()
        +controller: MJ_Controller
    }
    
    Grasp_Agent --> MULTIDISCRETE_RESNET : uses
    Grasp_Agent --> ReplayBuffer : stores experiences in
    Grasp_Agent --> GraspEnv : interacts with
```

The architecture consists of:

1. **Neural Networks**:
   - `policy_net`: The main MULTIDISCRETE_RESNET network that predicts action values
   - `target_net`: A copy of the policy network used for more stable training (when gamma > 0)

2. **Memory Component**:
   - `memory`: A replay buffer for storing transitions (state, action, reward, next state)

3. **Training Components**:
   - `optimizer`: Either SGD or Adam optimizer for updating network weights
   - Learning rate, epsilon parameters for exploration vs. exploitation balance

4. **Environment Interface**:
   - `env`: The GraspEnv environment that the agent interacts with
   - Methods for interacting with the environment and processing observations

Sources: [Grasping_Agent_multidiscrete.py:46-248]()

## 3. Observation and Action Processing

### 3.1 Observation Processing

The agent processes raw RGB-D images from the environment camera through a transformation pipeline:

```mermaid
flowchart LR
    subgraph "Observation Transformation"
        A["Raw RGB-D\nObservation"] --> B["Copy & Threshold\nDepth Values"]
        B --> C["Normalize RGB\n(0-1 range)"]
        B --> D["Process Depth\n(Invert, Normalize)"]
        C --> E["Create Tensor"]
        D --> E
        E --> F["Add Batch\nDimension"]
        F --> G["Transformed\nObservation Tensor"]
    end
```

The observation processing pipeline handles:
- Depth thresholding to focus on relevant workspace areas
- RGB normalization and optional augmentation with color jitter
- Conversion to PyTorch tensors for neural network processing
- Support for both RGB-D and depth-only operation modes

Sources: [Grasping_Agent_multidiscrete.py:301-368]()

### 3.2 Action Space and Selection

The agent uses a discretized action space where:
- Actions represent pixel coordinates (x, y) and rotation values
- The action space is defined by the environment's `action_space.nvec` parameters
- The total output space is the product of pixel space and rotation space dimensions

Action selection uses the epsilon-greedy policy, which balances:
- **Exploration**: Randomly selecting actions with probability ε
- **Exploitation**: Selecting highest-value actions from the policy network with probability 1-ε

The agent includes a special optimization that resamples random actions until a valid table point is selected, improving training efficiency.

Sources: [Grasping_Agent_multidiscrete.py:232-282](), [Grasping_Agent_multidiscrete.py:381-386]()

## 4. Learning Process

The DQN agent learns through the following process:

```mermaid
flowchart TD
    A["Sample Batch from\nReplay Buffer"] --> B["Forward Pass\nThrough Policy Network"]
    B --> C["Compute Target Values"]
    C --> D["Calculate Loss\n(Binary Cross Entropy)"]
    D --> E["Backpropagate\nand Update Weights"]
    
    subgraph "Target Calculation"
        F["If GAMMA = 0:\nTarget = Reward"] 
        G["If GAMMA > 0:\nTarget = Reward + GAMMA * max(Q_next)"]
    end
    
    C --> F
    C --> G
```

Key aspects of the learning process:

1. **Experience Replay**:
   - Transitions (state, action, reward) are stored in the replay buffer
   - Random batches are sampled to break correlations between consecutive samples

2. **Gradient Accumulation**:
   - Handles GPU memory constraints through batch splitting
   - Accumulates gradients over mini-batches before updating

3. **Target Calculation**:
   - Uses zero gamma for immediate rewards (no temporal difference)
   - Optionally supports temporal difference learning when gamma > 0

4. **Optimization**:
   - Updates network weights using either SGD or Adam optimizer
   - Tracks loss values for monitoring training progress

Sources: [Grasping_Agent_multidiscrete.py:388-446]()

## 5. Training Monitoring and Visualization

The agent includes comprehensive training monitoring through TensorBoard:

1. **Reward Tracking**:
   - Mean rewards over last 100 and 1000 steps
   - Success rates for different rotation actions

2. **Action Analysis**:
   - Distribution of rotation actions
   - Success rates for greedy vs. random actions

3. **Exploration Tracking**:
   - Epsilon decay visualization
   - Loss tracking

This monitoring helps identify:
- Whether the agent is improving over time
- Which rotation angles are more successful for grasping
- Balance between exploration and exploitation

Sources: [Grasping_Agent_multidiscrete.py:448-512]()

## 6. Training Configuration and Hyperparameters

The DQN agent uses several key hyperparameters:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `HEIGHT`/`WIDTH` | 200 | Observation image dimensions |
| `N_EPISODES` | 1000 | Number of training episodes |
| `STEPS_PER_EPISODE` | 50 | Maximum steps per episode |
| `MEMORY_SIZE` | 2000 | Replay buffer capacity |
| `BATCH_SIZE` | 12 | Batch size for learning |
| `GAMMA` | 0.0 | Discount factor (0 = no temporal difference) |
| `LEARNING_RATE` | 0.001 | Network learning rate |
| `EPS_START` | 1.0 | Initial exploration rate |
| `EPS_END` | 0.2 | Final exploration rate |
| `EPS_DECAY` | 8000 | Steps for epsilon decay |

These parameters can be adjusted when initializing the agent to tune its behavior and learning performance.

Sources: [Grasping_Agent_multidiscrete.py:21-41](), [Grasping_Agent_multidiscrete.py:52-75]()

## 7. Training Loop Implementation

The training process follows this sequence:

```mermaid
sequenceDiagram
    participant Main as main()
    participant Agent as Grasp_Agent
    participant Env as GraspEnv
    participant Memory as ReplayBuffer
    participant Network as policy_net

    Main->>Agent: Initialize(seed, learning_rate)
    loop For each episode
        Main->>Env: reset()
        Env-->>Main: initial observation
        Main->>Agent: transform_observation(observation)
        loop For each step
            Main->>Agent: epsilon_greedy(state)
            Agent->>Network: Forward pass
            Network-->>Agent: Action values
            Agent-->>Main: Selected action
            Main->>Agent: transform_action(action)
            Main->>Env: step(action)
            Env-->>Main: next_state, reward, done
            Main->>Agent: update_tensorboard(reward, action)
            Main->>Memory: push(state, action, [next_state], reward)
            Main->>Agent: learn()
            Agent->>Memory: sample(BATCH_SIZE)
            Memory-->>Agent: batch of transitions
            Agent->>Network: Update weights
        end
    end
    Main->>Agent: Save checkpoint
```

The training loop handles:
- Environment reset at the start of each episode
- Action selection using epsilon-greedy policy
- Executing actions and collecting rewards
- Storing transitions in the replay buffer
- Periodic learning from batched experiences
- Updating TensorBoard metrics
- Saving model checkpoints

Sources: [Grasping_Agent_multidiscrete.py:515-579]()

## 8. Usage Example

The DQN agent can be used for both training and inference. Here's a basic example of agent initialization and training:

```python
# Initialize the agent
agent = Grasp_Agent(
    seed=42,               # Random seed for reproducibility
    load_path=None,        # Start training from scratch
    learning_rate=0.001,   # Learning rate for optimizer
    depth_only=False       # Use both RGB and depth
)

# Initialize optimizer
agent.optimizer.zero_grad()

# Training loop
for episode in range(1, N_EPISODES + 1):
    state = agent.env.reset()
    state = agent.transform_observation(state)
    
    for step in range(1, STEPS_PER_EPISODE + 1):
        # Select action using epsilon-greedy policy
        action = agent.epsilon_greedy(state)
        env_action = agent.transform_action(action)
        
        # Execute action in environment
        next_state, reward, done, _ = agent.env.step(env_action)
        
        # Update monitoring metrics
        agent.update_tensorboard(reward, env_action)
        
        # Store transition in replay buffer
        agent.memory.push(state, action, reward)  # If GAMMA = 0
        
        # Update state
        state = agent.transform_observation(next_state)
        
        # Perform learning
        agent.learn()

# Save trained model
torch.save({
    'model_state_dict': agent.policy_net.state_dict(),
    'optimizer_state_dict': agent.optimizer.state_dict(),
    'epsilon': agent.eps_threshold,
}, 'dqn_model_weights.pt')
```

To use a trained agent for inference (evaluation mode):

```python
# Initialize agent in evaluation mode
agent = Grasp_Agent(
    train=False,            # Evaluation mode
    load_path='path/to/weights.pt',  # Load trained weights
    depth_only=False
)

# Run single episode
state = agent.env.reset()
state = agent.transform_observation(state)

# Always select greedy actions
action_idx, value = agent.greedy(state)
env_action = agent.transform_action(action_idx)
next_state, reward, done, _ = agent.env.step(env_action)
```

Sources: [Grasping_Agent_multidiscrete.py:515-579](), [Grasping_Agent_multidiscrete.py:283-299]()

## 9. Integration with the MuJoCo Environment

The agent interfaces with the MuJoCo environment through the GraspEnv wrapper, which provides:
- RGB-D observations from a simulated top-down camera
- A discrete action space for grasp positions and orientations
- Binary rewards (1 for successful grasp, 0 for failure)

```mermaid
flowchart TD
    subgraph "System Integration"
        A["DQN Grasping Agent"] --> B["GraspEnv\n(Gym Environment)"]
        B --> C["MJ_Controller\n(Low-level Control)"]
        C --> D["MuJoCo Simulation\n(Physics Engine)"]
        
        E["RGB-D Images"] --> A
        A --> F["Pixel Coordinates\n+ Rotation"]
        F --> B
        B --> G["Binary Rewards"]
        G --> A
    end
```

The environment interface handles:
- Converting pixel coordinates to real-world positions
- Executing grasping motions through the MJ_Controller
- Detecting successful grasps based on object movement
- Providing visual feedback through the simulated camera

Sources: [Grasping_Agent_multidiscrete.py:84-98](), [UR5+gripper/UR5gripper_2_finger.xml:103-133]()

---

# Page: Using the Agents

# Using the Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example.py](example.py)
- [example_agent.py](example_agent.py)

</details>



This document provides instructions and examples for utilizing the reinforcement learning agents implemented in the MuJoCo_RL_UR5 repository. It covers how to initialize, configure, and run the different types of agents with the grasping environment. For details about the specific agent architectures, see [DQN Grasping Agent](#5.1) and for information about the environment these agents operate in, refer to [Grasping Environment](#3).

## Agent Types Overview

The repository implements several types of reinforcement learning agents that can be used with the grasping environment:

```mermaid
graph TD
    subgraph "Agent_Types"
        DQN["DQN_Agent"]
        REINFORCE["REINFORCE_Agent"]
        MultiDiscrete["Multidiscrete_Agent"]
    end
    
    subgraph "Action_Space_Types"
        Discrete["Discrete Action Space<br>(Single index for x,y,θ)"]
        Multi["MultiDiscrete Action Space<br>(Separate x,y,θ values)"]
    end
    
    DQN --> Discrete
    REINFORCE --> Discrete
    MultiDiscrete --> Multi
    
    subgraph "Environment"
        GraspEnv["GraspEnv"]
    end
    
    Discrete --> GraspEnv
    Multi --> GraspEnv
```

Sources: [example_agent.py:23-25]()

## Basic Agent Usage

Below is a diagram showing the basic workflow for using agents with the environment:

```mermaid
sequenceDiagram
    participant User
    participant Agent as "RL Agent"
    participant Env as "GraspEnv"
    participant Controller as "MJ_Controller"
    
    User->>Env: Initialize env = gym.make("gym_grasper:Grasper-v0")
    User->>Agent: Initialize agent
    
    loop For each episode
        User->>Env: obs = env.reset()
        loop For each step
            Agent->>Agent: Select action (random or policy-based)
            Agent->>Env: Take action: env.step(action)
            Env->>Controller: Execute physical movements
            Controller-->>Env: Return new state
            Env-->>Agent: Return observation, reward, done, info
            Agent->>Agent: Update policy (if training)
        end
    end
```

Sources: [example_agent.py:15-28]()

### Simple Example: Random Agent

The simplest way to use the environment is with a random agent. This is useful for testing the environment setup and understanding the action space:

```python
import gym
import numpy as np

# Create the environment
env = gym.make("gym_grasper:Grasper-v0", show_obs=False, render=True)

# Print environment information
env.print_info()

# Run episodes with random actions
for episode in range(100):
    obs = env.reset()
    for step in range(100):
        # Sample a random action from the action space
        action = env.action_space.sample()
        
        # Alternative for specific action spaces:
        # action = [100,100]  # for multidiscrete
        # action = 20000      # for discrete
        
        # Take a step in the environment
        observation, reward, done, _ = env.step(action, record_grasps=True)
        
        if done:
            break

env.close()
```

Sources: [example_agent.py:3-29]()

## Agent Configuration

When initializing an agent, you'll need to specify several configuration parameters depending on the agent type. The table below summarizes key parameters:

| Parameter | Description | Applicable Agents |
|-----------|-------------|------------------|
| `env` | The grasping environment instance | All |
| `hidden_size` | Size of hidden layers in the neural network | All |
| `learning_rate` | Learning rate for optimizer | All |
| `gamma` | Discount factor for future rewards | All |
| `epsilon` | Exploration rate (initial) | DQN |
| `epsilon_min` | Minimum exploration rate | DQN |
| `epsilon_decay` | Rate at which exploration decreases | DQN |
| `memory_size` | Size of the replay buffer | DQN |
| `batch_size` | Number of samples per gradient update | DQN |
| `target_update` | Frequency of target network updates | DQN |

## Training Loop Structure

The following diagram illustrates the standard training loop structure for agents:

```mermaid
graph TD
    Initialize["Initialize Agent & Environment"]
    
    subgraph "Training_Loop"
        Reset["Reset Environment:<br>obs = env.reset()"]
        SelectAction["Select Action:<br>action = agent.act(obs)"]
        TakeAction["Take Action:<br>next_obs, reward, done, _ = env.step(action)"]
        Learn["Learn from Experience:<br>agent.learn(obs, action, reward, next_obs, done)"]
        UpdateObs["Update Observation:<br>obs = next_obs"]
        CheckDone["Check if Episode Done"]
    end
    
    Initialize --> Reset
    Reset --> SelectAction
    SelectAction --> TakeAction
    TakeAction --> Learn
    Learn --> UpdateObs
    UpdateObs --> CheckDone
    CheckDone -- "If done" --> Reset
    CheckDone -- "If not done" --> SelectAction
    
    subgraph "After_Training"
        Save["Save Agent Model"]
        Evaluate["Evaluate Agent Performance"]
    end
    
    Training_Loop --> Save
    Save --> Evaluate
```

Sources: [example_agent.py:15-28]()

## Using the MuJoCo Controller Directly

For more fine-grained control, you can interact directly with the `MJ_Controller` class that manages the MuJoCo simulation:

```python
from gym_grasper.controller.MujocoController import MJ_Controller

# Initialize controller
controller = MJ_Controller()

# Display information about the robot model
controller.show_model_info()

# Move end-effector to a specific position
controller.move_ee([0.0, -0.6, 0.95])

# Attempt a grasp
controller.grasp()

# Move to another position after grasping
controller.move_ee([0.0, -0.6, 1.0])

# Release the object (if any)
controller.open_gripper()
```

Sources: [example.py:1-28]()

## Advanced Agent Usage

When working with more complex agents like DQN or REINFORCE, you'll typically need to:

1. Initialize the agent with appropriate parameters
2. Define a training loop
3. Save the trained model for later use
4. Load the model for evaluation

Here's the relationship between agent components during training:

```mermaid
graph TD
    Agent["Agent Class"]
    Policy["Policy Network"]
    Memory["Replay Buffer"]
    Optimizer["Optimizer"]
    
    subgraph "Agent_Components"
        Agent --> Policy
        Agent --> Memory
        Agent --> Optimizer
    end
    
    subgraph "Training_Process"
        Step1["1. Collect Experience"]
        Step2["2. Store in Memory"]
        Step3["3. Sample Batch"]
        Step4["4. Compute Loss"]
        Step5["5. Update Policy"]
    end
    
    Agent --> Step1
    Step1 --> Step2
    Memory --> Step3
    Step3 --> Step4
    Step4 --> Step5
    Step5 --> Policy
```

## Environment Configuration for Agents

The grasping environment can be configured with various parameters that affect agent performance:

```python
# Create environment with visualization
env = gym.make("gym_grasper:Grasper-v0", 
               render=True,        # Show visualization
               show_obs=True,      # Display observation images
               done_on_grasp=True, # End episode on successful grasp
               random_obj=True,    # Randomize object positions
               random_color=False  # Use consistent object colors
              )
```

## Common Workflows

The typical workflow for using reinforcement learning agents in this repository follows these steps:

1. **Environment Setup**: Initialize the grasping environment with appropriate parameters
2. **Agent Configuration**: Set up the RL agent with suitable hyperparameters
3. **Training**: Run the training loop for a specified number of episodes
4. **Evaluation**: Test the trained agent on new object configurations
5. **Saving/Loading**: Save the trained model for future use or integration

For offline reinforcement learning, an additional data collection step is required before training. See [Offline Reinforcement Learning](#6) for details.

## Example: Recording Grasps

When evaluating agents, it's often useful to record successful grasps:

```python
# Run a single episode with grasp recording
obs = env.reset()
done = False
while not done:
    action = agent.act(obs, evaluate=True)  # No exploration
    obs, reward, done, info = env.step(action, record_grasps=True)
    
    if reward > 0:
        print("Successful grasp recorded!")
```

## Troubleshooting Agent Performance

If your agent is not performing well, consider checking:

1. **Observation Preprocessing**: Ensure images are properly normalized
2. **Action Space**: Verify the agent is compatible with the environment's action space
3. **Reward Structure**: Check if the reward function provides meaningful signals
4. **Hyperparameters**: Tune learning rate, exploration rate, and network size
5. **Training Duration**: Some tasks require more training episodes

For detailed information on the neural network architectures used by these agents, see [Neural Network Architecture](#4).

---

# Page: Offline Reinforcement Learning

# Offline Reinforcement Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



This document covers the offline reinforcement learning (Offline RL) capabilities of the MuJoCo_RL_UR5 system. Unlike online reinforcement learning where agents learn through continuous interaction with the environment, offline RL enables training from pre-collected datasets of transitions. This approach is particularly valuable for robotic grasping where data collection can be time-consuming and expensive. For information about the online reinforcement learning agents, see [Reinforcement Learning Agents](#5).

## 1. Overview of Offline RL Pipeline

The MuJoCo_RL_UR5 system includes a complete pipeline for implementing offline reinforcement learning for robotic grasping tasks. This pipeline is primarily located in the `Offline RL` folder of the repository.

```mermaid
graph TD
    subgraph "Offline_RL_Pipeline"
        DataGen["Data Generation"]
        DataMgmt["Dataset Management"]
        Training["Model Training"]
    end
    
    DataGen --> DataMgmt
    DataMgmt --> Training
    
    subgraph "Key_Components"
        GenData["generate_data.py"]
        ExtractPos["extract_positives.py"]
        Unite["unite_data.py"]
        GraspDataset["Grasping_Dataset"]
        Train["train.py"]
        Eval["eval_on_test_set"]
    end
    
    DataGen -.-> GenData
    DataGen -.-> ExtractPos
    DataGen -.-> Unite
    DataMgmt -.-> GraspDataset
    Training -.-> Train
    Training -.-> Eval
```

The pipeline consists of three main stages:
1. **Data Generation**: Scripts to collect and process transitions (state, action, reward)
2. **Dataset Management**: Tools to organize, filter, and prepare datasets for training
3. **Training**: Methods for training models using the offline datasets

Sources: README.md:96-97

## 2. Data Generation Process

The first step in offline RL is collecting a dataset of transitions from the grasping environment.

### 2.1 Basic Data Collection

The primary script for data collection is `generate_data.py`, which creates datasets by:
1. Initializing the grasping environment
2. Taking actions (either random or using a partially trained policy)
3. Recording the resulting observations (RGB-D images), actions (pixel coordinates), and rewards (binary success/failure)
4. Saving these transitions to files (each containing 12 transitions by default)

```mermaid
sequenceDiagram
    participant "generate_data.py" as GenData
    participant "GraspEnv" as Env
    participant "DataStorage" as Storage
    
    GenData->>Env: "Initialize environment"
    loop "For each episode"
        GenData->>Env: "Reset environment"
        Env-->>GenData: "Initial observation (RGB-D)"
        GenData->>GenData: "Choose action (pixel coordinates)"
        GenData->>Env: "Execute action"
        Env-->>GenData: "Next observation, reward, done"
        GenData->>Storage: "Store transition"
    end
    GenData->>Storage: "Save dataset to file"
```

### 2.2 Processing and Filtering

After basic data collection, additional processing steps improve the quality of the dataset:

1. **Extracting Positive Examples**: The `extract_positives.py` script filters the dataset to extract successful grasps, which are typically a small percentage of all attempts.

2. **Combining Datasets**: The `unite_data.py` script combines multiple dataset files into a consolidated dataset that maintains a better balance between successful and unsuccessful attempts.

These processing steps are crucial because the raw dataset typically contains many more failed attempts than successful ones, which can lead to class imbalance issues during training.

Sources: README.md:96-97

## 3. Dataset Management

After generating raw transitions, the system organizes them into a structured dataset for efficient training.

### 3.1 The Grasping Dataset Structure

The central component for dataset management is a dataset class that:

1. Loads the processed transitions
2. Normalizes image observations using statistics from `normalize.py`
3. Provides batch sampling capabilities for training
4. Handles data transformation and augmentation if needed

The dataset structure maintains the following components:
- RGB-D observations (images showing the scene before grasping)
- Actions (pixel coordinates where the grasp was attempted)
- Rewards (binary values indicating grasp success or failure)

### 3.2 Image Normalization

Image normalization is a critical preprocessing step:

1. The `normalize.py` script samples images from the environment
2. It calculates mean and standard deviation values for each channel (RGB and depth)
3. These statistics are saved and later used to normalize observations

```mermaid
graph TD
    subgraph "Image_Normalization_Process"
        Normalize["normalize.py"]
        StatsFile["Channel Statistics File"]
        Dataset["Grasping Dataset"]
        Observations["RGB-D Observations"]
    end
    
    Normalize -->|"Calculates & Saves"| StatsFile
    StatsFile -->|"Used by"| Dataset
    Dataset -->|"Normalizes"| Observations
```

Normalization ensures that the neural network receives consistently scaled inputs regardless of lighting conditions or object colors.

Sources: README.md:102-103

## 4. Training with Offline Data

With a properly prepared dataset, the system can train models using offline reinforcement learning techniques.

### 4.1 Training Process

The training process is implemented in `train.py` and follows these steps:

1. Load the prepared dataset
2. Initialize a neural network (usually a ResNet-based architecture)
3. Train the network to predict grasp success based on image observations
4. Periodically evaluate the model on a held-out test set
5. Save the best performing model weights

Unlike online RL, the offline training process is more similar to supervised learning, where the model learns from the pre-collected dataset rather than through continuous environment interaction.

### 4.2 Neural Network Architecture

The offline RL system uses the same neural network architectures as the online agents:

| Network Component | Description |
|-------------------|-------------|
| Perception Module | Processes RGB-D images using convolutional layers |
| Grasping Module | Predicts grasp success probability for each pixel |
| RESNET | Base architecture for processing visual information |
| MULTIDISCRETE_RESNET | Extended architecture that also predicts rotation |

### 4.3 Evaluation

To assess model performance, the system includes evaluation capabilities:

1. The model is evaluated on a separate test dataset
2. Performance metrics are calculated, such as accuracy, precision, and recall
3. The trained model can also be tested directly in the simulation environment

Sources: README.md:96-97

## 5. Integration with Online Learning

While the offline RL pipeline can function independently, it is designed to integrate with online RL agents.

### 5.1 Pre-training and Fine-tuning

A common workflow is:

1. Pre-train a model using the offline dataset
2. Initialize an online RL agent with the pre-trained weights
3. Fine-tune the agent through additional online interaction with the environment

```mermaid
graph LR
    subgraph "Offline_to_Online_Workflow"
        OfflineData["Offline Dataset"]
        PreTrain["Pre-train Model"]
        OnlineAgent["Online RL Agent"]
        FineTune["Fine-tune with Environment"]
    end
    
    OfflineData --> PreTrain
    PreTrain -->|"Initialize with weights"| OnlineAgent
    OnlineAgent --> FineTune
```

### 5.2 Data Collection with Improving Policies

The system also supports an iterative approach:

1. Start with a random policy to collect initial data
2. Train a preliminary model on this data
3. Use the improved model to collect more data
4. Combine the datasets and retrain
5. Repeat until satisfactory performance is achieved

This iterative data collection strategy helps improve the quality of the dataset over time.

Sources: README.md:96-97

## 6. Practical Considerations

When working with the offline RL components of MuJoCo_RL_UR5, consider the following:

### 6.1 Dataset Size and Quality

- Each data file contains 12 transitions by default
- Include a diverse set of scenarios and object types
- Ensure a reasonable balance between successful and unsuccessful grasps
- Consider using data augmentation techniques to increase diversity

### 6.2 Computational Requirements

- Training on large image datasets can be computationally intensive
- GPUs are recommended for reasonable training times
- Consider using smaller batch sizes if memory is limited

### 6.3 Transfer to Real Robots

- Models trained in simulation may require domain adaptation when transferred to real robots
- Consider domain randomization techniques when generating the dataset to improve transferability

Sources: README.md:96-97

## 7. Conclusion

The offline reinforcement learning pipeline in MuJoCo_RL_UR5 provides a powerful approach for training robotic grasping agents without requiring constant interaction with the environment. By leveraging pre-collected datasets, it enables more efficient learning for tasks with high sample complexity and sparse rewards. The integration with online learning methods allows for a hybrid approach that combines the benefits of both paradigms.

For more information about generating and managing datasets, see [Data Generation and Management](#6.1). For details about the training process, see [Offline Training](#6.2).

---

# Page: Data Generation and Management

# Data Generation and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Offline RL/extract_positives.py](Offline RL/extract_positives.py)
- [Offline RL/generate_data.py](Offline RL/generate_data.py)
- [Offline RL/unite_data.py](Offline RL/unite_data.py)

</details>



This page documents the system responsible for generating, processing, and organizing datasets for offline reinforcement learning in the robotic grasping environment. These datasets capture the robot's interactions with objects and are used to train RL agents without requiring further direct environment interaction.

For information on how to use these datasets for training agents, see [Offline Training](#6.2).

## Overview of the Data Pipeline

The data generation and management pipeline consists of three main components:

1. **Data Generation** - Running the agent in the environment to collect transitions
2. **Data Processing** - Filtering and organizing the collected transitions
3. **Data Aggregation** - Combining multiple datasets for comprehensive training

```mermaid
graph TD
    A["Agent Environment Interaction<br>(generate_data.py)"] --> B["Raw Datasets<br>(grasping_data_*.pt)"]
    B --> C["Filter Positive Examples<br>(extract_positives.py)"]
    B --> D["Combine Datasets<br>(unite_data.py)"]
    C --> E["Positive-Only Dataset<br>(*_positives_*.pt)"]
    D --> F["Combined Dataset<br>(*_total_of_*_transitions.pt)"]
    E --> G["Training Ready Datasets"]
    F --> G
    G --> H["Offline Training<br>(train.py)"]
```

Sources: 
- [Offline RL/generate_data.py]()
- [Offline RL/extract_positives.py]()
- [Offline RL/unite_data.py]()

## Data Generation Process

The `generate_data.py` script is responsible for creating datasets by running a pre-trained agent in the environment and recording its interactions.

### Core Components and Process

| Component | Description | Code Reference |
|-----------|-------------|----------------|
| Agent Initialization | Loads a pre-trained `Grasp_Agent` with specified parameters | [Offline RL/generate_data.py:16-29]() |
| Data Collection Loop | Executes episodes and collects transitions | [Offline RL/generate_data.py:39-112]() |
| Data Storage | Saves collected data to files when batch size is reached | [Offline RL/generate_data.py:81-89]() |
| Reward Tracking | Maintains statistics on reward distribution | [Offline RL/generate_data.py:38, 76, 92-94]() |

The script uses epsilon-greedy exploration to ensure diversity in the collected actions, balancing between exploitation of learned policies and exploration of new actions:

```python
action = agent.epsilon_greedy(state)  # Mix of exploration and exploitation
```

When the specified batch size (default: 12 transitions) is reached, the data is saved to a file and counters are reset to begin collecting the next batch.

Sources:
- [Offline RL/generate_data.py:64-73]() - Action selection and execution
- [Offline RL/generate_data.py:81-94]() - Data saving and statistics tracking

### Data Structure and Format

All dataset files are stored as PyTorch tensor dictionaries (.pt files) with the following structure:

```mermaid
graph TD
    A["Dataset Dictionary"] --> B["states: List[Observation]"]
    A --> C["actions: List[Action]"]
    A --> D["rewards: List[Reward]"]
    
    B --> E["RGB-D Images (200x200x4)"]
    C --> F["Action Indices (Integer)"]
    D --> G["Binary Rewards (0=failure, 1=success)"]
```

The dataset dictionary uses these specific keys:
- `states`: List of observations as RGB-D images
- `actions`: List of action indices corresponding to discrete actions
- `rewards`: List of binary rewards (0 for failure, 1 for successful grasp)

Sources:
- [Offline RL/generate_data.py:30-36]() - Data structure initialization
- [Offline RL/generate_data.py:65-76]() - Data collection per step

## Data Processing and Management

After collecting raw data, two additional scripts are used to process and organize the datasets.

### Extracting Positive Examples

The `extract_positives.py` script filters the collected datasets to extract only successful grasping attempts (transitions with a reward of 1), which is useful for:
- Creating imitation learning datasets
- Addressing class imbalance in training data 
- Creating curriculum learning strategies

```mermaid
graph LR
    A["Load Dataset"] --> B["Filter for Reward=1"]
    B --> C["Create New Dataset with Positive Transitions"]
    C --> D["Save Filtered Dataset"]
```

Implementation details:
1. The script loads a dataset file specified at [Offline RL/extract_positives.py:4]()
2. It identifies indices of transitions with a reward of 1 [Offline RL/extract_positives.py:10-12]()
3. It copies only those positive transitions to a new dataset [Offline RL/extract_positives.py:14-17]()
4. The filtered dataset is saved with "_positives_" and the count in the filename [Offline RL/extract_positives.py:20-23]()

Sources:
- [Offline RL/extract_positives.py:4-23]()

### Combining Datasets

The `unite_data.py` script combines multiple dataset files into a single, larger dataset for training, which allows:
- Aggregating data collected over multiple sessions
- Creating larger datasets for more stable training
- Combining datasets with different characteristics

```mermaid
graph LR
    A["Iterate Through Dataset Files"] --> B["Load Each Dataset"]
    B --> C["Concatenate Data"]
    C --> D["Save Combined Dataset with Timestamp"]
```

Implementation details:
1. The script attempts to find all files matching the pattern "grasping_data_*.pt" [Offline RL/unite_data.py:8-10]()
2. It loads each file and appends its contents to the combined dataset [Offline RL/unite_data.py:11-19]()
3. After processing all files, it saves the combined dataset with a timestamp and the total number of transitions in the filename [Offline RL/unite_data.py:24-29]()

Sources:
- [Offline RL/unite_data.py:5-29]()

## Integration with the Offline RL Pipeline

The data generation and management system integrates with the overall offline RL pipeline as follows:

```mermaid
graph TD
    subgraph "Data_Generation"
        A["generate_data.py"] --> D["Raw Datasets"]
    end
    
    subgraph "Data_Processing"
        D --> B["extract_positives.py"]
        D --> C["unite_data.py"]
        B --> E["Filtered Datasets"]
        C --> F["Combined Dataset"]
    end
    
    subgraph "Training"
        E --> G["Grasping_Dataset"]
        F --> G
        G --> H["train.py"]
        H --> I["Model Evaluation"]
    end
```

This pipeline allows for:
1. Generating diverse datasets using pretrained policies
2. Processing datasets to highlight successful examples
3. Combining datasets to create comprehensive training sets
4. Training and evaluating models using the collected data

Sources:
- System diagram provided in the overview

## Usage Examples

### Generating a Dataset

```bash
# Configure FILE_SIZE in generate_data.py (default: 12 transitions per file)
# Configure LOAD_PATH to point to a pretrained model
python Offline\ RL/generate_data.py
```

Output files will be saved in the `Data/` directory with names like `grasping_data_1.pt`, `grasping_data_2.pt`, etc.

### Extracting Positive Examples

```bash
# Edit file path in extract_positives.py
# file = "Data/your_dataset_file.pt"
python Offline\ RL/extract_positives.py
```

The script will create a new file with "_positives_" in the name, containing only successful transitions.

### Combining Multiple Datasets

```bash
python Offline\ RL/unite_data.py
```

This will scan the `Data/` directory for all files matching the pattern `grasping_data_*.pt` and combine them into a single dataset file with a timestamp and the total transition count in the filename.

Sources:
- [Offline RL/generate_data.py]()
- [Offline RL/extract_positives.py]()
- [Offline RL/unite_data.py]()

---

# Page: Offline Training

# Offline Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Offline RL/grasping_dataset.py](Offline RL/grasping_dataset.py)
- [Offline RL/train.py](Offline RL/train.py)

</details>



This page documents the offline reinforcement learning training process in the MuJoCo_RL_UR5 system. Offline training involves using pre-collected datasets of robot interactions to train grasping policies without further environment interaction. For information about how these datasets are generated and managed, see [Data Generation and Management](#6.1).

## Overview of Offline Training

Offline training in this system allows policies to be trained on pre-collected experience, which is more sample-efficient and eliminates the need for continuous robot interaction during the learning process. The training pipeline uses binary grasping outcomes to train a policy network to predict successful grasping actions from RGB-D images.

```mermaid
graph LR
    subgraph "Offline Training Pipeline"
        Dataset["Grasping_Dataset"]
        DataLoader["PyTorch DataLoader"]
        Model["MULTIDISCRETE_RESNET Policy"]
        Optimizer["Adam Optimizer"]
        Train["Training Loop"]
        Evaluate["Evaluation"]
        Logger["TensorBoard Logger"]
    end

    Dataset --> DataLoader
    DataLoader --> Train
    Model --> Train
    Optimizer --> Train
    Train --> Evaluate
    Train --> Logger
    Evaluate --> Logger
    Train --> Model

    style Dataset fill:#f9f9f9,stroke:#333
    style Model fill:#f9f9f9,stroke:#333
    style Train fill:#f9f9f9,stroke:#333
```

Sources: [Offline RL/train.py:67-87](), [Offline RL/train.py:90-165]()

## Dataset Structure and Management

The offline training system uses the `Grasping_Dataset` class to manage training data. This custom PyTorch Dataset loads a collection of transitions containing:

1. RGB-D observation images
2. Grasping actions (coordinates and rotation)
3. Binary rewards (success/failure)

The dataset provides observation transformations including:
- Depth normalization
- RGB image augmentation (brightness, contrast, saturation, hue variations)
- Gaussian noise addition to depth images

```mermaid
classDiagram
    class "Grasping_Dataset" {
        -state_list
        -action_list
        -reward_list
        -normal_rgb (transform)
        +__init__(file)
        +__len__()
        +__getitem__(idx)
        +transform_observation(observation)
    }
    
    class "Data File" {
        states
        actions
        rewards
    }
    
    class "PyTorch Dataset" {
        <<interface>>
    }
    
    "Grasping_Dataset" --|> "PyTorch Dataset" : implements
    "Data File" --> "Grasping_Dataset" : loads
```

Sources: [Offline RL/grasping_dataset.py:12-74]()

## Training Process

The training process uses supervised learning to train a policy network from the offline dataset. The training procedure:

1. Loads and splits the dataset into training and testing sets
2. Initializes the `MULTIDISCRETE_RESNET` policy network
3. Configures an Adam optimizer and binary cross-entropy loss
4. Trains for a fixed number of epochs
5. Periodically evaluates on the test set
6. Logs metrics to TensorBoard
7. Saves model weights after training

### Training Configuration

The training script uses several key hyperparameters:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| BATCH_SIZE | 15 | Number of samples per batch |
| LEARNING_RATE | 0.001 | Adam optimizer learning rate |
| EPOCHS | 20 | Number of training epochs |
| WEIGHT_DECAY | 0.00002 | L2 regularization strength |

Sources: [Offline RL/train.py:19-23](), [Offline RL/train.py:76-78]()

### Training Loop

The training loop processes batches of state-action-reward triplets from the dataset:

```mermaid
sequenceDiagram
    participant Loader as "DataLoader"
    participant Policy as "Policy Network"
    participant Loss as "BCE Loss"
    participant Optim as "Optimizer"
    participant Metrics as "Metrics Tracker"
    
    loop For each epoch
        loop For each batch
            Loader->>Policy: state_batch
            Policy->>Loss: q_pred = policy(state_batch)
            Loss->>Loss: compute loss(q_pred, rewards)
            Loss->>Optim: loss.backward()
            Optim->>Policy: optimizer.step()
            Policy->>Metrics: Update accuracy metrics
        end
        Metrics->>Metrics: Compute epoch statistics
    end
```

The training function performs the following steps for each batch:
1. Forwards states through the policy network
2. Gathers Q-values for the actions taken
3. Computes binary cross-entropy loss against the actual rewards
4. Updates network weights through backpropagation
5. Calculates accuracy metrics for positive and negative examples

Sources: [Offline RL/train.py:90-165]()

## Evaluation

The training process includes built-in evaluation on a held-out test set to measure generalization. The evaluation function:

1. Sets the network to evaluation mode
2. Processes test batches without gradient calculation
3. Computes the same loss and accuracy metrics as in training
4. Returns aggregated metrics for TensorBoard logging

### Performance Metrics

The training system tracks several key metrics:

| Metric | Description |
|--------|-------------|
| Training Loss | Binary cross-entropy loss on training batches |
| Test Loss | Binary cross-entropy loss on test batches |
| Positive Accuracy | Accuracy of predicting successful grasps |
| Negative Accuracy | Accuracy of avoiding unsuccessful grasps |

The system uses separate thresholds for positive predictions (>0.5) and negative predictions (<0.3) to ensure better decision boundaries.

Sources: [Offline RL/train.py:167-195](), [Offline RL/train.py:198-224]()

## Tensor Visualization and Logging

The training process uses TensorBoard for visualizing training progress:

```mermaid
graph LR
    subgraph "TensorBoard Metrics"
        Loss["Loss (Train/Test)"]
        PosAcc["Positive Accuracy (Train/Test)"]
        NegAcc["Negative Accuracy (Train/Test)"]
    end
    
    Training["Training Process"] --> Loss
    Training --> PosAcc
    Training --> NegAcc
    
    style Loss fill:#f9f9f9,stroke:#333
    style PosAcc fill:#f9f9f9,stroke:#333
    style NegAcc fill:#f9f9f9,stroke:#333
```

Each metric is logged per epoch, allowing for visualization of training progress and identification of overfitting or other training issues.

Sources: [Offline RL/train.py:128-137]()

## Model Persistence

The training system supports:
1. Saving trained model weights and optimizer state
2. Loading pre-trained weights for continued training or fine-tuning

Model checkpoints are saved with descriptive filenames that include hyperparameter information and timestamps for easy identification.

Sources: [Offline RL/train.py:145-164](), [Offline RL/train.py:83-87]()

## Integration with the System

The offline training module integrates with the broader system through:

1. Using the same neural network architecture (`MULTIDISCRETE_RESNET`) as the online agents
2. Utilizing datasets generated by the online agents through the data generation pipeline
3. Producing trained models that can be loaded by agents for deployment

```mermaid
graph TB
    subgraph "Data Collection"
        Generator["generate_data.py"]
        DataFiles["Training Data Files"]
    end
    
    subgraph "Offline Training"
        Dataset["Grasping_Dataset"]
        Trainer["train.py"]
        PolicyModel["MULTIDISCRETE_RESNET"]
        ModelWeights["Trained Weights (.pt)"]
    end
    
    subgraph "Deployment"
        Agent["RL Agent"]
    end
    
    Generator --> DataFiles
    DataFiles --> Dataset
    Dataset --> Trainer
    Trainer --> PolicyModel
    PolicyModel --> ModelWeights
    ModelWeights --> Agent
    
    style Generator fill:#f9f9f9,stroke:#333
    style Dataset fill:#f9f9f9,stroke:#333
    style Trainer fill:#f9f9f9,stroke:#333
    style PolicyModel fill:#f9f9f9,stroke:#333
    style ModelWeights fill:#f9f9f9,stroke:#333
    style Agent fill:#f9f9f9,stroke:#333
```

Sources: [Offline RL/train.py:1-6](), [Offline RL/train.py:76-87]()

---

# Page: Utilities

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decorators.py](decorators.py)
- [mean_and_std](mean_and_std)
- [normalize.py](normalize.py)

</details>



This page documents the utility functions and tools provided in the MuJoCo_RL_UR5 repository. These utilities support the core functionality of the system by providing common helper functions, debugging tools, and data processing capabilities that are used across different components of the codebase.

For information about image processing specifically, see [Image Processing](#7.1).

## Overview of Utilities

The MuJoCo_RL_UR5 repository includes several utility modules that provide functionality to support the development, debugging, and operation of the reinforcement learning agents and their environment.

```mermaid
graph TD
    subgraph "Utility Components"
        Decorators["Decorators
        (Function Wrappers)"]
        Normalize["Image Normalization
        Tools"]
    end
    
    subgraph "System Components"
        RLAgents["RL Agents"]
        GraspEnv["Grasp Environment"]
        OfflineTraining["Offline Training"]
    end
    
    Decorators -->|"Supports"| RLAgents
    Decorators -->|"Supports"| GraspEnv
    Normalize -->|"Provides stats for"| RLAgents
    Normalize -->|"Provides stats for"| OfflineTraining
```

Sources: [decorators.py](), [normalize.py]()

## Python Decorators

The `decorators.py` file provides several useful Python decorators that can be applied to functions throughout the codebase to add additional functionality without modifying the function code directly.

### Timer Decorator

The `timer` decorator measures and reports the execution time of the decorated function. This is useful for performance analysis and optimization.

```python
@timer
def my_function():
    # Function will be timed when called
    pass
```

### Debug Decorator

The `debug` decorator provides detailed logging of function calls, including arguments and return values. It's particularly helpful for debugging complex interactions within the system.

```python
@debug
def complex_function(arg1, arg2):
    # Function calls will be logged with arguments and return values
    return result
```

The debug decorator handles different return types intelligently:
- For dictionaries: Prints keys and values with type information
- For NumPy arrays: Prints shape and contents (for small arrays)
- For other types: Prints the return value directly

### Type Assertion Decorator

The `typeassert` decorator performs runtime type checking on function arguments. This helps catch type-related bugs early in the development process.

```python
@typeassert(int, str)
def function_requiring_specific_types(number_arg, string_arg):
    # Arguments will be checked for correct types
    pass
```

### Dictionary to List Converter

The `dict2list` decorator converts dictionary return values to NumPy arrays. This is particularly useful for processing observation data that needs to be converted to a consistent format.

Sources: [decorators.py:7-107]()

## Image Normalization Utilities

The repository includes utilities for normalizing image data, which is crucial for training stable and effective reinforcement learning agents with visual inputs.

### Normalization Process

```mermaid
flowchart TD
    A["Environment Reset"] -->|"Collect 100 images"| B["RGB and Depth Images"]
    B --> C["Split into Channels"]
    C --> D["Red Channel"]
    C --> E["Green Channel"]
    C --> F["Blue Channel"]
    C --> G["Depth Channel"]
    D --> H["Calculate Mean/Std"]
    E --> H
    F --> H
    G --> H
    H --> I["Save to 'mean_and_std' File"]
    I --> J["Load in RL Agents"]
    J --> K["Normalize Observations"]
```

The `normalize.py` script calculates the mean and standard deviation for each channel (red, green, blue, and depth) across a sample of 100 images from the grasping environment. These statistics are then used to normalize the input observations for the reinforcement learning agents.

Steps in the normalization process:
1. Collect 100 RGB-D images from the environment
2. Split images into their component channels
3. Calculate mean and standard deviation for each channel
4. Save these statistics to a file named "mean_and_std"
5. Load these statistics when initializing agents to normalize observations

Sources: [normalize.py:1-76]()

### Using Normalization Statistics

The normalization statistics are saved to a file and can be loaded by other components of the system. The saved file contains the following values in order:
- Mean of red channel
- Mean of green channel
- Mean of blue channel
- Mean of depth channel
- Standard deviation of red channel
- Standard deviation of green channel
- Standard deviation of blue channel
- Standard deviation of depth channel

To load and use these values:

```python
import pickle

with open('mean_and_std', 'rb') as file:
    values = pickle.loads(file.read())
    
# values[0:4] contains means for R,G,B,D channels
# values[4:8] contains standard deviations for R,G,B,D channels
```

These normalization statistics help ensure that the neural networks receive input data with a consistent scale, which improves training stability and performance.

Sources: [normalize.py:61-76](), [mean_and_std]()

## Integration with System Components

The utility modules integrate with various components of the MuJoCo_RL_UR5 system, providing support functions that enhance the functionality of the core modules.

```mermaid
graph TD
    subgraph "Utility Functions"
        timer["@timer
        Time Function Execution"]
        debug["@debug
        Detailed Function Logging"]
        typeassert["@typeassert
        Runtime Type Checking"]
        dict2list["@dict2list
        Convert Dict to Array"]
        normalize["normalize.py
        Calculate Image Statistics"]
    end
    
    subgraph "System Components"
        controller["MJ_Controller"]
        env["GraspEnv"]
        dqn["DQN Agent"]
        reinforce["REINFORCE Agent"]
        multi["Multidiscrete Agent"]
        offline["Offline Training"]
    end
    
    timer -->|"Performance Analysis"| controller
    timer -->|"Performance Analysis"| env
    debug -->|"Debugging Support"| controller
    debug -->|"Debugging Support"| env
    debug -->|"Debugging Support"| dqn
    debug -->|"Debugging Support"| reinforce
    debug -->|"Debugging Support"| multi
    typeassert -->|"Type Safety"| controller
    typeassert -->|"Type Safety"| env
    dict2list -->|"Observation Processing"| dqn
    dict2list -->|"Observation Processing"| reinforce
    dict2list -->|"Observation Processing"| multi
    normalize -->|"Observation Normalization"| dqn
    normalize -->|"Observation Normalization"| reinforce
    normalize -->|"Observation Normalization"| multi
    normalize -->|"Observation Normalization"| offline
```

Sources: [decorators.py](), [normalize.py]()

## Summary

The utility modules in the MuJoCo_RL_UR5 repository provide important supporting functionality:

1. **Decorator Functions**: Enhance functions with additional capabilities like timing, debugging, type checking, and data conversion
2. **Image Normalization**: Calculate and provide statistics for normalizing image observations

These utilities help improve code quality, debuggability, and training performance throughout the system. By providing common functionality that can be reused across different components, they contribute to a more maintainable and robust codebase.

---

# Page: Image Processing

# Image Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mean_and_std](mean_and_std)
- [normalize.py](normalize.py)

</details>



## Purpose and Overview

This document explains the image processing utilities in the MuJoCo_RL_UR5 codebase, specifically focusing on image normalization techniques used to prepare RGB-D visual observations for the reinforcement learning agents. In this system, proper image normalization is essential for effective neural network training when working with visual data from the simulated environment.

For information about how these normalized images are processed by neural networks, see [Neural Network Architecture](#4). For visualization examples, see [Visualization Examples](#7.2).

## Image Normalization

Image normalization is a preprocessing technique that transforms raw pixel values to a standardized scale, typically with zero mean and unit variance. In the context of reinforcement learning for robotic grasping, normalization serves several critical purposes:

1. Improves neural network training stability and convergence speed
2. Prevents features with larger numerical ranges from dominating the learning process
3. Makes the model more robust to variations in lighting and simulation conditions
4. Ensures consistent input scaling across different observation samples

The system includes utilities to calculate normalization statistics and apply them to incoming observations.

```mermaid
flowchart TD
    A["Raw RGB-D<br>Observation"] --> B["normalize.py<br>Calculate Channel Statistics"]
    B --> C["mean_and_std<br>file"]
    A --> D["Apply Normalization<br>(value-mean)/std"]
    C --> D
    D --> E["Normalized<br>Observation"]
    E --> F["Neural Network<br>Input"]
```

Title: Image Normalization Pipeline

Sources: [normalize.py:1-77]()

## The normalize.py Script

The `normalize.py` script calculates normalization statistics from environment samples. It performs the following operations:

1. Creates an instance of the grasping environment
2. Collects 100 RGB-D images by repeatedly resetting the environment
3. Separates the image data into individual channels (R, G, B, depth)
4. Calculates mean and standard deviation for each channel
5. Saves these eight values to a binary file called `mean_and_std`

```mermaid
sequenceDiagram
    participant Script as "normalize.py"
    participant Env as "GraspEnv"
    participant Stats as "mean_and_std file"
    
    Script->>Env: "Create environment instance"
    loop "Collect 100 samples"
        Script->>Env: "reset()"
        Env-->>Script: "Return RGB-D observation"
        Script->>Script: "Store RGB and depth arrays"
    end
    Script->>Script: "Extract individual channels"
    Script->>Script: "Calculate mean values"
    Script->>Script: "Calculate standard deviations"
    Script->>Stats: "Save statistics using pickle"
    Script-->>User: "Print loading instructions"
```

Title: normalize.py Workflow

Key implementation details:
- The script collects observations by calling `env.reset()` 100 times [normalize.py:20-23]()
- It extracts individual RGB channels and depth data [normalize.py:31-34]()
- Mean and standard deviation calculations are performed for each channel [normalize.py:43-59]()
- Values are saved using pickle serialization [normalize.py:63-66]()

Sources: [normalize.py:1-77]()

## Channel-wise Normalization Process

The normalization is performed independently for each channel (R, G, B, and depth) using the formula:

```
normalized_channel = (original_channel - mean) / std
```

Here's how the process works for a single RGB-D observation:

```mermaid
flowchart LR
    subgraph "Input"
        A1["RGB Image<br>(0-255)"] 
        A2["Depth Map"]
    end
    
    subgraph "Channel Separation"
        B1["Red Channel"]
        B2["Green Channel"]
        B3["Blue Channel"]
        B4["Depth Channel"]
    end
    
    subgraph "Normalization"
        C1["(R-mean_r)/std_r"]
        C2["(G-mean_g)/std_g"]
        C3["(B-mean_b)/std_b"]
        C4["(D-mean_d)/std_d"]
    end
    
    subgraph "Output"
        D["Normalized RGB-D<br>Observation"]
    end
    
    A1 --> B1
    A1 --> B2
    A1 --> B3
    A2 --> B4
    
    B1 --> C1
    B2 --> C2
    B3 --> C3
    B4 --> C4
    
    C1 --> D
    C2 --> D
    C3 --> D
    C4 --> D
```

Title: Channel-wise Normalization Process

Sources: [normalize.py:31-59]()

## Using the Normalization Values

### Loading Statistics

The normalization values saved by `normalize.py` can be loaded in any component that needs to process images:

```python
with open('mean_and_std', 'rb') as file:
    raw = file.read()
    values = pickle.loads(raw)
```

The returned `values` list contains 8 elements in this specific order:
1. Mean for Red channel
2. Mean for Green channel 
3. Mean for Blue channel
4. Mean for Depth channel
5. Standard deviation for Red channel
6. Standard deviation for Green channel
7. Standard deviation for Blue channel
8. Standard deviation for Depth channel

Sources: [normalize.py:69-76](), [mean_and_std:1-6]()

### Integration with Agents

When the reinforcement learning agents receive new observations, they should apply the normalization before passing the data to the neural network:

```mermaid
flowchart TD
    A["GraspEnv"] --> B["RGB-D Observation"]
    B --> C["Image Normalization<br>Using mean_and_std values"]
    C --> D["ResNet-based<br>Neural Network"]
    D --> E["Action Prediction<br>(pixel coordinates + rotation)"]
    E --> F["Robot Control"]
    
    G["normalize.py"] -.-> H["mean_and_std file"]
    H -.-> C
```

Title: Normalization in the RL Pipeline

Sources: [normalize.py:1-77]()

## Practical Considerations

### When to Recalculate Normalization Values

You should recalculate normalization statistics by running `normalize.py` again when:

- The simulation environment changes significantly
- New object types are introduced
- Lighting conditions are modified
- Camera parameters are altered

This ensures that the normalization reflects the current distribution of visual data in the environment.

### Impact on Training

Proper normalization can significantly improve training outcomes:

| Aspect | Without Normalization | With Normalization |
|--------|------------------------|-------------------|
| Training Stability | High variance in gradients | Consistent gradient magnitudes |
| Convergence Speed | Slower, requires small learning rates | Faster, supports higher learning rates |
| Feature Extraction | Biased toward high-magnitude channels | Balanced across all visual channels |
| Generalization | May overfit to specific lighting conditions | Better adaptation to visual variations |

Sources: [normalize.py:1-77]()

## Conclusion

The image normalization process implemented in `normalize.py` is a fundamental preprocessing step in the MuJoCo_RL_UR5 system. By calculating and applying appropriate channel-wise statistics, this utility ensures that visual data is properly prepared for neural network processing, contributing to more effective and stable reinforcement learning for robotic grasping tasks.

Sources: [normalize.py:1-77](), [mean_and_std:1-6]()

---

# Page: Visualization Examples

# Visualization Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [media/console.png](media/console.png)
- [media/gif_1.gif](media/gif_1.gif)
- [media/gif_3.gif](media/gif_3.gif)
- [media/gif_4.gif](media/gif_4.gif)
- [media/grasp.png](media/grasp.png)
- [media/new_gripper.png](media/new_gripper.png)
- [media/observation_rgb.png](media/observation_rgb.png)
- [media/plot_1.png](media/plot_1.png)
- [media/point_cloud.png](media/point_cloud.png)

</details>



This page provides examples and explanations of the various visualization capabilities available in the MuJoCo_RL_UR5 repository. These visualizations help monitor, debug, and understand the robotic grasping system's behavior, from raw sensor data to training progress and action outcomes. For information about image processing utilities used by these visualizations, see [Image Processing](#7.1).

## 1. Visualization Overview

The MuJoCo_RL_UR5 system offers multiple visualization methods to understand both the internal state of the system and the outcomes of grasping attempts:

1. **MuJoCo Rendering** - Direct 3D visualization of the simulated environment
2. **RGB-D Visualizations** - Visual representations of camera inputs
3. **Point Cloud Visualizations** - 3D scatter plots of depth information
4. **Training Metrics** - Plots of learning progress and performance
5. **Action Visualization** - Showing grasping attempts and trajectories
6. **Debug Console** - Text-based output of system state and values

These visualizations serve different purposes in the development workflow, from algorithm debugging to qualitative assessment of grasping policies.

Sources: media/grasp.png, media/point_cloud.png, media/console.png, media/plot_1.png, media/gif_1.gif, media/gif_3.gif

## 2. Visualization Pipeline

The following diagram illustrates how data flows through the system to generate different visualizations:

```mermaid
flowchart TD
    subgraph MuJoCo["MuJoCo Simulation"]
        Sim["sim.step()"]
        Render["sim.render()"]
        Model["mjModel"]
        Data["mjData"]
    end

    subgraph Controller["MJ_Controller"]
        GetImage["get_image_data()"]
        Pixel2World["pixel_2_world()"]
        World2Pixel["world_2_pixel()"]
    end

    subgraph ImageProcessing["Image Processing"]
        Normalize["normalize()"]
        Transform["transform_observation()"]
    end

    subgraph Visualization["Visualization Components"]
        RGBVis["RGB Visualization"]
        DepthVis["Depth Visualization"]
        PointCloud["Point Cloud Visualization"]
        MetricPlot["Training Metrics Plots"]
        ActionVis["Action Visualization"]
        Console["Console Output"]
    end

    Sim --> Data
    Render --> GetImage
    GetImage --> RGBVis
    GetImage --> DepthVis
    DepthVis --> PointCloud
    GetImage --> Normalize
    Normalize --> Transform
    Controller --> Pixel2World
    Controller --> World2Pixel
    Pixel2World --> ActionVis
    World2Pixel --> ActionVis
    Data --> Console
    ImageProcessing --> MetricPlot
```

This pipeline shows how raw data from the MuJoCo simulation is processed and transformed into various visualization formats. The `MJ_Controller` class handles interaction with the simulation and provides methods to retrieve visual data, while specialized visualization components present this data in different formats.

Sources: media/grasp.png, media/point_cloud.png, media/console.png, media/gif_1.gif, media/gif_3.gif

## 3. MuJoCo Rendering

The most direct visualization method is MuJoCo's built-in rendering, which provides a 3D view of the simulated environment. This is accessed through the `MJ_Controller` class, which provides several methods for retrieving visual data.

```mermaid
classDiagram
    class MJ_Controller {
        +get_image_data(cam_id, depth=False, segmentation=False)
        +render()
        +world_2_pixel(world_coordinates, cam_id)
        +pixel_2_world(pixel_coordinates, depth_value, cam_id)
    }

    class GraspEnv {
        +render(mode="human")
        +get_true_state()
    }

    GraspEnv --> MJ_Controller : uses
```

The `get_image_data()` method is the primary interface for retrieving visual data from the simulation. It can return:
- RGB images (default)
- Depth maps (when depth=True)
- Segmentation maps (when segmentation=True)

### RGB View Example

The RGB view shows the scene as it would appear to a human observer, with the UR5 robot, gripper, and objects in the environment.

### Depth View Example

The depth view represents distance information, with closer points appearing darker and farther points appearing lighter. This is particularly useful for extracting 3D information from the scene.

Sources: media/grasp.png, media/gif_1.gif, media/gif_3.gif

## 4. Point Cloud Visualization

Point clouds provide a 3D representation of the scene, constructed from depth information. This is particularly useful for understanding the spatial arrangement of objects in the grasping environment.

```mermaid
flowchart LR
    subgraph PointCloudGeneration["Point Cloud Generation"]
        DepthImage["Depth Image"]
        PixelCoordinates["Pixel Coordinates"]
        DepthValues["Depth Values"]
        World3D["3D World Points"]
    end

    subgraph Visualization["Visualization"]
        ScatterPlot["3D Scatter Plot"]
        ColorMap["Optional Color Mapping"]
        ViewManipulation["Interactive View"]
    end

    DepthImage --> PixelCoordinates
    DepthImage --> DepthValues
    PixelCoordinates --> World3D
    DepthValues --> World3D
    World3D --> ScatterPlot
    ScatterPlot --> ColorMap
    ScatterPlot --> ViewManipulation
```

The point cloud is generated by:
1. Capturing a depth image from the MuJoCo simulation
2. Converting pixel coordinates (u,v) and depth values (d) to 3D world coordinates (x,y,z)
3. Rendering these points as a 3D scatter plot

This allows for viewing the scene from arbitrary angles and understanding the spatial relationships between objects, which is critical for grasping tasks.

Sources: media/point_cloud.png

## 5. Training Metrics Visualization

Training progress and agent performance are visualized through plots of various metrics. These plots help monitor learning progress, identify issues, and compare different algorithms or hyperparameters.

### Success Rate Plot

The system tracks success rates during training, helping to visualize learning progress over time. This is particularly important for reinforcement learning approaches where performance may fluctuate significantly during training.

```mermaid
flowchart LR
    subgraph DataCollection["Data Collection"]
        Episode["Episode Completion"]
        Reward["Reward Signal"]
        SuccessFlag["Success Flag"]
        DataStore["Store Metrics"]
    end

    subgraph Plotting["Plotting"]
        SuccessRateCurve["Success Rate Curve"]
        RewardCurve["Reward Curve"]
        LossCurve["Loss Curve"]
    end

    Episode --> Reward
    Reward --> SuccessFlag
    SuccessFlag --> DataStore
    DataStore --> SuccessRateCurve
    DataStore --> RewardCurve
    DataStore --> LossCurve
```

Common metrics visualized include:
- Success rate (percentage of successful grasps)
- Average reward per episode
- Learning loss
- Q-value estimates (for DQN-based algorithms)
- Policy entropy (for policy gradient methods)

These metrics can be plotted against various x-axes:
- Training steps
- Wall-clock time
- Number of episodes
- Number of environment interactions

Sources: media/plot_1.png

## 6. Action Visualization

The system provides several ways to visualize grasping actions, including:
- Marking selected grasp points on RGB images
- Showing gripper trajectories in the 3D environment
- Animating executed grasps to assess quality

### Grasp Point Visualization

When a grasp point is selected (either by a human operator or the reinforcement learning agent), it can be visualized by overlaying markers on the RGB image. This helps in understanding what visual features the agent is attending to when selecting grasp points.

```mermaid
flowchart TD
    subgraph ActionSelection["Action Selection"]
        AgentOutput["Agent Output"]
        PixelCoordinates["Pixel Coordinates"]
        Rotation["Grasp Rotation"]
    end

    subgraph Visualization["Visualization"]
        RGBImage["RGB Image"]
        Overlay["Grasp Point Overlay"]
        ArrowDirection["Rotation Arrow"]
        ResultDisplay["Grasp Result"]
    end

    AgentOutput --> PixelCoordinates
    AgentOutput --> Rotation
    RGBImage --> Overlay
    PixelCoordinates --> Overlay
    Rotation --> ArrowDirection
    Overlay --> ResultDisplay
```

The visualization typically includes:
- A marker at the selected pixel coordinates
- An arrow or other indicator of the selected grasp rotation
- Color coding to indicate successful (green) or failed (red) grasps

This visual feedback is crucial for understanding why the agent succeeds or fails at particular grasps.

Sources: media/grasp.png, media/gif_1.gif, media/gif_3.gif

### Gripper Trajectory Visualization

The trajectory of the gripper during a grasp attempt can be visualized as an animated sequence or as a trail in the 3D environment. This helps understand the dynamics of the grasp attempt.

```mermaid
sequenceDiagram
    participant Initial as "Initial Position"
    participant Approach as "Approach Position"
    participant Grasp as "Grasp Position"
    participant Lift as "Lift Position"
    
    Initial->>Approach: Move to approach position
    Note over Initial,Approach: Gripper open
    Approach->>Grasp: Move to grasp position
    Note over Approach,Grasp: Maintain gripper open
    Grasp->>Grasp: Close gripper
    Note over Grasp: Check grasp stability
    Grasp->>Lift: Lift object
    Note over Lift: Verify object still grasped
```

The visualization may include:
- Different colors or styles for different phases of the grasp
- Indicators for gripper state (open/closed)
- Highlighting of contact points between the gripper and objects

Sources: media/gif_1.gif, media/gif_3.gif, media/new_gripper.png

## 7. Debug Console Visualization

The system provides text-based console output for debugging and inspection purposes. This includes information about:
- Environment state
- Agent decisions
- Reward calculations
- Error conditions
- Performance metrics

The console output is particularly useful for:
- Debugging unexpected behaviors
- Tracking numerical values not easily visualized in plots
- Monitoring system performance during training

Example console outputs include:
- Position and orientation values of objects
- Depth values at selected points
- Success or failure flags
- Timing information for different components
- Warning or error messages

Sources: media/console.png

## 8. Code Integration

The visualization capabilities are integrated throughout the codebase. The following diagram shows the main components and their relationship to visualization features:

```mermaid
classDiagram
    class GraspEnv {
        +reset_model()
        +step(action)
        +move_and_grasp(pixel_x, pixel_y, theta)
        +render(mode="human")
    }
    
    class MJ_Controller {
        +move_ee(pos, gripper_target_pos)
        +ik(pos)
        +grasp()
        +open_gripper()
        +get_image_data(cam_id, depth, segmentation)
        +pixel_2_world(pixel_x, pixel_y, depth)
        +world_2_pixel(world_x, world_y, world_z)
    }
    
    class Agent {
        +act(observation)
        +learn(obs, action, reward, next_obs)
        +transform_observation(observation)
    }
    
    class Grasp_Agent {
        +replay_buffer
        +policy_network
        +target_network
        +generate_visualization(obs, action, reward)
    }
    
    class generate_data {
        +run_collection()
        +visualize_episode(episode_data)
    }
    
    class normalize {
        +compute_normalization_stats(images)
        +normalize_image(image, stats)
    }
    
    GraspEnv --> MJ_Controller : uses
    Agent --> GraspEnv : interacts with
    Grasp_Agent --|> Agent : extends
    generate_data --> GraspEnv : collects data from
    generate_data --> Grasp_Agent : uses for collection
    normalize --> Grasp_Agent : preprocesses observations
```

Key visualization-related methods include:
- `GraspEnv.render()` - Renders the current state of the environment
- `MJ_Controller.get_image_data()` - Retrieves raw image data from MuJoCo
- `MJ_Controller.pixel_2_world()` - Converts pixel coordinates to world coordinates
- `MJ_Controller.world_2_pixel()` - Converts world coordinates to pixel coordinates
- `Grasp_Agent.generate_visualization()` - Creates visualizations of agent decisions
- `generate_data.visualize_episode()` - Visualizes collected episodes for analysis
- `normalize.normalize_image()` - Preprocesses images for consistent visualization

Sources: media/console.png, media/grasp.png, media/point_cloud.png, media/plot_1.png

## 9. Customizing Visualizations

The system allows for customization of visualizations through various parameters and options:

| Visualization Type | Customization Options | Key Parameters |
|--------------------|------------------------|----------------|
| MuJoCo Rendering | Camera angle, rendering mode | `cam_id`, `render_mode` |
| RGB-D Images | Resolution, normalization | `width`, `height`, `normalize` |
| Point Clouds | Point size, color mapping, density | `point_size`, `colormap`, `subsample` |
| Training Plots | Metrics to show, smoothing, timeframe | `metrics`, `smoothing_window`, `x_axis` |
| Action Visualization | Marker style, animation speed | `marker_type`, `playback_speed` |
| Console Output | Verbosity level, output format | `verbose`, `format` |

Here's how you can customize the point cloud visualization:

```mermaid
flowchart TD
    subgraph PointCloudCustomization["Point Cloud Customization"]
        GetDepth["Get Depth Image"]
        ConvertPoints["Convert to 3D Points"]
        Subsample["Optional: Subsample Points"]
        ColorMap["Apply Color Mapping"]
        Render["Render Point Cloud"]
    end
    
    subgraph Parameters["Customization Parameters"]
        CamID["Camera ID"]
        Resolution["Resolution"]
        SubsampleRate["Subsample Rate"]
        PointSize["Point Size"]
        ColorScheme["Color Scheme"]
        ViewAngle["View Angle"]
    end
    
    CamID --> GetDepth
    Resolution --> GetDepth
    GetDepth --> ConvertPoints
    SubsampleRate --> Subsample
    ConvertPoints --> Subsample
    Subsample --> ColorMap
    ColorScheme --> ColorMap
    ColorMap --> Render
    PointSize --> Render
    ViewAngle --> Render
```

By adjusting these parameters, you can create visualizations that focus on specific aspects of the system or highlight particular behaviors.

Sources: media/point_cloud.png, media/grasp.png, media/console.png

## 10. Common Usage Patterns

Here are some common scenarios where different visualizations are particularly useful:

| Scenario | Recommended Visualization | Purpose |
|----------|---------------------------|---------|
| Algorithm Development | Training Metrics | Track learning progress and compare algorithms |
| Grasp Strategy Analysis | Action Visualization | Understand why certain grasps succeed or fail |
| Environment Setup | MuJoCo Rendering | Verify object positions and robot configuration |
| Perception System Testing | RGB-D & Point Clouds | Ensure depth perception is accurate |
| Debug Failure Cases | Console + Action Vis | Identify numerical issues in failed grasps |
| Dataset Quality Check | RGB-D Visualization | Verify data collection quality |

The choice of visualization depends on the specific questions you're trying to answer about the system's behavior.

Sources: media/grasp.png, media/point_cloud.png, media/console.png, media/plot_1.png, media/gif_1.gif, media/gif_3.gif

## 11. Troubleshooting Visualizations

Common issues with visualizations and their solutions:

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| Black/empty renders | Camera ID incorrect | Check camera ID parameter and available cameras |
| Distorted point clouds | Incorrect camera parameters | Verify camera intrinsics in simulation settings |
| Inconsistent image brightness | Missing normalization | Apply normalize.py preprocessing |
| Slow rendering performance | Resolution too high | Reduce render resolution or update rendering hardware |
| Failed grasp visualization | Timing issues | Adjust simulation step size for smoother visualization |
| Misaligned grasp markers | Coordinate conversion error | Check pixel_2_world and world_2_pixel implementation |

When troubleshooting visualization issues, the console output often provides valuable information about the state of the system and any errors that might be occurring.

Sources: media/console.png, media/grasp.png

## Summary

The MuJoCo_RL_UR5 system provides a comprehensive set of visualization tools that help with understanding, debugging, and improving the robotic grasping system. From low-level 3D renderings to high-level training metrics, these visualizations offer insights into different aspects of the system's behavior. By combining different visualization methods, you can gain a comprehensive understanding of both the successes and failures of your grasping algorithms.

Sources: media/grasp.png, media/point_cloud.png, media/console.png, media/plot_1.png, media/gif_1.gif, media/gif_3.gif, media/new_gripper.png

---

# Page: License

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [license.txt](license.txt)

</details>



This page documents the licensing information for the MuJoCo_RL_UR5 repository. It outlines the license type, permissions, conditions, and limitations that apply to the codebase, and provides guidance on how to comply with the license terms when using, modifying, or distributing the software.

## License Overview

The MuJoCo_RL_UR5 repository is licensed under the MIT License, one of the most permissive open-source licenses available. This license was chosen to allow maximum flexibility for users while providing basic protections for the original author.

```mermaid
graph TD
    A["MIT_License"] -->|"Permits"| B["Commercial_Use"]
    A -->|"Permits"| C["Modification"]
    A -->|"Permits"| D["Distribution"]
    A -->|"Permits"| E["Private_Use"]
    A -->|"Condition"| F["License_and_Copyright_Notice"]
    A -->|"Limitation"| G["No_Warranty"]
    A -->|"Limitation"| H["No_Liability"]
```

**Title: MIT License Components and Provisions**

Sources: [license.txt:1-21]()

## License Details

The full text of the MIT License can be found in the [license.txt](license.txt) file in the repository root. The key elements of the license are:

1. **Copyright Notice**: The software is copyrighted by Paul Daniel (2022)
2. **Permission Statement**: Broad permission is granted to use, modify, distribute, and sell the software
3. **Conditions**: The copyright notice and permission statement must be included in all copies
4. **Disclaimer**: The software is provided "as is" without warranty

### License Text

For reference, the license text reads:

```
MIT License

Copyright (c) 2022 Paul Daniel

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

Sources: [license.txt:1-21]()

## License Application to Codebase

The MIT License applies to all components of the MuJoCo_RL_UR5 repository, including all source code files, XML models, and utilities.

```mermaid
graph TD
    License["MIT_License (license.txt)"] -->|"Covers"| CoreModule["Core Module Files"]
    License -->|"Covers"| AgentModule["Agent Module Files"]
    License -->|"Covers"| UtilModule["Utility Files"]
    License -->|"Covers"| ModelModule["Model Files"]
    
    CoreModule -->|"Includes"| MJController["MJ_Controller.py"]
    CoreModule -->|"Includes"| GraspEnv["GraspEnv.py"]
    
    AgentModule -->|"Includes"| DQNAgent["DQN_Grasp.py"]
    AgentModule -->|"Includes"| REINFORCEAgent["REINFORCE.py"]
    AgentModule -->|"Includes"| MultiDiscreteAgent["Multidiscrete.py"]
    
    UtilModule -->|"Includes"| Normalize["normalize.py"]
    UtilModule -->|"Includes"| GenerateData["generate_data.py"]
    
    ModelModule -->|"Includes"| ResNet["RESNET.py"]
    ModelModule -->|"Includes"| MultiResNet["MULTIDISCRETE_RESNET.py"]
```

**Title: License Coverage of Repository Components**

Sources: [license.txt:1-21]()

## Using the Licensed Software

When incorporating code from the MuJoCo_RL_UR5 repository into your own projects, you need to comply with the MIT License terms. The diagram below illustrates the license requirements and permissions:

```mermaid
graph TD
    Usage["Using MuJoCo_RL_UR5 Code"] -->|"Requires"| IncludeLicense["Include License Text"]
    Usage -->|"Requires"| AttributeAuthor["Attribute Author"]
    
    IncludeLicense -->|"In"| SourceCode["Source Code"]
    IncludeLicense -->|"In"| Documentation["Documentation"]
    IncludeLicense -->|"In"| Distributions["Distributions"]
    
    AttributeAuthor -->|"Format"| AttributionExample["Copyright (c) 2022 Paul Daniel<br>MIT License"]
    
    Usage -->|"Permits"| Modify["Modify Code"]
    Usage -->|"Permits"| Distribute["Distribute Code"]
    Usage -->|"Permits"| Commercial["Commercial Use"]
    
    Modify -->|"While"| MaintainingAttribution["Maintaining Attribution"]
    Distribute -->|"While"| MaintainingAttribution
    Commercial -->|"While"| MaintainingAttribution
```

**Title: License Compliance Requirements**

Sources: [license.txt:1-21]()

### Example Attribution

When using code from MuJoCo_RL_UR5 in your own project, include an attribution notice like this:

```
This software includes code from MuJoCo_RL_UR5 (https://github.com/PaulDanielML/MuJoCo_RL_UR5),
which is available under the MIT License. Copyright (c) 2022 Paul Daniel.
```

## Third-Party Components

It's important to note that while the MuJoCo_RL_UR5 codebase is licensed under the MIT License, it depends on various third-party libraries and tools that have their own licenses:

| Component | Purpose | License Type |
|-----------|---------|--------------|
| MuJoCo | Physics engine | Apache 2.0 (since Oct 2021) |
| PyTorch | Neural network framework | BSD-style |
| Gymnasium (formerly Gym) | RL environment interface | MIT |
| NumPy/SciPy | Scientific computing | BSD-style |

When using MuJoCo_RL_UR5 in your projects, ensure you also comply with the license terms of these dependencies, especially if you redistribute the software.

Sources: [license.txt:1-21]()

## License FAQs

### Can I use MuJoCo_RL_UR5 in a commercial product?
Yes, the MIT License permits commercial use.

### Do I need to make my code open source if I use MuJoCo_RL_UR5?
No, the MIT License does not require you to release your source code.

### Can I modify the code?
Yes, you may modify the code as needed.

### What are my obligations when using this code?
You must include the original license and copyright notice in any copy or substantial portion of the software.

### Does the license provide any warranty?
No, the software is provided "as is" without warranty of any kind.

Sources: [license.txt:1-21]()
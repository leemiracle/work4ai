<!-- source: DeepWiki mcp.deepwiki.com · repo stepjam/RLBench · page 7 Tools · fetched 2026-11-13 -->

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


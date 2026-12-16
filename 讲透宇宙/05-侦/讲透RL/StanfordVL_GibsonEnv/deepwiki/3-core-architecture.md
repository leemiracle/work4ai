<!-- source: DeepWiki mcp.deepwiki.com · repo StanfordVL/GibsonEnv · page 3 Core Architecture · fetched 2026-11-13 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gibson/core/physics/robot_locomotors.py](gibson/core/physics/robot_locomotors.py)
- [gibson/core/render/pcrender.py](gibson/core/render/pcrender.py)
- [gibson/envs/env_modalities.py](gibson/envs/env_modalities.py)
- [gibson/envs/husky_env.py](gibson/envs/husky_env.py)
- [gibson/learn/completion.py](gibson/learn/completion.py)
- [gibson/utils/test_env.py](gibson/utils/test_env.py)

</details>



This document covers the foundational simulation framework that powers GibsonEnv's embodied AI capabilities. The core architecture consists of three primary subsystems: the Environment System that manages simulation lifecycle and observations, the Robot Physics system that handles robot locomotion and dynamics, and the 3D Rendering Pipeline that generates multi-modal sensor data.

For information about specific robot environments and tasks, see [Environment Configuration](#5.2). For details about the Gibson dataset and scene management, see [Datasets and Scenes](#4). For training algorithms and reinforcement learning integration, see [Training and Learning](#5).

## Environment System Hierarchy

The environment system follows a hierarchical design where each layer adds specific capabilities while maintaining compatibility with the OpenAI Gym interface.

### Environment Class Hierarchy

```mermaid
classDiagram
    class BaseRobotEnv {
        +config: dict
        +robot: BaseRobot
        +scene: Scene
        +action_space: gym.Space
        +observation_space: gym.Space
        +_reset() observations
        +_step(action) tuple
        +_rewards(action) list
        +_termination() bool
        +get_eye_pos_orientation() tuple
        +assign_ports()
    }
    
    class CameraRobotEnv {
        +r_camera_rgb: PCRenderer
        +r_camera_mul: subprocess
        +windowsz: int
        +render_rgb_filled: ndarray
        +render_depth: ndarray
        +render_normal: ndarray
        +render_semantics: ndarray
        +setup_rendering_camera()
        +render_observations(pose) dict
        +setup_camera_pc()
        +setup_camera_multi()
    }
    
    class SemanticRobotEnv {
        +semantic_client: zmq.Socket
        +semantic_pos: ndarray
        +setup_semantic_parser()
        +dist_to_semantic_pos() tuple
        +get_close_semantic_pos() list
    }
    
    BaseRobotEnv <|-- CameraRobotEnv : "extends"
    CameraRobotEnv <|-- SemanticRobotEnv : "extends"
```

**Sources:** [gibson/envs/env_modalities.py:45-296](), [gibson/envs/env_modalities.py:298-698](), [gibson/envs/env_modalities.py:700-784]()

### Port Assignment and Multi-Modal Rendering

The environment system uses a sophisticated port management scheme to handle multiple rendering modalities simultaneously:

```mermaid
graph TD
    subgraph "Port Assignment Strategy"
        A["BaseRobotEnv.assign_ports()"] --> B["port_rgb = DEFAULT_PORT - gpu_idx * 5"]
        A --> C["port_depth = port_rgb - 1"]
        A --> D["port_normal = port_rgb - 2"] 
        A --> E["port_sem = port_rgb - 3"]
        A --> F["port_ui = port_rgb - 4"]
    end
    
    subgraph "Rendering Processes"
        G["PCRenderer(port_rgb)"] --> H["Python ZMQ Interface"]
        I["depth_render(port_depth)"] --> J["C++ CUDA Process"]
        K["depth_render(port_normal)"] --> L["Normal Mapping"]
        M["depth_render(port_sem)"] --> N["Semantic Segmentation"]
    end
    
    B --> G
    C --> I
    D --> K
    E --> M
```

**Sources:** [gibson/envs/env_modalities.py:76-92](), [gibson/envs/env_modalities.py:637-678]()

## Robot Physics Integration

The robot system provides a unified interface for different robot types while integrating with PyBullet physics simulation.

### Robot Locomotion Architecture

```mermaid
classDiagram
    class WalkerBase {
        +action_space: gym.Space
        +observation_space: gym.Space
        +sensor_space: gym.Space
        +power: float
        +control: str
        +apply_action(action)
        +calc_state() ndarray
        +calc_potential() float
        +get_position() tuple
        +get_orientation() tuple
        +robot_specific_reset()
    }
    
    class Ant {
        +foot_list: list
        +action_dim: int = 8
        +sensor_dim: int = 28
        +model_type: str = "MJCF"
        +alive_bonus(z, pitch) float
    }
    
    class Husky {
        +foot_list: list
        +action_dim: int = 4
        +sensor_dim: int = 23
        +model_type: str = "URDF"
        +steering_cost(action) float
    }
    
    class Humanoid {
        +foot_list: list
        +action_dim: int = 17
        +sensor_dim: int = 44
        +glass_id: int
        +motor_names: list
    }
    
    WalkerBase <|-- Ant : "extends"
    WalkerBase <|-- Husky : "extends" 
    WalkerBase <|-- Humanoid : "extends"
```

**Sources:** [gibson/core/physics/robot_locomotors.py:14-248](), [gibson/core/physics/robot_locomotors.py:250-329](), [gibson/core/physics/robot_locomotors.py:470-541](), [gibson/core/physics/robot_locomotors.py:384-468]()

### Control System Integration

The robot control system supports multiple control modes and integrates with PyBullet's joint control:

| Control Mode | Description | Joint Command Method |
|--------------|-------------|---------------------|
| `torque` | Direct torque control | `j.set_motor_torque()` |
| `velocity` | Velocity control | `j.set_motor_velocity()` |
| `position` | Position control | `j.set_motor_position()` |
| `mixed` | Per-joint control types | Specified as list/tuple |

**Sources:** [gibson/core/physics/robot_locomotors.py:112-134]()

## 3D Rendering Pipeline

The rendering system uses a hybrid Python/C++ architecture with CUDA acceleration for real-time multi-modal sensor generation.

### PCRenderer Communication Flow

```mermaid
sequenceDiagram
    participant E as "CameraRobotEnv"
    participant P as "PCRenderer"
    participant Z as "ZMQ Socket"
    participant C as "depth_render (C++)"
    participant G as "CUDA GPU"
    
    E->>P: render_observations(pose)
    P->>P: setNewPose(pose)
    P->>P: getAllPoseDist(pose)
    P->>Z: send_string(pose_matrix)
    Z->>C: TCP message
    C->>G: CUDA kernel execution
    G->>C: rendered_data
    C->>Z: numpy array buffer
    Z->>P: recv() binary data
    P->>P: np.frombuffer(dtype=float32)
    P->>E: multi_modal_observations
```

**Sources:** [gibson/core/render/pcrender.py:98-178](), [gibson/core/render/pcrender.py:342-456](), [gibson/core/render/pcrender.py:481-500]()

### Multi-Modal Output Generation

The rendering pipeline generates multiple sensor modalities from the same viewpoint:

```mermaid
graph LR
    subgraph "Input Processing"
        A["pose[eye_pos, eye_quat]"] --> B["PCRenderer.setNewPose()"]
        B --> C["find_best_k_views()"]
    end
    
    subgraph "Parallel Rendering"
        C --> D["RGB: socket_mist"]
        C --> E["Depth: socket_mist"] 
        C --> F["Normal: socket_norm"]
        C --> G["Semantics: socket_semt"]
    end
    
    subgraph "Neural Completion"
        D --> H["CompletionNet"]
        E --> H
        H --> I["render_rgb_filled"]
    end
    
    subgraph "Output Assembly"
        I --> J["observations dict"]
        E --> J
        F --> J
        G --> J
    end
```

**Sources:** [gibson/core/render/pcrender.py:510-539](), [gibson/envs/env_modalities.py:520-538](), [gibson/envs/env_modalities.py:425-444]()

## Environment Lifecycle Management

The environment system manages complex initialization and cleanup procedures across multiple processes and GPU resources.

### Initialization Sequence

```mermaid
graph TD
    A["Environment.__init__()"] --> B["BaseRobotEnv.__init__()"]
    B --> C["assign_ports()"]
    C --> D["robot_introduce(robot)"]
    D --> E["scene_introduce()"]
    E --> F["setup_rendering_camera()"]
    F --> G["setup_camera_pc()"]
    G --> H["setup_camera_multi()"]
    H --> I["PCRenderer initialization"]
    I --> J["subprocess.Popen(depth_render)"]
    J --> K["ZMQ socket connections"]
    K --> L["Environment ready"]
```

**Sources:** [gibson/envs/env_modalities.py:51-75](), [gibson/envs/env_modalities.py:94-120](), [gibson/envs/env_modalities.py:347-376](), [gibson/envs/env_modalities.py:551-635]()

### Step Execution Pipeline

The step execution coordinates robot actions, physics simulation, and sensor rendering:

| Phase | Component | Key Operations |
|-------|-----------|----------------|
| Action Processing | `robot.apply_action()` | Joint torque/velocity commands |
| Physics Update | `scene.global_step()` | PyBullet simulation step |
| Reward Calculation | `_rewards()` | Progress, collision, energy costs |
| Termination Check | `_termination()` | Alive status, episode limits |
| Observation Rendering | `render_observations()` | Multi-modal sensor data |

**Sources:** [gibson/envs/env_modalities.py:182-228](), [gibson/envs/env_modalities.py:396-434]()

---


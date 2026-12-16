# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [build.sh](build.sh)
- [examples/ros/gibson-ros/goggle.py](examples/ros/gibson-ros/goggle.py)
- [misc/CHANGELOG.md](misc/CHANGELOG.md)
- [misc/agents.gif](misc/agents.gif)
- [setup.py](setup.py)

</details>



## Purpose and Scope

GibsonEnv is a real-world perception simulation environment designed for training embodied AI agents. This system provides a virtual environment that offers real-world experience for learning perception and sensorimotor control by virtualizing real indoor spaces. The environment is named after James J. Gibson, author of "Ecological Approach to Visual Perception" (1979), reflecting the principle: "We must perceive in order to move, but we must also move in order to perceive."

This document provides a comprehensive overview of GibsonEnv's architecture, core components, and system capabilities. For specific installation procedures, see [Installation and Setup](#2). For detailed component documentation, see [Core Architecture](#3), [Datasets and Scenes](#4), [Training and Learning](#5), and [External Integration](#6).

## System Architecture Overview

GibsonEnv consists of six major subsystems that work together to provide a complete embodied AI simulation platform:

```mermaid
graph TB
    subgraph "Installation_Build_System" ["Installation & Build System"]
        A["build.sh & setup.py<br/>Docker Installation<br/>Source Installation"]
        A1["Goggles Domain Adaptation<br/>Real-to-Sim Transfer"]
    end
    
    subgraph "Core_Simulation_Framework" ["Core Simulation Framework"]
        B["Environment Hierarchy<br/>BaseRobotEnv → CameraRobotEnv"]
        B1["Multi-modal Sensors<br/>RGB, Depth, Normal, Semantics"]
        B2["Robot Physics<br/>BaseRobot, BodyPart, Joint"]
    end
    
    subgraph "Rendering_Pipeline" ["3D Rendering Pipeline"]
        C["Low-level C++/CUDA Renderer<br/>depth_render executable"]
        C1["PCRenderer Python Interface<br/>ZeroMQ Communication"]
        C2["CUDA Processing<br/>Point Cloud → 2D Images"]
    end
    
    subgraph "Dataset_Scene_System" ["Dataset & Scene System"]
        D["ViewDataSet3D<br/>572 Spaces, 1440 Floors"]
        D1["Physics Scene Building<br/>PyBullet Integration"]
        D2["YAML Configuration<br/>Environment Parameters"]
    end
    
    subgraph "Training_Learning" ["Training & Learning"]
        E["PPO1/PPO2 Training<br/>Reinforcement Learning"]
        E1["Policy Networks<br/>MLP, CNN Policies"]
        E2["Distributed Training<br/>MPI Support"]
    end
    
    subgraph "External_Integration" ["External Integration"]
        F["ROS Integration<br/>gibson-ros package"]
        F1["Real Robot Deployment<br/>Navigation Stack"]
        F2["Web UI & Visualization<br/>Remote Monitoring"]
    end
    
    A --> B
    A1 --> F1
    B --> B1
    B --> B2
    B1 --> C1
    C1 --> C
    C --> C2
    B --> D1
    D --> D1
    D2 --> B
    B --> E
    E --> E1
    E --> E2
    B --> F
    F --> F1
    B1 --> F2
```

**Sources:** [README.md:1-488](), [build.sh:1-166](), [setup.py:17-47]()

## Core Capabilities

### Multi-Modal Perception
GibsonEnv provides comprehensive sensory modalities for embodied agents:

| Modality | Description | Configuration Key |
|----------|-------------|------------------|
| RGB | Standard color camera output | `rgb_filled` |
| Depth | Distance measurements | `depth` |
| Surface Normals | Geometric surface information | `normal` |
| Semantics | Pixel-wise semantic labels | `semantics` |
| Non-visual | Proprioceptive sensor data | `nonviz_sensor` |

### Supported Robot Platforms

```mermaid
graph LR
    subgraph "Locomotion_Types" ["Robot Locomotion Types"]
        A["Wheeled Robots"]
        B["Quadruped Robots"] 
        C["Bipedal Robots"]
        D["Aerial Robots"]
    end
    
    subgraph "Specific_Robots" ["Specific Robot Models"]
        A1["HuskyNavigateEnv<br/>Clearpath Husky"]
        A2["TurtlebotNavigateEnv<br/>ROS TurtleBot"]
        B1["AntNavigateEnv<br/>Mujoco Ant"]
        B2["MinitaurNavigateEnv<br/>Ghost Minitaur"]
        C1["HumanoidNavigateEnv<br/>Mujoco Humanoid"]
        D1["Quadrotor<br/>Aerial Vehicle"]
    end
    
    A --> A1
    A --> A2
    B --> B1
    B --> B2
    C --> C1
    D --> D1
```

**Sources:** [README.md:344-360](), [README.md:366-387]()

## Data Flow Architecture

The system processes data through multiple interconnected pipelines:

```mermaid
flowchart TD
    subgraph "Input_Layer" ["Input Data Sources"]
        A1["Gibson_Dataset<br/>gibson/assets/dataset"]
        A2["YAML_Config<br/>examples/configs/*.yaml"]
        A3["Robot_Models<br/>URDF/MJCF Files"]
    end
    
    subgraph "Core_Processing" ["Core Processing Layer"]
        B1["ViewDataSet3D<br/>Scene Loading"]
        B2["Environment_Classes<br/>*NavigateEnv"]
        B3["PyBullet_Client<br/>Physics Simulation"]
    end
    
    subgraph "Rendering_Layer" ["Rendering Processing"]
        C1["PCRenderer<br/>Python Interface"]
        C2["depth_render<br/>C++ Executable"]
        C3["CompletionNet<br/>Neural Filler"]
    end
    
    subgraph "Training_Layer" ["Training Pipeline"]
        D1["PPO_Algorithms<br/>baselines integration"]
        D2["Policy_Networks<br/>CNN/MLP"]
        D3["Model_Checkpoints<br/>Trained Policies"]
    end
    
    subgraph "Output_Layer" ["Output & Deployment"]
        E1["Goggles_Transform<br/>goggle.py"]
        E2["ROS_Nodes<br/>gibson-ros"]
        E3["Web_Interface<br/>web_ui.py"]
    end
    
    A1 --> B1
    A2 --> B2
    A3 --> B3
    B1 --> C1
    B2 --> C1
    B3 --> C1
    C1 --> C2
    C2 --> C3
    C1 --> D1
    B2 --> D1
    D1 --> D2
    D2 --> D3
    D3 --> E1
    E1 --> E2
    C1 --> E3
```

**Sources:** [README.md:78-81](), [README.md:421-447](), [examples/ros/gibson-ros/goggle.py:36-107]()

## Technical Stack

### Core Dependencies
The system is built on several key technologies:

```mermaid
graph TB
    subgraph "Graphics_Rendering" ["Graphics & Rendering"]
        GR1["OpenGL/CUDA<br/>Low-level rendering"]
        GR2["PyBullet 1.9.4<br/>Physics simulation"]
        GR3["OpenCV<br/>Image processing"]
    end
    
    subgraph "Machine_Learning" ["Machine Learning"]
        ML1["PyTorch<br/>Neural networks"]
        ML2["OpenAI Gym 0.9.4<br/>RL interface"]
        ML3["OpenAI Baselines<br/>PPO algorithms"]
    end
    
    subgraph "Communication" ["Communication & UI"]
        COM1["ZeroMQ<br/>Inter-process comm"]
        COM2["ROS<br/>Robot integration"]
        COM3["Pygame<br/>User interface"]
    end
    
    subgraph "Infrastructure" ["Infrastructure"]
        INF1["Docker<br/>Containerization"]
        INF2["CUDA ≥ 8.0<br/>GPU acceleration"]
        INF3["Ubuntu ≥ 14.04<br/>Operating system"]
    end
```

**Sources:** [setup.py:23-42](), [README.md:60-76](), [build.sh:63-87]()

## Gibson Database

The environment includes a comprehensive database of real-world indoor spaces:

| Component | Count | Description |
|-----------|-------|-------------|
| Total Spaces | 572 | Unique indoor environments |
| Total Floors | 1440 | Individual floor plans |
| Core Subset | 39 | Included in base installation |
| Semantic Spaces | Variable | Stanford 2D3DS and Matterport3D annotated |

The database supports multiple semantic annotation formats and provides diverse real-world scenarios for training robust perception systems.

**Sources:** [README.md:30-33](), [README.md:78-81](), [README.md:331-341]()

## Performance Characteristics

GibsonEnv is optimized for high-throughput training with GPU acceleration:

| Configuration | 128x128 | 256x256 | 512x512 |
|---------------|---------|---------|---------|
| RGBD Rendering | 109.1 FPS | 58.5 FPS | 26.5 FPS |
| Depth Only | 253.0 FPS | 197.9 FPS | 124.7 FPS |
| Multi-process (8 workers) | 113 FPS | 138.5 FPS | 72.5 FPS |

The system scales effectively across multiple processes and supports various resolution configurations for different training requirements.

**Sources:** [README.md:211-324]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [build.sh](build.sh)
- [examples/demo/play_husky_parallel.py](examples/demo/play_husky_parallel.py)
- [examples/ros/gibson-ros/goggle.py](examples/ros/gibson-ros/goggle.py)
- [gibson/.gitignore](gibson/.gitignore)
- [gibson/core/channels/.gitignore](gibson/core/channels/.gitignore)
- [gibson/data/.gitignore](gibson/data/.gitignore)
- [misc/CHANGELOG.md](misc/CHANGELOG.md)
- [misc/agents.gif](misc/agents.gif)
- [setup.py](setup.py)

</details>



This document covers the installation process for GibsonEnv, including system requirements, dependency management, and configuration. GibsonEnv supports two primary installation methods: Docker-based deployment (recommended) and building from source. For information about environment configuration after installation, see [Environment Configuration](#5.2). For details about the core architecture components, see [Core Architecture](#3).

## Installation Methods Overview

GibsonEnv provides two installation pathways designed for different deployment scenarios and user requirements:

```mermaid
flowchart TD
    Start["Installation Decision"] --> Docker{"Use Docker?"}
    Docker -->|Yes| DockerPath["Docker Installation"]
    Docker -->|No| SourcePath["Source Installation"]
    
    DockerPath --> DockerPull["Pull Pre-built Image"]
    DockerPath --> DockerBuild["Build Custom Image"]
    
    SourcePath --> SysReq["Check System Requirements"]
    SysReq --> InstallDeps["Install Dependencies"]
    InstallDeps --> BuildLocal["Run build_local"]
    BuildLocal --> PipInstall["pip install -e ."]
    
    DockerPull --> DataMount["Mount Dataset"]
    DockerBuild --> DataMount
    PipInstall --> DataDownload["Download Assets"]
    DataMount --> Verify["Verify Installation"]
    DataDownload --> Verify
    
    Verify --> Complete["Installation Complete"]
```

**Docker Installation Decision Matrix:**

| Scenario | Docker | Source Build | Reason |
|----------|--------|--------------|---------|
| Production deployment | ✓ | | Containerized, reproducible |
| Development/customization | | ✓ | Direct access to build system |
| CI/CD pipelines | ✓ | | Consistent environment |
| Research/experimentation | ✓ | | Quick setup, isolated |

Sources: [README.md:57-59](), [README.md:82-127](), [README.md:126-169]()

## System Requirements

### Hardware Requirements

| Component | Docker Installation | Source Installation |
|-----------|-------------------|-------------------|
| Operating System | Ubuntu 16.04 | Ubuntu >= 14.04 |
| GPU | Nvidia GPU with VRAM > 6.0GB | Nvidia GPU with VRAM > 6.0GB |
| Nvidia Driver | >= 384 | >= 375 |
| CUDA | >= 9.0 | >= 8.0 |
| CuDNN | >= v7 | >= v5 |

### Software Dependencies

The build system requires multiple dependency categories:

```mermaid
graph TD
    subgraph "System Dependencies"
        SysDeps["System Packages"]
        SysDeps --> OpenGL["OpenGL Libraries"]
        SysDeps --> Build["Build Tools"]
        SysDeps --> Comms["Communication Libraries"]
    end
    
    subgraph "Python Dependencies"
        PyDeps["Python Packages"]
        PyDeps --> ML["Machine Learning"]
        PyDeps --> Sim["Simulation"]
        PyDeps --> Utils["Utilities"]
    end
    
    subgraph "Build Components"
        BuildComp["Build System"]
        BuildComp --> CUDA["CUDA Components"]
        BuildComp --> CPP["C++ Libraries"]
        BuildComp --> Render["Rendering Pipeline"]
    end
    
    OpenGL --> "libglew-dev, libglm-dev, libglu1-mesa-dev"
    Build --> "cmake, golang, build-essential"
    Comms --> "libzmq3-dev, libopenmpi-dev"
    
    ML --> "torch, torchvision, tensorflow"
    Sim --> "pybullet==1.9.4, gym==0.9.4"
    Utils --> "numpy, opencv-python, pyzmq"
    
    CUDA --> "CUDA Toolkit, nvidia-cuda-toolkit"
    CPP --> "glfw-3.1.2, assimp"
    Render --> "depth_render executable"
```

Sources: [README.md:63-76](), [setup.py:23-42](), [build.sh:75-86]()

## Docker Installation

### Method 1: Pre-built Image (Recommended)

The quickest installation path uses the pre-built Docker image:

```bash
# Download dataset separately
wget https://storage.googleapis.com/gibson_scenes/dataset.tar.gz

# Pull pre-built image
docker pull xf1280/gibson:0.3.1

# Enable X11 forwarding
xhost +local:root

# Run container with dataset mount
docker run --runtime=nvidia -ti --rm -e DISPLAY \
  -v /tmp/.X11-unix:/tmp/.X11-unix \
  -v <host_path_to_dataset>:/root/mount/gibson/gibson/assets/dataset \
  xf1280/gibson:0.3.1
```

### Method 2: Build Custom Image

For customization or development, build from the provided `Dockerfile`:

```bash
git clone https://github.com/StanfordVL/GibsonEnv.git
cd GibsonEnv
./download.sh  # Downloads and extracts assets
docker build . -t gibson
```

The `Dockerfile` build process follows this sequence:

```mermaid
sequenceDiagram
    participant User
    participant Docker
    participant BuildScript as "build.sh"
    participant Assets as "Asset Download"
    
    User->>Docker: docker build . -t gibson
    Docker->>Docker: Install CUDA base (nvidia/cudagl:9.0)
    Docker->>Docker: Install miniconda
    Docker->>Docker: Install Python packages
    Docker->>Docker: Install system dependencies
    Docker->>Docker: ADD source code
    Docker->>BuildScript: bash build.sh build_local
    BuildScript->>BuildScript: Build GLFW libraries
    BuildScript->>BuildScript: Build CUDA renderer
    Docker->>Docker: pip install -e .
    Docker->>User: Image ready
```

### Headless Server Deployment

For deployment on servers without displays, GibsonEnv supports X11VNC:

1. Install `nvidia-docker2` and `x11vnc`
2. Run X server and `x11vnc` on DISPLAY :0
3. Launch container with X11 socket mount
4. Access via `hostname:5900`

Sources: [README.md:82-127](), [Dockerfile:1-76](), [README.md:112-125]()

## Source Installation

### Dependency Installation

The source build requires manual dependency management:

```bash
# System packages (as root or with sudo)
apt-get update
apt-get install libglew-dev libglm-dev libassimp-dev xorg-dev libglu1-mesa-dev \
  libboost-dev mesa-common-dev freeglut3-dev libopenmpi-dev cmake golang \
  libjpeg-turbo8-dev wmctrl xdotool libzmq3-dev zlib1g-dev
```

### Python Environment Setup

Recommended Python 3.5 environment with conda:

```bash
conda create -n py35 python=3.5 anaconda
source activate py35
conda install -c conda-forge opencv
pip install http://download.pytorch.org/whl/cu90/torch-0.3.1-cp35-cp35m-linux_x86_64.whl
pip install torchvision==0.2.0
pip install tensorflow==1.3
```

### Build Process

The build system consists of multiple components managed by `build.sh`:

```mermaid
graph LR
    subgraph "build.sh Functions"
        BuildLocal["build_local()"]
        Install["install()"]
        VerifyCuda["verify_cuda()"]
        VerifyConda["verify_conda()"]
    end
    
    subgraph "Build Targets"
        GLFW["GLFW Library"]
        CudaRender["CUDA Renderer"]
        PythonPkg["Python Package"]
    end
    
    subgraph "External Dependencies"
        GLFWSrc["glfw-3.1.2.zip"]
        CudaSamples["CUDA Samples"]
        Baselines["OpenAI Baselines"]
    end
    
    BuildLocal --> GLFW
    BuildLocal --> CudaRender
    Install --> BuildLocal
    Install --> Baselines
    
    GLFW --> GLFWSrc
    CudaRender --> "gibson/core/render/build_cuda.sh"
    VerifyCuda --> CudaSamples
```

Execute the build sequence:

```bash
git clone https://github.com/StanfordVL/GibsonEnv.git
cd GibsonEnv
./download.sh                    # Download assets
./build.sh build_local          # Build C++/CUDA components  
pip install -e .               # Install Python package
```

### Build System Components

The `build_local()` function in `build.sh` performs these operations:

1. **GLFW Library Build**: Downloads and compiles GLFW 3.1.2 for window management
2. **CUDA Renderer Build**: Compiles the depth rendering pipeline using `build_cuda.sh`
3. **CMake Configuration**: Sets up build environment with debug configuration

Key build paths:
- GLFW source: `gibson/core/channels/external/glfw-3.1.2/`
- Build directory: `gibson/core/channels/build/`
- CUDA renderer: `gibson/core/render/`

Sources: [README.md:126-169](), [build.sh:92-110](), [setup.py:17-47]()

## Asset and Dataset Management

### Core Assets Download

The `download.sh` script retrieves essential assets:

```bash
# Core assets (~2GB)
wget https://storage.googleapis.com/gibson_scenes/assets_core_v2.tar.gz
tar -zxf assets_core_v2.tar.gz -C gibson/
```

### Dataset Structure

```mermaid
graph TD
    Assets["gibson/assets/"] --> Dataset["dataset/"]
    Assets --> Models["models/"]
    Assets --> Fillers["unfiller_*.pth"]
    
    Dataset --> Spaces["572 spaces"]
    Dataset --> Floors["1440 floors"]
    Models --> Robots["Robot URDF files"]
    Models --> Objects["Scene objects"]
    Fillers --> Neural["Neural completion networks"]
    
    Spaces --> "space1-space8 (included)"
    Spaces --> "Additional spaces (downloadable)"
```

### Extended Datasets

Additional datasets can be integrated:
- **Stanford 2D-3D-Semantics**: Semantic annotations
- **Matterport 3D**: High-quality scanned environments

Sources: [README.md:77-80](), [gibson/data/README.md](), [README.md:31-33]()

## Installation Verification

### Basic Verification

Test the installation with demo scripts:

```bash
# Non-visual navigation test
python examples/demo/play_husky_nonviz.py

# Visual navigation with camera output  
python examples/demo/play_husky_camera.py

# Training verification
python examples/train/train_husky_navigate_ppo2.py
```

### CUDA Verification

The build system includes CUDA verification through `verify_cuda()`:

```bash
./build.sh verify_cuda  # Runs NVIDIA CUDA samples
nvidia-smi              # Check GPU availability
```

### Component Verification Matrix

| Component | Verification Method | Expected Output |
|-----------|-------------------|----------------|
| CUDA | `nvidia-smi` | GPU listing with driver version |
| Python Environment | `import gibson` | No import errors |
| Rendering | Demo scripts | Visual output windows |
| Physics | Navigation demos | Robot movement |
| Dataset | Scene loading | No file errors |

Sources: [README.md:172-208](), [build.sh:3-28](), [examples/demo/play_husky_parallel.py:1-25]()

## Uninstallation

### Docker Cleanup

```bash
# Remove Gibson Docker images
docker images -a | grep "gibson" | awk '{print $3}' | xargs docker rmi
```

### Source Installation Cleanup

```bash
# Remove Python package
pip uninstall gibson

# Clean build artifacts (optional)
rm -rf gibson/core/channels/build/
rm -rf gibson/assets/
```

Sources: [README.md:165-169]()

---

# Page: Core Architecture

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

# Page: Environment System

# Environment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/configs/ant_climb.yaml](examples/configs/ant_climb.yaml)
- [examples/train/train_humanoid_navigate_ppo1.py](examples/train/train_humanoid_navigate_ppo1.py)
- [gibson/core/physics/robot_locomotors.py](gibson/core/physics/robot_locomotors.py)
- [gibson/core/render/pcrender.py](gibson/core/render/pcrender.py)
- [gibson/envs/env_bases.py](gibson/envs/env_bases.py)
- [gibson/envs/env_modalities.py](gibson/envs/env_modalities.py)
- [gibson/envs/husky_env.py](gibson/envs/husky_env.py)
- [gibson/learn/completion.py](gibson/learn/completion.py)
- [gibson/utils/test_env.py](gibson/utils/test_env.py)

</details>



The Environment System forms the core simulation framework of GibsonEnv, implementing a hierarchical structure of OpenAI Gym-compatible environments that support multi-modal sensor observations and robot embodiment. This system orchestrates the integration between robot physics, 3D rendering, and sensor data processing to create realistic simulation environments for embodied AI training.

For information about robot physics and locomotion implementations, see [Robot Physics and Locomotion](#3.2). For details about the underlying 3D rendering pipeline, see [3D Rendering Pipeline](#3.3).

## Environment Class Hierarchy

The environment system implements a three-tier inheritance hierarchy that progressively adds functionality from basic environment management to advanced multi-modal sensing capabilities.

```mermaid
classDiagram
    class BaseEnv {
        +physicsClientId
        +scene
        +robot
        +gui
        +model_id
        +_reset()
        +create_scene()
        +parse_config()
    }
    
    class BaseRobotEnv {
        +action_space
        +observation_space
        +sensor_space
        +robot_tracking_id
        +port_rgb
        +port_depth
        +port_normal
        +port_sem
        +assign_ports()
        +robot_introduce()
        +scene_introduce()
        +get_eye_pos_orientation()
    }
    
    class CameraRobotEnv {
        +r_camera_rgb: PCRenderer
        +r_camera_mul
        +render_rgb_filled
        +render_depth
        +render_normal
        +render_semantics
        +windowsz
        +setup_rendering_camera()
        +setup_camera_pc()
        +setup_camera_multi()
        +render_observations()
    }
    
    class SemanticRobotEnv {
        +semantic_client
        +semantic_pos
        +semantic_server
        +setup_semantic_parser()
        +dist_to_semantic_pos()
        +get_close_semantic_pos()
    }

    BaseEnv <|-- BaseRobotEnv
    BaseRobotEnv <|-- CameraRobotEnv
    CameraRobotEnv <|-- SemanticRobotEnv
```

**BaseEnv** provides fundamental environment management including PyBullet physics client setup, scene creation, and basic Gym interface compliance. **BaseRobotEnv** adds robot integration, action/observation space management, and multi-port rendering coordination. **CameraRobotEnv** implements the complete multi-modal sensor pipeline with RGB, depth, normal, and semantic rendering. **SemanticRobotEnv** extends this with semantic object detection and navigation capabilities.

Sources: [gibson/envs/env_bases.py:22-222](), [gibson/envs/env_modalities.py:45-813]()

## Multi-Modal Sensor Configuration

The environment system supports configurable multi-modal sensor outputs through a port-based rendering architecture that coordinates multiple rendering processes.

```mermaid
flowchart TD
    config["Configuration YAML"]
    env["CameraRobotEnv"]
    
    subgraph "Port Assignment"
        port_rgb["port_rgb (5556)"]
        port_depth["port_depth (5555)"]
        port_normal["port_normal (5554)"]
        port_sem["port_sem (5553)"]
        port_ui["port_ui (5552)"]
    end
    
    subgraph "Rendering Processes"
        pcrender["PCRenderer (RGB + Prefilled)"]
        depth_render["depth_render executable"]
        normal_render["depth_render --normal"]
        semantic_render["depth_render --semantics"]
    end
    
    subgraph "Output Modalities"
        rgb_filled["rgb_filled"]
        rgb_prefilled["rgb_prefilled"]
        depth["depth"]
        normal["normal"]
        semantics["semantics"]
        nonviz_sensor["nonviz_sensor"]
    end
    
    config -->|"output: [rgb_filled, depth, normal]"| env
    env --> port_rgb
    env --> port_depth
    env --> port_normal
    env --> port_sem
    
    port_rgb --> pcrender
    port_depth --> depth_render
    port_normal --> normal_render
    port_sem --> semantic_render
    
    pcrender --> rgb_filled
    pcrender --> rgb_prefilled
    depth_render --> depth
    normal_render --> normal
    semantic_render --> semantics
    env --> nonviz_sensor
```

The `assign_ports()` method in **BaseRobotEnv** allocates sequential ports for each rendering modality, enabling parallel rendering processes. The `_require_camera_input` flag determines which rendering processes are initialized based on the configured output modalities.

Sources: [gibson/envs/env_modalities.py:76-93](), [gibson/envs/env_modalities.py:311-330](), [gibson/envs/env_modalities.py:637-677]()

## Robot Integration and Observation Spaces

The environment system dynamically configures observation and action spaces based on the introduced robot and requested sensor modalities.

| Component | Description | Configuration Source |
|-----------|-------------|---------------------|
| `action_space` | Robot's motor control dimensions | `robot.action_space` |
| `observation_space` | Visual sensor dimensions | `robot.observation_space` (resolution-based) |
| `sensor_space` | Non-visual sensor dimensions | `robot.sensor_space` |
| `render_*` arrays | Multi-modal output buffers | `windowsz` x `windowsz` x channels |

```mermaid
sequenceDiagram
    participant Env as "CameraRobotEnv"
    participant Robot as "WalkerBase Robot"
    participant Renderer as "PCRenderer"
    participant Physics as "PyBullet"
    
    Env->>Robot: robot_introduce(robot)
    Robot->>Env: action_space, observation_space, sensor_space
    Env->>Env: setup_rendering_camera()
    Env->>Renderer: PCRenderer(port, sources, depths)
    
    loop "Environment Step"
        Env->>Robot: apply_action(action)
        Robot->>Physics: set_motor_torque/velocity
        Physics->>Physics: global_step()
        Env->>Robot: get_eye_pos_orientation()
        Env->>Renderer: renderOffScreen(pose, k_views)
        Renderer->>Env: rgb, depth, normal, semantics
        Env->>Robot: calc_state()
        Robot->>Env: nonviz_sensor data
        Env->>Env: render_observations()
    end
```

The `robot_introduce()` method establishes the robot-environment binding and configures observation spaces. The `render_observations()` method coordinates multi-modal sensor data collection and returns a dictionary with keys matching the configured output modalities.

Sources: [gibson/envs/env_modalities.py:94-133](), [gibson/envs/env_modalities.py:347-350](), [gibson/envs/env_modalities.py:510-549]()

## Rendering Pipeline Integration

**CameraRobotEnv** orchestrates two parallel rendering pipelines: the **PCRenderer** for RGB and neural completion, and C++ **depth_render** executables for depth, normal, and semantic modalities.

```mermaid
flowchart LR
    subgraph "Python Process"
        eye_pos["get_eye_pos_orientation()"]
        pcrender["PCRenderer"]
        zmq_client["ZMQ Client Sockets"]
    end
    
    subgraph "C++ Processes"
        depth_exec["depth_render executable"]
        normal_exec["depth_render --normal"]
        semantic_exec["depth_render --semantics"]
    end
    
    subgraph "Neural Networks"
        completion["CompletionNet"]
        filler["use_filler flag"]
    end
    
    eye_pos --> pcrender
    eye_pos --> zmq_client
    
    zmq_client -->|"TCP/JSON pose"| depth_exec
    zmq_client -->|"TCP/JSON pose"| normal_exec
    zmq_client -->|"TCP/JSON pose"| semantic_exec
    
    depth_exec -->|"numpy arrays"| zmq_client
    normal_exec -->|"numpy arrays"| zmq_client
    semantic_exec -->|"numpy arrays"| zmq_client
    
    pcrender --> completion
    filler --> completion
    completion --> pcrender
    
    zmq_client --> pcrender
    pcrender --> eye_pos
```

The `setup_camera_pc()` method initializes the **PCRenderer** with viewpoint data from **ViewDataSet3D**, while `setup_camera_multi()` spawns C++ rendering processes. ZeroMQ sockets provide inter-process communication for pose data and rendered results.

Sources: [gibson/envs/env_modalities.py:551-636](), [gibson/envs/env_modalities.py:637-677](), [gibson/core/render/pcrender.py:98-500]()

## Environment Configuration System

Environments are configured through YAML files that specify robot parameters, output modalities, and rendering settings.

```yaml
# Example configuration structure
envname: HuskyNavigateEnv
model_id: space7
resolution: 128
fov: 1.57

output: [nonviz_sensor, rgb_filled, depth, normal]
use_filler: true
display_ui: false

robot_scale: 0.6
is_discrete: true
initial_pos: [0, 0, 0.5]
target_pos: [5, 5, 0.5]

speed:
  timestep: 0.01
  frameskip: 1

mode: headless  # gui|headless|web_ui
```

The `parse_config()` method in **BaseEnv** loads YAML configuration and validates required parameters. Environment subclasses like **HuskyNavigateEnv** inherit this configuration system and extend it with environment-specific parameters.

Sources: [gibson/envs/env_bases.py:64-67](), [gibson/envs/husky_env.py:32-44](), [examples/configs/ant_climb.yaml:1-32]()

---

# Page: Robot Physics and Locomotion

# Robot Physics and Locomotion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/configs/minitaur_navigate_nonviz.yaml](examples/configs/minitaur_navigate_nonviz.yaml)
- [examples/configs/play/play_jr2_nonviz.yaml](examples/configs/play/play_jr2_nonviz.yaml)
- [examples/configs/play/play_minitaur_nonviz.yaml](examples/configs/play/play_minitaur_nonviz.yaml)
- [examples/demo/controller_minitaur_nonviz.py](examples/demo/controller_minitaur_nonviz.py)
- [examples/demo/play_jr2_nonviz.py](examples/demo/play_jr2_nonviz.py)
- [gibson/core/physics/drivers/minitaur.py](gibson/core/physics/drivers/minitaur.py)
- [gibson/core/physics/motor.py](gibson/core/physics/motor.py)
- [gibson/core/physics/robot_bases.py](gibson/core/physics/robot_bases.py)
- [gibson/envs/ant_env.py](gibson/envs/ant_env.py)
- [gibson/envs/humanoid_env.py](gibson/envs/humanoid_env.py)
- [gibson/envs/minitaur_env.py](gibson/envs/minitaur_env.py)

</details>



This document covers the robot physics abstractions and locomotion mechanisms in GibsonEnv. It focuses on the core robot classes (`BaseRobot`, `BodyPart`, `Joint`) and their integration with the PyBullet physics engine to enable realistic robot simulation and control. For information about the broader environment system that manages robots, see [Environment System](#3.1). For details about 3D rendering and visual aspects, see [3D Rendering Pipeline](#3.3).

## Core Robot Abstractions

GibsonEnv provides a hierarchical abstraction layer over PyBullet's physics simulation, centered around three main classes that encapsulate robot structure and behavior.

### Robot Class Hierarchy

```mermaid
classDiagram
    class BaseRobot {
        +model_file: str
        +robot_name: str
        +parts: dict
        +jdict: dict
        +ordered_joints: list
        +robot_body: BodyPart
        +_load_model()
        +addToScene(bodies)
        +reset()
        +reset_random_pos()
    }
    
    class BodyPart {
        +body_name: str
        +bodyIndex: int
        +bodyPartIndex: int
        +scale: float
        +get_position()
        +get_orientation()
        +set_position(position)
        +set_orientation(orientation)
        +speed()
        +contact_list()
    }
    
    class Joint {
        +joint_name: str
        +bodyIndex: int
        +jointIndex: int
        +jointType: int
        +lowerLimit: float
        +upperLimit: float
        +get_state()
        +set_state(x, vx)
        +set_position(position)
        +set_velocity(velocity)
        +set_torque(torque)
    }
    
    BaseRobot *-- BodyPart : contains
    BaseRobot *-- Joint : contains
```

Sources: [gibson/core/physics/robot_bases.py:33-164]()

### BaseRobot Class

The `BaseRobot` class serves as the foundation for all robot implementations in GibsonEnv. It handles model loading, scene integration, and provides common robot functionality.

**Key Responsibilities:**
- **Model Loading**: Supports both URDF and MJCF model formats through PyBullet
- **Scene Integration**: Manages robot placement and physics body creation via `addToScene()`
- **Component Management**: Maintains dictionaries of robot parts and joints
- **Reset Functionality**: Provides position and orientation reset with optional randomization

**Core Methods:**
- `_load_model()`: Loads robot model using PyBullet's `loadURDF()` or `loadMJCF()`
- `addToScene(bodies)`: Processes PyBullet bodies to create `BodyPart` and `Joint` objects
- `reset()`: Resets robot to initial configuration with optional pose randomization
- `reset_random_pos()`: Applies random perturbations to initial pose based on configuration

Sources: [gibson/core/physics/robot_bases.py:33-164]()

### BodyPart Class

The `BodyPart` class wraps PyBullet body components and provides a unified interface for position, orientation, and physics state management.

**Key Features:**
- **Coordinate Scaling**: Handles conversion between simulation and real-world coordinates
- **State Management**: Provides getters/setters for position, orientation, and velocity
- **Contact Detection**: Interfaces with PyBullet's contact point system
- **Pose Utilities**: Includes `Pose_Helper` for convenient coordinate transformations

**Core Methods:**
- `get_position()` / `set_position()`: Position management in real-world scale
- `get_orientation()` / `set_orientation()`: Quaternion-based orientation control
- `speed()` / `angular_speed()`: Linear and angular velocity queries
- `contact_list()`: Returns PyBullet contact points for collision detection

Sources: [gibson/core/physics/robot_bases.py:179-273]()

### Joint Class

The `Joint` class abstracts PyBullet joint mechanics and provides high-level control interfaces for robot actuation.

**Control Modes:**
- **Position Control**: Target position with PD control
- **Velocity Control**: Direct velocity commands
- **Torque Control**: Raw torque application

**Key Features:**
- **Joint Limits**: Respects URDF-defined position and velocity limits
- **Scaling Support**: Handles coordinate scaling for prismatic joints
- **State Management**: Position, velocity, and force state queries
- **Motor Control**: Unified interface for different actuation modes

**Core Methods:**
- `get_state()` / `set_state()`: Joint position and velocity management
- `set_position()` / `set_velocity()` / `set_torque()`: Control mode interfaces
- `get_relative_state()`: Normalized joint state relative to limits
- `disable_motor()`: Motor deactivation for passive joints

Sources: [gibson/core/physics/robot_bases.py:275-367]()

## PyBullet Physics Integration

GibsonEnv integrates tightly with PyBullet's physics engine to provide realistic robot simulation with accurate dynamics, collision detection, and motor control.

### Physics Pipeline

```mermaid
flowchart TD
    A["URDF/MJCF Model"] --> B["BaseRobot._load_model()"]
    B --> C["p.loadURDF() / p.loadMJCF()"]
    C --> D["PyBullet Body IDs"]
    D --> E["BaseRobot.addToScene()"]
    E --> F["BodyPart Creation"]
    E --> G["Joint Creation"]
    F --> H["Position/Orientation Control"]
    G --> I["Motor Control"]
    H --> J["PyBullet Physics Step"]
    I --> J
    J --> K["Contact Detection"]
    J --> L["State Updates"]
    K --> M["Collision Response"]
    L --> N["Sensor Feedback"]
```

Sources: [gibson/core/physics/robot_bases.py:115-121](), [gibson/core/physics/robot_bases.py:54-113]()

### Model Loading and Scaling

The physics integration supports multiple model formats and scaling:

- **URDF Models**: Standard robotics format with joint definitions and collision geometry
- **MJCF Models**: MuJoCo format with advanced physics properties
- **Scaling Support**: Real-world to simulation coordinate mapping via `scale` parameter
- **Self-Collision**: Configurable self-collision detection using PyBullet flags

**Loading Process:**
```python
# URDF loading with scaling
self.robot_ids = (p.loadURDF(model_path, globalScaling=self.scale), )

# MJCF loading with collision flags  
self.robot_ids = p.loadMJCF(model_path, flags=p.URDF_USE_SELF_COLLISION)
```

Sources: [gibson/core/physics/robot_bases.py:116-120]()

## Robot Types and Locomotion

GibsonEnv supports multiple robot types, each with specialized locomotion capabilities and control schemes.

### Supported Robot Types

| Robot Type | Locomotion | DOF | Control Mode | Environment Classes |
|------------|------------|-----|--------------|-------------------|
| Ant | Quadruped Walking | 8 | Torque/Position | `AntNavigateEnv`, `AntClimbEnv` |
| Humanoid | Bipedal Walking | 17 | Torque/Position | `HumanoidNavigateEnv` |
| Minitaur | Quadruped Running | 8 | PD/Torque | `MinitaurNavigateEnv` |
| Husky | Wheeled | 4 | Velocity | `HuskyNavigateEnv` |
| Turtlebot | Differential Drive | 2 | Velocity | `TurtlebotNavigateEnv` |

### Robot Locomotion Architecture

```mermaid
flowchart LR
    A["Environment Action"] --> B["Robot.apply_action()"]
    B --> C["Motor Command Processing"]
    C --> D["Joint Control"]
    D --> E["PyBullet Motor Control"]
    E --> F["Physics Simulation"]
    F --> G["Contact Forces"]
    F --> H["Body Dynamics"]
    G --> I["Foot Contact Detection"]
    H --> J["Position Updates"]
    I --> K["Stability Analysis"]
    J --> L["Sensor Feedback"]
    K --> L
```

Sources: [gibson/envs/ant_env.py:26-111](), [gibson/envs/humanoid_env.py:23-106](), [gibson/envs/minitaur_env.py:50-194]()

### Ant Quadruped Locomotion

The Ant robot demonstrates sophisticated quadruped locomotion with torque-based control:

**Key Features:**
- **8-DOF Control**: Hip and ankle joints for each leg
- **Foot Contact Detection**: Ground contact monitoring for stability
- **Reward-Based Learning**: Progress and efficiency-based reward functions
- **Climbing Variants**: Specialized `AntClimber` for vertical navigation

**Control Implementation:**
- Actions map directly to joint torques
- Electricity cost penalizes excessive motor usage
- Joint limit constraints prevent overextension
- Foot collision detection ensures ground contact

Sources: [gibson/envs/ant_env.py:42-94](), [gibson/core/physics/robot_locomotors.py]()

### Humanoid Bipedal Locomotion

Humanoid robots feature complex bipedal walking with balance control:

**Key Features:**
- **17-DOF Control**: Full-body joint control including arms
- **Balance Monitoring**: Pitch and height-based stability detection
- **Gait Control**: Coordinated leg movement for walking
- **Fall Detection**: Automatic episode termination on falls

**Locomotion Mechanics:**
- Position and velocity control for joints
- Center of mass tracking for balance
- Foot placement planning for stability
- Dynamic balance recovery

Sources: [gibson/envs/humanoid_env.py:41-90]()

### Minitaur Quadruped

Minitaur represents an advanced quadruped with sophisticated motor control:

**Key Features:**
- **Accurate Motor Model**: DC motor physics simulation
- **PD Control**: Position control with proportional-derivative feedback
- **Leg Model**: Simplified leg kinematics for gait planning
- **Motor Limits**: Realistic torque and velocity constraints

**Control Modes:**
- **Position Control**: Target joint angles with PD feedback
- **Torque Control**: Direct motor torque commands
- **Velocity Control**: Joint velocity targets
- **Leg Model**: High-level leg motion primitives

Sources: [gibson/core/physics/drivers/minitaur.py:24-609]()

## Motor Control and Actuation

GibsonEnv provides sophisticated motor control systems that bridge high-level robot commands to low-level physics simulation.

### Motor Control Architecture

```mermaid
flowchart TD
    A["High-Level Action"] --> B["Robot.apply_action()"]
    B --> C["Motor Command Processing"]
    C --> D{"Control Mode"}
    D -->|Position| E["PD Controller"]
    D -->|Velocity| F["Velocity Control"]  
    D -->|Torque| G["Direct Torque"]
    E --> H["MotorModel.convert_to_torque()"]
    F --> I["p.setJointMotorControl2()"]
    G --> I
    H --> I
    I --> J["PyBullet Physics"]
    J --> K["Joint State Updates"]
    K --> L["Sensor Feedback"]
```

Sources: [gibson/core/physics/drivers/minitaur.py:380-472](), [gibson/core/physics/motor.py:14-104]()

### Accurate Motor Model

The `MotorModel` class provides realistic DC motor simulation with electrical and mechanical properties:

**Motor Physics:**
- **Back-EMF**: Voltage reduction due to motor rotation
- **Current Limiting**: Realistic current-torque relationships
- **Thermal Protection**: Motor shutdown on overheating
- **PD Control**: Proportional-derivative position feedback

**Key Parameters:**
- `MOTOR_VOLTAGE`: 16.0V nominal operating voltage
- `MOTOR_RESISTANCE`: 0.186Ω internal resistance  
- `MOTOR_TORQUE_CONSTANT`: 0.0954 N⋅m/A torque constant
- `OBSERVED_TORQUE_LIMIT`: 5.7 N⋅m maximum torque

**Control Equation:**
```python
torque = kp * (target_angle - current_angle) - kd * current_velocity
actual_torque = f(pwm, back_emf, current_limits)
```

Sources: [gibson/core/physics/motor.py:14-104]()

### Joint Motor Control

The `Joint` class provides multiple control interfaces that map to PyBullet's motor control system:

**Position Control:**
```python
p.setJointMotorControl2(bodyIndex, jointIndex, p.POSITION_CONTROL,
                       targetPosition=position, positionGain=kp, velocityGain=kd)
```

**Velocity Control:**
```python  
p.setJointMotorControl2(bodyIndex, jointIndex, p.VELOCITY_CONTROL,
                       targetVelocity=velocity)
```

**Torque Control:**
```python
p.setJointMotorControl2(bodyIndex, jointIndex, p.TORQUE_CONTROL,
                       force=torque)
```

Sources: [gibson/core/physics/robot_bases.py:319-341]()

## Physics Simulation Configuration

GibsonEnv provides extensive configuration options for physics simulation accuracy and performance tuning.

### Simulation Parameters

**Time Step Configuration:**
- **Standard**: 1/88 Hz (0.011 seconds) for real-time performance
- **Accurate**: 1/500 Hz (0.002 seconds) for precise motor control
- **Action Repeat**: Multiple physics steps per action for stability

**Solver Configuration:**
- **Solver Iterations**: 5-300 iterations for constraint resolution
- **Collision Detection**: Continuous collision detection for fast objects
- **Contact Processing**: Multi-contact resolution for stable grasping

**Example Configuration:**
```yaml
speed:
  timestep: 0.001    # 1ms time step
  frameskip: 4       # 4 physics steps per action

robot_scale: 1.0     # Real-world scaling
```

Sources: [examples/configs/minitaur_navigate_nonviz.yaml:26-28](), [gibson/core/physics/drivers/minitaur.py:109-122]()

### Contact and Collision Handling

The physics system provides comprehensive contact detection and response:

**Contact Detection:**
- Per-body contact point queries via `p.getContactPoints()`
- Ground contact identification for locomotion
- Self-collision detection for complex robots
- Contact force and normal computation

**Collision Response:**
- Automatic collision resolution by PyBullet solver
- Friction and restitution parameter support
- Contact constraint generation for stable contacts
- Penetration depth correction

Sources: [gibson/core/physics/robot_bases.py:271-273](), [gibson/envs/ant_env.py:48-60]()

---

# Page: 3D Rendering Pipeline

# 3D Rendering Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/configs/play/play_husky_camera.yaml](examples/configs/play/play_husky_camera.yaml)
- [gibson/core/channels/CMakeLists.txt](gibson/core/channels/CMakeLists.txt)
- [gibson/core/channels/common/MTLobjloader.cpp](gibson/core/channels/common/MTLobjloader.cpp)
- [gibson/core/channels/common/MTLobjloader.hpp](gibson/core/channels/common/MTLobjloader.hpp)
- [gibson/core/channels/common/MTLplyloader.cpp](gibson/core/channels/common/MTLplyloader.cpp)
- [gibson/core/channels/common/MTLplyloader.hpp](gibson/core/channels/common/MTLplyloader.hpp)
- [gibson/core/channels/common/MTLtexture.cpp](gibson/core/channels/common/MTLtexture.cpp)
- [gibson/core/channels/common/MTLtexture.hpp](gibson/core/channels/common/MTLtexture.hpp)
- [gibson/core/channels/common/objloader.cpp](gibson/core/channels/common/objloader.cpp)
- [gibson/core/channels/common/vboindexer.cpp](gibson/core/channels/common/vboindexer.cpp)
- [gibson/core/channels/common/vboindexer.hpp](gibson/core/channels/common/vboindexer.hpp)
- [gibson/core/channels/depth_render/render.cpp](gibson/core/channels/depth_render/render.cpp)
- [gibson/core/physics/scene_building.py](gibson/core/physics/scene_building.py)
- [gibson/core/render/render_cuda_filter.cu](gibson/core/render/render_cuda_filter.cu)
- [gibson/data/datasets.py](gibson/data/datasets.py)

</details>



The 3D rendering pipeline provides GPU-accelerated visual sensor simulation for GibsonEnv, supporting multi-modal rendering including RGB, depth, surface normals, and semantic segmentation. This system uses a C++/CUDA backend communicating with Python environments via ZeroMQ for high-performance real-time rendering of large-scale 3D scenes.

For information about the higher-level environment system that uses this rendering pipeline, see [Environment System](#3.1). For details about scene loading and dataset management, see [Datasets and Scenes](#4).

## Architecture Overview

The rendering pipeline consists of three main components: a Python interface, ZeroMQ communication layer, and a C++/CUDA rendering backend. The system is designed for parallel processing with multiple render processes serving different sensor modalities.

```mermaid
graph TB
    subgraph "Python Environment"
        A[PCRenderer] --> B["ZeroMQ Socket"]
        A --> C["Port Management"]
    end
    
    subgraph "IPC Communication"
        B --> D["TCP Socket"]
        D --> E["JSON/Binary Messages"]
    end
    
    subgraph "C++ Rendering Backend"
        E --> F["depth_render executable"]
        F --> G["EGL Context Setup"]
        F --> H["3D Model Loading"]
        F --> I["OpenGL Rendering"]
        I --> J["CUDA Processing"]
        J --> K["Multi-modal Output"]
    end
    
    subgraph "GPU Processing"
        L["Point Cloud Transform"] --> M["2D Projection"]
        M --> N["Depth Testing"]
        N --> O["Image Merging"]
        J --> L
    end
    
    K --> E
```

**Sources:** [gibson/core/channels/depth_render/render.cpp:1-1803](), [gibson/core/render/render_cuda_filter.cu:1-581]()

## Communication System

The rendering pipeline uses ZeroMQ for inter-process communication between Python environments and C++ rendering processes. Each rendering modality runs in a separate process bound to a specific TCP port.

### ZeroMQ Message Flow

```mermaid
sequenceDiagram
    participant P as "Python PCRenderer"
    participant Z as "ZMQ Socket"
    participant R as "depth_render Process"
    
    P->>Z: "Camera transformation matrix (4x4)"
    Z->>R: "TCP message on port"
    R->>R: "Parse matrix string"
    R->>R: "Setup OpenGL view matrix"
    R->>R: "Render scene to texture"
    R->>R: "CUDA post-processing"
    R->>Z: "Binary image data"
    Z->>P: "numpy array"
```

### Port Configuration

The system supports multiple simultaneous render processes, each bound to different ports for different rendering modes:

| Rendering Mode | Default Port | Output Format |
|---------------|--------------|---------------|
| RGB | 5556 | 3-channel uint8 |
| Depth | 5557 | 1-channel float32 |
| Surface Normal | 5558 | 3-channel float32 |
| Semantic | 5559 | 3-channel uint32 |

**Sources:** [gibson/core/channels/depth_render/render.cpp:234-238](), [gibson/core/channels/depth_render/render.cpp:687-689]()

## Rendering Executable Components

The `depth_render` executable handles the complete rendering pipeline from 3D model loading to final image output. It supports multiple rendering modes determined by command-line arguments.

### Initialization Sequence

```mermaid
graph TD
    A["main()"] --> B["Parse Command Arguments"]
    B --> C["Setup EGL Context"]
    C --> D["Initialize OpenGL"]
    D --> E["Load 3D Models"]
    E --> F["Setup Framebuffers"]
    F --> G["Create ZMQ Socket"]
    G --> H["Enter Render Loop"]
    
    E --> E1["loadOBJ_MTL()"]
    E --> E2["loadPLY_MTL()"]
    E --> E3["indexVBO_MTL()"]
```

### Command Line Interface

The executable accepts multiple parameters for configuration:

- `--modelpath`: Path to 3D model directory
- `--GPU`: GPU device index for CUDA operations
- `--Width/Height`: Render resolution (default 256x256)
- `--Semantic`: Enable semantic rendering mode
- `--Normal`: Enable surface normal rendering
- `--Port`: ZMQ binding port

**Sources:** [gibson/core/channels/depth_render/render.cpp:219-250](), [gibson/core/channels/depth_render/render.cpp:305-403]()

## CUDA Processing Pipeline

The rendering system uses CUDA kernels for efficient point cloud processing and image manipulation. The pipeline transforms 3D points to 2D projections and handles depth testing and image merging.

### CUDA Kernel Architecture

```mermaid
graph LR
    A["3D Point Cloud"] --> B["to3d_point"]
    B --> C["transform"] 
    C --> D["transform2d"]
    D --> E["render_final"]
    E --> F["merge_sum"]
    F --> G["Final Image"]
    
    H["Multi-view Input"] --> I["selection_sum_weights"]
    I --> F
```

### Key CUDA Operations

The system implements several specialized CUDA kernels:

- **`to3d_point`**: Converts panoramic depth to 3D coordinates using spherical projection
- **`transform`**: Applies camera transformation matrices to 3D points  
- **`transform2d`**: Projects 3D points to 2D screen coordinates with field-of-view scaling
- **`render_final`**: Performs texture mapping and depth testing for final pixel values
- **`merge_sum`**: Combines multiple viewpoints with weighted averaging

**Sources:** [gibson/core/render/render_cuda_filter.cu:177-454](), [gibson/core/render/render_cuda_filter.cu:459-577]()

## 3D Model and Dataset Support

The rendering pipeline supports multiple 3D file formats and semantic annotation systems for comprehensive scene representation.

### Model Loading Pipeline

```mermaid
graph TD
    A["3D Model Directory"] --> B{"File Type Detection"}
    B -->|".obj"| C["loadOBJ_MTL()"]
    B -->|".ply"| D["loadPLY_MTL()"]
    
    C --> E["MTL Material Parsing"]
    D --> F["JSON Semantic Loading"]
    
    E --> G["Texture Loading"]
    F --> H["Semantic Color Mapping"]
    
    G --> I["indexVBO_MTL()"]
    H --> I
    I --> J["GPU Buffer Creation"]
```

### Supported Formats

| Format | Use Case | Semantic Support |
|--------|----------|------------------|
| OBJ + MTL | Standard mesh rendering | Stanford 2D3DS annotations |
| PLY + JSON | Point cloud data | Matterport3D annotations |
| Texture Arrays | Multi-material scenes | Instance-level segmentation |

### Semantic Rendering Modes

The system supports multiple semantic annotation sources:

- **Stanford 2D3DS**: Area-based semantic labeling  
- **Matterport3D**: Room-level semantic segmentation
- **Random**: Procedural color assignment for debugging

**Sources:** [gibson/core/channels/common/MTLobjloader.cpp:21-283](), [gibson/core/channels/common/MTLplyloader.cpp:41-187](), [gibson/core/channels/common/vboindexer.cpp:137-246]()

## Multi-modal Rendering Modes

The rendering pipeline supports four primary output modalities, each optimized for different robotics applications.

### Rendering Mode Configuration

```mermaid
graph TB
    A["Command Arguments"] --> B{"Rendering Mode"}
    B -->|"normal=0, semantic=0"| C["RGB + Depth"]
    B -->|"normal=1, semantic=0"| D["Surface Normals"]  
    B -->|"normal=0, semantic=1"| E["Semantic Labels"]
    
    C --> F["StandardShadingRTT.vertexshader"]
    C --> G["MistShadingRTT.fragmentshader"]
    
    D --> H["NormalShadingRTT.vertexshader"]
    D --> I["NormalShadingRTT.fragmentshader"]
    
    E --> J["SemanticsShadingRTT.vertexshader"]
    E --> K["SemanticsShadingRTT.fragmentshader"]
```

### Output Data Formats

Each rendering mode produces different output data types and ranges:

- **RGB**: 3-channel uint8 values (0-255) for color information
- **Depth**: 1-channel float32 values representing world-space distances
- **Surface Normals**: 3-channel float32 unit vectors in world coordinates  
- **Semantic**: 3-channel uint32 values encoding class and instance IDs

The system handles coordinate system transformations and data type conversions automatically based on the selected rendering mode.

**Sources:** [gibson/core/channels/depth_render/render.cpp:458-469](), [gibson/core/channels/depth_render/render.cpp:851-911]()

---

# Page: Datasets and Scenes

# Datasets and Scenes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gibson/data/README.md](gibson/data/README.md)
- [gibson/data/data.json](gibson/data/data.json)
- [gibson/data/visualize_path.py](gibson/data/visualize_path.py)
- [misc/spaces.png](misc/spaces.png)

</details>



This document covers the Gibson dataset structure, scene data organization, and navigation scenarios used within GibsonEnv. The Gibson dataset provides the foundational 3D environments for simulation, consisting of 572 real-world scanned spaces with 1440 floors total. For information about scene loading and physics integration, see [Scene Processing and Management](#4.1). For details about semantic annotation support, see [Semantic Rendering](#7.1).

## Dataset Overview and Composition

The Gibson dataset consists of 572 diverse indoor spaces captured from real environments, providing a comprehensive foundation for embodied AI research. The dataset covers households, offices, hotels, venues, museums, hospitals, and construction sites, totaling 1440 individual floors across all models.

```mermaid
graph TD
    A["Gibson Dataset<br/>572 Models, 1440 Floors"] --> B["Household Spaces"]
    A --> C["Office Buildings"] 
    A --> D["Hotels & Venues"]
    A --> E["Museums & Public"]
    A --> F["Hospitals & Medical"]
    A --> G["Construction Sites"]
    
    B --> H["Single Family Homes"]
    B --> I["Apartments"]
    C --> J["Corporate Offices"]
    C --> K["Small Businesses"]
    D --> L["Hotel Rooms"]
    D --> M["Event Venues"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Dataset Access and Licensing**

The complete dataset is available through a license agreement, with separate download processes for different components:

| Component | Size | Access Method |
|-----------|------|---------------|
| Full Gibson Database | 89 GiB | License agreement form |
| Stanford 2D-3D-Semantics | Included | Same license form |
| Matterport3D Integration | 39.09 GiB | Separate Terms of Use |

Sources: [gibson/data/README.md:18-27]()

## Dataset Splits and Organization

The dataset provides four standardized partitions to accommodate different computational requirements and research needs. Each partition includes train/validation/test splits for systematic evaluation.

```mermaid
graph LR
    A["Dataset Partitions"] --> B["Tiny<br/>35 models<br/>8 GiB"]
    A --> C["Medium<br/>140 models<br/>21 GiB"]
    A --> D["Full<br/>500 models<br/>65 GiB"]
    A --> E["Full+<br/>572 models<br/>89 GiB"]
    
    B --> F["Train: 25<br/>Val: 5<br/>Test: 5"]
    C --> G["Train: 100<br/>Val: 20<br/>Test: 20"]
    D --> H["Train: 360<br/>Val: 70<br/>Test: 70"]
    E --> I["Train: 412<br/>Val: 80<br/>Test: 80"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Split Selection Criteria**

Models are sorted by a linear combination of architectural complexity metrics:
- `floor`: Number of floors in the space
- `area`: Total metric floor area  
- `ssa`: Specific Surface Area (clutter measure)
- `navigation_complexity`: Path complexity metric

The `Tiny` subset contains models with the highest complexity scores, with `Medium` inclusive of `Tiny`, and `Full` inclusive of `Medium`.

**Hole Filling Quality**

| Split | Hole Filled Percentage | Quality Level |
|-------|----------------------|---------------|
| Tiny, Medium, Full | 100% | Manual + automatic techniques |
| Full+ | 90.9% | Automatic techniques only |

Sources: [gibson/data/README.md:69-81]()

## Scene Data Structure and File Formats

Each space in the dataset follows a standardized directory structure containing multiple data modalities and metadata files.

```mermaid
graph TD
    A["Model Directory<br/>(e.g., 'Allensville')"] --> B["mesh.obj<br/>3D Mesh"]
    A --> C["mesh_z_up.obj<br/>Physics Engine Mesh"]
    A --> D["camera_poses.csv<br/>Camera Locations"]
    A --> E["semantic.obj<br/>(Optional Semantic Mesh)"]
    A --> F["pano/ Directory"]
    
    F --> G["pano/points/<br/>Camera Metadata"]
    F --> H["pano/rgb/<br/>RGB Images"]
    F --> I["pano/mist/<br/>Depth Images"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:2px
    style F fill:#e8f4fd,stroke:#1976d2,stroke-width:1px
```

**Model Metadata Structure**

Each model's metadata is stored in `data.json` with the following schema:

```mermaid
graph LR
    A["data.json Entry"] --> B["id: 'Allensville'"]
    A --> C["name: 'model-489'"]
    A --> D["split_* Fields"]
    A --> E["stats Object"]
    
    D --> F["split_full: 'train'"]
    D --> G["split_medium: 'train'"]
    D --> H["split_tiny: 'train'"]
    
    E --> I["area: 80.306"]
    E --> J["floor: 1"]
    E --> K["navigation_complexity: 5.35"]
    E --> L["room: 7"]
    E --> M["ssa: 0.885"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [gibson/data/README.md:56-67](), [gibson/data/data.json:108-121]()

## Navigation Scenarios and Waypoints

The dataset includes standardized point-to-point navigation episodes for benchmarking navigation algorithms. Each space provides 100 navigation episodes with ground truth optimal paths and waypoints.

```mermaid
graph TD
    A["Navigation Scenarios"] --> B["Episode Definition"]
    A --> C["Waypoint System"]
    A --> D["Visualization Tools"]
    
    B --> E["split: train/val/test"]
    B --> F["task: 'p' (point_goal)"]
    B --> G["sceneId: Model ID"]
    B --> H["level: Floor Number"]
    B --> I["Start Position<br/>(startX, startY, startZ, startAngle)"]
    B --> J["Goal Position<br/>(goalX, goalY, goalZ)"]
    B --> K["Distance Metrics<br/>(dist, pathDist)"]
    
    C --> L["JSON Waypoint Files"]
    C --> M["A* Navigation Paths"]
    
    D --> N["visualize_path.py"]
    D --> O["Blender Integration"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Navigation Episode Schema**

Each navigation episode contains:

| Field | Type | Description |
|-------|------|-------------|
| `split` | string | Dataset split (train/val/test) |
| `task` | string | Task type identifier ('p' for point_goal) |
| `sceneId` | string | Model identifier |
| `level` | integer | Floor level (starting from 0) |
| `startX`, `startY`, `startZ` | float | Agent starting coordinates |
| `startAngle` | float | Starting azimuth angle |
| `goalX`, `goalY`, `goalZ` | float | Goal position coordinates |
| `dist` | float | Euclidean distance to goal |
| `pathDist` | float | Geodesic distance along optimal path |

**Waypoint Visualization System**

The `visualize_path.py` script provides Blender-based visualization of navigation paths:

```mermaid
graph LR
    A["visualize_path.py"] --> B["import_obj()"]
    A --> C["visualize()"]
    A --> D["capture_top()"]
    
    B --> E["Load mesh_z_up.obj"]
    C --> F["Create Path Spheres"]
    C --> G["Apply Materials"]
    D --> H["Set Camera Position"]
    D --> I["Render Scene"]
    
    F --> J["Start: Green Sphere"]
    F --> K["End: Default Sphere"]
    F --> L["Waypoints: Red Spheres"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [gibson/data/README.md:82-98](), [gibson/data/README.md:123-147](), [gibson/data/visualize_path.py:37-55]()

## Dataset Metrics and Evaluation

The dataset includes comprehensive metrics for characterizing the complexity and navigability of each environment.

**Architectural Metrics**

| Metric | Calculation Method | Purpose |
|--------|-------------------|---------|
| **Floor Number** | DBSCAN clustering by height | Capture multi-level spaces |
| **Area** | ConvexHull of floor samples | Total navigable space |
| **SSA (Specific Surface Area)** | Inner surface / convex hull volume | Clutter measurement |
| **Navigation Complexity** | max(A* distance / straight distance) | Path difficulty |

**Navigation Complexity Calculation**

The navigation complexity metric quantifies the difficulty of navigating between arbitrary points within the same floor:

```mermaid
graph TD
    A["Navigation Complexity"] --> B["Sample Point Pairs"]
    A --> C["Calculate A* Distance"]
    A --> D["Calculate Euclidean Distance"]
    A --> E["Compute Ratio"]
    
    B --> F["Random Points on Same Floor"]
    C --> G["Shortest Navigable Path"]
    D --> H["Straight Line Distance"]
    E --> I["A* Distance / Euclidean Distance"]
    E --> J["Take Maximum Across All Pairs"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Dataset Quality Metrics**

The complexity distribution across dataset splits ensures appropriate challenge levels:

| Split | Min Complexity | Max Complexity | Mean Area (m²) |
|-------|----------------|----------------|----------------|
| Tiny | 5.35 | 10.038 | 350-400 |
| Medium | 3.2 | 8.813 | 250-500 |
| Full | 1.0 | 8.813 | 150-600 |
| Full+ | 1.0 | 10.038 | 100-4000 |

Sources: [gibson/data/README.md:100-122]()

---

# Page: Scene Processing and Management

# Scene Processing and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/configs/play/play_husky_camera.yaml](examples/configs/play/play_husky_camera.yaml)
- [gibson/core/physics/scene_building.py](gibson/core/physics/scene_building.py)
- [gibson/core/render/render_cuda_filter.cu](gibson/core/render/render_cuda_filter.cu)
- [gibson/data/datasets.py](gibson/data/datasets.py)

</details>



This document covers the scene processing and management subsystem of GibsonEnv, focusing on dataset loading, multi-modal data processing, CUDA-accelerated rendering, and physics scene construction. This system bridges raw Gibson dataset files to interactive simulation environments ready for agent training and evaluation.

For information about the overall environment hierarchy and sensor integration, see [Environment System](#3.1). For details about the 3D rendering pipeline implementation, see [3D Rendering Pipeline](#3.3).

## Dataset Structure and Loading

The core of scene processing is handled by the `ViewDataSet3D` class, which manages loading and preprocessing of the Gibson dataset containing 572 spaces and 1440 floors. This class extends PyTorch's `data.Dataset` interface to provide seamless integration with machine learning workflows.

```mermaid
graph TB
    subgraph "Dataset Organization"
        A[gibson/assets/dataset] --> B["space1/"]
        A --> C["space2/"]
        A --> D["space7/"]
        A --> E["...572 spaces"]
        
        B --> F["pano/rgb/"]
        B --> G["pano/depth/"]
        B --> H["pano/normal/"]
        B --> I["pano/semantic/"]
        B --> J["pano/points/"]
        B --> K["camera_poses.csv"]
    end
    
    subgraph "ViewDataSet3D Processing"
        L["ViewDataSet3D.__init__()"] --> M["Scene Discovery"]
        M --> N["Pose File Parsing"]
        N --> O["Index Generation"]
        O --> P["FOFN Cache Creation"]
        
        Q["ViewDataSet3D.__getitem__()"] --> R["Multi-modal Loading"]
        R --> S["Pose Computation"]
        S --> T["Transform Processing"]
        T --> U["CUDA Rendering"]
    end
    
    A --> L
    P --> Q
```

The dataset initialization process involves several key steps managed by `ViewDataSet3D.__init__()`:

| Phase | Function | Purpose |
|-------|----------|---------|
| Discovery | Scene enumeration | Identifies valid scenes with required files |
| Parsing | `camera_poses.csv` processing | Extracts camera positions and orientations |
| Indexing | Spatial relationship computation | Creates sequence-based access patterns |
| Caching | FOFN (File of File Names) creation | Optimizes repeated dataset access |

**Sources:** [gibson/data/datasets.py:175-267]()

## Multi-modal Data Processing

The scene processing system handles multiple data modalities simultaneously, supporting comprehensive perception capabilities for embodied AI agents. Each viewpoint in the Gibson dataset provides synchronized multi-modal observations.

```mermaid
graph LR
    subgraph "Data Modalities"
        A["RGB Images"] --> D["default_loader()"]
        B["Depth Maps"] --> E["depth_loader()"]
        C["Surface Normals"] --> D
        F["Semantic Labels"] --> D
    end
    
    subgraph "Processing Pipeline"
        D --> G["Image Transforms"]
        E --> H["Depth Normalization"]
        G --> I["Tensor Conversion"]
        H --> I
        I --> J["Multi-view Assembly"]
    end
    
    subgraph "Output Modes"
        J --> K["off_3d: RGB Only"]
        J --> L["off_pc_render: Full Modal"]
        J --> M["Point Cloud Render"]
    end
```

The system processes data through specialized loaders and transforms:

- **RGB Processing**: Uses OpenCV-based loading with BGR to RGB conversion for performance
- **Depth Processing**: Handles 16-bit depth maps with 65536.0 normalization scaling
- **Pose Processing**: Applies coordinate system transformations using rotation matrices
- **Sequence Assembly**: Groups spatially-related viewpoints for multi-view learning

**Sources:** [gibson/data/datasets.py:35-47](), [gibson/data/datasets.py:290-407]()

## CUDA-Accelerated Rendering Pipeline

The scene processing leverages CUDA acceleration for real-time point cloud rendering and hole filling operations. This enables efficient transformation from panoramic source data to agent-centric perspective views.

```mermaid
graph TB
    subgraph "CUDA Kernel Pipeline"
        A["to3d_point"] --> B["Spherical to Cartesian"]
        B --> C["transform"]
        C --> D["3D Pose Transform"]
        D --> E["transform2d"]
        E --> F["Perspective Projection"]
        F --> G["render_final"]
        G --> H["Multi-view Compositing"]
    end
    
    subgraph "Memory Management"
        I["cudaMalloc"] --> J["Device Memory"]
        J --> K["Grid/Block Config"]
        K --> L["Kernel Execution"]
        L --> M["cudaMemcpy"]
        M --> N["Host Result"]
    end
    
    subgraph "Processing Stages"
        O["Point Cloud Generation"] --> P["Pose Transformation"]
        P --> Q["Perspective Rendering"]
        Q --> R["Hole Filling"]
        R --> S["Multi-view Blending"]
    end
    
    A --> O
    C --> P
    G --> Q
```

Key CUDA operations include:

| Kernel | Purpose | Input/Output |
|--------|---------|--------------|
| `to3d_point` | Convert depth to 3D points | 2D depth → 3D coordinates |
| `transform` | Apply camera poses | 3D points → transformed points |
| `transform2d` | Perspective projection | 3D points → 2D screen coords |
| `render_final` | Multi-view composition | Multiple views → final image |
| `fill`/`fill_with_average` | Hole filling | Sparse pixels → dense image |

**Sources:** [gibson/core/render/render_cuda_filter.cu:177-199](), [gibson/core/render/render_cuda_filter.cu:328-454](), [gibson/core/render/render_cuda_filter.cu:457-580]()

## Physics Scene Construction

The `BuildingScene` class handles integration between processed scene data and PyBullet physics simulation, creating interactive environments from static 3D models.

```mermaid
graph TB
    subgraph "Scene Building Pipeline"
        A["BuildingScene.__init__()"] --> B["get_model_path()"]
        B --> C["mesh_z_up.obj Loading"]
        C --> D["Collision Shape Creation"]
        D --> E["Visual Shape Creation"]
        E --> F["MultiBody Assembly"]
        F --> G["Ground Plane Setup"]
    end
    
    subgraph "PyBullet Integration"
        H["p.createCollisionShape()"] --> I["GEOM_MESH"]
        I --> J["GEOM_FORCE_CONCAVE_TRIMESH"]
        K["p.createVisualShape()"] --> L["mesh_view_only_z_up.obj"]
        M["p.createMultiBody()"] --> N["Physics Body"]
        N --> O["Friction Properties"]
    end
    
    subgraph "Coordinate Systems"
        P["Robot Model Type"] --> Q["MJCF_SCALING"]
        P --> R["Standard Scaling"]
        Q --> S["Coordinate Transform"]
        R --> S
        S --> T["Physics Registration"]
    end
    
    C --> H
    L --> K
    F --> M
```

The scene construction process handles multiple coordinate systems and scaling factors:

- **MJCF Robots**: Apply `1.0/MJCF_SCALING` with 0.6 Z-axis adjustment
- **Standard Robots**: Use identity scaling `[1, 1, 1]`
- **Collision Meshes**: Load from `mesh_z_up.obj` with concave trimesh support
- **Visual Meshes**: Optional `mesh_view_only_z_up.obj` for rendering optimization

**Sources:** [gibson/core/physics/scene_building.py:12-70](), [gibson/data/datasets.py:50-53]()

## Configuration and Data Management

Scene processing behavior is controlled through YAML configuration files and environment settings, enabling flexible adaptation to different robot platforms and task requirements.

```mermaid
graph LR
    subgraph "Configuration Sources"
        A["YAML Config"] --> B["model_id"]
        A --> C["ui_components"]
        A --> D["output"]
        A --> E["resolution"]
    end
    
    subgraph "Data Requirements"
        B --> F["Scene Selection"]
        C --> G["Modal Requirements"]
        D --> H["Output Format"]
        E --> I["Render Resolution"]
    end
    
    subgraph "Processing Flags"
        G --> J["_require_rgb"]
        G --> K["_require_semantics"]
        H --> L["off_3d"]
        H --> M["off_pc_render"]
    end
```

Configuration parameters control processing behavior:

| Parameter | Purpose | Example Values |
|-----------|---------|----------------|
| `model_id` | Scene selection | `space7`, `space1` |
| `ui_components` | Modal requirements | `RGB_FILLED`, `DEPTH`, `SEMANTICS` |
| `output` | Data outputs | `rgb_filled`, `depth`, `nonviz_sensor` |
| `resolution` | Render resolution | `256`, `512` |
| `use_filler` | Enable hole filling | `true`, `false` |

**Sources:** [examples/configs/play/play_husky_camera.yaml:1-33](), [gibson/data/datasets.py:192-194]()

---

# Page: Training and Learning

# Training and Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/train/enjoy_husky_navigate_ppo2.py](examples/train/enjoy_husky_navigate_ppo2.py)
- [examples/train/train_husky_navigate_ppo2.py](examples/train/train_husky_navigate_ppo2.py)
- [gibson/assets/models/glass.xml](gibson/assets/models/glass.xml)
- [gibson/utils/.gitignore](gibson/utils/.gitignore)
- [gibson/utils/fuse_policy2.py](gibson/utils/fuse_policy2.py)
- [gibson/utils/ppo2.py](gibson/utils/ppo2.py)

</details>



This document covers the reinforcement learning capabilities and training systems in GibsonEnv. The training framework is built around Proximal Policy Optimization (PPO) algorithms and supports multiple policy network architectures for different sensor modalities and robot types. For environment configuration details, see [Environment Configuration](#5.2). For PPO implementation specifics, see [PPO Training Systems](#5.1).

## PPO2 Training Framework

GibsonEnv implements a complete PPO2 training system based on OpenAI Baselines, adapted for multi-modal robotic navigation tasks. The training framework supports both RGB vision-based and sensor-based learning through different policy architectures.

### Core Training Components

```mermaid
graph TB
    subgraph "Training Script Layer"
        TrainScript["train_husky_navigate_ppo2.py"]
        EnjoyScript["enjoy_husky_navigate_ppo2.py"]
    end
    
    subgraph "PPO2 Algorithm Core"
        PPO2Module["ppo2.py"]
        ModelClass["Model"]
        RunnerClass["Runner"] 
        LearnFunction["learn()"]
        EnjoyFunction["enjoy()"]
    end
    
    subgraph "Policy Networks"
        PolicyModule["fuse_policy2.py"]
        MlpPolicy["MlpPolicy"]
        CnnPolicy2["CnnPolicy2"]
        FusePolicy["FusePolicy"]
    end
    
    subgraph "Environment Integration"
        HuskyEnv["HuskyNavigateEnv"]
        Monitor["Monitor"]
        ConfigYAML["YAML Configs"]
    end
    
    TrainScript --> LearnFunction
    EnjoyScript --> EnjoyFunction
    LearnFunction --> ModelClass
    LearnFunction --> RunnerClass
    ModelClass --> MlpPolicy
    ModelClass --> CnnPolicy2
    ModelClass --> FusePolicy
    RunnerClass --> HuskyEnv
    RunnerClass --> Monitor
    TrainScript --> ConfigYAML
    
    style PPO2Module fill:#f9f,stroke:#333,stroke-width:2px
    style PolicyModule fill:#bbf,stroke:#333,stroke-width:2px
```

**Training Architecture Overview**

Sources: [examples/train/train_husky_navigate_ppo2.py:1-113](), [gibson/utils/ppo2.py:1-364](), [gibson/utils/fuse_policy2.py:1-301]()

The `Model` class in [gibson/utils/ppo2.py:13-86]() implements the core PPO2 algorithm with policy and value function loss computation. The `Runner` class [gibson/utils/ppo2.py:87-179]() handles environment interaction and data collection for training batches.

### Training Data Flow

```mermaid
flowchart TD
    subgraph "Environment"
        EnvReset["env.reset()"]
        EnvStep["env.step(actions)"] 
        ObsSpace["observation_space"]
        SensorSpace["sensor_space"]
    end
    
    subgraph "Runner Data Collection"
        RunnerRun["Runner.run()"]
        ObsBuffer["mb_obs"]
        RewardBuffer["mb_rewards"]
        ActionBuffer["mb_actions"]
        ValueBuffer["mb_values"]
    end
    
    subgraph "Policy Network"
        PolicyStep["policy.step()"]
        PolicyValue["policy.value()"]
        ActionSample["action_sampling"]
        ValueEstimate["value_estimation"]
    end
    
    subgraph "PPO2 Training"
        AdvantageCalc["advantage_calculation"]
        LossCompute["loss_computation"]
        GradientUpdate["gradient_update"]
        ModelSave["model.save()"]
    end
    
    EnvReset --> RunnerRun
    EnvStep --> RunnerRun
    RunnerRun --> PolicyStep
    PolicyStep --> ActionSample
    PolicyStep --> ValueEstimate
    ActionSample --> EnvStep
    RunnerRun --> ObsBuffer
    RunnerRun --> RewardBuffer
    RunnerRun --> ActionBuffer
    RunnerRun --> ValueBuffer
    ObsBuffer --> AdvantageCalc
    RewardBuffer --> AdvantageCalc
    ValueBuffer --> AdvantageCalc
    AdvantageCalc --> LossCompute
    LossCompute --> GradientUpdate
    GradientUpdate --> ModelSave
```

**PPO2 Training Data Flow**

Sources: [gibson/utils/ppo2.py:114-179](), [gibson/utils/ppo2.py:195-299]()

The training loop collects experience through `Runner.run()` [gibson/utils/ppo2.py:114-179](), computes advantages using Generalized Advantage Estimation, and updates the policy using clipped surrogate loss [gibson/utils/ppo2.py:36-42]().

## Policy Network Architectures

GibsonEnv supports multiple policy architectures optimized for different input modalities and robot control tasks.

### Policy Network Types

| Policy Class | Input Modality | Architecture | Use Case |
|--------------|----------------|--------------|----------|
| `MlpPolicy` | Sensor data | 2-layer MLP (64 units) | Non-visual navigation |
| `CnnPolicy2` | RGB + Depth | CNN + MLP | Visual navigation |
| `FusePolicy` | RGB + Sensor | Dual-stream fusion | Multi-modal learning |

Sources: [gibson/utils/fuse_policy2.py:143-192](), [gibson/utils/fuse_policy2.py:247-300](), [gibson/utils/fuse_policy2.py:11-76]()

### Policy Network Implementation

```mermaid
graph TB
    subgraph "MlpPolicy Architecture"
        SensorInput["sensor_input"]
        FC1["fc('pi_fc1', 64)"]
        FC2["fc('pi_fc2', 64)"] 
        PolicyHead["fc('pi', actdim)"]
        ValueHead["fc('vf', 1)"]
    end
    
    subgraph "CnnPolicy2 Architecture"
        RGBDepthInput["rgb_depth_input"]
        Conv1["conv('c1', 32, 8x8, stride=4)"]
        Conv2["conv('c2', 64, 4x4, stride=2)"]
        ConvToFC["conv_to_fc()"]
        FCPI["fc('pi_fc1', 64)"]
        FCVF["fc('vf_fc1', 64)"]
        PolicyOut["policy_output"]
        ValueOut["value_output"]
    end
    
    SensorInput --> FC1
    FC1 --> FC2
    FC2 --> PolicyHead
    FC2 --> ValueHead
    
    RGBDepthInput --> Conv1
    Conv1 --> Conv2
    Conv2 --> ConvToFC
    ConvToFC --> FCPI
    ConvToFC --> FCVF
    FCPI --> PolicyOut
    FCVF --> ValueOut
    
    style SensorInput fill:#ffe,stroke:#333,stroke-width:2px
    style RGBDepthInput fill:#ffe,stroke:#333,stroke-width:2px
```

**Policy Network Architectures**

Sources: [gibson/utils/fuse_policy2.py:156-162](), [gibson/utils/fuse_policy2.py:261-270]()

The `MlpPolicy` uses a simple 2-layer fully connected network for sensor-based control [gibson/utils/fuse_policy2.py:157-162](). The `CnnPolicy2` processes visual input through convolutional layers before fully connected layers [gibson/utils/fuse_policy2.py:262-270]().

## Training Configuration and Usage

### Training Script Parameters

The training scripts support flexible configuration through command-line arguments and YAML configuration files.

```mermaid
graph LR
    subgraph "Training Parameters"
        Mode["--mode (RGB/SENSOR)"]
        GPU["--gpu_idx"]
        Config["config_file"]
        Reload["--reload_name"]
    end
    
    subgraph "PPO2 Hyperparameters"
        Steps["nsteps=3000"]
        Minibatch["nminibatches=4"]
        Lambda["lam=0.95"]
        Gamma["gamma=0.99"]
        LR["lr=2e-4"]
        Clip["cliprange=0.2"]
    end
    
    subgraph "Environment Setup"
        EnvClass["HuskyNavigateEnv"]
        ConfigYAML["husky_navigate_rgb_train.yaml"]
        MonitorWrap["Monitor wrapper"]
    end
    
    Mode --> Config
    Config --> ConfigYAML
    GPU --> EnvClass
    ConfigYAML --> EnvClass
    EnvClass --> MonitorWrap
    Steps --> MonitorWrap
    Minibatch --> MonitorWrap
```

**Training Configuration Flow**

Sources: [examples/train/train_husky_navigate_ppo2.py:46-71](), [examples/train/train_husky_navigate_ppo2.py:101-112]()

Training mode selection determines policy architecture: `--mode SENSOR` uses `MlpPolicy` [examples/train/train_husky_navigate_ppo2.py:61](), while `--mode RGB` uses `CnnPolicy2` for visual input [examples/train/train_husky_navigate_ppo2.py:61]().

### Model Persistence

The training system includes automatic model saving and loading capabilities for experiment continuity.

**Model Save/Load Mechanism:**
- Models saved periodically during training [gibson/utils/ppo2.py:291-298]()
- Checkpoints stored in timestep-named files [gibson/utils/ppo2.py:295]()
- Model loading for evaluation or continued training [gibson/utils/ppo2.py:229-230]()

Sources: [gibson/utils/ppo2.py:66-84](), [gibson/utils/ppo2.py:291-298]()

## Distributed Training Support

GibsonEnv supports distributed training using MPI for parallel environment rollouts and gradient aggregation.

### MPI Integration

```mermaid
graph TB
    subgraph "MPI Process Management"
        MPIInit["MPI.COMM_WORLD"]
        RankGet["Get_rank()"]
        SeedSet["workerseed = seed + 10000 * rank"]
    end
    
    subgraph "Distributed Environment"
        Worker0["Rank 0: Logger + Training"]
        Worker1["Rank 1: Environment"]
        WorkerN["Rank N: Environment"]
    end
    
    subgraph "Training Coordination"
        Logger["logger.configure()"]
        EnvSeed["env.seed(workerseed)"]
        PPOLearn["ppo2.learn()"]
    end
    
    MPIInit --> RankGet
    RankGet --> SeedSet
    SeedSet --> Worker0
    SeedSet --> Worker1  
    SeedSet --> WorkerN
    Worker0 --> Logger
    Worker0 --> PPOLearn
    Worker1 --> EnvSeed
    WorkerN --> EnvSeed
```

**MPI-based Distributed Training**

Sources: [examples/train/train_husky_navigate_ppo2.py:28-42](), [examples/train/train_husky_navigate_ppo2.py:8]()

Each MPI rank runs its own environment instance with unique seeding [examples/train/train_husky_navigate_ppo2.py:41-42](). Rank 0 handles logging while other ranks contribute environment experience [examples/train/train_husky_navigate_ppo2.py:37-40]().

## Example Training Workflow

### Basic Training Command

```bash
# RGB-based visual navigation training
python train_husky_navigate_ppo2.py --mode RGB --gpu_idx 0

# Sensor-based navigation training  
python train_husky_navigate_ppo2.py --mode SENSOR --gpu_idx 0

# Resume training from checkpoint
python train_husky_navigate_ppo2.py --reload_name ./models/12345
```

### Evaluation Workflow

```bash
# Evaluate trained model
python enjoy_husky_navigate_ppo2.py --reload_name ./models/12345 --mode RGB
```

The evaluation script uses the same policy architecture but runs `ppo2.enjoy()` instead of `ppo2.learn()` [examples/train/enjoy_husky_navigate_ppo2.py:58-65]() for policy rollouts without training updates.

Sources: [examples/train/train_husky_navigate_ppo2.py:97-112](), [examples/train/enjoy_husky_navigate_ppo2.py:94-106]()

---

# Page: PPO Training Systems

# PPO Training Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [examples/train/enjoy_husky_navigate_ppo2.py](examples/train/enjoy_husky_navigate_ppo2.py)
- [examples/train/train_ant_climb_ppo1.py](examples/train/train_ant_climb_ppo1.py)
- [examples/train/train_husky_navigate_ppo1.py](examples/train/train_husky_navigate_ppo1.py)
- [examples/train/train_husky_navigate_ppo2.py](examples/train/train_husky_navigate_ppo2.py)
- [gibson/assets/models/glass.xml](gibson/assets/models/glass.xml)
- [gibson/utils/.gitignore](gibson/utils/.gitignore)
- [gibson/utils/fuse_policy2.py](gibson/utils/fuse_policy2.py)
- [gibson/utils/ppo2.py](gibson/utils/ppo2.py)

</details>



This document covers the Proximal Policy Optimization (PPO) reinforcement learning systems implemented in GibsonEnv. It details both PPO1 and PPO2 implementations, policy network architectures, distributed training capabilities, and the training pipeline workflow.

For environment configuration and task setup, see [Environment Configuration](#5.2). For integration with external systems, see [ROS Integration](#6.1).

## Overview

GibsonEnv provides comprehensive PPO-based reinforcement learning capabilities for training navigation and locomotion policies in photorealistic 3D environments. The system supports both PPO1 and PPO2 algorithms with multiple policy architectures, distributed training via MPI, and flexible input modalities including RGB images, depth data, and proprioceptive sensors.

The training systems are designed to handle the multi-modal nature of embodied AI tasks, supporting policies that can process visual observations, sensor data, or fused representations of both.

## PPO Implementation Architecture

The PPO training system consists of several key components that work together to provide a complete reinforcement learning pipeline:

```mermaid
graph TB
    subgraph "Training Scripts"
        TS1["train_husky_navigate_ppo2.py"]
        TS2["train_husky_navigate_ppo1.py"] 
        TS3["train_ant_climb_ppo1.py"]
        ES1["enjoy_husky_navigate_ppo2.py"]
    end
    
    subgraph "PPO Algorithms"
        PPO1["pposgd_simple.learn()"]
        PPO2["ppo2.learn()"]
        PPO2E["ppo2.enjoy()"]
    end
    
    subgraph "Policy Networks"
        CNN["CnnPolicy/CnnPolicy2"]
        MLP["MlpPolicy/MlpPolicy2"]
        FUSE["FusePolicy"]
    end
    
    subgraph "Core Components"
        MODEL["Model class"]
        RUNNER["Runner class"]
        MONITOR["Monitor wrapper"]
    end
    
    subgraph "Environment Interface"
        HUSKY["HuskyNavigateEnv"]
        ANT["AntClimbEnv"]
        CONFIG["YAML configs"]
    end
    
    TS1 --> PPO2
    TS2 --> PPO1
    TS3 --> PPO1
    ES1 --> PPO2E
    
    PPO2 --> MODEL
    PPO2 --> RUNNER
    PPO2E --> MODEL
    PPO2E --> RUNNER
    
    TS1 --> CNN
    TS1 --> MLP
    TS2 --> CNN
    TS2 --> MLP
    TS3 --> FUSE
    
    MODEL --> CNN
    MODEL --> MLP
    MODEL --> FUSE
    
    RUNNER --> MONITOR
    MONITOR --> HUSKY
    MONITOR --> ANT
    
    CONFIG --> HUSKY
    CONFIG --> ANT
```

**Sources:** [examples/train/train_husky_navigate_ppo2.py](), [examples/train/train_husky_navigate_ppo1.py](), [gibson/utils/ppo2.py](), [gibson/utils/fuse_policy2.py]()

## PPO1 vs PPO2 Systems

GibsonEnv implements both PPO1 and PPO2 variants with distinct characteristics:

| Feature | PPO1 | PPO2 |
|---------|------|------|
| Implementation | `pposgd_simple.learn()` | `ppo2.learn()` |
| Policy Classes | `cnn_policy.CnnPolicy`, `mlp_policy.MlpPolicy` | `CnnPolicy2`, `MlpPolicy`, `MlpPolicy2` |
| Batch Processing | Actor-batch based | Minibatch based |
| Optimization | Single optimization per batch | Multiple epochs per batch |
| Memory Efficiency | Lower | Higher |
| Supported Modes | RGB, SENSOR, FUSE | RGB, SENSOR |

### PPO1 Configuration

PPO1 training uses timestep-based batching with the following default hyperparameters:

- `timesteps_per_actorbatch`: 3000
- `clip_param`: 0.2
- `optim_epochs`: 4
- `optim_stepsize`: 3e-3
- `gamma`: 0.996
- `lam`: 0.95

### PPO2 Configuration  

PPO2 uses step-based batching with minibatch optimization:

- `nsteps`: 3000
- `nminibatches`: 4
- `noptepochs`: 4
- `cliprange`: 0.2
- `lr`: 2e-4
- `gamma`: 0.99
- `lam`: 0.95

**Sources:** [examples/train/train_husky_navigate_ppo1.py:66-77](), [examples/train/train_husky_navigate_ppo2.py:63-71]()

## Policy Network Architectures

The system provides multiple policy network architectures to handle different input modalities:

```mermaid
graph TB
    subgraph "Input Modalities"
        RGB["RGB Images<br/>(H×W×3)"]
        DEPTH["Depth Images<br/>(H×W×1)"]
        SENSOR["Sensor Data<br/>(proprioceptive)"]
    end
    
    subgraph "Policy Networks"
        CNN2["CnnPolicy2<br/>Conv layers + FC"]
        MLP1["MlpPolicy<br/>2-layer MLP"]
        MLP2["MlpPolicy2<br/>MLP with conv_to_fc"]
        FUSE["FusePolicy<br/>Dual-stream fusion"]
    end
    
    subgraph "Network Components"
        CONV1["conv(32, 8×8, stride=4)"]
        CONV2["conv(64, 4×4, stride=2)"]
        CONV3["conv(64, 3×3, stride=1)"]
        FC1["fc(512)"]
        FC2["fc(64) × 2 layers"]
    end
    
    subgraph "Outputs"
        PI["Policy π(a|s)"]
        VF["Value function V(s)"]
    end
    
    RGB --> CNN2
    DEPTH --> CNN2
    SENSOR --> MLP1
    SENSOR --> MLP2
    
    RGB --> FUSE
    SENSOR --> FUSE
    
    CNN2 --> CONV1
    CONV1 --> CONV2
    CONV2 --> CONV3
    CONV3 --> FC1
    
    MLP1 --> FC2
    MLP2 --> FC2
    
    FC1 --> PI
    FC1 --> VF
    FC2 --> PI
    FC2 --> VF
    
    FUSE --> PI
    FUSE --> VF
```

### CnnPolicy2 Architecture

The `CnnPolicy2` class processes concatenated RGB and depth inputs through a convolutional architecture:

- Input: RGB + depth concatenated along channel dimension
- Conv layers: 32→64→64 filters with decreasing spatial resolution
- Fully connected: 512 hidden units
- Separate value and policy heads

### MlpPolicy Architecture

The `MlpPolicy` handles proprioceptive sensor inputs:

- Input: Sensor vector (joint positions, velocities, etc.)
- Hidden layers: 2 × 64 units with tanh activation
- Separate policy and value networks

### FusePolicy Architecture

The `FusePolicy` combines visual and sensor modalities:

- Dual processing streams for camera and sensor inputs
- Camera stream: CNN similar to `CnnPolicy2`
- Sensor stream: MLP similar to `MlpPolicy`
- Fusion layer combines both representations

**Sources:** [gibson/utils/fuse_policy2.py:247-299](), [gibson/utils/fuse_policy2.py:143-191](), [gibson/utils/fuse_policy2.py:11-76]()

## Training Pipeline

The PPO2 training pipeline orchestrates environment interaction, policy updates, and model persistence:

```mermaid
flowchart TD
    START["Training Start"] --> INIT["Initialize Model & Runner"]
    INIT --> CONFIG["Load Environment Config"]
    CONFIG --> ENV["Create Environment"]
    
    ENV --> LOOP{{"Training Loop<br/>(nupdates iterations)"}}
    
    LOOP --> COLLECT["Runner.run()<br/>Collect nsteps"]
    COLLECT --> ROLLOUT["Generate Rollout Data<br/>(obs, actions, rewards, values)"]
    ROLLOUT --> GAE["Compute GAE Advantages<br/>& Returns"]
    
    GAE --> MINIBATCH{{"Minibatch Loop<br/>(noptepochs × nminibatches)"}}
    MINIBATCH --> UPDATE["Model.train()<br/>Policy & Value Updates"]
    UPDATE --> CLIP["Gradient Clipping<br/>& Optimization"]
    CLIP --> MINIBATCH
    
    MINIBATCH --> LOG["Log Metrics<br/>(rewards, losses, fps)"]
    LOG --> SAVE{{"Save Model?<br/>(save_interval)"}}
    SAVE --> CHECKPOINT["Save Checkpoint<br/>joblib.dump()"]
    CHECKPOINT --> LOOP
    SAVE --> LOOP
    
    LOOP --> END["Training Complete"]
```

### Environment Interaction Flow

The `Runner` class manages environment stepping and data collection:

1. **Reset**: Initialize environment and get initial observations
2. **Step Loop**: For `nsteps` iterations:
   - Get action from policy: `model.step(obs, states, dones)`
   - Execute action: `env.step(actions)`
   - Store transition data
   - Handle episode termination and reset
3. **Return Processing**: Compute advantages using GAE and returns

### Model Updates

The `Model` class implements the PPO loss computation and optimization:

- **Policy Loss**: Clipped surrogate objective with importance sampling
- **Value Loss**: Clipped value function loss
- **Entropy Bonus**: Regularization term for exploration
- **Gradient Clipping**: Prevents large parameter updates

**Sources:** [gibson/utils/ppo2.py:195-299](), [gibson/utils/ppo2.py:87-178](), [gibson/utils/ppo2.py:13-85]()

## Distributed Training Support

PPO training supports distributed execution using MPI (Message Passing Interface):

### MPI Configuration

Training scripts initialize MPI for parallel execution:

```python
from mpi4py import MPI
rank = MPI.COMM_WORLD.Get_rank()
workerseed = seed + 10000 * MPI.COMM_WORLD.Get_rank()
```

### Worker Coordination

- **Rank 0**: Master process handles logging and model saving
- **Other Ranks**: Worker processes run silent training
- **Seed Management**: Each worker gets unique random seed
- **Gradient Synchronization**: Handled by TensorFlow's distributed optimizer

### GPU Resource Management

The system supports multi-GPU training with configurable GPU assignment:

- `--num_gpu`: Number of GPUs to use
- `--gpu_idx`: Specific GPU index for rendering
- `utils.make_gpu_session()`: Creates TensorFlow session with GPU memory management

**Sources:** [examples/train/train_husky_navigate_ppo2.py:28-42](), [examples/train/train_husky_navigate_ppo1.py:25-39]()

## Training Modes and Input Processing

The system supports multiple training modes based on input modality:

### RGB Mode

- **Input**: Concatenated RGB and depth images
- **Processing**: `np.concatenate([obs_all['rgb_filled'], obs_all['depth']], axis=2)`
- **Policy**: `CnnPolicy2` with convolutional processing
- **Config**: Uses `*_rgb_train.yaml` configuration files

### SENSOR Mode  

- **Input**: Proprioceptive sensor data only
- **Processing**: `obs_all['nonviz_sensor']`
- **Policy**: `MlpPolicy` with fully connected layers
- **Config**: Uses `*_nonviz_train.yaml` configuration files

### Mode Selection

Training mode is controlled by the `--mode` argument:

```python
policy_fn = MlpPolicy if args.mode == "SENSOR" else CnnPolicy2
```

The environment configuration file is selected based on the mode:

```python
if args.mode == "SENSOR":
    config_file = 'husky_navigate_nonviz_train.yaml'
else:
    config_file = 'husky_navigate_rgb_train.yaml'
```

**Sources:** [examples/train/train_husky_navigate_ppo2.py:46-61](), [gibson/utils/ppo2.py:100-143]()

## Model Persistence and Checkpointing

The training system provides comprehensive model saving and loading capabilities:

### Checkpoint Format

Models are saved using `joblib` serialization:

- **Path**: `gibson/utils/models/%.5i` (where `i` is update number)
- **Content**: TensorFlow variable values as numpy arrays
- **Frequency**: Controlled by `save_interval` parameter

### Model Loading

Pretrained models can be loaded using the `--reload_name` argument:

```python
if reload_name:
    model.load(reload_name)
```

### Model Factory Persistence

The system also saves the model creation function for reproducibility:

```python
with open(osp.join(base_path, "models", 'make_model.pkl'), 'wb') as fh:
    fh.write(cloudpickle.dumps(make_model))
```

**Sources:** [gibson/utils/ppo2.py:221-230](), [gibson/utils/ppo2.py:291-298](), [gibson/utils/ppo2.py:66-84]()

---

# Page: Environment Configuration

# Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/configs/ant_gibson_flagrun.yaml](examples/configs/ant_gibson_flagrun.yaml)
- [examples/configs/ant_navigate.yaml](examples/configs/ant_navigate.yaml)
- [examples/configs/ant_navigate_nonviz.yaml](examples/configs/ant_navigate_nonviz.yaml)
- [examples/configs/humanoid_navigate.yaml](examples/configs/humanoid_navigate.yaml)
- [examples/configs/humanoid_navigate_nonviz.yaml](examples/configs/humanoid_navigate_nonviz.yaml)
- [examples/configs/husky_navigate_enjoy.yaml](examples/configs/husky_navigate_enjoy.yaml)
- [examples/configs/husky_navigate_nonviz_train.yaml](examples/configs/husky_navigate_nonviz_train.yaml)
- [examples/configs/husky_navigate_rgb_train.yaml](examples/configs/husky_navigate_rgb_train.yaml)
- [examples/configs/husky_navigate_semantics.yaml](examples/configs/husky_navigate_semantics.yaml)

</details>



This document covers the YAML configuration system used to set up different training and evaluation scenarios in GibsonEnv. Configuration files define environment parameters, sensor modalities, robot spawning locations, and simulation settings for various navigation tasks. For information about the actual environment classes and their implementation, see [Core Architecture](#3). For training-specific parameters and algorithms, see [PPO Training Systems](#5.1).

## Configuration File Structure

GibsonEnv uses YAML configuration files to specify environment parameters, robot settings, and simulation configurations. These files enable easy switching between different experimental setups without code changes.

### Configuration Parameter Categories

```mermaid
graph TB
    subgraph "Configuration File Structure"
        A[config.yaml] --> B["Environment Settings"]
        A --> C["Robot Parameters"]  
        A --> D["Sensor Configuration"]
        A --> E["Simulation Settings"]
        A --> F["UI and Display"]
        A --> G["Randomization"]
    end
    
    B --> B1["envname"]
    B --> B2["model_id"]
    B --> B3["is_discrete"]
    
    C --> C1["initial_pos"]
    C --> C2["initial_orn"]
    C --> C3["target_pos"]
    C --> C4["target_orn"]
    C --> C5["fov"]
    
    D --> D1["output"]
    D --> D2["resolution"]
    D --> D3["use_filler"]
    D --> D4["semantic_source"]
    
    E --> E1["timestep"]
    E --> E2["frameskip"]
    E --> E3["mode"]
    E --> E4["verbose"]
    
    F --> F1["display_ui"]
    F --> F2["ui_num"]
    F --> F3["ui_components"]
    F --> F4["show_diagnostics"]
    
    G --> G1["random_initial_pose"]
    G --> G2["random_target_pose"]
    G --> G3["random_init_ranges"]
```

*Sources: examples/configs/ant_navigate.yaml:1-32, examples/configs/husky_navigate_rgb_train.yaml:1-32*

## Environment-Specific Configurations

Different robot environments require specific configuration parameters tailored to their locomotion capabilities and task requirements.

| Robot Type | Environment Class | Action Space | Key Parameters |
|------------|------------------|--------------|----------------|
| Ant | `AntNavigateEnv` | Continuous | Higher initial Z position (1.2m) |
| Husky | `HuskyNavigateEnv` | Discrete/Continuous | Lower initial Z position (0.3m) |
| Humanoid | `HumanoidNavigateEnv` | Continuous | Bipedal locomotion settings |
| Ant Flag Run | `AntGibsonFlagRunEnv` | Continuous | Task-specific rewards |

### Robot Positioning Parameters

```mermaid
graph LR
    subgraph "Robot Positioning"
        A["initial_pos"] --> A1["[-14.3, 5, z]"]
        B["initial_orn"] --> B1["[0, 0, yaw]"]
        C["target_pos"] --> C1["[-14.3, 45.07, 0.5]"]
        D["target_orn"] --> D1["[0, 0, 1.57]"]
    end
    
    A1 --> E["z varies by robot"]
    E --> E1["Ant: 1.2m"]
    E --> E2["Husky: 0.3m"]
    E --> E3["Humanoid: 1.2m"]
    
    B1 --> F["yaw varies by scenario"]
    F --> F1["Ant: 4.71 rad"]
    F --> F2["Husky: 1.57 rad"]
```

*Sources: examples/configs/ant_navigate.yaml:3-6, examples/configs/husky_navigate_rgb_train.yaml:3-6, examples/configs/humanoid_navigate.yaml:3-6*

## Sensor and Rendering Configuration

The configuration system supports multiple sensor modalities and rendering options through the `output` and `ui_components` parameters.

### Sensor Output Types

| Output Type | Description | Usage |
|-------------|-------------|-------|
| `nonviz_sensor` | Non-visual proprioceptive sensors | Always included for robot state |
| `rgb_filled` | RGB images with neural completion | Visual navigation tasks |
| `depth` | Depth sensor data | 3D perception and obstacle avoidance |
| `semantics` | Semantic segmentation | Semantic navigation tasks |

### UI Component Configuration

```mermaid
graph TD
    subgraph "UI Configuration"
        A["display_ui"] --> B["true/false"]
        C["ui_num"] --> D["Number of displays"]
        E["ui_components"] --> F["Display types"]
    end
    
    F --> F1["RGB_FILLED"]
    F --> F2["DEPTH"]  
    F --> F3["SEMANTICS"]
    
    G["Resolution Settings"]
    G --> G1["64x64 - Fast training"]
    G --> G2["128x128 - Standard"]
    G --> G3["256x256 - High quality"]
    G --> G4["512x512 - Maximum detail"]
```

*Sources: examples/configs/husky_navigate_semantics.yaml:11-14, examples/configs/ant_navigate.yaml:13-14*

## Training vs Evaluation Configurations

Different configuration templates are provided for training and evaluation scenarios, optimized for performance and visualization respectively.

### Training Configuration Features

| Parameter | Training Value | Evaluation Value | Purpose |
|-----------|----------------|------------------|---------|
| `display_ui` | `false` | `true` | Disable UI for faster training |
| `mode` | `headless` | `gui` | No graphics rendering during training |
| `resolution` | `64-128` | `256-512` | Lower resolution for speed |
| `timestep` | `0.001` | `0.01` | Faster simulation steps |
| `frameskip` | `10` | `1` | Skip rendering frames |

### Configuration Mapping

```mermaid
graph TB
    subgraph "Training Configurations"
        A["husky_navigate_rgb_train.yaml"] --> A1["HuskyNavigateEnv"]
        B["husky_navigate_nonviz_train.yaml"] --> B1["HuskyNavigateEnv"]
    end
    
    subgraph "Evaluation Configurations"  
        C["husky_navigate_enjoy.yaml"] --> C1["HuskyNavigateEnv"]
        D["ant_navigate.yaml"] --> D1["AntNavigateEnv"]
        E["humanoid_navigate.yaml"] --> E1["HumanoidNavigateEnv"]
    end
    
    A1 --> F["Training Optimized"]
    B1 --> F
    C1 --> G["Visualization Enabled"]
    D1 --> G
    E1 --> G
    
    F --> F1["headless mode"]
    F --> F2["low resolution"]
    F --> F3["high frameskip"]
    
    G --> G1["gui mode"]
    G --> G2["high resolution"]
    G --> G3["full rendering"]
```

*Sources: examples/configs/husky_navigate_rgb_train.yaml:11-31, examples/configs/husky_navigate_enjoy.yaml:11-31*

## Randomization Settings

The `random` section enables stochastic initialization for robust policy training and evaluation.

### Random Initialization Parameters

```yaml
random:
  random_initial_pose: false
  random_target_pose: false
  random_init_x_range: [-0.1, 0.1]
  random_init_y_range: [-0.1, 0.1]
  random_init_z_range: [-0.1, 0.1]
  random_init_rot_range: [-0.1, 0.1]
  random_target_range: 0.1
```

| Parameter | Type | Purpose |
|-----------|------|---------|
| `random_initial_pose` | Boolean | Enable random robot spawn location |
| `random_target_pose` | Boolean | Enable random target location |
| `random_init_*_range` | Float array | Range for position/rotation perturbation |
| `random_target_range` | Float | Target position perturbation radius |

*Sources: examples/configs/ant_navigate.yaml:15-22, examples/configs/husky_navigate_semantics.yaml:15-22*

## Simulation Performance Settings

The `speed` section controls simulation timing and performance characteristics.

### Timing Configuration

```mermaid
graph LR
    subgraph "Simulation Timing"
        A["timestep"] --> A1["Physics step size"]
        B["frameskip"] --> B1["Rendering frequency"]
    end
    
    A1 --> C["Training: 0.001s"]
    A1 --> D["Evaluation: 0.01s"]
    
    B1 --> E["Training: 10 steps"]
    B1 --> F["Evaluation: 1 step"]
    
    C --> G["Fast simulation"]
    E --> G
    D --> H["Smooth visualization"]
    F --> H
```

### Mode Settings

| Mode | Description | Use Case |
|------|-------------|----------|
| `headless` | No graphics rendering | Training, batch evaluation |
| `gui` | Full graphics display | Interactive evaluation, debugging |

*Sources: examples/configs/husky_navigate_rgb_train.yaml:26-30, examples/configs/ant_navigate.yaml:27-31*

## Semantic Navigation Configuration

Specialized configurations support semantic navigation tasks using annotated 3D scenes.

### Semantic Parameters

```yaml
semantic_source: 2  # Matterport 3D
semantic_color: 1   # Random colors
ui_components: [RGB_FILLED, SEMANTICS]
output: [nonviz_sensor, rgb_filled, semantics]
```

| Parameter | Values | Description |
|-----------|--------|-------------|
| `semantic_source` | `2` | Matterport3D annotations |
| `semantic_color` | `1` | Random color assignment |
| `model_id` | `17DRP5sb8fy` | Matterport scene identifier |

*Sources: examples/configs/husky_navigate_semantics.yaml:33-34, examples/configs/husky_navigate_semantics.yaml:2, examples/configs/husky_navigate_semantics.yaml:14, examples/configs/husky_navigate_semantics.yaml:24*

---

# Page: External Integration

# External Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/ros/gibson-ros/CMakeLists.txt](examples/ros/gibson-ros/CMakeLists.txt)
- [examples/ros/gibson-ros/README.md](examples/ros/gibson-ros/README.md)
- [examples/ros/gibson-ros/misc/node_topo.jpg](examples/ros/gibson-ros/misc/node_topo.jpg)
- [examples/ros/gibson-ros/misc/slam.png](examples/ros/gibson-ros/misc/slam.png)
- [examples/ros/gibson-ros/package.xml](examples/ros/gibson-ros/package.xml)
- [examples/ros/gibson-ros/play_turtlebot_nonviz.py](examples/ros/gibson-ros/play_turtlebot_nonviz.py)
- [examples/ros/gibson-ros/play_turtlebot_nonviz.yaml](examples/ros/gibson-ros/play_turtlebot_nonviz.yaml)
- [examples/ros/gibson-ros/simulation_clock.py](examples/ros/gibson-ros/simulation_clock.py)
- [examples/ros/gibson-ros/turtlebot_nonviz.py](examples/ros/gibson-ros/turtlebot_nonviz.py)
- [examples/ros/gibson-ros/turtlebot_nonviz.yaml](examples/ros/gibson-ros/turtlebot_nonviz.yaml)

</details>



This document covers GibsonEnv's capabilities for integrating with external systems and deploying trained agents to real-world environments. The primary focus is on ROS (Robot Operating System) integration, which enables seamless transfer of simulation-trained policies to physical robots. For detailed ROS implementation specifics, see [ROS Integration](#6.1). For user interface and visualization systems, see [User Interface and Visualization](#6.2).

## Overview

GibsonEnv provides external integration capabilities that enable trained agents to transition from simulation to real-world deployment. The system supports multiple integration pathways:

| Integration Type | Primary Use Case | Key Components |
|------------------|------------------|----------------|
| ROS Integration | Real robot deployment | `gibson-ros` package, topic compatibility |
| Web Interface | Remote monitoring | UI system, visualization |
| Navigation Stack | Autonomous navigation | `turtlebot_navigation` compatibility |

## ROS Integration Architecture

The `gibson-ros` package provides a complete ROS integration layer that maintains topic compatibility with standard ROS navigation stacks. The integration follows the same node topology as `turtlebot_navigation`, enabling minimal code changes when deploying to real robots.

### ROS Node Topology

```mermaid
graph TD
    subgraph "Gibson Simulation"
        A["turtlebot_rgbd.py"]
        B["simulation_clock.py"]
    end
    
    subgraph "ROS Topics"
        C["/gibson_ros/sim_clock"]
        D["/gibson_ros/camera/rgb/image"]
        E["/gibson_ros/camera/depth/depth"]
        F["/gibson_ros/camera/depth/camera_info"]
        G["/odom"]
        H["/mobile_base/commands/velocity"]
    end
    
    subgraph "Navigation Stack"
        I["move_base"]
        J["gmapping"]
        K["hector_mapping"]
    end
    
    B -->|"publishes"| C
    A -->|"publishes"| D
    A -->|"publishes"| E
    A -->|"publishes"| F
    A -->|"publishes"| G
    A -->|"subscribes"| H
    A -->|"subscribes"| C
    
    I -->|"publishes"| H
    J -->|"subscribes"| D
    J -->|"subscribes"| E
    K -->|"subscribes"| D
    K -->|"subscribes"| E
```

Sources: [examples/ros/gibson-ros/README.md:77-110](), [examples/ros/gibson-ros/simulation_clock.py:1-18]()

### Communication Protocol

The ROS integration implements a synchronized communication protocol where simulation stepping is controlled by external clock signals:

```mermaid
sequenceDiagram
    participant SC as "simulation_clock.py"
    participant TR as "turtlebot_rgbd.py" 
    participant ENV as "TurtlebotNavigateEnv"
    participant NAV as "Navigation Stack"
    
    SC->>TR: /gibson_ros/sim_clock
    TR->>ENV: env.step(action)
    ENV->>TR: observations, reward, done, info
    TR->>NAV: sensor_msgs/Image (RGB)
    TR->>NAV: sensor_msgs/Image (depth)
    TR->>NAV: nav_msgs/Odometry
    NAV->>TR: geometry_msgs/Twist
    TR->>ENV: velocity commands
```

Sources: [examples/ros/gibson-ros/simulation_clock.py:5-11](), [examples/ros/gibson-ros/turtlebot_nonviz.py:35-37]()

## Real Robot Deployment Workflow

The deployment process leverages the domain adaptation capabilities of the Goggles system (see [Domain Adaptation (Goggles)](#7.2)) combined with ROS topic compatibility:

### Deployment Components

| Component | Simulation | Real Robot |
|-----------|------------|------------|
| Environment | `TurtlebotNavigateEnv` | Physical Turtlebot |
| Sensor Data | Gibson rendering pipeline | Hardware sensors |
| Motor Control | PyBullet physics | Hardware actuators |
| Navigation | ROS navigation stack | ROS navigation stack |

### Topic Mapping

The `gibson-ros` package publishes and subscribes to standard ROS topics:

**Published Topics:**
- `/gibson_ros/camera/rgb/image` - RGB sensor data (`sensor_msgs/Image`)
- `/gibson_ros/camera/depth/depth` - Depth sensor data (`sensor_msgs/Image`) 
- `/gibson_ros/camera/depth/depth_raw` - Raw depth data (`sensor_msgs/Image`)
- `/gibson_ros/camera/depth/camera_info` - Camera parameters (`sensor_msgs/CameraInfo`)
- `/odom` - Odometry data (`nav_msgs/Odometry`)

**Subscribed Topics:**
- `/mobile_base/commands/velocity` - Velocity commands (`geometry_msgs/Twist`)
- `/gibson_ros/sim_clock` - Simulation synchronization (`std_msgs/Int64`)

Sources: [examples/ros/gibson-ros/README.md:83-110]()

## Environment Configuration

ROS integration requires specific environment configuration through YAML files. The configuration supports both discrete and continuous action spaces:

```mermaid
graph LR
    subgraph "Configuration Files"
        A["turtlebot_nonviz.yaml"]
        B["play_turtlebot_nonviz.yaml"]
    end
    
    subgraph "Environment Parameters"
        C["envname: TurtlebotNavigateEnv"]
        D["is_discrete: true/false"]
        E["output: [nonviz_sensor]"]
        F["mode: gui/headless"]
    end
    
    subgraph "ROS Scripts"
        G["turtlebot_nonviz.py"]
        H["play_turtlebot_nonviz.py"]
    end
    
    A --> C
    A --> D
    B --> E
    A --> F
    C --> G
    D --> G
    E --> H
    F --> H
```

Sources: [examples/ros/gibson-ros/turtlebot_nonviz.yaml:1-31](), [examples/ros/gibson-ros/play_turtlebot_nonviz.yaml:1-31]()

## Installation and Dependencies

The ROS integration requires Python 2.7 compatibility and specific dependency management:

### Package Dependencies

The `gibson-ros` package declares dependencies in `package.xml`:
- `roscpp` - C++ ROS libraries
- `rospy` - Python ROS libraries  
- `std_msgs` - Standard message types
- `turtlebot_navigation` - Navigation stack
- `map_server` - Map serving capabilities

### Environment Setup Requirements

1. ROS Kinetic installation
2. Python 2.7 virtual environment (ROS compatibility requirement)
3. Gibson installed from source
4. Path and PYTHONPATH configuration for conda/anaconda conflicts

Sources: [examples/ros/gibson-ros/package.xml:51-64](), [examples/ros/gibson-ros/README.md:23-43]()

## Supported Navigation Algorithms

The ROS integration supports multiple SLAM and navigation algorithms through launch file configurations:

| Algorithm | Launch Command | Use Case |
|-----------|----------------|----------|
| GMapping | `roslaunch gibson-ros turtlebot_gmapping.launch` | Grid-based SLAM |
| Hector Mapping | `roslaunch gibson-ros turtlebot_hector_mapping.launch` | Scan-matching SLAM |
| Navigation Stack | `roslaunch gibson-ros turtlebot_navigation.launch` | Path planning with pre-built maps |

Sources: [examples/ros/gibson-ros/README.md:63-67]()

---

# Page: ROS Integration

# ROS Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/ros/gibson-ros/CMakeLists.txt](examples/ros/gibson-ros/CMakeLists.txt)
- [examples/ros/gibson-ros/README.md](examples/ros/gibson-ros/README.md)
- [examples/ros/gibson-ros/launch/turtlebot_hector_mapping.launch](examples/ros/gibson-ros/launch/turtlebot_hector_mapping.launch)
- [examples/ros/gibson-ros/launch/turtlebot_nonviz.launch](examples/ros/gibson-ros/launch/turtlebot_nonviz.launch)
- [examples/ros/gibson-ros/launch/turtlebot_rgbd.launch](examples/ros/gibson-ros/launch/turtlebot_rgbd.launch)
- [examples/ros/gibson-ros/misc/node_topo.jpg](examples/ros/gibson-ros/misc/node_topo.jpg)
- [examples/ros/gibson-ros/misc/slam.png](examples/ros/gibson-ros/misc/slam.png)
- [examples/ros/gibson-ros/package.xml](examples/ros/gibson-ros/package.xml)
- [examples/ros/gibson-ros/play_turtlebot_nonviz.py](examples/ros/gibson-ros/play_turtlebot_nonviz.py)
- [examples/ros/gibson-ros/play_turtlebot_nonviz.yaml](examples/ros/gibson-ros/play_turtlebot_nonviz.yaml)
- [examples/ros/gibson-ros/rviz/robot.rviz](examples/ros/gibson-ros/rviz/robot.rviz)
- [examples/ros/gibson-ros/simulation_clock.py](examples/ros/gibson-ros/simulation_clock.py)
- [examples/ros/gibson-ros/turtlebot_nonviz.py](examples/ros/gibson-ros/turtlebot_nonviz.py)
- [examples/ros/gibson-ros/turtlebot_nonviz.yaml](examples/ros/gibson-ros/turtlebot_nonviz.yaml)
- [examples/ros/gibson-ros/turtlebot_rgbd.py](examples/ros/gibson-ros/turtlebot_rgbd.py)
- [examples/ros/gibson-ros/turtlebot_rgbd.yaml](examples/ros/gibson-ros/turtlebot_rgbd.yaml)
- [gibson/core/channels/depth_render/MistShadingRTT.fragmentshader](gibson/core/channels/depth_render/MistShadingRTT.fragmentshader)

</details>



This document covers the `gibson-ros` package, which provides ROS (Robot Operating System) integration for GibsonEnv. This integration enables seamless deployment of policies trained in Gibson simulation onto real robots by implementing a ROS node topology compatible with standard navigation stacks like `turtlebot_navigation`.

For information about the core Gibson simulation environment, see [3.1](#3.1). For training systems that can be deployed through this ROS integration, see [5.1](#5.1).

## Overview

The `gibson-ros` package creates a bridge between GibsonEnv's simulation capabilities and ROS's robotics ecosystem. The integration follows the same node topology and topics as existing ROS navigation packages, enabling trained policies to transfer to real robots with minimal changes.

```mermaid
graph TB
    subgraph "Gibson Simulation"
        A[TurtlebotNavigateEnv]
        B["Gibson 3D Renderer"]
        C["PyBullet Physics"]
    end
    
    subgraph "ROS Bridge Nodes"
        D[turtlebot_rgbd.py]
        E[simulation_clock.py]
    end
    
    subgraph "ROS Navigation Stack"
        F["move_base"]
        G["gmapping / hector_mapping"]
        H["depthimage_to_laserscan"]
        I["rviz"]
    end
    
    subgraph "Robot Hardware Interface"
        J["/mobile_base/commands/velocity"]
        K["TF transforms"]
        L["Sensor topics"]
    end
    
    A --> D
    B --> D
    C --> D
    E --> D
    D --> F
    D --> G
    D --> H
    D --> I
    F --> J
    D --> K
    D --> L
```

**Gibson-ROS System Architecture**

The system enables policies trained in Gibson to deploy directly onto physical robots by maintaining topic compatibility with standard ROS navigation stacks.

Sources: [examples/ros/gibson-ros/README.md:13-16](), [examples/ros/gibson-ros/turtlebot_rgbd.py:1-127]()

## Node Topology and Communication

The ROS integration implements two primary nodes that handle simulation synchronization and sensor data publishing:

```mermaid
graph LR
    subgraph "Core Nodes"
        A[gibson-sim]
        B[gibson_ros_clock]
    end
    
    subgraph "Published Topics"
        C["/gibson_ros/camera/rgb/image"]
        D["/gibson_ros/camera/depth/image"]
        E["/gibson_ros/camera/depth/image_raw"]
        F["/gibson_ros/camera/depth/camera_info"]
        G["/odom"]
    end
    
    subgraph "Subscribed Topics"
        H["/mobile_base/commands/velocity"]
        I["/gibson_ros/sim_clock"]
    end
    
    subgraph "TF Frames"
        J["odom → base_footprint"]
        K["camera_depth_optical_frame"]
    end
    
    B --> I
    I --> A
    H --> A
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
    A --> J
    A --> K
```

**ROS Node Communication Diagram**

Sources: [examples/ros/gibson-ros/turtlebot_rgbd.py:34-41](), [examples/ros/gibson-ros/simulation_clock.py:5-11]()

### Primary Nodes

| Node Name | Script | Purpose |
|-----------|--------|---------|
| `gibson-sim` | `turtlebot_rgbd.py` | Main simulation bridge, publishes sensor data and odometry |
| `gibson_ros_clock` | `simulation_clock.py` | Simulation clock synchronization at 1000Hz |

Sources: [examples/ros/gibson-ros/turtlebot_rgbd.py:110](), [examples/ros/gibson-ros/simulation_clock.py:7]()

### Synchronization Protocol

The simulation operates on a step-based synchronization model where each simulation step is triggered by a clock message:

1. `simulation_clock.py` publishes timestamped messages to `/gibson_ros/sim_clock`
2. `turtlebot_rgbd.py` receives clock messages via `callback_step()`
3. Each clock message triggers one simulation step with current velocity commands
4. Sensor data and odometry are published after each step

Sources: [examples/ros/gibson-ros/turtlebot_rgbd.py:49-51](), [examples/ros/gibson-ros/turtlebot_rgbd.py:124](), [examples/ros/gibson-ros/simulation_clock.py:8-11]()

## Topics and Message Types

The integration publishes and subscribes to standard ROS sensor and navigation topics:

### Published Topics

| Topic | Message Type | Purpose | Frame ID |
|-------|-------------|---------|----------|
| `/gibson_ros/camera/rgb/image` | `sensor_msgs/Image` | RGB camera data | `camera_depth_optical_frame` |
| `/gibson_ros/camera/depth/image` | `sensor_msgs/Image` | Depth data (float32, meters) | `camera_depth_optical_frame` |
| `/gibson_ros/camera/depth/image_raw` | `sensor_msgs/Image` | Raw depth data (uint16, millimeters) | `camera_depth_optical_frame` |
| `/gibson_ros/camera/depth/camera_info` | `sensor_msgs/CameraInfo` | Camera calibration parameters | `camera_depth_optical_frame` |
| `/odom` | `nav_msgs/Odometry` | Robot odometry from simulation | `odom` |

### Subscribed Topics

| Topic | Message Type | Purpose |
|-------|-------------|---------|
| `/mobile_base/commands/velocity` | `geometry_msgs/Twist` | Robot velocity commands |
| `/gibson_ros/sim_clock` | `std_msgs/Int64` | Simulation synchronization |

Sources: [examples/ros/gibson-ros/README.md:77-110](), [examples/ros/gibson-ros/turtlebot_rgbd.py:34-41]()

### Camera Parameters

The camera configuration is hardcoded with the following intrinsic parameters:

```
height: 256, width: 256
K: [128, 0.0, 128.5, 0.0, 128, 128.5, 0.0, 0.0, 1.0]
distortion_model: "plumb_bob"
D: [0.0, 0.0, 0.0, 0.0, 0.0]
```

Sources: [examples/ros/gibson-ros/turtlebot_rgbd.py:75-78]()

## Launch Configurations

The package provides multiple launch configurations for different navigation scenarios:

```mermaid
graph TD
    A[turtlebot_rgbd.launch]
    B[turtlebot_gmapping.launch]
    C[turtlebot_hector_mapping.launch]
    D[turtlebot_navigation.launch]
    E[turtlebot_nonviz.launch]
    
    subgraph "Common Components"
        F["turtlebot_gibson_sim node"]
        G["gibson_clock node"]
        H["robot_state_publisher"]
        I["joint_state_publisher"]
        J["cmd_vel_mux"]
        K["depthimage_to_laserscan"]
    end
    
    subgraph "Navigation Components"
        L["gmapping"]
        M["hector_mapping"]
        N["move_base"]
        O["rviz"]
    end
    
    A --> F
    A --> G
    A --> H
    A --> I
    A --> J
    A --> K
    A --> O
    
    B --> L
    C --> M
    D --> N
```

**Launch File Architecture**

### Core Launch Files

| Launch File | Purpose | Additional Nodes |
|-------------|---------|------------------|
| `turtlebot_rgbd.launch` | Basic sensor data publishing | RViz visualization |
| `turtlebot_gmapping.launch` | SLAM with gmapping | `gmapping` node |
| `turtlebot_hector_mapping.launch` | SLAM with Hector SLAM | `hector_mapping` node |
| `turtlebot_navigation.launch` | Full navigation stack | `move_base` with pre-built map |
| `turtlebot_nonviz.launch` | Non-visual sensor mode | Simplified sensor output |

Sources: [examples/ros/gibson-ros/launch/turtlebot_rgbd.launch:1-46](), [examples/ros/gibson-ros/launch/turtlebot_hector_mapping.launch:44-49]()

### Depth-to-Laser Conversion

All launch configurations include `depthimage_to_laserscan` conversion:

```xml
<node pkg="depthimage_to_laserscan" type="depthimage_to_laserscan" name="depthimage_to_laserscan">
  <param name="scan_height" value="2"/>
  <param name="output_frame_id" value="/camera_depth_frame"/>
  <param name="range_min" value="0.45"/>
  <remap from="image" to="/gibson_ros/camera/depth/image"/>
  <remap from="scan" to="/scan"/>
</node>
```

This enables compatibility with laser-scan-based navigation algorithms.

Sources: [examples/ros/gibson-ros/launch/turtlebot_rgbd.launch:36-42]()

## Environment Configuration

The simulation behavior is controlled through YAML configuration files that specify the Gibson environment parameters:

### Configuration Parameters

| Parameter | Example Value | Purpose |
|-----------|---------------|---------|
| `envname` | `TurtlebotNavigateEnv` | Gibson environment class |
| `model_id` | `space7` | 3D scene identifier |
| `target_pos` | `[-14.3, 45.07, 0.5]` | Goal position |
| `initial_pos` | `[-14.3, 5, 1.2]` | Starting position |
| `output` | `[nonviz_sensor, rgb_filled, depth]` | Sensor modalities |
| `resolution` | `256` | Image resolution |
| `frameskip` | `10` | Simulation steps per control input |

### Example Configurations

The package includes several pre-configured environments:

- `turtlebot_rgbd.yaml`: Full visual and depth sensing in `space7` environment
- `turtlebot_nonviz.yaml`: Non-visual sensors only in `stadium` environment  
- `play_turtlebot_nonviz.yaml`: Interactive control mode

Sources: [examples/ros/gibson-ros/turtlebot_rgbd.yaml:1-31](), [examples/ros/gibson-ros/turtlebot_nonviz.yaml:1-31]()

## Installation Requirements

The ROS integration has specific installation requirements due to ROS Python 2.7 dependency:

### Prerequisites

1. **ROS Kinetic** - Full ROS installation with navigation stack
2. **Python 2.7** - Required for ROS compatibility (Python 3.x not supported)
3. **Gibson from source** - Must be installed in Python 2.7 virtual environment
4. **Catkin workspace** - For building the `gibson-ros` package

### Environment Setup

```bash
# Create Python 2.7 virtual environment
# Install Gibson from source in this environment

# Link gibson-ros to catkin workspace
ln -s $PWD/examples/ros/gibson-ros/ ~/catkin_ws/src/

# Build package
cd ~/catkin_ws && catkin_make

# Install dependencies
rosdep install gibson-ros
```

### Path Configuration

The integration requires careful `PATH` and `PYTHONPATH` management to avoid conflicts between Anaconda and ROS:

- Remove conda paths from `$PATH`
- Ensure `/usr/lib/python2.7/dist-packages/` is in `PYTHONPATH`
- Include ROS Python libraries: `/opt/ros/kinetic/lib/python2.7/dist-packages`
- Add Gibson installation path to `PYTHONPATH`

Sources: [examples/ros/gibson-ros/README.md:20-50]()

---

# Page: User Interface and Visualization

# User Interface and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/configs/benchmark.yaml](examples/configs/benchmark.yaml)
- [examples/demo/benchmark_fps.py](examples/demo/benchmark_fps.py)
- [gibson/envs/env_ui.py](gibson/envs/env_ui.py)
- [gibson/utils/templates/index.html](gibson/utils/templates/index.html)
- [gibson/utils/web_ui.py](gibson/utils/web_ui.py)

</details>



This document covers the user interface and visualization systems in GibsonEnv, which provide real-time visual feedback and monitoring capabilities for simulation environments. The UI system supports multiple rendering modalities, web-based remote visualization, and recording functionality for analysis and debugging.

For information about ROS-based visualization and robot deployment interfaces, see [ROS Integration](#6.1). For details about the underlying 3D rendering pipeline that generates the visual data, see [3D Rendering Pipeline](#3.3).

## Architecture Overview

The visualization system consists of two main components: a local UI system built on pygame for direct display, and a web-based interface for remote monitoring. Both systems receive multi-modal sensor data and present it through configurable view layouts.

```mermaid
graph TD
    subgraph "Environment System"
        A[CameraRobotEnv] --> B["Multi-modal Sensors"]
        B --> C["RGB, Depth, Normal, Semantics"]
    end
    
    subgraph "UI System Core"
        D[SimpleUI] --> E[OneViewUI]
        D --> F[TwoViewUI] 
        D --> G[ThreeViewUI]
        D --> H[FourViewUI]
        I["View Enum"] --> D
    end
    
    subgraph "Display Backends"
        J[pygame_display] --> K["Local Window"]
        L[ZMQ_socket] --> M["TCP Publisher"]
    end
    
    subgraph "Web Interface"
        N[Flask_app] --> O["HTTP Server"]
        P[ZMQ_subscriber] --> Q["Video Stream"]
        R["index.html"] --> S["Browser Display"]
    end
    
    subgraph "Recording System"
        T["CV2 Recording"] --> U["Frame Capture"]
        V["Video Export"] --> W["File Output"]
    end
    
    C --> D
    D --> J
    D --> L
    M --> P
    P --> N
    N --> R
    D --> T
    T --> V
    
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style N fill:#9ff,stroke:#333,stroke-width:2px
```

**UI System Architecture**: The visualization system processes multi-modal sensor data through configurable UI layouts, supporting both local pygame display and web-based remote access via ZMQ communication.

Sources: [gibson/envs/env_ui.py:1-370](), [gibson/utils/web_ui.py:1-53]()

## Core UI System

The UI system is built around the `SimpleUI` base class, which provides a framework for displaying multiple sensor modalities in configurable layouts. The system supports various preset configurations through specialized subclasses.

### SimpleUI Base Class

The `SimpleUI` class [gibson/envs/env_ui.py:31-146]() serves as the foundation for all UI implementations. It manages a pygame display surface, ZMQ communication socket, and recording functionality.

Key components:
- **Display Management**: Creates pygame surfaces with configurable dimensions
- **ZMQ Publisher**: Broadcasts UI frames on TCP port for remote access
- **View Components**: Supports multiple sensor modalities defined by `View` enum
- **Recording System**: Captures frames for video export and analysis

```mermaid
graph LR
    subgraph "SimpleUI_Class"
        A["__init__()"] --> B["screen_setup"]
        A --> C["zmq_socket"]
        A --> D["components_config"]
        
        E["update_view()"] --> F["_add_image()"]
        F --> G["screen_arr_update"]
        
        H["refresh()"] --> I["pygame_display"]
        H --> J["zmq_publish"]
        H --> K["recording_check"]
        
        L["start_record()"] --> M["cv2_setup"]
        N["end_record()"] --> O["file_cleanup"]
    end
    
    P["View_Enum"] --> E
    Q["env.config"] --> A
```

**SimpleUI Class Structure**: Core methods and data flow within the base UI class, showing initialization, view updates, and display refresh cycles.

Sources: [gibson/envs/env_ui.py:31-146]()

### UI Layout Variants

The system provides several predefined layouts for different use cases:

| UI Class | Layout | Use Case | Positions |
|----------|--------|----------|-----------|
| `OneViewUI` | 1×1 | Single modality focus | `[(0,0)]` |
| `TwoViewUI` | 2×1 | Side-by-side comparison | `[(0,0), (windowsz,0)]` |
| `ThreeViewUI` | 3×1 | Triple view analysis | `[(0,0), (windowsz,0), (2*windowsz,0)]` |
| `FourViewUI` | 2×2 | Quad view monitoring | `[(0,0), (0,windowsz), (windowsz,0), (windowsz,windowsz)]` |

Each variant inherits from `SimpleUI` and defines specific position arrays for image placement [gibson/evs/env_ui.py:147-198]().

Sources: [gibson/envs/env_ui.py:147-198]()

## View Types and Modalities

The visualization system supports multiple sensor modalities through the `View` enum [gibson/envs/env_ui.py:20-28]():

```mermaid
graph TD
    subgraph "View_Modalities"
        A["EMPTY"] --> B["Placeholder"]
        C["RGB_FILLED"] --> D["Neural Completion"]
        E["RGB_PREFILLED"] --> F["Raw RGB"]
        G["DEPTH"] --> H["Distance Maps"]
        I["NORMAL"] --> J["Surface Normals"]
        K["SEMANTICS"] --> L["Semantic Labels"]
        M["PHYSICS"] --> N["Physics Debug"]
        O["MAP"] --> P["Top-down View"]
    end
    
    subgraph "Configuration"
        Q["env.config"] --> R["ui_components"]
        R --> S["Active Modalities"]
    end
    
    subgraph "Update_Process"
        T["update_view()"] --> U["tag_matching"]
        U --> V["position_lookup"]
        V --> W["image_placement"]
    end
    
    S --> T
```

**View Modality System**: Different sensor types and their processing pipeline through the UI update mechanism.

The `ui_components` configuration field specifies which modalities to display [examples/configs/benchmark.yaml:14]():

```yaml
ui_components: [RGB_FILLED, DEPTH]
```

Sources: [gibson/envs/env_ui.py:20-28](), [examples/configs/benchmark.yaml:14]()

## Web Interface System

The web interface enables remote visualization through a Flask application that receives video streams via ZMQ and serves them over HTTP.

### Flask Web Server

The web server [gibson/utils/web_ui.py:1-53]() implements a simple streaming architecture:

```mermaid
sequenceDiagram
    participant UI as "SimpleUI"
    participant ZMQ as "ZMQ Socket"
    participant Flask as "Flask App"
    participant Browser as "Web Browser"
    
    UI->>ZMQ: publish("ui" + frame_data)
    ZMQ->>Flask: receive frame via TCP
    Flask->>Flask: pickle.loads(frame_data)
    Browser->>Flask: GET /video_feed
    Flask->>Browser: multipart/x-mixed-replace stream
    
    loop Continuous Streaming
        UI->>ZMQ: new frame
        ZMQ->>Flask: frame data
        Flask->>Browser: JPEG frame
    end
```

**Web Streaming Sequence**: Data flow from UI system through ZMQ messaging to web browser display.

### Communication Protocol

The system uses ZMQ PUB-SUB pattern for decoupled communication:

- **Publisher**: `SimpleUI.refresh()` sends frames with "ui" topic prefix [gibson/envs/env_ui.py:112]()
- **Subscriber**: Flask app filters for "ui" messages [gibson/utils/web_ui.py:26-27]()
- **Encoding**: Frames are pickled and JPEG-compressed for network transmission [gibson/envs/env_ui.py:110]()

The web interface is accessed via HTTP on configurable port (default 5001) [gibson/utils/web_ui.py:17]().

Sources: [gibson/utils/web_ui.py:1-53](), [gibson/envs/env_ui.py:110-112]()

## Configuration and Integration

### Environment Configuration

UI systems are configured through YAML environment files with several key parameters:

```yaml
display_ui: false          # Enable/disable UI display
ui_num: 2                 # Number of views in layout
ui_components: [RGB_FILLED, DEPTH]  # Active modalities
mode: web_ui              # Display mode: gui|headless|web_ui
```

The environment creates UI instances based on `ui_num` configuration [examples/configs/benchmark.yaml:11-14]().

### Integration with Environment System

UI systems integrate with the core environment through the configuration system:

```mermaid
graph LR
    subgraph "Environment_Init"
        A["config.yaml"] --> B["env.config"]
        B --> C["UI Class Selection"]
        C --> D["SimpleUI Creation"]
    end
    
    subgraph "Runtime_Updates"
        E["env.step()"] --> F["sensor_data"]
        F --> G["ui.update_view()"]
        G --> H["ui.refresh()"]
    end
    
    subgraph "Display_Modes"
        I["mode: gui"] --> J["pygame display"]
        K["mode: web_ui"] --> L["ZMQ + Flask"]
        M["mode: headless"] --> N["no display"]
    end
    
    D --> G
    B --> I
    B --> K
    B --> M
```

**Configuration Integration**: How UI systems are configured and integrated with the environment runtime.

Sources: [examples/configs/benchmark.yaml:11-14](), [examples/configs/benchmark.yaml:30]()

## Recording and Visualization Features

### Video Recording System

The UI system includes built-in recording capabilities for analysis and debugging:

- **Manual Control**: Press 'r' to start recording, 'q' to stop [gibson/envs/env_ui.py:92-95]()
- **Frame Capture**: Individual PNG frames saved with timestamps [gibson/envs/env_ui.py:100]()
- **Directory Structure**: Creates timestamped directories for organization [gibson/envs/env_ui.py:126-132]()

### Profiling and Performance

The system integrates with the profiling framework for performance monitoring:

```python
# Performance profiling during refresh cycles
with Profiler("Refreshing"):
    pygame.display.flip()
```

This enables analysis of UI rendering performance in relation to overall simulation speed [gibson/envs/env_ui.py:104]().

### Debugging and Diagnostics

The UI system supports diagnostic features:
- **First Frame Saving**: Automatically saves initial frames for debugging [gibson/envs/env_ui.py:66-70]()
- **Show Diagnostics**: Configurable diagnostic display mode [examples/configs/benchmark.yaml:12]()
- **Verbose Output**: Detailed logging for troubleshooting [examples/configs/benchmark.yaml:31]()

Sources: [gibson/envs/env_ui.py:88-145](), [examples/configs/benchmark.yaml:12]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/configs/play/play_husky_semantics.yaml](examples/configs/play/play_husky_semantics.yaml)
- [examples/demo/play_husky_semantics.py](examples/demo/play_husky_semantics.py)
- [gibson/envs/env_utils.py](gibson/envs/env_utils.py)
- [gibson/utils/semantics.md](gibson/utils/semantics.md)

</details>



This document covers the specialized capabilities and advanced functionality available in GibsonEnv beyond the core simulation framework. These features enable sophisticated perception tasks, real-world transfer, and multi-modal sensor processing.

For basic environment setup and configuration, see [Environment Configuration](#5.2). For integration with external systems, see [External Integration](#6).

## Overview

GibsonEnv provides two major advanced feature sets that extend its core simulation capabilities:

1. **Semantic Rendering System** - Multi-modal semantic annotation support using Stanford 2D3DS and Matterport3D datasets
2. **Domain Adaptation (Goggles)** - Sim-to-real transfer system with neural completion networks

These systems work together to enable sophisticated embodied AI research with seamless deployment to real-world scenarios.

## Semantic Rendering Architecture

The semantic rendering system integrates multiple dataset formats and provides configurable color coding schemes for semantic scene understanding.

### Semantic Processing Pipeline

```mermaid
graph TD
    subgraph "Dataset Sources"
        A1["Stanford 2D3DS<br/>space7"]
        A2["Matterport3D<br/>17DRP5sb8fy"]
    end
    
    subgraph "Configuration System"
        B1["YAML Config<br/>semantic_source: 1|2"]
        B2["YAML Config<br/>semantic_color: 1|2"]
        B3["UI Components<br/>SEMANTICS"]
    end
    
    subgraph "Processing Functions"
        C1["get_segmentId_by_name_2D3DS()<br/>gibson/envs/env_utils.py"]
        C2["get_segmentId_by_name_MP3D()<br/>gibson/envs/env_utils.py"]
        C3["get_semantic_label_list_2D3DS()<br/>gibson/envs/env_utils.py"]
    end
    
    subgraph "Rendering Pipeline"
        D1["SemanticRobotEnv<br/>Environment Class"]
        D2["semantic_color.hpp<br/>Color Coding Logic"]
        D3["RGB Semantic Output<br/>Multi-modal Sensors"]
    end
    
    A1 --> C1
    A2 --> C2
    B1 --> D1
    B2 --> D2
    B3 --> D1
    C1 --> D1
    C2 --> D1
    C3 --> C1
    D1 --> D2
    D2 --> D3
```

**Semantic Data Flow Pipeline**

Sources: [gibson/utils/semantics.md:1-64](), [gibson/envs/env_utils.py:1-67]()

### Configuration Options

The semantic system supports multiple configuration parameters that control dataset selection and rendering behavior:

| Parameter | Values | Description |
|-----------|---------|-------------|
| `semantic_source` | `1` | Stanford 2D3DS dataset |
| `semantic_source` | `2` | Matterport3D dataset |
| `semantic_color` | `1` | Instance-by-instance color coding |
| `semantic_color` | `2` | Semantic label color coding |
| `ui_components` | `[SEMANTICS]` | Enable semantic visualization |
| `output` | `[semantics]` | Include semantic sensor output |

Sources: [gibson/utils/semantics.md:13-25](), [examples/configs/play/play_husky_semantics.yaml:1-35]()

### Semantic Environment Classes

```mermaid
graph TD
    subgraph "Environment Hierarchy"
        A["BaseRobotEnv<br/>Core Environment"]
        B["CameraRobotEnv<br/>Multi-modal Sensors"]
        C["SemanticRobotEnv<br/>Semantic Capabilities"]
        D["HuskySemanticNavigateEnv<br/>Semantic Navigation"]
    end
    
    subgraph "Configuration Processing"
        E["YAML Config Parser<br/>semantic_source/semantic_color"]
        F["UI Component Handler<br/>SEMANTICS display"]
        G["Output Specification<br/>semantics sensor"]
    end
    
    subgraph "Dataset Integration"
        H["Stanford 2D3DS Parser<br/>space7 model"]
        I["Matterport3D Parser<br/>17DRP5sb8fy model"]
        J["Semantic Label Processing<br/>Object/Category mapping"]
    end
    
    A --> B
    B --> C
    C --> D
    E --> D
    F --> D
    G --> D
    H --> J
    I --> J
    J --> C
```

**Semantic Environment Class Hierarchy**

Sources: [examples/demo/play_husky_semantics.py:1-17](), [gibson/utils/semantics.md:7-8]()

### Color Coding Schemes

The semantic rendering system provides two distinct color coding approaches implemented in the C++ rendering pipeline:

#### Instance-by-Instance Color Coding
- Assigns random distinctive colors to each semantic instance
- Colors preserved across trials for consistency
- Intuitive visualization but no direct semantic class lookup
- Configuration: `semantic_color: 1`

#### Semantic Label Color Coding  
- Renders semantic labels directly as RGB values
- Enables direct pixel-to-semantic mapping
- Dark appearance to human eyes but machine-readable
- RGB encoding: `{(segment_id >> 16) % 256, (segment_id >> 8) % 256, segment_id % 256}`
- Configuration: `semantic_color: 2`

Sources: [gibson/utils/semantics.md:42-64]()

### Semantic Utility Functions

The semantic processing system provides specialized utility functions for different dataset formats:

```mermaid
graph LR
    subgraph "Matterport3D Processing"
        A["get_segmentId_by_name_MP3D()"]
        A1["Category ID Extraction<br/>C lines"]
        A2["Object ID Mapping<br/>O lines"] 
        A3["Element ID Collection<br/>E lines"]
    end
    
    subgraph "Stanford 2D3DS Processing"
        B["get_segmentId_by_name_2D3DS()"]
        B1["get_semantic_label_list_2D3DS()"]
        B2["Label Parsing<br/>usemtl lines"]
        B3["Object Name Matching<br/>5-part/3-part format"]
    end
    
    subgraph "Common Interface"
        C["Semantic Query API<br/>Object name → IDs"]
        C1["category_ids"]
        C2["object_ids"]
        C3["segment_ids"]
    end
    
    A --> A1
    A1 --> A2
    A2 --> A3
    A3 --> C
    B --> B1
    B1 --> B2
    B2 --> B3
    B3 --> C
    C --> C1
    C --> C2
    C --> C3
```

**Semantic Utility Function Architecture**

Sources: [gibson/envs/env_utils.py:2-67]()

## Domain Adaptation System

GibsonEnv includes the Goggles domain adaptation system for sim-to-real transfer, enabling trained policies to deploy effectively on real robots.

### Goggles Architecture Overview

```mermaid
graph TD
    subgraph "Simulation Environment"
        A["Gibson Simulator<br/>High-fidelity Rendering"]
        A1["Neural Completion<br/>Filler Networks"]
        A2["Multi-modal Sensors<br/>RGB/Depth/Normal"]
    end
    
    subgraph "Domain Adaptation Pipeline"
        B["Goggles Transform<br/>Sim-to-Real Transfer"]
        B1["Filler Networks<br/>Missing Region Completion"]
        B2["Unfiller Networks<br/>Real-world Processing"]
    end
    
    subgraph "Real Robot Deployment"
        C["ROS Integration<br/>gibson-ros package"]
        C1["Real Sensor Data<br/>Camera/Lidar Input"]
        C2["Policy Execution<br/>Trained RL Agents"]
    end
    
    A --> A1
    A1 --> A2
    A2 --> B
    B --> B1
    B1 --> B2
    B2 --> C
    C --> C1
    C1 --> C2
```

**Goggles Domain Adaptation Pipeline**

The Goggles system addresses the reality gap by:
- Training with neural completion of missing visual information
- Learning robust representations that transfer to real sensors
- Providing seamless integration with ROS-based robot platforms

Sources: System architecture diagrams and [ROS Integration](#6.1) documentation

## Usage Examples

### Basic Semantic Navigation Setup

Configure semantic rendering in your environment YAML:

```yaml
# Enable semantic processing
use_filler: true
semantic_source: 1  # Stanford 2D3DS
semantic_color: 1   # Instance coloring
ui_components: [RGB_FILLED, SEMANTICS]
output: [nonviz_sensor, rgb_filled, semantics]
```

### Semantic Environment Instantiation

```python
# From examples/demo/play_husky_semantics.py
from gibson.envs.husky_env import HuskySemanticNavigateEnv

env = HuskySemanticNavigateEnv(config=config_path)
```

Sources: [examples/configs/play/play_husky_semantics.yaml:10-24](), [examples/demo/play_husky_semantics.py:16]()

## Performance Considerations

### Semantic Model Loading
- Semantic mesh models require up to 60 seconds for initial loading and parsing
- Models are cached after first load for subsequent use
- OpenGL rendering issues may cause extended loading times

### Dataset Requirements
- Stanford 2D3DS and Matterport3D require separate license agreements
- Semantic models consume additional GPU memory compared to standard rendering
- Higher resolution semantic rendering impacts frame rates

Sources: [gibson/utils/semantics.md:31-32](), [gibson/utils/semantics.md:4-8]()

---

# Page: Semantic Rendering

# Semantic Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/configs/play/play_husky_semantics.yaml](examples/configs/play/play_husky_semantics.yaml)
- [examples/demo/play_husky_semantics.py](examples/demo/play_husky_semantics.py)
- [gibson/envs/env_utils.py](gibson/envs/env_utils.py)
- [gibson/utils/semantics.md](gibson/utils/semantics.md)

</details>



This document covers GibsonEnv's semantic rendering capabilities, including integration with Stanford 2D3DS and Matterport3D datasets for semantic scene understanding. The semantic rendering system enables agents to perceive object categories and instance segmentation within 3D environments, supporting semantic navigation tasks.

For information about the core 3D rendering pipeline, see [3D Rendering Pipeline](#3.3). For details about environment configuration, see [Environment Configuration](#5.2).

## Overview

GibsonEnv's semantic rendering system provides multi-modal sensor data that includes semantic annotations alongside RGB, depth, and normal information. The system supports two major 3D datasets with semantic annotations and offers flexible color coding schemes for different use cases.

### Semantic Rendering Architecture

```mermaid
graph TB
    subgraph "Dataset Integration"
        A1[Stanford2D3DS] --> D1["space7 Environment"]
        A2[Matterport3D] --> D2["17DRP5sb8fy Environment"]
    end
    
    subgraph "Configuration System"
        B1[semantic_source] --> B2["1: Stanford 2D3DS<br/>2: Matterport3D"]
        B3[semantic_color] --> B4["1: Instance Colors<br/>2: Label Encoding"]
        B5[ui_components] --> B6["SEMANTICS Component"]
        B7[output] --> B8["semantics Channel"]
    end
    
    subgraph "Rendering Pipeline"
        C1["HuskySemanticNavigateEnv"] --> C2["CameraRobotEnv"]
        C2 --> C3["PCRenderer Interface"]
        C3 --> C4["CUDA Semantic Processing"]
        C4 --> C5["RGB Semantic Frames"]
    end
    
    subgraph "Utility Functions"
        E1["get_segmentId_by_name_MP3D()"] --> E2["Matterport3D Parsing"]
        E3["get_segmentId_by_name_2D3DS()"] --> E4["Stanford 2D3DS Parsing"]
        E5["get_semantic_label_list_2D3DS()"] --> E6["Label Extraction"]
    end
    
    A1 --> B1
    A2 --> B1
    B2 --> C1
    B4 --> C4
    B6 --> C2
    B8 --> C5
    E2 --> C4
    E4 --> C4
    E6 --> E3
```

**Sources:** [gibson/utils/semantics.md:1-64](), [gibson/envs/env_utils.py:1-67](), [examples/configs/play/play_husky_semantics.yaml:1-35]()

## Dataset Integration

The semantic rendering system integrates with two major datasets that provide semantic annotations for 3D environments.

### Supported Datasets

| Dataset | Semantic Source ID | Example Environment | Annotation Style |
|---------|-------------------|---------------------|------------------|
| Stanford 2D3DS | `1` | `space7` | Object-context-floor hierarchy |
| Matterport3D | `2` | `17DRP5sb8fy` | Category-object-element structure |

Both datasets require separate license agreements and must be obtained independently from their respective sources.

### Dataset Structure Processing

```mermaid
graph LR
    subgraph "Stanford 2D3DS Processing"
        A1["OBJ Files"] --> A2["get_semantic_label_list_2D3DS()"]
        A2 --> A3["Label Parsing"]
        A3 --> A4["object_count_floor format<br/>or object_count_context_count_floor"]
        A5["MTL Files"] --> A6["Material Mapping"]
    end
    
    subgraph "Matterport3D Processing"
        B1["semantic.house Files"] --> B2["get_segmentId_by_name_MP3D()"]
        B2 --> B3["Category Parsing (C lines)"]
        B3 --> B4["Object Mapping (O lines)"]
        B4 --> B5["Element IDs (E lines)"]
    end
    
    A4 --> C1["Semantic Rendering"]
    B5 --> C1
    A6 --> C1
```

**Sources:** [gibson/envs/env_utils.py:24-58](), [gibson/envs/env_utils.py:2-21]()

## Configuration Setup

Semantic rendering is configured through YAML files that specify the semantic source, color scheme, and output channels.

### Required Configuration Parameters

```yaml
use_filler: true
display_ui: true
ui_components: [RGB_FILLED, SEMANTICS]
output: [nonviz_sensor, rgb_filled, semantics]
semantic_source: 1                    # 1 for Stanford 2D3DS, 2 for MP3D
semantic_color: 1                     # 1 for distinctive colors, 2 for label indices
```

### Configuration Parameters

| Parameter | Type | Values | Description |
|-----------|------|--------|-------------|
| `semantic_source` | int | `1`, `2` | Dataset source selection |
| `semantic_color` | int | `1`, `2` | Color coding scheme |
| `ui_components` | list | Must include `SEMANTICS` | UI display components |
| `output` | list | Must include `semantics` | Sensor output channels |

**Sources:** [gibson/utils/semantics.md:11-25](), [examples/configs/play/play_husky_semantics.yaml:14-35]()

## Color Coding Schemes

The semantic rendering system supports two distinct color coding approaches for different use cases.

### Instance-by-Instance Color Coding (`semantic_color: 1`)

This scheme assigns random distinctive colors to each semantic instance, preserved across trials. The RGB values are arbitrarily chosen but visually distinctive, making semantic boundaries easy to identify.

```cpp
// Random color assignment for visual distinction
color = generate_random_distinctive_color(instance_id);
```

### Semantic Label Color Coding (`semantic_color: 2`)

This scheme encodes semantic label indices directly into RGB values, enabling programmatic semantic class lookup:

```cpp
b = ( segment_id ) % 256;
g = ( segment_id >> 8 ) % 256;
r = ( segment_id >> 16 ) % 256;
color = {r, g, b}
```

The encoded RGB values can be decoded back to semantic labels for analysis and navigation tasks.

**Sources:** [gibson/utils/semantics.md:42-63](), [gibson/core/channels/common/semantic_color.hpp]()

## Semantic Data Extraction

The system provides utilities for extracting semantic information from both supported datasets.

### Matterport3D Extraction

The `get_segmentId_by_name_MP3D()` function parses semantic hierarchy files:

- **Category lines (`C`)**: Define semantic categories
- **Object lines (`O`)**: Map objects to categories  
- **Element lines (`E`)**: Map elements to objects

### Stanford 2D3DS Extraction

The `get_segmentId_by_name_2D3DS()` function processes OBJ files with semantic labels in two formats:
- **5-component**: `object_count_context_count_floor`
- **3-component**: `object_count_floor`

### Semantic Query System

```mermaid
graph TB
    subgraph "Query Interface"
        A1["Object Name Query"] --> A2["get_segmentId_by_name_MP3D()"]
        A1 --> A3["get_segmentId_by_name_2D3DS()"]
    end
    
    subgraph "MP3D Processing"
        A2 --> B1["Parse Category IDs"]
        B1 --> B2["Extract Object IDs"]
        B2 --> B3["Return Segment IDs"]
    end
    
    subgraph "2D3DS Processing"
        A3 --> C1["get_semantic_label_list_2D3DS()"]
        C1 --> C2["Parse Label Format"]
        C2 --> C3["Match Object Names"]
        C3 --> C4["Return Object IDs"]
    end
    
    B3 --> D1["Semantic Segmentation"]
    C4 --> D1
```

**Sources:** [gibson/envs/env_utils.py:2-21](), [gibson/envs/env_utils.py:24-49](), [gibson/envs/env_utils.py:52-58]()

## Environment Integration

Semantic rendering integrates with the environment system through specialized environment classes and sensor configurations.

### HuskySemanticNavigateEnv

The `HuskySemanticNavigateEnv` class extends the base navigation environment to include semantic perception capabilities. It inherits from the standard `HuskyNavigateEnv` but adds semantic sensor modalities.

### Sensor Output Integration

The semantic rendering system outputs semantic frames alongside other sensor modalities:

```python
output: [nonviz_sensor, rgb_filled, depth, normal, semantics]
```

The `semantics` channel provides RGB-encoded semantic information that can be processed by navigation algorithms or decoded for semantic analysis.

**Sources:** [examples/demo/play_husky_semantics.py:1-17](), [examples/configs/play/play_husky_semantics.yaml:24]()

## Usage Example

The following demonstrates basic semantic rendering setup and execution:

### Configuration File Setup

Create a YAML configuration file with semantic rendering enabled:

```yaml
envname: HuskyNavigateEnv
model_id: space7                      # Stanford 2D3DS environment
semantic_source: 1                    # Use Stanford 2D3DS
semantic_color: 1                     # Use distinctive colors
ui_components: [RGB_FILLED, SEMANTICS]
output: [nonviz_sensor, semantics]
```

### Environment Initialization

```python
from gibson.envs.husky_env import HuskySemanticNavigateEnv

env = HuskySemanticNavigateEnv(config=config_file)
```

### Running Semantic Demo

The system includes a demo script for testing semantic rendering:

```bash
python examples/demo/play_husky_semantics.py
```

**Sources:** [examples/demo/play_husky_semantics.py:5-16](), [examples/configs/play/play_husky_semantics.yaml:1-35](), [gibson/utils/semantics.md:27-30]()

---

# Page: Domain Adaptation (Goggles)

# Domain Adaptation (Goggles)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [build.sh](build.sh)
- [examples/ros/gibson-ros/goggle.py](examples/ros/gibson-ros/goggle.py)
- [misc/CHANGELOG.md](misc/CHANGELOG.md)
- [misc/agents.gif](misc/agents.gif)
- [setup.py](setup.py)

</details>



The Goggles system provides domain adaptation capabilities for transferring agents trained in Gibson simulation to real-world deployment. This mechanism addresses the visual domain gap between simulated and real camera data by learning inverse transformations that make real-world images appear as if they were rendered through Gibson's simulation pipeline.

For information about the core rendering pipeline that Goggles adapts from, see [3D Rendering Pipeline](#3.3). For ROS deployment integration, see [ROS Integration](#6.1).

## System Overview

The Goggles domain adaptation system operates on the principle of creating a joint visual space between simulated and real images, rather than attempting perfect photorealistic rendering. This approach provides a deterministic pathway for traversing between simulation and reality domains.

### Domain Adaptation Architecture

```mermaid
graph TB
    subgraph "Training Phase"
        A[Gibson_Renderer] --> B["Point Cloud Rendering I_s"]
        B --> C["Filler Network f(I_s)"]
        D["Real Images I_t"] --> E["Unfiller Network u(I_t)"]
        C --> F["Joint Loss Function"]
        E --> F
        F --> G["Minimize distance between f(I_s) and u(I_t)"]
    end
    
    subgraph "Deployment Phase"
        H["Real Camera Feed"] --> I["Unfiller Network u"]
        I --> J["Gibson-like Images"]
        J --> K["Trained RL Agent"]
        K --> L["Robot Actions"]
    end
    
    subgraph "Asset Storage"
        M["unfiller_128.pth"]
        N["unfiller_256.pth"] 
        O["unfiller_512.pth"]
    end
    
    E --> M
    E --> N
    E --> O
    I --> N
```

**Domain Adaptation Pipeline**: The training phase learns paired transformations between Gibson-rendered images and real-world images, while deployment applies the unfiller network to real camera feeds.

Sources: [README.md:464-475](), [examples/ros/gibson-ros/goggle.py:56-65]()

### Goggles Code Architecture

```mermaid
graph TB
    subgraph "Core Components"
        A["Goggle Class"] --> B["load_model()"]
        A --> C["rgb_callback()"]
        A --> D["depth_callback()"]
        B --> E["CompletionNet"]
        E --> F["unfiller_256.pth"]
    end
    
    subgraph "ROS Integration"
        G["/camera/rgb/image_raw"] --> C
        H["/camera/depth/image_raw"] --> D
        C --> I["/gibson_ros/camera_goggle/rgb/image"]
        D --> J["/gibson_ros/camera_goggle/depth/image"]
    end
    
    subgraph "Processing Pipeline"
        C --> K["cv2.resize()"]
        K --> L["cv2.warpAffine()"]
        L --> M["transforms.ToTensor()"]
        M --> N["model(imgv, maskv)"]
        N --> O["recon.data.clamp()"]
    end
    
    subgraph "Neural Network"
        E --> P["BatchNorm2d"]
        E --> Q["DataParallel"]
        Q --> R["CUDA execution"]
    end
```

**Goggles Implementation Structure**: Shows the relationship between the main `Goggle` class, ROS topic handling, image processing pipeline, and neural network components.

Sources: [examples/ros/gibson-ros/goggle.py:36-108]()

## Filler and Unfiller Networks

The Goggles system uses paired neural networks to create bidirectional transformations between simulation and reality domains.

### Network Architecture

| Component | Purpose | Model File | Input |
|-----------|---------|------------|-------|
| Filler Network `f` | Transforms Gibson point cloud renders to photorealistic images | Built into Gibson renderer | Point cloud rendered images |
| Unfiller Network `u` | Transforms real images to Gibson-like appearance | `unfiller_{resolution}.pth` | Real camera RGB + Depth |

The unfiller network (`u`) is the deployed component that acts as "corrective lenses" for the agent when operating in the real world.

### CompletionNet Implementation

The unfiller network is implemented using the `CompletionNet` architecture:

```mermaid
graph LR
    A["RGB Input<br/>(3 channels)"] --> C["CompletionNet"]
    B["Depth + Mask<br/>(2 channels)"] --> C
    C --> D["BatchNorm2d<br/>nf=64"]
    D --> E["DataParallel<br/>CUDA"]
    E --> F["Reconstructed<br/>Gibson-like Image"]
```

**CompletionNet Architecture**: The neural network takes 5-channel input (RGB + depth + mask) and outputs Gibson-style rendered images.

Sources: [examples/ros/gibson-ros/goggle.py:56-65]()

## Implementation Details

### Goggle Class Structure

The `Goggle` class in [examples/ros/gibson-ros/goggle.py:36-108]() implements the real-time domain adaptation system:

| Method | Purpose | Key Operations |
|--------|---------|----------------|
| `__init__()` | Initialize ROS node and model | Load `CompletionNet`, setup CUDA tensors |
| `load_model()` | Load trained unfiller network | Load `unfiller_256.pth`, set to eval mode |
| `rgb_callback()` | Process RGB camera feed | Resize, rotate, apply goggle transformation |
| `depth_callback()` | Process depth camera feed | Store depth data for mask generation |

### Image Processing Pipeline

The real-time processing pipeline handles camera feed transformation:

1. **Image Preprocessing**: [examples/ros/gibson-ros/goggle.py:68-74]()
   - Resize to 320x240 resolution
   - Apply 180-degree rotation correction
   - Convert depth values to normalized float32

2. **Tensor Preparation**: [examples/ros/gibson-ros/goggle.py:82-89]()
   - Convert images to PyTorch tensors
   - Generate validity mask from RGB data
   - Combine depth and mask into 2-channel tensor

3. **Neural Network Inference**: [examples/ros/gibson-ros/goggle.py:90-93]()
   - Execute `model(imgv, maskv)` on CUDA
   - Clamp output values to [0,1] range
   - Convert back to uint8 image format

Sources: [examples/ros/gibson-ros/goggle.py:67-96]()

## ROS Integration

### Topic Configuration

The Goggles system integrates with ROS through standardized camera topics:

| Topic | Message Type | Direction | Purpose |
|-------|-------------|-----------|---------|
| `/camera/rgb/image_raw` | `sensor_msgs/Image` | Subscribe | Input RGB camera feed |
| `/camera/depth/image_raw` | `sensor_msgs/Image` | Subscribe | Input depth camera feed |
| `/gibson_ros/camera_goggle/rgb/image` | `sensor_msgs/Image` | Publish | Output Gibson-style RGB |
| `/gibson_ros/camera_goggle/depth/image` | `sensor_msgs/Image` | Publish | Output processed depth |

### Hardware Requirements

The system is designed for depth-capable cameras like Kinect, as referenced in [README.md:473](). For RGB-only cameras, an alternative implementation is available at [examples/demo/goggle_video.py]().

Sources: [examples/ros/gibson-ros/goggle.py:41-53](), [README.md:473-474]()

## Asset Management

### Model Files

Trained unfiller models are stored in the Gibson assets directory:

```mermaid
graph TB
    A["gibson/assets/"] --> B["unfiller_128.pth"]
    A --> C["unfiller_256.pth"]
    A --> D["unfiller_512.pth"]
    
    E["Resolution Selection"] --> F{"Image Resolution"}
    F -->|"128x128"| B
    F -->|"256x256"| C
    F -->|"512x512"| D
    
    G["Goggle Class"] --> C
    C --> H["CompletionNet Model"]
```

**Asset Structure**: Each unfiller model corresponds to a specific image resolution and must be paired with the corresponding filler network used during training.

### Model Loading

The model loading process in [examples/ros/gibson-ros/goggle.py:56-65]() follows this pattern:
- Instantiate `CompletionNet` with `BatchNorm2d` normalization
- Wrap in `DataParallel` for multi-GPU support
- Load state dictionary from asset file
- Extract module and set to evaluation mode

Sources: [README.md:473](), [examples/ros/gibson-ros/goggle.py:56-65]()

## Deployment Considerations

### Real-World Transfer

The Goggles system enables seamless transfer of Gibson-trained agents to real robots by:
- Maintaining consistent visual input format between simulation and reality
- Eliminating the need to retrain agents for real-world deployment
- Providing deterministic domain gap resolution

### Performance Characteristics

The system operates in real-time with the following characteristics:
- Input resolution: 320x240 pixels (resized from camera feed)
- Processing: CUDA-accelerated neural network inference
- Output: Gibson-compatible RGB and depth images for agent consumption

The unfiller network acts as a preprocessing step that transforms real camera feeds into the visual format expected by Gibson-trained agents, enabling direct deployment without model retraining.

Sources: [README.md:464-475](), [examples/ros/gibson-ros/goggle.py:67-96]()

---

# Page: Development and Examples

# Development and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/demo/play_husky_camera.py](examples/demo/play_husky_camera.py)

</details>



This document provides practical guidance for developers working with GibsonEnv, including example usage patterns, development workflows, and common development tasks. It focuses on how to effectively use the existing demonstration scripts and develop new applications on top of the GibsonEnv framework.

For information about specific training algorithms and reinforcement learning setup, see [Training and Learning](#5). For details about ROS integration and real robot deployment, see [ROS Integration](#6.1). For Docker-based deployment strategies, see [Docker Deployment](#8.2).

## Development Workflow Overview

GibsonEnv provides a structured development approach that progresses from simple demonstrations to production deployments. The workflow typically involves configuration-driven environment setup, interactive testing, and systematic evaluation.

```mermaid
flowchart TD
    A[config_file] --> B["HuskyNavigateEnv(config=config_file)"]
    B --> C["play(env, zoom=4)"]
    
    D[YAML_Configuration] --> E["BaseRobotEnv.__init__()"]
    E --> F["CameraRobotEnv.reset()"]
    F --> G["Environment.step()"]
    
    H["demo/play_husky_camera.py"] --> I["utils.play.play()"]
    I --> J["Interactive_Control"]
    
    K["examples/configs/play/"] --> L["Environment_Parameters"]
    L --> M["Robot_Configuration"]
    L --> N["Scene_Selection"]
    
    A --> D
    H --> A
    K --> A
    
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#bbf,stroke:#333,stroke-width:2px
    style E fill:#fbf,stroke:#333,stroke-width:2px
```

**Development Workflow: From Configuration to Interactive Environment**

The development process begins with YAML configuration files that define environment parameters, robot specifications, and scene selections. These configurations drive the instantiation of specific environment classes like `HuskyNavigateEnv`, which inherit from the base environment hierarchy. The `play()` function provides interactive control for testing and demonstration purposes.

Sources: [examples/demo/play_husky_camera.py:1-18]()

## Example Usage Patterns

### Basic Environment Instantiation

The most common development pattern involves creating environment instances through configuration files and command-line arguments. The standard approach uses argparse for flexible parameter handling:

```mermaid
graph LR
    A["argparse.ArgumentParser"] --> B["parser.add_argument()"]
    B --> C["args.parse_args()"]
    C --> D["HuskyNavigateEnv(config=args.config)"]
    
    E["config_file_path"] --> F["os.path.join()"]
    F --> G["os.path.dirname()"]
    G --> H["realpath(__file__)"]
    
    I["play_husky_camera.yaml"] --> J["Environment_Config"]
    J --> K["gpu_idx_parameter"]
    
    E --> D
    I --> D
    C --> L["play(env, zoom=4)"]
    
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style L fill:#bbf,stroke:#333,stroke-width:2px
```

**Environment Instantiation Pattern**

This diagram shows the typical pattern for creating GibsonEnv environments. Configuration files are located using path manipulation, command-line arguments provide runtime parameters, and the resulting environment is passed to utility functions like `play()` for interactive control.

Sources: [examples/demo/play_husky_camera.py:5-6](), [examples/demo/play_husky_camera.py:10-14](), [examples/demo/play_husky_camera.py:17-18]()

### Configuration-Driven Development

GibsonEnv emphasizes configuration-driven development where environment behavior is controlled through YAML files rather than hard-coded parameters. This approach enables rapid experimentation and deployment flexibility:

| Configuration Aspect | File Location | Key Parameters |
|----------------------|---------------|----------------|
| Robot Specification | `configs/play/` | Robot type, sensors, control modes |
| Scene Selection | `configs/play/` | Dataset, floor, starting position |
| Rendering Settings | `configs/play/` | Resolution, camera parameters, GPU assignment |
| Physics Parameters | `configs/play/` | Timestep, frame skip, physics engine settings |

### Interactive Development and Testing

The `play()` function provides a standardized interface for interactive environment testing. This utility accepts environment instances and provides keyboard-based control for navigation and testing:

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Script as "play_husky_camera.py"
    participant Env as "HuskyNavigateEnv"
    participant Play as "utils.play.play()"
    participant Render as "Rendering_System"
    
    Dev->>Script: "python play_husky_camera.py --config config.yaml"
    Script->>Env: "HuskyNavigateEnv(config=args.config, gpu_idx=args.gpu)"
    Env-->>Script: "Environment_Instance"
    Script->>Play: "play(env, zoom=4)"
    Play->>Env: "reset()"
    Env-->>Play: "initial_observation"
    loop Interactive_Control
        Play->>Env: "step(action)"
        Env->>Render: "render_request"
        Render-->>Env: "visual_data"
        Env-->>Play: "observation, reward, done, info"
        Play->>Dev: "display_output"
    end
```

**Interactive Development Sequence**

This sequence diagram illustrates the typical development workflow using the demonstration scripts. The developer invokes a script with configuration parameters, which creates an environment instance and passes it to the interactive play system. The play function then handles the observation-action loop with visual feedback.

Sources: [examples/demo/play_husky_camera.py:17](), [examples/demo/play_husky_camera.py:18]()

## Common Development Tasks

### Environment Customization

Developers typically start with existing demonstration scripts and modify them for specific use cases. The modular design allows for easy customization of robot types, sensor configurations, and task parameters:

```mermaid
graph TD
    A["BaseRobotEnv"] --> B["CameraRobotEnv"]
    B --> C["HuskyNavigateEnv"]
    B --> D["AntNavigateEnv"] 
    B --> E["HumanoidNavigateEnv"]
    
    F["config.yaml"] --> G["robot_config"]
    F --> H["scene_config"]
    F --> I["sensor_config"]
    
    G --> C
    H --> C
    I --> C
    
    J["Custom_Environment"] --> K["Inherit_from_CameraRobotEnv"]
    K --> L["Override_step()"]
    K --> M["Override_reset()"]
    K --> N["Custom_reward_function()"]
    
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style K fill:#bbf,stroke:#333,stroke-width:2px
```

**Environment Hierarchy and Customization Points**

The environment class hierarchy provides clear extension points for custom development. Developers can inherit from `CameraRobotEnv` or specific robot environments and override key methods to implement custom behaviors while maintaining compatibility with the configuration system.

### GPU Management and Performance

GibsonEnv provides GPU assignment capabilities for optimal performance across multiple development scenarios. The `gpu_idx` parameter allows developers to specify GPU resources:

| Development Scenario | GPU Assignment | Typical Usage |
|---------------------|----------------|---------------|
| Single GPU Development | `gpu_idx=0` | Default for most development tasks |
| Multi-GPU Systems | `gpu_idx=1,2,3...` | Parallel environment instances |
| CPU-Only Testing | GPU rendering disabled | Debugging and CI/CD environments |
| Production Deployment | Dynamic assignment | Container-based scaling |

### Debugging and Profiling

The demonstration scripts provide a foundation for debugging and performance analysis. Common debugging approaches include:

- **Visual Inspection**: Using the `play()` function with interactive control to verify environment behavior
- **Configuration Validation**: Testing different YAML configurations to isolate parameter effects
- **Performance Monitoring**: GPU utilization and rendering performance analysis
- **Integration Testing**: Verifying compatibility between robot models and scene configurations

Sources: [examples/demo/play_husky_camera.py:12-14](), [examples/demo/play_husky_camera.py:17]()

---

# Page: Demo Scripts and Examples

# Demo Scripts and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/demo/play_husky_camera.py](examples/demo/play_husky_camera.py)

</details>



## Purpose and Scope

This document covers the demonstration scripts and example code provided with GibsonEnv to help developers understand and utilize the simulation environment. These examples showcase basic environment usage, robot locomotion, training workflows, and integration patterns. For detailed information about environment configuration, see [Environment Configuration](#5.2). For training system documentation, see [PPO Training Systems](#5.1).

## Basic Environment Demonstration

The core demonstration scripts provide interactive ways to explore GibsonEnv's capabilities using different robot platforms and sensor modalities.

### Interactive Play Scripts

The `play_husky_camera.py` script demonstrates the fundamental pattern for creating and interacting with robot environments:

```mermaid
flowchart TD
    A[config_file] --> B["HuskyNavigateEnv"]
    B --> C["play()"]
    D[command_line_args] --> B
    E["gibson.utils.play"] --> C
    F["play_husky_camera.yaml"] --> A
    
    B --> G["RGB camera data"]
    B --> H["navigation actions"] 
    C --> I["interactive control"]
```

**Demo Script Architecture**

The [examples/demo/play_husky_camera.py:1-19]() script follows this pattern:
- Imports the specific robot environment class (`HuskyNavigateEnv`)
- Loads configuration from YAML files in the configs directory
- Accepts command-line arguments for GPU selection and config overrides  
- Creates the environment instance with the specified configuration
- Launches the interactive play interface with zoom settings

Sources: [examples/demo/play_husky_camera.py:1-19]()

### Robot Environment Examples

```mermaid
graph LR
    subgraph "Demo Scripts"
        A["play_husky_camera.py"]
        B["play_ant_navigate.py"] 
        C["play_humanoid_navigate.py"]
        D["play_turtlebot_camera.py"]
    end
    
    subgraph "Environment Classes"
        E["HuskyNavigateEnv"]
        F["AntNavigateEnv"]
        G["HumanoidNavigateEnv"] 
        H["TurtlebotNavigateEnv"]
    end
    
    subgraph "Config Files"
        I["play_husky_camera.yaml"]
        J["play_ant_navigate.yaml"]
        K["play_humanoid_navigate.yaml"]
        L["play_turtlebot_camera.yaml"]
    end
    
    A --> E
    B --> F
    C --> G
    D --> H
    
    E --> I
    F --> J
    G --> K
    H --> L
```

**Robot-Specific Demonstrations**

Each robot type has dedicated demo scripts that showcase platform-specific capabilities:

| Robot Type | Demo Script | Environment Class | Key Features |
|------------|-------------|-------------------|--------------|
| Husky | `play_husky_camera.py` | `HuskyNavigateEnv` | Wheeled navigation, camera sensors |
| Ant | `play_ant_navigate.py` | `AntNavigateEnv` | Quadruped locomotion, joint control |
| Humanoid | `play_humanoid_navigate.py` | `HumanoidNavigateEnv` | Bipedal walking, balance control |
| Turtlebot | `play_turtlebot_camera.py` | `TurtlebotNavigateEnv` | ROS compatibility, SLAM integration |

Sources: [examples/demo/play_husky_camera.py:1-19]()

## Training Examples

Training demonstration scripts show how to use GibsonEnv with reinforcement learning algorithms and distributed training setups.

### PPO Training Workflows

```mermaid
flowchart TB
    subgraph "Training Scripts"
        A["train_husky_ppo.py"]
        B["train_ant_ppo.py"] 
        C["train_humanoid_ppo.py"]
    end
    
    subgraph "Algorithm Classes"
        D["PPO1"]
        E["PPO2"]
        F["MlpPolicy"]
        G["CnnPolicy"]
    end
    
    subgraph "Environment Setup"
        H["HuskyNavigateEnv"]
        I["AntNavigateEnv"]
        J["HumanoidNavigateEnv"]
    end
    
    subgraph "Output"
        K["model checkpoints"]
        L["training logs"]
        M["tensorboard data"]
    end
    
    A --> D
    A --> F
    A --> H
    B --> E  
    B --> G
    B --> I
    C --> D
    C --> F
    C --> J
    
    D --> K
    E --> K
    D --> L
    E --> L
    D --> M
    E --> M
```

**Training Script Components**

Training examples demonstrate:
- Environment initialization with training-specific configurations
- Policy network selection (`MlpPolicy` vs `CnnPolicy`) based on observation space
- Algorithm configuration (`PPO1` vs `PPO2`) with hyperparameter tuning
- Model checkpoint saving and loading for training resumption
- Integration with TensorBoard for training monitoring

Sources: Based on training system architecture from diagrams

### Distributed Training Examples

Multi-process training examples show how to scale training across multiple environments and GPUs:

| Training Type | Script Pattern | MPI Support | GPU Allocation |
|---------------|----------------|-------------|----------------|
| Single Agent | `train_*.py` | No | Single GPU |
| Multi-Agent | `train_multi_*.py` | Yes | Multi-GPU |
| Distributed | `train_distributed_*.py` | Yes | Multi-Node |

Sources: Based on training system architecture from diagrams

## Integration Examples

### ROS Integration Demonstrations

```mermaid
graph TD
    subgraph "ROS Demo Scripts"
        A["gibson_ros_demo.py"]
        B["real_robot_nav.py"]
        C["ros_bridge_example.py"]
    end
    
    subgraph "ROS Components"
        D["/gibson_ros/rgb/image"]
        E["/gibson_ros/depth/image"] 
        F["/gibson_ros/cmd_vel"]
        G["navigation_stack"]
    end
    
    subgraph "Gibson Integration"
        H["CameraRobotEnv"]
        I["gibson-ros package"]
        J["ROS node topology"]
    end
    
    A --> I
    B --> G
    C --> J
    
    I --> D
    I --> E
    I --> F
    H --> I
    G --> F
```

**ROS Example Features**

ROS integration examples demonstrate:
- Publishing sensor data to ROS topics (`/gibson_ros/rgb/image`, `/gibson_ros/depth/image`)
- Subscribing to velocity commands (`/gibson_ros/cmd_vel`)
- Integration with ROS navigation stack for autonomous navigation
- Real robot deployment using sim-to-real transfer

Sources: Based on ROS integration architecture from diagrams

### Web UI and Visualization Examples

Web interface examples show remote monitoring and control capabilities:

```mermaid
flowchart LR
    A["web_ui_demo.py"] --> B["SimpleUI"]
    B --> C["web interface"]
    C --> D["remote visualization"]
    
    E["sensor data"] --> B
    F["environment state"] --> B
    B --> G["control commands"]
    B --> H["parameter updates"]
```

**Web UI Demonstration Components**

- Real-time sensor data streaming to web browsers
- Interactive environment parameter adjustment
- Remote robot control through web interface
- Multi-environment monitoring dashboard

Sources: Based on UI system architecture from diagrams

## Configuration Examples

### Environment Configuration Patterns

Configuration examples demonstrate YAML parameter patterns for different use cases:

| Configuration Type | File Pattern | Key Parameters |
|-------------------|--------------|----------------|
| Basic Navigation | `*_navigate.yaml` | `resolution`, `fov`, `gpu_idx` |
| Camera Sensors | `*_camera.yaml` | `rgb`, `depth`, `normal`, `semantics` |
| Training Setup | `*_train.yaml` | `timestep`, `frame_skip`, `is_discrete` |
| ROS Integration | `*_ros.yaml` | `ros_timestep`, `publish_rate` |

### Goggles Domain Adaptation Examples

```mermaid
graph TB
    subgraph "Goggles Demo Scripts"
        A["goggles_demo.py"]
        B["sim_to_real_example.py"]
        C["filler_network_demo.py"]
    end
    
    subgraph "Domain Adaptation"
        D["Filler Network"]
        E["Unfiller Network"] 
        F["Real-to-Sim Transfer"]
    end
    
    subgraph "Output"
        G["adapted observations"]
        H["real robot deployment"]
        I["domain gap reduction"]
    end
    
    A --> D
    B --> F
    C --> D
    C --> E
    
    D --> G
    F --> H
    D --> I
    E --> I
```

**Goggles Example Workflows**

Domain adaptation examples show:
- Loading pre-trained filler/unfiller networks
- Processing simulation observations for real-world deployment
- Evaluating domain gap reduction metrics
- Integration with real robot control systems

Sources: Based on Goggles system architecture from diagrams

## Running Examples

### Basic Usage Pattern

Most demo scripts follow this command-line interface pattern:

```bash
python examples/demo/play_husky_camera.py --config configs/play/play_husky_camera.yaml --gpu 0
```

### Common Parameters

| Parameter | Purpose | Default | Valid Values |
|-----------|---------|---------|--------------|
| `--config` | YAML configuration file path | Script-specific | Any `.yaml` file |
| `--gpu` | GPU device index | 0 | 0, 1, 2, ... |
| `--resolution` | Rendering resolution | 256 | 128, 256, 512 |
| `--timestep` | Physics timestep | 1/240 | Float values |

Sources: [examples/demo/play_husky_camera.py:10-14]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [examples/demo/play_husky_parallel.py](examples/demo/play_husky_parallel.py)
- [gibson/.gitignore](gibson/.gitignore)
- [gibson/core/channels/.gitignore](gibson/core/channels/.gitignore)
- [gibson/data/.gitignore](gibson/data/.gitignore)

</details>



This document covers containerized deployment of GibsonEnv using Docker, including GPU support, rendering pipeline integration, and production deployment considerations. For general installation procedures, see [Installation and Setup](#2). For ROS-based deployment, see [ROS Integration](#6.1).

## Container Architecture Overview

GibsonEnv's Docker deployment provides a complete containerized environment for running embodied AI simulations with GPU acceleration and 3D rendering capabilities. The container includes the full Gibson framework, CUDA runtime, and all necessary dependencies.

### Docker Build Process

```mermaid
flowchart TD
    BaseImage["nvidia/cudagl:9.0-runtime-ubuntu16.04"] --> CudaSamples["CUDA Samples Installation"]
    CudaSamples --> Miniconda["Miniconda Python 3.5 Setup"]
    Miniconda --> MLLibs["ML Libraries Installation<br/>PyTorch, TensorFlow"]
    MLLibs --> SystemDeps["System Dependencies<br/>OpenGL, ZeroMQ, Build Tools"]
    SystemDeps --> GibsonBuild["gibson build.sh build_local"]
    GibsonBuild --> PipInstall["pip install -e ."]
    PipInstall --> EnvVars["Environment Configuration<br/>QT_X11_NO_MITSHM=1"]
    
    subgraph "Key Dependencies"
        OpenGL["libglew-dev, libglm-dev<br/>libassimp-dev, freeglut3-dev"]
        ZeroMQ["libzmq3-dev"]
        Display["X11 Display Support<br/>wmctrl, xdotool"]
    end
    
    SystemDeps --> OpenGL
    SystemDeps --> ZeroMQ
    SystemDeps --> Display
```

**Sources:** [Dockerfile:1-76]()

### Runtime Container Architecture

```mermaid
graph TB
    subgraph "Host System"
        HostGPU["NVIDIA GPU"]
        X11Server["X11 Display Server"]
        DataVolumes["Dataset Volumes"]
    end
    
    subgraph "Gibson Container"
        GibsonApp["Gibson Application<br/>HuskyNavigateEnv, AntNavigateEnv"]
        CudaRuntime["CUDA Runtime<br/>GPU Acceleration"]
        RenderPipeline["3D Rendering Pipeline<br/>PCRenderer, depth_render"]
        ZeroMQComm["ZeroMQ Communication<br/>Inter-Process Messaging"]
    end
    
    subgraph "Container Mounts"
        X11Mount["/tmp/.X11-unix"]
        DataMount["/root/mount/gibson"]
    end
    
    HostGPU --> CudaRuntime
    X11Server --> X11Mount
    X11Mount --> RenderPipeline
    DataVolumes --> DataMount
    DataMount --> GibsonApp
    
    GibsonApp --> RenderPipeline
    RenderPipeline --> CudaRuntime
    RenderPipeline --> ZeroMQComm
```

**Sources:** [Dockerfile:4](), [Dockerfile:68-69](), [Dockerfile:74]()

## Building the Docker Image

The Gibson Docker image is built using a multi-stage process that installs all required dependencies and compiles the native rendering components.

### Build Command

```bash
docker build -t gibson .
```

### Build Process Components

| Component | Purpose | Dependencies |
|-----------|---------|--------------|
| Base Image | NVIDIA CUDA with OpenGL support | `nvidia/cudagl:9.0-runtime-ubuntu16.04` |
| Python Environment | Miniconda with Python 3.5 | `conda`, `pip` |
| ML Libraries | PyTorch and TensorFlow | CUDA 9.0 compatibility |
| System Libraries | Graphics and communication | OpenGL, ZeroMQ, Assimp |
| Gibson Build | Native compilation | `build.sh build_local` |

**Sources:** [Dockerfile:6](), [Dockerfile:20-29](), [Dockerfile:31-33](), [Dockerfile:44-62](), [Dockerfile:71-72]()

## Running Gibson Containers

### Basic Container Execution

```bash
docker run --runtime=nvidia -ti --rm -e DISPLAY -v /tmp/.X11-unix:/tmp/.X11-unix gibson
```

### GPU and Display Configuration

The container requires specific runtime configuration for GPU access and display forwarding:

```mermaid
graph LR
    DockerRun["docker run"] --> RuntimeFlag["--runtime=nvidia"]
    RuntimeFlag --> DisplayEnv["-e DISPLAY"]
    DisplayEnv --> X11Mount["-v /tmp/.X11-unix:/tmp/.X11-unix"]
    X11Mount --> ContainerExec["Gibson Container Execution"]
    
    subgraph "Container Environment"
        QTConfig["QT_X11_NO_MITSHM=1"]
        CudaAccess["CUDA GPU Access"]
        X11Access["X11 Display Access"]
    end
    
    ContainerExec --> QTConfig
    ContainerExec --> CudaAccess
    ContainerExec --> X11Access
```

**Sources:** [Dockerfile:4](), [Dockerfile:74]()

### Multi-Container Deployment

Gibson supports running multiple container instances with shared GPU resources:

```mermaid
sequenceDiagram
    participant Host as "Host System"
    participant Container1 as "Gibson Container 1"
    participant Container2 as "Gibson Container 2"
    participant GPU as "Shared GPU"
    
    Host->>Container1: docker run --gpu-idx=0
    Host->>Container2: docker run --gpu-idx=0
    Container1->>GPU: HuskyNavigateEnv rendering
    Container2->>GPU: Parallel environment rendering
    GPU-->>Container1: Rendered frames
    GPU-->>Container2: Rendered frames
```

**Sources:** [examples/demo/play_husky_parallel.py:23]()

## GPU and Rendering Support

### CUDA Integration

The container provides full CUDA support for accelerated rendering and computation:

- **Base Runtime**: `nvidia/cudagl:9.0-runtime-ubuntu16.04`
- **CUDA Samples**: Pre-compiled for testing GPU functionality
- **GPU Memory Management**: Shared access across multiple environments

### Rendering Pipeline Configuration

```mermaid
graph TD
    GibsonEnv["Gibson Environment<br/>HuskyNavigateEnv"] --> PCRenderer["PCRenderer<br/>Python Interface"]
    PCRenderer --> ZeroMQSocket["ZeroMQ Socket<br/>Port Communication"]
    ZeroMQSocket --> DepthRender["depth_render<br/>C++ Executable"]
    DepthRender --> CudaKernels["CUDA Kernels<br/>Point Cloud Processing"]
    CudaKernels --> FrameBuffer["OpenGL Frame Buffer<br/>Multi-modal Rendering"]
    
    subgraph "Container Mounts"
        X11Display["/tmp/.X11-unix<br/>Display Server Access"]
        LibGL["OpenGL Libraries<br/>Hardware Acceleration"]
    end
    
    FrameBuffer --> X11Display
    CudaKernels --> LibGL
```

**Sources:** [Dockerfile:44-53](), [Dockerfile:66]()

## Production Deployment Considerations

### Container Optimization

| Aspect | Configuration | Purpose |
|--------|---------------|---------|
| Image Size | `.dockerignore` excludes dataset | Reduced build time and image size |
| GPU Access | `--runtime=nvidia` required | Hardware acceleration |
| Display | X11 forwarding for GUI | Visualization support |
| Memory | Shared GPU memory across containers | Multi-environment deployment |

### Dataset Management

The container excludes large dataset files from the build context:

```
gibson/assets/dataset
```

This requires mounting dataset volumes at runtime for production deployments.

**Sources:** [.dockerignore:1]()

### Environment Variables

Critical environment configuration for containerized deployment:

- `QT_X11_NO_MITSHM=1`: Prevents Qt shared memory issues in containers
- `DISPLAY`: X11 display forwarding
- `PATH`: Miniconda Python environment activation

**Sources:** [Dockerfile:74](), [Dockerfile:29]()

### Container Networking

For distributed deployments, containers communicate through:

- **ZeroMQ Sockets**: Inter-process communication for rendering
- **TCP Ports**: Configurable port ranges for multi-container setups
- **Shared Volumes**: Dataset and configuration file access

**Sources:** [Dockerfile:66](), [examples/demo/play_husky_parallel.py:23]()
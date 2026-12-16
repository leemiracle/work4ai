<!-- source: DeepWiki mcp.deepwiki.com · repo StanfordVL/GibsonEnv · page 1 Overview · fetched 2026-11-13 -->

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


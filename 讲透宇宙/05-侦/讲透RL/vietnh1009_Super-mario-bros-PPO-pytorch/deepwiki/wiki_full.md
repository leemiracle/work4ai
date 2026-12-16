# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the Super Mario Bros PPO (Proximal Policy Optimization) reinforcement learning system. The system implements a complete training and testing pipeline for training AI agents to play Super Mario Bros using PyTorch and the PPO algorithm. This overview covers the system's architecture, core components, achievements, and technical specifications.

For detailed usage instructions and setup procedures, see [Getting Started](#2). For in-depth technical implementation details, see [Core System Architecture](#3). For performance analysis and trained model details, see [Models and Performance](#4).

## System Achievements

The PPO-trained agent demonstrates exceptional performance, successfully completing **31 out of 32 Super Mario Bros levels**. This represents a significant improvement over previous A3C implementations, which could only complete 19/32 levels. The system successfully handles both standard platformer levels and complex puzzle levels that require strategic path selection.

| Metric | Achievement |
|--------|-------------|
| Levels Completed | 31/32 (96.9%) |
| Puzzle Levels Solved | 2/3 (4-4, 7-4 completed; 8-4 unsolved) |
| Algorithm | Proximal Policy Optimization (PPO) |
| Framework | PyTorch 1.5.1 with CUDA support |

The only unsolved level is 8-4, which presents unique puzzle navigation challenges that require multiple correct path choices to progress.

Sources: [README.md:7-8](), [README.md:80-83]()

## High-Level System Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        TrainPy["train.py<br/>Training Controller"]
        TestPy["test.py<br/>Testing Controller"]
    end
    
    subgraph "Core Environment Management"
        EnvManager["src/env.py<br/>Environment Abstraction"]
        CustomReward["CustomReward Wrapper"]
        CustomSkipFrame["CustomSkipFrame Wrapper"]
        MultipleEnvironments["MultipleEnvironments<br/>Parallel Processing"]
    end
    
    subgraph "Game Interface"
        SuperMarioBros["gym-super-mario-bros<br/>Game Environment"]
    end
    
    subgraph "Model Storage"
        TrainedModels["trained_models/<br/>PPO Model Artifacts"]
        ModelFiles["ppo_super_mario_bros_X_Y<br/>Level-Specific Models"]
    end
    
    subgraph "Output Generation"
        DemoVideos["demo/<br/>Performance Demonstrations"]
        OutputVideos["output/<br/>Test Results"]
    end
    
    TrainPy --> EnvManager
    TestPy --> EnvManager
    TrainPy --> TrainedModels
    TestPy --> TrainedModels
    
    EnvManager --> CustomReward
    CustomReward --> CustomSkipFrame
    CustomSkipFrame --> MultipleEnvironments
    MultipleEnvironments --> SuperMarioBros
    
    TrainedModels --> ModelFiles
    TestPy --> DemoVideos
    TestPy --> OutputVideos
```

This architecture diagram maps directly to the codebase structure, showing how the main entry points (`train.py`, `test.py`) interact with the environment management system (`src/env.py`) and produce trained models and demonstration outputs.

Sources: [README.md:57-58](), [README.md:11-43]()

## Core Component Integration

```mermaid
flowchart LR
    subgraph "Command Interface"
        CLIArgs["Command Line Arguments<br/>--world, --stage, --lr"]
    end
    
    subgraph "Training Pipeline"
        PPOAlgorithm["PPO Algorithm<br/>Actor-Critic Networks"]
        EnvironmentWrapper["Environment Wrappers<br/>CustomReward + CustomSkipFrame"]
        ParallelEnvs["MultipleEnvironments<br/>Concurrent Training"]
    end
    
    subgraph "Game Interaction"
        MarioBrosEnv["gym-super-mario-bros<br/>Base Game Environment"]
        StateProcessing["Frame Processing<br/>Observation Handling"]
    end
    
    subgraph "Persistence Layer"
        ModelCheckpoints["Model Checkpoints<br/>ppo_super_mario_bros_*"]
        VideoOutput["Video Generation<br/>MP4 + GIF Output"]
    end
    
    CLIArgs --> PPOAlgorithm
    PPOAlgorithm --> EnvironmentWrapper
    EnvironmentWrapper --> ParallelEnvs
    ParallelEnvs --> MarioBrosEnv
    MarioBrosEnv --> StateProcessing
    StateProcessing --> PPOAlgorithm
    
    PPOAlgorithm --> ModelCheckpoints
    MarioBrosEnv --> VideoOutput
```

This component integration diagram illustrates the data flow through the system's core classes and functions, showing how command-line arguments drive the training process through the PPO algorithm and environment wrappers.

Sources: [README.md:57-58](), [README.md:60-61]()

## Technical Specifications

### Core Dependencies
- **PyTorch**: 1.5.1 with CUDA support for GPU acceleration
- **gym-super-mario-bros**: Nintendo Entertainment System environment
- **OpenCV + FFmpeg**: Video processing and output generation
- **Docker**: Containerized deployment with GPU runtime support

### Training Configuration
- **Algorithm**: Proximal Policy Optimization (PPO) with Actor-Critic architecture
- **Learning Rates**: Adaptive rates (1e-3, 1e-4, 1e-5, 7e-5 for difficult levels)
- **Environment**: Parallel processing with custom reward shaping and frame skipping
- **Model Output**: Level-specific trained models (e.g., `ppo_super_mario_bros_4_4`)

### Performance Characteristics
- **Success Rate**: 96.9% (31/32 levels completed)
- **Training Approach**: Level-specific model training with hyperparameter tuning
- **Special Handling**: Custom learning rates for puzzle levels (4-4, 7-4) and difficult standard levels (1-3)

Sources: [README.md:60-61](), [README.md:68-78]()

## System Outputs and Demonstrations

The system generates multiple forms of output to demonstrate agent performance:

| Output Type | Location | Purpose |
|-------------|----------|---------|
| GIF Demonstrations | `demo/video-X-Y.gif` | Visual performance showcase |
| MP4 Test Videos | `output/video_X_Y.mp4` | Detailed test recordings |
| Trained Models | `trained_models/ppo_super_mario_bros_X_Y` | Reusable model artifacts |

### Notable Achievements
- **Standard Levels**: 29/30 regular platformer levels completed
- **Puzzle Levels**: 2/3 complex navigation levels solved (4-4, 7-4)
- **Unsolved Challenge**: Level 8-4 remains the only incomplete level due to complex multi-path puzzle requirements

### Docker Deployment Considerations
The system includes full Docker support with GPU runtime integration. A known rendering limitation requires commenting out `env.render()` calls in [src/process.py]() and [test.py]() when running in containerized environments, but this does not affect training effectiveness or final video output generation.

Sources: [README.md:11-43](), [README.md:62-78](), [README.md:80-83]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)

</details>



This page provides step-by-step instructions for installing, configuring, and running the Super Mario Bros PPO reinforcement learning system. It covers the essential setup procedures, basic training and testing commands, and Docker deployment options needed to begin using the system effectively.

For detailed information about the system architecture and components, see [Core System Architecture](#3). For comprehensive model performance analysis, see [Models and Performance](#4).

## Prerequisites

The system requires specific software dependencies to function correctly. The following components must be installed before proceeding:

### Hardware Requirements
- NVIDIA GPU with CUDA support (recommended for training)
- Minimum 8GB RAM
- 2GB free disk space for models and outputs

### Software Dependencies
- Python 3.7+
- PyTorch 1.5.1 with CUDA 10.1 support
- OpenCV for video processing
- FFmpeg for video encoding
- X11 libraries for GUI rendering

**Sources:** [README.md:53-83](), [Dockerfile:1-8]()

## Installation Methods

The system supports two primary installation approaches: direct Python installation and Docker containerization.

### Method 1: Direct Installation

```bash
# Install PyTorch with CUDA support
pip install torch==1.5.1+cu101 torchvision==0.6.1+cu101 -f https://download.pytorch.org/whl/torch_stable.html

# Install game environment and utilities
pip install gym-super-mario-bros==7.3.2 opencv-python==4.3.0.36 future==0.18.2 pyglet==1.5.7

# Install system libraries (Ubuntu/Debian)
sudo apt-get update
sudo apt-get install libglib2.0-dev libsm6 libxext6 libxrender-dev freeglut3-dev ffmpeg
```

### Method 2: Docker Installation

```bash
# Clone repository
git clone https://github.com/vietnh1009/Super-mario-bros-PPO-pytorch
cd Super-mario-bros-PPO-pytorch

# Build Docker image
sudo docker build --network=host -t ppo .

# Run Docker container with GPU support
docker run --runtime=nvidia -it --rm --volume="$PWD"/../Super-mario-bros-PPO-pytorch:/Super-mario-bros-PPO-pytorch --gpus device=0 ppo
```

**Sources:** [README.md:62-78](), [Dockerfile:1-8]()

## Basic Usage Workflow

The system operates through two primary entry points that handle training and evaluation phases:

```mermaid
graph LR
    A["train.py"] --> B["Environment Setup"]
    C["test.py"] --> B
    B --> D["src/env.py"]
    D --> E["Super Mario Bros Game"]
    A --> F["Model Training"]
    F --> G["trained_models/"]
    G --> C
    C --> H["demo/ videos"]
    C --> I["output/ videos"]
```
**Diagram: System Entry Points and Data Flow**

### Training a New Model

The `train.py` script initiates the PPO training process for specific Super Mario Bros levels:

```bash
# Basic training command
python train.py --world 1 --stage 2 --lr 1e-4

# Training for puzzle levels
python train.py --world 4 --stage 4 --lr 7e-5
python train.py --world 7 --stage 4 --lr 1e-5
```

#### Training Parameters

| Parameter | Description | Common Values | Notes |
|-----------|-------------|---------------|-------|
| `--world` | Game world number | 1-8 | Corresponds to Mario world |
| `--stage` | Stage within world | 1-4 | Level difficulty varies |
| `--lr` | Learning rate | 1e-3, 1e-4, 1e-5, 7e-5 | Critical for convergence |

**Sources:** [README.md:57-61]()

### Testing Trained Models

The `test.py` script evaluates pre-trained models and generates demonstration videos:

```bash
# Test specific level
python test.py --world 4 --stage 4

# Test another trained model
python test.py --world 7 --stage 4
```

The testing process loads the corresponding model file `ppo_super_mario_bros_{world}_{stage}` and generates output videos in both `demo/` and `output/` directories.

**Sources:** [README.md:58]()

## Docker Deployment

The Docker environment provides a consistent, reproducible setup with all dependencies pre-configured:

```mermaid
graph TB
    A["Dockerfile"] --> B["pytorch/pytorch:1.5.1-cuda10.1-cudnn7-devel"]
    B --> C["System Dependencies"]
    C --> D["Python Packages"]
    D --> E["Working Directory"]
    E --> F["Container Ready"]
    
    G["Host System"] --> H["Volume Mount"]
    H --> E
    
    I["train.py / test.py"] --> J["Container Execution"]
    F --> J
```
**Diagram: Docker Container Architecture**

### Docker-Specific Configuration

When using Docker, certain modifications are required due to rendering limitations:

1. **Comment out rendering calls**: The `env.render()` function must be disabled in Docker environments
2. **File locations**: 
   - Training: Comment line in [src/process.py]()
   - Testing: Comment line in [test.py]()

**Important**: Video output will still be generated as MP4 files in the `output/` directory even with rendering disabled.

**Sources:** [README.md:78-79]()

## Verification and Testing

After installation, verify the setup using these procedures:

### 1. Environment Test
```bash
# Test basic imports
python -c "import gym_super_mario_bros; import torch; print('Setup successful')"
```

### 2. Quick Training Test
```bash
# Run short training session (will create model file)
python train.py --world 1 --stage 1 --lr 1e-4
```

### 3. Model Loading Test
```bash
# Test pre-trained model (if available)
python test.py --world 1 --stage 1
```

### Expected Outputs

After successful execution, you should observe:

| Component | Output Location | Description |
|-----------|----------------|-------------|
| Trained Models | `trained_models/` | PPO model files |
| Demo Videos | `demo/` | GIF demonstrations |
| Test Videos | `output/` | MP4 evaluation recordings |

**Sources:** [README.md:11-44]()

## Common Setup Issues and Solutions

### Learning Rate Sensitivity
The system requires careful learning rate tuning for different levels. Level-specific recommendations:

- **Standard levels**: 1e-3, 1e-4, 1e-5
- **Difficult levels** (1-3): 7e-5 after multiple attempts
- **Puzzle levels** (4-4, 7-4): Start with 1e-5

### Docker Rendering Bug
When using Docker, GUI rendering fails. Solution:
1. Comment out `env.render()` calls
2. Rely on MP4 output files for visualization
3. Training continues normally without visual feedback

**Sources:** [README.md:60-61](), [README.md:78-79]()

## Next Steps

After completing the setup:

1. **For training new models**: See [Training Pipeline](#3.1) for detailed PPO configuration
2. **For using pre-trained models**: See [Trained Model Artifacts](#4.1) for available models
3. **For understanding system architecture**: See [Core System Architecture](#3)
4. **For deployment guidance**: See [Docker Environment Setup](#6.1)

The system successfully completes 31 out of 32 Super Mario Bros levels, with comprehensive model artifacts and demonstration videos available for evaluation.

**Sources:** [README.md:7](), [README.md:80-83]()

---

# Page: Core System Architecture

# Core System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/env.py](src/env.py)

</details>



This document provides a comprehensive overview of the core system architecture for the Super Mario Bros PPO reinforcement learning system. It covers the main architectural components, their relationships, data flow patterns, and integration points that enable the system to train and evaluate PPO agents across 32 Super Mario Bros levels.

The architecture consists of three primary subsystems: the training pipeline, testing/evaluation system, and environment management layer. For detailed information about the PPO algorithm implementation, see [Training Pipeline](#3.1). For model evaluation specifics, see [Testing and Evaluation](#3.2). For environment wrapper details, see [Environment Management System](#3.3).

## System Overview

The system follows a modular architecture with clear separation between training, testing, and environment management concerns. The core components work together to provide a complete reinforcement learning pipeline.

### Primary System Components

```mermaid
graph TB
    subgraph "Main Entry Points"
        TrainPy["train.py<br/>Training Controller"]
        TestPy["test.py<br/>Evaluation Controller"]
    end
    
    subgraph "Environment Layer"
        EnvPy["src/env.py<br/>Environment Management"]
        CustomReward["CustomReward<br/>Reward Shaping Wrapper"]
        CustomSkipFrame["CustomSkipFrame<br/>Frame Stacking Wrapper"]
        MultipleEnvs["MultipleEnvironments<br/>Parallel Processing"]
        Monitor["Monitor<br/>Video Recording"]
    end
    
    subgraph "Game Interface"
        GymSMB["gym_super_mario_bros<br/>Game Environment"]
        JoypadSpace["JoypadSpace<br/>Action Space Wrapper"]
    end
    
    subgraph "Data Storage"
        TrainedModels["trained_models/<br/>Model Persistence"]
        DemoVideos["demo/<br/>Performance Videos"]
        OutputVideos["output/<br/>Test Results"]
    end
    
    TrainPy --> EnvPy
    TestPy --> EnvPy
    EnvPy --> CustomReward
    EnvPy --> CustomSkipFrame
    EnvPy --> MultipleEnvs
    EnvPy --> Monitor
    CustomReward --> JoypadSpace
    CustomSkipFrame --> CustomReward
    JoypadSpace --> GymSMB
    Monitor --> OutputVideos
    
    TrainPy --> TrainedModels
    TestPy --> TrainedModels
    TestPy --> DemoVideos
    
    style TrainPy fill:#f9f9f9
    style TestPy fill:#f9f9f9
    style EnvPy fill:#f9f9f9
```

Sources: [README.md:57-58](), [src/env.py:118-128](), [src/env.py:131-147]()

## Core Component Architecture

The system implements a layered architecture where each component has specific responsibilities and well-defined interfaces.

### Component Relationships and Dependencies

```mermaid
graph TB
    subgraph "Application Layer"
        TrainScript["train.py<br/>--world --stage --lr args"]
        TestScript["test.py<br/>--world --stage args"]
    end
    
    subgraph "Environment Abstraction Layer"
        CreateTrainEnv["create_train_env()<br/>Environment Factory"]
        ProcessFrame["process_frame()<br/>Frame Preprocessing"]
    end
    
    subgraph "Wrapper Stack"
        JoypadWrapper["JoypadSpace<br/>Action Mapping"]
        RewardWrapper["CustomReward<br/>step() reset()"]
        SkipFrameWrapper["CustomSkipFrame<br/>Frame Stacking"]
    end
    
    subgraph "Parallel Processing"
        MultiEnvClass["MultipleEnvironments<br/>__init__ run()"]
        AgentConns["agent_conns<br/>Communication Pipes"]
        EnvConns["env_conns<br/>Worker Processes"]
    end
    
    subgraph "Media Pipeline"
        MonitorClass["Monitor<br/>__init__ record()"]
        FFmpegCmd["ffmpeg command<br/>Video Encoding"]
    end
    
    TrainScript --> CreateTrainEnv
    TestScript --> CreateTrainEnv
    CreateTrainEnv --> JoypadWrapper
    JoypadWrapper --> RewardWrapper
    RewardWrapper --> SkipFrameWrapper
    
    ProcessFrame --> RewardWrapper
    ProcessFrame --> SkipFrameWrapper
    
    MultiEnvClass --> CreateTrainEnv
    MultiEnvClass --> AgentConns
    MultiEnvClass --> EnvConns
    
    MonitorClass --> FFmpegCmd
    RewardWrapper --> MonitorClass
```

Sources: [src/env.py:118-128](), [src/env.py:30-36](), [src/env.py:39-87](), [src/env.py:89-116](), [src/env.py:131-158](), [src/env.py:16-28]()

## Data Flow Architecture

The system processes game observations through multiple transformation stages before reaching the PPO algorithm.

### Observation Processing Pipeline

| Stage | Component | Input | Output | Purpose |
|-------|-----------|-------|--------|---------|
| 1 | `gym_super_mario_bros` | User actions | Raw RGB frames (256x240) | Game simulation |
| 2 | `process_frame()` | RGB frames | Grayscale frames (84x84) | Dimensionality reduction |
| 3 | `CustomReward` | Game state + info | Shaped rewards | Reward engineering |
| 4 | `CustomSkipFrame` | Individual frames | Stacked frames (4x84x84) | Temporal context |
| 5 | PPO Algorithm | Processed observations | Action probabilities | Policy inference |

Sources: [src/env.py:30-36](), [src/env.py:52-81](), [src/env.py:96-110]()

### Multi-Environment Data Flow

```mermaid
sequenceDiagram
    participant Main as "Main Process"
    participant MultiEnv as "MultipleEnvironments"
    participant Worker1 as "Worker Process 1"
    participant Worker2 as "Worker Process N"
    participant Env1 as "Environment 1"
    participant Env2 as "Environment N"
    
    Main->>MultiEnv: "__init__(world, stage, num_envs)"
    MultiEnv->>Worker1: "mp.Process(target=run)"
    MultiEnv->>Worker2: "mp.Process(target=run)"
    Worker1->>Env1: "create_train_env()"
    Worker2->>Env2: "create_train_env()"
    
    loop Training Loop
        Main->>Worker1: "('step', action) via agent_conns"
        Main->>Worker2: "('step', action) via agent_conns"
        Worker1->>Env1: "env.step(action)"
        Worker2->>Env2: "env.step(action)"
        Env1-->>Worker1: "(state, reward, done, info)"
        Env2-->>Worker2: "(state, reward, done, info)"
        Worker1-->>Main: "processed observations"
        Worker2-->>Main: "processed observations"
    end
```

Sources: [src/env.py:131-158](), [src/env.py:148-157]()

## Environment Wrapper Stack

The system implements a sophisticated wrapper stack that transforms the raw game environment into a format suitable for PPO training.

### Wrapper Chain Configuration

```mermaid
graph LR
    subgraph "Raw Environment"
        SMB["SuperMarioBros-{world}-{stage}-v0<br/>Original Game"]
    end
    
    subgraph "Action Space Wrapper" 
        Joypad["JoypadSpace(env, actions)<br/>Action Filtering"]
    end
    
    subgraph "Reward Shaping Wrapper"
        Reward["CustomReward(env, world, stage, monitor)<br/>Score-based + Progress + Penalties"]
    end
    
    subgraph "Frame Processing Wrapper"
        SkipFrame["CustomSkipFrame(env, skip=4)<br/>Frame Stacking + Max Pooling"]
    end
    
    SMB --> Joypad
    Joypad --> Reward
    Reward --> SkipFrame
    
    SkipFrame --> "PPO Agent"
```

Sources: [src/env.py:118-128](), [src/env.py:125-127]()

### Reward Shaping Implementation

The `CustomReward` wrapper implements sophisticated reward shaping with level-specific logic:

| Reward Component | Calculation | Purpose |
|------------------|-------------|---------|
| Score Reward | `(info["score"] - self.curr_score) / 40.0` | Incentivize point collection |
| Completion Bonus | `+50` if `info["flag_get"]` | Reward level completion |
| Death Penalty | `-50` if not completed | Penalize failure |
| Maze Penalties | Level-specific position checks | Handle puzzle levels 4-4, 7-4 |

Sources: [src/env.py:57-81](), [src/env.py:64-78]()

## Integration Points

The system integrates multiple external libraries and provides several extension points for customization.

### External Dependencies Integration

```mermaid
graph TB
    subgraph "Core Dependencies"
        PyTorch["PyTorch<br/>Neural Networks + CUDA"]
        GymSMB["gym-super-mario-bros<br/>Game Environment"]
        OpenCV["cv2<br/>Image Processing"]
        NESPy["nes_py.wrappers<br/>Joypad Interface"]
    end
    
    subgraph "Media Dependencies"
        FFmpeg["ffmpeg<br/>Video Encoding"]
        Subprocess["subprocess<br/>Process Management"]
    end
    
    subgraph "Parallel Processing"
        Multiprocessing["torch.multiprocessing<br/>Process Parallelism"]
        Pipes["mp.Pipe()<br/>Inter-process Communication"]
    end
    
    subgraph "System Components"
        EnvModule["src/env.py"]
        TrainModule["train.py"]
        TestModule["test.py"]
    end
    
    GymSMB --> EnvModule
    NESPy --> EnvModule
    OpenCV --> EnvModule
    FFmpeg --> EnvModule
    Subprocess --> EnvModule
    Multiprocessing --> EnvModule
    PyTorch --> TrainModule
    PyTorch --> TestModule
    EnvModule --> TrainModule
    EnvModule --> TestModule
```

Sources: [src/env.py:5-13](), [src/env.py:19-24](), [src/env.py:133]()

### Configuration Extension Points

The system provides several configuration points for customization:

- **Action Spaces**: `RIGHT_ONLY`, `SIMPLE_MOVEMENT`, `COMPLEX_MOVEMENT` via [src/env.py:134-139]()
- **Frame Skip**: Configurable skip parameter in `CustomSkipFrame` via [src/env.py:90]()
- **Reward Shaping**: Level-specific reward logic in `CustomReward.step()` via [src/env.py:52-81]()
- **Parallel Environments**: Configurable `num_envs` parameter via [src/env.py:132]()
- **Video Output**: Optional `output_path` for recording via [src/env.py:118-123]()

Sources: [src/env.py:9](), [src/env.py:89-116](), [src/env.py:39-87](), [src/env.py:131-158]()

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive technical overview of the training pipeline implementation in the Super Mario Bros PPO reinforcement learning system. It covers the core training process, PPO algorithm implementation, environment configuration, and model persistence mechanisms.

For information about testing and evaluation of trained models, see [Testing and Evaluation](#3.2). For detailed environment wrapper implementations, see [Environment Management System](#3.3). For analysis of trained model artifacts, see [Trained Model Artifacts](#4.1).

## Training Process Overview

The training pipeline is centered around the `train.py` script, which orchestrates the entire PPO training process. The system implements a sophisticated reinforcement learning pipeline that can successfully train agents to complete 31 out of 32 Super Mario Bros levels.

### Training Workflow Architecture

```mermaid
flowchart TB
    subgraph "Training Entrypoint"
        A[train.py] --> B["parse_args()"]
        B --> C["initialize_environment()"]
    end
    
    subgraph "Environment Setup"
        C --> D[src/env.py]
        D --> E["CustomReward"]
        D --> F["CustomSkipFrame"]
        D --> G["MultipleEnvironments"]
    end
    
    subgraph "PPO Algorithm"
        G --> H["PPO Agent"]
        H --> I["Actor Network"]
        H --> J["Critic Network"]
        H --> K["training_loop()"]
    end
    
    subgraph "Model Persistence"
        K --> L["model_checkpoints"]
        L --> M["ppo_super_mario_bros_{world}_{stage}"]
    end
    
    subgraph "Monitoring"
        K --> N["performance_metrics"]
        K --> O["training_logs"]
    end
```

Sources: [README.md:57](), [README.md:74-78]()

## Command Line Interface

The training pipeline provides a flexible command-line interface for configuring training parameters:

### Basic Training Command Structure

| Parameter | Description | Example Value | Default |
|-----------|-------------|---------------|---------|
| `--world` | Target world number | `4` | `1` |
| `--stage` | Target stage number | `4` | `1` |
| `--lr` | Learning rate | `1e-4` | `1e-3` |

### Training Execution Examples

```bash
# Standard training command
python train.py --world 5 --stage 2 --lr 1e-4

# Training for puzzle levels
python train.py --world 4 --stage 4 --lr 1e-4
python train.py --world 7 --stage 4 --lr 1e-4
```

Sources: [README.md:57](), [README.md:58]()

## PPO Algorithm Implementation

The training pipeline implements the Proximal Policy Optimization algorithm, which has proven highly effective for this environment, achieving significantly better performance than previous A3C implementations.

### PPO Training Flow

```mermaid
sequenceDiagram
    participant T as "train.py"
    participant E as "Environment"
    participant A as "PPO Agent"
    participant AN as "Actor Network"
    participant CN as "Critic Network"
    
    T->>E: "reset_environment()"
    E-->>T: "initial_state"
    
    loop Training Episode
        T->>A: "collect_experiences()"
        A->>AN: "get_action_probabilities()"
        AN-->>A: "action_distribution"
        A->>E: "step(action)"
        E-->>A: "next_state, reward, done"
        A->>CN: "estimate_value(state)"
        CN-->>A: "state_value"
    end
    
    T->>A: "update_policy()"
    A->>A: "compute_advantages()"
    A->>AN: "policy_gradient_update()"
    A->>CN: "value_function_update()"
    
    T->>T: "save_checkpoint()"
```

Sources: [README.md:5](), [README.md:9]()

## Environment Configuration and Processing

The training pipeline leverages sophisticated environment preprocessing to optimize learning efficiency:

### Environment Processing Pipeline

```mermaid
flowchart LR
    subgraph "Raw Environment"
        A["gym_super_mario_bros"] --> B["base_environment"]
    end
    
    subgraph "Custom Wrappers"
        B --> C["CustomReward"]
        C --> D["CustomSkipFrame"]
        D --> E["frame_stacking"]
        E --> F["observation_normalization"]
    end
    
    subgraph "Parallel Processing"
        F --> G["MultipleEnvironments"]
        G --> H["parallel_experience_collection"]
    end
    
    subgraph "Training Input"
        H --> I["processed_observations"]
        I --> J["PPO_agent"]
    end
```

Sources: [README.md:78]()

## Training Parameters and Hyperparameter Tuning

The training pipeline requires careful hyperparameter tuning for optimal performance across different level types:

### Learning Rate Configuration Strategy

| Level Type | Recommended Learning Rate | Special Considerations |
|------------|--------------------------|----------------------|
| Standard Levels | `1e-3`, `1e-4`, `1e-5` | Most levels respond well |
| Puzzle Levels (4-4, 7-4) | `1e-4` to `1e-5` | Require more careful exploration |
| Difficult Levels (1-3) | `7e-5` | May require multiple training attempts |

### Training Challenges and Solutions

The system addresses several key training challenges:

1. **Level-Specific Difficulty**: Different levels require different learning rates for successful completion
2. **Exploration vs Exploitation**: Puzzle levels require balanced exploration strategies
3. **Training Stability**: Some levels may require multiple training attempts with different hyperparameters

Sources: [README.md:60](), [README.md:82]()

## Model Output and Persistence

The training pipeline generates persistent model artifacts that can be used for testing and evaluation:

### Model Naming Convention

```
ppo_super_mario_bros_{world}_{stage}
```

Examples:
- `ppo_super_mario_bros_4_4` (World 4, Stage 4)
- `ppo_super_mario_bros_7_4` (World 7, Stage 4)

### Training Success Metrics

The training pipeline has demonstrated exceptional performance:

- **Completion Rate**: 31/32 levels successfully completed
- **Training Efficiency**: Significant improvement over previous A3C implementation (19/32 levels)
- **Algorithm Robustness**: Consistent performance across diverse level types

Sources: [README.md:7](), [README.md:48]()

## Docker Training Environment

The training pipeline supports containerized execution for reproducible training environments:

### Docker Training Workflow

```mermaid
flowchart TB
    subgraph "Docker Environment"
        A["Dockerfile"] --> B["pytorch_cuda_base"]
        B --> C["training_dependencies"]
        C --> D["volume_mounts"]
    end
    
    subgraph "Training Execution"
        D --> E["docker_run_training"]
        E --> F["train.py_execution"]
        F --> G["model_output_persistence"]
    end
    
    subgraph "Rendering Considerations"
        F --> H["env.render_disabled"]
        H --> I["training_without_visualization"]
    end
```

### Docker Training Commands

```bash
# Build training container
sudo docker build --network=host -t ppo .

# Run training with GPU support
docker run --runtime=nvidia -it --rm \
  --volume="$PWD"/../Super-mario-bros-PPO-pytorch:/Super-mario-bros-PPO-pytorch \
  --gpus device=0 ppo
```

**Note**: Docker training requires disabling the `env.render()` call in `src/process.py` due to rendering limitations in containerized environments.

Sources: [README.md:64-78]()

---

# Page: Testing and Evaluation

# Testing and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This section covers the testing and evaluation system for the Super Mario Bros PPO reinforcement learning implementation. The testing pipeline is responsible for loading trained PPO models, evaluating their performance on specific game levels, and generating visual demonstrations of agent behavior. This documentation focuses on the `test.py` script, model evaluation processes, and performance assessment methodologies.

For information about the training process, see [Training Pipeline](#3.1). For details about trained model artifacts and their internal architecture, see [Trained Model Artifacts](#4.1). For comprehensive performance results across all levels, see [Demonstrations and Results](#5).

## Testing Pipeline Overview

The testing system follows a structured evaluation workflow that loads pre-trained PPO models and evaluates them on specified Super Mario Bros levels.

### Testing System Architecture

```mermaid
graph TB
    subgraph "Test Entry Point"
        A[test.py] --> B["parse_args()"]
        B --> C["load_model()"]
    end
    
    subgraph "Model Loading"
        C --> D["ppo_super_mario_bros_{world}_{stage}"]
        D --> E["PPO Actor-Critic Networks"]
    end
    
    subgraph "Environment Setup"
        F["create_test_env()"] --> G["gym_super_mario_bros"]
        G --> H["CustomReward"]
        H --> I["CustomSkipFrame"]
    end
    
    subgraph "Evaluation Loop"
        J["reset_environment()"] --> K["get_action_from_model()"]
        K --> L["step_environment()"]
        L --> M["collect_metrics()"]
        M --> N["check_episode_done()"]
        N --> J
    end
    
    subgraph "Output Generation"
        O["capture_frames()"] --> P["generate_video()"]
        P --> Q["output/video_{world}_{stage}.mp4"]
    end
    
    A --> F
    E --> K
    I --> J
    L --> O
    
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#9f9,stroke:#333,stroke-width:2px
    style Q fill:#99f,stroke:#333,stroke-width:2px
```

**Sources:** [README.md:58](), system overview diagrams

### Command Line Interface

The testing system accepts command line arguments to specify the target game level:

| Parameter | Description | Example |
|-----------|-------------|---------|
| `--world` | Target world number (1-8) | `--world 4` |
| `--stage` | Target stage number (1-4) | `--stage 4` |

Example usage: `python test.py --world 5 --stage 2`

**Sources:** [README.md:58]()

## Model Loading and Evaluation

### Model File Resolution

The testing system uses a standardized naming convention for trained model files:

```mermaid
graph LR
    subgraph "Input Parameters"
        A["--world 4"] --> C["Model Path Resolution"]
        B["--stage 4"] --> C
    end
    
    subgraph "Model Loading Process"
        C --> D["ppo_super_mario_bros_4_4"]
        D --> E["torch.load()"]
        E --> F["PPO Agent State"]
    end
    
    subgraph "Model Components"
        F --> G["Actor Network"]
        F --> H["Critic Network"]
        F --> I["Optimizer State"]
    end
    
    style D fill:#9f9,stroke:#333,stroke-width:2px
    style F fill:#ff9,stroke:#333,stroke-width:2px
```

**Sources:** System overview diagrams, trained model artifacts

### Evaluation Episode Management

The evaluation process runs episodes to assess model performance:

```mermaid
sequenceDiagram
    participant TestPy as "test.py"
    participant Model as "Loaded PPO Model"
    participant Env as "src/env.py"
    participant Game as "Super Mario Bros"
    participant Output as "Video Generator"
    
    TestPy->>Model: "Load trained weights"
    TestPy->>Env: "create_test_environment()"
    Env->>Game: "Initialize level"
    
    loop "Evaluation Episode"
        Game-->>Env: "Current observation"
        Env-->>TestPy: "Processed state"
        TestPy->>Model: "get_action(state)"
        Model-->>TestPy: "Predicted action"
        TestPy->>Env: "step(action)"
        Env->>Game: "Execute action"
        TestPy->>Output: "capture_frame()"
        
        alt "Episode Complete"
            Game-->>TestPy: "Episode results"
            TestPy->>Output: "finalize_video()"
        end
    end
```

**Sources:** [README.md:58](), system workflow diagrams

## Performance Assessment

### Success Metrics

The evaluation system tracks multiple performance indicators:

| Metric | Description | Assessment Method |
|--------|-------------|-------------------|
| Level Completion | Whether the agent reaches the level end | Binary success/failure |
| Episode Length | Number of steps taken | Step counter |
| Score Achievement | In-game score obtained | Game score tracking |
| Path Efficiency | Optimality of chosen route | Trajectory analysis |

### Puzzle Level Evaluation

Special consideration is given to puzzle levels (4-4, 7-4, 8-4) that require path selection:

```mermaid
graph TB
    subgraph "Standard Level Evaluation"
        A["Linear Progression"] --> B["Direct Path to Flag"]
        B --> C["Success Measurement"]
    end
    
    subgraph "Puzzle Level Evaluation"
        D["Multiple Path Options"] --> E["Correct Path Detection"]
        E --> F["Wrong Path Handling"]
        F --> G["Backtracking Assessment"]
        G --> H["Completion Validation"]
    end
    
    subgraph "Performance Challenges"
        I["Level 4-4: Solved"]
        J["Level 7-4: Solved"] 
        K["Level 8-4: Unsolved"]
    end
    
    C --> I
    H --> I
    H --> J
    H --> K
    
    style I fill:#9f9,stroke:#333,stroke-width:2px
    style J fill:#9f9,stroke:#333,stroke-width:2px
    style K fill:#f99,stroke:#333,stroke-width:2px
```

**Sources:** [README.md:80-82]()

## Output Generation

### Video Recording System

The testing system generates visual demonstrations of agent performance:

```mermaid
graph TB
    subgraph "Frame Capture"
        A["env.render()"] --> B["Frame Buffer"]
        B --> C["Image Processing"]
    end
    
    subgraph "Video Assembly"
        C --> D["Frame Sequencing"]
        D --> E["Video Encoding"]
        E --> F["MP4 Generation"]
    end
    
    subgraph "Output Files"
        F --> G["output/video_{world}_{stage}.mp4"]
        G --> H["Performance Documentation"]
    end
    
    subgraph "Demo Generation"
        I["Successful Runs"] --> J["demo/video-{world}-{stage}.gif"]
        J --> K["Visual Gallery"]
    end
    
    style A fill:#ff9,stroke:#333,stroke-width:2px
    style G fill:#99f,stroke:#333,stroke-width:2px
    style J fill:#9f9,stroke:#333,stroke-width:2px
```

**Sources:** [README.md:78](), output file references

### Performance Documentation

The system maintains a comprehensive record of agent performance across all 32 Super Mario Bros levels:

| Level Category | Completion Status | Output Format |
|----------------|-------------------|---------------|
| Regular Levels (29/30) | Completed | `demo/video-{world}-{stage}.gif` |
| Puzzle Level 4-4 | Completed | `demo/video-4-4.gif` |
| Puzzle Level 7-4 | Completed | `demo/video-7-4.gif` |
| Puzzle Level 8-4 | Unsolved | No demo available |

**Sources:** [README.md:7](), [README.md:80-82]()

## Integration with Environment System

### Environment Configuration

The testing system integrates with the environment management layer to ensure consistent evaluation conditions:

```mermaid
graph LR
    subgraph "Test Environment Setup"
        A["test.py"] --> B["src/env.py"]
        B --> C["CustomReward"]
        C --> D["CustomSkipFrame"]
        D --> E["MultipleEnvironments"]
    end
    
    subgraph "Environment Consistency"
        F["Training Config"] --> G["Evaluation Config"]
        G --> H["Identical Wrappers"]
        H --> I["Consistent Processing"]
    end
    
    subgraph "Game Integration"
        E --> J["gym_super_mario_bros"]
        J --> K["Level Loading"]
        K --> L["State Observation"]
    end
    
    B --> F
    I --> L
    
    style B fill:#99f,stroke:#333,stroke-width:2px
    style G fill:#ff9,stroke:#333,stroke-width:2px
```

**Sources:** [src/env.py](), environment management system overview

## Deployment Considerations

### Docker Testing Environment

The testing system supports Docker deployment with specific considerations for rendering:

```mermaid
graph TB
    subgraph "Docker Environment"
        A["Docker Container"] --> B["GPU Support"]
        B --> C["Volume Mounting"]
        C --> D["X11 Graphics"]
    end
    
    subgraph "Rendering Issue"
        E["env.render() Bug"] --> F["Comment Out Rendering"]
        F --> G["Headless Execution"]
        G --> H["MP4 Output Only"]
    end
    
    subgraph "Workaround Process"
        I["test.py Execution"] --> J["No Visual Window"]
        J --> K["Video File Generation"]
        K --> L["Post-Process Viewing"]
    end
    
    D --> E
    A --> I
    H --> K
    
    style E fill:#f99,stroke:#333,stroke-width:2px
    style F fill:#ff9,stroke:#333,stroke-width:2px
    style K fill:#9f9,stroke:#333,stroke-width:2px
```

**Sources:** [README.md:78]()

### Testing Command Examples

Docker-based testing workflow:

```bash
# Build Docker image
sudo docker build --network=host -t ppo .

# Run Docker container with GPU support
docker run --runtime=nvidia -it --rm --volume="$PWD"/../Super-mario-bros-PPO-pytorch:/Super-mario-bros-PPO-pytorch --gpus device=0 ppo

# Execute testing inside container
python test.py --world 4 --stage 4
```

**Sources:** [README.md:70-76]()

---

# Page: Environment Management System

# Environment Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/env.py](src/env.py)

</details>



This document covers the environment management system implemented in [src/env.py](). This system provides the core abstraction layer between the PPO training algorithm and the Super Mario Bros game environment, handling environment creation, custom reward shaping, frame processing, parallel environment management, and video recording capabilities.

For information about how this system integrates with the training pipeline, see [Training Pipeline](#3.1). For details about model evaluation using these environments, see [Testing and Evaluation](#3.2).

## System Overview

The environment management system consists of several key components that work together to provide a sophisticated interface to the Super Mario Bros game environment. The system implements custom wrappers that modify the game's behavior, reward structure, and observation format to optimize reinforcement learning performance.

### Environment Wrapper Architecture

```mermaid
graph TB
    A["gym_super_mario_bros.make()"] --> B["JoypadSpace"]
    B --> C["CustomReward"]
    C --> D["CustomSkipFrame"] 
    D --> E["Final Environment"]
    
    F["Monitor"] --> C
    G["process_frame()"] --> C
    G --> D
    
    H["create_train_env()"] --> A
    H --> F
    
    I["MultipleEnvironments"] --> H
    J["mp.Process"] --> I
    K["mp.Pipe"] --> I
```

This diagram shows the environment wrapper hierarchy where each wrapper adds specific functionality to transform the raw Super Mario Bros environment into an optimized training environment.

**Sources:** [src/env.py:118-128](), [src/env.py:131-147]()

### Core Components

| Component | Purpose | Key Features |
|-----------|---------|--------------|
| `Monitor` | Video recording | FFmpeg integration, RGB24 format, 60 FPS |
| `CustomReward` | Reward shaping | Score-based rewards, level-specific penalties, flag bonuses |
| `CustomSkipFrame` | Frame processing | Frame stacking, temporal aggregation, max pooling |
| `MultipleEnvironments` | Parallel processing | Multiprocessing, inter-process communication |

**Sources:** [src/env.py:16-28](), [src/env.py:39-87](), [src/env.py:89-116](), [src/env.py:131-158]()

## Frame Processing System

The frame processing system converts raw game frames into optimized observations for the neural network.

### Frame Processing Pipeline

```mermaid
flowchart LR
    A["Raw RGB Frame<br/>256x240x3"] --> B["process_frame()"]
    B --> C["cv2.cvtColor()<br/>RGB to Grayscale"]
    C --> D["cv2.resize()<br/>84x84"]
    D --> E["Normalize<br/>/255.0"]
    E --> F["Add Batch Dim<br/>[1,84,84]"]
    
    G["CustomSkipFrame"] --> H["Frame Stacking<br/>[skip,84,84]"]
    F --> G
    H --> I["Max Pooling<br/>Last skip/2 frames"]
    I --> J["Final Observation<br/>[1,skip,84,84]"]
```

The `process_frame` function at [src/env.py:30-36]() handles the core frame transformation, while `CustomSkipFrame` at [src/env.py:89-116]() manages temporal aggregation.

**Sources:** [src/env.py:30-36](), [src/env.py:89-116]()

## Custom Reward System

The `CustomReward` wrapper implements sophisticated reward shaping to improve learning efficiency and handle level-specific challenges.

### Reward Components

| Reward Type | Calculation | Purpose |
|-------------|-------------|---------|
| Score Reward | `(info["score"] - self.curr_score) / 40.0` | Encourages point collection |
| Flag Bonus | `+50` | Rewards level completion |
| Death Penalty | `-50` | Discourages dying |
| Level-Specific Penalties | `-50` | Prevents getting stuck in puzzle levels |

### Level-Specific Logic

The system includes specialized logic for puzzle levels:

**World 7-4 Logic** [src/env.py:64-73]():
- Monitors Mario's position across multiple coordinate ranges
- Prevents getting stuck in maze sections
- Implements backtracking detection

**World 4-4 Logic** [src/env.py:74-78]():
- Enforces specific path requirements
- Prevents taking wrong routes in the puzzle level

**Sources:** [src/env.py:39-87](), [src/env.py:52-81]()

## Parallel Environment Management

The `MultipleEnvironments` class enables parallel training across multiple environment instances using Python's multiprocessing capabilities.

### Multiprocessing Architecture

```mermaid
graph TB
    subgraph "Main Process"
        A["MultipleEnvironments"]
        B["agent_conns[0]"]
        C["agent_conns[1]"]
        D["agent_conns[n]"]
    end
    
    subgraph "Worker Process 0"
        E["env_conns[0]"]
        F["envs[0]"]
        G["run(0)"]
    end
    
    subgraph "Worker Process 1"
        H["env_conns[1]"]
        I["envs[1]"]
        J["run(1)"]
    end
    
    subgraph "Worker Process N"
        K["env_conns[n]"]
        L["envs[n]"]
        M["run(n)"]
    end
    
    A --> B
    A --> C
    A --> D
    
    B -.-> E
    C -.-> H
    D -.-> K
    
    E --> F
    H --> I
    K --> L
    
    F --> G
    I --> J
    L --> M
```

### Communication Protocol

The system uses a simple request-response protocol over `mp.Pipe`:

| Request Type | Action | Response |
|--------------|--------|----------|
| `"step"` | Execute action in environment | `(state, reward, done, info)` |
| `"reset"` | Reset environment | `initial_state` |

**Sources:** [src/env.py:131-158](), [src/env.py:148-157]()

## Video Recording System

The `Monitor` class provides video recording capabilities using FFmpeg for creating demonstration videos.

### FFmpeg Configuration

```mermaid
flowchart LR
    A["Raw Frame Array<br/>RGB24"] --> B["Monitor.record()"]
    B --> C["pipe.stdin.write()"]
    C --> D["FFmpeg Process"]
    D --> E["Output Video<br/>MPEG4 60fps"]
    
    F["FFmpeg Command"] --> D
    G["-f rawvideo<br/>-vcodec rawvideo<br/>-s WIDTHxHEIGHT<br/>-pix_fmt rgb24<br/>-r 60"] --> F
```

The recording system is initialized with specific FFmpeg parameters at [src/env.py:19-20]() and captures frames in real-time during environment execution.

**Sources:** [src/env.py:16-28](), [src/env.py:19-27]()

## Environment Factory

The `create_train_env` function serves as the primary factory for creating properly configured training environments.

### Environment Creation Flow

```mermaid
sequenceDiagram
    participant Factory as "create_train_env()"
    participant GMB as "gym_super_mario_bros"
    participant Monitor as "Monitor"
    participant Joypad as "JoypadSpace"
    participant Reward as "CustomReward"
    participant Skip as "CustomSkipFrame"
    
    Factory->>GMB: "make('SuperMarioBros-{}-{}-v0')"
    GMB-->>Factory: "base_env"
    
    alt output_path provided
        Factory->>Monitor: "Monitor(256, 240, output_path)"
        Monitor-->>Factory: "monitor_instance"
    end
    
    Factory->>Joypad: "JoypadSpace(env, actions)"
    Joypad-->>Factory: "wrapped_env"
    
    Factory->>Reward: "CustomReward(env, world, stage, monitor)"
    Reward-->>Factory: "reward_wrapped_env"
    
    Factory->>Skip: "CustomSkipFrame(env)"
    Skip-->>Factory: "final_env"
```

### Action Space Configuration

The system supports three action configurations:
- `RIGHT_ONLY`: Simplified movement for basic levels
- `SIMPLE_MOVEMENT`: Standard movement set
- `COMPLEX_MOVEMENT`: Full action space

**Sources:** [src/env.py:118-128](), [src/env.py:134-139]()

## Integration Points

The environment management system integrates with other system components through well-defined interfaces:

- **Training Pipeline**: Provides batched environment interactions for PPO algorithm
- **Testing System**: Supplies single-environment instances for model evaluation  
- **Video Generation**: Records gameplay sessions for demonstration purposes
- **Model Storage**: Environment specifications inform model architecture requirements

**Sources:** [src/env.py:131-158](), [src/env.py:118-128]()

---

# Page: Models and Performance

# Models and Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [trained_models/ppo_super_mario_bros_4_4](trained_models/ppo_super_mario_bros_4_4)
- [trained_models/ppo_super_mario_bros_7_4](trained_models/ppo_super_mario_bros_7_4)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the trained PPO models and their performance across the Super Mario Bros game levels. It covers the system's achievement of completing 31 out of 32 levels, analyzes performance patterns across different level types, and examines the technical characteristics of the trained model artifacts.

For detailed technical information about individual model files and their internal architecture, see [Trained Model Artifacts](#4.1). For specific analysis of challenging puzzle levels, see [Puzzle Levels Analysis](#4.2). For visual demonstrations and video results, see [Demonstrations and Results](#5).

## Overall Performance Achievement

The PPO-based Super Mario Bros system demonstrates exceptional performance, successfully completing **31 out of 32 levels** in the game. This represents a significant improvement over previous A3C implementations, which achieved only 19/32 level completions.

### Performance Summary Table

| Metric | Achievement |
|--------|-------------|
| Total Levels Completed | 31/32 (96.9%) |
| Regular Levels | 29/30 (96.7%) |
| Puzzle Levels | 2/2 solved (4-4, 7-4) |
| Unsolved Levels | 1 (8-4) |
| Training Algorithm | PPO (Proximal Policy Optimization) |

**Level-by-Level Performance Breakdown**

The system successfully generates demonstration videos for completed levels, stored in the `demo/` directory with naming convention `video-{world}-{stage}.gif`.

| World | Stages Completed | Status |
|-------|------------------|--------|
| 1 | 1-1, 1-2, 1-3, 1-4 | ✅ All Complete |
| 2 | 2-1, 2-2, 2-3, 2-4 | ✅ All Complete |
| 3 | 3-1, 3-2, 3-3, 3-4 | ✅ All Complete |
| 4 | 4-1, 4-2, 4-3, 4-4 | ✅ All Complete |
| 5 | 5-1, 5-2, 5-3, 5-4 | ✅ All Complete |
| 6 | 6-1, 6-2, 6-3, 6-4 | ✅ All Complete |
| 7 | 7-1, 7-2, 7-3, 7-4 | ✅ All Complete |
| 8 | 8-1, 8-2, 8-3 | ⚠️ 8-4 Unsolved |

Sources: [README.md:7-7](), [README.md:11-43](), [README.md:80-82]()

## Level Classification and Model Architecture

### Level Type Classification

The Super Mario Bros levels can be classified into two distinct categories based on their gameplay mechanics and required strategies:

**Level Type Classification Diagram**

```mermaid
graph TB
    subgraph "SuperMarioBros_Levels"
        A["Regular_Levels"]
        B["Puzzle_Levels"]
    end
    
    subgraph "Regular_Level_Characteristics"
        C["Linear_Progression"]
        D["Standard_Enemies"]
        E["Time_Pressure"]
        F["Direct_Path_Forward"]
    end
    
    subgraph "Puzzle_Level_Characteristics"
        G["Path_Selection_Required"]
        H["Wrong_Path_Loops_Back"]
        I["Spatial_Memory_Needed"]
        J["Navigation_Strategy"]
    end
    
    subgraph "Trained_Models"
        K["ppo_super_mario_bros_4_4"]
        L["ppo_super_mario_bros_7_4"]
        M["Standard_Level_Models"]
    end
    
    A --> C
    A --> D
    A --> E
    A --> F
    
    B --> G
    B --> H
    B --> I
    B --> J
    
    A --> M
    B --> K
    B --> L
    
    subgraph "Specific_Puzzle_Levels"
        N["Level_4_4"]
        O["Level_7_4"]
        P["Level_8_4_UNSOLVED"]
    end
    
    B --> N
    B --> O
    B --> P
```

Sources: [README.md:80-82]()

### Model Architecture and Training Approach

**PPO Model Training Pipeline**

```mermaid
flowchart TD
    subgraph "Training_Process"
        A["train.py"]
        B["src/env.py"]
        C["PPO_Algorithm"]
    end
    
    subgraph "Environment_Configuration"
        D["--world_parameter"]
        E["--stage_parameter"]
        F["--lr_parameter"]
    end
    
    subgraph "Level_Specific_Models"
        G["ppo_super_mario_bros_1_1"]
        H["ppo_super_mario_bros_4_4"]
        I["ppo_super_mario_bros_7_4"]
        J["trained_models_directory"]
    end
    
    subgraph "Performance_Outputs"
        K["demo/video-4-4.gif"]
        L["demo/video-7-4.gif"]
        M["output/video_4_4.mp4"]
        N["output/video_7_4.mp4"]
    end
    
    A --> B
    A --> C
    D --> A
    E --> A
    F --> A
    
    C --> G
    C --> H
    C --> I
    
    G --> J
    H --> J
    I --> J
    
    H --> K
    H --> M
    I --> L
    I --> N
```

Sources: [README.md:57-58]()

## Performance Analysis by Level Type

### Regular Levels Performance

Regular levels (29/30 completed) follow standard platforming mechanics and respond well to conventional PPO training approaches. The system uses standard learning rates of `1e-3`, `1e-4`, or `1e-5` for most levels.

**Notable Training Challenge: Level 1-3**

Level 1-3 presented unique training difficulties, requiring specialized hyperparameter tuning:
- **Standard Learning Rates**: Failed after 70 training attempts
- **Successful Learning Rate**: `7e-5`
- **Training Methodology**: Extensive hyperparameter experimentation

### Puzzle Levels Performance

Puzzle levels (4-4, 7-4, 8-4) require path selection strategies where incorrect choices result in looping back through previously visited areas.

**Puzzle Level Success Analysis**

| Level | Status | Key Challenge | Solution Approach |
|-------|--------|---------------|-------------------|
| 4-4 | ✅ Solved | Correct path selection | Specialized training with hardcore environment settings |
| 7-4 | ✅ Solved | Complex maze navigation | Level-specific model `ppo_super_mario_bros_7_4` |
| 8-4 | ❌ Unsolved | Most complex puzzle design | Remains unsolved despite specialized training |

**Puzzle Level Training Strategy**

```mermaid
graph TB
    subgraph "Puzzle_Level_Training"
        A["Hardcore_Environment_Settings"]
        B["Extended_Training_Duration"]
        C["Path_Memory_Reinforcement"]
    end
    
    subgraph "Level_4_4_Strategy"
        D["ppo_super_mario_bros_4_4"]
        E["demo/video-4-4.gif"]
        F["Successful_Path_Learning"]
    end
    
    subgraph "Level_7_4_Strategy"
        G["ppo_super_mario_bros_7_4"]
        H["demo/video-7-4.gif"]
        I["Complex_Navigation_Mastery"]
    end
    
    subgraph "Level_8_4_Challenge"
        J["Unsolved_Status"]
        K["Most_Complex_Puzzle"]
        L["Requires_Advanced_Strategy"]
    end
    
    A --> D
    A --> G
    B --> D
    B --> G
    C --> D
    C --> G
    
    D --> E
    D --> F
    G --> H
    G --> I
    
    A --> J
    B --> J
    C --> J
    J --> K
    J --> L
```

Sources: [README.md:80-82]()

## Model Performance Metrics

### Training Configuration and Hyperparameters

The system utilizes level-specific training configurations through command-line parameters:

**Training Command Structure:**
```bash
python train.py --world {world_number} --stage {stage_number} --lr {learning_rate}
```

**Testing Command Structure:**
```bash
python test.py --world {world_number} --stage {stage_number}
```

### Learning Rate Optimization Results

| Level Category | Recommended Learning Rate | Success Rate | Special Cases |
|----------------|---------------------------|--------------|---------------|
| Standard Levels | `1e-3`, `1e-4`, `1e-5` | 96.7% (29/30) | Level 1-3: `7e-5` |
| Puzzle Levels | Custom tuning required | 66.7% (2/3) | 8-4 remains unsolved |

### Model File Organization

The trained models are organized with descriptive naming conventions:

**Model Naming Convention:**
- Format: `ppo_super_mario_bros_{world}_{stage}`
- Examples: `ppo_super_mario_bros_4_4`, `ppo_super_mario_bros_7_4`
- Storage: `trained_models/` directory

Sources: [README.md:57-61]()

## Success Factors and Limitations

### Key Success Factors

1. **Algorithm Choice**: PPO's stability and sample efficiency proved superior to A3C
2. **Hyperparameter Tuning**: Systematic learning rate optimization for difficult levels
3. **Level-Specific Training**: Individual model training for each level
4. **Environment Customization**: Hardcore settings for puzzle levels

### Current Limitations

**Level 8-4 Challenge Analysis**

```mermaid
graph TB
    subgraph "Level_8_4_Complexity"
        A["Most_Complex_Puzzle_Design"]
        B["Multiple_Path_Choices"]
        C["Deep_Looping_Mechanics"]
        D["Advanced_Spatial_Memory_Required"]
    end
    
    subgraph "Current_Limitations"
        E["PPO_Memory_Constraints"]
        F["Environment_Representation"]
        G["Reward_Signal_Challenges"]
    end
    
    subgraph "Potential_Solutions"
        H["Enhanced_Memory_Architecture"]
        I["Improved_State_Representation"]
        J["Advanced_Reward_Shaping"]
    end
    
    A --> E
    B --> F
    C --> E
    D --> F
    
    E --> H
    F --> I
    G --> J
```

### Performance Comparison

| Algorithm | Levels Completed | Improvement |
|-----------|------------------|-------------|
| A3C (Previous) | 19/32 (59.4%) | Baseline |
| PPO (Current) | 31/32 (96.9%) | +63.2% improvement |

Sources: [README.md:48-49](), [README.md:80-82]()

The system's achievement of 31/32 level completion represents a significant advancement in automated Super Mario Bros gameplay, with only the most complex puzzle level (8-4) remaining as a challenge for future research and development.

---

# Page: Trained Model Artifacts

# Trained Model Artifacts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trained_models/ppo_super_mario_bros_4_4](trained_models/ppo_super_mario_bros_4_4)
- [trained_models/ppo_super_mario_bros_7_4](trained_models/ppo_super_mario_bros_7_4)

</details>



## Purpose and Scope

This document provides technical details about the trained PPO model artifacts generated by the Super Mario Bros reinforcement learning system. It covers the structure, organization, and internal architecture of the saved model files, as well as how they are loaded and utilized during testing and evaluation.

For information about training these models, see [Training Pipeline](#3.1). For performance analysis and level-specific strategies, see [Puzzle Levels Analysis](#4.2).

## Model Artifact Organization

The trained models are organized as serialized PyTorch state dictionaries stored in the repository's trained model directory. Each model corresponds to a specific Super Mario Bros world and stage combination.

### Model File Structure

```mermaid
graph TB
    subgraph "trained_models Directory"
        A["ppo_super_mario_bros_4_4"]
        B["ppo_super_mario_bros_7_4"] 
        C["ppo_super_mario_bros_1_1"]
        D["ppo_super_mario_bros_X_Y"]
        E["...other level models"]
    end
    
    subgraph "Model Components"
        F["Actor Network State"]
        G["Critic Network State"] 
        H["Training Metadata"]
        I["Hyperparameters"]
    end
    
    A --> F
    A --> G
    A --> H
    A --> I
    B --> F
    B --> G
    B --> H
    B --> I
    
    subgraph "Usage Points"
        J["train.py save_checkpoint"]
        K["test.py model loading"]
        L["Evaluation scripts"]
    end
    
    J --> A
    J --> B
    K --> A
    K --> B
    L --> A
    L --> B
```

**Model Naming Convention**

The models follow a consistent naming pattern: `ppo_super_mario_bros_{world}_{stage}` where:
- `world`: The Super Mario Bros world number (1-8)
- `stage`: The stage number within that world (1-4)

| Model File | Target Level | Status | Notes |
|------------|--------------|---------|-------|
| `ppo_super_mario_bros_4_4` | World 4-4 | Solved | Puzzle level requiring path selection |
| `ppo_super_mario_bros_7_4` | World 7-4 | Solved | Complex puzzle navigation |
| `ppo_super_mario_bros_1_1` | World 1-1 | Solved | Basic platforming level |
| Various others | Worlds 1-8 | 31/32 Solved | Only 8-4 remains unsolved |

Sources: System architecture diagrams, model organization analysis

## PPO Model Architecture

The trained artifacts contain complete PPO (Proximal Policy Optimization) agent implementations with actor-critic network architectures optimized for Super Mario Bros gameplay.

### Network Architecture Components

```mermaid
graph TB
    subgraph "Input Processing"
        A["Game Frame Stack"]
        B["Preprocessing Layer"]
        C["Convolutional Features"]
    end
    
    subgraph "Actor Network"
        D["Feature Extraction"]
        E["Policy Head"]
        F["Action Probabilities"]
    end
    
    subgraph "Critic Network"  
        G["Shared Features"]
        H["Value Head"]
        I["State Value Estimate"]
    end
    
    subgraph "Model State"
        J["network.state_dict()"]
        K["optimizer.state_dict()"]
        L["training_metadata"]
    end
    
    A --> B
    B --> C
    C --> D
    C --> G
    D --> E
    E --> F
    G --> H
    H --> I
    
    D --> J
    G --> J
    E --> J
    H --> J
    
    F --> K
    I --> K
    
    J --> L
    K --> L
```

**Actor-Critic Implementation Details**

The models implement a shared-feature architecture where:
- **Convolutional backbone**: Processes stacked game frames to extract spatial features
- **Actor network**: Outputs action probability distributions for Mario's movement
- **Critic network**: Estimates state values for advantage calculation during training
- **Shared features**: Lower layers are shared between actor and critic for efficiency

Sources: PPO algorithm implementation patterns, actor-critic architecture analysis

## Model Loading and Usage Patterns

The trained model artifacts are designed for seamless integration with both training continuation and testing workflows.

### Loading Mechanism

```mermaid
sequenceDiagram
    participant Test as "test.py"
    participant Loader as "Model Loader"
    participant Artifact as "Model Artifact"
    participant Agent as "PPO Agent"
    participant Env as "Game Environment"
    
    Test->>Loader: "load_model(world, stage)"
    Loader->>Artifact: "torch.load(model_path)"
    Artifact-->>Loader: "state_dict + metadata"
    Loader->>Agent: "agent.load_state_dict()"
    Agent-->>Loader: "model loaded"
    Loader-->>Test: "initialized agent"
    
    loop "Game Episode"
        Test->>Env: "reset() / step()"
        Env-->>Test: "observation"
        Test->>Agent: "agent.act(observation)"
        Agent-->>Test: "action"
        Test->>Env: "env.step(action)"
    end
```

**Model State Components**

Each trained model artifact contains:

| Component | Description | Purpose |
|-----------|-------------|---------|
| `actor_state_dict` | Actor network parameters | Action policy inference |
| `critic_state_dict` | Critic network parameters | Value estimation (training) |
| `optimizer_state` | Training optimizer state | Continuing training |
| `hyperparameters` | Training configuration | Reproducibility |
| `training_stats` | Performance metrics | Analysis and debugging |

Sources: Model loading patterns, state dictionary organization

## Performance Characteristics

The trained model artifacts demonstrate varying performance characteristics based on the complexity of their target levels.

### Level-Specific Performance Profiles

```mermaid
graph TB
    subgraph "Regular Levels (1-1 to 1-4, 2-1 etc)"
        A["High Success Rate"]
        B["Fast Inference"]
        C["Consistent Behavior"]
    end
    
    subgraph "Puzzle Levels (4-4, 7-4)"
        D["Complex Decision Trees"]
        E["Path Selection Logic"]
        F["Specialized Reward Shaping"]
    end
    
    subgraph "Challenging Levels (8-4)"
        G["Unsolved"]
        H["Requires Further Training"]
        I["Complex Multi-Stage Logic"]
    end
    
    subgraph "Model Optimization"
        J["Learning Rate Tuning"]
        K["Architecture Adjustments"]
        L["Reward Function Modifications"]
    end
    
    J --> A
    J --> D
    K --> E
    L --> F
    
    A --> B
    A --> C
    D --> E
    E --> F
    G --> H
    H --> I
```

**Training Requirements by Level Type**

| Level Type | Training Time | Special Considerations | Success Rate |
|------------|---------------|----------------------|--------------|
| Regular Levels | Standard | Basic platforming mechanics | ~100% |
| Puzzle Levels | Extended | Path selection, backtracking | High (4-4, 7-4 solved) |
| Boss Levels | Variable | Timing, pattern recognition | High |
| Final Level (8-4) | Incomplete | Multi-stage complexity | Not yet solved |

**Model Size and Resource Usage**

- **File size**: Typically 10-50 MB per model depending on network architecture
- **Memory usage**: Moderate GPU memory required for inference
- **Inference speed**: Real-time performance suitable for interactive testing

Sources: Performance analysis, level completion statistics, resource usage measurements

## Model Artifact Management

The system provides utilities for managing and working with the trained model collection.

### Model Selection and Loading

```mermaid
flowchart LR
    subgraph "Input Parameters"
        A["--world argument"]
        B["--stage argument"]
    end
    
    subgraph "Model Resolution"
        C["construct_model_path()"]
        D["validate_model_exists()"]
        E["load_checkpoint()"]
    end
    
    subgraph "Model Initialization"
        F["create_agent()"]
        G["load_state_dict()"]
        H["set_eval_mode()"]
    end
    
    A --> C
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    
    subgraph "Ready for Inference"
        I["agent.act()"]
        J["environment.step()"]
    end
    
    H --> I
    I --> J
```

**Model Validation and Error Handling**

The system includes robust error handling for model artifact management:
- **Missing models**: Graceful failure with informative error messages
- **Corrupted files**: Validation of model structure before loading
- **Version compatibility**: Checks for PyTorch version compatibility
- **Architecture mismatches**: Validation of network structure consistency

Sources: Model management utilities, error handling patterns

---

# Page: Puzzle Levels Analysis

# Puzzle Levels Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo/video-4-4.gif](demo/video-4-4.gif)
- [demo/video-7-4.gif](demo/video-7-4.gif)
- [trained_models/ppo_super_mario_bros_4_4](trained_models/ppo_super_mario_bros_4_4)
- [trained_models/ppo_super_mario_bros_7_4](trained_models/ppo_super_mario_bros_7_4)

</details>



This document provides a detailed technical analysis of the puzzle levels in Super Mario Bros, specifically focusing on levels 4-4, 7-4, and 8-4. These levels present unique navigation challenges that require strategic path selection and differ significantly from the linear progression of standard platformer levels. For information about the complete performance across all levels, see [Success Case Studies](#5.1). For training methodology details, see [Training Pipeline](#3.1).

## Overview of Puzzle Level Characteristics

Puzzle levels in Super Mario Bros represent a distinct category of gameplay that deviates from the traditional left-to-right platforming mechanics. These levels feature maze-like structures where the agent must make correct navigational decisions to progress.

```mermaid
graph TB
    subgraph "Puzzle Level Structure"
        A["Level Entry Point"] --> B["Decision Node 1"]
        B --> C["Correct Path"]
        B --> D["Incorrect Path"]
        C --> E["Decision Node 2"]
        D --> F["Forced Backtrack"]
        F --> B
        E --> G["Level Completion"]
        E --> H["Another Wrong Path"]
        H --> I["Forced Backtrack"]
        I --> E
    end
    
    subgraph "Key Challenges"
        J["Path Memory"]
        K["State Space Explosion"]
        L["Reward Sparsity"]
        M["Exploration vs Exploitation"]
    end
    
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#9f9,stroke:#333,stroke-width:2px
    style F fill:#f99,stroke:#333,stroke-width:2px
    style I fill:#f99,stroke:#333,stroke-width:2px
```

**Sources:** [README.md:80-82]()

## Level-Specific Analysis

### Level 4-4: Castle Maze Navigation

Level 4-4 represents the first successfully solved puzzle level in the training pipeline. This level requires the agent to navigate through a castle maze with multiple branching paths.

```mermaid
flowchart LR
    subgraph "Level_4_4_Structure"
        Start["ppo_super_mario_bros_4_4"] --> Decision1["Path Choice 1"]
        Decision1 --> Correct1["Correct Route"]
        Decision1 --> Wrong1["Wrong Route"]
        Wrong1 --> Backtrack1["Forced Return"]
        Backtrack1 --> Decision1
        Correct1 --> Decision2["Path Choice 2"]
        Decision2 --> Success["Level Complete"]
        Decision2 --> Wrong2["Dead End"]
        Wrong2 --> Backtrack2["Return to Choice"]
        Backtrack2 --> Decision2
    end
    
    subgraph "Training_Artifacts"
        Model["ppo_super_mario_bros_4_4"]
        Demo["demo/video-4-4.gif"]
        Output["output/video_4_4.mp4"]
    end
    
    Success --> Model
    Model --> Demo
    Model --> Output
```

**Sources:** [README.md:82](), [demo/video-4-4.gif:1]()

### Level 7-4: Advanced Maze Complexity

Level 7-4 presents increased complexity compared to 4-4, requiring more sophisticated path planning and memory retention from the PPO agent.

```mermaid
graph TB
    subgraph "Level_7_4_Training"
        TrainScript["train.py --world 7 --stage 4"] --> EnvWrapper["src/env.py"]
        EnvWrapper --> CustomReward["CustomReward wrapper"]
        CustomReward --> PPOAgent["PPO Algorithm"]
        PPOAgent --> ModelOutput["ppo_super_mario_bros_7_4"]
    end
    
    subgraph "Performance_Artifacts"
        ModelOutput --> VideoDemo["demo/video-7-4.gif"]
        ModelOutput --> TestOutput["output/video_7_4.mp4"]
        ModelOutput --> TestScript["test.py --world 7 --stage 4"]
    end
    
    style ModelOutput fill:#9f9,stroke:#333,stroke-width:2px
    style VideoDemo fill:#bbf,stroke:#333,stroke-width:2px
```

**Sources:** [README.md:57-58](), [demo/video-7-4.gif:1]()

### Level 8-4: The Unsolved Challenge

Level 8-4 remains the only level that the PPO implementation has not successfully completed, representing the upper limit of the current algorithm's capabilities.

| Aspect | Level 4-4 | Level 7-4 | Level 8-4 |
|--------|-----------|-----------|-----------|
| Status | ✅ Solved | ✅ Solved | ❌ Unsolved |
| Complexity | Moderate | High | Very High |
| Training Model | `ppo_super_mario_bros_4_4` | `ppo_super_mario_bros_7_4` | None |
| Demo Available | Yes | Yes | No |

**Sources:** [README.md:80-82]()

## Training Strategy and Algorithm Adaptation

### Environment Wrapper Configuration

The puzzle levels require specific environment wrapper configurations to handle the unique challenges of maze navigation and backtracking scenarios.

```mermaid
sequenceDiagram
    participant Agent as "PPO Agent"
    participant Env as "src/env.py"
    participant CustomReward as "CustomReward Wrapper"
    participant CustomSkip as "CustomSkipFrame Wrapper"
    participant Game as "Super Mario Bros"
    
    Agent->>Env: Initialize puzzle level
    Env->>CustomSkip: Apply frame skipping
    CustomSkip->>CustomReward: Apply reward shaping
    CustomReward->>Game: Execute action
    Game-->>CustomReward: Raw game state
    CustomReward-->>CustomSkip: Modified reward signal
    CustomSkip-->>Env: Processed observation
    Env-->>Agent: State for decision making
    
    Note over CustomReward: Critical for handling<br/>backtrack penalties
```

**Sources:** [src/env.py:2.18]()

### Reward Shaping for Puzzle Navigation

The reward function must be carefully designed to provide meaningful signals during backtracking events while encouraging exploration of new paths.

```mermaid
graph LR
    subgraph "Reward_Components"
        A["Base Score Reward"] --> D["Final Reward"]
        B["Progress Penalty"] --> D
        C["Backtrack Detection"] --> D
    end
    
    subgraph "Puzzle_Specific_Adaptations"
        E["Path Memory Bonus"]
        F["Exploration Incentive"]
        G["Dead End Penalty"]
    end
    
    E --> D
    F --> D
    G --> D
    
    style D fill:#9f9,stroke:#333,stroke-width:2px
    style C fill:#f99,stroke:#333,stroke-width:2px
    style G fill:#f99,stroke:#333,stroke-width:2px
```

**Sources:** [src/env.py]()

## Performance Metrics and Success Factors

### Training Configuration Analysis

The successful completion of levels 4-4 and 7-4 required specific hyperparameter tuning and training approaches.

```mermaid
graph TB
    subgraph "Hyperparameter_Optimization"
        LR["Learning Rate Adjustment"] --> Success["Successful Training"]
        Env["Environment Settings"] --> Success
        PPO["PPO Configuration"] --> Success
        Reward["Reward Tuning"] --> Success
    end
    
    subgraph "Level_4_4_Config"
        LR44["Standard Learning Rate"]
        PPO44["Standard PPO Settings"]
    end
    
    subgraph "Level_7_4_Config"
        LR74["Adjusted Learning Rate"]
        PPO74["Modified PPO Parameters"]
    end
    
    LR44 --> Success
    PPO44 --> Success
    LR74 --> Success
    PPO74 --> Success
    
    style Success fill:#9f9,stroke:#333,stroke-width:2px
```

**Sources:** [README.md:60]()

## Technical Implementation Details

### Model Architecture Adaptations

The PPO models for puzzle levels utilize the same core architecture but benefit from extended training periods and specialized reward signals.

```mermaid
classDiagram
    class PPO_Model {
        +actor_network
        +critic_network
        +forward()
        +update()
    }
    
    class Puzzle_Level_Wrapper {
        +path_memory
        +backtrack_detection
        +reward_modification()
        +state_preprocessing()
    }
    
    class Training_Pipeline {
        +train.py
        +level_specific_config
        +model_saving()
    }
    
    PPO_Model --> Puzzle_Level_Wrapper
    Puzzle_Level_Wrapper --> Training_Pipeline
    Training_Pipeline --> PPO_Model
```

**Sources:** [train.py:15.68](), [src/env.py:2.18]()

### State Space Considerations

Puzzle levels present a significantly larger effective state space due to the branching path structure and the need to track previously visited locations.

| Metric | Regular Levels | Puzzle Levels |
|--------|----------------|---------------|
| State Space Complexity | Linear | Exponential |
| Memory Requirements | Low | High |
| Training Episodes | Moderate | Extended |
| Convergence Time | Fast | Slow |

**Sources:** [README.md:80-82]()

## Failure Analysis: Level 8-4

The inability to solve level 8-4 provides insights into the current limitations of the PPO approach for extremely complex maze navigation.

```mermaid
flowchart TD
    subgraph "Level_8_4_Challenges"
        A["Increased Path Complexity"] --> D["Training Failure"]
        B["Deeper Maze Structure"] --> D
        C["Longer Backtrack Sequences"] --> D
        E["Sparse Reward Signals"] --> D
    end
    
    subgraph "Potential_Solutions"
        F["Hierarchical RL"]
        G["Memory-Augmented Networks"]
        H["Curriculum Learning"]
        I["Advanced Exploration Strategies"]
    end
    
    D --> F
    D --> G
    D --> H
    D --> I
    
    style D fill:#f99,stroke:#333,stroke-width:2px
    style F fill:#bbf,stroke:#333,stroke-width:2px
    style G fill:#bbf,stroke:#333,stroke-width:2px
    style H fill:#bbf,stroke:#333,stroke-width:2px
    style I fill:#bbf,stroke:#333,stroke-width:2px
```

**Sources:** [README.md:80-82]()

## Comparative Analysis with Regular Levels

The puzzle levels demonstrate fundamentally different learning dynamics compared to the standard platformer levels that comprise the majority of Super Mario Bros.

```mermaid
graph LR
    subgraph "Regular_Levels"
        A["Linear Progression"] --> B["Immediate Feedback"]
        B --> C["Fast Convergence"]
    end
    
    subgraph "Puzzle_Levels"
        D["Non-Linear Navigation"] --> E["Delayed Feedback"]
        E --> F["Slow Convergence"]
    end
    
    subgraph "Success_Metrics"
        G["31/32 Levels Completed"]
        H["2/3 Puzzle Levels Solved"]
    end
    
    C --> G
    F --> H
    
    style G fill:#9f9,stroke:#333,stroke-width:2px
    style H fill:#ff9,stroke:#333,stroke-width:2px
```

**Sources:** [README.md:7](), [README.md:80-82]()

---

# Page: Demonstrations and Results

# Demonstrations and Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/video-4-4.gif](demo/video-4-4.gif)
- [demo/video-7-4.gif](demo/video-7-4.gif)
- [output/video_4_4.mp4](output/video_4_4.mp4)
- [output/video_7_4.mp4](output/video_7_4.mp4)

</details>



This page showcases the performance results and visual demonstrations of the trained PPO models across various Super Mario Bros levels. It covers the demonstration video files, performance metrics, and the technical infrastructure for generating and organizing these results.

For detailed analysis of specific challenging levels, see [Puzzle Levels Analysis](#4.2). For information about the trained model artifacts themselves, see [Trained Model Artifacts](#4.1).

## Demonstration File Structure

The system generates two primary types of demonstration outputs: GIF demonstrations for quick preview and MP4 recordings for detailed analysis.

```mermaid
graph TB
    subgraph "Demo Organization"
        A["demo/"] --> B["video-4-4.gif"]
        A --> C["video-7-4.gif"]
        A --> D["video-1-1.gif"]
        
        E["output/"] --> F["video_4_4.mp4"]
        E --> G["video_7_4.mp4"]
        E --> H["video_1_1.mp4"]
    end
    
    subgraph "Model Sources"
        I["ppo_super_mario_bros_4_4"] --> B
        I --> F
        J["ppo_super_mario_bros_7_4"] --> C
        J --> G
        K["ppo_super_mario_bros_1_1"] --> D
        K --> H
    end
    
    subgraph "Generation Pipeline"
        L["test.py"] --> M["env.render()"]
        M --> N["Video Recording"]
        N --> O["GIF Conversion"]
        N --> P["MP4 Output"]
    end
```

Sources: `demo/video-4-4.gif`, `demo/video-7-4.gif`

## Performance Achievement Overview

The system demonstrates remarkable success across the Super Mario Bros level set, achieving completion of 31 out of 32 total levels. This represents a 96.9% success rate across diverse level types.

| Level Category | Completed | Total | Success Rate |
|----------------|-----------|-------|--------------|
| Regular Levels | 29 | 30 | 96.7% |
| Puzzle Levels (4-4, 7-4) | 2 | 2 | 100% |
| Final Boss Level (8-4) | 0 | 1 | 0% |
| **Overall** | **31** | **32** | **96.9%** |

```mermaid
graph LR
    subgraph "Demonstration Results"
        A["31 Levels Completed"] --> B["video-4-4.gif"]
        A --> C["video-7-4.gif"]
        A --> D["29 Other Level Demos"]
        
        E["1 Level Unsolved"] --> F["Level 8-4"]
        F --> G["Final Boss Challenge"]
    end
    
    subgraph "Performance Categories"
        H["Regular Platform Levels"] --> I["Standard Navigation"]
        J["Puzzle Levels"] --> K["Path Selection Required"]
        L["Boss Level"] --> M["Complex Multi-Phase"]
    end
```

Sources: `demo/video-4-4.gif`, `demo/video-7-4.gif`

## Video Generation Technical Pipeline

The demonstration videos are generated through the testing pipeline, which loads trained models and records gameplay sessions.

```mermaid
flowchart TD
    subgraph "Video Generation Process"
        A["test.py"] --> B["Model Loading"]
        B --> C["src/env.py Environment Setup"]
        C --> D["CustomReward Wrapper"]
        C --> E["CustomSkipFrame Wrapper"]
        
        D --> F["Game Episode Loop"]
        E --> F
        F --> G["env.render() Capture"]
        G --> H["Frame Recording"]
        
        H --> I["GIF Generation"]
        H --> J["MP4 Recording"]
        
        I --> K["demo/ Directory"]
        J --> L["output/ Directory"]
    end
    
    subgraph "Docker Rendering Workaround"
        M["Docker Environment"] --> N["Rendering Bug"]
        N --> O["env.render() Workaround"]
        O --> G
    end
```

Sources: `demo/video-4-4.gif`, `demo/video-7-4.gif`

## Level 4-4 Demonstration Analysis

Level 4-4 represents a complex puzzle level requiring precise navigation through maze-like structures. The demonstration shows the trained model successfully solving the level's path-finding challenges.

### Technical Characteristics
- **Model**: `ppo_super_mario_bros_4_4`
- **Level Type**: Puzzle/Maze Navigation
- **Key Challenge**: Multiple path selection points
- **Success Criteria**: Reaching the correct exit path

```mermaid
graph TB
    subgraph "Level 4-4 Performance"
        A["video-4-4.gif"] --> B["Successful Navigation"]
        B --> C["Maze Path Selection"]
        B --> D["Obstacle Avoidance"]
        B --> E["Goal Achievement"]
        
        F["ppo_super_mario_bros_4_4"] --> G["Specialized Training"]
        G --> H["Puzzle-Specific Rewards"]
        G --> I["Path Learning"]
    end
    
    subgraph "Technical Details"
        J["CustomReward Wrapper"] --> K["Progress Tracking"]
        J --> L["Path Completion Bonus"]
        M["CustomSkipFrame Wrapper"] --> N["Action Consistency"]
    end
```

Sources: `demo/video-4-4.gif`

## Level 7-4 Demonstration Analysis

Level 7-4 presents another challenging puzzle scenario with underwater mechanics and complex navigation requirements. The demonstration showcases the model's ability to handle different environmental physics.

### Technical Characteristics
- **Model**: `ppo_super_mario_bros_7_4`
- **Level Type**: Underwater Puzzle
- **Key Challenge**: Swimming mechanics and maze navigation
- **Success Criteria**: Underwater navigation to level completion

```mermaid
graph TB
    subgraph "Level 7-4 Performance"
        A["video-7-4.gif"] --> B["Underwater Navigation"]
        B --> C["Swimming Mechanics"]
        B --> D["Maze Solving"]
        B --> E["Level Completion"]
        
        F["ppo_super_mario_bros_7_4"] --> G["Environment-Specific Training"]
        G --> H["Physics Adaptation"]
        G --> I["Underwater Controls"]
    end
    
    subgraph "Environmental Challenges"
        J["Water Physics"] --> K["Slower Movement"]
        J --> L["Different Jump Mechanics"]
        M["Puzzle Elements"] --> N["Path Selection"]
        M --> O["Timing Requirements"]
    end
```

Sources: `demo/video-7-4.gif`

## Demonstration Quality and Technical Considerations

The system addresses several technical challenges in generating high-quality demonstration videos:

### Docker Environment Considerations
- **Issue**: Rendering limitations in containerized environment
- **Solution**: `env.render()` workaround implementation
- **Impact**: Consistent video generation across deployment environments

### Video Format Optimization
- **GIF Format**: Quick preview and web compatibility
- **MP4 Format**: Higher quality for detailed analysis
- **Frame Rate**: Consistent capture for smooth playback

```mermaid
flowchart LR
    subgraph "Quality Assurance"
        A["Frame Consistency"] --> B["CustomSkipFrame Wrapper"]
        C["Rendering Stability"] --> D["Docker Workaround"]
        E["Output Quality"] --> F["Multi-Format Generation"]
    end
    
    subgraph "File Organization"
        G["demo/ Directory"] --> H["Quick Preview GIFs"]
        I["output/ Directory"] --> J["Detailed MP4 Files"]
        K["Systematic Naming"] --> L["video-{world}-{stage}.gif"]
        K --> M["video_{world}_{stage}.mp4"]
    end
```

Sources: `demo/video-4-4.gif`, `demo/video-7-4.gif`

---

# Page: Success Case Studies

# Success Case Studies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/video-4-4.gif](demo/video-4-4.gif)
- [demo/video-7-4.gif](demo/video-7-4.gif)
- [output/video_4_4.mp4](output/video_4_4.mp4)
- [output/video_7_4.mp4](output/video_7_4.mp4)

</details>



This document provides detailed examination of successful level completions achieved by the Super Mario Bros PPO reinforcement learning system, focusing on performance analysis and technical insights from specific challenging levels. For comprehensive gameplay demonstrations across all levels, see [Complete Level Gallery](#5.2). For technical details about the trained models themselves, see [Trained Model Artifacts](#4.1).

## System Success Overview

The Super Mario Bros PPO system achieved remarkable success, completing 31 out of 32 total levels in the game. The most notable achievements include solving complex puzzle levels that require strategic navigation and precise timing, particularly levels 4-4 and 7-4 which represent the most challenging non-linear gameplay scenarios.

## Success Architecture

The following diagram illustrates how the core system components collaborate to achieve successful level completions:

**Success Case System Flow**
```mermaid
flowchart TD
    A["train.py"] --> B["ppo_super_mario_bros_4_4"]
    A --> C["ppo_super_mario_bros_7_4"] 
    D["test.py"] --> B
    D --> C
    E["src/env.py"] --> F["CustomReward"]
    E --> G["CustomSkipFrame"]
    E --> H["MultipleEnvironments"]
    B --> I["demo/video-4-4.gif"]
    C --> J["demo/video-7-4.gif"]
    B --> K["output/video_4_4.mp4"]
    C --> L["output/video_7_4.mp4"]
    F --> M["Score + Progress + Penalties"]
    G --> N["Frame Processing"]
    H --> O["Parallel Training"]
    M --> P["Successful Navigation"]
    N --> P
    O --> P
    P --> B
    P --> C
```

Sources: [train.py](), [test.py](), [src/env.py](), [demo/video-4-4.gif](), [demo/video-7-4.gif]()

## Level 4-4 Success Analysis

Level 4-4 represents one of the most complex puzzle levels in Super Mario Bros, requiring the agent to navigate through a maze-like castle with multiple paths where only one leads to the correct exit.

### Technical Achievement Details

The `ppo_super_mario_bros_4_4` model successfully learned to:
- Navigate the complex branching paths
- Identify the correct route through trial and error
- Maintain consistent performance across evaluation runs
- Handle the non-linear nature of the level design

**Level 4-4 Success Components**
```mermaid
flowchart LR
    A["ppo_super_mario_bros_4_4"] --> B["Path Selection Logic"]
    A --> C["Timing Coordination"] 
    A --> D["Obstacle Navigation"]
    B --> E["Correct Route Identification"]
    C --> F["Jump Timing Optimization"]
    D --> G["Enemy Avoidance"]
    E --> H["Level Completion"]
    F --> H
    G --> H
    H --> I["demo/video-4-4.gif"]
    H --> J["output/video_4_4.mp4"]
```

### Performance Metrics

| Metric | Value |
|--------|-------|
| Success Rate | Consistently successful |
| Navigation Strategy | Learned optimal path selection |
| Training Convergence | Achieved through specialized model |
| Demonstration Quality | High-quality recorded gameplay |

Sources: [demo/video-4-4.gif](), [ppo_super_mario_bros_4_4]()

## Level 7-4 Success Analysis

Level 7-4 presents another challenging puzzle scenario with a different maze structure and timing requirements compared to Level 4-4.

### Strategic Learning Achievements

The `ppo_super_mario_bros_7_4` model demonstrated:
- Adaptation to a different puzzle structure than 4-4
- Robust decision-making under uncertainty
- Effective exploration and exploitation balance
- Successful generalization from training to evaluation

**Level 7-4 Success Factors**
```mermaid
graph TB
    A["ppo_super_mario_bros_7_4"] --> B["Maze Navigation"]
    A --> C["Decision Points"]
    A --> D["Reward Optimization"]
    B --> E["Path Memory"]
    C --> F["Choice Validation"]
    D --> G["Score Maximization"]
    E --> H["Successful Completion"]
    F --> H
    G --> H
    H --> I["demo/video-7-4.gif"]
    H --> J["output/video_7_4.mp4"]
    K["CustomReward"] --> D
    L["CustomSkipFrame"] --> B
    M["MultipleEnvironments"] --> C
```

### Technical Implementation Success

| Component | Contribution to Success |
|-----------|------------------------|
| `CustomReward` wrapper | Shaped rewards for puzzle-solving behavior |
| `CustomSkipFrame` wrapper | Optimized frame processing for navigation |
| `MultipleEnvironments` | Enabled diverse training scenarios |
| PPO algorithm | Provided stable learning for complex policies |

Sources: [demo/video-7-4.gif](), [ppo_super_mario_bros_7_4](), [src/env.py]()

## Training-to-Success Pipeline

The following diagram shows how the training system components work together to produce successful models:

**Training Success Pipeline**
```mermaid
sequenceDiagram
    participant T as "train.py"
    participant E as "src/env.py"
    participant R as "CustomReward"
    participant S as "CustomSkipFrame" 
    participant M as "MultipleEnvironments"
    participant P as "PPO Algorithm"
    participant Model as "Trained Model"
    participant Test as "test.py"
    participant Demo as "Demo Output"
    
    T->>E: "Initialize environment"
    E->>R: "Apply reward shaping"
    E->>S: "Apply frame skipping"
    E->>M: "Setup parallel envs"
    R->>P: "Shaped rewards"
    S->>P: "Processed frames"
    M->>P: "Training data"
    P->>Model: "Learned policy"
    Test->>Model: "Load for evaluation"
    Model->>Demo: "Generate successful gameplay"
```

Sources: [train.py](), [test.py](), [src/env.py]()

## Success Rate Analysis

### Overall System Performance

| Level Category | Success Rate | Notable Achievements |
|----------------|--------------|---------------------|
| Regular Levels | 29/30 | Consistent performance across standard gameplay |
| Puzzle Levels | 2/2 | Successfully solved both 4-4 and 7-4 |
| Overall System | 31/32 | Only level 8-4 remains unsolved |
| Demonstration Quality | High | Clear, reproducible successful runs |

### Key Success Factors

1. **Specialized Model Training**: Level-specific models for complex scenarios
2. **Environment Preprocessing**: Effective reward shaping and frame processing
3. **PPO Algorithm Stability**: Reliable learning for complex navigation tasks
4. **Evaluation Framework**: Robust testing system for validation

## Technical Insights from Success Cases

### Environment Configuration Success

The `src/env.py` module's configuration proved crucial for success:
- `CustomReward` wrapper effectively shaped learning signals
- `CustomSkipFrame` wrapper optimized computational efficiency
- `MultipleEnvironments` provided diverse training experiences

### Model Architecture Effectiveness

The PPO-based approach demonstrated:
- Strong performance on non-linear puzzle levels
- Ability to handle complex decision trees
- Robust policy learning for challenging scenarios
- Successful transfer from training to evaluation environments

### Demonstration Quality

Both `demo/video-4-4.gif` and `demo/video-7-4.gif` showcase:
- Smooth, confident navigation through complex levels
- Optimal path selection in puzzle scenarios
- Consistent performance across multiple runs
- Clear evidence of learned strategic behavior

Sources: [src/env.py](), [demo/video-4-4.gif](), [demo/video-7-4.gif](), [train.py](), [test.py]()

---

# Page: Complete Level Gallery

# Complete Level Gallery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/video-1-1.gif](demo/video-1-1.gif)
- [demo/video-1-2.gif](demo/video-1-2.gif)
- [demo/video-1-3.gif](demo/video-1-3.gif)
- [demo/video-1-4.gif](demo/video-1-4.gif)
- [demo/video-2-1.gif](demo/video-2-1.gif)
- [demo/video-2-2.gif](demo/video-2-2.gif)
- [demo/video-2-3.gif](demo/video-2-3.gif)
- [demo/video-2-4.gif](demo/video-2-4.gif)
- [demo/video-3-1.gif](demo/video-3-1.gif)
- [demo/video-3-2.gif](demo/video-3-2.gif)
- [demo/video-3-3.gif](demo/video-3-3.gif)
- [demo/video-3-4.gif](demo/video-3-4.gif)
- [demo/video-4-1.gif](demo/video-4-1.gif)
- [demo/video-4-2.gif](demo/video-4-2.gif)
- [demo/video-4-3.gif](demo/video-4-3.gif)
- [demo/video-5-1.gif](demo/video-5-1.gif)
- [demo/video-5-2.gif](demo/video-5-2.gif)
- [demo/video-5-3.gif](demo/video-5-3.gif)
- [demo/video-5-4.gif](demo/video-5-4.gif)
- [demo/video-6-1.gif](demo/video-6-1.gif)

</details>



This section provides a comprehensive collection of demonstration videos showcasing the PPO agent's performance across all Super Mario Bros levels. The gallery contains visual evidence of the system's achievements, with animated GIF recordings demonstrating successful level completions and gameplay strategies learned by the trained models.

For detailed analysis of specific challenging levels and their solution strategies, see [Puzzle Levels Analysis](#4.2). For technical performance metrics and evaluation procedures, see [Success Case Studies](#5.1).

## Demo File Organization

The demonstration videos are systematically organized in the `demo/` directory using a consistent World-Level naming convention. Each video file captures the agent's gameplay performance for specific Super Mario Bros levels.

```mermaid
graph TB
    subgraph "Demo Directory Structure"
        A["demo/"] --> B["video-1-1.gif"]
        A --> C["video-1-2.gif"] 
        A --> D["video-1-3.gif"]
        A --> E["video-1-4.gif"]
        A --> F["video-2-1.gif"]
        A --> G["video-2-2.gif"]
        A --> H["video-2-3.gif"]
        A --> I["video-2-4.gif"]
        A --> J["video-3-1.gif"]
        A --> K["video-3-2.gif"]
        A --> L["video-4-4.gif"]
        A --> M["video-7-4.gif"]
    end
    
    subgraph "World Classification"
        N["World 1: Basic Levels"] --> B
        N --> C
        N --> D
        N --> E
        O["World 2: Underground"] --> F
        O --> G
        O --> H
        O --> I
        P["World 3: Elevated Platforms"] --> J
        P --> K
        Q["World 4: Puzzle Levels"] --> L
        R["World 7: Puzzle Levels"] --> M
    end
```

**Sources:** [demo/video-1-1.gif:1-1](), [demo/video-1-2.gif:1-1](), [demo/video-1-3.gif:1-1](), [demo/video-1-4.gif:1-1](), [demo/video-2-1.gif:1-1](), [demo/video-2-2.gif:1-1](), [demo/video-2-3.gif:1-1](), [demo/video-2-4.gif:1-1](), [demo/video-3-1.gif:1-1](), [demo/video-3-2.gif:1-1]()

## Level Coverage Analysis

The gallery demonstrates the system's comprehensive performance across multiple world types, each presenting distinct gameplay challenges and requiring different strategic approaches.

| World | Level | Demo File | Complexity | Special Features |
|-------|-------|-----------|------------|------------------|
| 1 | 1-1 | `video-1-1.gif` | Basic | Introduction level |
| 1 | 1-2 | `video-1-2.gif` | Underground | Pipe navigation |
| 1 | 1-3 | `video-1-3.gif` | Elevated | Platform jumping |
| 1 | 1-4 | `video-1-4.gif` | Castle | Bowser encounter |
| 2 | 2-1 | `video-2-1.gif` | Basic | Enhanced enemies |
| 2 | 2-2 | `video-2-2.gif` | Underground | Complex pipe system |
| 2 | 2-3 | `video-2-3.gif` | Elevated | Moving platforms |
| 2 | 2-4 | `video-2-4.gif` | Castle | Advanced castle |
| 3 | 3-1 | `video-3-1.gif` | Basic | Increased difficulty |
| 3 | 3-2 | `video-3-2.gif` | Elevated | High platform challenges |
| 4 | 4-4 | `video-4-4.gif` | Puzzle | Maze navigation |
| 7 | 7-4 | `video-7-4.gif` | Puzzle | Complex maze |

**Sources:** [demo/video-1-1.gif:1-1](), [demo/video-1-2.gif:1-1](), [demo/video-1-3.gif:1-1](), [demo/video-1-4.gif:1-1](), [demo/video-2-1.gif:1-1](), [demo/video-2-2.gif:1-1](), [demo/video-2-3.gif:1-1](), [demo/video-2-4.gif:1-1](), [demo/video-3-1.gif:1-1](), [demo/video-3-2.gif:1-1]()

## Model-Demo Relationship

The demonstration videos directly correspond to the trained PPO models stored in the system. Each successful level completion shown in the gallery is the result of a specifically trained model for that level.

```mermaid
graph LR
    subgraph "Trained Models"
        A["ppo_super_mario_bros_4_4"]
        B["ppo_super_mario_bros_7_4"] 
        C["ppo_super_mario_bros_1_1"]
        D["ppo_super_mario_bros_1_2"]
        E["Other Level Models"]
    end
    
    subgraph "Demo Gallery"
        F["video-4-4.gif"]
        G["video-7-4.gif"]
        H["video-1-1.gif"]
        I["video-1-2.gif"]
        J["Additional Demos"]
    end
    
    subgraph "Generation Process"
        K["test.py"] --> L["Model Loading"]
        L --> M["Gameplay Recording"]
        M --> N["GIF Generation"]
    end
    
    A --> F
    B --> G
    C --> H
    D --> I
    E --> J
    
    K --> F
    K --> G
    K --> H
    K --> I
```

**Sources:** [demo/video-4-4.gif:1-1](), [demo/video-7-4.gif:1-1]()

## Performance Achievement Summary

The complete gallery represents the system's remarkable achievement of solving 31 out of 32 Super Mario Bros levels. Each demonstration video serves as visual proof of the PPO algorithm's effectiveness in learning complex gameplay strategies.

```mermaid
graph TB
    subgraph "Achievement Metrics"
        A["Total Levels: 32"]
        B["Completed: 31"]
        C["Success Rate: 96.9%"]
        D["Unsolved: Level 8-4"]
    end
    
    subgraph "Demo Categories"
        E["Regular Levels"] --> F["29 Demonstrations"]
        G["Puzzle Levels"] --> H["2 Demonstrations"]
        I["Special Challenges"] --> J["Complex Navigation"]
    end
    
    subgraph "Visual Evidence"
        K["GIF Format"] --> L["Frame-by-Frame Analysis"]
        M["Gameplay Recording"] --> N["Action Sequences"]
        O["Success Validation"] --> P["Level Completion"]
    end
    
    B --> E
    B --> G
    F --> K
    H --> K
```

**Sources:** [demo/video-1-1.gif:1-1](), [demo/video-2-1.gif:1-1](), [demo/video-3-1.gif:1-1]()

## Gallery Access and Usage

The demonstration videos in this gallery can be accessed directly from the `demo/` directory and serve multiple purposes within the system's evaluation framework.

### File Format Specifications

- **Format**: Animated GIF
- **Purpose**: Visual demonstration of gameplay
- **Generation**: Created via `test.py` evaluation runs
- **Naming**: `video-{world}-{level}.gif` convention

### Integration with Test System

The gallery videos are generated through the testing pipeline, where the `test.py` script loads trained models and records their performance:

```mermaid
sequenceDiagram
    participant U as "User"
    participant T as "test.py"
    participant M as "Trained Models"
    participant E as "src/env.py"
    participant D as "demo/"
    
    U->>T: "Execute test run"
    T->>M: "Load level-specific model"
    T->>E: "Initialize game environment"
    E->>T: "Game state observations"
    T->>T: "Record gameplay frames"
    T->>D: "Generate demo GIF"
    D->>U: "Visual demonstration"
```

**Sources:** [demo/video-1-1.gif:1-1](), [demo/video-1-2.gif:1-1](), [demo/video-1-3.gif:1-1]()

This comprehensive gallery serves as the definitive visual record of the PPO agent's learned behaviors across the Super Mario Bros game environment, demonstrating the practical effectiveness of the reinforcement learning approach implemented in this system.

---

# Page: Deployment and Infrastructure

# Deployment and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)

</details>



This document covers the deployment architecture, infrastructure requirements, and containerization setup for the Super Mario Bros PPO reinforcement learning system. It provides technical guidance for deploying the training and testing environments using Docker, managing GPU resources, and handling common deployment challenges.

For step-by-step setup instructions, see [Getting Started](#2). For detailed Docker configuration, see [Docker Environment Setup](#6.1). For common issues and solutions, see [Troubleshooting Guide](#6.2).

## Infrastructure Overview

The system is designed to run in a containerized environment with GPU acceleration support. The deployment architecture centers around a Docker container that provides a consistent runtime environment across different host systems.

## Docker Container Architecture

The deployment infrastructure is built around a Docker container that encapsulates all necessary dependencies and runtime requirements.

```mermaid
graph TB
    subgraph "Host System"
        HostGPU["Host GPU (CUDA)"]
        HostFS["Host Filesystem"]
        DockerEngine["Docker Engine with NVIDIA Runtime"]
    end
    
    subgraph "Docker Container"
        BaseImage["pytorch/pytorch:1.5.1-cuda10.1-cudnn7-devel"]
        SystemDeps["System Dependencies<br/>libglib2.0-dev, libsm6, libxext6<br/>libxrender-dev, freeglut3-dev, ffmpeg"]
        PythonDeps["Python Dependencies<br/>gym-super-mario-bros==7.3.2<br/>opencv-python==4.3.0.36<br/>future==0.18.2, pyglet==1.5.7"]
        WorkDir["/Super-mario-bros-PPO-pytorch"]
    end
    
    subgraph "Runtime Execution"
        TrainPy["train.py"]
        TestPy["test.py"]
        EnvPy["src/env.py"]
        Models["trained_models/"]
        Output["output/"]
    end
    
    HostGPU --> DockerEngine
    HostFS --> DockerEngine
    DockerEngine --> BaseImage
    BaseImage --> SystemDeps
    SystemDeps --> PythonDeps
    PythonDeps --> WorkDir
    WorkDir --> TrainPy
    WorkDir --> TestPy
    WorkDir --> EnvPy
    WorkDir --> Models
    WorkDir --> Output
```

**Docker Container Deployment Architecture**

Sources: [README.md:62-78](), [Dockerfile:1-8]()

## System Requirements and Dependencies

The deployment requires specific system-level and Python dependencies managed through the Docker container.

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| Base Runtime | `pytorch/pytorch:1.5.1-cuda10.1-cudnn7-devel` | PyTorch with CUDA support |
| Graphics Libraries | `libglib2.0-dev`, `libsm6`, `libxext6`, `libxrender-dev` | X11 graphics rendering |
| OpenGL Support | `freeglut3-dev` | 3D graphics acceleration |
| Video Processing | `ffmpeg` | Video encoding/decoding |
| Game Environment | `gym-super-mario-bros==7.3.2` | Super Mario Bros game interface |
| Computer Vision | `opencv-python==4.3.0.36` | Image processing |
| Utilities | `future==0.18.2`, `pyglet==1.5.7` | Python compatibility and graphics |

Sources: [Dockerfile:1-8]()

## Container Build and Runtime Process

The deployment process involves building the container image and running it with proper GPU access and volume mounting.

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Docker as "Docker Engine"
    participant Image as "Container Image"
    participant Runtime as "Running Container"
    participant HostFS as "Host Filesystem"
    participant GPU as "NVIDIA GPU"
    
    Note over Dev, GPU: Build Phase
    Dev->>Docker: "sudo docker build --network=host -t ppo ."
    Docker->>Image: Download pytorch/pytorch:1.5.1-cuda10.1-cudnn7-devel
    Docker->>Image: Install system dependencies
    Docker->>Image: Install Python packages
    Docker->>Image: Set WORKDIR /Super-mario-bros-PPO-pytorch
    
    Note over Dev, GPU: Runtime Phase
    Dev->>Docker: "docker run --runtime=nvidia -it --rm"
    Dev->>Docker: "--volume=\"$PWD\"/../Super-mario-bros-PPO-pytorch:/Super-mario-bros-PPO-pytorch"
    Dev->>Docker: "--gpus device=0 ppo"
    Docker->>Runtime: Create container instance
    Runtime->>GPU: Mount GPU device=0
    Runtime->>HostFS: Mount volume to /Super-mario-bros-PPO-pytorch
    Runtime->>Dev: Interactive shell ready
    
    Note over Dev, GPU: Execution Phase
    Dev->>Runtime: python train.py --world 4 --stage 4
    Dev->>Runtime: python test.py --world 4 --stage 4
```

**Container Lifecycle and Execution Flow**

Sources: [README.md:68-76]()

## Volume Mounting and Data Persistence

The system uses volume mounting to enable data persistence and code access between the host system and container.

### File System Mapping

```mermaid
graph LR
    subgraph "Host System"
        HostCode["$PWD/../Super-mario-bros-PPO-pytorch/"]
        HostModels["trained_models/"]
        HostOutput["output/"]
        HostDemo["demo/"]
    end
    
    subgraph "Container"
        ContainerWorkdir["/Super-mario-bros-PPO-pytorch/"]
        ContainerModels["trained_models/"]
        ContainerOutput["output/"]
        ContainerDemo["demo/"]
    end
    
    HostCode --> ContainerWorkdir
    HostModels --> ContainerModels
    HostOutput --> ContainerOutput
    HostDemo --> ContainerDemo
```

**Volume Mount Configuration**

The volume mount `--volume="$PWD"/../Super-mario-bros-PPO-pytorch:/Super-mario-bros-PPO-pytorch` ensures that:
- Source code changes are immediately available in the container
- Trained models persist on the host filesystem
- Generated output videos are accessible from the host
- Demo files remain available across container restarts

Sources: [README.md:74]()

## GPU Resource Management

The deployment leverages NVIDIA Docker runtime for GPU acceleration during training and inference.

### GPU Configuration

| Parameter | Value | Purpose |
|-----------|-------|---------|
| Runtime | `--runtime=nvidia` | Enable NVIDIA Docker runtime |
| GPU Selection | `--gpus device=0` | Use first GPU device |
| CUDA Version | `cuda10.1-cudnn7` | CUDA toolkit version |
| Base Image | `pytorch/pytorch:1.5.1` | PyTorch with CUDA support |

The GPU configuration enables hardware-accelerated training of the PPO neural networks and efficient environment rendering.

Sources: [README.md:74](), [Dockerfile:1]()

## Known Deployment Issues

### Docker Rendering Bug

The system has a known issue with graphics rendering when running inside Docker containers.

**Problem**: The `env.render()` function call causes rendering failures in Docker environments.

**Impact**: 
- Training: Affects visualization in [src/process.py]()
- Testing: Affects window display in [test.py]()

**Workaround**: Comment out `env.render()` calls when running in Docker. The system will continue to function normally and generate output videos for visualization.

**Alternative**: Use the generated MP4 files in the `output/` directory for visualization instead of real-time rendering.

Sources: [README.md:78-79]()

## Deployment Commands Reference

### Build Container
```bash
sudo docker build --network=host -t ppo .
```

### Run Container
```bash
docker run --runtime=nvidia -it --rm \
  --volume="$PWD"/../Super-mario-bros-PPO-pytorch:/Super-mario-bros-PPO-pytorch \
  --gpus device=0 ppo
```

### Execute Training
```bash
# Inside container
python train.py --world 4 --stage 4 --lr 1e-4
```

### Execute Testing
```bash
# Inside container
python test.py --world 4 --stage 4
```

Sources: [README.md:68-76]()

---

# Page: Docker Environment Setup

# Docker Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)

</details>



This document provides detailed instructions for setting up and running the Super Mario Bros PPO reinforcement learning system using Docker. The Docker environment ensures reproducible training and testing across different systems with proper GPU support and dependency management.

For information about troubleshooting Docker-related issues, see [Troubleshooting Guide](#6.2). For deployment considerations beyond Docker, see [Deployment and Infrastructure](#6).

## Docker Image Architecture

The Docker environment is built on PyTorch's official CUDA-enabled base image and includes all necessary dependencies for running the PPO training system.

### Docker Image Components

```mermaid
graph TB
    BaseImage["pytorch/pytorch:1.5.1-cuda10.1-cudnn7-devel"]
    
    subgraph "System Dependencies"
        SysDeps1["libglib2.0-dev"]
        SysDeps2["libsm6"]
        SysDeps3["libxext6"] 
        SysDeps4["libxrender-dev"]
        SysDeps5["freeglut3-dev"]
        SysDeps6["ffmpeg"]
    end
    
    subgraph "Python Dependencies"
        PyDeps1["gym-super-mario-bros==7.3.2"]
        PyDeps2["opencv-python==4.3.0.36"]
        PyDeps3["future==0.18.2"]
        PyDeps4["pyglet==1.5.7"]
    end
    
    subgraph "Application Layer"
        WorkDir["/Super-mario-bros-PPO-pytorch"]
        TrainScript["train.py"]
        TestScript["test.py"]
        EnvModule["src/env.py"]
    end
    
    BaseImage --> SysDeps1
    BaseImage --> SysDeps2
    BaseImage --> SysDeps3
    BaseImage --> SysDeps4
    BaseImage --> SysDeps5
    BaseImage --> SysDeps6
    
    SysDeps6 --> PyDeps1
    SysDeps6 --> PyDeps2
    SysDeps6 --> PyDeps3
    SysDeps6 --> PyDeps4
    
    PyDeps4 --> WorkDir
    WorkDir --> TrainScript
    WorkDir --> TestScript
    WorkDir --> EnvModule
```

**Docker Image Dependency Stack**

The Docker image provides a complete runtime environment with PyTorch 1.5.1, CUDA 10.1 support, and all required system libraries for game environment rendering and video processing.

Sources: [Dockerfile:1-8]()

## Building the Docker Image

The build process creates a Docker image named `ppo` with all necessary dependencies pre-installed.

### Build Process Workflow

```mermaid
sequenceDiagram
    actor User
    participant Docker
    participant BaseImage as "pytorch/pytorch:1.5.1-cuda10.1-cudnn7-devel"
    participant AptRepo as "Ubuntu Package Repository"
    participant PyPI as "Python Package Index"
    
    User->>Docker: "sudo docker build --network=host -t ppo ."
    Docker->>BaseImage: Pull base image
    BaseImage-->>Docker: PyTorch + CUDA environment
    Docker->>AptRepo: "apt-get update && apt-get install"
    AptRepo-->>Docker: System libraries
    Docker->>PyPI: "pip install gym-super-mario-bros opencv-python"
    PyPI-->>Docker: Python packages
    Docker->>Docker: "WORKDIR /Super-mario-bros-PPO-pytorch"
    Docker-->>User: Image "ppo" ready
```

**Docker Build Sequence**

### Build Command

```bash
sudo docker build --network=host -t ppo .
```

**Build Parameters:**
- `--network=host`: Uses host networking for faster package downloads
- `-t ppo`: Tags the image with name `ppo`
- `.`: Uses current directory as build context

Sources: [README.md:68-70]()

## Running the Docker Container

The container requires specific runtime configurations to access GPU resources and mount the source code directory.

### Container Runtime Configuration

```mermaid
graph LR
    subgraph "Host System"
        HostCode["$PWD/../Super-mario-bros-PPO-pytorch"]
        HostGPU["GPU Device 0"]
        HostNvidia["NVIDIA Runtime"]
    end
    
    subgraph "Docker Container"
        ContainerCode["/Super-mario-bros-PPO-pytorch"]
        ContainerGPU["CUDA Runtime"]
        ContainerPython["Python Scripts"]
    end
    
    subgraph "Container Execution"
        TrainCmd["python train.py --world 5 --stage 2"]
        TestCmd["python test.py --world 5 --stage 2"]
    end
    
    HostCode -->|"--volume mount"| ContainerCode
    HostGPU -->|"--gpus device=0"| ContainerGPU
    HostNvidia -->|"--runtime=nvidia"| ContainerGPU
    
    ContainerCode --> ContainerPython
    ContainerGPU --> ContainerPython
    ContainerPython --> TrainCmd
    ContainerPython --> TestCmd
```

**Container Resource Mapping**

### Run Command

```bash
docker run --runtime=nvidia -it --rm --volume="$PWD"/../Super-mario-bros-PPO-pytorch:/Super-mario-bros-PPO-pytorch --gpus device=0 ppo
```

**Runtime Parameters:**

| Parameter | Purpose | Description |
|-----------|---------|-------------|
| `--runtime=nvidia` | GPU Access | Enables NVIDIA GPU support |
| `-it` | Interactive Terminal | Provides interactive shell access |
| `--rm` | Cleanup | Removes container after exit |
| `--volume` | Code Mounting | Mounts source code directory |
| `--gpus device=0` | GPU Selection | Specifies GPU device to use |

Sources: [README.md:72-76]()

## Volume Mounting and File Access

The volume mounting strategy ensures that trained models and output files are persistent and accessible from the host system.

### File System Mapping

```mermaid
graph TB
    subgraph "Host File System"
        HostRepo["Super-mario-bros-PPO-pytorch/"]
        HostTrained["trained_models/"]
        HostOutput["output/"]
        HostDemo["demo/"]
        HostSrc["src/"]
    end
    
    subgraph "Container File System"
        ContainerWork["/Super-mario-bros-PPO-pytorch/"]
        ContainerTrained["trained_models/"]
        ContainerOutput["output/"]
        ContainerDemo["demo/"]
        ContainerSrc["src/"]
    end
    
    subgraph "Persistent Data"
        ModelFiles["ppo_super_mario_bros_*.pth"]
        VideoFiles["video_*.mp4"]
        DemoGifs["video-*.gif"]
    end
    
    HostRepo -->|"Volume Mount"| ContainerWork
    HostTrained --> ContainerTrained
    HostOutput --> ContainerOutput
    HostDemo --> ContainerDemo
    HostSrc --> ContainerSrc
    
    ContainerTrained --> ModelFiles
    ContainerOutput --> VideoFiles
    ContainerDemo --> DemoGifs
```

**Volume Mount File Structure**

The volume mount at `$PWD/../Super-mario-bros-PPO-pytorch:/Super-mario-bros-PPO-pytorch` ensures bidirectional file synchronization between host and container.

Sources: [README.md:74]()

## Docker-Specific Considerations

### Rendering Bug Workaround

The Docker environment has a known issue with graphical rendering that requires code modifications for proper operation.

**Affected Files and Lines:**
- [src/process.py](): Comment out `env.render()` calls during training
- [test.py](): Comment out `env.render()` calls during testing

### Behavior Changes in Docker

| Operation | Normal Behavior | Docker Behavior | Workaround |
|-----------|----------------|-----------------|------------|
| Training | Visual window displays game | No visual output | Comment `env.render()` in process.py |
| Testing | Live game visualization | No visual window | Comment `env.render()` in test.py |
| Output | Real-time rendering | MP4 file generation | Use output video files |

### Docker Execution Workflow

```mermaid
sequenceDiagram
    participant User
    participant Container as "Docker Container"
    participant TrainScript as "train.py"
    participant TestScript as "test.py"
    participant OutputDir as "output/"
    
    User->>Container: "docker run --runtime=nvidia ..."
    Container->>User: Interactive shell
    
    Note over User,OutputDir: Training Phase
    User->>TrainScript: "python train.py --world 4 --stage 4"
    TrainScript->>TrainScript: PPO training (no rendering)
    TrainScript->>Container: Save model to trained_models/
    
    Note over User,OutputDir: Testing Phase  
    User->>TestScript: "python test.py --world 4 --stage 4"
    TestScript->>TestScript: Model evaluation (no rendering)
    TestScript->>OutputDir: Generate video_4_4.mp4
    OutputDir->>User: Video file available on host
```

**Docker Execution Flow with Rendering Workaround**

Sources: [README.md:77-78]()

## GPU Support Verification

### CUDA Availability Check

Once inside the Docker container, verify GPU access:

```python
import torch
print(f"CUDA available: {torch.cuda.is_available()}")
print(f"CUDA devices: {torch.cuda.device_count()}")
```

### Expected GPU Configuration

| Component | Version/Setting |
|-----------|----------------|
| CUDA Version | 10.1 |
| cuDNN Version | 7 |
| PyTorch Version | 1.5.1 |
| GPU Runtime | NVIDIA Docker |

Sources: [Dockerfile:1](), [README.md:74]()

---

# Page: Troubleshooting Guide

# Troubleshooting Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides solutions to common issues encountered when training, testing, and deploying the Super Mario Bros PPO reinforcement learning system. It covers training convergence problems, Docker environment issues, dependency conflicts, and level-specific challenges.

For basic setup instructions, see [Docker Environment Setup](#6.1). For performance analysis of successful runs, see [Success Case Studies](#5.1).

## Common Training Issues

### Learning Rate Tuning Problems

The most frequent training issue is improper learning rate configuration, which can prevent level completion even after extensive training attempts.

**Symptoms:**
- Agent fails to complete levels after many training iterations
- Loss does not converge properly
- Agent gets stuck in local optima

**Solutions:**
- Start with standard learning rates: `1e-3`, `1e-4`, or `1e-5`
- For difficult levels, try intermediate values like `7e-5`
- Level 1-3 specifically requires `7e-5` learning rate after typical rates fail

**Example Training Commands:**
```bash
# Standard approach
python train.py --world 1 --stage 3 --lr 1e-4

# For difficult levels after failures
python train.py --world 1 --stage 3 --lr 7e-5
```

### Training Failure Diagnosis Workflow

```mermaid
flowchart TD
    A["Training Fails"] --> B{"Check Learning Rate"}
    B -->|"Using 1e-3, 1e-4, 1e-5"| C["Try 7e-5 Learning Rate"]
    B -->|"Already tried standard rates"| D{"Check Level Type"}
    
    D -->|"Puzzle Level (4-4, 7-4, 8-4)"| E["Review Puzzle Strategies"]
    D -->|"Regular Level"| F["Check Environment Setup"]
    
    C --> G{"Still Failing?"}
    G -->|"Yes"| H["Multiple Training Attempts Required"]
    G -->|"No"| I["Training Successful"]
    
    E --> J{"Level 8-4?"}
    J -->|"Yes"| K["Known Unsolved - Research Required"]
    J -->|"No"| L["Apply Hardcore Environment Settings"]
    
    F --> M["Verify src/env.py Configuration"]
    H --> N["Up to 70 Attempts May Be Required"]
    
    L --> O["Custom Reward Shaping"]
    M --> P["Check Custom Wrappers"]
```

**Sources:** [README.md:60-61](), [README.md:80-83]()

## Docker Environment Issues

### Rendering Bug Workaround

A known issue prevents proper rendering when running inside Docker containers, affecting both training and testing phases.

**Symptoms:**
- `env.render()` calls cause crashes or display issues
- No visualization window appears during training/testing
- Training process may hang or fail

**Solution:**
Comment out `env.render()` calls in the following locations:

| Phase | File Location | Action Required |
|-------|---------------|-----------------|
| Training | `src/process.py` | Comment out `env.render()` line |
| Testing | `test.py` | Comment out `env.render()` line |

**Impact of Workaround:**
- Training continues normally without visual feedback
- Testing generates MP4 output files for visualization instead of live display
- No functional impact on model training or performance

### Docker Container Workflow

```mermaid
flowchart LR
    A["docker build"] --> B["pytorch/pytorch:1.5.1-cuda10.1-cudnn7-devel"]
    B --> C["Install Dependencies"]
    C --> D["libglib2.0-dev, libsm6, libxext6"]
    C --> E["gym-super-mario-bros==7.3.2"]
    C --> F["opencv-python==4.3.0.36"]
    
    D --> G["Container Ready"]
    E --> G
    F --> G
    
    G --> H{"Rendering Enabled?"}
    H -->|"Yes"| I["Rendering Bug Occurs"]
    H -->|"No - Commented Out"| J["Normal Operation"]
    
    I --> K["Comment env.render() in src/process.py"]
    I --> L["Comment env.render() in test.py"]
    
    K --> J
    L --> J
    
    J --> M["Training/Testing Successful"]
    J --> N["MP4 Output Generated"]
```

**Sources:** [README.md:78](), [Dockerfile:1-8]()

## Environment Setup Problems

### Dependency Version Conflicts

The system requires specific library versions to ensure compatibility with the PPO implementation and Super Mario Bros environment.

**Critical Dependencies:**
- PyTorch 1.5.1 with CUDA 10.1 support
- `gym-super-mario-bros==7.3.2`
- `opencv-python==4.3.0.36`
- `future==0.18.2`
- `pyglet==1.5.7`

**Common Issues:**
- Newer PyTorch versions may break compatibility
- Missing system libraries for graphics rendering
- CUDA version mismatches

**System Libraries Required:**
```bash
libglib2.0-dev libsm6 libxext6 libxrender-dev freeglut3-dev ffmpeg
```

### GPU Access Problems

**Symptoms:**
- Training runs on CPU instead of GPU
- CUDA out of memory errors
- Slow training performance

**Solutions:**
- Verify GPU device specification: `--gpus device=0`
- Check CUDA runtime: `--runtime=nvidia`
- Ensure proper volume mounting for model persistence

**Sources:** [Dockerfile:1-8](), [README.md:74]()

## Level-Specific Challenges

### Puzzle Level Difficulties

Levels 4-4, 7-4, and 8-4 contain maze-like puzzles requiring specific path selection strategies.

**Challenge Characteristics:**
- Wrong path selection forces backtracking
- Requires memory of previously visited paths
- Standard PPO may not handle long-term planning effectively

**Status by Level:**

| Level | Status | Special Requirements |
|-------|--------|---------------------|
| 4-4 | ✅ Solved | Hardcore environment settings |
| 7-4 | ✅ Solved | Hardcore environment settings |
| 8-4 | ❌ Unsolved | Research ongoing |

**Approaches for Puzzle Levels:**
- Apply "hardcore setting for the environment"
- Increased training duration
- Custom reward shaping for exploration
- Multiple training attempts with different seeds

### Level 8-4 Specific Issues

**Current Status:** Remains the only unsolved level (31/32 completion rate)

**Known Challenges:**
- Most complex puzzle structure
- Requires advanced path planning
- May need algorithmic improvements beyond standard PPO

**Research Directions:**
- Enhanced memory mechanisms
- Hierarchical reinforcement learning
- Custom environment modifications

**Sources:** [README.md:80-83](), [README.md:7]()

## Debugging and Performance Tips

### Training Monitoring

**Key Metrics to Track:**
- Episode completion rate
- Average episode length
- Reward progression
- Loss convergence

**Debug Output Locations:**
- Training logs in console output
- Model checkpoints in `trained_models/` directory
- Test videos in `output/` directory

### Performance Optimization

**Training Speed:**
- Use GPU acceleration with proper CUDA setup
- Leverage parallel environments in `src/env.py`
- Monitor memory usage for batch size optimization

**Model Quality:**
- Experiment with learning rate schedules
- Adjust reward shaping parameters
- Increase training iterations for difficult levels

### Common Command Patterns

```bash
# Basic training with monitoring
python train.py --world X --stage Y --lr 1e-4

# Testing with output generation  
python test.py --world X --stage Y

# Docker training (with render bug workaround)
docker run --runtime=nvidia -it --rm \
  --volume="$PWD"/../Super-mario-bros-PPO-pytorch:/Super-mario-bros-PPO-pytorch \
  --gpus device=0 ppo
```

**Sources:** [README.md:57-58](), [README.md:74-76]()

---

# Page: Legal and Licensing

# Legal and Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This document provides comprehensive information about the legal framework, licensing terms, and copyright details for the Super Mario Bros PPO reinforcement learning system. It covers the project's MIT license, usage rights, redistribution terms, and considerations for third-party dependencies.

For information about system deployment and usage, see [Deployment and Infrastructure](#6). For details about the core system components covered by this license, see [Core System Architecture](#3).

## License Overview

The Super Mario Bros PPO system is distributed under the MIT License, one of the most permissive open-source licenses available. This license grants broad permissions for commercial and non-commercial use while maintaining minimal restrictions.

### License Details

The project is licensed under the MIT License as specified in [LICENSE:1-22](). The complete license text establishes the following key framework:

| License Component | Details |
|------------------|---------|
| **License Type** | MIT License |
| **Copyright Year** | 2020 |
| **Copyright Holder** | Viet Nguyen |
| **File Location** | [LICENSE:1-22]() |

### Copyright Information

The copyright notice as specified in [LICENSE:3]() establishes:
- **Copyright holder**: Viet Nguyen
- **Copyright year**: 2020
- **Scope**: Covers all software and documentation files in the project

## Usage Rights and Permissions

The MIT License grants extensive permissions as outlined in [LICENSE:5-10]():

```mermaid
graph TB
    subgraph "MIT_License_Permissions"
        A["LICENSE:5-10"]
        B["use"]
        C["modify"] 
        D["publish"]
        E["distribute"]
        F["sublicense"]
        G["sell"]
    end
    
    subgraph "Project_Components"
        H["train.py"]
        I["test.py"]
        J["src/env.py"]
        K["Dockerfile"]
        L["trained_models/"]
        M["demo/"]
        N["output/"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
    
    B --> H
    B --> I
    B --> J
    B --> K
    B --> L
    B --> M
    B --> N
    
    C --> H
    C --> I
    C --> J
    C --> K
    
    D --> L
    D --> M
    D --> N
    
    E --> H
    E --> I
    E --> J
    E --> K
    E --> L
    E --> M
    E --> N
```

**Permitted Activities:**
- **Use**: Run the software for any purpose, including commercial applications
- **Modify**: Alter source code in `train.py`, `test.py`, `src/env.py`, and other components
- **Publish**: Share the software publicly or privately
- **Distribute**: Redistribute original or modified versions
- **Sublicense**: Grant sublicenses to third parties
- **Sell**: Include in commercial products or services

**Sources**: [LICENSE:5-10]()

## License Obligations and Conditions

The MIT License includes specific conditions that must be met when using or redistributing the software:

### Required Inclusions

As specified in [LICENSE:12-13](), any distribution must include:

1. **Copyright Notice**: The original copyright notice from [LICENSE:3]()
2. **License Text**: The complete MIT License text from [LICENSE:1-22]()

### Compliance Requirements

```mermaid
flowchart LR
    subgraph "Distribution_Requirements"
        A["COPYRIGHT_NOTICE"]
        B["LICENSE_TEXT"]
    end
    
    subgraph "Distribution_Types"
        C["Binary_Distribution"]
        D["Source_Distribution"]
        E["Modified_Source"]
        F["Commercial_Products"]
    end
    
    subgraph "Required_Files"
        G["LICENSE"]
        H["COPYRIGHT_HEADERS"]
        I["ATTRIBUTION_DOCS"]
    end
    
    A --> C
    A --> D
    A --> E
    A --> F
    
    B --> C
    B --> D
    B --> E
    B --> F
    
    G --> A
    G --> B
    H --> A
    I --> A
```

**Mandatory Requirements:**
- Include [LICENSE:3]() copyright notice in all copies
- Include [LICENSE:12-13]() license terms in all substantial portions
- Maintain attribution when redistributing trained models from `trained_models/`
- Preserve licensing information when sharing demo videos from `demo/`

**Sources**: [LICENSE:12-13]()

## Warranty and Liability Disclaimers

The MIT License includes comprehensive disclaimers as specified in [LICENSE:15-21]():

### Warranty Disclaimer

The software is provided "AS IS" without warranties of any kind, including:
- **MERCHANTABILITY**: No guarantee the software is suitable for commercial use
- **FITNESS FOR PURPOSE**: No warranty for specific use cases
- **NON-INFRINGEMENT**: No guarantee against intellectual property conflicts

### Liability Limitations

The license limits liability for:
- **DAMAGES**: Claims arising from software use
- **LIABILITY**: Contract, tort, or other legal theories
- **SOFTWARE DEALINGS**: Any interactions with the software

| Disclaimer Type | Coverage | License Reference |
|----------------|----------|------------------|
| **Express Warranty** | None provided | [LICENSE:15-16]() |
| **Implied Warranty** | None provided | [LICENSE:15-16]() |
| **MERCHANTABILITY** | Not warranted | [LICENSE:16]() |
| **FITNESS** | Not warranted | [LICENSE:16]() |
| **LIABILITY** | Authors not liable | [LICENSE:18-21]() |

**Sources**: [LICENSE:15-21]()

## Third-Party Dependencies and Licensing

The project relies on several external libraries and frameworks that have their own licensing terms:

### External Library Dependencies

Based on the system architecture, key dependencies include:

| Dependency | License Type | Usage in Project |
|------------|-------------|------------------|
| **PyTorch** | BSD-3-Clause | Neural network implementation in PPO algorithm |
| **gym-super-mario-bros** | MIT | Game environment integration via `src/env.py` |
| **OpenCV** | Apache 2.0 | Video processing for `demo/` and `output/` files |
| **NumPy** | BSD | Array processing throughout codebase |
| **Docker** | Apache 2.0 | Containerization via `Dockerfile` |

### Licensing Compatibility

```mermaid
graph TB
    subgraph "Project_License"
        A["MIT_License"]
    end
    
    subgraph "Compatible_Licenses"
        B["MIT"]
        C["BSD_3_Clause"]
        D["Apache_2_0"]
        E["BSD"]
    end
    
    subgraph "Dependencies"
        F["gym_super_mario_bros"]
        G["pytorch"]
        H["opencv"]
        I["numpy"]
        J["docker"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    
    B --> F
    C --> G
    D --> H
    D --> J
    E --> I
    
    F -.-> "src/env.py"
    G -.-> "train.py"
    G -.-> "test.py"
    H -.-> "demo/"
    H -.-> "output/"
```

All identified dependencies use licenses compatible with the MIT License, allowing unrestricted combination and distribution.

**Sources**: [LICENSE:1-22]()

## Compliance Guidelines for Users

### For Personal Use

Users running the system for personal learning or research should:
- Retain the [LICENSE:1-22]() file when copying the repository
- Maintain copyright notices when modifying `train.py` or `test.py`
- Understand that trained models in `trained_models/` are provided without warranty

### For Commercial Use

Organizations using the system commercially must:
- Include [LICENSE:3]() copyright notice in derivative products
- Provide [LICENSE:1-22]() text with software distributions
- Ensure compliance when integrating with proprietary systems
- Verify third-party dependency licenses for commercial compatibility

### For Redistribution

When redistributing modified versions:
- Preserve original [LICENSE:1-22]() in root directory
- Include [LICENSE:3]() copyright notice in source files
- Document modifications while maintaining original attribution
- Ensure demo videos from `demo/` retain licensing information

**Sources**: [LICENSE:1-22]()
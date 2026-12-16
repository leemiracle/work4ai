<!-- source: DeepWiki mcp.deepwiki.com · repo Luca96/carla-driving-rl-agent · page 5 Development Setup and Dependencies · fetched 2026-12-07 -->

# Development Setup and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [requirements.txt](requirements.txt)

</details>



This page covers the development environment setup, dependency requirements, and project structure for the CARLA driving RL agent system. This includes Python package dependencies, system requirements, and the development workflow setup needed to train and evaluate the PPO-based autonomous driving agent.

For information about the neural network architecture and model components, see [Neural Network Architecture](#2.1). For details about training execution and curriculum stages, see [Training Pipeline and Execution](#3.2).

## System Requirements

The CARLA driving RL agent requires specific software versions and system capabilities to function correctly:

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| Python | 3.6 - 3.8 | Compatible with TensorFlow 2.3.1 |
| CARLA Simulator | 0.9.9 | Autonomous driving simulation environment |
| GPU | CUDA-compatible | Neural network training acceleration |
| Memory | 8GB+ RAM | Experience buffer and model training |
| Storage | 5GB+ free space | Model weights and training logs |

The system is specifically designed to work with CARLA 0.9.9, as referenced throughout the codebase in the environment interface and training pipeline.

**Sources:** [requirements.txt:3](), [.gitignore:1-5]()

## Core Dependencies

The project dependencies are organized into several functional categories based on their role in the system:

### Machine Learning Framework
```
tensorflow==2.3.1
tensorflow-probability==0.11.1
numpy
scipy
```

These packages provide the foundation for the `CARLANetwork` implementation, policy optimization in `CARLAgent`, and mathematical operations throughout the system.

### Reinforcement Learning Environment
```
gym
```

Provides the base environment interface that `CARLAEnv` extends to create a standardized RL environment wrapper around the CARLA simulator.

### Computer Vision and Rendering
```
opencv-python
pygame
```

OpenCV handles image processing for the multi-modal observation space, while PyGame manages visualization and rendering during training and evaluation.

### Navigation and Analysis
```
networkx
matplotlib
```

NetworkX supports navigation algorithms and graph-based route planning, while Matplotlib enables training progress visualization and performance analysis.

**Sources:** [requirements.txt:1-9]()

## Dependency Architecture

```mermaid
graph TB
    subgraph "Core ML Stack"
        TF["tensorflow==2.3.1"]
        TFP["tensorflow-probability==0.11.1"]
        NUMPY["numpy"]
        SCIPY["scipy"]
    end
    
    subgraph "RL Environment"
        GYM["gym"]
        PYGAME["pygame"]
    end
    
    subgraph "Computer Vision"
        CV["opencv-python"]
    end
    
    subgraph "Navigation & Analysis"
        NX["networkx"]
        PLT["matplotlib"]
    end
    
    subgraph "Code Components"
        AGENT["CARLAgent"]
        NETWORK["CARLANetwork"]
        ENV["CARLAEnv"]
        MEMORY["CARLAMemory"]
    end
    
    TF --> NETWORK
    TFP --> NETWORK
    TF --> AGENT
    NUMPY --> MEMORY
    SCIPY --> NETWORK
    
    GYM --> ENV
    PYGAME --> ENV
    CV --> ENV
    
    NX --> ENV
    PLT --> AGENT
    
    NETWORK --> AGENT
    ENV --> AGENT
    MEMORY --> AGENT
```

This diagram shows how Python dependencies map directly to the core system components. The `CARLANetwork` relies heavily on TensorFlow for neural network operations, while `CARLAEnv` integrates multiple dependencies for environment simulation and observation processing.

**Sources:** [requirements.txt:1-9]()

## Development Environment Setup

### Virtual Environment Creation

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate     # Windows
```

### Dependency Installation

```bash
pip install -r requirements.txt
```

The requirements installation will set up all necessary packages with their pinned versions to ensure compatibility with the existing model weights and training configuration.

### CARLA Simulator Installation

The system requires CARLA 0.9.9 to be installed and running separately. The `CARLAEnv` class connects to the CARLA server during training and evaluation.

**Sources:** [requirements.txt:1-9](), [.gitignore:130-135]()

## Project Structure and Generated Directories

During development and training, the system creates several directories that are excluded from version control:

```mermaid
graph TB
    subgraph "Version Controlled"
        SRC["Source Code"]
        REQ["requirements.txt"]
        GIT[".gitignore"]
    end
    
    subgraph "Generated During Training"
        LOGS["logs/"]
        WEIGHTS["weights/"]
        WEIGHTS_IMIT["weights_imitation/"]
        TRACES["traces/"]
    end
    
    subgraph "Development Environment"
        VENV["venv/"]
        PYCACHE["__pycache__/"]
        BUILD["build/"]
    end
    
    SRC --> LOGS
    SRC --> WEIGHTS
    SRC --> WEIGHTS_IMIT
    SRC --> TRACES
    
    REQ --> VENV
```

| Directory | Purpose | Generated By |
|-----------|---------|--------------|
| `logs/` | Training logs and metrics | Training pipeline |
| `weights/` | Saved model weights for curriculum stages | `CARLAgent.save()` method |
| `weights_imitation/` | Imitation learning model weights | Imitation learning pipeline |
| `traces/` | Episode trajectory data | Environment logging |
| `venv/` | Python virtual environment | Developer setup |

**Sources:** [.gitignore:1-5](), [.gitignore:8-10](), [.gitignore:130-135]()

## Development Workflow Dependencies

```mermaid
flowchart LR
    subgraph "Setup Phase"
        INSTALL["pip install -r requirements.txt"]
        CARLA_START["Start CARLA 0.9.9 Server"]
    end
    
    subgraph "Training Dependencies"
        TF_GPU["TensorFlow GPU Detection"]
        GYM_ENV["Gym Environment Registration"]
        PYGAME_INIT["PyGame Display Initialization"]
    end
    
    subgraph "Runtime Components"
        MAIN["main.py"]
        LEARNING["core.learning"]
        AGENT_TRAIN["CARLAgent Training"]
    end
    
    INSTALL --> TF_GPU
    CARLA_START --> GYM_ENV
    INSTALL --> PYGAME_INIT
    
    TF_GPU --> MAIN
    GYM_ENV --> LEARNING
    PYGAME_INIT --> AGENT_TRAIN
    
    MAIN --> LEARNING
    LEARNING --> AGENT_TRAIN
```

The development workflow requires careful dependency initialization order. TensorFlow must detect GPU availability before neural network creation, CARLA server must be running before environment initialization, and PyGame display systems must be available for rendering during training.

**Sources:** [requirements.txt:3-6]()

## Version Compatibility

The system uses specific pinned versions for critical dependencies:

- **TensorFlow 2.3.1**: Required for compatibility with saved model weights across curriculum stages
- **TensorFlow Probability 0.11.1**: Provides Beta distribution implementations used in the policy network
- **Python 3.6-3.8**: Maximum version supported by TensorFlow 2.3.1

These version constraints ensure that pre-trained models in the `stage-s1` through `stage-s5` directories can be loaded correctly and that the training pipeline remains reproducible across different development environments.

**Sources:** [requirements.txt:3-4]()

---


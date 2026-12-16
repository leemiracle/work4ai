# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG](CHANGELOG)
- [README.md](README.md)

</details>



This document provides a comprehensive introduction to the Google Research Football (GRF) environment, a reinforcement learning platform designed for training AI agents to play football (soccer). GRF offers a realistic, customizable simulation environment that balances complexity with research usability.

For specific installation instructions, please see [Installation](#2).

## What is Google Research Football?

Google Research Football is an open-source reinforcement learning environment developed by the Google Brain team. It provides a physics-based 3D football simulation that allows researchers to train AI agents in various football scenarios, from basic skills to complete 11-vs-11 matches.

```mermaid
graph TD
    subgraph "GRF Purpose and Applications"
        A["Research Platform"] --> B["Reinforcement Learning Research"]
        A --> C["Multi-agent Coordination"]
        A --> D["Hierarchical Learning"]
        A --> E["Self-play Training"]
        A --> F["Imitation Learning"]
        A --> G["Kaggle Competitions"]
    end
```

Sources: [README.md:3-4](), [README.md:8-12]()

## System Architecture

The GRF environment follows a layered architecture that separates the Python interface from the underlying game engine.

```mermaid
graph TD
    subgraph "User Interface Layer"
        A["gfootball.env"] --> B["football_env.py"]
        B --> C["football_env_core.py"]
        A --> D["Observation Wrappers"]
        A --> E["Scenario Builder"]
        A --> F["Action Sets"]
    end
    
    subgraph "Core Engine Layer"
        G["gameplayfootball C++ Engine"]
        G --> H["GameEnv"]
        H --> I["Match"]
        I --> J["Players & Humanoids"]
        I --> K["Ball Physics"]
        I --> L["Referee"]
        H --> M["Rendering System"]
    end
    
    C <--"Boost.Python Bridge"--> G
    
    subgraph "Interfaces"
        N["OpenAI Gym API"]
        O["State Management API"]
        P["Rendering API"]
    end
    
    A --- N
    A --- O
    A --- P
```

Sources: [README.md:3-4](), [README.md:108-114]()

### Python Interface Layer

The Python layer provides a user-friendly interface for creating, configuring, and interacting with football environments. This layer is compatible with the OpenAI Gym API, making it easily integrated with existing reinforcement learning frameworks.

Key components:
- **Environment API**: Provides methods for creating environments, stepping through simulations, and retrieving observations
- **Observation Wrappers**: Transforms raw observations into various representations suitable for different learning approaches
- **Scenario Builder**: Allows creation of customized football scenarios with different difficulty levels
- **Action Sets**: Defines the available actions that agents can perform

Sources: [README.md:108-110]()

### C++ Game Engine

The core simulation is implemented in C++ for performance, with a Boost.Python bridge connecting it to the Python interface. This engine handles:
- Physics simulation
- Game rules implementation
- Player movement and animations
- Ball dynamics
- Rendering

Sources: [README.md:87-89]()

## Environment Interaction Flow

Agents interact with the GRF environment following a standard reinforcement learning loop:

```mermaid
sequenceDiagram
    participant Agent as "AI Agent"
    participant Env as "football_env"
    participant Core as "football_env_core"
    participant Engine as "gameplayfootball Engine"
    
    Agent->>Env: reset()
    Env->>Core: reset()
    Core->>Engine: reset(scenario_config)
    Engine-->>Core: initial_observation
    Core-->>Env: processed_observation
    Env-->>Agent: initial_state
    
    loop Each Step
        Agent->>Env: step(action)
        Env->>Core: step(action)
        Core->>Engine: action(team, player_id)
        Core->>Engine: step()
        Engine-->>Core: raw_observation, reward, done, info
        Core-->>Env: processed_observation, reward, done, info
        Env-->>Agent: observation, reward, done, info
    end
```

Sources: [README.md:146-147]()

## Key Features

### Observation System

GRF provides multiple observation formats to support different learning approaches:

```mermaid
graph TD
    subgraph "Observation Types"
        A["Raw Game State"] --> B["simple115 Representation"]
        A --> C["Pixel-based Representation"]
        A --> D["SMM (Simplified Minimap)"]
    end
    
    subgraph "Information Included"
        E["Player Positions/Velocities"]
        F["Ball Position/Velocity"]
        G["Game Mode States"]
        H["Active Player Information"]
        I["Score/Time"]
    end
    
    B --- E
    B --- F
    B --- G
    B --- H
    B --- I
    C --- E
    C --- F
    C --- G
    D --- E
    D --- F
```

Sources: [README.md:109]()

### Action System

The environment supports multiple action sets with varying complexity:

| Action Set | Description | Number of Actions |
|------------|-------------|-------------------|
| `default` | Basic movement and football actions | 19 |
| `v2` | Extended version of default with built-in AI | 20 |
| `full` | Complete set of football actions | 19 |

Sources: [README.md:95-96](), [README.md:150-163]()

### Scenarios

GRF provides a range of built-in scenarios that focus on different aspects of football:

- Academy scenarios for specific skills (e.g., running, passing, shooting)
- Full 11-vs-11 matches with varying difficulty levels
- Custom scenarios for specialized research

For more information on available scenarios, see [Scenarios](#6).

Sources: [README.md:110]()

### Multi-Agent Support

The environment fully supports controlling multiple players simultaneously, enabling research in multi-agent coordination and team play. This can be configured in various ways:

- Single agent controlling all players
- Multiple agents each controlling individual players
- Mix of agent-controlled and built-in AI players

For details on multi-agent configuration, see [Multi-Agent Support](#3.2).

Sources: [README.md:111]()

## Platform Evolution

Since its initial release, GRF has evolved significantly, with the following major milestones:

```mermaid
graph LR
    subgraph "Evolution Timeline"
        A["v1.0 (July 2019)"] --> B["v2.0 (Symmetric Play)"]
        B --> C["v2.5-v2.8 (Kaggle Competition)"]
        C --> D["v2.9+ (Platform Independence)"]
    end
    
    subgraph "Key Improvements"
        E["Multi-agent Support"]
        F["Symmetric Play"]
        G["State Save/Load"]
        H["Dynamic Rendering"]
        I["Cross-platform Support"]
        J["Hardware Acceleration"]
        K["Windows Support"]
        L["Apple Silicon Support"]
    end
    
    A --- E
    B --- F
    B --- G
    B --- H
    C --- J
    D --- I
    D --- K
    D --- L
```

Sources: [CHANGELOG:87-96](), [CHANGELOG:8-21]()

## Using Google Research Football

GRF can be used in various ways, including:

1. **Training RL agents**: Using frameworks like OpenAI Baselines or RLlib
2. **Human play**: Testing scenarios manually with keyboard controls
3. **Research and competitions**: Participating in GRF-based Kaggle competitions
4. **Custom scenarios**: Creating specialized research environments

For usage examples, see [Usage Examples](#5).

Sources: [README.md:116-144](), [README.md:165-177]()

## Related Documentation

- [Environment API](#3): Detailed API documentation
- [Observations & Actions](#3.1): Information about observation and action spaces
- [Installation](#2): Platform-specific installation instructions
- [Game Engine Architecture](#4): Details of the C++ game engine
- [Advanced Features](#6): Information on state management, dumps, and custom scenarios

Sources: [README.md:100-114]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [gfootball/doc/compile_engine.md](gfootball/doc/compile_engine.md)
- [gfootball/env/football_env.py](gfootball/env/football_env.py)
- [setup.py](setup.py)
- [third_party/gfootball_engine/src/defines.hpp](third_party/gfootball_engine/src/defines.hpp)

</details>



This document describes how to install the Google Research Football (GRF) environment across different platforms. GRF consists of both Python components and a C++ game engine that needs to be compiled during installation. For information about using the environment after installation, see [Environment API](#3).

## Installation Methods Overview

Google Research Football can be installed through several methods, depending on your requirements and platform:

```mermaid
flowchart TD
    subgraph "Installation Methods"
        A["PyPI Installation"] --> D["pip install gfootball"]
        B["Source Installation"] --> E["git clone + pip install ."]
        C["Docker Installation"] --> F["docker build"]
    end

    subgraph "Platform Considerations"
        G["Linux"]
        H["macOS"]
        I["Windows"]
    end

    D --> J["Automatic Engine\nCompilation"]
    E --> J
    F --> K["Containerized\nEnvironment"]

    J --> G
    J --> H
    J --> I
    K --> G
```

Sources: [setup.py:17-42](), [Dockerfile:1-16]()

## Build System Architecture

The installation process involves compiling the C++ game engine and integrating it with the Python interface:

```mermaid
flowchart TD
    subgraph "Python Setup"
        A["setup.py"] --> B["CustomBuild"]
        B --> C{"Platform Check"}
    end

    subgraph "Engine Compilation"
        C -->|Unix| D["build_game_engine.sh"]
        C -->|Windows| E["build_game_engine.bat"]
        D --> F["CMake Build"]
        E --> F
        F --> G["gameplayfootball\nShared Library"]
    end

    subgraph "Dependencies"
        H["SDL2"]
        I["Boost"]
        J["Python"]
        K["OpenGL"]
    end

    F --> H
    F --> I
    F --> J
    F --> K

    G --> L["Python Package"]
```

Sources: [setup.py:27-115]()

## Prerequisites

### Common Dependencies

* Python 3.6 or later
* pip, setuptools, wheel
* psutil

### Platform-Specific Dependencies

| Platform | Required Packages |
|----------|------------------|
| Linux    | git, cmake, build-essential, libgl1-mesa-dev, libsdl2-dev, libsdl2-image-dev, libsdl2-ttf-dev, libsdl2-gfx-dev, libboost-all-dev, libdirectfb-dev, libst-dev, mesa-utils, xvfb, x11vnc |
| macOS    | git, python3, cmake, sdl2, sdl2_image, sdl2_ttf, sdl2_gfx, boost, boost-python3 |
| Windows  | Git, CMake, Visual Studio 2019+, Python 3, vcpkg |

Sources: [gfootball/doc/compile_engine.md:11-119](), [Dockerfile:5-12]()

## Installation Methods

### PyPI Installation (Recommended)

The simplest way to install Google Research Football is via pip:

```
python3 -m pip install gfootball
```

This will automatically download and install the package along with its dependencies, and compile the game engine.

Sources: [setup.py:168-196]()

### Source Installation

For more control or to use the latest version:

```
git clone https://github.com/google-research/football.git
cd football
python3 -m pip install .
```

The source installation process uses `setup.py` to handle compilation of the C++ engine and integration with Python:

```mermaid
sequenceDiagram
    participant User
    participant Setup as setup.py
    participant CustomBuild
    participant CMake
    participant GameEngine as GameplayfootballEngine

    User->>Setup: python -m pip install .
    Setup->>CustomBuild: run()
    CustomBuild->>CustomBuild: check platform
    
    alt Windows
        CustomBuild->>CustomBuild: run_windows()
        CustomBuild-->>User: Check VCPKG_ROOT
    else Unix (Linux/macOS)
        CustomBuild->>CustomBuild: run_unix()
    end
    
    CustomBuild->>CMake: build game engine
    CMake->>GameEngine: compile shared library
    GameEngine-->>CustomBuild: _gameplayfootball.so/.pyd
    CustomBuild-->>Setup: copy compiled libraries
    Setup-->>User: Installation complete
```

Sources: [setup.py:34-80](), [gfootball/doc/compile_engine.md:10-146]()

### Docker Installation

For a containerized installation (useful for cloud environments or ensuring consistent setup):

```
git clone https://github.com/google-research/football.git
cd football
docker build --build-arg DOCKER_BASE=ubuntu:20.04 -t gfootball .
```

To run the environment inside a Docker container:

```
docker run -it gfootball
```

Sources: [Dockerfile:1-17]()

## Platform-Specific Installation

### Linux

1. Install system dependencies:

```
sudo apt-get install git cmake build-essential libgl1-mesa-dev libsdl2-dev \
libsdl2-image-dev libsdl2-ttf-dev libsdl2-gfx-dev libboost-all-dev \
libdirectfb-dev libst-dev mesa-utils xvfb x11vnc python3-pip
```

2. Install Python dependencies:

```
python3 -m pip install --upgrade pip setuptools wheel
python3 -m pip install psutil
```

3. Install GFootball:

```
git clone https://github.com/google-research/football.git
cd football
python3 -m pip install .
```

Sources: [gfootball/doc/compile_engine.md:114-146]()

### macOS

1. Install Homebrew if not already available:

```
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

2. Install dependencies:

```
brew install git python3 cmake sdl2 sdl2_image sdl2_ttf sdl2_gfx boost boost-python3
```

3. Install Python dependencies:

```
python3 -m pip install --upgrade pip setuptools wheel
python3 -m pip install psutil
```

4. Install GFootball:

```
git clone https://github.com/google-research/football.git
cd football
python3 -m pip install .
```

Sources: [gfootball/doc/compile_engine.md:59-111]()

### Windows

1. Install prerequisites:
   - [Git](https://git-scm.com/download/win)
   - [CMake](https://cmake.org/download/)
   - [Visual Studio 2019 Community Edition](https://visualstudio.microsoft.com/downloads/) (with "Desktop development with C++" component)
   - [Python 3](https://www.python.org/downloads/)

2. Install vcpkg:
```
mkdir C:\dev
cd C:\dev
git clone https://github.com/microsoft/vcpkg.git
.\vcpkg\bootstrap-vcpkg.bat
```

3. Install GFootball:
```
git clone https://github.com/google-research/football.git
cd football
set VCPKG_ROOT=C:\dev\vcpkg\
python -m pip install --upgrade pip setuptools wheel
python -m pip install psutil
python -m pip install .
```

Sources: [gfootball/doc/compile_engine.md:12-56](), [setup.py:82-115]()

## Development Mode Installation

For development purposes, you can install GRF in editable mode:

```
git clone https://github.com/google-research/football.git
cd football
python3 -m pip install -e .
```

In this mode, Python source files can be edited in-place without reinstallation, and changes will be reflected the next time an interpreter process is started.

```mermaid
flowchart LR
    subgraph "Regular Installation"
        A["Source Files"] --> B["Build Directory"]
        B --> C["Installed Package"]
    end
    
    subgraph "Development Mode (-e)"
        D["Source Files"] --> E["Symlink"]
        E --> F["Python Path"]
    end
    
    G["Code Changes"] --> A
    G --> D
    
    H["Restart Python"] --> |"Regular"| I["Requires Reinstall"]
    H --> |"Development"| J["Changes Applied"]
```

Sources: [gfootball/doc/compile_engine.md:148-160](), [setup.py:135-165]()

## Environment Variables

| Variable | Purpose | Default |
|----------|---------|---------|
| GFOOTBALL_USE_PREBUILT_SO | Use pre-built library instead of compiling (1=yes, 0=no) | 0 |
| VCPKG_ROOT | Path to vcpkg installation (Windows only) | None |

Sources: [setup.py:59-71](), [setup.py:85-86]()

## Troubleshooting

### Common Issues

1. **Missing dependencies**: Ensure all required packages are installed for your platform.
2. **Compilation errors**: Check that you have the correct compiler toolchain installed.
3. **Python version mismatch**: On macOS, ensure you're using the same Python version that boost-python3 was compiled against.
4. **Windows vcpkg issues**: Make sure VCPKG_ROOT is correctly set to your vcpkg installation directory.

### Verifying Installation

To verify that your installation works correctly:

```python
import gfootball.env as football_env
env = football_env.create_environment(env_name='academy_empty_goal_close', render=True)
env.reset()
for _ in range(100):
    action = env.action_space.sample()
    observation, reward, done, info = env.step(action)
    if done:
        env.reset()
env.close()
```

Sources: [gfootball/env/football_env.py:35-64]()

---

# Page: Docker Setup

# Docker Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/build-mac.yml](.github/workflows/build-mac.yml)
- [Dockerfile](Dockerfile)
- [Dockerfile_examples](Dockerfile_examples)
- [gfootball/build_game_engine.sh](gfootball/build_game_engine.sh)
- [gfootball/doc/docker.md](gfootball/doc/docker.md)
- [gfootball/env/football_env.py](gfootball/env/football_env.py)
- [gfootball/env/script_helpers_test.py](gfootball/env/script_helpers_test.py)
- [third_party/gfootball_engine/src/base/utils.cpp](third_party/gfootball_engine/src/base/utils.cpp)

</details>



This page provides detailed instructions for building and running the Google Research Football (GRF) environment in a Docker container. Docker containerization offers a convenient way to set up GRF with consistent dependencies across different platforms, avoiding potential compatibility issues with the underlying system. For development setup without Docker, see [Development Setup](#2.2).

## Overview

```mermaid
flowchart TD
    subgraph "Host System"
        A["Git Repository"] --> B["Docker Build"]
        B --> C["Docker Container"]
        C --> D["Running GRF Environment"]
    end
    
    subgraph "Container Contents"
        E["Python Environment"] 
        F["Game Engine Library"]
        G["SDL2 Dependencies"]
        H["GFootball Package"]
    end
    
    C --- E
    C --- F
    C --- G
    C --- H
```

Docker allows you to run GRF in an isolated environment with all necessary dependencies pre-installed. This is particularly useful for:

- Running GRF on different operating systems with minimal setup
- Ensuring consistent behavior across different machines
- Isolating dependencies from your host system
- Simplified deployment for multi-agent experiments

Sources: [Dockerfile](), [gfootball/doc/docker.md:1-11]()

## Docker Image Options

GRF provides two main Docker configuration options:

| Image Type | Base Image | Description | Use Case |
|------------|------------|-------------|----------|
| Basic | `ubuntu:20.04` | Minimal setup without TensorFlow GPU support | Simple usage, rendering, testing |
| GPU-enabled | `tensorflow/tensorflow:1.15.2-gpu-py3` | Includes TensorFlow with GPU support | Training RL agents |

```mermaid
graph TD
    subgraph "Docker Image Options"
        A["Base Image Selection"] --> B["Basic (ubuntu:20.04)"]
        A --> C["GPU-enabled (tensorflow/tensorflow:1.15.2-gpu-py3)"]
        B --> D["CPU-only Training/Testing"]
        C --> E["GPU-accelerated Training"]
    end
    
    subgraph "Container Components"
        F["Core Dependencies"]
        G["GFootball Code"]
        H["Optional: TensorFlow GPU"]
    end
    
    B --> F
    B --> G
    C --> F
    C --> G
    C --> H
```

The basic image is sufficient for most use cases where you're not training complex reinforcement learning agents, while the GPU-enabled version is recommended for more intensive training scenarios.

Sources: [gfootball/doc/docker.md:22-34](), [Dockerfile_examples]()

## Building the Docker Image

### Prerequisites

- Docker installed on your system
- Git repository cloned locally

```bash
git clone https://github.com/google-research/football.git
cd football
```

### Build Commands

#### Basic Image (CPU-only)

```bash
docker build --build-arg DOCKER_BASE=ubuntu:20.04 . -t gfootball
```

#### GPU-enabled Image

```bash
docker build --build-arg DOCKER_BASE=tensorflow/tensorflow:1.15.2-gpu-py3 . -t gfootball
```

### Platform-Specific Considerations

#### MacOS

When building on MacOS, you may need to increase Docker's memory allocation:
1. Go to Docker menu → Preferences → Advanced/Memory
2. Set memory to at least 4GB

Sources: [gfootball/doc/docker.md:22-34](), [gfootball/doc/docker.md:58-61]()

## Running the Docker Container

### Basic Run Command

```bash
docker run -it gfootball bash
```

### With GPU Support (Linux)

```bash
docker run --gpus all -it gfootball bash
```

If you encounter errors with the `--gpus all` flag, you can try:

```bash
docker run --device /dev/dri/[X] -it gfootball bash
```

Where `[X]` should be replaced with each file in the `/dev/dri/` directory.

### With Rendering Support (Linux)

To enable rendering on Linux, you need to give Docker access to your X server:

```bash
xhost +"local:docker@"
docker run --gpus all -e DISPLAY=$DISPLAY -it -v /tmp/.X11-unix:/tmp/.X11-unix:rw gfootball bash
```

Note: The `xhost` command needs to be run after each reboot or can be added to `/etc/profile` for persistence.

Sources: [gfootball/doc/docker.md:12-20](), [gfootball/doc/docker.md:36-45]()

## Docker Build Process

```mermaid
flowchart TD
    A["Dockerfile"] --> B["Base Image Selection"]
    B --> C["System Dependency Installation"]
    C --> D["Python Package Installation"]
    D --> E["Copy GFootball Code"]
    E --> F["Install GFootball Package"]
    
    subgraph "Key Dependencies"
        C1["cmake, build-essential"]
        C2["libgl1-mesa-dev, libsdl2-*"]
        C3["libboost-all-dev"]
        C4["Python3 and pip"]
    end
    
    C --> C1
    C --> C2
    C --> C3
    C --> C4
```

The Docker build process installs all necessary dependencies for both the Python layer and C++ game engine. The key components of the Dockerfile include:

1. Base image selection (Ubuntu or TensorFlow)
2. System dependencies installation:
   - Build tools: git, cmake, build-essential
   - Rendering libraries: libgl1-mesa-dev, SDL2 libraries
   - C++ dependencies: Boost libraries
   - Python environment: Python3, pip
3. Python package installation (psutil)
4. GFootball code copying and installation

Sources: [Dockerfile:1-16]()

## Container Structure and Execution Flow

```mermaid
flowchart TD
    subgraph "Docker Container"
        A["/gfootball Directory"] --> B["Python Package"]
        A --> C["C++ Game Engine"]
        
        B --> D["football_env.py"]
        D --> E["football_env_core.py"]
        E --> F["gameplayfootball Engine"]
        
        C --> F
    end
    
    subgraph "User Interaction"
        G["Command Line Interface"] --> H["Python Script"]
        H --> I["Environment API"]
        I --> B
    end
```

When running inside the container:

- The GFootball code is installed in the `/gfootball` directory
- The system can be accessed through Python scripts
- The environment follows the standard reinforcement learning interface

You can run examples like:

```bash
python3 -m gfootball.play_game --action_set=full
```

Sources: [gfootball/doc/docker.md:46-54](), [gfootball/env/football_env.py]()

## File System Organization

The `.dockerignore` file excludes the following from the Docker image to keep it smaller:

- Git repository data (`.git/`)
- Build output directories (`build*/`)
- CMake files and directories
- Python package directories (egg-info, dist)
- Compiled object files and libraries

This ensures the Docker image only contains the necessary code and dependencies.

Sources: [.dockerignore:1-39]()

## Troubleshooting

### Rendering Issues

If you cannot see the rendered game:

1. Ensure you've properly configured X server access (Linux)
2. Check that all SDL2 libraries are correctly installed
3. Try running with software rendering by omitting GPU flags

### Build Failures

If Docker build fails:

1. Ensure you have sufficient disk space and memory
2. Check your Docker version is up-to-date
3. Review build logs for specific dependency issues

### Performance Issues

For GPU-enabled training:

1. Verify NVIDIA drivers and CUDA are properly installed on the host
2. Ensure the container can access GPU resources (check with `nvidia-smi` inside the container)
3. Monitor GPU utilization during training

Sources: [gfootball/doc/docker.md:12-20](), [gfootball/doc/docker.md:36-45]()

## Using Custom Training Frameworks

To use additional frameworks for training (like OpenAI Baselines):

```bash
# Inside the Docker container
python3 -m pip install git+https://github.com/openai/baselines.git@master
```

The `Dockerfile_examples` provides a template for a container with additional frameworks pre-installed, which you can build with:

```bash
docker build -f Dockerfile_examples --build-arg DOCKER_BASE=tensorflow/tensorflow:1.15.2-gpu-py3 . -t gfootball-examples
```

Sources: [gfootball/doc/docker.md:55-57](), [Dockerfile_examples:1-20]()

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [setup.py](setup.py)

</details>



This page provides detailed instructions for setting up the Google Research Football (GRF) environment for development and contribution purposes. If you're looking for standard installation instructions rather than a development setup, refer to the main [Installation](#2) page or [Docker Setup](#2.1) for containerized environments.

## Overview of Development Environment

The Google Research Football codebase consists of Python components and a C++ game engine that must be compiled. Setting up a development environment requires building these components from source and configuring your system properly.

```mermaid
graph TD
    subgraph "Development Environment"
        A["Prerequisites"]
        B["Source Code"]
        C["Build Tools"]
        D["Python Environment"]
    end
    
    subgraph "Build Process"
        E["setup.py"]
        F["build_game_engine.sh/bat"]
        G["CMake Build"]
        H["Compiled Engine"]
    end
    
    subgraph "Development Mode"
        I["pip install -e ."]
        J["Symlink/Copy to gfootball_engine/"]
        K["Ready for Development"]
    end
    
    A --> B
    B --> E
    A --> C
    C --> G
    D --> I
    B --> I
    E --> F
    F --> G
    G --> H
    H --> J
    I --> J
    J --> K
```

Sources: [setup.py:15-196]()

## Prerequisites

Before setting up the environment for development, ensure you have the following prerequisites installed:

### Common Requirements

- Python 3.6 or newer
- Git
- CMake (3.14 or newer)
- C++ compiler (gcc/g++ on Linux, clang on macOS, MSVC on Windows)
- pip (Python package manager)

### System-Specific Requirements

| Operating System | Requirements |
|------------------|--------------|
| Linux | SDL2, Boost, OpenGL libraries |
| macOS | Xcode Command Line Tools, SDL2, Boost |
| Windows | Visual Studio with C++ tools, vcpkg, SDL2, Boost |

Sources: [setup.py:35-115]()

## Getting the Source Code

Clone the repository to your local machine:

```bash
git clone https://github.com/google-research/football.git
cd football
```

## Setting Up a Development Environment

### Python Environment Setup

It's recommended to create a virtual environment for development:

```bash
# Create a virtual environment
python -m venv football-env

# Activate the environment
# On Linux/macOS:
source football-env/bin/activate
# On Windows:
football-env\Scripts\activate
```

### Installing Dependencies

Install the required Python dependencies:

```bash
pip install -r requirements.txt
```

## Building for Development

The development setup uses pip's editable installation mode (`-e` flag), which allows you to modify the code without reinstalling.

```mermaid
flowchart TD
    subgraph "Development Installation"
        A["pip install -e ."]
        B["Custom Build Process"]
        C["Platform Detection"]
        D["Unix Build Path"]
        E["Windows Build Path"]
        F["Symlink/Copy Engine Files"]
        G["Install Dependencies"]
        H["Ready for Development"]
    end
    
    A --> B
    B --> C
    C -->|"Unix"| D
    C -->|"Windows"| E
    D --> F
    E --> F
    F --> G
    G --> H
    
    subgraph "Code Files"
        I["setup.py"]
        J["build_game_engine.sh"]
        K["build_game_engine.bat"]
        L["CMakeLists.txt"]
    end
    
    D --> J
    E --> K
    J --> L
    K --> L
```

Sources: [setup.py:135-162]()

### Development Installation

To install in development mode:

```bash
pip install -e .
```

This command:
1. Creates a link to the source code rather than copying it
2. Builds the C++ game engine
3. Sets up the environment to use your development version

Sources: [setup.py:35-115]()

## Platform-Specific Instructions

### Linux/macOS (Unix-based systems)

On Unix-based systems, the development setup automatically:
1. Creates a symlink from `third_party/gfootball_engine` to the project root
2. Runs the `gfootball/build_game_engine.sh` script to compile the engine
3. Copies the compiled library and required fonts to the correct location

You can also use a pre-built library by setting an environment variable:

```bash
export GFOOTBALL_USE_PREBUILT_SO=1
pip install -e .
```

Sources: [setup.py:45-80]()

### Windows

Windows setup requires additional configuration:

1. Install vcpkg (C++ library manager)
2. Set the `VCPKG_ROOT` environment variable to your vcpkg installation directory
3. Run the development installation

```bash
set VCPKG_ROOT=C:\path\to\vcpkg
pip install -e .
```

The Windows build process:
1. Checks for the required `VCPKG_ROOT` environment variable
2. Creates necessary directories
3. Sets platform and Python version environment variables
4. Runs `gfootball\build_game_engine.bat` to compile the engine
5. Copies compiled libraries and fonts to the correct location

Sources: [setup.py:82-116]()

## Verifying Your Development Setup

After installation, verify that your development environment is working correctly:

```python
import gfootball.env as football_env

# Create a simple environment
env = football_env.create_environment(env_name="academy_empty_goal", render=True)

# Reset the environment
observation = env.reset()

# Basic interaction
done = False
while not done:
    action = 19  # Move forward
    observation, reward, done, info = env.step(action)
```

If the environment renders and responds to actions, your development setup is working.

## Common Development Workflows

### Making Changes to Python Code

Changes to Python code in the repository will be immediately available for testing without reinstallation since you're using the development mode.

### Making Changes to C++ Engine

When modifying the C++ engine code:

1. Make your changes to files in `third_party/gfootball_engine/src/`
2. Recompile the engine:
   ```bash
   # On Linux/macOS
   ./gfootball/build_game_engine.sh
   
   # On Windows
   gfootball\build_game_engine.bat
   ```
3. The compiled library will be automatically updated

### Understanding Build Artifacts

During development, several directories are created:

- `third_party/gfootball_engine/build*/` - CMake build directories
- `gfootball_engine/` - Symlink or copy of the engine in development mode
- `build/` - Python build directory (when not in development mode)

The `.gitignore` file prevents these build artifacts from being committed to the repository.

Sources: [.gitignore:1-30]()

## Development Directory Structure

```mermaid
graph TD
    subgraph "Repository Root"
        A["gfootball/"]
        B["third_party/"]
        C["setup.py"]
        D["requirements.txt"]
    end
    
    subgraph "Python Interface"
        A --> A1["env/"]
        A --> A2["scenarios/"]
        A --> A3["build_game_engine.sh"]
        A --> A4["build_game_engine.bat"]
    end
    
    subgraph "C++ Engine"
        B --> B1["gfootball_engine/"]
        B1 --> B1a["src/"]
        B1 --> B1b["data/"]
        B1 --> B1c["CMakeLists.txt"]
    end
    
    subgraph "Development Mode"
        C --> E["gfootball_engine/ (symlink)"]
    end
    
    A1 --> A1a["football_env.py"]
    A1 --> A1b["football_env_core.py"]
    A1 --> A1c["wrappers.py"]
    
    B1a --> B1a1["game_env.cpp"]
    B1a --> B1a2["players/"]
    B1a --> B1a3["physics/"]
```

Sources: [setup.py:15-196](), [.gitignore:1-30]()

## Troubleshooting Development Setup

| Issue | Solution |
|-------|----------|
| Missing SDL2 or Boost libraries | Install via system package manager or vcpkg (Windows) |
| Compilation errors | Check compiler version and install required development packages |
| Symlink creation fails | On Windows, you may need administrator privileges or use the automatic fallback file copy mechanism |
| GameplayfootballError | Ensure the engine compiled correctly and all dependencies are installed |
| ImportError | Check that the development environment is activated and paths are correct |

Sources: [setup.py:35-115]()

## Cleaning Up

When switching between regular and development installations, you may need to clean up:

```bash
# Remove build artifacts
rm -rf build/
rm -rf gfootball_engine/
```

The setup script includes automatic cleanup when switching between installation modes.

Sources: [setup.py:135-162]()

---

# Page: Environment API

# Environment API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gfootball/__init__.py](gfootball/__init__.py)
- [gfootball/doc/api.md](gfootball/doc/api.md)
- [gfootball/env/__init__.py](gfootball/env/__init__.py)
- [gfootball/env/config.py](gfootball/env/config.py)
- [gfootball/env/wrappers.py](gfootball/env/wrappers.py)
- [third_party/gfootball_engine/__init__.py](third_party/gfootball_engine/__init__.py)

</details>



The Environment API provides the interface for interacting with the Google Research Football (GRF) environment. This document outlines the core API methods, observation types, environment creation, and wrapper systems available to researchers and developers working with the GRF platform. For information about specific observation formats and action spaces, see [Observations and Actions](#3.1).

## Core API Interface

The Google Research Football environment follows the OpenAI Gym API design pattern with some football-specific extensions. The basic API consists of the following core methods:

```mermaid
classDiagram
    class "FootballEnv" {
        +reset() Observation
        +step(action) Tuple~Observation,Reward,Done,Info~
        +observation() Observation
        +render(mode="human"|"rgb_array") None
        +disable_render() None
        +close() None
        +get_state() State
        +set_state(state) None
        +write_dump(name) None
    }
```

- `reset()`: Resets the environment to the initial state and returns the initial observation
- `step(action)`: Performs a single step in the environment with the given action and returns a tuple of (observation, reward, done, info)
- `observation()`: Returns the current observation without advancing the environment
- `render(mode="human"|"rgb_array")`: Enables rendering of the environment (continues rendering for all subsequent steps)
- `disable_render()`: Disables rendering previously enabled with `render()`
- `close()`: Releases the environment object and frees resources

Sources: [gfootball/doc/api.md:1-13](), [gfootball/env/__init__.py:88-86]()

### Extended API Methods

In addition to the standard Gym methods, GRF provides these extension methods:

- `get_state()`: Returns a snapshot of the current environment state, including random number generator state, players' mental model, physics, etc.
- `set_state(state)`: Restores the environment to a previously captured state, allowing experimentation with different action sequences from the same starting point
- `write_dump(name)`: Writes a dump of the current episode to disk for offline analysis

Sources: [gfootball/doc/api.md:15-28]()

## Environment Creation

GRF provides two primary functions for creating environment instances:

### Local Environment

```mermaid
flowchart LR
    A["create_environment()"] --> B["football_env.FootballEnv"]
    B --> C["Environment Configuration"]
    C --> D["Wrappers"]
    D --> E["Final Environment"]
    
    subgraph "Configuration Options"
        F["env_name (scenario)"]
        G["representation"]
        H["rewards"]
        I["number_of_players"]
        J["render/video settings"]
    end
    
    subgraph "Wrapper Types"
        K["Observation Wrappers"]
        L["Reward Wrappers"]
        M["State Management"]
    end
```

The `create_environment()` function is the primary method for creating a local GRF environment:

```python
create_environment(
    env_name='',                      # Scenario name (e.g., "11_vs_11_stochastic")
    stacked=False,                    # Whether to stack multiple observations
    representation='extracted',       # Observation representation type
    rewards='scoring',                # Reward types to include
    write_goal_dumps=False,           # Whether to write dumps near goals
    write_full_episode_dumps=False,   # Whether to write full episode dumps
    render=False,                     # Whether to render the environment
    write_video=False,                # Whether to write videos
    dump_frequency=1,                 # How often to write dumps/videos
    logdir='',                        # Directory for logs
    extra_players=None,               # Additional players to include
    number_of_left_players_agent_controls=1,  # Number of left team players controlled
    number_of_right_players_agent_controls=0, # Number of right team players controlled
    channel_dimensions=(SMM_WIDTH, SMM_HEIGHT), # Dimensions for SMM/pixels
    other_config_options={}           # Additional configuration options
)
```

Sources: [gfootball/env/__init__.py:89-225]()

### Remote Environment

For competitions and evaluations, GRF provides a remote environment interface:

```python
create_remote_environment(
    username,                         # User name for remote connection
    token,                            # Authentication token
    model_name='',                    # Model identifier for leaderboard
    track='',                         # Competition track
    stacked=False,                    # Whether to stack observations
    representation='raw',             # Observation representation
    rewards='scoring',                # Reward types
    channel_dimensions=(SMM_WIDTH, SMM_HEIGHT), # Dimensions for SMM/pixels
    include_rendering=False           # Whether to include frame rendering
)
```

Sources: [gfootball/env/__init__.py:228-269]()

## Observation System

The GRF environment supports multiple observation representations to accommodate different research needs:

```mermaid
flowchart TD
    A["Raw Observation"] --> B["Observation Wrappers"]
    B --> C["simple115/simple115v2"]
    B --> D["pixels/pixels_gray"]
    B --> E["extracted (SMM)"]
    B --> F["raw"]
    
    subgraph "Raw Observation Contents"
        G["ball position/direction"]
        H["left_team positions/directions"]
        I["right_team positions/directions"]
        J["game_mode"]
        K["score"]
        L["ball_owned_team/player"]
        M["active player"]
    end
    
    C --> N["Agent"]
    D --> N
    E --> N
    F --> N
```

### Observation Types

1. **`raw`**: The raw observation from the game engine
2. **`simple115`/`simple115v2`**: A 115-dimensional vector representation containing:
   - Ball position and direction (x,y,z)
   - One-hot encoding of ball ownership
   - One-hot encoding of active player
   - Positions and motion vectors for all players
   - One-hot encoding of game mode
3. **`pixels`**: RGB rendered view of the football field
4. **`pixels_gray`**: Grayscale rendered view 
5. **`extracted`** (aka SMM - Super Mini Map): A spatial representation with 4 planes:
   - Left team positions
   - Right team positions
   - Ball position
   - Active player position

Sources: [gfootball/env/__init__.py:34-58](), [gfootball/env/wrappers.py:96-226]()

## Wrappers System

GRF uses wrappers to modify observations, rewards, and environment behavior. The primary wrappers are:

```mermaid
classDiagram
    class "Gym Wrapper" {
        <<Abstract>>
        +env
        +step(action)
        +reset()
    }
    
    class "ObservationWrapper" {
        <<Abstract>>
        +observation(obs)
    }
    
    class "RewardWrapper" {
        <<Abstract>>
        +reward(reward)
    }
    
    "Gym Wrapper" <|-- "ObservationWrapper"
    "Gym Wrapper" <|-- "RewardWrapper"
    
    "ObservationWrapper" <|-- "Simple115StateWrapper"
    "ObservationWrapper" <|-- "PixelsStateWrapper" 
    "ObservationWrapper" <|-- "SMMWrapper"
    "ObservationWrapper" <|-- "SingleAgentObservationWrapper"
    
    "RewardWrapper" <|-- "SingleAgentRewardWrapper"
    "RewardWrapper" <|-- "CheckpointRewardWrapper"
    
    "Gym Wrapper" <|-- "FrameStack"
    "Gym Wrapper" <|-- "GetStateWrapper"
    "Gym Wrapper" <|-- "MultiAgentToSingleAgent"
    "Gym Wrapper" <|-- "PeriodicDumpWriter"
```

### Observation Wrappers

1. **`Simple115StateWrapper`**: Converts observations to a 115-dimensional vector
2. **`PixelsStateWrapper`**: Provides pixel-based observations (RGB or grayscale)
3. **`SMMWrapper`**: Provides the Super Mini Map representation
4. **`SingleAgentObservationWrapper`**: Returns observations only for the first agent in multi-agent settings

### Reward Wrappers

1. **`SingleAgentRewardWrapper`**: Returns rewards only for the first agent
2. **`CheckpointRewardWrapper`**: Adds dense rewards for moving the ball toward the opponent's goal

### Other Wrappers

1. **`FrameStack`**: Stacks multiple consecutive frames of observations
2. **`GetStateWrapper`**: Provides state saving/loading functionality
3. **`MultiAgentToSingleAgent`**: Converts multi-agent observations to single-agent format
4. **`PeriodicDumpWriter`**: Controls how frequently episode data is written to disk

Sources: [gfootball/env/wrappers.py:30-438](), [gfootball/env/__init__.py:61-86]()

## Environment Flow and Interaction

The following diagram illustrates the typical flow of interaction with the GRF environment:

```mermaid
sequenceDiagram
    participant Agent as "Agent"
    participant Env as "FootballEnv"
    participant Wrappers as "Wrappers"
    participant Engine as "C++ Game Engine"
    
    Agent->>Env: create_environment(...)
    Env->>Wrappers: Apply wrappers
    
    Agent->>Env: reset()
    Env->>Engine: Reset simulation
    Engine-->>Env: Initial state
    Env->>Wrappers: Process observation
    Wrappers-->>Agent: Initial observation
    
    loop Until episode ends
        Agent->>Env: step(action)
        Env->>Engine: Execute action
        Engine-->>Env: Raw observation, reward, done, info
        Env->>Wrappers: Process observation/reward
        Wrappers-->>Agent: Processed observation, reward, done, info
        
        opt State management
            Agent->>Env: get_state()
            Env->>Engine: Capture state
            Engine-->>Agent: Complete environment state
            
            Agent->>Env: set_state(state)
            Env->>Engine: Restore state
        end
    end
    
    Agent->>Env: close()
```

This flow demonstrates how agents interact with the environment:
1. Create environment with desired configuration
2. Reset environment to get initial observation
3. Repeatedly take steps with actions and process results
4. Optionally save/load states to explore alternative action sequences
5. Close environment when finished

Sources: [gfootball/doc/api.md:1-28]()

## Configuration System

The environment's behavior is controlled by a configuration system:

```mermaid
classDiagram
    class "Config" {
        -_values: dict
        -_scenario_values: dict
        +__getitem__(key)
        +__setitem__(key, value)
        +update(config)
        +get_dictionary()
        +set_scenario_value(key, value)
        +ScenarioConfig()
        +NewScenario()
        +number_of_players_agent_controls()
    }
```

Key configuration options include:

| Option | Description | Default |
|--------|-------------|---------|
| `action_set` | Which action set to use | `'default'` |
| `players` | List of player definitions | `['agent:left_players=1']` |
| `level` | Scenario to run | `'11_vs_11_stochastic'` |
| `render_resolution_x` | Horizontal rendering resolution | `1280` |
| `render_resolution_y` | Vertical rendering resolution | auto (16:9 ratio) |
| `dump_full_episodes` | Whether to dump full episodes | `False` |
| `dump_scores` | Whether to dump frames before goals | `False` |
| `write_video` | Whether to write video | `False` |
| `tracesdir` | Directory for dumps | `os.path.join(tempfile.gettempdir(), 'dumps')` |

Sources: [gfootball/env/config.py:83-161]()

## Common Usage Example

A typical usage pattern for the GRF Environment API:

```python
import gfootball.env as football_env

# Create environment
env = football_env.create_environment(
    env_name='11_vs_11_stochastic',
    representation='simple115v2',
    rewards='scoring,checkpoints',
    render=True
)

# Reset environment to get initial observation
obs = env.reset()

# Main interaction loop
done = False
while not done:
    # Agent decides on action
    action = agent.get_action(obs)
    
    # Step environment forward
    obs, reward, done, info = env.step(action)
    
    # Optional: save state
    if should_save_state:
        state = env.get_state()
        
    # Process results
    agent.process_feedback(obs, reward, done, info)

# Close environment when done
env.close()
```

Sources: [gfootball/doc/api.md:29-29]()

## Multi-Agent Support

The GRF environment supports both single-agent and multi-agent scenarios:

```mermaid
flowchart LR
    A["Environment Creation"] --> B{"Single or Multi-agent?"}
    
    B -->|"Single Agent"| C["number_of_left_players_agent_controls=1<br>number_of_right_players_agent_controls=0"]
    B -->|"Multi-agent"| D["number_of_left_players_agent_controls>1<br>or<br>number_of_right_players_agent_controls>0"]
    
    C --> E["SingleAgentObservationWrapper<br>SingleAgentRewardWrapper"]
    D --> F["Multi-agent observations<br>and rewards"]
    
    F -->|"Convert to single-agent"| G["MultiAgentToSingleAgent wrapper"]
```

When controlling multiple players:
- Observations become a list with one entry per controlled player
- Actions should be provided as a list with one entry per controlled player
- Rewards become a list with one entry per controlled player

The `MultiAgentToSingleAgent` wrapper can be used to convert between multi-agent and single-agent interfaces when needed.

Sources: [gfootball/env/__init__.py:182-216](), [gfootball/env/wrappers.py:375-438]()

---

# Page: Observations and Actions

# Observations and Actions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gfootball/doc/observation.md](gfootball/doc/observation.md)
- [gfootball/env/football_action_set.py](gfootball/env/football_action_set.py)
- [gfootball/env/football_env_core.py](gfootball/env/football_env_core.py)
- [gfootball/env/observation_processor.py](gfootball/env/observation_processor.py)
- [gfootball/env/scenario_builder.py](gfootball/env/scenario_builder.py)
- [gfootball/scenarios/11_vs_11_kaggle.py](gfootball/scenarios/11_vs_11_kaggle.py)
- [third_party/gfootball_engine/CMakeModules/FindEGL.cmake](third_party/gfootball_engine/CMakeModules/FindEGL.cmake)

</details>



This document details the observation and action spaces available in the Google Research Football (GRF) environment. It explains how agents perceive the environment through various observation formats and how they can interact with it through different action sets. For information about multi-agent support and controlling multiple players, see [Multi-Agent Support](#3.2).

## Overview

In reinforcement learning environments, observations provide agents with information about the current state, while actions allow agents to influence the environment. The GRF environment offers various observation formats with different levels of abstraction and multiple action sets with varying complexity.

```mermaid
flowchart LR
    subgraph "Game Engine"
        gameState["Game State\n(C++ Engine)"]
    end
    
    subgraph "Observation Processing"
        rawObs["Raw Observation"]
        procObs["Processed Observation"]
        wrappers["Observation Wrappers"]
    end
    
    subgraph "Agent Interface"
        agent["Agent Policy"]
        actions["Action Selection"]
    end
    
    gameState --> rawObs
    rawObs --> procObs
    procObs --> wrappers
    wrappers --> agent
    agent --> actions
    actions --> gameState
```

Sources: [gfootball/env/football_env_core.py:272-307](), [gfootball/env/observation_processor.py:16-43]()

## Observations

Observations in GRF provide a comprehensive representation of the game state, including positions and states of players, the ball, and game information. Observations are generated by the C++ game engine and processed through the Python layer to be presented to the agent.

### Raw Observations

Raw observations contain detailed information about the current game state:

```mermaid
classDiagram
    class RawObservation {
        ball: [x, y, z]
        ball_direction: [x, y, z]
        ball_rotation: [x, y, z] 
        ball_owned_team: int
        ball_owned_player: int
        left_team: [[x, y], ...]
        left_team_direction: [[x, y], ...]
        left_team_tired_factor: [float, ...]
        left_team_yellow_card: [int, ...]
        left_team_active: [bool, ...]
        left_team_roles: [int, ...]
        right_team: [[x, y], ...]
        right_team_direction: [[x, y], ...]
        right_team_tired_factor: [float, ...]
        right_team_yellow_card: [int, ...]
        right_team_active: [bool, ...]
        right_team_roles: [int, ...]
        score: [int, int]
        steps_left: int
        game_mode: int
        sticky_actions: [int, ...]
        frame: [pixels] (optional)
    }
```

Sources: [gfootball/env/football_env_core.py:274-329](), [gfootball/doc/observation.md:6-78]()

Key components of raw observations include:

- **Ball information**:
  - Position, direction, rotation
  - Ownership information (team and player)

- **Team information** (for both left and right teams):
  - Player positions and movement directions
  - Player states (tiredness, cards, active status)
  - Player roles (goalkeeper, defender, etc.)

- **Game state**:
  - Score
  - Steps remaining
  - Game mode (normal play, kick-off, free kick, etc.)
  - Sticky actions status

- **Visual information**:
  - Frame (pixel representation of the game) - only when rendering is enabled

The coordinate system uses a normalized field where:
- Bottom left corner is at `[-1, 0.42]`
- Top left corner is at `[-1, -0.42]`
- Bottom right corner is at `[1, 0.42]`
- Top right corner is at `[1, -0.42]`
- Left goal is at x-coordinate -1, spanning y-coordinates from -0.044 to 0.044
- Right goal is at x-coordinate 1, with the same y-span

Sources: [gfootball/doc/observation.md:70-78]()

### Observation Wrappers

GRF provides several observation wrappers that transform the raw observations into different formats to suit various learning approaches:

```mermaid
flowchart TD
    rawObs["Raw Observation"]
    
    simple115["Simple115StateWrapper\n115 floats vector"]
    simple115v2["Simple115v2StateWrapper\nFixed version of simple115"]
    smm["SMMWrapper (extracted)\n72x96 spatial planes"]
    pixels["PixelsStateWrapper\nDownscaled RGB/grayscale image"]
    
    rawObs --> simple115
    rawObs --> simple115v2
    rawObs --> smm
    rawObs --> pixels
    
    agent["Agent Policy"]
    
    simple115 --> agent
    simple115v2 --> agent
    smm --> agent
    pixels --> agent
```

Sources: [gfootball/doc/observation.md:84-142](), [gfootball/env/observation_processor.py:366-402]()

#### 1. Simple115StateWrapper (`simple115`)

A simplified vector representation with 115 floats, ideal for simpler RL algorithms that work well with vector inputs.

**Warning**: This wrapper has a bug where player positions shift when a left team player gets a red card. For new implementations, `simple115_v2` is recommended.

#### 2. Simple115v2StateWrapper (`simple115_v2`) 

An improved version of `simple115` with the bug fixed. The 115 elements are organized as:

- 22 elements: (x, y) coordinates of left team players
- 22 elements: (x, y) directions of left team players
- 22 elements: (x, y) coordinates of right team players
- 22 elements: (x, y) directions of right team players
- 3 elements: (x, y, z) ball position
- 3 elements: ball direction
- 3 elements: one-hot encoding of ball ownership (no one, left, right)
- 11 elements: one-hot encoding of active player
- 7 elements: one-hot encoding of game mode

For inactive players (due to red cards or fewer than 11 players), the corresponding entries are set to -1.

Sources: [gfootball/doc/observation.md:99-114]()

#### 3. SMMWrapper (`extracted`)

A simplified spatial representation using several 72×96 planes:

- 1st plane: Positions of left team players (marked as 255)
- 2nd plane: Positions of right team players (marked as 255)
- 3rd plane: Position of the ball (marked as 255)
- 4th plane: Position of the active player (marked as 255)

This format is suitable for convolutional neural networks that can process spatial information.

Sources: [gfootball/doc/observation.md:116-127]()

#### 4. PixelsStateWrapper (`pixels`/`pixels_gray`)

Provides raw pixel representation of the game, downscaled to 72×96 pixels. The `pixels_gray` version converts the image to grayscale.

**Note**: To use pixel representations, rendering must be enabled either by setting `render=True` when creating the environment or by calling the `render()` method.

Sources: [gfootball/doc/observation.md:128-136]()

### SingleAgentWrapper

For integration with single-agent learning algorithms, the `SingleAgentWrapper` removes the first dimension of the observation when only one player is being controlled.

Sources: [gfootball/doc/observation.md:138-142]()

## Actions

Actions in GRF allow agents to control players through a variety of movements and football-specific actions. Different action sets are available to suit various learning scenarios.

```mermaid
flowchart LR
    subgraph "Action Sets"
        default["Default Action Set (v1)\n19 actions"]
        v2["v2 Action Set\n20 actions"]
        full["Full Action Set\n33 actions"]
    end
    
    subgraph "Action Types"
        idle["Idle Actions"]
        movement["Movement Actions\n(Sticky)"]
        passing["Passing/Shooting"]
        other["Other Actions"]
    end
    
    default --> idle
    default --> movement
    default --> passing
    default --> other
    
    v2 --> default
    v2 --> builtin["Built-in AI"]
    
    full --> v2
    full --> extended["Extended Actions"]
```

Sources: [gfootball/env/football_action_set.py:129-156](), [gfootball/doc/observation.md:143-185]()

### Action Sets

GRF provides three main action sets:

1. **Default Action Set (v1)**: 19 actions covering the essential controls
2. **v2 Action Set**: The default set plus an additional action to use the built-in AI
3. **Full Action Set**: Comprehensive set with all available actions (33 total)

### Action Types

Actions can be categorized into several types:

#### 1. Idle Actions

- `action_idle` (ID: 0): No operation, doesn't affect sticky actions

#### 2. Movement Actions (Sticky)

These actions control player movement and persist until explicitly released or changed:

- `action_left` (ID: 1): Move left
- `action_top_left` (ID: 2): Move top-left
- `action_top` (ID: 3): Move top
- `action_top_right` (ID: 4): Move top-right
- `action_right` (ID: 5): Move right
- `action_bottom_right` (ID: 6): Move bottom-right
- `action_bottom` (ID: 7): Move bottom
- `action_bottom_left` (ID: 8): Move bottom-left

#### 3. Passing and Shooting

- `action_long_pass` (ID: 9): Perform a long pass
- `action_high_pass` (ID: 10): Perform a high pass
- `action_short_pass` (ID: 11): Perform a short pass
- `action_shot` (ID: 12): Shoot toward the opponent's goal

#### 4. Other Actions

- `action_sprint` (ID: 13): Start sprinting (sticky)
- `action_release_direction` (ID: 14): Reset movement direction
- `action_release_sprint` (ID: 15): Stop sprinting
- `action_sliding` (ID: 16): Perform a slide tackle
- `action_dribble` (ID: 17): Start dribbling (sticky)
- `action_release_dribble` (ID: 18): Stop dribbling

#### 5. v2 Additional Action

- `action_builtin_ai` (ID: 19): Let the game's built-in AI control the player

Sources: [gfootball/env/football_action_set.py:70-126](), [gfootball/doc/observation.md:149-185]()

### Sticky Actions

Sticky actions persist across time steps until explicitly released or changed. This mechanism allows for continuous movements or states without requiring the agent to repeat the same action every step.

```mermaid
stateDiagram-v2
    [*] --> NoDirection
    NoDirection --> Left: action_left
    NoDirection --> Right: action_right
    NoDirection --> TopLeft: action_top_left
    NoDirection --> TopRight: action_top_right
    NoDirection --> Top: action_top
    NoDirection --> Bottom: action_bottom
    NoDirection --> BottomLeft: action_bottom_left
    NoDirection --> BottomRight: action_bottom_right
    
    Left --> NoDirection: action_release_direction
    Right --> NoDirection: action_release_direction
    Top --> NoDirection: action_release_direction
    Bottom --> NoDirection: action_release_direction
    TopLeft --> NoDirection: action_release_direction
    TopRight --> NoDirection: action_release_direction
    BottomLeft --> NoDirection: action_release_direction
    BottomRight --> NoDirection: action_release_direction
    
    state NotSprinting {
        [*] --> NotSprinting
    }
    state Sprinting {
        [*] --> Sprinting
    }
    
    NotSprinting --> Sprinting: action_sprint
    Sprinting --> NotSprinting: action_release_sprint
    
    state NotDribbling {
        [*] --> NotDribbling
    }
    state Dribbling {
        [*] --> Dribbling
    }
    
    NotDribbling --> Dribbling: action_dribble
    Dribbling --> NotDribbling: action_release_dribble
```

Sources: [gfootball/env/football_action_set.py:30-37](), [gfootball/env/football_action_set.py:188-194]()

The following actions are sticky:
- All directional movement actions
- `action_sprint`
- `action_dribble`

The environment tracks the state of sticky actions for each controlled player, which can be accessed through the `sticky_actions` field in observations.

## Action-Observation Flow

The process of agents interacting with the environment through actions and observations follows this sequence:

```mermaid
sequenceDiagram
    participant Agent
    participant Env as football_env
    participant Core as football_env_core
    participant Engine as Game Engine
    
    Agent->>Env: reset()
    Env->>Core: reset()
    Core->>Engine: reset(scenario_config)
    Engine-->>Core: initial game state
    Core-->>Env: process_observation()
    Env-->>Agent: initial observation
    
    loop Game Loop
        Agent->>Env: step(action)
        Env->>Core: step(action)
        Core->>Engine: perform_action()
        Engine->>Engine: update game state
        Engine-->>Core: new game state
        Core-->>Env: process_observation(), reward, done, info
        Env-->>Agent: observation, reward, done, info
    end
```

Sources: [gfootball/env/football_env_core.py:153-271]()

During each step:
1. The agent selects an action based on the current observation
2. The environment executes the action in the game engine
3. The game state is updated
4. A new observation is generated and processed
5. Rewards are calculated, and the process repeats until the episode ends

## Debugging and Visualization

The GRF environment includes utilities for debugging and visualizing observations and actions:

### Observation Processor

The `ObservationProcessor` class manages observations and provides methods for debugging:

- Writing dumps of game states for later analysis
- Adding debug information to observations
- Capturing and processing frames for visualization

Sources: [gfootball/env/observation_processor.py:403-525]()

### Visualization Tools

When rendering is enabled, the environment can display:
- Player positions and roles
- Ball position and ownership
- Current score and game state
- Sticky actions status
- Agent actions and policy information

Sources: [gfootball/env/observation_processor.py:137-150](), [gfootball/env/observation_processor.py:250-324]()

## Summary

The GRF environment provides a rich set of observations and actions that allow agents to perceive and interact with a simulated football match. Various observation wrappers accommodate different learning approaches, while several action sets offer flexibility in control complexity. Understanding these components is essential for developing effective agents within the Google Research Football environment.

---

# Page: Multi-Agent Support

# Multi-Agent Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gfootball/env/football_env_test.py](gfootball/env/football_env_test.py)
- [gfootball/env/remote_football_env.py](gfootball/env/remote_football_env.py)
- [gfootball/env/script_helpers.py](gfootball/env/script_helpers.py)
- [third_party/gfootball_engine/src/onthepitch/match.hpp](third_party/gfootball_engine/src/onthepitch/match.hpp)
- [third_party/gfootball_engine/src/onthepitch/player/player.cpp](third_party/gfootball_engine/src/onthepitch/player/player.cpp)

</details>



This page documents the multi-agent capabilities of the Google Research Football environment, explaining how to configure and use multiple agents to control different players on the field. For information about the overall Environment API, see [Environment API](#3), and for details about observations and actions for individual agents, see [Observations and Actions](#3.1).

## Overview

Google Research Football (GRF) provides robust multi-agent support, allowing researchers to create scenarios where multiple reinforcement learning agents control different players on the same or opposing teams. This feature enables research in cooperative and competitive multi-agent reinforcement learning.

```mermaid
graph TD
    subgraph "Multi-Agent Configuration"
        A["Environment Creation"] --> B["Agent Control Configuration"]
        B --> C["number_of_left_players_agent_controls"]
        B --> D["number_of_right_players_agent_controls"]
        A --> E["Observation Distribution"]
        E --> F["List of Observations<br>(one per controlled player)"]
        A --> G["Action Collection"]
        G --> H["List of Actions<br>(one per controlled player)"]
    end
```

Sources: [README.md:111](), [gfootball/env/football_env_test.py:139-212]()

## Agent Control Configuration

The GRF environment allows configuring exactly which players are controlled by agents and which are controlled by the built-in AI. The control configuration is specified during environment creation.

### Configuration Parameters

The following parameters control the multi-agent setup:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `number_of_left_players_agent_controls` | Number of players on the left team controlled by agents | 1 |
| `number_of_right_players_agent_controls` | Number of players on the right team controlled by agents | 0 |
| `control_all_players` | Whether agents control all active players | False |

These parameters can be set when creating the environment:

```mermaid
graph TD
    subgraph "Control Configuration Examples"
        A["create_environment()"]
        
        A --> B["Left Team Only<br>number_of_left_players_agent_controls=1<br>number_of_right_players_agent_controls=0"]
        A --> C["Both Teams<br>number_of_left_players_agent_controls=1<br>number_of_right_players_agent_controls=1"]
        A --> D["Multiple Players<br>number_of_left_players_agent_controls=11<br>number_of_right_players_agent_controls=0"]
        A --> E["Full Match<br>number_of_left_players_agent_controls=11<br>number_of_right_players_agent_controls=11"]
    end
```

Sources: [gfootball/env/football_env_test.py:139-212]()

## Observation Structure in Multi-Agent Mode

When controlling multiple players, the environment's `step()` and `reset()` methods return a list of observations, with one observation per controlled player. Each observation follows the format specified in [Observations and Actions](#3.1).

### Observation Order

The order of observations in the returned list follows this pattern:

1. First, all controlled players from the left team (in order of player index)
2. Then, all controlled players from the right team (in order of player index)

```mermaid
flowchart LR
    subgraph "Observation Structure"
        A["Environment Step"] --> B["List of Observations"]
        B --> C["Left Player 1 Observation"]
        B --> D["Left Player 2 Observation"]
        B --> E["..."]
        B --> F["Right Player 1 Observation"]
        B --> G["Right Player 2 Observation"]
        B --> H["..."]
    end
```

Sources: [gfootball/env/football_env_test.py:156-186]()

## Action Structure in Multi-Agent Mode

Similar to observations, actions in multi-agent mode must be provided as a list, with one action per controlled player, following the same order as observations.

### Example

When controlling one player from each team:

```python
# Assuming we control one player on each team
env = football_env.create_environment(
    number_of_left_players_agent_controls=1,
    number_of_right_players_agent_controls=1
)

# Reset returns a list of observations
observations = env.reset()  # [left_player_obs, right_player_obs]

# Step expects a list of actions
actions = [football_action_set.action_left, football_action_set.action_right]
next_observations, rewards, done, info = env.step(actions)
```

Sources: [gfootball/env/football_env_test.py:195-213]()

## SingleAgent vs. MultiAgentToSingleAgent Wrapper

The environment provides a wrapper that converts multi-agent observations and actions to a single-agent interface when only one player is controlled. This behavior is applied automatically based on the configuration.

```mermaid
flowchart TD
    subgraph "Agent Wrapper Selection"
        A["Environment Creation"]
        A --> B{"Multiple Players<br>Controlled?"}
        B -->|"Yes"| C["MultiAgentEnv<br>(List of observations/actions)"]
        B -->|"No"| D["SingleAgentEnv<br>(Single observation/action)"]
        
        C --> E["obs = [obs1, obs2, ...]<br>actions = [act1, act2, ...]"]
        D --> F["obs = single_obs<br>action = single_action"]
    end
```

Sources: [gfootball/env/football_env_test.py:138-212]()

## Sticky Actions in Multi-Agent Mode

When controlling multiple players, the environment tracks sticky actions separately for each controlled player. This allows different players to have different active directional movements.

For example, in a raw observation, the sticky actions state shows which directional inputs are active for the specific player:

```python
# Example of sticky actions in raw observation for a player
# 0: left, 1: top-left, 2: top, 3: top-right, 4: right
# 5: bottom-right, 6: bottom, 7: bottom-left, 8: sprint
print(observation[0]['sticky_actions'])  # For left player
print(observation[1]['sticky_actions'])  # For right player
```

Sources: [gfootball/env/football_env_test.py:203-213]()

## Multi-Agent Testing Utilities

The GRF codebase includes several testing utilities for multi-agent scenarios:

1. **Symmetry Testing**: Ensures that the environment behaves symmetrically when controlling players on opposite sides.

2. **Player Order Invariance**: Validates that the environment behaves consistently regardless of the order in which players are specified.

3. **Control All Players Testing**: Verifies that all players can be properly controlled in a full 11v11 match.

```mermaid
flowchart TD
    subgraph "Multi-Agent Testing"
        A["football_env_test.py"]
        A --> B["test___control_all_players()"]
        A --> C["test_symmetry()"]
        A --> D["test_player_order_invariant()"]
        
        B --> E["Validates different<br>control configurations"]
        C --> F["Ensures symmetric<br>environment behavior"]
        D --> G["Verifies player order<br>doesn't affect behavior"]
    end
```

Sources: [gfootball/env/football_env_test.py:138-212](), [gfootball/env/football_env_test.py:453-489]()

## Example Multi-Agent Configurations

Below are some common multi-agent configurations for different research scenarios:

### 1. Self-Play (1v1)

```python
env = football_env.create_environment(
    number_of_left_players_agent_controls=1,
    number_of_right_players_agent_controls=1
)
```

### 2. Team Cooperation (11 vs AI)

```python
env = football_env.create_environment(
    number_of_left_players_agent_controls=11,
    number_of_right_players_agent_controls=0
)
```

### 3. Full Match (11v11)

```python
env = football_env.create_environment(
    number_of_left_players_agent_controls=11,
    number_of_right_players_agent_controls=11
)
```

Sources: [gfootball/env/football_env_test.py:150-186]()

## Implementation Details

Under the hood, the multi-agent support is implemented through a combination of Python-side management and C++ engine communication.

```mermaid
sequenceDiagram
    participant Agent as "RL Agent(s)"
    participant Env as "football_env"
    participant Core as "football_env_core"
    participant Engine as "C++ Game Engine"
    
    Agent->>Env: reset()
    Env->>Core: reset()
    Core->>Engine: Initialize players
    Engine-->>Core: Initial game state
    Core-->>Env: Process observations
    Env-->>Agent: List of observations
    
    loop Each Step
        Agent->>Env: step([actions])
        Env->>Core: step([actions])
        Core->>Engine: Apply actions to players
        Engine-->>Core: Next game state
        Core-->>Env: Process observations
        Env-->>Agent: List of observations, rewards, done, info
    end
```

Sources: [gfootball/env/football_env_test.py:138-212](), [third_party/gfootball_engine/src/onthepitch/match.hpp:52-244]()

## Remote Environment Support

The GRF environment also supports multi-agent configurations in remote environments, allowing distributed training across multiple machines.

```python
# Example of remote environment with multi-agent support
env = RemoteFootballEnv(
    username="user",
    token="token",
    track="multiagent"  # Track with multiple controlled players
)
```

Sources: [gfootball/env/remote_football_env.py:53-188]()

## Common Issues and Solutions

When working with multi-agent configurations, be aware of these common issues:

1. **Incorrect action/observation list length**: Ensure that the length of the action list matches the total number of controlled players.

2. **Player index confusion**: Remember that player indices start at 0 and observations/actions follow the order: left team first, then right team.

3. **Inconsistent sticky actions**: Each player maintains their own sticky action state, so actions need to be applied consistently.

---

# Page: Game Engine Architecture

# Game Engine Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gfootball/dump_to_txt.py](gfootball/dump_to_txt.py)
- [third_party/gfootball_engine/CMakeLists.txt](third_party/gfootball_engine/CMakeLists.txt)
- [third_party/gfootball_engine/src/ai/ai_keyboard.cpp](third_party/gfootball_engine/src/ai/ai_keyboard.cpp)
- [third_party/gfootball_engine/src/base/math/bluntmath.cpp](third_party/gfootball_engine/src/base/math/bluntmath.cpp)
- [third_party/gfootball_engine/src/cmake/backtrace.cpp](third_party/gfootball_engine/src/cmake/backtrace.cpp)
- [third_party/gfootball_engine/src/game_env.cpp](third_party/gfootball_engine/src/game_env.cpp)
- [third_party/gfootball_engine/src/main.cpp](third_party/gfootball_engine/src/main.cpp)
- [third_party/gfootball_engine/src/main.hpp](third_party/gfootball_engine/src/main.hpp)
- [third_party/gfootball_engine/src/systems/graphics/rendering/opengl_renderer3d.cpp](third_party/gfootball_engine/src/systems/graphics/rendering/opengl_renderer3d.cpp)
- [third_party/gfootball_engine/src/systems/graphics/rendering/opengl_renderer3d.hpp](third_party/gfootball_engine/src/systems/graphics/rendering/opengl_renderer3d.hpp)

</details>



This document provides a detailed overview of the C++ game engine architecture that powers the Google Research Football (GRF) environment. It covers the core systems, rendering pipeline, physics, and game state management that enable the football simulation. For information about the Python API and environment wrappers, see [Environment API](#3).

## Core Architecture Overview

The GRF game engine is a complex C++ system that provides a realistic football (soccer) simulation environment. It is designed to support reinforcement learning research by providing a customizable, deterministic, and high-performance football simulation.

```mermaid
graph TD
    subgraph "Core Engine Components"
        GameEnv["GameEnv"] --> GameContext["GameContext"]
        GameContext --> GameTask["GameTask"]
        GameTask --> Match["Match"]
        GameContext --> GraphicsSystem["GraphicsSystem"]
        GraphicsSystem --> Renderer3D["OpenGLRenderer3D"]
        GameContext --> Scene2D["Scene2D"]
        GameContext --> Scene3D["Scene3D"]
        
        Match --> Physics["Physics System"]
        Match --> Referee["Referee Logic"]
        Match --> Players["Players & Humanoids"]
        Match --> Ball["Ball"]
    end
    
    subgraph "Resource Management"
        GameContext --> GeometryManager["geometry_manager"]
        GameContext --> SurfaceManager["surface_manager"]
        GameContext --> TextureManager["texture_manager"]
        GameContext --> VerticesManager["vertices_manager"]
    end
    
    subgraph "Controller System"
        GameContext --> Controllers["controllers[]"]
        Controllers --> AIControlledKeyboard["AIControlledKeyboard"]
    end
```

Sources:
- [third_party/gfootball_engine/src/game_env.cpp:94-119]()
- [third_party/gfootball_engine/src/main.hpp:240-286]()

The engine is organized around a hierarchical structure with the `GameEnv` class at the top, which contains a `GameContext` that manages all game resources and systems. The `GameTask` handles the main game loop and contains the `Match` object that implements the football simulation rules, physics, and player behaviors.

## Engine Initialization and Components

```mermaid
sequenceDiagram
    participant GameEnv as "GameEnv"
    participant Context as "GameContext"
    participant Graphics as "GraphicsSystem"
    participant Scene2D as "Scene2D"
    participant Scene3D as "Scene3D"
    participant Game as "GameTask"
    participant Menu as "MenuTask"
    
    GameEnv->>GameEnv: start_game()
    GameEnv->>Context: Create new GameContext
    GameEnv->>Context: run_game(config, render)
    Context->>Graphics: Initialize(render, resolution_x, resolution_y)
    Context->>Scene2D: Create 2D Scene
    Context->>Scene3D: Create 3D Scene
    Context->>Context: Initialize Controllers
    Context->>Game: Create GameTask
    Context->>Menu: Create MenuTask
    GameEnv->>GameEnv: reset(scenario_config)
    GameEnv->>Game: StartMatch()
```

Sources:
- [third_party/gfootball_engine/src/game_env.cpp:93-119]()
- [third_party/gfootball_engine/src/main.cpp:110-162]()

The engine is initialized through the `start_game()` method of `GameEnv`, which creates a new `GameContext` and initializes all necessary systems. The `run_game()` function sets up the graphics system, creates 2D and 3D scenes, initializes controllers, and creates game and menu tasks. Finally, the engine is reset with a specific scenario configuration and the match is started.

## Build System and Library Dependencies

The GRF game engine relies on several external libraries and is built using CMake. The main dependencies include:

- OpenGL for rendering
- SDL2 (with SDL2_image, SDL2_ttf, and SDL2_gfx) for window management and image processing
- Boost (for Python bindings, file system operations, and random number generation)
- Python development libraries

```mermaid
graph TD
    subgraph "Build System"
        CMake["CMakeLists.txt"]
        CMake --> Lib["game library"]
        CMake --> Python["Python Module"]
        
        Lib --> Base["baselib"]
        Lib --> Graphics["systemsgraphicslib"]
        Lib --> Loaders["loaderslib"]
        Lib --> Types["typeslib"]
        Lib --> Scene["scenelib"]
        Lib --> Utils["utilslib"]
        Lib --> GUI["gui2lib"]
        
        Lib --> Blunted["blunted2"]
        Lib --> GameLib["gamelib"]
        Lib --> MenuLib["menulib"]
        Lib --> DataLib["datalib"]
    end
    
    subgraph "External Dependencies"
        OpenGL["OpenGL"]
        SDL["SDL2, SDL2_image, SDL2_ttf, SDL2_gfx"]
        BoostPython["Boost.Python"]
        BoostOther["Boost.Filesystem, Boost.System, Boost.Thread"]
    end
    
    Lib --> OpenGL
    Lib --> SDL
    Python --> BoostPython
    Lib --> BoostOther
```

Sources:
- [third_party/gfootball_engine/CMakeLists.txt:135-173]()

The engine is structured as a collection of static libraries that are combined into a single shared library. This design allows for modular development and easier maintenance of the codebase.

## Rendering System Architecture

The rendering system is built around the `OpenGLRenderer3D` class, which provides a modern OpenGL-based rendering pipeline. It supports both on-screen rendering (using SDL) and off-screen rendering (using EGL on Linux).

```mermaid
graph TD
    subgraph "Rendering Pipeline"
        Renderer["OpenGLRenderer3D"]
        Renderer --> Context["CreateContext()"]
        Context --> SDL["CreateContextSdl()"]
        Context --> EGL["CreateContextEgl()"]
        
        Renderer --> Shader["LoadShader()"]
        Renderer --> Buffer["CreateVertexBuffer()"]
        Renderer --> Texture["CreateTexture()"]
        Renderer --> FrameBuffer["CreateFrameBuffer()"]
        
        Renderer --> Views["Views[]"]
        Views --> GBuffer["G-Buffer"]
        Views --> AccumBuffer["Accumulation Buffer"]
        
        Renderer --> RenderVertexBuffer["RenderVertexBuffer()"]
        Renderer --> RenderLights["RenderLights()"]
        Renderer --> RenderOverlay["RenderOverlay2D()"]
        
        RenderVertexBuffer --> SwapBuffers["SwapBuffers()"]
    end
```

Sources:
- [third_party/gfootball_engine/src/systems/graphics/rendering/opengl_renderer3d.hpp:28-162]()
- [third_party/gfootball_engine/src/systems/graphics/rendering/opengl_renderer3d.cpp:378-583]()

The renderer supports modern rendering techniques such as deferred shading with G-Buffers, post-processing, and multi-pass rendering. It also provides abstractions for vertex buffers, textures, and frame buffers to simplify the rendering code.

### Rendering Process

```mermaid
sequenceDiagram
    participant GameEnv as "GameEnv"
    participant Task as "gameTask"
    participant Graphics as "graphicsSystem"
    participant Renderer as "OpenGLRenderer3D"
    
    GameEnv->>GameEnv: render(swap_buffer)
    GameEnv->>Task: PrepareRender()
    GameEnv->>Graphics: GetTask()->Render(swap_buffer)
    Graphics->>Renderer: BindFrameBuffer() (G-Buffer)
    Graphics->>Renderer: RenderVertexBuffer() (Geometry Pass)
    Graphics->>Renderer: BindFrameBuffer() (Accumulation Buffer)
    Graphics->>Renderer: RenderLights() (Lighting Pass)
    Graphics->>Renderer: BindFrameBuffer(0) (Final Pass)
    Graphics->>Renderer: RenderOverlay2D() (UI Elements)
    Renderer->>Renderer: SwapBuffers()
```

Sources:
- [third_party/gfootball_engine/src/game_env.cpp:358-363]()
- [third_party/gfootball_engine/src/systems/graphics/rendering/opengl_renderer3d.cpp:80-139]()

The rendering process follows a deferred shading approach with multiple passes:
1. Geometry pass: Renders scene geometry to G-Buffers
2. Lighting pass: Applies lighting to the G-Buffers and stores results in accumulation buffer
3. Final pass: Combines everything and applies post-processing
4. Overlay pass: Renders 2D UI elements on top

## Game State Management

The game state is managed through a hierarchical structure of objects, with `GameEnv` at the top level. State synchronization between the Python layer and C++ engine is handled through serialization mechanisms.

```mermaid
graph TD
    subgraph "Game State Components"
        GameEnv["GameEnv"]
        GameEnv --> GameContext["GameContext"]
        GameEnv --> ScenarioConfig["scenario_config"]
        GameEnv --> GameConfig["game_config"]
        
        GameContext --> Step["step"]
        GameContext --> RNG["rng (deterministic)"]
        GameContext --> RNGNonDet["rng_non_deterministic"]
        
        GameEnv --> EnvState["EnvState"]
        EnvState --> GetState["GetState()"]
        EnvState --> SetState["SetState()"]
        EnvState --> ProcessState["ProcessState()"]
    end
```

Sources:
- [third_party/gfootball_engine/src/game_env.cpp:283-302]()
- [third_party/gfootball_engine/src/main.hpp:63-231]()
- [third_party/gfootball_engine/src/main.cpp:216-235]()

The engine provides mechanisms for saving and loading the complete game state, allowing for deterministic replay and analysis of gameplay. The state includes all necessary information about player positions, ball state, game score, and other relevant data.

## Controllers and Input System

The input system is based on the `AIControlledKeyboard` class, which provides an interface for controlling players through programmatic inputs. This allows both human and AI control of players.

```mermaid
graph TD
    subgraph "Controller System"
        AIControlledKeyboard["AIControlledKeyboard"]
        AIControlledKeyboard --> Buttons["buttons_pressed_[]"]
        AIControlledKeyboard --> Direction["direction_"]
        AIControlledKeyboard --> Mirror["mirror"]
        AIControlledKeyboard --> Disabled["disabled_"]
        
        Actions["GameEnv::action()"]
        Actions --> SetDirection["SetDirection()"]
        Actions --> SetButton["SetButton()"]
        Actions --> SetDisabled["SetDisabled()"]
        
        StickyActions["GameEnv::sticky_action_state()"]
        StickyActions --> GetButton["GetButton()"]
        StickyActions --> GetOriginalDirection["GetOriginalDirection()"]
    end
```

Sources:
- [third_party/gfootball_engine/src/ai/ai_keyboard.cpp:16-88]()
- [third_party/gfootball_engine/src/game_env.cpp:135-281]()

The controller system supports various actions such as movement, passing, shooting, and special actions like sliding tackles. The system is designed to be flexible, allowing for both "sticky" actions (that remain active until explicitly disabled) and "non-sticky" actions (that are active for a single frame).

## Physics and Simulation Step

The engine's simulation is updated through discrete steps, with each environment step consisting of multiple physics steps to ensure smooth and realistic simulation.

```mermaid
sequenceDiagram
    participant Env as "GameEnv"
    participant Context as "GameContext"
    participant GameTask as "gameTask"
    participant Match as "Match"
    
    Env->>Env: step()
    Note over Env: Calculate steps_to_do based on physics_steps_per_frame
    loop For each physics step
        Env->>Env: do_step(1)
        Env->>GameTask: ProcessPhase()
        GameTask->>Match: Update Physics & Game State
        
        alt Render current step (based on real_time)
            Env->>Env: render()
        end
    end
    
    alt Match IsInPlay
        Env->>Context: context->step++
        Env->>Controllers: ResetNotSticky()
    end
```

Sources:
- [third_party/gfootball_engine/src/game_env.cpp:32-41]()
- [third_party/gfootball_engine/src/game_env.cpp:304-349]()

The simulation is advanced in small time steps, with physics calculations performed for each step. In real-time mode, the engine adjusts the number of rendered frames based on performance to maintain a consistent simulation speed.

## Error Handling and Debugging

The engine includes a stacktrace system for debugging and error reporting, which helps identify issues in the C++ code when crashes occur.

```mermaid
graph TD
    subgraph "Error Handling"
        Stacktrace["install_stacktrace()"]
        Stacktrace --> SignalHandler["signal(SIGSEGV, handler)"]
        SignalHandler --> PrintStacktrace["print_stacktrace()"]
        
        Validation["DoValidation()"]
        Validation --> Tracker["tracker.verify()"]
        Tracker --> VerifySnapshot["verify_snapshot()"]
    end
```

Sources:
- [third_party/gfootball_engine/src/cmake/backtrace.cpp:14-41]()
- [third_party/gfootball_engine/src/main.cpp:51-56]()
- [third_party/gfootball_engine/src/main.cpp:188-214]()

The engine also provides a validation system that can be enabled for debugging purposes. When enabled, it verifies that the simulation steps are deterministic and consistent, which is crucial for reinforcement learning applications.

## Integration with Python

The game engine is exposed to Python through Boost.Python bindings, allowing it to be used as a reinforcement learning environment. The Python interface provides methods for controlling players, observing the game state, and managing the simulation.

```mermaid
graph TD
    subgraph "Python Integration"
        BoostPython["Boost.Python"]
        BoostPython --> GameEnvBindings["GameEnv Python Bindings"]
        
        GameEnvBindings --> StartGame["start_game()"]
        GameEnvBindings --> Reset["reset()"]
        GameEnvBindings --> Step["step()"]
        GameEnvBindings --> Action["action()"]
        GameEnvBindings --> GetInfo["get_info()"]
        GameEnvBindings --> GetFrame["get_frame()"]
        GameEnvBindings --> GetState["get_state()"]
        GameEnvBindings --> SetState["set_state()"]
    end
```

Sources:
- [third_party/gfootball_engine/CMakeLists.txt:103-124]()
- [third_party/gfootball_engine/src/game_env.cpp:64-303]()

These bindings allow the C++ engine to be controlled from Python, enabling researchers to use familiar machine learning frameworks with the football simulation.

## Conclusion

The Google Research Football game engine is a sophisticated system designed for reinforcement learning research. Its architecture balances performance, realism, and flexibility, making it suitable for a wide range of research applications. The engine's modular design and deterministic simulation capabilities are particularly valuable for machine learning experiments, allowing researchers to focus on algorithm development rather than environment implementation details.

---

# Page: Rendering System

# Rendering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [third_party/gfootball_engine/CMakeLists.txt](third_party/gfootball_engine/CMakeLists.txt)
- [third_party/gfootball_engine/ai.cpp](third_party/gfootball_engine/ai.cpp)
- [third_party/gfootball_engine/src/onthepitch/player/humanoid/humanoid.cpp](third_party/gfootball_engine/src/onthepitch/player/humanoid/humanoid.cpp)
- [third_party/gfootball_engine/src/systems/graphics/rendering/opengl_renderer3d.cpp](third_party/gfootball_engine/src/systems/graphics/rendering/opengl_renderer3d.cpp)
- [third_party/gfootball_engine/src/systems/graphics/rendering/opengl_renderer3d.hpp](third_party/gfootball_engine/src/systems/graphics/rendering/opengl_renderer3d.hpp)

</details>



## Purpose and Scope

The Rendering System in Google Research Football (GRF) handles the visual representation of the football simulation environment. It is responsible for rendering the field, players, ball, and UI elements, and supports both on-screen and off-screen rendering modes. This system is implemented as part of the C++ game engine and provides visual output that can be used both for human observation and as input for computer vision-based AI agents.

This document focuses on the OpenGL-based rendering implementation and its integration with the broader GRF architecture. For information about the overall Game Engine Architecture, see [Game Engine Architecture](#4).

Sources: [third_party/gfootball_engine/src/systems/graphics/rendering/opengl_renderer3d.hpp:28-161]()

## Architecture Overview

The Rendering System is built around the OpenGLRenderer3D class, which implements the Renderer3D interface to provide 3D rendering capabilities using OpenGL.

### Rendering System Architecture

```mermaid
graph TD
    subgraph "Core Rendering"
        A["OpenGLRenderer3D"] --> B["Context Management"]
        A --> C["Shader System"]
        A --> D["Buffer Management"]
        A --> E["View System"]
        A --> F["Texture System"]
        A --> G["Frame Buffer Operations"]
    end
    
    subgraph "Platform-Specific Context"
        B --> H["SDL Context (Windows/macOS/Linux)"]
        B --> I["EGL Context (Linux Headless)"]
    end
    
    subgraph "Integration Layer"
        A --> J["Frame Capture"]
        J --> K["Python API Interface"]
    end
    
    subgraph "Scene Management"
        L["Scene Objects"]
        M["Humanoid Rendering"]
        N["Environment Rendering"]
        L --> A
        M --> A
        N --> A
    end
```

Sources: [third_party/gfootball_engine/src/systems/graphics/rendering/opengl_renderer3d.hpp:28-161](), [third_party/gfootball_engine/src/systems/graphics/rendering/opengl_renderer3d.cpp:64-583]()

### Rendering Pipeline

```mermaid
graph LR
    A["Game State"] --> B["OpenGLRenderer3D"]
    B --> C["Context Setup"]
    C --> D["Shader Selection"]
    D --> E["Scene Setup"]
    E --> F["Object Rendering"]
    F --> G["Lighting"]
    G --> H["Post-Processing"]
    H --> I["Buffer Swap/Capture"]
    
    subgraph "Output"
        I --> J["On-screen Display"]
        I --> K["Frame Buffer (Off-screen)"]
        K --> L["Python API Access"]
    end
```

Sources: [third_party/gfootball_engine/src/systems/graphics/rendering/opengl_renderer3d.cpp:80-166]()

## Rendering Modes and Context Creation

GRF supports multiple rendering modes to accommodate different usage scenarios, from interactive gameplay to AI training environments.

### Rendering Modes

The system supports three primary rendering modes:

1. **On-screen Rendering**: Uses SDL to create a window and display the game
2. **Off-screen Rendering**: Renders to a buffer without displaying on screen (headless)
3. **Disabled Rendering**: Skips rendering entirely for maximum performance

### Context Creation

The rendering context is created differently depending on the platform and environment:

```mermaid
flowchart TD
    A["CreateContext()"] --> B{"Platform?"}
    B -->|"Linux"| C{"DISPLAY env var set?"}
    C -->|"Yes"| D["CreateContextSdl()"]
    C -->|"No"| E["CreateContextEgl() (Headless)"]
    B -->|"Windows/macOS"| D
    
    D --> F["Initialize SDL Window"]
    D --> G["Setup OpenGL Context"]
    D --> H["Load Shaders"]
    
    E --> I["Query EGL Devices"]
    E --> J["Create EGL Surface"]
    E --> K["Create EGL Context"]
    E --> H
```

When running in Linux environments without a display, the system automatically switches to EGL-based off-screen rendering, which is particularly useful for server environments and AI training.

Sources: [third_party/gfootball_engine/src/systems/graphics/rendering/opengl_renderer3d.cpp:378-582]()

## Core Components

### OpenGLRenderer3D Class

The `OpenGLRenderer3D` class is the central component of the rendering system, providing methods for:

- Creating and managing rendering contexts
- Setting up views and viewports
- Managing shaders and lighting
- Handling textures and buffers
- Rendering scene objects
- Capturing frames

```mermaid
classDiagram
    class Renderer3D {
        <<Interface>>
        +CreateContext()
        +Exit()
        +SwapBuffers()
        +RenderVertexBuffer()
        +RenderLights()
        +RenderOverlay2D()
    }
    
    class OpenGLRenderer3D {
        -context_width: int
        -context_height: int
        -FOV: float
        -shaders: map
        -views: vector
        +CreateContext(width, height, bpp, fullscreen)
        +Exit()
        +SwapBuffers()
        +CreateView()
        +DeleteView()
        +LoadShader()
        +UseShader()
        +SetMatrix()
        +CreateVertexBuffer()
        +UpdateVertexBuffer()
        +RenderVertexBuffer()
        +RenderLights()
        +RenderOverlay2D()
    }
    
    Renderer3D <|-- OpenGLRenderer3D
```

Sources: [third_party/gfootball_engine/src/systems/graphics/rendering/opengl_renderer3d.hpp:28-161](), [third_party/gfootball_engine/src/systems/graphics/rendering/opengl_renderer3d.cpp:64-103]()

### View System

The rendering system supports multiple views, each with its own position, size, and rendering parameters. Views are managed through:

- `CreateView()`: Creates a new view with specified parameters
- `GetView()`: Retrieves an existing view
- `DeleteView()`: Removes a view

Each view has its own frame buffer, G-buffer, and accumulation buffer for advanced rendering effects.

Sources: [third_party/gfootball_engine/src/systems/graphics/rendering/opengl_renderer3d.cpp:605-732]()

### Shader Management

The renderer uses GLSL shaders for different rendering purposes:

```
- simple: Basic rendering
- lighting: Light calculations
- ambient: Ambient lighting
- zphase: Depth calculations
- postprocess: Post-processing effects
- overlay: 2D overlays (UI elements)
```

Shaders are loaded during context initialization and can be selected using the `UseShader()` method.

Sources: [third_party/gfootball_engine/src/systems/graphics/rendering/opengl_renderer3d.cpp:558-563]()

### Buffer Management

The system uses various buffer types for rendering:

1. **Vertex Buffers**: Store geometry data
2. **Frame Buffers**: For off-screen rendering
3. **G-Buffers**: For deferred rendering techniques
4. **Overlay Buffers**: For 2D UI elements

Specialized simple buffers are used for overlay and quad rendering:

```mermaid
graph TD
    A["InitializeOverlayAndQuadBuffers()"] --> B["Create overlayBuffer"]
    A --> C["Create quadBuffer"]
    
    B --> D["RenderOverlay2D()"]
    C --> E["Fullscreen Effects"]
    
    F["CreateSimpleVertexBuffer()"] --> B
    F --> C
```

Sources: [third_party/gfootball_engine/src/systems/graphics/rendering/opengl_renderer3d.cpp:321-375]()

## Integration with Python

The rendering system integrates with the Python API to provide visual information that can be used by AI agents or for visualization purposes.

### Frame Capture and Access

```mermaid
sequenceDiagram
    participant Python as "Python Code"
    participant API as "GameEnv_Python"
    participant Renderer as "OpenGLRenderer3D"
    
    Python->>API: get_frame_python()
    API->>API: ContextHolder(this)
    API->>Renderer: get_frame()
    Renderer->>Renderer: SwapBuffers()
    Renderer->>Renderer: glReadPixels()
    Renderer-->>API: last_screen_
    API-->>Python: PyBytes_FromStringAndSize()
    
    Python->>API: render_python(swap_buffer)
    API->>API: ContextHolder(this)
    API->>Renderer: render(swap_buffer)
    opt swap_buffer is true
        Renderer->>Renderer: SwapBuffers()
    end
```

The Python API can:

1. Capture frames using `get_frame_python()`
2. Control rendering via `render_python()`
3. Access screen data as byte arrays for processing

Sources: [third_party/gfootball_engine/ai.cpp:34-67]()

### Rendering Control

The Python API provides control over rendering through the `GameConfig`:

- Enable/disable rendering
- Set resolution
- Control physics steps per frame

These settings can be adjusted based on the needs of the application or AI training process.

Sources: [third_party/gfootball_engine/ai.cpp:156-166]()

## Player and Object Rendering

### Humanoid Rendering

The rendering system works closely with the humanoid animation system to visualize players:

```mermaid
graph TD
    A["Humanoid::Process()"] --> B["CalculateSpatialState()"]
    B --> C["Apply Animations"]
    C --> D["Calculate Position/Orientation"]
    D --> E["Set animApplyBuffer"]
    
    F["OpenGLRenderer3D"] --> G["RenderVertexBuffer()"]
    G --> H["Apply Transformations"]
    H --> I["Render Meshes"]
    
    E -.-> H
```

Player models are animated through the humanoid system, which calculates positions and orientations that are then rendered by the OpenGLRenderer3D.

Sources: [third_party/gfootball_engine/src/onthepitch/player/humanoid/humanoid.cpp:85-767]()

## Performance Considerations

The rendering system includes several optimizations to maintain performance:

1. **Vertex Buffer Management**: Uses ping-pong buffers to avoid stalls
2. **Off-screen Rendering**: Can render headlessly for maximum performance in AI training
3. **Resolution Control**: Allows adjusting rendering resolution to balance quality and performance
4. **Disable Rendering**: Can completely disable rendering for maximum performance

Sources: [third_party/gfootball_engine/src/systems/graphics/rendering/opengl_renderer3d.cpp:991-1164]()

## Common Usage Patterns

### On-screen Rendering for Visualization

For visualizing games in a window:

```python
game_config = GameConfig.make()
game_config.render = e_RenderingMode.e_Onscreen
game_config.render_resolution_x = 800
game_config.render_resolution_y = 600
```

### Off-screen Rendering for AI Training

For capturing frames for AI agents without displaying:

```python
game_config = GameConfig.make()
game_config.render = e_RenderingMode.e_Offscreen
env = GameEnv()
# ...
observation = env.get_frame()  # Gets RGB frame data
```

### Headless Operation

For running without any rendering (fastest):

```python
game_config = GameConfig.make()
game_config.render = e_RenderingMode.e_Disabled
```

Sources: [third_party/gfootball_engine/ai.cpp:229-231]()

---

# Page: Game Rules and Physics

# Game Rules and Physics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gfootball/dump_to_txt.py](gfootball/dump_to_txt.py)
- [third_party/gfootball_engine/src/ai/ai_keyboard.cpp](third_party/gfootball_engine/src/ai/ai_keyboard.cpp)
- [third_party/gfootball_engine/src/base/math/bluntmath.cpp](third_party/gfootball_engine/src/base/math/bluntmath.cpp)
- [third_party/gfootball_engine/src/data/teamdata.cpp](third_party/gfootball_engine/src/data/teamdata.cpp)
- [third_party/gfootball_engine/src/game_env.cpp](third_party/gfootball_engine/src/game_env.cpp)
- [third_party/gfootball_engine/src/onthepitch/referee.cpp](third_party/gfootball_engine/src/onthepitch/referee.cpp)

</details>



This page describes how football (soccer) rules and physical simulations are implemented in the Google Research Football environment. It covers the game's physics engine, field coordinates, referee system, and rules enforcement mechanisms like offsides and fouls. For information about the rendering system, see [Rendering System](#4.1).

## Field Dimensions and Coordinate System

The Google Research Football environment uses a three-dimensional coordinate system to represent positions on the field.

```mermaid
graph TD
    subgraph "Field Coordinate System"
        A["Origin (0,0,0)"] --> B["X-axis: Length of field"]
        A --> C["Y-axis: Width of field"]
        A --> D["Z-axis: Height/Vertical"]
        
        B --> E["Positive X: Right side of field"]
        B --> F["Negative X: Left side of field"]
        C --> G["Positive Y: Upper side of field"] 
        C --> H["Negative Y: Lower side of field"]
    end
    
    subgraph "Key Field Dimensions"
        I["pitchHalfW: Half width of pitch"]
        J["pitchHalfH: Half height of pitch"]
        K["lineHalfW: Half width of field lines"]
    end
```

The environment uses scaling factors to convert between internal coordinates (used by the physics engine) and environment coordinates (used by agents). These scaling factors are defined as `X_FIELD_SCALE`, `Y_FIELD_SCALE`, and `Z_FIELD_SCALE`.

```
Field dimensions (internal):
- Width: 2 * pitchHalfW
- Height: 2 * pitchHalfH
- Penalty area: 16.5 units from goal line, 20.15 units wide
```

Sources: [third_party/gfootball_engine/src/game_env.cpp:43-56]()

## Game Flow and Match Phases

The football match progresses through several phases, managed by the referee system.

```mermaid
stateDiagram-v2
    [*] --> PreMatch: Initialize
    PreMatch --> "1stHalf": Kickoff
    "1stHalf" --> "2ndHalf": Half-time
    "2ndHalf" --> [*]: Full-time
    
    state "1stHalf" {
        NormalPlay1 --> SetPiece1: Ball out/Foul/Goal
        SetPiece1 --> NormalPlay1: Ball touched
    }
    
    state "2ndHalf" {
        NormalPlay2 --> SetPiece2: Ball out/Foul/Goal
        SetPiece2 --> NormalPlay2: Ball touched
    }
```

The match time is tracked in milliseconds, with a configurable duration for each half. The transition from first half to second half occurs when the match time exceeds `1800 * scenario_config.second_half` milliseconds.

Sources: [third_party/gfootball_engine/src/onthepitch/referee.cpp:99-118]()

## Set Pieces and Rules Enforcement

### Set Piece Types

The game implements various set pieces according to football rules:

| Set Piece | Trigger Condition | Ball Placement |
|-----------|-------------------|----------------|
| Kick-off | Start of match, after goal | Center of field |
| Goal kick | Ball out over goal line, last touched by attacking team | Near goal area |
| Corner | Ball out over goal line, last touched by defending team | Corner position |
| Throw-in | Ball out over sideline | Where ball went out |
| Free kick | Foul committed | Foul location |
| Penalty | Foul in penalty area | Penalty spot |

Set pieces follow a three-phase process:
1. Stop phase: Play is stopped, set piece is determined
2. Prepare phase: Players are positioned correctly
3. Start phase: Play resumes when taker touches the ball

```mermaid
flowchart TD
    A["Referee::Process()"] --> B{"Check game conditions"}
    B -->|"Ball out of bounds"| C{"Side or goal line?"}
    C -->|"Side line"| D["ThrowIn"]
    C -->|"Goal line"| E{"Last touch?"}
    E -->|"Attacking team"| F["GoalKick"]
    E -->|"Defending team"| G["Corner"]
    B -->|"Foul detected"| H{"In penalty area?"}
    H -->|"Yes"| I["Penalty"]
    H -->|"No"| J["FreeKick"]
    B -->|"Goal scored"| K["KickOff"]
    
    D --> L["PrepareSetPiece()"]
    F --> L
    G --> L
    I --> L
    J --> L
    K --> L
    
    L --> M["ResetSituation()"]
    M --> N["Teams::PrepareSetPiece()"]
    N --> O["Start play when ready"]
```

Sources: [third_party/gfootball_engine/src/onthepitch/referee.cpp:273-298](), [third_party/gfootball_engine/src/onthepitch/referee.cpp:93-268]()

### Foul System

The referee detects fouls based on player interactions, with different severity levels:

1. Type 1: Standard foul - Free kick
2. Type 2: Yellow card foul - Free kick + yellow card
3. Type 3: Red card foul - Free kick + red card

```mermaid
flowchart TD
    A["TripNotice()"] --> B{"Tackle type?"}
    B -->|"Standing tackle"| C{"Close to ball & interfering?"}
    C -->|"Yes"| D["Record foul: Type 1"]
    B -->|"Sliding tackle"| E{"Calculate severity"}
    E -->|"Severity > 1.0"| F["Record foul: Type 1"]
    E -->|"Severity > 1.4"| G["Record foul: Type 2"]
    E -->|"Severity > 2.0"| H["Record foul: Type 3"]
    
    I["CheckFoul()"] --> J{"Foul recorded?"}
    J -->|"No"| K["Return false"]
    J -->|"Yes"| L{"Advantage?"}
    L -->|"Yes"| M{"Still advantage?"}
    M -->|"Yes"| K
    M -->|"No"| N["Process foul"]
    L -->|"No"| N
    
    N --> O{"In penalty area?"}
    O -->|"Yes"| P["Setup penalty"]
    O -->|"No"| Q["Setup free kick"]
    P --> R["Apply cards if needed"]
    Q --> R
```

Foul severity for sliding tackles is calculated based on:
- Timing of the tackle
- Distance to the ball
- Direction (from behind is more severe)

The "advantage rule" allows play to continue when a foul occurs but the fouled team maintains possession, giving them an opportunity to continue their attack.

Sources: [third_party/gfootball_engine/src/onthepitch/referee.cpp:377-443](), [third_party/gfootball_engine/src/onthepitch/referee.cpp:460-559]()

### Offside Detection

The offside rule is implemented through a two-step process:

1. When a player passes the ball, all teammates in offside positions are recorded
2. If one of these players receives the ball, an offside is called

```mermaid
flowchart TD
    A["BallTouched()"] --> B{"Offsides enabled?"}
    B -->|"No"| C["Return"]
    B -->|"Yes"| D{"Player receiving was in offside list?"}
    D -->|"No"| E["Clear offside list"]
    D -->|"Yes"| F["Call offside free kick"]
    
    E --> G{"In active play?"}
    G -->|"Yes"| H["Calculate offside line"]
    H --> I["Mark players beyond line"]
    I --> J["Store in offsidePlayers list"]
```

An offside position is determined by comparing the player's position with the "offside line" (typically the position of the second-last defender). The function `AI_GetOffsideLine()` calculates this position dynamically during play.

Sources: [third_party/gfootball_engine/src/onthepitch/referee.cpp:309-375]()

## Physics Simulation

### Simulation Cycle

The physics simulation runs in discrete time steps, with a configurable number of steps per frame.

```mermaid
flowchart TD
    A["GameEnv::step()"] --> B{"Real-time mode?"}
    B -->|"Yes"| C["Loop through steps with timing"]
    B -->|"No"| D["Do all steps at once"]
    
    C --> E["do_step()"]
    D --> E
    
    E --> F["context->gameTask->ProcessPhase()"]
    F --> G["Update player positions"]
    F --> H["Update ball physics"]
    F --> I["Process collisions"]
    F --> J["Apply rules (referee)"]
    
    K["Optional rendering"] --> L["Update controllers"]
    L --> M["Reset non-sticky actions"]
```

In real-time mode, the environment adjusts the number of rendered frames based on performance, to maintain a consistent simulation speed.

Sources: [third_party/gfootball_engine/src/game_env.cpp:304-349]()

### Player Control and Physics

Player movement is controlled through a combination of direction vectors and button states:

```mermaid
flowchart TD
    A["Agent action"] --> B["GameEnv::action()"]
    B --> C["AIControlledKeyboard"]
    
    C --> D["SetDirection()"]
    C --> E["SetButton()"]
    
    D --> F["direction_ vector"]
    E --> G["buttons_pressed_ array"]
    
    F --> H["Determine player movement"]
    G --> I["Trigger special actions"]
    I --> J["Shot/Pass/Tackle/etc."]
```

The control system distinguishes between:
- Direction controls (8 directions + idle)
- Action buttons (pass, shoot, sprint, etc.)
- Sticky actions (continue until released)
- Non-sticky actions (single-press events)

Sources: [third_party/gfootball_engine/src/ai/ai_keyboard.cpp:21-69](), [third_party/gfootball_engine/src/game_env.cpp:135-281]()

### Mathematical Foundation

The physics system relies on several core mathematical operations:

| Function | Purpose |
|----------|---------|
| `clamp()` | Restrict values to min/max range |
| `NormalizedClamp()` | Scale value to 0-1 range |
| `dot_product()` | Calculate vector dot product |
| `normalize()` | Convert to unit vector |
| `Vector3` | Three-dimensional vector with operations |

These functions support various physics calculations including:
- Collision detection
- Movement constraints
- Ball trajectory physics
- Player movement dynamics

Sources: [third_party/gfootball_engine/src/base/math/bluntmath.cpp:28-98]()

## Formation and Positioning

Player positions on the field are determined by team formations, with adjustments based on game context.

```mermaid
flowchart TD
    A["TeamData"] --> B["Default formations"]
    B --> C["Role-based positioning"]
    C --> D["Position adjustments"]
    
    E["Player roles"] --> F{Role type}
    F -->|"GK"| G["Goalkeeper position"]
    F -->|"CB/LB/RB"| H["Defender positions"]
    F -->|"DM/CM/LM/RM/AM"| I["Midfielder positions"]
    F -->|"CF"| J["Forward position"]
    
    K["Match situation"] --> L["Dynamic positioning"]
    L --> M["Attacking formation"]
    L --> N["Defensive formation"]
```

Formations are constructed to maintain minimum distances between players to prevent overcrowding, using an iterative adjustment algorithm.

Sources: [third_party/gfootball_engine/src/data/teamdata.cpp:26-307]()

## Environment Configuration

The physics and rules can be customized through scenario configuration:

| Parameter | Effect |
|-----------|--------|
| `offsides` | Enable/disable offside rule |
| `real_time` | Run in real-time or at maximum speed |
| `second_half` | Duration of second half |
| `ball_position` | Initial ball placement |
| `physics_steps_per_frame` | Physics simulation granularity |

These settings allow researchers to create custom scenarios with modified rules for specific research purposes.

Sources: [third_party/gfootball_engine/src/game_env.cpp:64-91](), [third_party/gfootball_engine/src/onthepitch/referee.cpp:99-118]()

---

# Page: Usage Examples

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gfootball/colabs/gfootball_example_from_prebuild.ipynb](gfootball/colabs/gfootball_example_from_prebuild.ipynb)
- [gfootball/colabs/gfootball_example_from_scratch.ipynb](gfootball/colabs/gfootball_example_from_scratch.ipynb)

</details>



This document provides practical examples of how to use the Google Research Football (GRF) environment for reinforcement learning research and experimentation. It covers basic environment interaction, configurations, observation types, action spaces, rendering options, and advanced usage patterns. For installation instructions, see [Installation](#2).

## Basic Environment Interaction

The most basic interaction with the GRF environment follows the standard gym interface pattern. Here's a minimal example showing how to create an environment, reset it, and take random actions:

```python
import gfootball.env as football_env

# Create a simple environment with the academy_empty_goal_close scenario
env = football_env.create_environment(
    env_name="academy_empty_goal_close", 
    stacked=False,
    logdir='/tmp/football', 
    write_goal_dumps=False, 
    write_full_episode_dumps=False, 
    render=False
)

# Reset the environment to get initial observation
env.reset()

# Run random actions for some steps
steps = 0
while True:
    # Sample a random action from the action space
    obs, rew, done, info = env.step(env.action_space.sample())
    steps += 1
    
    # Optional: print progress
    if steps % 100 == 0:
        print(f"Step {steps} Reward: {rew}")
        
    # Check if episode is done
    if done:
        break

print(f"Steps: {steps} Reward: {rew:.2f}")
```

This pattern forms the foundation for any interaction with the environment.

Sources: [gfootball/colabs/gfootball_example_from_prebuild.ipynb:80-92]()

## Environment Interaction Flow

The following diagram illustrates the standard interaction flow between an agent and the GRF environment:

```mermaid
sequenceDiagram
    participant Agent as "AI Agent"
    participant Env as "football_env"
    participant Core as "football_env_core"
    participant Engine as "C++ Game Engine"
    
    Agent->>Env: reset()
    Env->>Core: reset()
    Core->>Engine: reset(scenario_config)
    Engine-->>Core: initial_observation
    Core-->>Env: processed_observation
    Env-->>Agent: initial_state
    
    loop Until done=True
        Agent->>Env: step(action)
        Env->>Core: step(action)
        Core->>Engine: action(players, action_id)
        Engine->>Engine: simulate()
        Engine-->>Core: raw_observation, reward, done, info
        Core-->>Env: processed_observation, reward, done, info
        Env-->>Agent: observation, reward, done, info
    end
```

Sources: [gfootball/colabs/gfootball_example_from_prebuild.ipynb:80-92]()

## Environment Configuration Options

The `create_environment` function provides numerous configuration options to customize the environment:

```python
env = football_env.create_environment(
    # Basic configuration
    env_name="11_vs_11_stochastic",  # Scenario name
    stacked=False,                   # Whether to stack multiple frames
    
    # Observation options
    representation="simple115",      # Observation representation type
    
    # Logging options
    logdir='/tmp/football',          # Directory for logs
    write_goal_dumps=False,          # Whether to write goal dumps
    write_full_episode_dumps=False,  # Whether to write full episode dumps
    dump_frequency=1,                # How often to write dumps
    
    # Rendering options
    render=False,                    # Whether to render the game
    
    # Multi-agent options
    number_of_left_players_agent_controls=1,  # Number of left players controlled
    number_of_right_players_agent_controls=0, # Number of right players controlled
    
    # Control options
    other_config_options={}          # Other configuration options
)
```

The following diagram shows the key configuration components:

```mermaid
graph TD
    subgraph "Environment Configuration"
        A["env_name"] --> B["Scenario Selection"]
        C["representation"] --> D["Observation Type"]
        E["rewards"] --> F["Reward Function"]
        G["stacked"] --> H["Frame Stacking"]
        I["number_of_left/right_players_agent_controls"] --> J["Multi-Agent Setup"]
        K["logdir"] --> L["Logging Directory"]
        M["write_goal/full_episode_dumps"] --> N["Event Recording"]
        O["render"] --> P["Visualization"]
    end
    
    B --> Q["football_env.create_environment()"]
    D --> Q
    F --> Q
    H --> Q
    J --> Q
    L --> Q
    N --> Q
    P --> Q
```

Sources: [gfootball/colabs/gfootball_example_from_prebuild.ipynb:80-92]()

## Available Scenarios

GRF comes with a variety of built-in scenarios, ranging from simple skill-focused tasks to full matches:

| Scenario Name | Description | Difficulty |
|---------------|-------------|------------|
| academy_empty_goal_close | Score from close range with no goalkeeper | Beginner |
| academy_empty_goal | Score with no goalkeeper | Beginner |
| academy_run_to_score | Run to a good position and score | Beginner |
| academy_run_to_score_with_keeper | Run to a good position and score with keeper | Intermediate |
| academy_pass_and_shoot_with_keeper | Pass to teammate and score with keeper | Intermediate |
| academy_corner | Score from a corner situation | Intermediate |
| 11_vs_11_stochastic | Full game with 11 players on each team | Advanced |
| 11_vs_11_kaggle | Kaggle competition version | Advanced |

You can specify these scenarios using the `env_name` parameter:

```python
# Create an environment with the academy_corner scenario
env = football_env.create_environment(env_name="academy_corner")
```

Sources: [gfootball/colabs/gfootball_example_from_prebuild.ipynb:80-92]()

## Observation Types

GRF supports multiple observation types that provide different representations of the game state:

```mermaid
graph TD
    subgraph "Observation Formats"
        A["Simple115"] --> D["Dense Vector (115 values)"]
        B["Pixels"] --> E["RGB Rendered Game (720x1280x3)"]
        C["SMM"] --> F["Simplified Spatial Maps (Multiple 72x96 channels)"]
    end
    
    subgraph "Wrapper Classes"
        G["SimpleStateWrapper"]
        H["PixelsStateWrapper"]
        I["SMMWrapper"]
    end
    
    D --> G
    E --> H
    F --> I
    
    G --> J["Agent Policy"]
    H --> J
    I --> J
```

Each observation type can be selected using the `representation` parameter:

```python
# Dense vector representation (default)
env_simple = football_env.create_environment(
    env_name="academy_empty_goal_close",
    representation="simple115"
)

# Pixel-based representation
env_pixels = football_env.create_environment(
    env_name="academy_empty_goal_close",
    representation="pixels"
)

# Simplified Match Mode (SMM) representation
env_smm = football_env.create_environment(
    env_name="academy_empty_goal_close",
    representation="extracted"
)
```

Sources: [gfootball/colabs/gfootball_example_from_prebuild.ipynb:80-92]()

## Action Spaces

GRF provides different action spaces of varying complexity:

| Action Set | Description | Number of Actions |
|------------|-------------|------------------|
| default | Basic actions (move, shoot, pass, etc.) | 19 |
| full | Full control with more fine-grained actions | 21+ |

You can select the action set when creating the environment:

```python
# Default action set
env_default = football_env.create_environment(
    env_name="academy_empty_goal_close",
    action_set="default"
)

# Full action set
env_full = football_env.create_environment(
    env_name="academy_empty_goal_close",
    action_set="full"
)
```

To take an action, simply call the `step` method with an action ID:

```python
# Take the "idle" action (do nothing)
observation, reward, done, info = env.step(0)

# Take the "top" action (move up)
observation, reward, done, info = env.step(1)

# Take the "shoot" action 
observation, reward, done, info = env.step(12)
```

Sources: [gfootball/colabs/gfootball_example_from_prebuild.ipynb:80-92]()

## Advanced Usage Examples

### Multi-Agent Control

You can control multiple players on a team:

```python
# Control 3 players on the left team
env_multi = football_env.create_environment(
    env_name="academy_3_vs_1_with_keeper",
    number_of_left_players_agent_controls=3
)

# After reset, you get one observation per controlled player
observations = env_multi.reset()

# When taking a step, provide one action per controlled player
actions = [env_multi.action_space.sample() for _ in range(3)]
observations, rewards, done, info = env_multi.step(actions)
```

### Recording Episodes

You can record episodes for later analysis:

```python
# Enable full episode recording
env_record = football_env.create_environment(
    env_name="academy_empty_goal_close",
    logdir='/tmp/football_recordings',
    write_full_episode_dumps=True,
    dump_frequency=1
)
```

### Custom Reward Functions

GRF supports different reward functions:

```python
# Use the scoring,checkpoints reward
env_reward = football_env.create_environment(
    env_name="academy_empty_goal_close",
    rewards="scoring,checkpoints"
)

# Available rewards include:
# - scoring: +1 for goal, -1 for opponent goal
# - checkpoints: additional rewards for moving toward goal
# - scoring,checkpoints: combination of both
```

```mermaid
graph TD
    subgraph "Advanced Features"
        A["Multi-Agent Control"] --> G["Cooperative/Competitive Policies"]
        B["Episode Recording"] --> H["Analysis & Visualization"]
        C["Custom Rewards"] --> I["Task-Specific Training"]
        D["Replay System"] --> J["Imitation Learning"]
        E["State Saving/Loading"] --> K["Environment Checkpointing"]
        F["Scenario Configuration"] --> L["Custom Training Scenarios"]
    end
    
    G --> M["Research Applications"]
    H --> M
    I --> M
    J --> M
    K --> M
    L --> M
```

Sources: [gfootball/colabs/gfootball_example_from_prebuild.ipynb:80-92]()

## Using the Environment in Google Colab

GRF can be easily used in Google Colab, which is particularly useful for running experiments without needing to set up a local environment. The following steps show how to install and run GRF in Colab:

```python
# Install dependencies
!apt-get update
!apt-get install libsdl2-gfx-dev libsdl2-ttf-dev

# Clone the repository
!git clone -b v2.9 https://github.com/google-research/football.git
!mkdir -p football/third_party/gfootball_engine/lib

# Download pre-built engine binary
!wget https://storage.googleapis.com/gfootball/prebuilt_gameplayfootball_v2.8.so -O football/third_party/gfootball_engine/lib/prebuilt_gameplayfootball.so

# Install the package
!cd football && GFOOTBALL_USE_PREBUILT_SO=1 python3 -m pip install .
```

Sources: [gfootball/colabs/gfootball_example_from_prebuild.ipynb:44-53]()

## Performance Considerations

When running GRF, consider these performance tips:

1. **Rendering:** Disable rendering (`render=False`) during training to improve performance
2. **Observation Type:** Simple115 is much faster than pixels or SMM
3. **Dump Frequency:** Set appropriate `dump_frequency` to avoid excessive disk I/O
4. **Stacking:** Disable stacking (`stacked=False`) if you don't need frame history

These optimizations can significantly improve training speed, especially on resource-constrained systems.

Sources: [gfootball/colabs/gfootball_example_from_prebuild.ipynb:80-92]()

## Integration with ML Frameworks

GRF follows the OpenAI Gym interface, making it easy to integrate with popular ML frameworks:

```python
# Example with a simple random policy
import numpy as np
import gfootball.env as football_env

env = football_env.create_environment(env_name="academy_empty_goal_close")
obs = env.reset()

# Run for 1000 steps or until episode ends
for _ in range(1000):
    # Replace this with your ML model's action selection
    action = env.action_space.sample()
    
    # Take a step in the environment
    obs, reward, done, info = env.step(action)
    
    if done:
        break
```

For more complex integrations with frameworks like TensorFlow or PyTorch, see the corresponding framework documentation on using OpenAI Gym environments.

Sources: [gfootball/colabs/gfootball_example_from_prebuild.ipynb:80-92]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gfootball/env/football_env_core.py](gfootball/env/football_env_core.py)
- [gfootball/env/football_env_test.py](gfootball/env/football_env_test.py)
- [gfootball/env/observation_processor.py](gfootball/env/observation_processor.py)

</details>



The Google Research Football (GRF) environment provides several advanced features that enable researchers to implement complex reinforcement learning experiments, debug behaviors, capture environment states, and analyze agent performance. This document covers the key advanced features of the GRF environment, including state management, environment dumps, custom rendering options, and observation processing capabilities.

For basic environment usage and API information, see [Environment API](#3).

## State Management

The GRF environment offers a powerful state management system that allows you to capture, save, and restore the complete state of a football game. This feature is particularly useful for:

- Implementing experience replay with exact state reproduction
- Creating demonstrations from specific game situations
- Debugging agent behavior from particular game states
- Implementing Monte Carlo Tree Search or similar algorithms that require state rollbacks

```mermaid
sequenceDiagram
    participant Agent as "RL Agent"
    participant Env as "FootballEnv"
    participant Core as "FootballEnvCore"
    participant Engine as "GameEngine"
    
    Agent->>Env: get_state()
    Env->>Core: get_state(to_pickle)
    Core->>Engine: get_state(pickle)
    Engine-->>Core: serialized state
    Core-->>Env: state
    Env-->>Agent: state
    
    Note over Agent,Engine: Later in training...
    
    Agent->>Env: set_state(state)
    Env->>Core: set_state(state)
    Core->>Engine: set_state(state)
    Engine-->>Core: unpickled state
    Core-->>Env: restore complete
    Env-->>Agent: unpickled state
```

Sources: [gfootball/env/football_env_core.py:386-404]()

The state includes:
- Game state (ball position, player positions, score, etc.)
- Environment state (previous score difference, game mode, etc.)
- Observation history
- Sticky action states

Example usage:

```python
# Save the current state
state = env.get_state()

# Run some steps
for _ in range(10):
    obs, reward, done, info = env.step(action)
    
# Restore to the previous state
env.set_state(state)
```

State management works across episode boundaries, meaning you can restore a state even after calling `reset()` or after an episode terminates with `done=True`.

Sources: [gfootball/env/football_env_test.py:410-452](), [gfootball/env/football_env_test.py:659-686]()

## Environment Dumps and Replays

GRF provides a comprehensive dump system for capturing episodes or specific game events for later analysis. These dumps can include:

1. Full episode recordings
2. Video files of gameplay
3. Observation data for replay
4. Debug information

```mermaid
graph TD
    subgraph "Dump Configuration"
        A["DumpConfig"] --> B["Max Count: Limit on dumps"]
        A --> C["Steps Before: History length"]
        A --> D["Steps After: Future frames"]
        A --> E["Min Frequency: Time between dumps"]
    end
    
    subgraph "Dump Triggers"
        F["Score Event"] --> J["Dump"]
        G["Episode End"] --> J
        H["Manual Trigger"] --> J
        I["Shutdown"] --> J
    end
    
    subgraph "Dump Output"
        J --> K["Video Recording (.avi/.webm)"]
        J --> L["Serialized Observations (.dump)"]
        J --> M["Debug Information"]
    end
    
    N["ObservationProcessor"] --> A
    N --> J
```

Sources: [gfootball/env/observation_processor.py:50-65](), [gfootball/env/observation_processor.py:202-362]()

The environment automatically creates dumps in several scenarios:
- When a goal is scored (`'score'` dump)
- When the opponent scores (`'lost_score'` dump)
- When an episode ends (`'episode_done'` dump)
- When the environment shuts down (`'shutdown'` dump)

You can also manually trigger dumps at any point:

```python
env.write_dump('custom_event')
```

Dump configuration can be set through the environment config:

```python
env = gfootball.env.create_environment(
    dump_full_episodes=True,
    dump_scores=True,
    tracesdir='/path/to/traces'
)
```

The dumps are written to the specified `tracesdir` directory and include:
- `.dump` files: Serialized observations and debug information
- Video files: Visual recordings of the episode in the specified format

The dump system uses a buffer to maintain the history of observations, allowing it to include frames that occurred before the dump was triggered.

Sources: [gfootball/env/observation_processor.py:404-524](), [gfootball/env/football_env_core.py:409-410]()

## Custom Rendering and Visualization

GRF provides flexible rendering capabilities that allow you to visualize the environment in different ways:

```mermaid
graph TD
    subgraph "Rendering Modes"
        A["Dynamic Rendering"] --> B["Enable/Disable on demand"]
        C["Fixed Resolution"] --> D["Configure width/height"]
        E["Output Formats"] --> F["RGB Array"]
        E --> G["Human Display"]
    end
    
    subgraph "Visualization Elements"
        H["Game Stats"] --> I["Score"]
        H --> J["Ball Possession"]
        H --> K["Step Counter"]
        L["Player Info"] --> M["Sticky Actions"]
        L --> N["Directions"]
        L --> O["Active Players"]
    end
    
    P["TextWriter"] --> H
    P --> L
    Q["render()"] --> A
    Q --> E
    R["disable_render()"] --> B
```

Sources: [gfootball/env/football_env_core.py:412-446](), [gfootball/env/observation_processor.py:67-196]()

The rendering system allows:

1. **Dynamic rendering**: Enable or disable rendering on demand using `env.render()` and `env.disable_render()`
2. **Custom display statistics**: Add debug text and information to the rendered frames
3. **Multiple rendering formats**: Get frames as RGB arrays or display them directly

Example of enabling rendering and adding custom statistics:

```python
# Enable rendering
env.render()

# Configure custom display stats
env_config = {
    'custom_display_stats': ['Agent Score: 0.75', 'Step: 1000'],
    'display_game_stats': True
}
```

The rendering system includes a `TextWriter` class that provides methods for adding text, tables, and arrows to the rendered frames, making it easy to visualize complex game states and agent information.

Sources: [gfootball/env/observation_processor.py:67-196](), [gfootball/env/football_env_test.py:285-305]()

## Observation Processing and Debugging

The GRF environment provides advanced observation processing capabilities through the `ObservationProcessor` class:

```mermaid
flowchart TD
    subgraph "Observation Flow"
        A["Raw Game State"] --> B["ObservationProcessor"]
        B --> C["ObservationState"]
        C --> D["Processed Observation"]
        C --> E["Debug Information"]
        C --> F["Reward Signal"]
        C --> G["Additional Frames"]
    end
    
    subgraph "Debugging Features"
        H["add_debug()"] --> E
        I["add_frame()"] --> G
        J["write_dump()"] --> K["Dumps"]
    end
    
    L["Environment State"] --> A
    B --> M["Agent"]
    K --> N["Analysis Tools"]
```

Sources: [gfootball/env/observation_processor.py:365-402](), [gfootball/env/observation_processor.py:403-525]()

The observation processor:

1. Maintains a history of observations for dump creation
2. Allows adding debug information to observations
3. Processes raw observations into the format expected by agents
4. Manages the creation of dumps based on configurable triggers

You can use the observation processor to add custom debug information:

```python
# Access via env._trace in custom wrappers
env._trace.add_debug("Custom debug message")
```

The observation processor also implements trajectory tracking that monitors game events like ball possession changes, score changes, and game mode changes, which can be used to implement custom rewards or debugging information.

Sources: [gfootball/env/football_env_core.py:153-271]()

## Tracker Setup and Validation

GRF includes a tracker system for validating environment behavior and measuring performance:

```python
env.tracker_setup(start, end)
```

This feature is primarily used for testing but can be valuable for validating that environment behavior is consistent across different runs or configurations.

Sources: [gfootball/env/football_env_test.py:84-91](), [gfootball/env/football_env_core.py:406-407]()

## Event Handling and Game Logic

The environment includes advanced event handling for detecting and responding to game events:

```mermaid
graph TD
    subgraph "Game Events"
        A["Score Change"] --> H["Reward Signal"]
        B["Possession Change"] --> I["Episode Termination"]
        C["Game Mode Change"] --> J["Game Flow Control"]
        D["Out of Play"] --> I
        E["Time Limit"] --> I
    end
    
    subgraph "Configuration Options"
        F["end_episode_on_score"] --> A
        G["end_episode_on_out_of_play"] --> D
        K["end_episode_on_possession_change"] --> B
        L["game_duration"] --> E
    end
    
    M["Environment Step"] --> A
    M --> B
    M --> C
    M --> D
    M --> E
```

Sources: [gfootball/env/football_env_core.py:201-240]()

These event handlers can be configured through the environment configuration:

```python
env = gfootball.env.create_environment(
    end_episode_on_score=True,
    end_episode_on_out_of_play=True,
    end_episode_on_possession_change=True,
    game_duration=1000
)
```

This allows for creating custom scenarios with specific termination conditions and reward structures.

## Integration with Custom Wrappers

Many of these advanced features can be extended through custom environment wrappers. For more information on creating custom wrappers, see [Custom Wrappers](#6.1).

Sources: [gfootball/env/football_env_test.py:138-214]()

---

# Page: Custom Wrappers

# Custom Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gfootball/__init__.py](gfootball/__init__.py)
- [gfootball/doc/api.md](gfootball/doc/api.md)
- [gfootball/env/football_env_test.py](gfootball/env/football_env_test.py)
- [gfootball/env/wrappers.py](gfootball/env/wrappers.py)
- [third_party/gfootball_engine/__init__.py](third_party/gfootball_engine/__init__.py)

</details>



## Purpose and Scope

This document describes the custom environment wrappers available in the Google Research Football (GRF) environment. Wrappers provide a way to modify the environment's behavior, observation space, or reward structure without altering the underlying implementation. They are commonly used to transform observations into formats suitable for different machine learning algorithms, implement custom reward mechanisms, or add additional functionality like state saving/loading.

For information about the basic environment API, see [Environment API](#3).

```mermaid
graph TD
    subgraph "Wrapper Architecture"
        A["BaseEnvironment (football_env.py)"] --> B["Wrapper Layer"]
        B --> C["Agent"]
        
        subgraph "Wrapper Types"
            D["Observation Wrappers"]
            E["Reward Wrappers"]
            F["State Management Wrappers"]
            G["Multi-Agent Wrappers"]
        end
        
        B --> D
        B --> E
        B --> F
        B --> G
    end
```

Sources: [gfootball/env/wrappers.py:15-28]()

## Wrapper Types

GRF implements several wrapper types that follow the OpenAI Gym wrapper pattern. These wrappers can be stacked to create more complex environment transformations.

```mermaid
classDiagram
    class gym.Wrapper {
        +env
        +reset()
        +step(action)
    }
    
    class gym.ObservationWrapper {
        +observation(obs)
    }
    
    class gym.RewardWrapper {
        +reward(reward)
    }
    
    gym.Wrapper <|-- gym.ObservationWrapper
    gym.Wrapper <|-- gym.RewardWrapper
    
    gym.ObservationWrapper <|-- Simple115StateWrapper
    gym.ObservationWrapper <|-- PixelsStateWrapper
    gym.ObservationWrapper <|-- SMMWrapper
    gym.ObservationWrapper <|-- SingleAgentObservationWrapper
    
    gym.RewardWrapper <|-- SingleAgentRewardWrapper
    gym.RewardWrapper <|-- CheckpointRewardWrapper
    
    gym.Wrapper <|-- GetStateWrapper
    gym.Wrapper <|-- PeriodicDumpWriter
    gym.Wrapper <|-- FrameStack
    gym.Wrapper <|-- MultiAgentToSingleAgent
```

Sources: [gfootball/env/wrappers.py:30-438]()

### Observation Wrappers

Observation wrappers modify the format of observations returned by the environment. GRF provides several observation wrappers for different representation formats.

#### Simple115StateWrapper

Converts the raw observation into a 115-dimensional feature vector. This representation is often more suitable for fully connected neural networks.

```mermaid
graph LR
    A["Raw Observation"] --> B["Simple115StateWrapper"]
    B --> C["115-D Feature Vector"]
    
    subgraph "115-D Feature Vector Components"
        D["Player Positions (88)"]
        E["Ball Position (2)"]
        F["Ball Direction (2)"]
        G["Ball Ownership (3)"]
        H["Active Player (11)"]
        I["Game Mode (7)"]
    end
```

Sources: [gfootball/env/wrappers.py:96-188]()

The representation includes:
- Player positions and directions (88 values)
- Ball position and direction (4 values)
- Ball ownership encoding (3 values)
- Active player one-hot encoding (11 values)
- Game mode one-hot encoding (7 values)

The wrapper supports two modes:
- Regular mode (`fixed_positions=False`): Player positions depend on team size
- Fixed positions mode (`fixed_positions=True`, used in simple115v2): Player positions are fixed regardless of team size

#### PixelsStateWrapper

Converts the observation into pixel-based representation. Requires rendering to be enabled.

```mermaid
graph LR
    A["Raw Observation"] --> B["PixelsStateWrapper"]
    B --> C["Pixel Representation"]
    
    subgraph "Processing Steps"
        D["Extract Frame"]
        E["Convert to Grayscale (optional)"]
        F["Resize to Channel Dimensions"]
    end
```

Sources: [gfootball/env/wrappers.py:191-225]()

The wrapper supports:
- RGB or grayscale representations
- Customizable resolution through `channel_dimensions` parameter

#### SMMWrapper

Converts observations into a Spatial Minimap (SMM) representation, which provides a top-down view of the game suited for convolutional neural networks.

```mermaid
graph LR
    A["Raw Observation"] --> B["SMMWrapper"]
    B --> C["Spatial Minimap"]
    
    subgraph "SMM Layers"
        D["Ball"]
        E["Left Team"]
        F["Right Team"]
        G["Active Player"]
        H["Game Mode"]
    end
```

Sources: [gfootball/env/wrappers.py:228-248]()

#### SingleAgentObservationWrapper

Simplifies multi-agent observations by returning only the observation for the first agent.

Sources: [gfootball/env/wrappers.py:251-262]()

### Reward Wrappers

Reward wrappers modify the reward signals returned by the environment.

#### SingleAgentRewardWrapper

Returns only the reward for the first agent in a multi-agent setting.

Sources: [gfootball/env/wrappers.py:265-272]()

#### CheckpointRewardWrapper

Implements a dense reward system that gives intermediate rewards as the player with the ball advances toward the opponent's goal.

```mermaid
graph TD
    A["Environment Reward"] --> B["CheckpointRewardWrapper"]
    B --> C["Modified Reward"]
    
    subgraph "Checkpoint System"
        D["10 Checkpoint Regions"]
        E["0.1 Reward per Checkpoint"]
        F["Track Collected Checkpoints"]
    end
```

Sources: [gfootball/env/wrappers.py:275-336]()

The wrapper:
- Divides the distance to goal into 10 checkpoints
- Awards 0.1 reward for each new checkpoint reached
- Maintains checkpoint state between steps

### State Management Wrappers

These wrappers augment the environment with state saving/loading capabilities.

#### GetStateWrapper

Enables state saving and loading across supported wrappers. It checks that all wrappers in the stack support state management.

```mermaid
graph TD
    A["Environment"] --> B["GetStateWrapper"]
    B --> C["Agent"]
    
    D["get_state()"] --> E["Environment State"]
    F["set_state(state)"] --> G["Restore Environment"]
    
    subgraph "Supported Wrappers"
        H["CheckpointRewardWrapper"]
        I["FrameStack"]
        J["GetStateWrapper"]
        K["SingleAgentRewardWrapper"]
        L["SingleAgentObservationWrapper"]
        M["SMMWrapper"]
        N["PeriodicDumpWriter"]
        O["Simple115StateWrapper"]
        P["PixelsStateWrapper"]
    end
```

Sources: [gfootball/env/wrappers.py:30-61]()

#### PeriodicDumpWriter

Controls when episodes are recorded or rendered, activating dumps only at specified intervals.

Sources: [gfootball/env/wrappers.py:63-93]()

### Other Wrappers

#### FrameStack

Stacks multiple consecutive observations to provide temporal information.

```mermaid
graph LR
    A["Observation t-2"] --> F["Concatenate"]
    B["Observation t-1"] --> F
    C["Observation t"] --> F
    F --> G["Stacked Observation"]
```

Sources: [gfootball/env/wrappers.py:339-372]()

#### MultiAgentToSingleAgent

Converts multi-agent observations and actions to a single-agent format.

```mermaid
graph TD
    A["MultiAgentToSingleAgent"] --> B["get_observation()"]
    A --> C["get_action()"]
    
    subgraph "Observation Conversion"
        B --> D["Filter observations for designated player"]
    end
    
    subgraph "Action Conversion"
        C --> E["Map single action to multi-agent actions"]
        E --> F["Use builtin AI for non-controlled players"]
    end
```

Sources: [gfootball/env/wrappers.py:375-438]()

## Using Wrappers

Wrappers can be applied manually or through the environment creation API. When applying multiple wrappers, the order matters as the wrappers are applied from innermost to outermost.

### Through Environment Creation API

The `create_environment` function automatically applies wrappers based on the provided parameters:

```python
import gfootball.env as football_env

# Creates environment with SMM representation
env = football_env.create_environment(
    env_name='academy_empty_goal',
    representation='extracted',
    stacked=True,
    rewards='checkpoints,scoring'
)
```

Sources: [gfootball/__init__.py:23-58]()

### Manual Wrapper Application

Wrappers can also be applied manually:

```python
import gfootball.env as football_env
from gfootball.env import wrappers

# Create base environment
env = football_env.FootballEnv(config)

# Apply wrappers
env = wrappers.Simple115StateWrapper(env)
env = wrappers.SingleAgentObservationWrapper(env)
env = wrappers.FrameStack(env, k=4)
```

Sources: [gfootball/env/football_env_test.py:636-658]()

## Creating Custom Wrappers

To create a custom wrapper, extend one of the base wrapper classes from Gym and implement the required methods:

### Observation Wrapper Example

```python
from gym import ObservationWrapper
import numpy as np

class CustomObservationWrapper(ObservationWrapper):
    def __init__(self, env):
        super().__init__(env)
        # Define new observation space if needed
        self.observation_space = ...
        
    def observation(self, observation):
        # Transform the observation
        return transformed_observation
```

### Reward Wrapper Example

```python
from gym import RewardWrapper

class CustomRewardWrapper(RewardWrapper):
    def __init__(self, env):
        super().__init__(env)
        
    def reward(self, reward):
        # Transform the reward
        return transformed_reward
```

### State Management Support

To support state saving/loading in custom wrappers, implement `get_state` and `set_state` methods:

```python
def get_state(self, to_pickle):
    to_pickle['CustomWrapperName'] = self._state_to_save
    return self.env.get_state(to_pickle)

def set_state(self, state):
    from_pickle = self.env.set_state(state)
    self._state_to_save = from_pickle['CustomWrapperName']
    return from_pickle
```

Sources: [gfootball/env/wrappers.py:288-296]()

## Conclusion

Custom wrappers provide a powerful mechanism for tailoring the Google Research Football environment to specific research needs. By understanding and utilizing the built-in wrappers or creating your own, you can transform observations, modify rewards, and add new functionality while maintaining compatibility with the underlying environment.

---

# Page: Environment Configuration

# Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [requirements.txt](requirements.txt)
- [third_party/gfootball_engine/vcpkg_manifests/py3.6/vcpkg.json](third_party/gfootball_engine/vcpkg_manifests/py3.6/vcpkg.json)
- [third_party/gfootball_engine/vcpkg_manifests/py3.7/vcpkg.json](third_party/gfootball_engine/vcpkg_manifests/py3.7/vcpkg.json)
- [third_party/gfootball_engine/vcpkg_manifests/py3.8/vcpkg.json](third_party/gfootball_engine/vcpkg_manifests/py3.8/vcpkg.json)
- [third_party/gfootball_engine/vcpkg_manifests/py3.9/vcpkg.json](third_party/gfootball_engine/vcpkg_manifests/py3.9/vcpkg.json)

</details>



This page documents the configuration options available for the Google Research Football (GRF) environment. It covers runtime configuration parameters, dependencies, and customization options for tailoring the football simulation to specific research needs. For installation instructions, see [Installation](#2), and for usage examples, see [Usage Examples](#5).

## Overview of Configuration System

The Google Research Football environment uses a layered configuration approach that allows researchers to customize various aspects of the simulation. Configuration happens at both initialization time and during environment usage.

```mermaid
graph TD
    subgraph "Environment Configuration Flow"
        A["Environment Initialization"] --> B["Dependencies Configuration"]
        A --> C["Runtime Configuration"]
        C --> D["Scenario Configuration"]
        C --> E["Observation Type Selection"]
        C --> F["Action Space Configuration"]
        C --> G["Rendering Options"]
        C --> H["Reward Configuration"]
    end
```

Sources: System architecture diagrams

## Dependencies Configuration

The GRF environment relies on several dependencies to function properly. These dependencies are managed through different configuration files based on your installation method.

### Python Dependencies

The following Python packages are required for the environment to function:

| Dependency | Purpose | Version Constraint |
|------------|---------|-------------------|
| pygame | Rendering and input | >=1.9.6 |
| opencv-python | Visual processing | - |
| psutil | Process management | - |
| numpy | Numerical operations | - |
| gym | RL environment interface | <=0.21.0 |
| absl-py | Flags and logging | - |
| wheel | Packaging | - |

Sources: [requirements.txt:1-8]()

### C++ Engine Dependencies

The C++ game engine requires several libraries, which are managed through vcpkg:

```mermaid
graph TD
    subgraph "C++ Engine Dependencies"
        A["gfootball-engine"] --> B["Python (3.6-3.9)"]
        A --> C["Boost Libraries"]
        C --> C1["boost-thread"]
        C --> C2["boost-filesystem"]
        C --> C3["boost-signals2"]
        C --> C4["boost-circular-buffer"]
        C --> C5["boost-interprocess"]
        C --> C6["boost-python"]
        A --> D["SDL2 Libraries"]
        D --> D1["sdl2"]
        D --> D2["sdl2-image"]
        D --> D3["sdl2-ttf"]
        D --> D4["sdl2-gfx"]
        A --> E["OpenGL"]
    end
```

Sources: [third_party/gfootball_engine/vcpkg_manifests/py3.9/vcpkg.json:1-22]()

## Runtime Environment Configuration

When creating a football environment instance, various parameters can be configured to customize behavior, appearance, and functionality.

### Environment Initialization Parameters

The following parameters can be specified when initializing the environment:

```mermaid
graph TD
    subgraph "Environment Parameters"
        A["football_env.create_environment()"] --> B["env_name"]
        A --> C["stacked"]
        A --> D["representation"]
        A --> E["rewards"]
        A --> F["write_goal_dumps"]
        A --> G["write_full_episode_dumps"]
        A --> H["render"]
        A --> I["write_video"]
        A --> J["dump_frequency"]
        A --> K["logdir"]
        A --> L["extra_players"]
        A --> M["number_of_left_players_agent_controls"]
        A --> N["number_of_right_players_agent_controls"]
        A --> O["other_config_options..."]
    end
```

Sources: System architecture diagrams

### Key Configuration Parameters

#### Scenario Configuration

The `env_name` parameter specifies which scenario to run. Scenarios define the initial state of the game, including player positions, ball location, and game objectives.

Common scenarios include:
- `11_vs_11_stochastic`: Full 11 vs 11 game with stochastic elements
- `11_vs_11_easy_stochastic`: Easier version with more control of the ball
- `5_vs_5`: Smaller game with 5 players per team
- `academy_*`: Various academy scenarios for specific skills training

#### Observation Configuration

The `representation` parameter defines how the game state is presented to the agent:

| Representation | Description | Data Format |
|----------------|-------------|------------|
| `simple115` | Default representation with 115 floats | Vector |
| `pixels` | RGB pixels showing the rendered game | Image array |
| `pixels_gray` | Grayscale pixels | Image array |
| `extracted` | Simplified rendering from top view | 2D array |
| `SMM` | Super Mini Map representation | 2D array |

#### Action Space Configuration

The action space can be configured through the choice of available actions:

| Action Set | Description | Size |
|------------|-------------|------|
| `default` | Basic movement and game actions | 19 actions |
| `full` | Complete set of all possible actions | 21+ actions |

#### Multi-Agent Configuration

Parameters for multi-agent control:
- `number_of_left_players_agent_controls`: How many players on the left team are controlled by agents
- `number_of_right_players_agent_controls`: How many players on the right team are controlled by agents
- `extra_players`: Configuration for additional player controllers

#### Rewards Configuration

The `rewards` parameter determines the reward structure used:

| Reward Type | Description |
|-------------|-------------|
| `scoring` | Reward only for scoring goals |
| `checkpoints` | Rewards for moving the ball towards the goal |
| `custom` | User-defined reward function |

#### Rendering and Data Collection

- `render`: Enable visualization of the environment
- `write_video`: Record videos of episodes
- `write_goal_dumps`: Save game state when goals are scored
- `write_full_episode_dumps`: Save the entire episode state history
- `dump_frequency`: How often to save game state
- `logdir`: Directory for storing logs and dumps

## Examples of Environment Configuration

Here are example configurations for common use cases:

### Basic Single-Agent Training Setup

```python
env = football_env.create_environment(
    env_name="academy_empty_goal_close",
    representation="simple115",
    rewards="scoring",
    render=False
)
```

### Multi-Agent Environment with Video Recording

```python
env = football_env.create_environment(
    env_name="11_vs_11_stochastic",
    representation="pixels",
    rewards="checkpoints",
    render=True,
    write_video=True,
    logdir="/path/to/logs",
    number_of_left_players_agent_controls=11,
    number_of_right_players_agent_controls=0
)
```

### Customized Environment for Curriculum Learning

```python
env = football_env.create_environment(
    env_name="academy_pass_and_shoot_with_keeper",
    representation="SMM",
    rewards="scoring,checkpoints",
    stacked=True,
    render=True,
    write_full_episode_dumps=True,
    dump_frequency=1000
)
```

## Common Configuration Patterns

Different research tasks typically use different configuration patterns:

```mermaid
graph TD
    subgraph "Configuration Patterns by Research Task"
        A["Single Agent Training"] --> A1["Simple Scenarios"]
        A --> A2["simple115 Representation"]
        A --> A3["Checkpoint Rewards"]
        
        B["Multi-Agent Training"] --> B1["11_vs_11 Scenarios"]
        B --> B2["SMM Representation"]
        B --> B3["Multiple Agent Controls"]
        
        C["Imitation Learning"] --> C1["Full Game Scenarios"]
        C --> C2["Full Episode Dumps"]
        C --> C3["Write Videos"]
        
        D["Visual Learning"] --> D1["Pixel Representation"]
        D --> D2["Stacked Observations"]
        D --> D3["Frame Skipping"]
    end
```

Sources: System architecture diagrams

## Compatibility and Platform-Specific Configurations

The environment supports different Python versions with specific configurations:

| Python Version | Configuration File | Special Considerations |
|----------------|-------------------|------------------------|
| Python 3.6 | [third_party/gfootball_engine/vcpkg_manifests/py3.6/vcpkg.json]() | Version string: "3.6.4-5" |
| Python 3.7 | [third_party/gfootball_engine/vcpkg_manifests/py3.7/vcpkg.json]() | Version string: "3.7.3-3" |
| Python 3.8 | [third_party/gfootball_engine/vcpkg_manifests/py3.8/vcpkg.json]() | Version string: "3.8.3", port-version: 2 |
| Python 3.9 | [third_party/gfootball_engine/vcpkg_manifests/py3.9/vcpkg.json]() | Version semver: "3.9.7", port-version: 2 |

Sources: [third_party/gfootball_engine/vcpkg_manifests/py3.6/vcpkg.json:1-22](), [third_party/gfootball_engine/vcpkg_manifests/py3.7/vcpkg.json:1-22](), [third_party/gfootball_engine/vcpkg_manifests/py3.8/vcpkg.json:1-22](), [third_party/gfootball_engine/vcpkg_manifests/py3.9/vcpkg.json:1-22]()

## Packaging and Distribution Configuration

When distributing the environment, the `MANIFEST.in` file controls which files are included in the package:

```
# Core engine files
recursive-include third_party/gfootball_engine *
recursive-exclude third_party/gfootball_engine *.a *.so cmake_install.cmake Makefile

# Build scripts
include gfootball/build_game_engine.*

# Documentation and examples
recursive-include gfootball/colabs *
recursive-include gfootball/doc *
recursive-include gfootball/examples *

# Fonts
recursive-include third_party/fonts *

# Excluded directories (build artifacts)
prune third_party/gfootball_engine/CMakeFiles
prune third_party/gfootball_engine/cmake-build-*
prune third_party/gfootball_engine/build*
```

Sources: [MANIFEST.in:1-18]()

## Best Practices for Environment Configuration

1. **Start Simple**: Begin with simple scenarios and gradually move to more complex ones
2. **Configure Representations Appropriately**: Choose the representation that matches your agent's architecture
3. **Use Rewards Wisely**: Scoring-only rewards are sparse; checkpoint rewards help with learning
4. **Balance Rendering**: Only enable rendering when necessary as it slows down training
5. **Save Episodes**: Use dumps for analyzing agent behavior and debugging
6. **Match Dependencies**: Ensure your Python version matches the appropriate vcpkg manifest
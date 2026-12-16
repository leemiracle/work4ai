<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/football · page 2 Installation · fetched 2026-11-24 -->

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


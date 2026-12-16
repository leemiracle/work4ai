<!-- source: DeepWiki mcp.deepwiki.com · repo cjy1992/gym-carla · page 6 Package Structure and Dependencies · fetched 2026-12-07 -->

# Package Structure and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document covers the Python package structure, dependency management, and development environment setup for the gym-carla repository. It provides technical details on how the package is organized, what external dependencies are required, and how to set up a development environment.

For information about configuring environment parameters, see [Configuration and Parameters](#4). For installation and setup instructions, see [Installation and Setup](#1.1).

## Package Organization

The gym-carla package follows a standard Python package structure with the main environment wrapper and supporting components organized as modules.

### Directory Structure

```mermaid
graph TD
    ROOT["gym-carla/"]
    ROOT --> SETUP["setup.py"]
    ROOT --> REQ["requirements.txt"]
    ROOT --> GIT[".gitignore"]
    ROOT --> TEST["test.py"]
    ROOT --> README["README.md"]
    
    ROOT --> GYM_PKG["gym_carla/"]
    GYM_PKG --> INIT["__init__.py"]
    GYM_PKG --> ENV_MOD["carla_env.py"]
    GYM_PKG --> ROUTE_MOD["route_planner.py"]
    GYM_PKG --> RENDER_MOD["birdeye_render.py"]
    GYM_PKG --> MAP_MOD["map_image.py"]
    GYM_PKG --> MISC_MOD["misc.py"]
    
    subgraph "Core Modules"
        ENV_MOD
        ROUTE_MOD  
        RENDER_MOD
        MAP_MOD
        MISC_MOD
    end
    
    subgraph "Package Configuration"
        SETUP
        REQ
        INIT
    end
```

**Package Structure Overview**
The main `gym_carla` package contains five core modules that implement the environment functionality, along with standard Python package configuration files.

Sources: [setup.py:1-7](), [requirements.txt:1-4](), [.gitignore:1-105]()

### Core Module Responsibilities

| Module | Primary Classes | Purpose |
|--------|----------------|---------|
| `carla_env.py` | `CarlaEnv` | Main OpenAI Gym environment wrapper |
| `route_planner.py` | `RoutePlanner` | Waypoint generation and path planning |
| `birdeye_render.py` | `BirdeyeRender` | Dynamic scene rendering and visualization |
| `map_image.py` | `MapImage` | Static map pre-rendering and caching |
| `misc.py` | Utility functions | Coordinate transformations and helpers |

## Dependency Management

### Python Package Dependencies

The package relies on several external Python libraries with specific version constraints to ensure compatibility.

```mermaid
graph LR
    GYM_CARLA["gym_carla"]
    
    subgraph "Core Dependencies"
        GYM["gym==0.12.5"]
        PYGAME["pygame==1.9.6"] 
        SKIMAGE["scikit-image==0.16.2"]
    end
    
    subgraph "External System"
        CARLA_EGG["carla-0.9.6-py3.5-linux-x86_64.egg"]
    end
    
    subgraph "Standard Library"
        MATH["math"]
        RANDOM["random"]
        NUMPY["numpy"]
        WEAKREF["weakref"]
        COLLECTIONS["collections"]
    end
    
    GYM_CARLA --> GYM
    GYM_CARLA --> PYGAME
    GYM_CARLA --> SKIMAGE
    GYM_CARLA --> CARLA_EGG
    GYM_CARLA --> MATH
    GYM_CARLA --> RANDOM
    GYM_CARLA --> NUMPY
    GYM_CARLA --> WEAKREF
    GYM_CARLA --> COLLECTIONS
```

**Dependency Categories**
- **Core Dependencies**: Required packages listed in `requirements.txt`
- **External System**: CARLA simulator package (not in PyPI)
- **Standard Library**: Built-in Python modules used throughout

Sources: [setup.py:5](), [requirements.txt:1-3]()

### Dependency Specifications

#### Declared Dependencies

The `setup.py` file declares minimal dependencies:

```python
install_requires=['gym', 'pygame']
```

However, the `requirements.txt` file provides more specific version constraints:

| Package | Version | Purpose |
|---------|---------|---------|
| `gym` | 0.12.5 | OpenAI Gym interface framework |
| `pygame` | 1.9.6 | Graphics rendering and display |
| `scikit-image` | 0.16.2 | Image processing for observations |

Sources: [setup.py:5](), [requirements.txt:1-3]()

#### External Dependencies

The package requires the CARLA simulator Python API, which must be manually installed:

- **CARLA Python API**: `carla-0.9.6-py3.5-linux-x86_64.egg`
- **CARLA Server**: Must be running on port 2000 (default)

### Version Compatibility Matrix

| Component | Required Version | Python Version | OS Support |
|-----------|------------------|----------------|------------|
| gym-carla | 0.0.1 | Python 3.5+ | Linux |
| CARLA | 0.9.6 | Python 3.5+ | Linux |
| OpenAI Gym | 0.12.5 | Python 3.5+ | Cross-platform |
| pygame | 1.9.6 | Python 3.5+ | Cross-platform |

Sources: [setup.py:3-4]()

## Installation and Development Setup

### Package Installation Methods

```mermaid
flowchart TD
    START["Development Setup"]
    
    subgraph "Method 1: pip install"
        PIP_CLONE["git clone repo"]
        PIP_INSTALL["pip install -e ."]
        PIP_CLONE --> PIP_INSTALL
    end
    
    subgraph "Method 2: Manual setup"  
        MAN_CLONE["git clone repo"]
        MAN_REQ["pip install -r requirements.txt"]
        MAN_CARLA["Install CARLA egg"]
        MAN_CLONE --> MAN_REQ
        MAN_REQ --> MAN_CARLA
    end
    
    subgraph "Verification"
        TEST_IMPORT["import gym_carla"]
        TEST_MAKE["gym.make('carla-v0')"]
        TEST_IMPORT --> TEST_MAKE
    end
    
    START --> PIP_CLONE
    START --> MAN_CLONE
    PIP_INSTALL --> TEST_IMPORT
    MAN_CARLA --> TEST_IMPORT
```

**Installation Process Flow**
Two main installation approaches are supported: using setuptools directly or manual dependency installation.

Sources: [setup.py:1-6](), [requirements.txt:1-4]()

### Package Registration

The `setup.py` configuration registers the gym environment:

```python
setup(name='gym_carla',
      version='0.0.1',
      install_requires=['gym', 'pygame'])
```

This enables the environment to be created using:
```python
import gym
import gym_carla
env = gym.make('carla-v0')
```

The registration mechanism connects the package name to the OpenAI Gym environment registry.

Sources: [setup.py:3-5]()

### Development Environment

#### Git Configuration

The repository includes a comprehensive `.gitignore` file that excludes:

- Python bytecode files (`__pycache__/`, `*.pyc`)
- Package build artifacts (`build/`, `dist/`, `*.egg-info/`)
- IDE configuration files (`.spyderproject`, `.ropeproject`)
- Virtual environments (`venv/`, `.env`)
- Documentation builds (`docs/_build/`)

Sources: [.gitignore:1-105]()

#### Environment Variables

No specific environment variables are required for basic operation. The package connects to CARLA server using default settings:

- **Host**: `localhost` (127.0.0.1)
- **Port**: `2000`
- **Timeout**: Connection timeout handled internally

### Build and Distribution

The minimal `setup.py` configuration supports:

- **Development installation**: `pip install -e .`
- **Package building**: `python setup.py sdist bdist_wheel`
- **Dependency resolution**: Automatic installation of `gym` and `pygame`

The package version is currently set to `0.0.1`, indicating early development status.

Sources: [setup.py:1-6]()
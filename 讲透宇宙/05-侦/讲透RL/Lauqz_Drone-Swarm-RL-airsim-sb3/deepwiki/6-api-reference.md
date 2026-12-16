<!-- source: DeepWiki mcp.deepwiki.com · repo Lauqz/Drone-Swarm-RL-airsim-sb3 · page 6 API Reference · fetched 2026-12-07 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [multi_agent/airsim/scripts/__init__.py](multi_agent/airsim/scripts/__init__.py)
- [multi_agent/airsim/scripts/__pycache__/__init__.cpython-311.pyc](multi_agent/airsim/scripts/__pycache__/__init__.cpython-311.pyc)
- [multi_agent/airsim/scripts/__pycache__/__init__.cpython-39.pyc](multi_agent/airsim/scripts/__pycache__/__init__.cpython-39.pyc)

</details>



This document provides comprehensive API documentation for developers who want to extend, modify, or integrate with the Drone Swarm RL system. It covers all public interfaces, classes, and functions available for programmatic interaction with the multi-agent reinforcement learning environment and AirSim integration components.

For configuration options and parameters, see [Configuration](#5). For training and evaluation workflows, see [Training and Evaluation](#4).

## API Overview

The system exposes APIs through several key modules organized in a layered architecture. The primary entry point is through Gymnasium environment registration, with underlying AirSim client integration and utility functions.

### API Architecture

```mermaid
graph TB
    subgraph "Public API Layer"
        GYM_REG["gymnasium.envs.registration.register()"]
        ENV_ENTRY["airsim-env-v0"]
    end
    
    subgraph "Environment API"
        AIRSIM_ENV["AirSimDroneEnv"]
        PETTING_ZOO["PettingZoo Interface"]
        GYM_INTERFACE["Gymnasium Interface"]
    end
    
    subgraph "AirSim Client API"
        VEHICLE_CLIENT["VehicleClient"]
        MULTIROTOR_CLIENT["MultirotorClient"]
        CAR_CLIENT["CarClient"]
    end
    
    subgraph "Data Types API"
        VECTOR3R["Vector3r"]
        QUATERNIONR["Quaternionr"]
        POSE["Pose"]
        COLLISION_INFO["CollisionInfo"]
        MULTIROTOR_STATE["MultirotorState"]
    end
    
    subgraph "Utilities API"
        IMAGE_UTILS["Image Processing"]
        COORD_UTILS["Coordinate Conversion"]
        PFM_UTILS["PFM File I/O"]
    end
    
    GYM_REG --> ENV_ENTRY
    ENV_ENTRY --> AIRSIM_ENV
    AIRSIM_ENV --> PETTING_ZOO
    AIRSIM_ENV --> GYM_INTERFACE
    
    AIRSIM_ENV --> VEHICLE_CLIENT
    VEHICLE_CLIENT --> MULTIROTOR_CLIENT
    VEHICLE_CLIENT --> CAR_CLIENT
    
    MULTIROTOR_CLIENT --> VECTOR3R
    MULTIROTOR_CLIENT --> QUATERNIONR
    MULTIROTOR_CLIENT --> POSE
    MULTIROTOR_CLIENT --> COLLISION_INFO
    MULTIROTOR_CLIENT --> MULTIROTOR_STATE
    
    AIRSIM_ENV --> IMAGE_UTILS
    AIRSIM_ENV --> COORD_UTILS
    IMAGE_UTILS --> PFM_UTILS
```

Sources: [multi_agent/airsim/scripts/__init__.py:1-8]()

## Main API Entry Points

The system provides two primary entry points for developers:

| Entry Point | Purpose | Registration ID |
|-------------|---------|-----------------|
| `AirSimDroneEnv` | Multi-agent drone environment | `airsim-env-v0` |
| Environment Registration | Gymnasium integration | `scripts:AirSimDroneEnv` |

### Environment Registration

The main API entry point uses Gymnasium's registration system to make the environment available:

```python
register(
    id="airsim-env-v0", 
    entry_point="scripts:AirSimDroneEnv"
)
```

This registration allows developers to create environment instances using:
```python
import gymnasium as gym
env = gym.make("airsim-env-v0")
```

Sources: [multi_agent/airsim/scripts/__init__.py:5-8]()

## Core API Modules

The API is organized into four main modules, each providing specific functionality for different aspects of the system:

### API Module Structure

```mermaid
graph LR
    subgraph "scripts Module"
        INIT["__init__.py"]
        AIRSIM_ENV_MOD["airsim_env.py"]
    end
    
    subgraph "airsim Package"
        CLIENT_MOD["client.py"]
        TYPES_MOD["types.py"] 
        UTILS_MOD["utils.py"]
        PFM_MOD["pfm.py"]
    end
    
    subgraph "External Dependencies"
        GYMNASIUM["gymnasium"]
        PETTING_ZOO["pettingzoo"]
        STABLE_BASELINES3["stable_baselines3"]
        AIRSIM_SIM["AirSim Simulator"]
    end
    
    INIT --> AIRSIM_ENV_MOD
    INIT --> GYMNASIUM
    
    AIRSIM_ENV_MOD --> CLIENT_MOD
    AIRSIM_ENV_MOD --> PETTING_ZOO
    
    CLIENT_MOD --> TYPES_MOD
    CLIENT_MOD --> UTILS_MOD
    CLIENT_MOD --> AIRSIM_SIM
    
    UTILS_MOD --> PFM_MOD
```

Sources: [multi_agent/airsim/scripts/__init__.py:1-2]()

## API Documentation Sections

The complete API reference is organized into the following detailed sections:

- **[Environment Registration](#6.1)** - Gymnasium environment registration and custom environment creation
- **[AirSim Client API](#6.2)** - VehicleClient, MultirotorClient, and CarClient classes with all methods
- **[Data Types and Structures](#6.3)** - Vector3r, Pose, sensor data structures, and serialization formats  
- **[Utility Functions](#6.4)** - Image processing, coordinate transformations, and file I/O operations

Each section provides complete method signatures, parameter descriptions, return types, and usage examples for developers integrating with or extending the system.

Sources: [multi_agent/airsim/scripts/__init__.py:1-8]()

---


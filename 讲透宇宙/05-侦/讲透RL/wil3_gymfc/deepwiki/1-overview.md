<!-- source: DeepWiki mcp.deepwiki.com · repo wil3/gymfc · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [gymfc/__init__.py](gymfc/__init__.py)
- [gymfc/envs/__init__.py](gymfc/envs/__init__.py)

</details>



This document provides an overview of GymFC, a reinforcement learning framework for flight control tuning with a focus on attitude control. It covers the core concepts, system architecture, and key components that enable researchers and developers to synthesize and tune flight controllers for unmanned aerial vehicles (UAVs).

For detailed installation instructions, see [Installation](#2.1). For specific environment implementations, see [Environments](#5). For training neural flight controllers, see [Training and Examples](#6).

## What is GymFC

GymFC is a modular framework for tuning flight control systems using reinforcement learning techniques. Originally developed to synthesize neuro-flight attitude controllers that exceed traditional PID controller performance, it has evolved to support both neural network-based and traditional controller tuning approaches.

The framework serves as the primary development method for controllers used in Neuroflight, the world's first neural network-supported flight control firmware. GymFC enables researchers to train controllers in simulation and deploy them to real quadcopters.

**Sources:** [README.md:5-16]()

## Core Concepts

### Digital Twin Architecture

GymFC employs a digital twin approach where aircraft models are developed independently from the training framework. This separation allows for:

- Independent versioning of aircraft models and training code
- Reusable aircraft configurations across different research projects  
- Aircraft-agnostic framework supporting any number of actuators and sensors

Digital twins are defined using Gazebo's SDF (Simulation Description Format) files and must follow a specific directory structure with configuration plugins.

### Modular Component Design

The framework consists of four primary user-provided modules:

| Module | Purpose | Examples |
|--------|---------|----------|
| Flight Controller | Control logic implementation | Neural networks, PID controllers |
| Flight Control Tuner | Training/optimization algorithm | OpenAI Baselines, GAs, PSO |
| Environment Interface | RL environment definition | Custom reward functions, observation spaces |
| Digital Twin | Aircraft model and physics | NF1 quadcopter, Solo quadcopter |

**Sources:** [README.md:243-250](), [README.md:64-66]()

## System Architecture

The following diagram shows the high-level architecture and data flow between GymFC's core components:

### GymFC System Architecture

```mermaid
graph TB
    subgraph "Training Layer"
        Agent["RL Agent<br/>(PPO, Baselines)"]
        Tuner["Controller Tuner"]
    end
    
    subgraph "Environment Layer"
        FlightControlEnv["FlightControlEnv<br/>(fc_env.py)"]
        CustomEnv["Custom Environments<br/>(inherit FlightControlEnv)"]
        GymEnv["gym.Env<br/>(OpenAI Gym Interface)"]
    end
    
    subgraph "Communication Layer"
        UDP["UDP Sockets"]
        MotorCommand["MotorCommand.proto"]
        StateData["Imu.proto<br/>EscSensor.proto"]
    end
    
    subgraph "Simulation Layer"
        GazeboWorld["Gazebo World<br/>(attitude.world)"]
        FlightPlugin["FlightControllerPlugin"]
        ConfigPlugin["AircraftConfigPlugin"]
        DigitalTwin["Aircraft Model<br/>(model.sdf)"]
    end
    
    Agent --> FlightControlEnv
    Tuner --> CustomEnv
    FlightControlEnv --> GymEnv
    CustomEnv --> UDP
    
    UDP --> MotorCommand
    UDP --> StateData
    MotorCommand --> FlightPlugin
    StateData --> FlightPlugin
    
    FlightPlugin --> GazeboWorld
    ConfigPlugin --> GazeboWorld
    DigitalTwin --> GazeboWorld
```

This architecture enables the separation of concerns between RL algorithms, environment definitions, communication protocols, and physics simulation.

**Sources:** [README.md:40](), [README.md:198-213](), [README.md:321-333]()

### Communication and Data Flow

```mermaid
sequenceDiagram
    participant Agent as "RL Agent"
    participant Env as "FlightControlEnv"
    participant UDP as "UDP Communication"
    participant Plugin as "FlightControllerPlugin" 
    participant Gazebo as "Gazebo Simulator"
    participant Twin as "Digital Twin Model"
    
    Agent->>Env: "action (motor commands)"
    Env->>UDP: "MotorCommand.proto message"
    UDP->>Plugin: "motor control signals"
    
    Plugin->>Gazebo: "publish motor commands"
    Gazebo->>Twin: "apply forces/torques"
    Twin->>Gazebo: "update sensor states"
    
    Gazebo->>Plugin: "sensor callbacks (IMU, ESC)"
    Plugin->>UDP: "State messages"
    UDP->>Env: "Imu.proto, EscSensor.proto"
    Env->>Agent: "observation, reward, done, info"
```

This sequence shows the complete training loop where motor commands flow from the RL agent to the simulation, while sensor data and rewards flow back to enable learning.

**Sources:** [README.md:316-333]()

## Key Components

### FlightControlEnv Base Class

The `FlightControlEnv` class provides the core interface between RL algorithms and the Gazebo simulation. It handles:

- UDP communication with Gazebo plugins
- Simulation stepping and reset functionality  
- Abstract methods for reward computation and observation processing

```python
class MyEnv(FlightControlEnv):
    def __init__(self, aircraft_config, config=None, verbose=False):
        super().__init__(aircraft_config, config_filepath=config, verbose=verbose)
```

**Sources:** [README.md:198-202]()

### Digital Twin Models

Digital twins must follow the Gazebo directory structure and include the `libAircraftConfigPlugin.so` plugin:

```
model_name/
  model.config
  model.sdf
  plugins/
    build/
```

The SDF file declares aircraft configuration including motor count, center of thrust, and sensor specifications.

**Sources:** [README.md:217-232](), [README.md:277-313]()

### Protobuf Communication API

GymFC uses Google Protobuf for structured communication between components:

- **Motor Commands**: `/aircraft/command/motor` topic using `MotorCommand.proto`
- **IMU Data**: `/aircraft/sensor/imu` topic using `Imu.proto`  
- **ESC Data**: `/aircraft/sensor/esc` topic using `EscSensor.proto`

**Sources:** [README.md:316-333]()

### Supported Features

| Feature | Description |
|---------|-------------|
| Sensor Support | IMU, ESC, and battery sensors |
| Aircraft Types | Any aircraft with configurable actuators/sensors |
| Gazebo Versions | Dynamic plugin building for Gazebo 8, 9, and 11 |
| Physics Engine | DART v6.7.0 for accurate flight dynamics |
| Deployment | Integration with Neuroflight firmware for real flights |

**Sources:** [README.md:61-71]()

## Framework Usage

GymFC supports multiple use cases:

1. **Neural Controller Synthesis**: Train neural networks to replace traditional PID controllers
2. **Traditional Controller Tuning**: Optimize PID gains using genetic algorithms or particle swarm optimization
3. **Research Platform**: Develop and test new flight control algorithms in simulation
4. **Real-World Deployment**: Deploy trained controllers to actual quadcopters via Neuroflight

For implementation details of these use cases, see [Training and Examples](#6) and [Deployment](#6.3).

**Sources:** [README.md:5-16](), [README.md:243-269]()

---


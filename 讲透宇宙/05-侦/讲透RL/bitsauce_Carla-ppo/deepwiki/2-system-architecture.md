<!-- source: DeepWiki mcp.deepwiki.com · repo bitsauce/Carla-ppo · page 2 System Architecture · fetched 2026-12-07 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CarlaEnv/__init__.py](CarlaEnv/__init__.py)
- [CarlaEnv/agents/__init__.py](CarlaEnv/agents/__init__.py)
- [CarlaEnv/agents/navigation/__init__.py](CarlaEnv/agents/navigation/__init__.py)
- [CarlaEnv/agents/tools/__init__.py](CarlaEnv/agents/tools/__init__.py)

</details>



## Purpose and Scope

This document describes the overall system architecture of the Carla-ppo reinforcement learning framework. It covers the package structure, core component relationships, and architectural patterns used throughout the codebase. For specific details on CARLA environment implementations, see [CARLA Environment Integration](#3). For navigation agent specifics, see [Navigation System](#4). For training workflow details, see [Training Pipeline](#5).

## Package Structure

The codebase follows a modular architecture organized into distinct packages, each responsible for specific aspects of the autonomous driving reinforcement learning pipeline.

### Core Package Organization

```mermaid
graph TB
    subgraph CarlaEnv["CarlaEnv Package"]
        CarlaEnv_init["__init__.py"]
        carla_lap_env["carla_lap_env.py"]
        carla_route_env["carla_route_env.py"]
        wrappers["wrappers.py"]
        collect_data["collect_data.py"]
        
        subgraph agents["agents/"]
            agents_init["__init__.py"]
            
            subgraph navigation["navigation/"]
                nav_init["__init__.py"]
                agent["agent.py"]
                basic_agent["basic_agent.py"]
                roaming_agent["roaming_agent.py"]
                global_route_planner["global_route_planner.py"]
                local_planner["local_planner.py"]
            end
            
            subgraph tools["tools/"]
                tools_init["__init__.py"]
                misc["misc.py"]
                planner["planner.py"]
            end
        end
    end
    
    subgraph RootLevel["Root Level"]
        train_py["train.py"]
        run_eval["run_eval.py"]
        inspect_agent["inspect_agent.py"]
        hud["hud.py"]
        
        subgraph vae["vae/"]
            train_vae["train_vae.py"]
            inspect_vae["inspect_vae.py"]
            models["models/"]
        end
        
        subgraph pretrained_agent["pretrained_agent/"]
            model_ckpt["model.ckpt-270.*"]
            checkpoint["checkpoint"]
        end
    end
```

**Sources:** [CarlaEnv/__init__.py:1-3](), [CarlaEnv/agents/__init__.py:1](), [CarlaEnv/agents/navigation/__init__.py:1](), [CarlaEnv/agents/tools/__init__.py:1]()

## Component Architecture

The system implements a layered architecture where each layer provides abstractions for the layer above it, enabling modular development and testing.

### Architectural Layers

```mermaid
graph TB
    subgraph ApplicationLayer["Application Layer"]
        train_py_comp["train.py<br/>PPO Training Orchestrator"]
        run_eval_comp["run_eval.py<br/>Evaluation Runner"]
        inspect_agent_comp["inspect_agent.py<br/>Agent Inspector"]
    end
    
    subgraph EnvironmentLayer["Environment Abstraction Layer"]
        CarlaLapEnv["CarlaLapEnv<br/>Gym Interface"]
        CarlaRouteEnv["CarlaRouteEnv<br/>Gym Interface"]
        collect_data_comp["collect_data.py<br/>Data Collector"]
    end
    
    subgraph NavigationLayer["Navigation Layer"]
        Agent["Agent<br/>Base Class"]
        BasicAgent["BasicAgent<br/>Traffic-aware"]
        RoamingAgent["RoamingAgent<br/>Exploration"]
        GlobalRoutePlanner["GlobalRoutePlanner<br/>Path Planning"]
        LocalPlanner["LocalPlanner<br/>Waypoint Following"]
    end
    
    subgraph WrapperLayer["CARLA Wrapper Layer"]
        World["World<br/>Simulation Manager"]
        Vehicle["Vehicle<br/>Actor Wrapper"]
        Camera["Camera<br/>Sensor Wrapper"]
        CollisionSensor["CollisionSensor<br/>Event Detection"]
    end
    
    subgraph SimulatorLayer["CARLA Simulator Layer"]
        carla_client["carla.Client"]
        carla_world["carla.World"]
        carla_map["carla.Map"]
    end
    
    subgraph ModelLayer["Model Layer"]
        VAE["VAE Model<br/>State Encoding"]
        PPOAgent["PPO Agent<br/>Policy Network"]
        Checkpoints["Model Checkpoints<br/>Persistence"]
    end
    
    ApplicationLayer --> EnvironmentLayer
    ApplicationLayer --> ModelLayer
    EnvironmentLayer --> NavigationLayer
    EnvironmentLayer --> WrapperLayer
    NavigationLayer --> WrapperLayer
    WrapperLayer --> SimulatorLayer
    ModelLayer --> EnvironmentLayer
```

**Sources:** [CarlaEnv/__init__.py:1-3](), [CarlaEnv/agents/navigation/__init__.py:1](), [CarlaEnv/agents/tools/__init__.py:1]()

## Data Flow Architecture

The system implements a three-phase pipeline where data flows from manual collection through VAE training to PPO policy learning.

### Training Pipeline Data Flow

```mermaid
graph LR
    subgraph DataCollection["Phase 1: Data Collection"]
        manual_driving["Manual Driving<br/>Human Controller"]
        collect_data_flow["collect_data.py<br/>Image Capture"]
        raw_images["Raw Images<br/>160x80x3 RGB"]
    end
    
    subgraph VAETraining["Phase 2: VAE Training"]
        train_vae_flow["train_vae.py<br/>Autoencoder Training"]
        vae_model["VAE Model<br/>models/"]
        latent_space["Latent Encoding<br/>Dimensionality Reduction"]
    end
    
    subgraph PPOTraining["Phase 3: PPO Training"]
        carla_env["CarlaLapEnv/CarlaRouteEnv<br/>Gym Environment"]
        encoded_state["Encoded State<br/>VAE + Measurements"]
        ppo_agent["PPO Agent<br/>Policy Learning"]
        train_script["train.py<br/>Training Loop"]
    end
    
    subgraph ModelPersistence["Model Storage"]
        pretrained_models["pretrained_agent/<br/>Checkpoints"]
        eval_system["run_eval.py<br/>Evaluation"]
        inspection["inspect_agent.py<br/>Analysis"]
    end
    
    manual_driving --> collect_data_flow
    collect_data_flow --> raw_images
    raw_images --> train_vae_flow
    train_vae_flow --> vae_model
    vae_model --> latent_space
    
    latent_space --> encoded_state
    carla_env --> encoded_state
    encoded_state --> ppo_agent
    ppo_agent --> train_script
    train_script --> carla_env
    
    train_script --> pretrained_models
    pretrained_models --> eval_system
    pretrained_models --> inspection
    vae_model --> inspection
```

**Sources:** [CarlaEnv/__init__.py:1-3](), [CarlaEnv/agents/__init__.py:1]()

## Integration Points

The system defines several key integration interfaces that enable loose coupling between components.

### Key Integration Interfaces

| Interface | Purpose | Implementation | Location |
|-----------|---------|----------------|----------|
| `gym.Env` | Environment standardization | `CarlaLapEnv`, `CarlaRouteEnv` | CarlaEnv package |
| `Agent` | Navigation behavior | `BasicAgent`, `RoamingAgent` | CarlaEnv/agents/navigation |
| `GlobalRoutePlanner` | Path planning | Route computation | CarlaEnv/agents/navigation |
| `LocalPlanner` | Waypoint following | Trajectory execution | CarlaEnv/agents/navigation |
| `VehiclePIDController` | Low-level control | Steering/throttle commands | CarlaEnv/agents/tools |
| Wrapper classes | CARLA API abstraction | `World`, `Vehicle`, `Camera` | CarlaEnv/wrappers.py |

### Component Communication Pattern

```mermaid
graph TB
    subgraph External["External Systems"]
        CARLA_Server["CARLA Server<br/>Simulation Engine"]
        TensorFlow["TensorFlow<br/>Model Framework"]
        Pygame["Pygame<br/>Visualization"]
    end
    
    subgraph CoreComponents["Core Components"]
        Environment["Gym Environment<br/>CarlaLapEnv/CarlaRouteEnv"]
        NavigationAgent["Navigation Agent<br/>BasicAgent/RoamingAgent"]
        Planner["Route Planner<br/>GlobalRoutePlanner"]
        Controller["Vehicle Controller<br/>VehiclePIDController"]
    end
    
    subgraph Utilities["Utility Layer"]
        Wrappers["CARLA Wrappers<br/>World/Vehicle/Camera"]
        Tools["Agent Tools<br/>misc.py/planner.py"]
        HUD["HUD System<br/>hud.py"]
    end
    
    CARLA_Server <--> Wrappers
    TensorFlow <--> Environment
    Pygame <--> HUD
    
    Environment --> NavigationAgent
    NavigationAgent --> Planner
    NavigationAgent --> Controller
    
    Planner --> Tools
    Controller --> Tools
    Environment --> Wrappers
    Environment --> HUD
```

**Sources:** [CarlaEnv/agents/navigation/__init__.py:1](), [CarlaEnv/agents/tools/__init__.py:1]()

## Architectural Patterns

The codebase employs several key architectural patterns that promote maintainability and extensibility:

### Design Patterns Used

1. **Factory Pattern**: Agent creation through base `Agent` class
2. **Strategy Pattern**: Different navigation strategies (`BasicAgent`, `RoamingAgent`)
3. **Wrapper Pattern**: CARLA API abstraction layer
4. **Observer Pattern**: Sensor data collection and processing
5. **Template Method**: Common environment interface through `gym.Env`

### Dependency Management

The system manages dependencies through a clear hierarchy where higher-level components depend on abstractions rather than concrete implementations. This allows for easy testing and component swapping.

**Sources:** [CarlaEnv/__init__.py:1-3](), [CarlaEnv/agents/__init__.py:1](), [CarlaEnv/agents/navigation/__init__.py:1](), [CarlaEnv/agents/tools/__init__.py:1]()

---


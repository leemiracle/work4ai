<!-- source: DeepWiki mcp.deepwiki.com · repo bitsauce/Carla-ppo · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive overview of the Carla-ppo repository, a deep reinforcement learning framework for autonomous driving in the CARLA simulator. It covers the system architecture, training methodology, and key capabilities of the PPO+VAE approach for learning driving policies from visual input.

For step-by-step usage instructions, see [Quick Start Guide](#1.1). For detailed technical information about specific components, see [System Architecture](#2), [CARLA Environment Integration](#3), [Navigation System](#4), and [Training Pipeline](#5).

## System Purpose and Approach

The Carla-ppo system implements a three-phase training pipeline that combines Proximal Policy Optimization (PPO) with Variational Autoencoders (VAE) to learn autonomous driving policies in visually complex environments. The primary goal is to provide a working framework that learns efficiently, achieving reliable driving performance in approximately 8 hours of training on consumer hardware.

### Core Training Pipeline

The system follows a structured three-phase approach:

1. **Manual Data Collection**: Human drivers collect 10,000 images (160x80x3) by driving in CARLA
2. **VAE Training**: A variational autoencoder learns to encode visual scenes into compact latent representations
3. **PPO Training**: A policy network learns driving actions using VAE-encoded states plus vehicle measurements

**Training Pipeline Architecture**
```mermaid
graph LR
    subgraph "Phase 1: Data Collection"
        manual["Manual Driving"]
        collect_py["collect_data.py"]
        images["10k Images<br/>160x80x3"]
    end
    
    subgraph "Phase 2: VAE Training"
        train_vae["train_vae.py"]
        vae_model["VAE Model<br/>vae/models/"]
    end
    
    subgraph "Phase 3: PPO Training"
        train_py["train.py"]
        carla_env["CarlaLapEnv<br/>CarlaRouteEnv"]
        ppo_agent["PPO Agent"]
        checkpoints["pretrained_agent/"]
    end
    
    manual --> collect_py
    collect_py --> images
    images --> train_vae
    train_vae --> vae_model
    
    vae_model --> train_py
    carla_env --> train_py
    train_py --> ppo_agent
    ppo_agent --> checkpoints
```

Sources: [README.md:55-68](), [CarlaEnv/collect_data.py](), [vae/train_vae.py](), [train.py]()

## Environment Capabilities

The system provides two distinct Gym-compatible environments for different autonomous driving scenarios:

| Environment | Class | Use Case | Description |
|-------------|-------|----------|-------------|
| Lap Environment | `CarlaLapEnv` | Track Following | Trains agents to follow a predetermined lap in Town07 |
| Route Environment | `CarlaRouteEnv` | Point-to-Point Navigation | Trains agents to navigate between arbitrary waypoints |

Both environments integrate with CARLA's Town07 map and provide standardized observation spaces, reward functions, and episode management.

### Navigation System Architecture

The system includes a comprehensive navigation stack that supports both autonomous agents and the training environments:

**Navigation Component Hierarchy**
```mermaid
graph TD
    subgraph "Navigation Agents"
        agent_base["Agent<br/>(agents/agent.py)"]
        basic_agent["BasicAgent<br/>(agents/basic_agent.py)"]
        roaming_agent["RoamingAgent<br/>(agents/roaming_agent.py)"]
    end
    
    subgraph "Planning System"
        global_planner["GlobalRoutePlanner<br/>(planner.py)"]
        local_planner["LocalPlanner<br/>(agents/tools/local_planner.py)"]
        pid_controller["VehiclePIDController<br/>(agents/tools/misc.py)"]
    end
    
    subgraph "Support Components"
        route_dao["GlobalRoutePlannerDAO<br/>(planner.py)"]
        misc_tools["misc.py<br/>(agents/tools/)"]
    end
    
    agent_base --> basic_agent
    agent_base --> roaming_agent
    
    basic_agent --> global_planner
    basic_agent --> local_planner
    local_planner --> pid_controller
    
    global_planner --> route_dao
    pid_controller --> misc_tools
```

Sources: [CarlaEnv/carla_lap_env.py:38-40](), [CarlaEnv/carla_route_env.py:38-40](), [CarlaEnv/agents/](), [CarlaEnv/planner.py]()

## Key Research Contributions

The system makes several notable contributions to autonomous driving research:

### 1. VAE-Enhanced State Representation
The framework demonstrates that training VAEs on semantic segmentation maps rather than RGB images significantly improves learning efficiency. This approach provides more informative state representations that accelerate policy learning.

### 2. Checkpoint-Based Training Acceleration
The system implements a checkpoint mechanism that saves progress every 50 meters and resets agents to the furthest checkpoint upon failure. This "fail faster" approach prevents agents from repeatedly driving easy sections while struggling with difficult turns.

### 3. Dual Environment Framework
By providing both lap-based and route-based training environments, the system enables research into different aspects of autonomous driving, from basic lane following to complex navigation scenarios.

### 4. Complete Tooling Ecosystem
The framework includes comprehensive tools for model inspection, evaluation, and analysis:

**System Tools and Scripts**
```mermaid
graph TB
    subgraph "Training Tools"
        train_script["train.py<br/>PPO Training"]
        train_vae_script["vae/train_vae.py<br/>VAE Training"]
        collect_script["CarlaEnv/collect_data.py<br/>Data Collection"]
    end
    
    subgraph "Evaluation Tools"
        run_eval["run_eval.py<br/>Agent Evaluation"]
        inspect_agent["inspect_agent.py<br/>Agent Inspector"]
        inspect_vae["vae/inspect_vae.py<br/>VAE Inspector"]
    end
    
    subgraph "Model Storage"
        pretrained["pretrained_agent/<br/>Model Checkpoints"]
        vae_models["vae/models/<br/>VAE Checkpoints"]
    end
    
    subgraph "Utilities"
        utils["utils.py<br/>Math & TensorFlow Utils"]
        hud["CarlaEnv/hud.py<br/>Visualization"]
        wrappers["CarlaEnv/wrappers.py<br/>CARLA API Wrappers"]
    end
    
    train_script --> pretrained
    train_vae_script --> vae_models
    collect_script --> train_vae_script
    
    pretrained --> run_eval
    pretrained --> inspect_agent
    vae_models --> inspect_vae
    vae_models --> inspect_agent
    
    train_script --> utils
    run_eval --> hud
    collect_script --> wrappers
```

Sources: [README.md:176-203](), [train.py](), [run_eval.py](), [inspect_agent.py](), [vae/inspect_vae.py]()

## Performance Characteristics

The system achieves several performance benchmarks:

- **Training Speed**: Reliable lap completion in ~8 hours on NVIDIA GTX 970
- **Driving Distance**: Pretrained agent drives approximately 850 meters on Town07 lap
- **Hardware Requirements**: 4+ GB VRAM, compatible with consumer GPUs
- **Environment**: CARLA 0.9.5, Town07 map specifically optimized

The framework prioritizes practical applicability with out-of-the-box functionality, making it suitable for rapid hypothesis testing and iterative development in autonomous driving research.

Sources: [README.md:5-14](), [README.md:43](), [README.md:73-83](), [README.md:98-104]()

---


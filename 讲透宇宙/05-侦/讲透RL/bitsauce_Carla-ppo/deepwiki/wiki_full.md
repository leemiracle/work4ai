# Page: Overview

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

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



This guide provides step-by-step instructions for getting started with the Carla-ppo autonomous driving system. It covers running the pretrained PPO agent, training new models from scratch, and collecting data for VAE training. For detailed information about the system architecture, see [System Architecture](#2). For research background and methodology, see [Research Background](#1.2).

## Prerequisites

Before running any components of the system, ensure you have the following requirements installed:

| Component | Version | Notes |
|-----------|---------|-------|
| Python | 3.6 | Required for compatibility |
| CARLA | 0.9.5 | Urban driving simulator |
| TensorFlow GPU | 1.13+ | Deep learning framework |
| OpenAI Gym | 0.12.0+ | Environment interface |
| OpenCV Python | 4.0.0+ | Image processing |
| GPU Memory | 4GB+ | Minimum VRAM requirement |

**CARLA Setup Requirements:**
- CARLA Python API must be available via `import carla`
- Set environment variable `CARLA_ROOT` to point to your CARLA installation directory
- Ensure `Town07` map is included in your CARLA build
- Recommended: Build editor-less CARLA version using `make package`

Sources: [README.md:72-83]()

## Running the Pretrained Agent

The fastest way to see the system in action is to run the provided pretrained PPO agent that can navigate the Town07 lap environment.

### Quick Start Command

```bash
export CARLA_ROOT=/path/to/your/carla/installation
python run_eval.py --model_name pretrained_agent -start_carla
```

This command will:
1. Automatically start CARLA server
2. Load the pretrained agent from `models/pretrained_agent/`
3. Initialize the Town07 lap environment
4. Begin autonomous driving demonstration

### Pretrained Agent Workflow

```mermaid
graph LR
    START["`run_eval.py`"] --> CARLA["`CARLA Server`"]
    START --> LOAD["`Load Agent`"]
    LOAD --> VAE["`VAE Model`"]
    LOAD --> PPO["`PPO Policy`"]
    
    CARLA --> ENV["`CarlaLapEnv`"]
    ENV --> CAMERA["`Camera Sensor`"]
    CAMERA --> ENCODE["`VAE Encoding`"]
    
    ENCODE --> STATE["`Encoded State`"]
    VAE --> STATE
    PPO --> ACTION["`Vehicle Control`"]
    STATE --> PPO
    
    ACTION --> VEHICLE["`Vehicle Control`"]
    VEHICLE --> ENV
```

The pretrained agent should successfully drive approximately 850 meters along the designated lap route in Town07.

Sources: [README.md:84-104](), [run_eval.py]()

## Training a New Agent

To train a new PPO agent from scratch using the three-phase training pipeline:

### Training Command

```bash
export CARLA_ROOT=/path/to/your/carla/installation
python train.py --model_name my_new_agent -start_carla
```

### Training Pipeline Architecture

```mermaid
graph TD
    TRAIN["`train.py`"] --> CARLA["`CARLA Server`"]
    TRAIN --> LOAD_VAE["`Load VAE Model`"]
    
    CARLA --> LAP_ENV["`CarlaLapEnv`"]
    LAP_ENV --> CAMERA["`Camera Sensor`"]
    LAP_ENV --> MEASUREMENTS["`Vehicle Measurements`"]
    
    CAMERA --> VAE_ENCODE["`VAE Encoding`"]
    LOAD_VAE --> VAE_ENCODE
    
    VAE_ENCODE --> STATE["`Combined State`"]
    MEASUREMENTS --> STATE
    
    STATE --> PPO_AGENT["`PPO Agent`"]
    PPO_AGENT --> ACTIONS["`Vehicle Actions`"]
    ACTIONS --> LAP_ENV
    
    PPO_AGENT --> CHECKPOINTS["`models/my_new_agent/`"]
    PPO_AGENT --> LOGS["`TensorBoard Logs`"]
    PPO_AGENT --> VIDEOS["`Evaluation Videos`"]
```

### Training Outputs

Training will create the following directory structure:

```
models/my_new_agent/
├── model.ckpt-*     # TensorFlow checkpoint files
├── events.out.*     # TensorBoard log files
└── videos/          # Evaluation episode recordings
```

### Monitoring Training Progress

Monitor training progress using TensorBoard:

```bash
tensorboard --logdir models/
```

Sources: [README.md:106-128](), [train.py]()

## Data Collection and VAE Training

The system uses a three-phase training approach. If you want to train your own VAE model, you'll need to collect driving data first.

### Phase 1: Data Collection

Collect training images by manually driving in CARLA:

```bash
python CarlaEnv/collect_data.py --output_dir vae/my_data -start_carla
```

**Data Collection Process:**
1. CARLA will start with manual driving controls
2. Press `SPACE` to begin recording frames
3. Drive around Town07 to collect diverse scenarios
4. 10,000 images (160x80x3) will be saved by default

### Phase 2: VAE Training

Train the variational autoencoder on collected data:

```bash
cd vae
python train_vae.py --model_name my_trained_vae --dataset my_data
```

### Phase 3: PPO Training

Use the trained VAE for PPO agent training:

```bash
python train.py --model_name my_agent --vae_model_dir vae/models/my_trained_vae
```

### VAE Training Architecture

```mermaid
graph LR
    COLLECT["`collect_data.py`"] --> IMAGES["`Raw Images`"]
    IMAGES --> TRAIN_VAE["`train_vae.py`"]
    
    TRAIN_VAE --> ENCODER["`VAE Encoder`"]
    TRAIN_VAE --> DECODER["`VAE Decoder`"]
    
    ENCODER --> LATENT["`Latent Space Z`"]
    LATENT --> DECODER
    DECODER --> RECONSTRUCTION["`Reconstructed Images`"]
    
    ENCODER --> SAVED_VAE["`vae/models/my_trained_vae/`"]
    DECODER --> SAVED_VAE
```

Sources: [README.md:130-153](), [CarlaEnv/collect_data.py](), [vae/train_vae.py]()

## Inspection and Analysis Tools

The system provides several tools for inspecting trained models and understanding agent behavior.

### VAE Inspection

Analyze VAE reconstructions and latent space:

```bash
cd vae
python inspect_vae.py --model_dir models/my_trained_vae
```

This tool allows you to:
- Visualize VAE reconstructions
- Manipulate latent space vector `z`
- Compare different VAE models
- Use "Set z by image" to seed latent vectors

### Agent Decision Inspection

Analyze how latent space changes affect agent decisions:

```bash
python inspect_agent.py --model_name my_trained_agent
```

### File Structure Overview

| File | Purpose |
|------|---------|
| `run_eval.py` | Run trained models in evaluation mode |
| `train.py` | Train PPO agents in lap environment |
| `inspect_agent.py` | Inspect agent decision-making process |
| `CarlaEnv/collect_data.py` | Manual data collection for VAE training |
| `vae/train_vae.py` | Train variational autoencoder models |
| `vae/inspect_vae.py` | Inspect VAE reconstructions and latent space |
| `models/` | Agent checkpoints and training artifacts |
| `vae/models/` | VAE model checkpoints |

Sources: [README.md:155-175](), [inspect_agent.py](), [vae/inspect_vae.py]()

## Expected Performance

The pretrained agent demonstrates the following capabilities:
- Successfully navigates approximately 850 meters of the Town07 lap
- Maintains center lane driving behavior
- Achieves target speed of 20 km/h
- Training convergence in approximately 8 hours on GTX 970

For detailed analysis of environment design, reward functions, and performance optimization, see the full project documentation.

Sources: [README.md:43-44](), [README.md:99-100]()

---

# Page: Research Background

# Research Background

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/Accelerating_Training_of_DeepRL_Based_AV_Agents_Through_Env_Designs.pdf](doc/Accelerating_Training_of_DeepRL_Based_AV_Agents_Through_Env_Designs.pdf)
- [doc/ppo_training_pipeline.jpg](doc/ppo_training_pipeline.jpg)

</details>



This document explains the research context and methodology behind accelerating Deep Reinforcement Learning (Deep RL) training for autonomous driving through strategic environment design and state representation learning. It covers the motivation for combining Proximal Policy Optimization (PPO) with Variational Autoencoders (VAE) in the CARLA simulation environment.

For implementation details of the training pipeline, see [Training Pipeline](#5). For information about the CARLA environment integration, see [CARLA Environment Integration](#3).

## Motivation and Research Challenges

Deep Reinforcement Learning for autonomous driving faces several fundamental challenges that this research addresses through methodological innovations in environment design and state representation.

### Sample Efficiency Problem

Traditional end-to-end RL approaches for autonomous driving suffer from poor sample efficiency, requiring millions of simulation steps to learn effective driving policies. This stems from:

- **High-dimensional visual input**: Raw camera images (160x80x3) contain significant irrelevant information
- **Sparse reward signals**: Driving tasks provide limited feedback until completion or failure  
- **Complex state spaces**: Real-world driving scenarios involve numerous state variables and edge cases

### Environment Design for Training Acceleration

The research methodology focuses on environment design as a key factor in accelerating Deep RL training. Rather than relying solely on algorithmic improvements, this approach structures the learning environment to provide more effective training signals.

**Research Methodology Flow**

```mermaid
graph TD
    subgraph "Research Problem"
        CHALLENGE["Sample Inefficiency in<br/>Autonomous Driving RL"]
        HIGHDIM["High-dimensional<br/>Visual State Space"]
        SPARSE["Sparse Reward<br/>Signals"]
    end
    
    subgraph "Methodological Approach"
        ENVDESIGN["Environment Design<br/>for Training Acceleration"]
        STATEREP["State Representation<br/>Learning via VAE"]
        STRUCTURED["Structured Training<br/>Environments"]
    end
    
    subgraph "Technical Implementation"
        THREEPHASE["Three-Phase<br/>Training Pipeline"]
        PPOVAE["PPO + VAE<br/>Integration"]
        CARLAENV["CARLA Simulation<br/>Environment"]
    end
    
    CHALLENGE --> ENVDESIGN
    HIGHDIM --> STATEREP
    SPARSE --> STRUCTURED
    
    ENVDESIGN --> THREEPHASE
    STATEREP --> PPOVAE
    STRUCTURED --> CARLAENV
    
    THREEPHASE --> PPOVAE
    PPOVAE --> CARLAENV
```

## PPO+VAE Methodology

The core research contribution combines Proximal Policy Optimization with Variational Autoencoders to address state representation and sample efficiency challenges simultaneously.

### State Representation Learning

The VAE component learns compact latent representations of visual observations, transforming high-dimensional camera images into low-dimensional encoded states that preserve driving-relevant information while discarding irrelevant details.

**Key Benefits:**
- **Dimensionality reduction**: 160x80x3 images → compact latent vectors
- **Noise filtering**: Removes visual artifacts and irrelevant scene elements
- **Generalization**: Learned representations transfer across different driving scenarios

### Policy Learning with PPO

PPO provides stable policy updates while maintaining sample efficiency through:
- **Clipped objective function**: Prevents destructive policy updates
- **Value function learning**: Estimates state values for improved training signals
- **On-policy learning**: Ensures training stability in complex environments

**PPO+VAE Integration Architecture**

```mermaid
graph LR
    subgraph "Input Processing"
        CAMERA["Camera Sensor<br/>160x80x3 RGB"]
        VEHICLE["Vehicle Measurements<br/>Speed, Position, etc."]
    end
    
    subgraph "State Representation"
        VAE_ENCODER["VAE Encoder<br/>Image → Latent Vector"]
        STATE_CONCAT["State Concatenation<br/>Latent + Measurements"]
    end
    
    subgraph "Policy Learning"
        PPO_ACTOR["PPO Actor Network<br/>Policy π(a|s)"]
        PPO_CRITIC["PPO Critic Network<br/>Value V(s)"]
        ACTION["Driving Actions<br/>Steering, Throttle, Brake"]
    end
    
    CAMERA --> VAE_ENCODER
    VEHICLE --> STATE_CONCAT
    VAE_ENCODER --> STATE_CONCAT
    
    STATE_CONCAT --> PPO_ACTOR
    STATE_CONCAT --> PPO_CRITIC
    PPO_ACTOR --> ACTION
```

Sources: System architecture diagrams, training pipeline overview

## Three-Phase Training Pipeline

The research methodology implements a structured three-phase approach that separates representation learning from policy learning, enabling more efficient training.

### Phase 1: Manual Data Collection

Human demonstrations provide diverse driving scenarios for training the VAE representation model. This phase uses the `collect_data.py` system to gather visual data across different driving conditions.

### Phase 2: VAE Training  

Unsupervised learning of visual representations using the collected image data. The VAE learns to encode and reconstruct driving scenes, capturing essential visual features for autonomous driving.

### Phase 3: PPO Policy Training

Reinforcement learning using the pretrained VAE encoder to provide compact state representations. The policy network learns driving behaviors using these encoded states combined with vehicle measurements.

**Training Phase Dependencies**

```mermaid
graph TD
    subgraph "Phase 1: Data Collection"
        MANUAL["Manual Driving<br/>collect_data.py"]
        DATASET["Image Dataset<br/>Diverse Scenarios"]
    end
    
    subgraph "Phase 2: Representation Learning"
        VAE_TRAIN["VAE Training<br/>vae/train_vae.py"]
        VAE_MODEL["Trained VAE<br/>vae/models/"]
    end
    
    subgraph "Phase 3: Policy Learning"
        PPO_TRAIN["PPO Training<br/>train.py"]
        CARLA_ENV["CarlaLapEnv<br/>CarlaRouteEnv"]
        POLICY_MODEL["Trained Policy<br/>pretrained_agent/"]
    end
    
    MANUAL --> DATASET
    DATASET --> VAE_TRAIN
    VAE_TRAIN --> VAE_MODEL
    
    VAE_MODEL --> PPO_TRAIN
    CARLA_ENV --> PPO_TRAIN
    PPO_TRAIN --> POLICY_MODEL
```

Sources: Training pipeline architecture, phase separation methodology

## Environment Design Contributions

### Structured Learning Environments

The research implements two complementary training environments that provide different learning challenges:

| Environment | Purpose | Characteristics |
|-------------|---------|-----------------|
| `CarlaLapEnv` | Closed-loop learning | Predetermined track, consistent challenges |
| `CarlaRouteEnv` | Point-to-point navigation | Variable routes, diverse scenarios |

### Navigation System Integration

The modular navigation system (`agents/` package) provides baseline behaviors and tools that support the RL training process:

- **`BasicAgent`**: Traffic-aware navigation for comparison baselines
- **`RoamingAgent`**: Random exploration for data collection
- **Planning tools**: Route computation and waypoint following utilities

### Simulation Environment Benefits

CARLA provides a controlled yet realistic environment for autonomous driving research:
- **Deterministic physics**: Reproducible experiments and consistent training
- **Rich sensor simulation**: Camera, collision, and lane detection sensors
- **Town07 environment**: Complex urban scenarios with traffic and intersections

## Research Impact and Applications

This methodology demonstrates how environment design and representation learning can significantly accelerate Deep RL training for autonomous driving tasks. The approach addresses fundamental challenges in sample efficiency while maintaining the flexibility of end-to-end learning.

**Key Research Contributions:**
- Integration of unsupervised representation learning with policy optimization
- Structured training pipeline that separates concerns for more efficient learning
- Modular environment design that supports diverse training scenarios
- Comprehensive tooling for model inspection and evaluation

Sources: Overall system architecture, research methodology overview

---

# Page: System Architecture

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

# Page: CARLA Environment Integration

# CARLA Environment Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CarlaEnv/carla_lap_env.py](CarlaEnv/carla_lap_env.py)
- [CarlaEnv/carla_route_env.py](CarlaEnv/carla_route_env.py)
- [CarlaEnv/wrappers.py](CarlaEnv/wrappers.py)

</details>



This document covers the CARLA simulator integration layer, which provides OpenAI Gym-compatible environments for autonomous driving research and training. The integration includes two main gym environments (`CarlaLapEnv` and `CarlaRouteEnv`), a comprehensive wrapper system for the CARLA API, and automated data collection capabilities.

For specific details about the gym environment implementations, see [Gym Environments](#3.1). For information about the CARLA API wrapper classes, see [CARLA API Wrappers](#3.2). For data collection functionality, see [Data Collection System](#3.3).

## Architecture Overview

The CARLA environment integration provides a standardized interface between reinforcement learning agents and the CARLA simulator through the OpenAI Gym API. The system consists of three main layers: gym environments, CARLA API wrappers, and the CARLA simulator itself.

```mermaid
graph TB
    subgraph "RL Agent Layer"
        AGENT["RL Agent<br/>(PPO/VAE)"]
    end
    
    subgraph "Gym Environment Layer"
        LAP["CarlaLapEnv<br/>carla_lap_env.py"]
        ROUTE["CarlaRouteEnv<br/>carla_route_env.py"]
    end
    
    subgraph "CARLA Wrapper Layer"
        WORLD["World<br/>wrappers.py"]
        VEHICLE["Vehicle<br/>wrappers.py"]
        CAMERA["Camera<br/>wrappers.py"]
        COLLISION["CollisionSensor<br/>wrappers.py"]
        LANE["LaneInvasionSensor<br/>wrappers.py"]
    end
    
    subgraph "CARLA Simulator"
        CLIENT["carla.Client"]
        SERVER["CARLA Server<br/>Town07"]
    end
    
    subgraph "Visualization"
        HUD["HUD System<br/>hud.py"]
        PYGAME["Pygame Display"]
    end
    
    AGENT --> LAP
    AGENT --> ROUTE
    
    LAP --> WORLD
    ROUTE --> WORLD
    LAP --> VEHICLE
    ROUTE --> VEHICLE
    LAP --> CAMERA
    ROUTE --> CAMERA
    
    WORLD --> CLIENT
    VEHICLE --> CLIENT
    CAMERA --> CLIENT
    COLLISION --> CLIENT
    LANE --> CLIENT
    
    CLIENT --> SERVER
    
    LAP --> HUD
    ROUTE --> HUD
    HUD --> PYGAME
```

Sources: [CarlaEnv/carla_lap_env.py](), [CarlaEnv/carla_route_env.py](), [CarlaEnv/wrappers.py]()

## Gym Environment Types

The system provides two main gym environments that offer different training scenarios for autonomous driving agents.

### CarlaLapEnv

The `CarlaLapEnv` class implements a predetermined lap-based driving environment around the outskirts of Town07. This environment is designed for consistent, repeatable training scenarios.

| Feature | Description |
|---------|-------------|
| Track Type | Fixed lap around Town07 outskirts |
| Reset Behavior | Teleports to last checkpoint during training |
| Episode Termination | After 3 completed laps |
| Checkpoint System | Every 50 meters for training restarts |

### CarlaRouteEnv

The `CarlaRouteEnv` class implements a point-to-point navigation environment with randomly generated routes between spawn points in Town07.

| Feature | Description |
|---------|-------------|
| Route Type | Random point-to-point navigation |
| Reset Behavior | Generates new random route |
| Episode Termination | After 3000 meters traveled |
| Route Generation | Between random spawn points |

```mermaid
graph LR
    subgraph "CarlaLapEnv Features"
        LAP_TRACK["Fixed Track<br/>Predetermined Route"]
        LAP_CHECKPOINT["Checkpoint System<br/>50m intervals"]
        LAP_RESET["Training Reset<br/>Last checkpoint"]
    end
    
    subgraph "CarlaRouteEnv Features"
        ROUTE_RANDOM["Random Routes<br/>Point-to-point"]
        ROUTE_SPAWN["Spawn Points<br/>Town07 locations"]
        ROUTE_RESET["Route Reset<br/>New destination"]
    end
    
    subgraph "Common Features"
        ACTION["Action Space<br/>[steer, throttle]"]
        OBS["Observation Space<br/>RGB camera images"]
        REWARD["Custom Reward<br/>Function support"]
        SMOOTH["Action Smoothing<br/>Configurable"]
    end
    
    LAP_TRACK --> ACTION
    ROUTE_RANDOM --> ACTION
    ACTION --> OBS
    OBS --> REWARD
    REWARD --> SMOOTH
```

Sources: [CarlaEnv/carla_lap_env.py:20-42](), [CarlaEnv/carla_route_env.py:20-42]()

## CARLA Integration Layer

The wrapper layer in `wrappers.py` provides simplified, object-oriented interfaces to CARLA's API. These wrappers handle actor lifecycle management, sensor configuration, and event processing.

### Core Wrapper Classes

| Class | Purpose | Key Features |
|-------|---------|--------------|
| `World` | Simulation management | Actor lifecycle, world ticking, cleanup |
| `Vehicle` | Vehicle control | Physics control, sensor attachment, speed calculation |
| `Camera` | Image capture | RGB sensor, configurable resolution, callback system |
| `CollisionSensor` | Collision detection | Event-based collision notifications |
| `LaneInvasionSensor` | Lane marking detection | Lane crossing event notifications |

```mermaid
graph TB
    subgraph "CarlaActorBase"
        BASE["CarlaActorBase<br/>Base wrapper class"]
    end
    
    subgraph "Vehicle Wrappers"
        VEHICLE_WRAP["Vehicle<br/>lincoln.mkz2017"]
        CONTROL["VehicleControl<br/>steer/throttle/brake"]
    end
    
    subgraph "Sensor Wrappers"
        CAMERA_WRAP["Camera<br/>RGB sensor"]
        COLLISION_WRAP["CollisionSensor<br/>collision detection"]
        LANE_WRAP["LaneInvasionSensor<br/>lane detection"]
    end
    
    subgraph "World Management"
        WORLD_WRAP["World<br/>actor_list management"]
        MAP["Map<br/>waypoint access"]
    end
    
    BASE --> VEHICLE_WRAP
    BASE --> CAMERA_WRAP
    BASE --> COLLISION_WRAP
    BASE --> LANE_WRAP
    
    VEHICLE_WRAP --> CONTROL
    WORLD_WRAP --> MAP
    
    VEHICLE_WRAP -.-> COLLISION_WRAP
    VEHICLE_WRAP -.-> LANE_WRAP
    CAMERA_WRAP -.-> VEHICLE_WRAP
```

Sources: [CarlaEnv/wrappers.py:55-80](), [CarlaEnv/wrappers.py:186-218](), [CarlaEnv/wrappers.py:223-244]()

## Connection and Simulation Management

Both gym environments handle CARLA server connection, simulation mode configuration, and automated server startup when needed.

### Server Management

The environments support both manual and automatic CARLA server startup through the `start_carla` parameter. When enabled, the system automatically launches the CARLA server with appropriate Town07 configuration.

```python
# Automatic server startup configuration
launch_command = [carla_path, "Town07"]
if synchronous: 
    launch_command += ["-benchmark"]
launch_command += ["-fps=%i" % fps]
```

### Synchronization Modes

| Mode | Behavior | Use Case |
|------|----------|----------|
| Synchronous | Fixed timestep, deterministic | Training, reproducible results |
| Asynchronous | Real-time simulation | Interactive testing, human play |

### Camera Configurations

The system provides predefined camera transforms for different viewing perspectives:

| Camera Type | Transform | Purpose |
|-------------|-----------|---------|
| `dashboard` | `carla.Location(x=1.6, z=1.7)` | Agent observation input |
| `spectator` | `carla.Location(x=-5.5, z=2.8), pitch=-15` | Human visualization |

Sources: [CarlaEnv/carla_lap_env.py:94-120](), [CarlaEnv/carla_route_env.py:94-120](), [CarlaEnv/wrappers.py:46-49]()

## Key Features and Capabilities

### Action and Observation Spaces

Both environments implement standardized gym interfaces with:
- **Action Space**: `gym.spaces.Box([-1, 0], [1, 1])` for `[steering, throttle]`
- **Observation Space**: Configurable RGB image resolution (default 1280x720)
- **State Encoding**: Support for custom `encode_state_fn` to transform raw images

### Reward System

The environments support custom reward functions through the `reward_fn` parameter. The default implementation rewards forward speed aligned with waypoint direction:

```python
def reward_fn(env):
    fwd = vector(env.vehicle.get_velocity())
    wp_fwd = vector(env.current_waypoint.transform.rotation.get_forward_vector())
    if np.dot(fwd[:2], wp_fwd[:2]) > 0:
        return env.vehicle.get_speed()
    return 0
```

### Metrics and Monitoring

The environments automatically track comprehensive driving metrics:

| Metric | Description |
|--------|-------------|
| `distance_traveled` | Total distance in meters |
| `distance_from_center` | Current lane center deviation |
| `center_lane_deviation` | Average lane center deviation |
| `speed_accum` | Accumulated speed for averaging |
| `laps_completed` | Progress through laps/routes |

### Rendering Modes

The environments support multiple rendering modes for different use cases:

| Mode | Output | Purpose |
|------|--------|---------|
| `human` | Pygame display with HUD | Interactive visualization |
| `rgb_array` | Display buffer as numpy array | Video recording |
| `rgb_array_no_hud` | Clean spectator view | Clean video output |
| `state_pixels` | Observation camera image | Agent input inspection |

Sources: [CarlaEnv/carla_lap_env.py:134-142](), [CarlaEnv/carla_lap_env.py:467-482](), [CarlaEnv/carla_lap_env.py:265-308]()

---

# Page: Gym Environments

# Gym Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CarlaEnv/carla_lap_env.py](CarlaEnv/carla_lap_env.py)
- [CarlaEnv/carla_route_env.py](CarlaEnv/carla_route_env.py)
- [doc/town07_lap.png](doc/town07_lap.png)

</details>



This document details the two OpenAI Gym environment implementations that provide the interface between reinforcement learning agents and the CARLA simulator. These environments (`CarlaLapEnv` and `CarlaRouteEnv`) implement standardized RL interfaces while managing CARLA simulation, vehicle control, sensor data collection, and reward computation.

For information about the underlying CARLA API abstractions, see [CARLA API Wrappers](#3.2). For data collection capabilities, see [Data Collection System](#3.3).

## Environment Architecture

The system provides two distinct Gym environments that share common infrastructure but differ in their task definitions and episode management:

```mermaid
graph TB
    subgraph "Gym Interface"
        GYM_ENV["gym.Env"]
    end
    
    subgraph "Environment Implementations"
        LAP_ENV["CarlaLapEnv"]
        ROUTE_ENV["CarlaRouteEnv"]
    end
    
    subgraph "CARLA Integration Layer"
        WORLD["World"]
        VEHICLE["Vehicle"] 
        CAMERA["Camera"]
        HUD["HUD"]
    end
    
    subgraph "CARLA Simulator"
        CLIENT["carla.Client"]
        SERVER["CARLA Server"]
    end
    
    subgraph "Navigation Components"
        WAYPOINTS["route_waypoints"]
        PLANNER["compute_route_waypoints"]
        ROAD_OPTIONS["RoadOption"]
    end
    
    GYM_ENV --> LAP_ENV
    GYM_ENV --> ROUTE_ENV
    
    LAP_ENV --> WORLD
    LAP_ENV --> VEHICLE
    LAP_ENV --> CAMERA
    LAP_ENV --> HUD
    LAP_ENV --> WAYPOINTS
    
    ROUTE_ENV --> WORLD
    ROUTE_ENV --> VEHICLE
    ROUTE_ENV --> CAMERA
    ROUTE_ENV --> HUD
    ROUTE_ENV --> WAYPOINTS
    
    WORLD --> CLIENT
    VEHICLE --> CLIENT
    CAMERA --> CLIENT
    CLIENT --> SERVER
    
    WAYPOINTS --> PLANNER
    PLANNER --> ROAD_OPTIONS
```

Sources: [CarlaEnv/carla_lap_env.py:20-43](), [CarlaEnv/carla_route_env.py:20-43]()

## CarlaLapEnv Implementation

The `CarlaLapEnv` class provides a lap-based driving environment designed for consistent training scenarios:

```mermaid
graph TD
    subgraph "CarlaLapEnv State Management"
        RESET["reset(is_training)"]
        STEP["step(action)"]
        RENDER["render(mode)"]
        CLOSE["close()"]
    end
    
    subgraph "Route Management" 
        LAP_START["lap_start_wp"]
        ROUTE_WP["route_waypoints"]
        CURRENT_WP["current_waypoint_index"]
        CHECKPOINT_WP["checkpoint_waypoint_index"]
    end
    
    subgraph "Episode Termination"
        LAP_COUNT["laps_completed"]
        THREE_LAPS["laps_completed >= 3"]
        TERMINAL["terminal_state = True"]
    end
    
    subgraph "Training Support"
        CHECKPOINT_FREQ["checkpoint_frequency = 50m"]
        TRAINING_RESET["Teleport to checkpoint"]
        EVAL_RESET["Teleport to start"]
    end
    
    RESET --> LAP_START
    LAP_START --> ROUTE_WP
    ROUTE_WP --> CURRENT_WP
    
    STEP --> CURRENT_WP
    CURRENT_WP --> LAP_COUNT
    LAP_COUNT --> THREE_LAPS
    THREE_LAPS --> TERMINAL
    
    RESET --> CHECKPOINT_WP
    CHECKPOINT_WP --> CHECKPOINT_FREQ
    CHECKPOINT_FREQ --> TRAINING_RESET
    RESET --> EVAL_RESET
```

### Key Features

| Feature | Implementation | Line Reference |
|---------|---------------|----------------|
| Route Definition | Predetermined lap around Town07 outskirts | [CarlaEnv/carla_lap_env.py:188-190]() |
| Episode Length | 3 complete laps | [CarlaEnv/carla_lap_env.py:393-395]() |
| Training Checkpoints | Every 50 meters along route | [CarlaEnv/carla_lap_env.py:399-400]() |
| Reset Behavior | Teleport to checkpoint (training) or start (eval) | [CarlaEnv/carla_lap_env.py:206-213]() |

The environment generates its route using a specific plan sequence:

[CarlaEnv/carla_lap_env.py:188-190]()
```python
self.route_waypoints = compute_route_waypoints(self.world.map, lap_start_wp, lap_start_wp, resolution=1.0,
                                               plan=[RoadOption.STRAIGHT] + [RoadOption.RIGHT] * 2 + [RoadOption.STRAIGHT] * 5)
```

Sources: [CarlaEnv/carla_lap_env.py:20-195](), [CarlaEnv/carla_lap_env.py:393-401]()

## CarlaRouteEnv Implementation

The `CarlaRouteEnv` class provides point-to-point navigation between randomly selected spawn points:

```mermaid
graph TD
    subgraph "CarlaRouteEnv State Management"
        RESET_ROUTE["reset()"]
        NEW_ROUTE["new_route()"]
        STEP_ROUTE["step(action)"]
    end
    
    subgraph "Route Generation"
        SPAWN_POINTS["map.get_spawn_points()"]
        RANDOM_SELECT["np.random.choice(spawn_points, 2)"]
        START_WP["start_wp"]
        END_WP["end_wp"]
        COMPUTE_ROUTE["compute_route_waypoints()"]
    end
    
    subgraph "Episode Management"
        ROUTE_COMPLETE["current_waypoint_index >= len(route_waypoints)-1"]
        NEW_ROUTE_TRIGGER["Generate new route"]
        MAX_DISTANCE["distance_traveled >= 3000m"]
        TERMINAL_ROUTE["terminal_state = True"]
    end
    
    RESET_ROUTE --> NEW_ROUTE
    NEW_ROUTE --> SPAWN_POINTS
    SPAWN_POINTS --> RANDOM_SELECT
    RANDOM_SELECT --> START_WP
    RANDOM_SELECT --> END_WP
    START_WP --> COMPUTE_ROUTE
    END_WP --> COMPUTE_ROUTE
    
    STEP_ROUTE --> ROUTE_COMPLETE
    ROUTE_COMPLETE --> NEW_ROUTE_TRIGGER
    NEW_ROUTE_TRIGGER --> NEW_ROUTE
    
    STEP_ROUTE --> MAX_DISTANCE
    MAX_DISTANCE --> TERMINAL_ROUTE
```

### Key Features

| Feature | Implementation | Line Reference |
|---------|---------------|----------------|
| Route Generation | Random selection of start/end spawn points | [CarlaEnv/carla_route_env.py:221]() |
| Episode Length | Maximum 3000 meters traveled | [CarlaEnv/carla_route_env.py:143,382-383]() |
| Route Completion | Automatic new route generation | [CarlaEnv/carla_route_env.py:301-302]() |
| Reset Behavior | Always generates new random route | [CarlaEnv/carla_route_env.py:189-192]() |

Sources: [CarlaEnv/carla_route_env.py:189-241](), [CarlaEnv/carla_route_env.py:301-302](), [CarlaEnv/carla_route_env.py:382-383]()

## Common Environment Infrastructure

Both environments share identical core infrastructure and interfaces:

### Action and Observation Spaces

```mermaid
graph LR
    subgraph "Action Space"
        ACTION_BOX["gym.spaces.Box"]
        STEER["steer: [-1, 1]"]
        THROTTLE["throttle: [0, 1]"]
    end
    
    subgraph "Observation Space"
        OBS_BOX["gym.spaces.Box"]
        CAMERA_RES["obs_res: (width, height, 3)"]
        PIXEL_RANGE["pixel values: [0.0, 1.0]"]
    end
    
    subgraph "State Processing"
        RAW_IMAGE["raw camera image"]
        ENCODE_FN["encode_state_fn()"]
        ENCODED_STATE["encoded state vector"]
    end
    
    ACTION_BOX --> STEER
    ACTION_BOX --> THROTTLE
    
    OBS_BOX --> CAMERA_RES
    OBS_BOX --> PIXEL_RANGE
    
    RAW_IMAGE --> ENCODE_FN
    ENCODE_FN --> ENCODED_STATE
```

| Space | Configuration | Default Value | Line Reference |
|-------|---------------|---------------|----------------|
| Action Space | `gym.spaces.Box([-1, 0], [1, 1])` | Continuous control | [CarlaEnv/carla_lap_env.py:136]() |
| Observation Space | `gym.spaces.Box(low=0.0, high=1.0, shape=(*obs_res, 3))` | RGB image | [CarlaEnv/carla_lap_env.py:137]() |
| State Encoding | `encode_state_fn` parameter | Identity function | [CarlaEnv/carla_lap_env.py:141]() |

### Camera Configuration

Both environments use dual camera setup with configurable resolutions:

| Camera | Purpose | Transform | Line Reference |
|--------|---------|-----------|----------------|
| `dashcam` | Agent observations | `camera_transforms["dashboard"]` | [CarlaEnv/carla_lap_env.py:175-178]() |
| `camera` | Human visualization | `camera_transforms["spectator"]` | [CarlaEnv/carla_lap_env.py:179-182]() |

### Vehicle Control and Smoothing

Action smoothing is applied to reduce control jitter:

[CarlaEnv/carla_lap_env.py:332-333]()
```python
self.vehicle.control.steer = self.vehicle.control.steer * self.action_smoothing + steer * (1.0-self.action_smoothing)
self.vehicle.control.throttle = self.vehicle.control.throttle * self.action_smoothing + throttle * (1.0-self.action_smoothing)
```

Sources: [CarlaEnv/carla_lap_env.py:136-142](), [CarlaEnv/carla_lap_env.py:175-182](), [CarlaEnv/carla_lap_env.py:332-333]()

## Configuration Options

### Environment Initialization Parameters

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `host` | string | "127.0.0.1" | CARLA server IP address |
| `port` | int | 2000 | CARLA server port |
| `viewer_res` | tuple | (1280, 720) | Spectator camera resolution |
| `obs_res` | tuple | (1280, 720) | Observation camera resolution |
| `synchronous` | bool | True | Enable synchronous simulation mode |
| `fps` | int | 30 | Target simulation framerate |
| `action_smoothing` | float | 0.9 | Action smoothing factor (0.0-1.0) |
| `start_carla` | bool | True | Auto-start CARLA process |

### Automatic CARLA Management

Both environments can automatically launch CARLA when `start_carla=True`:

[CarlaEnv/carla_lap_env.py:96-120]()
```python
if start_carla:
    if "CARLA_ROOT" not in os.environ:
        raise Exception("${CARLA_ROOT} has not been set!")
    # ... locate CARLA distribution
    launch_command = [carla_path, "Town07"]
    if synchronous: launch_command += ["-benchmark"]
    launch_command += ["-fps=%i" % fps]
```

### Synchronous vs Asynchronous Modes

| Mode | Simulation Behavior | Performance | Use Case |
|------|-------------------|-------------|----------|
| Synchronous | World ticks on client command | Deterministic, slower | Training, debugging |
| Asynchronous | World runs at full speed | Non-deterministic, faster | Real-time interaction |

Sources: [CarlaEnv/carla_lap_env.py:48-92](), [CarlaEnv/carla_lap_env.py:96-120](), [CarlaEnv/carla_lap_env.py:153-157]()

## Usage Patterns

### Basic Environment Usage

```python
# Lap environment for consistent training
env = CarlaLapEnv(obs_res=(160, 80), reward_fn=custom_reward)

# Route environment for diverse scenarios  
env = CarlaRouteEnv(obs_res=(160, 80), reward_fn=custom_reward)

# Standard gym interface
observation = env.reset()
action = agent.predict(observation)
obs, reward, done, info = env.step(action)
```

### Custom State Encoding

Both environments support custom state encoding functions for dimensionality reduction:

[CarlaEnv/carla_lap_env.py:354]()
```python
encoded_state = self.encode_state_fn(self)
```

This enables integration with VAE models or other state representation techniques.

### Training vs Evaluation Modes

`CarlaLapEnv` supports different reset behaviors:

[CarlaEnv/carla_lap_env.py:206-213]()
```python
if is_training:
    # Teleport vehicle to last checkpoint
    waypoint, _ = self.route_waypoints[self.checkpoint_waypoint_index % len(self.route_waypoints)]
else:
    # Teleport vehicle to start of track
    waypoint, _ = self.route_waypoints[0]
```

Sources: [CarlaEnv/carla_lap_env.py:354](), [CarlaEnv/carla_lap_env.py:206-213](), [CarlaEnv/carla_lap_env.py:484-509](), [CarlaEnv/carla_route_env.py:473-498]()

---

# Page: CARLA API Wrappers

# CARLA API Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CarlaEnv/wrappers.py](CarlaEnv/wrappers.py)

</details>



This page documents the wrapper classes and utility functions that provide a simplified, higher-level interface to the CARLA simulator API. These wrappers abstract common operations, provide consistent lifecycle management, and enable easier integration with the reinforcement learning environment.

For information about the Gym environment implementations that use these wrappers, see [Gym Environments](#3.1). For details about the data collection system that leverages these wrappers, see [Data Collection System](#3.3).

## Purpose and Architecture

The CARLA API wrappers serve as an abstraction layer between the raw CARLA Python API and the application logic. They provide:

- **Lifecycle Management**: Automatic tracking and cleanup of spawned actors
- **Simplified Interfaces**: Pythonic wrappers around CARLA's C++ API bindings  
- **Event Handling**: Streamlined sensor callbacks and event processing
- **State Management**: Convenient access to actor properties and transformations

### Wrapper Class Hierarchy

```mermaid
graph TD
    CarlaActorBase["CarlaActorBase<br/>Base wrapper class"]
    CollisionSensor["CollisionSensor<br/>Collision detection"]
    LaneInvasionSensor["LaneInvasionSensor<br/>Lane invasion detection"]
    Camera["Camera<br/>Image capture"]
    Vehicle["Vehicle<br/>Vehicle control"]
    World["World<br/>Simulation manager"]
    
    CarlaActorBase --> CollisionSensor
    CarlaActorBase --> LaneInvasionSensor  
    CarlaActorBase --> Camera
    CarlaActorBase --> Vehicle
    
    World -.-> |"manages"| CarlaActorBase
    Vehicle -.-> |"can attach"| CollisionSensor
    Vehicle -.-> |"can attach"| LaneInvasionSensor
    Vehicle -.-> |"can attach"| Camera
```

Sources: [CarlaEnv/wrappers.py:55-244]()

## Core Wrapper Classes

### CarlaActorBase

The `CarlaActorBase` class provides the foundation for all CARLA actor wrappers, implementing common functionality for lifecycle management and method delegation.

| Feature | Implementation |
|---------|---------------|
| Actor Tracking | Automatically registers with world's `actor_list` |
| Cleanup | `destroy()` method removes from tracking and destroys CARLA actor |
| Method Delegation | `__getattr__` forwards missing methods to underlying CARLA actor |
| Tick Integration | Optional `tick()` method for per-frame updates |

Key methods:
- `destroy()` - Safe destruction with tracking removal
- `get_carla_actor()` - Access to underlying CARLA actor
- `tick()` - Per-frame update hook (overrideable)

Sources: [CarlaEnv/wrappers.py:55-80]()

### Vehicle Wrapper

The `Vehicle` class wraps CARLA vehicle actors and provides integrated sensor management and simplified control interfaces.

```mermaid
graph LR
    Vehicle["Vehicle wrapper"]
    CarlaVehicle["carla.Vehicle"]
    VehicleControl["carla.VehicleControl"]
    CollisionSensor["CollisionSensor"]
    LaneInvasionSensor["LaneInvasionSensor"]
    
    Vehicle --> CarlaVehicle
    Vehicle --> VehicleControl
    Vehicle -.-> |"optional"| CollisionSensor
    Vehicle -.-> |"optional"| LaneInvasionSensor
    
    CarlaVehicle --> |"apply_control()"| VehicleControl
```

**Constructor Parameters:**
- `world` - World wrapper instance
- `transform` - Initial spawn location/rotation  
- `on_collision_fn` - Optional collision callback
- `on_invasion_fn` - Optional lane invasion callback
- `vehicle_type` - Vehicle blueprint identifier

**Key Features:**
- Maintains internal `control` object for vehicle commands
- Automatic sensor attachment based on callback parameters
- Speed calculation from velocity vector
- Waypoint query integration

Sources: [CarlaEnv/wrappers.py:186-218]()

### Sensor Wrappers

#### Camera

The `Camera` wrapper handles image capture with configurable parameters and automatic format conversion.

| Parameter | Purpose |
|-----------|---------|
| `width`, `height` | Image dimensions |
| `transform` | Camera position/orientation |
| `sensor_tick` | Capture frequency |
| `attach_to` | Parent actor for attachment |
| `on_recv_image` | Image processing callback |
| `camera_type` | Sensor blueprint type |
| `color_converter` | Image format conversion |

The camera automatically converts CARLA's raw image data to NumPy arrays with standard RGB format.

Sources: [CarlaEnv/wrappers.py:145-181]()

#### CollisionSensor and LaneInvasionSensor

Both sensor wrappers follow the same pattern:
- Weak reference callbacks to prevent memory leaks
- Event history tracking
- Configurable callback functions for event handling

Sources: [CarlaEnv/wrappers.py:85-140]()

### World Wrapper

The `World` class manages the simulation environment and tracks all spawned actors.

```mermaid
graph TD
    WorldWrapper["World wrapper"]
    CarlaWorld["carla.World"]
    CarlaMap["carla.Map"]
    ActorList["actor_list[]"]
    
    CarlaClient["carla.Client"] --> CarlaWorld
    WorldWrapper --> CarlaWorld
    WorldWrapper --> CarlaMap
    WorldWrapper --> ActorList
    
    CarlaActorBase1["CarlaActorBase"] -.-> ActorList
    CarlaActorBase2["CarlaActorBase"] -.-> ActorList
    CarlaActorBase3["CarlaActorBase"] -.-> ActorList
```

**Core Responsibilities:**
- Actor lifecycle tracking via `actor_list`
- Simulation stepping through `tick()`
- Batch cleanup via `destroy()`
- Map access for navigation queries

Sources: [CarlaEnv/wrappers.py:223-244]()

## Utility Functions

### Spatial and Mathematical Utilities

The wrappers module includes several utility functions for common spatial calculations:

| Function | Purpose | Parameters |
|----------|---------|------------|
| `angle_diff(v0, v1)` | Signed angle between 2D vectors | Two 2D vectors |
| `distance_to_line(A, B, p)` | Point-to-line distance | Line endpoints A, B and point p |
| `vector(v)` | Convert CARLA types to NumPy | CARLA Location/Vector3D/Rotation |

### Display and Debugging

- `print_transform(transform)` - Formatted transform output
- `get_actor_display_name(actor, truncate=250)` - Human-readable actor names

### Camera Transforms

Predefined camera positions for common viewpoints:
- `"spectator"` - Third-person view behind vehicle
- `"dashboard"` - First-person dashboard view

Sources: [CarlaEnv/wrappers.py:10-49]()

## Integration Patterns

### Actor Management Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant World as "World"
    participant Vehicle as "Vehicle"
    participant Sensor as "CollisionSensor"
    participant CARLA as "CARLA API"
    
    App->>World: Create world wrapper
    World->>CARLA: get_world()
    
    App->>Vehicle: Create vehicle
    Vehicle->>CARLA: spawn_actor()
    Vehicle->>World: Register in actor_list
    
    Vehicle->>Sensor: Create collision sensor
    Sensor->>CARLA: spawn_actor(attach_to=vehicle)
    Sensor->>World: Register in actor_list
    
    loop Simulation Step
        App->>World: tick()
        World->>Vehicle: tick()
        Vehicle->>CARLA: apply_control()
        World->>CARLA: world.tick()
    end
    
    App->>World: destroy()
    World->>Vehicle: destroy()
    World->>Sensor: destroy()
    Vehicle->>CARLA: actor.destroy()
    Sensor->>CARLA: actor.destroy()
```

This wrapper system enables clean resource management and simplified API usage throughout the CARLA integration components.

Sources: [CarlaEnv/wrappers.py:55-244]()

---

# Page: Data Collection System

# Data Collection System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CarlaEnv/collect_data.py](CarlaEnv/collect_data.py)
- [CarlaEnv/hud.py](CarlaEnv/hud.py)

</details>



The Data Collection System enables manual data collection from the CARLA simulator to generate training datasets for VAE models. This system captures RGB and semantic segmentation images through manual driving sessions, which are then used in the first phase of the three-phase training pipeline. For information about the subsequent VAE training process, see [Training Pipeline](#5). For details about the underlying CARLA integration components, see [CARLA API Wrappers](#3.2).

## Overview

The data collection system centers around the `CarlaDataCollector` class, which provides a manual driving interface for collecting camera data from CARLA. The system captures synchronized RGB and semantic segmentation images from a dashboard-mounted camera while allowing manual control of the vehicle through keyboard input.

```mermaid
graph TD
    USER["User Input (WASD/Arrow Keys)"]
    CDC["CarlaDataCollector"]
    CARLA["CARLA Simulator"]
    
    subgraph "Image Capture"
        RGB["RGB Camera"]
        SEG["Semantic Segmentation Camera"]
        SPEC["Spectator Camera"]
    end
    
    subgraph "Storage"
        RGB_DIR["images/rgb/"]
        SEG_DIR["images/segmentation/"]
    end
    
    subgraph "Display"
        PYGAME["Pygame Display"]
        HUD["HUD System"]
    end
    
    USER --> CDC
    CDC --> CARLA
    CARLA --> RGB
    CARLA --> SEG
    CARLA --> SPEC
    
    RGB --> RGB_DIR
    SEG --> SEG_DIR
    
    SPEC --> PYGAME
    RGB --> PYGAME
    SEG --> PYGAME
    HUD --> PYGAME
    
    CDC --> HUD
```

**Data Collection Workflow**
Sources: [CarlaEnv/collect_data.py:15-330]()

## CarlaDataCollector Architecture

The `CarlaDataCollector` class manages the entire data collection pipeline, from CARLA connection to image storage. It inherits from gym-style interfaces while providing manual control capabilities.

```mermaid
graph TB
    subgraph "CarlaDataCollector Class"
        INIT["__init__()"]
        STEP["step()"]
        SAVE["save_observation()"]
        CLOSE["close()"]
    end
    
    subgraph "CARLA Components"
        WORLD["World"]
        VEHICLE["Vehicle"]
        CAMERAS["Dashboard Cameras"]
        SPECTATOR["Spectator Camera"]
    end
    
    subgraph "Visualization"
        HUD_CLASS["HUD"]
        PYGAME_DISPLAY["pygame.display"]
    end
    
    subgraph "Data Storage"
        OBS_BUFFER["observation_buffer"]
        FILE_SYSTEM["File System (PNG)"]
    end
    
    INIT --> WORLD
    INIT --> VEHICLE
    INIT --> CAMERAS
    INIT --> SPECTATOR
    INIT --> HUD_CLASS
    
    STEP --> VEHICLE
    STEP --> WORLD
    CAMERAS --> OBS_BUFFER
    SAVE --> OBS_BUFFER
    SAVE --> FILE_SYSTEM
    SAVE --> PYGAME_DISPLAY
    
    HUD_CLASS --> PYGAME_DISPLAY
```

**CarlaDataCollector Class Structure**
Sources: [CarlaEnv/collect_data.py:15-179]()

### Key Configuration Parameters

The `CarlaDataCollector` constructor accepts several configuration parameters that control the data collection process:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `host` | string | "127.0.0.1" | CARLA server IP address |
| `port` | int | 2000 | CARLA server port |
| `viewer_res` | tuple | (1280, 720) | Spectator camera resolution |
| `obs_res` | tuple | (1280, 720) | Dashboard camera resolution |
| `num_images_to_save` | int | 10000 | Maximum images to collect |
| `output_dir` | string | "images" | Output directory path |
| `synchronous` | bool | True | Synchronous mode setting |
| `fps` | int | 30 | Target frame rate |
| `action_smoothing` | float | 0.9 | Control input smoothing factor |
| `start_carla` | bool | True | Auto-start CARLA server |

Sources: [CarlaEnv/collect_data.py:27-66]()

## Data Collection Workflow

### Initialization Process

The initialization process establishes the CARLA connection and sets up all required components:

1. **CARLA Server Management**: Optionally starts CARLA server using subprocess if `start_carla=True`
2. **World Setup**: Creates `World` wrapper and configures synchronous mode
3. **Vehicle Spawning**: Creates `Vehicle` at predefined spawn location on Town07
4. **Camera Setup**: Attaches RGB and semantic segmentation cameras to vehicle dashboard
5. **Display Initialization**: Sets up pygame display and HUD system

Sources: [CarlaEnv/collect_data.py:68-171]()

The spawn location is specifically set for Town07 at coordinates:
```python
lap_start_wp = self.world.map.get_waypoint(carla.Location(x=-180.0, y=110))
```

### Camera Configuration

The system creates three cameras with specific configurations:

```mermaid
graph LR
    subgraph "Camera Setup"
        DASH_RGB["dashcam_rgb<br/>RGB Camera"]
        DASH_SEG["dashcam_seg<br/>Segmentation Camera"] 
        SPECTATOR["camera<br/>Spectator Camera"]
    end
    
    subgraph "Camera Properties"
        TRANSFORM["dashboard transform"]
        RECV_RGB["_set_observation_image('rgb')"]
        RECV_SEG["_set_observation_image('segmentation')"]
        RECV_SPEC["_set_viewer_image()"]
    end
    
    DASH_RGB --> TRANSFORM
    DASH_SEG --> TRANSFORM
    DASH_RGB --> RECV_RGB
    DASH_SEG --> RECV_SEG
    SPECTATOR --> RECV_SPEC
```

**Camera Configuration Architecture**
Sources: [CarlaEnv/collect_data.py:156-166]()

### Manual Control Loop

The main data collection loop processes user input and captures images:

1. **Input Processing**: Reads WASD/arrow key input for vehicle control
2. **Action Application**: Applies smoothed control signals to vehicle
3. **World Tick**: Advances CARLA simulation by one frame
4. **Image Capture**: Retrieves latest images from camera buffers
5. **Display Update**: Renders current view and HUD information
6. **Recording Control**: Saves images when recording is active

Sources: [CarlaEnv/collect_data.py:212-244](), [CarlaEnv/collect_data.py:310-329]()

### Action Smoothing

Control inputs are smoothed using exponential moving average to reduce jitter:

```python
self.vehicle.control.steer = self.vehicle.control.steer * self.action_smoothing + steer * (1.0-self.action_smoothing)
```

Sources: [CarlaEnv/collect_data.py:220-221]()

## Image Storage and Format

### Directory Structure

The system creates a structured directory layout for captured images:

```
output_dir/
├── rgb/
│   ├── 0.png
│   ├── 1.png
│   └── ...
└── segmentation/
    ├── 0.png
    ├── 1.png
    └── ...
```

Sources: [CarlaEnv/collect_data.py:123-125]()

### Image Saving Process

Images are saved synchronously when recording is active:

1. **Recording Activation**: Press SPACE key to start recording
2. **Image Conversion**: Convert numpy arrays to PIL Images
3. **File Naming**: Sequential numbering starting from 0
4. **Progress Tracking**: Display collection progress in HUD
5. **Automatic Termination**: Stop when `num_images_to_save` reached

Sources: [CarlaEnv/collect_data.py:181-210]()

The system captures both RGB and semantic segmentation images simultaneously, ensuring synchronized datasets for VAE training.

## HUD and Visualization

The system integrates with the HUD system to provide real-time feedback during data collection:

```mermaid
graph TB
    subgraph "HUD Information Display"
        PROGRESS["Collection Progress<br/>(Images: X/Y)"]
        VEHICLE_INFO["Vehicle Status<br/>(Speed, Location)"]
        SIM_INFO["Simulation Info<br/>(FPS, Map)"]
        NOTIFICATIONS["Event Notifications<br/>(Collisions, Lane Changes)"]
    end
    
    subgraph "Visual Overlay"
        MAIN_VIEW["Spectator Camera View"]
        THUMB_RGB["RGB Thumbnail"]
        THUMB_SEG["Segmentation Thumbnail"]
    end
    
    PROGRESS --> MAIN_VIEW
    VEHICLE_INFO --> MAIN_VIEW
    SIM_INFO --> MAIN_VIEW
    NOTIFICATIONS --> MAIN_VIEW
    THUMB_RGB --> MAIN_VIEW
    THUMB_SEG --> MAIN_VIEW
```

**HUD Display Layout**
Sources: [CarlaEnv/collect_data.py:185-210](), [CarlaEnv/hud.py:36-170]()

## Integration with Training Pipeline

The collected data serves as input for the subsequent VAE training phase:

- **Image Format**: 160x80x3 RGB images (default observation resolution)
- **Data Usage**: Raw images are used to train VAE for latent space representation
- **Quality Control**: Manual driving ensures diverse, realistic driving scenarios

The collected images provide the foundational dataset for learning compressed visual representations that enable efficient RL training in the later PPO phase.

Sources: [CarlaEnv/collect_data.py:283](), [CarlaEnv/collect_data.py:108-109]()

---

# Page: Navigation System

# Navigation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CarlaEnv/agents/navigation/agent.py](CarlaEnv/agents/navigation/agent.py)
- [CarlaEnv/agents/navigation/basic_agent.py](CarlaEnv/agents/navigation/basic_agent.py)
- [CarlaEnv/agents/navigation/roaming_agent.py](CarlaEnv/agents/navigation/roaming_agent.py)

</details>



## Purpose and Scope

The Navigation System provides autonomous vehicle navigation capabilities for agents operating in the CARLA simulator. This system implements a multi-layered navigation architecture that handles everything from high-level route planning to low-level vehicle control, including traffic-aware behaviors and safety mechanisms.

The navigation system serves as the bridge between the CARLA environment ([page 3](#3)) and the training pipeline ([page 5](#5)), providing the foundational behaviors that autonomous agents can learn from or extend. For details on agent state management, see [Agent Architecture](#4.1). For specific agent implementations, see [Agent Implementations](#4.2). For route planning details, see [Path Planning](#4.3). For low-level control, see [Local Planning and Control](#4.4).

## Navigation Architecture Overview

The navigation system follows a hierarchical architecture with three main layers: agents, planners, and controllers. The system supports both goal-oriented navigation and random exploration behaviors.

### Navigation System Component Hierarchy

```mermaid
graph TD
    Agent[Agent] --> BasicAgent[BasicAgent]
    Agent --> RoamingAgent[RoamingAgent]
    
    BasicAgent --> GlobalRoutePlanner[GlobalRoutePlanner]
    BasicAgent --> LocalPlanner[LocalPlanner]
    RoamingAgent --> LocalPlanner
    
    GlobalRoutePlanner --> GlobalRoutePlannerDAO[GlobalRoutePlannerDAO]
    LocalPlanner --> VehiclePIDController[VehiclePIDController]
    
    Agent --> AgentState[AgentState]
    Agent --> "_is_light_red()"
    Agent --> "_is_vehicle_hazard()"
    Agent --> "emergency_stop()"
    
    BasicAgent --> "set_destination()"
    BasicAgent --> "_trace_route()"
    
    AgentState --> NAVIGATING[NAVIGATING]
    AgentState --> BLOCKED_BY_VEHICLE[BLOCKED_BY_VEHICLE] 
    AgentState --> BLOCKED_RED_LIGHT[BLOCKED_RED_LIGHT]
```

Sources: [CarlaEnv/agents/navigation/agent.py:19-26](), [CarlaEnv/agents/navigation/basic_agent.py:20-24](), [CarlaEnv/agents/navigation/roaming_agent.py:16-22]()

### Agent State Management System

The navigation system uses a centralized state management approach through the `AgentState` enumeration, which tracks the current navigation status and determines appropriate responses to environmental conditions.

```mermaid
stateDiagram-v2
    [*] --> NAVIGATING
    NAVIGATING --> BLOCKED_BY_VEHICLE : "vehicle_hazard_detected"
    NAVIGATING --> BLOCKED_RED_LIGHT : "red_light_detected"
    BLOCKED_BY_VEHICLE --> NAVIGATING : "hazard_cleared"
    BLOCKED_RED_LIGHT --> NAVIGATING : "light_green_or_passed"
    
    BLOCKED_BY_VEHICLE --> emergency_stop
    BLOCKED_RED_LIGHT --> emergency_stop
    NAVIGATING --> run_step
```

Sources: [CarlaEnv/agents/navigation/agent.py:19-26](), [CarlaEnv/agents/navigation/basic_agent.py:100-124]()

## Safety and Traffic Management

The navigation system implements comprehensive safety mechanisms that detect and respond to traffic lights and vehicle hazards. These safety features are shared across all agent implementations.

### Traffic Light Detection System

| Detection Method | Map Compatibility | Description |
|------------------|-------------------|-------------|
| `_is_light_red_europe_style()` | Town01, Town02 | Lane-based detection for European traffic light placement |
| `_is_light_red_us_style()` | Other towns | Intersection-based detection for US traffic light placement |

The system automatically selects the appropriate detection method based on the current CARLA map:

```mermaid
graph LR
    vehicle_location["ego_vehicle_location"] --> map_check{"map.name == 'Town01' or 'Town02'?"}
    map_check -->|Yes| europe_style["_is_light_red_europe_style()"]
    map_check -->|No| us_style["_is_light_red_us_style()"]
    
    europe_style --> lane_check["same_road_id AND same_lane_id"]
    us_style --> intersection_check["target_waypoint.is_intersection"]
    
    lane_check --> distance_check["is_within_distance_ahead()"]
    intersection_check --> angle_check["compute_magnitude_angle()"]
    
    distance_check --> red_state_check["traffic_light.state == Red"]
    angle_check --> red_state_check
    
    red_state_check --> result["(bool_flag, traffic_light)"]
```

Sources: [CarlaEnv/agents/navigation/agent.py:61-153]()

### Vehicle Hazard Detection

The hazard detection system identifies blocking vehicles using geometric and semantic constraints:

1. **Lane Validation**: Vehicles must be in the same road and lane as the ego vehicle
2. **Distance Check**: Uses `is_within_distance_ahead()` with configurable proximity threshold  
3. **Directional Filtering**: Only considers vehicles ahead of the ego vehicle

Sources: [CarlaEnv/agents/navigation/agent.py:155-193]()

## Navigation Approaches

The system supports two distinct navigation approaches through specialized agent implementations:

### Goal-Oriented Navigation (BasicAgent)

`BasicAgent` provides destination-based navigation using global route planning:

```mermaid
graph LR
    set_destination["set_destination(location)"] --> start_waypoint["map.get_waypoint(vehicle.location)"]
    set_destination --> end_waypoint["map.get_waypoint(destination)"]
    
    start_waypoint --> trace_route["_trace_route()"]
    end_waypoint --> trace_route
    
    trace_route --> grp_setup["GlobalRoutePlanner.setup()"]
    grp_setup --> route_plan["grp.trace_route()"]
    
    route_plan --> local_planner["local_planner.set_global_plan()"]
```

**Key Features:**
- Maintains persistent `GlobalRoutePlanner` instance (`self._grp`)
- Configurable hop resolution for route planning (`self._hop_resolution = 2.0`)
- Integration with `LocalPlanner` for waypoint following
- Customizable target speed and lateral control parameters

Sources: [CarlaEnv/agents/navigation/basic_agent.py:49-82]()

### Random Exploration (RoamingAgent)

`RoamingAgent` provides exploration behavior without predefined destinations:

- Uses `LocalPlanner` without global route constraints
- Makes random choices at intersections
- Maintains same safety behaviors as `BasicAgent`
- Simpler initialization with fewer configuration parameters

Sources: [CarlaEnv/agents/navigation/roaming_agent.py:24-32]()

## Planning System Integration

Both agent types integrate with the planning system through standardized interfaces:

### LocalPlanner Integration

| Parameter | BasicAgent | RoamingAgent |
|-----------|------------|--------------|
| `target_speed` | Configurable (default: 20) | Uses LocalPlanner default |
| `lateral_control_dict` | Custom PID parameters | Uses LocalPlanner default |
| Global plan | Set via `set_global_plan()` | Not used |

### Run Step Execution Flow

```mermaid
graph TD
    run_step["run_step()"] --> get_actors["world.get_actors()"]
    get_actors --> filter_vehicles["filter('*vehicle*')"]
    get_actors --> filter_lights["filter('*traffic_light*')"]
    
    filter_vehicles --> vehicle_hazard["_is_vehicle_hazard()"]
    filter_lights --> light_check["_is_light_red()"]
    
    vehicle_hazard --> hazard_detected{"hazard_detected?"}
    light_check --> hazard_detected
    
    hazard_detected -->|Yes| emergency_stop["emergency_stop()"]
    hazard_detected -->|No| local_planner_step["local_planner.run_step()"]
    
    emergency_stop --> control["VehicleControl"]
    local_planner_step --> control
```

Sources: [CarlaEnv/agents/navigation/basic_agent.py:84-124](), [CarlaEnv/agents/navigation/roaming_agent.py:34-74]()

The navigation system provides a robust foundation for autonomous vehicle behaviors, with clear separation of concerns between safety detection, route planning, and vehicle control. This modular design enables both predefined navigation tasks and reinforcement learning experiments within the CARLA environment.

---

# Page: Agent Architecture

# Agent Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CarlaEnv/agents/navigation/agent.py](CarlaEnv/agents/navigation/agent.py)

</details>



This document covers the foundational agent architecture that provides the base classes and state management system for autonomous navigation in CARLA. The agent architecture defines the core interface between high-level navigation logic and low-level vehicle control systems.

For specific agent implementations like `BasicAgent` and `RoamingAgent`, see [Agent Implementations](#4.2). For path planning algorithms, see [Path Planning](#4.3). For local planning and vehicle control details, see [Local Planning and Control](#4.4).

## Agent State Management

The agent architecture uses a finite state machine to track the current navigation state through the `AgentState` enumeration. This state system enables agents to respond appropriately to different driving scenarios and obstacles.

### AgentState Enumeration

```mermaid
stateDiagram-v2
    [*] --> NAVIGATING
    NAVIGATING --> BLOCKED_BY_VEHICLE: "Vehicle detected ahead"
    NAVIGATING --> BLOCKED_RED_LIGHT: "Red traffic light detected"
    BLOCKED_BY_VEHICLE --> NAVIGATING: "Vehicle clears"
    BLOCKED_RED_LIGHT --> NAVIGATING: "Light turns green"
    BLOCKED_BY_VEHICLE --> BLOCKED_RED_LIGHT: "Red light while blocked"
    BLOCKED_RED_LIGHT --> BLOCKED_BY_VEHICLE: "Vehicle blocks while at red light"
```

| State | Description | Behavior |
|-------|-------------|----------|
| `NAVIGATING` | Normal driving state | Agent follows planned route |
| `BLOCKED_BY_VEHICLE` | Vehicle obstacle detected | Agent reduces speed or stops |
| `BLOCKED_RED_LIGHT` | Red traffic light ahead | Agent stops at intersection |

Sources: [CarlaEnv/agents/navigation/agent.py:19-26]()

## Base Agent Class Structure

The `Agent` class provides the foundational interface that all navigation agents must implement. It establishes the core contract for vehicle control and hazard detection.

### Agent Class Architecture

```mermaid
classDiagram
    class Agent {
        -_vehicle: carla.Vehicle
        -_proximity_threshold: float
        -_local_planner: LocalPlanner
        -_world: carla.World
        -_map: carla.Map
        -_last_traffic_light: carla.TrafficLight
        +__init__(vehicle)
        +run_step(debug): carla.VehicleControl
        +emergency_stop(): carla.VehicleControl
        +_is_light_red(lights_list): tuple
        +_is_vehicle_hazard(vehicle_list): tuple
    }
    
    class AgentState {
        <<enumeration>>
        NAVIGATING
        BLOCKED_BY_VEHICLE
        BLOCKED_RED_LIGHT
    }
    
    Agent --> AgentState: "uses for state tracking"
    Agent --> "carla.Vehicle": "_vehicle"
    Agent --> "carla.World": "_world"
    Agent --> "carla.Map": "_map"
```

### Core Agent Properties

| Property | Type | Purpose |
|----------|------|---------|
| `_vehicle` | `carla.Vehicle` | The controlled vehicle actor |
| `_proximity_threshold` | `float` | Distance threshold for obstacle detection (10.0m) |
| `_local_planner` | `LocalPlanner` | Waypoint following component |
| `_world` | `carla.World` | CARLA simulation world reference |
| `_map` | `carla.Map` | CARLA map for waypoint queries |
| `_last_traffic_light` | `carla.TrafficLight` | Last detected traffic light for US-style logic |

Sources: [CarlaEnv/agents/navigation/agent.py:28-44]()

## Core Navigation Interface

The agent's primary interface is the `run_step` method, which must be implemented by subclasses to provide navigation behavior. The base implementation provides a null control pattern for debugging.

### Navigation Control Flow

```mermaid
flowchart TD
    START["run_step(debug)"] --> CHECK_DEBUG{"debug=True?"}
    CHECK_DEBUG -->|Yes| NULL_CONTROL["Return null VehicleControl<br/>steer=0, throttle=0, brake=0"]
    CHECK_DEBUG -->|No| SUBCLASS["Subclass implementation<br/>(BasicAgent, RoamingAgent)"]
    SUBCLASS --> CONTROL["Return VehicleControl"]
    NULL_CONTROL --> END["carla.VehicleControl"]
    CONTROL --> END
```

The base `run_step` implementation serves as a safety fallback that returns a neutral control state when debugging mode is enabled.

Sources: [CarlaEnv/agents/navigation/agent.py:45-59]()

## Hazard Detection System

The agent architecture provides two primary hazard detection systems: traffic light compliance and vehicle obstacle detection. These systems use geometric analysis and CARLA's map topology to identify navigation hazards.

### Traffic Light Detection Architecture

```mermaid
flowchart TD
    LIGHTS["lights_list: List[TrafficLight]"] --> MAP_CHECK{"Map name check"}
    MAP_CHECK -->|"Town01/Town02"| EUROPE["_is_light_red_europe_style()"]
    MAP_CHECK -->|"Other towns"| US["_is_light_red_us_style()"]
    
    EUROPE --> EURO_LOGIC["Road/lane matching<br/>Distance check<br/>Red state check"]
    US --> US_LOGIC["Intersection detection<br/>Angle/magnitude calculation<br/>State persistence"]
    
    EURO_LOGIC --> RESULT["(bool_flag, traffic_light)"]
    US_LOGIC --> RESULT
```

### Vehicle Hazard Detection

The `_is_vehicle_hazard` method implements collision avoidance by detecting vehicles in the same lane within the proximity threshold.

| Detection Step | Implementation |
|----------------|----------------|
| Lane Matching | Compare `road_id` and `lane_id` of ego and target vehicles |
| Distance Check | Use `is_within_distance_ahead` with proximity threshold |
| ID Filtering | Exclude ego vehicle from obstacle list |
| Geometric Test | Check if target vehicle is within forward detection cone |

Sources: [CarlaEnv/agents/navigation/agent.py:61-154](), [CarlaEnv/agents/navigation/agent.py:155-194]()

## Emergency Control System

The agent provides an emergency stop mechanism that immediately halts vehicle motion while maintaining steering control.

### Emergency Stop Control

```mermaid
flowchart LR
    EMERGENCY["emergency_stop()"] --> CONTROL["VehicleControl"]
    CONTROL --> STEER["steer = 0.0"]
    CONTROL --> THROTTLE["throttle = 0.0"]
    CONTROL --> BRAKE["brake = 1.0"]
    CONTROL --> HANDBRAKE["hand_brake = False"]
```

The emergency stop applies maximum braking while zeroing steering input and throttle, ensuring rapid deceleration without loss of directional control.

Sources: [CarlaEnv/agents/navigation/agent.py:195-207]()

## Integration with Navigation System

The `Agent` class serves as the foundation for the broader navigation system, providing standardized interfaces for:

- **Vehicle Control**: Consistent `VehicleControl` output format
- **World Interaction**: Direct access to CARLA world and map APIs  
- **Local Planning**: Integration point for waypoint-following logic
- **Safety Systems**: Standardized hazard detection and emergency procedures

The agent architecture enables polymorphic navigation behavior through subclass implementations while maintaining consistent safety and control interfaces.

Sources: [CarlaEnv/agents/navigation/agent.py:1-207]()

---

# Page: Agent Implementations

# Agent Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CarlaEnv/agents/navigation/basic_agent.py](CarlaEnv/agents/navigation/basic_agent.py)
- [CarlaEnv/agents/navigation/roaming_agent.py](CarlaEnv/agents/navigation/roaming_agent.py)

</details>



This page documents the concrete agent implementations that provide autonomous navigation behavior in the CARLA environment. These implementations inherit from the base `Agent` class and provide different navigation strategies for autonomous vehicles.

For information about the base agent architecture and state management system, see [Agent Architecture](#4.1). For details about the planning components these agents use, see [Path Planning](#4.3) and [Local Planning and Control](#4.4).

## Overview

The navigation system provides two main agent implementations, each designed for different autonomous driving scenarios:

| Agent Type | Navigation Strategy | Use Case |
|------------|-------------------|----------|
| `BasicAgent` | Destination-driven with global route planning | Point-to-point navigation, structured routes |
| `RoamingAgent` | Random waypoint following | Exploration, data collection, unstructured driving |

Both agents share common safety behaviors including traffic light detection, vehicle hazard avoidance, and emergency stopping capabilities.

## Agent Class Hierarchy

```mermaid
classDiagram
    class Agent {
        +_vehicle: carla.Vehicle
        +_world: carla.World
        +_map: carla.Map
        +_state: AgentState
        +run_step() carla.VehicleControl
        +emergency_stop() carla.VehicleControl
        +_is_vehicle_hazard() bool
        +_is_light_red() bool
    }
    
    class BasicAgent {
        +_local_planner: LocalPlanner
        +_grp: GlobalRoutePlanner
        +_target_speed: float
        +_proximity_threshold: float
        +set_destination(location)
        +_trace_route(start, end)
        +run_step() carla.VehicleControl
    }
    
    class RoamingAgent {
        +_local_planner: LocalPlanner
        +_proximity_threshold: float
        +run_step() carla.VehicleControl
    }
    
    class LocalPlanner {
        +set_global_plan(route)
        +run_step() carla.VehicleControl
    }
    
    class GlobalRoutePlanner {
        +trace_route(start, end)
        +setup()
    }
    
    Agent <|-- BasicAgent
    Agent <|-- RoamingAgent
    BasicAgent --> LocalPlanner
    RoamingAgent --> LocalPlanner
    BasicAgent --> GlobalRoutePlanner
```

Sources: [CarlaEnv/agents/navigation/basic_agent.py:20-48](), [CarlaEnv/agents/navigation/roaming_agent.py:16-33]()

## BasicAgent Implementation

The `BasicAgent` class provides destination-driven navigation with sophisticated route planning capabilities. It combines global route planning with local path following to navigate between specified points while respecting traffic rules.

### Key Features

- **Global Route Planning**: Uses `GlobalRoutePlanner` to compute optimal routes between waypoints
- **Configurable Speed Control**: Accepts target speed parameter with PID controller tuning
- **Destination Setting**: Provides `set_destination()` method for point-to-point navigation
- **Route Optimization**: Implements path separation and hop resolution parameters for route quality

### Initialization Parameters

The `BasicAgent` constructor accepts the following configuration:

```python
BasicAgent(vehicle, target_speed=20)
```

Key parameters configured during initialization [CarlaEnv/agents/navigation/basic_agent.py:26-47]():

| Parameter | Default Value | Purpose |
|-----------|--------------|---------|
| `_proximity_threshold` | 10.0 meters | Vehicle detection distance |
| `_hop_resolution` | 2.0 | Global route planning resolution |
| `_path_seperation_hop` | 2 | Path separation waypoint interval |
| `_path_seperation_threshold` | 0.5 | Minimum path separation distance |
| `target_speed` | 20 | Target driving speed |

### Route Planning Workflow

```mermaid
flowchart TD
    A["set_destination(location)"] --> B["get_waypoint(vehicle_location)"]
    B --> C["get_waypoint(destination)"]
    C --> D["_trace_route(start, end)"]
    D --> E{"GlobalRoutePlanner exists?"}
    E -->|No| F["Create GlobalRoutePlannerDAO"]
    F --> G["Create GlobalRoutePlanner"]
    G --> H["grp.setup()"]
    H --> I["grp.trace_route()"]
    E -->|Yes| I
    I --> J["set_global_plan(route)"]
    J --> K["LocalPlanner ready"]
```

Sources: [CarlaEnv/agents/navigation/basic_agent.py:49-82]()

### Navigation Execution

The `BasicAgent.run_step()` method implements a safety-first navigation approach [CarlaEnv/agents/navigation/basic_agent.py:84-124]():

1. **Hazard Detection**: Scans for vehicle obstacles and traffic lights
2. **State Management**: Updates `AgentState` based on detected hazards
3. **Control Decision**: Either applies emergency stop or continues with local planner

## RoamingAgent Implementation

The `RoamingAgent` class provides a simpler navigation strategy focused on random exploration without predetermined destinations. It follows available waypoints and makes random choices at intersections.

### Key Features

- **Random Navigation**: Makes random decisions at intersections for exploration
- **Simplified Initialization**: Requires only the vehicle parameter
- **Local Planning Only**: Uses `LocalPlanner` without global route planning
- **Same Safety Features**: Implements identical hazard detection as `BasicAgent`

### Initialization

The `RoamingAgent` has a minimal constructor [CarlaEnv/agents/navigation/roaming_agent.py:24-32]():

```python
RoamingAgent(vehicle)
```

Configuration is limited to:
- `_proximity_threshold`: 10.0 meters (same as `BasicAgent`)
- `_local_planner`: Initialized with default parameters

### Navigation Behavior

The `RoamingAgent` navigation approach prioritizes exploration over destination-reaching [CarlaEnv/agents/navigation/roaming_agent.py:34-74]():

1. **Continuous Exploration**: No predetermined destination or route
2. **Random Decision Making**: LocalPlanner handles intersection choices randomly
3. **Identical Safety Logic**: Same hazard detection and emergency stopping as `BasicAgent`

## Common Safety Behavior

Both agent implementations share identical safety and hazard detection logic, inherited from the base `Agent` class. The `run_step()` methods follow the same pattern:

### Hazard Detection Flow

```mermaid
flowchart TD
    A["run_step() called"] --> B["Get world actors"]
    B --> C["Filter vehicle_list"]
    B --> D["Filter lights_list"]
    C --> E["_is_vehicle_hazard()"]
    D --> F["_is_light_red()"]
    E --> G{"Vehicle hazard?"}
    F --> H{"Red light?"}
    G -->|Yes| I["Set BLOCKED_BY_VEHICLE state"]
    H -->|Yes| J["Set BLOCKED_RED_LIGHT state"]
    I --> K["hazard_detected = True"]
    J --> K
    G -->|No| L{"Any hazard?"}
    H -->|No| L
    K --> M["emergency_stop()"]
    L -->|Yes| M
    L -->|No| N["Set NAVIGATING state"]
    N --> O["_local_planner.run_step()"]
    M --> P["Return VehicleControl"]
    O --> P
```

Sources: [CarlaEnv/agents/navigation/basic_agent.py:84-124](), [CarlaEnv/agents/navigation/roaming_agent.py:34-74]()

### State Transitions

Both agents use the same `AgentState` enumeration for state management:

| State | Trigger | Action |
|-------|---------|--------|
| `NAVIGATING` | No hazards detected | Continue with local planner |
| `BLOCKED_BY_VEHICLE` | Vehicle obstacle detected | Apply emergency stop |
| `BLOCKED_RED_LIGHT` | Red traffic light detected | Apply emergency stop |

## Implementation Comparison

| Feature | BasicAgent | RoamingAgent |
|---------|------------|--------------|
| **Route Planning** | Global + Local | Local only |
| **Destination Support** | Yes (`set_destination()`) | No |
| **Speed Control** | Configurable target speed | Default speed |
| **Use Case** | Structured navigation | Random exploration |
| **Initialization Complexity** | Moderate (speed tuning) | Minimal |
| **Planning Components** | `GlobalRoutePlanner`, `LocalPlanner` | `LocalPlanner` only |
| **Memory Usage** | Higher (route storage) | Lower |

Both implementations provide the same safety guarantees and can be used interchangeably in scenarios where destination-driven navigation is not required.

Sources: [CarlaEnv/agents/navigation/basic_agent.py:20-125](), [CarlaEnv/agents/navigation/roaming_agent.py:16-75]()

---

# Page: Path Planning

# Path Planning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CarlaEnv/agents/navigation/global_route_planner.py](CarlaEnv/agents/navigation/global_route_planner.py)
- [CarlaEnv/agents/navigation/global_route_planner_dao.py](CarlaEnv/agents/navigation/global_route_planner_dao.py)
- [CarlaEnv/planner.py](CarlaEnv/planner.py)

</details>



## Purpose and Scope

This document covers the global path planning system responsible for computing high-level routes from origin to destination waypoints in the CARLA simulator environment. The path planning system creates a graph representation of the road network and uses A* search to find optimal routes considering lane changes, intersections, and turn decisions.

For information about agent architecture and state management, see [Agent Architecture](#4.1). For details about waypoint following and low-level vehicle control, see [Local Planning and Control](#4.4).

## System Overview

The path planning system consists of three main components working together to compute routes through the CARLA road network:

```mermaid
graph TB
    subgraph "CARLA Server"
        MAP["carla.Map"]
        TOPOLOGY["Road Topology"]
        WAYPOINTS["Waypoint Network"]
    end
    
    subgraph "Data Access Layer"
        DAO["GlobalRoutePlannerDAO"]
        SAMPLING["sampling_resolution"]
    end
    
    subgraph "Path Planning Core"
        GRP["GlobalRoutePlanner"]
        GRAPH["NetworkX Graph"]
        ASTAR["A* Algorithm"]
    end
    
    subgraph "Route Interface"
        PLANNER["planner.py"]
        COMPUTE["compute_route_waypoints()"]
        ROUTE["Route Waypoints"]
    end
    
    MAP --> DAO
    TOPOLOGY --> DAO
    WAYPOINTS --> DAO
    
    DAO --> GRP
    SAMPLING --> DAO
    
    GRP --> GRAPH
    GRAPH --> ASTAR
    
    PLANNER --> GRP
    COMPUTE --> GRP
    GRP --> ROUTE
    
    style DAO fill:#e3f2fd
    style GRP fill:#f3e5f5
    style PLANNER fill:#e8f5e8
```

**System Architecture Overview**

Sources: [CarlaEnv/agents/navigation/global_route_planner.py:1-405](), [CarlaEnv/agents/navigation/global_route_planner_dao.py:1-73](), [CarlaEnv/planner.py:1-127]()

## Core Components

### GlobalRoutePlannerDAO

The `GlobalRoutePlannerDAO` class serves as the data access layer for fetching topology information from the CARLA server. It processes the raw road network data into a structured format suitable for graph construction.

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `get_topology()` | Retrieves road segments as waypoint pairs | `list[dict]` |
| `get_waypoint(location)` | Gets waypoint at specific location | `carla.Waypoint` |
| `get_resolution()` | Returns sampling resolution | `float` |

The topology data structure returned by `get_topology()` contains:
- `entry`: Entry waypoint of road segment
- `entryxyz`: (x,y,z) coordinates of entry point  
- `exit`: Exit waypoint of road segment
- `exitxyz`: (x,y,z) coordinates of exit point
- `path`: List of intermediate waypoints

Sources: [CarlaEnv/agents/navigation/global_route_planner_dao.py:17-73]()

### GlobalRoutePlanner

The `GlobalRoutePlanner` class implements the core path planning logic using a graph-based approach with NetworkX and A* search algorithm.

```mermaid
graph TD
    subgraph "GlobalRoutePlanner Methods"
        SETUP["setup()"]
        BUILD["_build_graph()"]
        LOOSE["_find_loose_ends()"]
        LANE["_lane_change_link()"]
        SEARCH["_path_search()"]
        TRACE["trace_route()"]
    end
    
    subgraph "Graph Structure"
        NODES["Graph Nodes<br/>(x,y,z) vertices"]
        EDGES["Graph Edges<br/>Road segments"]
        PROPS["Edge Properties<br/>vectors, intersection flags"]
    end
    
    subgraph "Route Computation"
        LOCALIZE["_localize()"]
        HEURISTIC["_distance_heuristic()"]
        TURN["_turn_decision()"]
        ABSTRACT["abstract_route_plan()"]
    end
    
    SETUP --> BUILD
    BUILD --> LOOSE
    LOOSE --> LANE
    
    BUILD --> NODES
    BUILD --> EDGES
    BUILD --> PROPS
    
    SEARCH --> LOCALIZE
    SEARCH --> HEURISTIC
    TRACE --> TURN
    TRACE --> ABSTRACT
    
    style SETUP fill:#e8f5e8
    style SEARCH fill:#e3f2fd
    style TRACE fill:#fff3e0
```

**GlobalRoutePlanner Component Structure**

Sources: [CarlaEnv/agents/navigation/global_route_planner.py:18-405]()

### High-Level Route Interface

The `compute_route_waypoints()` function in `planner.py` provides a simplified interface for route computation, supporting both automatic pathfinding and manual route specification.

```mermaid
graph LR
    subgraph "Input Parameters"
        START["start_waypoint<br/>carla.Waypoint"]
        END["end_waypoint<br/>carla.Waypoint"]
        RES["resolution<br/>float"]
        PLAN["plan<br/>list[RoadOption] | None"]
    end
    
    subgraph "Route Computation Logic"
        AUTO["Automatic Pathfinding<br/>GlobalRoutePlanner"]
        MANUAL["Manual Route Following<br/>Plan Execution"]
        EXTEND["Action Extension<br/>5 waypoints ahead"]
    end
    
    subgraph "Output"
        WAYPOINTS["Route Waypoints<br/>list[(waypoint, RoadOption)]"]
    end
    
    START --> AUTO
    END --> AUTO
    RES --> AUTO
    PLAN --> MANUAL
    
    AUTO --> EXTEND
    MANUAL --> EXTEND
    EXTEND --> WAYPOINTS
    
    style AUTO fill:#e3f2fd
    style MANUAL fill:#f3e5f5
    style WAYPOINTS fill:#e8f5e8
```

**Route Computation Interface Flow**

Sources: [CarlaEnv/planner.py:12-127]()

## Graph Construction Process

The path planning system converts the CARLA road topology into a NetworkX directed graph through a multi-stage process:

### Stage 1: Basic Graph Building

The `_build_graph()` method processes topology segments and creates the initial graph structure:

```mermaid
graph TD
    subgraph "Topology Processing"
        SEGMENTS["Road Segments<br/>from DAO.get_topology()"]
        ENTRY["entry_xyz, exit_xyz"]
        WAYPOINTS["entry_wp, exit_wp"]
        PATH["waypoint path"]
    end
    
    subgraph "Graph Construction"
        NODES["Add Nodes<br/>unique (x,y,z) vertices"]
        EDGES["Add Edges<br/>with properties"]
        MAPPING["ID Mapping<br/>vertex -> node_id"]
    end
    
    subgraph "Edge Properties"
        LENGTH["length: path length + 1"]
        VECTORS["entry_vector, exit_vector<br/>net_vector"]
        FLAGS["intersection: boolean"]
        TYPE["type: RoadOption.LANEFOLLOW"]
    end
    
    SEGMENTS --> ENTRY
    SEGMENTS --> WAYPOINTS
    SEGMENTS --> PATH
    
    ENTRY --> NODES
    WAYPOINTS --> EDGES
    PATH --> LENGTH
    
    NODES --> MAPPING
    EDGES --> VECTORS
    EDGES --> FLAGS
    EDGES --> TYPE
    
    style SEGMENTS fill:#e3f2fd
    style NODES fill:#e8f5e8
    style EDGES fill:#f3e5f5
```

**Graph Construction Pipeline**

Sources: [CarlaEnv/agents/navigation/global_route_planner.py:47-103]()

### Stage 2: Loose End Handling

The `_find_loose_ends()` method identifies and extends road segments that don't connect properly in the initial topology.

Sources: [CarlaEnv/agents/navigation/global_route_planner.py:105-148]()

### Stage 3: Lane Change Links

The `_lane_change_link()` method adds zero-cost edges representing lane change opportunities between adjacent lanes.

Sources: [CarlaEnv/agents/navigation/global_route_planner.py:169-211]()

## Route Search and Decision Making

### A* Pathfinding

The core route finding uses NetworkX's A* implementation with a Euclidean distance heuristic:

```mermaid
graph LR
    subgraph "Search Process"
        ORIGIN["origin<br/>carla.Location"]
        DEST["destination<br/>carla.Location"]
        LOCALIZE["_localize()<br/>find graph edges"]
        ASTAR["nx.astar_path()<br/>shortest path"]
    end
    
    subgraph "Heuristic Function"
        NODES["Graph Nodes"]
        EUCLIDEAN["_distance_heuristic()<br/>||node1 - node2||"]
        WEIGHT["Edge Weight: 'length'"]
    end
    
    subgraph "Result"
        PATH["Node Sequence<br/>list[int]"]
        ROUTE["Waypoint Route<br/>list[(waypoint, RoadOption)]"]
    end
    
    ORIGIN --> LOCALIZE
    DEST --> LOCALIZE
    LOCALIZE --> ASTAR
    
    NODES --> EUCLIDEAN
    EUCLIDEAN --> ASTAR
    WEIGHT --> ASTAR
    
    ASTAR --> PATH
    PATH --> ROUTE
    
    style ASTAR fill:#e3f2fd
    style EUCLIDEAN fill:#f3e5f5
    style ROUTE fill:#e8f5e8
```

**A* Search Process Flow**

Sources: [CarlaEnv/agents/navigation/global_route_planner.py:221-237](), [CarlaEnv/agents/navigation/global_route_planner.py:212-219]()

### Turn Decision Logic

The `_turn_decision()` method determines appropriate `RoadOption` values for each route segment by analyzing:

- Vector cross products to determine turn direction
- Intersection topology to handle complex junctions  
- Available alternative paths at decision points
- Angle deviation thresholds for straight/turn classification

Key decision types include:
- `RoadOption.STRAIGHT`: Small deviation angle (< 5 degrees)
- `RoadOption.LEFT`: Negative cross product relative to alternatives
- `RoadOption.RIGHT`: Positive cross product relative to alternatives
- `RoadOption.LANEFOLLOW`: Standard road following
- `RoadOption.CHANGELANELEFT/RIGHT`: Lane change maneuvers

Sources: [CarlaEnv/agents/navigation/global_route_planner.py:263-322]()

## Integration Points

The path planning system integrates with other navigation components through well-defined interfaces:

| Integration Point | Component | Data Exchange |
|------------------|-----------|---------------|
| Map Data | CARLA Server | Topology segments, waypoints |
| Route Execution | Local Planner | Waypoint sequences with actions |
| Agent Control | BasicAgent/RoamingAgent | High-level route plans |
| Environment | CarlaEnv | Origin/destination locations |

The `trace_route()` method provides the primary interface for converting abstract route plans into detailed waypoint sequences that can be consumed by local planners and vehicle controllers.

Sources: [CarlaEnv/agents/navigation/global_route_planner.py:356-405](), [CarlaEnv/planner.py:12-31]()

---

# Page: Local Planning and Control

# Local Planning and Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CarlaEnv/agents/navigation/controller.py](CarlaEnv/agents/navigation/controller.py)
- [CarlaEnv/agents/navigation/local_planner.py](CarlaEnv/agents/navigation/local_planner.py)

</details>



This document explains the local planning and control subsystem that handles waypoint following and low-level vehicle control in the CARLA autonomous driving system. The local planner translates high-level route plans into specific vehicle control commands using PID controllers.

For information about global route planning, see [Path Planning](#4.3). For details about how agents use these planning components, see [Agent Implementations](#4.2).

## System Overview

The local planning and control system consists of two main components that work together to execute vehicle motion:

- **LocalPlanner**: Manages waypoint trajectories and coordinates the execution of planned paths
- **VehiclePIDController**: Provides low-level vehicle control using separate PID controllers for steering and throttle

```mermaid
graph TD
    subgraph "Local Planning Layer"
        LP["LocalPlanner"]
        WQ["_waypoints_queue<br/>deque(maxlen=20000)"]
        WB["_waypoint_buffer<br/>deque(maxlen=5)"]
        RO["RoadOption<br/>Enum"]
    end
    
    subgraph "Control Layer"
        VPC["VehiclePIDController"]
        LAT["PIDLateralController<br/>Steering Control"]
        LON["PIDLongitudinalController<br/>Speed Control"]
    end
    
    subgraph "CARLA Interface"
        VC["carla.VehicleControl"]
        VEHICLE["carla.Vehicle"]
        WP["carla.Waypoint"]
    end
    
    LP --> WQ
    LP --> WB
    LP --> RO
    LP --> VPC
    
    VPC --> LAT
    VPC --> LON
    
    LAT --> VC
    LON --> VC
    VC --> VEHICLE
    
    WP --> LP
    VEHICLE --> VPC
    
    style LP fill:#e1f5fe
    style VPC fill:#f3e5f5
    style VC fill:#fff3e0
```

**Local Planning and Control Architecture**

Sources: [CarlaEnv/agents/navigation/local_planner.py:33-293](), [CarlaEnv/agents/navigation/controller.py:20-190]()

## LocalPlanner Class

The `LocalPlanner` class implements trajectory following behavior by managing waypoint queues and coordinating with the PID controller. It operates in two modes: following a global plan or generating waypoints dynamically.

### Core Components

| Component | Type | Purpose |
|-----------|------|---------|
| `_waypoints_queue` | `deque(maxlen=20000)` | Main waypoint storage with road options |
| `_waypoint_buffer` | `deque(maxlen=5)` | Short-term waypoint buffer for control |
| `_vehicle_controller` | `VehiclePIDController` | Low-level vehicle control interface |
| `_target_speed` | `float` | Desired cruise speed in Km/h |
| `_sampling_radius` | `float` | Distance for next waypoint search |

### Waypoint Management

The planner uses a two-stage waypoint management system:

```mermaid
flowchart LR
    subgraph "Waypoint Generation"
        CW["_current_waypoint"]
        NW["next_waypoints<br/>from sampling_radius"]
        RO["RoadOption<br/>selection"]
    end
    
    subgraph "Queue Management"
        WQ["_waypoints_queue<br/>(waypoint, RoadOption)"]
        WB["_waypoint_buffer<br/>Active waypoints"]
    end
    
    subgraph "Control Execution"
        TW["target_waypoint"]
        PID["VehiclePIDController"]
        CTRL["carla.VehicleControl"]
    end
    
    CW --> NW
    NW --> RO
    RO --> WQ
    WQ --> WB
    WB --> TW
    TW --> PID
    PID --> CTRL
    
    style WQ fill:#e1f5fe
    style WB fill:#f3e5f5
    style CTRL fill:#fff3e0
```

**Waypoint Flow Through LocalPlanner**

The system maintains a large queue of future waypoints and a small buffer of immediate waypoints for execution. The `_compute_next_waypoints()` method generates new waypoints when the queue runs low.

Sources: [CarlaEnv/agents/navigation/local_planner.py:153-181](), [CarlaEnv/agents/navigation/local_planner.py:213-243]()

### RoadOption Enumeration

The `RoadOption` enum defines the types of road connections available:

```python
class RoadOption(Enum):
    VOID = -1
    LEFT = 1
    RIGHT = 2
    STRAIGHT = 3
    LANEFOLLOW = 4
    CHANGELANELEFT = 5
    CHANGELANERIGHT = 6
```

Road options are determined by analyzing the angular difference between waypoints using the `_compute_connection()` function.

Sources: [CarlaEnv/agents/navigation/local_planner.py:20-31](), [CarlaEnv/agents/navigation/local_planner.py:268-293]()

## VehiclePIDController Class

The `VehiclePIDController` combines lateral and longitudinal PID controllers to provide complete vehicle control. It takes target speed and waypoint inputs and produces `carla.VehicleControl` outputs.

### Controller Architecture

```mermaid
graph TD
    subgraph "Input Parameters"
        TS["target_speed<br/>float (Km/h)"]
        WP["waypoint<br/>carla.Waypoint"]
    end
    
    subgraph "VehiclePIDController"
        VPC["run_step()"]
        LAT_CTRL["_lat_controller<br/>PIDLateralController"]
        LON_CTRL["_lon_controller<br/>PIDLongitudinalController"]
    end
    
    subgraph "Control Outputs"
        STEER["steering<br/>[-1.0, 1.0]"]
        THROTTLE["throttle<br/>[0.0, 1.0]"]
        CTRL["carla.VehicleControl"]
    end
    
    TS --> VPC
    WP --> VPC
    VPC --> LAT_CTRL
    VPC --> LON_CTRL
    LAT_CTRL --> STEER
    LON_CTRL --> THROTTLE
    STEER --> CTRL
    THROTTLE --> CTRL
    
    style VPC fill:#e1f5fe
    style LAT_CTRL fill:#f3e5f5
    style LON_CTRL fill:#f3e5f5
```

**PID Controller Structure**

Sources: [CarlaEnv/agents/navigation/controller.py:49-68]()

### PID Control Mathematics

Both lateral and longitudinal controllers implement standard PID control with the formula:

**Output = K_P × error + K_D × derivative + K_I × integral**

#### Default PID Parameters

| Controller | K_P | K_D | K_I | dt |
|------------|-----|-----|-----|-----|
| Lateral (Steering) | 1.95 | 0.01 | 1.4 | 0.03 |
| Longitudinal (Speed) | 1.0 | 0 | 1 | 0.03 |

### Longitudinal Control

The `PIDLongitudinalController` manages vehicle speed by controlling throttle output:

- **Error calculation**: `target_speed - current_speed`
- **Speed measurement**: Uses `get_speed()` utility function
- **Output range**: `[0.0, 1.0]` for throttle control
- **Error buffer**: `deque(maxlen=30)` for derivative and integral terms

Sources: [CarlaEnv/agents/navigation/controller.py:71-124]()

### Lateral Control

The `PIDLateralController` manages vehicle steering by calculating angular error to the target waypoint:

- **Error calculation**: Angular difference between vehicle heading and waypoint direction
- **Geometric computation**: Uses vector dot product and cross product for angle calculation
- **Output range**: `[-1.0, 1.0]` for steering control
- **Error buffer**: `deque(maxlen=10)` for derivative and integral terms

The lateral controller computes the angle between the vehicle's forward vector and the vector pointing toward the target waypoint:

```mermaid
graph LR
    subgraph "Angle Calculation"
        VT["vehicle_transform"]
        VV["v_vec<br/>Vehicle forward vector"]
        WV["w_vec<br/>Waypoint vector"]
        DOT["np.dot()<br/>Angle calculation"]
        CROSS["np.cross()<br/>Direction determination"]
    end
    
    subgraph "PID Processing"
        ERR["_dot<br/>Angular error"]
        BUF["_e_buffer<br/>Error history"]
        PID["PID calculation"]
        STEER["steering output"]
    end
    
    VT --> VV
    VT --> WV
    VV --> DOT
    WV --> DOT
    VV --> CROSS
    WV --> CROSS
    DOT --> ERR
    CROSS --> ERR
    ERR --> BUF
    BUF --> PID
    PID --> STEER
```

**Lateral Control Angle Computation**

Sources: [CarlaEnv/agents/navigation/controller.py:126-190]()

## Integration with Navigation System

The local planning and control system serves as the execution layer for higher-level navigation decisions. It receives either:

1. **Global plans** from `GlobalRoutePlanner` via `set_global_plan()`
2. **Dynamic waypoints** generated locally using `_compute_next_waypoints()`

The system integrates with the overall navigation architecture by:

- Consuming waypoint trajectories from global planning
- Providing real-time vehicle control to CARLA
- Managing waypoint buffering for smooth execution
- Handling intersection decisions through `RoadOption` classification

Sources: [CarlaEnv/agents/navigation/local_planner.py:182-188](), [CarlaEnv/agents/navigation/local_planner.py:189-243]()

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/ppo_training_pipeline.jpg](doc/ppo_training_pipeline.jpg)

</details>



This document describes the three-phase training pipeline used to train autonomous driving agents in the Carla-ppo system. The pipeline consists of manual data collection, Variational Autoencoder (VAE) training for state representation learning, and Proximal Policy Optimization (PPO) training for policy learning.

For information about the structure and management of saved model checkpoints, see [Model Checkpoints](#5.1). For details about tools for analyzing trained agents, see [Agent Inspection Tools](#5.2).

## Overview

The training pipeline follows a sequential three-phase approach designed to accelerate deep reinforcement learning training through learned state representations:

1. **Data Collection Phase**: Manual driving in CARLA to collect RGB images
2. **VAE Training Phase**: Training a variational autoencoder to learn compact state representations  
3. **PPO Training Phase**: Training a policy using VAE-encoded states combined with vehicle measurements

```mermaid
graph TD
    subgraph "Phase 1: Data Collection"
        ManualDriving["Manual Driving in CARLA"]
        CollectScript["collect_data.py"]
        RawImages["Raw Images (160x80x3)"]
    end
    
    subgraph "Phase 2: VAE Training"
        VAETraining["train_vae.py"]
        VAEModel["Trained VAE Model"]
        SegMaps["Semantic Segmentation Maps"]
    end
    
    subgraph "Phase 3: PPO Training"
        PPOTraining["train.py"]
        EncodedStates["VAE Encoded States"]
        VehicleMeasurements["Vehicle Measurements"]
        PPOAgent["Trained PPO Agent"]
    end
    
    ManualDriving --> CollectScript
    CollectScript --> RawImages
    RawImages --> VAETraining
    VAETraining --> VAEModel
    SegMaps --> VAETraining
    
    VAEModel --> EncodedStates
    VehicleMeasurements --> EncodedStates
    EncodedStates --> PPOTraining
    PPOTraining --> PPOAgent
```

**Training Pipeline Overview**

Sources: [README.md:55-68]()

## Phase 1: Data Collection

The data collection phase involves manually driving a vehicle in CARLA to capture training images for the VAE. The system uses the `collect_data.py` script to record RGB camera images during manual driving sessions.

### Data Collection Process

| Component | Purpose | Output |
|-----------|---------|---------|
| `collect_data.py` | Main data collection script | Image files in specified directory |
| Manual driving | Human operator controls vehicle | Diverse driving scenarios |
| Camera sensor | Captures RGB images | 160x80x3 pixel images |

The collection process captures 10,000 images by default, which provides sufficient diversity for training the VAE model. Images are stored in the `vae/data/` directory structure.

```mermaid
graph LR
    subgraph "CARLA Environment"
        CarlaSim["CARLA Simulator"]
        Town07["Town07 Map"]
        Vehicle["Manual Vehicle Control"]
    end
    
    subgraph "Data Collection Script"
        CollectDataPy["collect_data.py"]
        CameraWrapper["Camera Sensor Wrapper"]
        ImageSaver["Image File Writer"]
    end
    
    subgraph "Output"
        VAEDataDir["vae/data/ directory"]
        ImageFiles["10k RGB Images (160x80x3)"]
    end
    
    CarlaSim --> Town07
    Town07 --> Vehicle
    Vehicle --> CollectDataPy
    CollectDataPy --> CameraWrapper
    CameraWrapper --> ImageSaver
    ImageSaver --> VAEDataDir
    VAEDataDir --> ImageFiles
```

**Data Collection Architecture**

Sources: [README.md:131-139](), [CarlaEnv/collect_data.py]()

## Phase 2: VAE Training

The VAE training phase creates a compact latent representation of the visual input that the PPO agent will use as part of its state representation. The system supports training on both RGB images and semantic segmentation maps.

### VAE Training Components

```mermaid
graph TD
    subgraph "VAE Training Pipeline"
        TrainVAEPy["train_vae.py"]
        VAEModels["vae/models.py"]
        Dataset["Image Dataset"]
    end
    
    subgraph "VAE Architecture Options"
        MLPModel["MLP-based VAE"]
        CNNModel["CNN-based VAE"]
    end
    
    subgraph "Training Modes"
        RGBMode["RGB Image Reconstruction"]
        SegMode["Semantic Segmentation Reconstruction"]
    end
    
    subgraph "Output"
        TrainedVAE["Trained VAE Model"]
        VAECheckpoints["vae/models/ checkpoints"]
        TensorBoardLogs["TensorBoard logs"]
    end
    
    Dataset --> TrainVAEPy
    TrainVAEPy --> VAEModels
    VAEModels --> MLPModel
    VAEModels --> CNNModel
    
    TrainVAEPy --> RGBMode
    TrainVAEPy --> SegMode
    
    RGBMode --> TrainedVAE
    SegMode --> TrainedVAE
    TrainedVAE --> VAECheckpoints
    TrainedVAE --> TensorBoardLogs
```

**VAE Training Components**

The VAE training supports two reconstruction targets:
- **RGB Reconstruction**: Direct reconstruction of input RGB images
- **Semantic Segmentation Reconstruction**: Reconstruction of semantic segmentation maps (default, provides better results)

Training on semantic segmentation maps is enabled by default as it provides more informative state representations that accelerate agent learning.

Sources: [README.md:141-153](), [vae/train_vae.py](), [vae/models.py]()

## Phase 3: PPO Training

The PPO training phase combines VAE-encoded visual states with vehicle measurements to train the autonomous driving policy. This phase uses the `train.py` script and leverages the PPO algorithm implementation.

### PPO Training Architecture

```mermaid
graph TD
    subgraph "State Representation"
        VAECommon["vae_common.py"]
        VAEEncoder["VAE Encoder"]
        VehicleState["Vehicle Measurements"]
        CombinedState["Combined State Vector"]
    end
    
    subgraph "PPO Training"
        TrainPy["train.py"]
        PPOPy["ppo.py"]
        RewardFunctions["reward_functions.py"]
        CarlaEnv["CarlaLapEnv/CarlaRouteEnv"]
    end
    
    subgraph "Training Components"
        PolicyNetwork["Policy Network"]
        ValueNetwork["Value Network"]
        PPOOptimizer["PPO Optimizer"]
    end
    
    subgraph "Output"
        ModelCheckpoints["models/ directory"]
        TensorBoardLogs2["TensorBoard logs"]
        VideoRecordings["Episode recordings"]
    end
    
    VAEEncoder --> VAECommon
    VehicleState --> CombinedState
    VAECommon --> CombinedState
    
    CombinedState --> TrainPy
    TrainPy --> PPOPy
    TrainPy --> RewardFunctions
    TrainPy --> CarlaEnv
    
    PPOPy --> PolicyNetwork
    PPOPy --> ValueNetwork
    PPOPy --> PPOOptimizer
    
    PolicyNetwork --> ModelCheckpoints
    ValueNetwork --> ModelCheckpoints
    TrainPy --> TensorBoardLogs2
    TrainPy --> VideoRecordings
```

**PPO Training Architecture**

### State Representation Composition

The PPO agent receives a combined state vector consisting of:

| Component | Source | Dimension | Purpose |
|-----------|--------|-----------|---------|
| VAE encoding | `vae_common.py` encoding | Latent vector | Visual scene representation |
| Steering | Vehicle state | Scalar | Current steering input |
| Throttle | Vehicle state | Scalar | Current throttle input |
| Speed | Vehicle state | Scalar | Current vehicle speed |

This combined state representation provides both visual context and vehicle dynamics information to the policy network.

Sources: [README.md:106-128](), [train.py](), [ppo.py](), [vae_common.py]()

## Training Pipeline Execution

### Command Line Interface

The training pipeline provides scripts for each phase:

**Data Collection:**
```bash
python CarlaEnv/collect_data.py --output_dir vae/my_data -start_carla
```

**VAE Training:**
```bash
cd vae
python train_vae.py --model_name my_trained_vae --dataset my_data
```

**PPO Training:**
```bash
python train.py --model_name name_of_your_model -start_carla
```

### Training Parameters and Configuration

```mermaid
graph LR
    subgraph "Training Configuration"
        ModelName["--model_name parameter"]
        StartCarla["--start_carla flag"]
        OutputDir["--output_dir parameter"]
    end
    
    subgraph "Environment Settings"
        Town07Map["Town07 map requirement"]
        SyncMode["Synchronous mode"]
        TargetSpeed["20 km/h target speed"]
    end
    
    subgraph "PPO Hyperparameters"
        LearningRate["Learning rate"]
        BatchSize["Batch size"]
        EpsilonClip["Epsilon clipping"]
        ValueCoeff["Value function coefficient"]
    end
    
    ModelName --> Town07Map
    StartCarla --> SyncMode
    OutputDir --> TargetSpeed
    
    Town07Map --> LearningRate
    SyncMode --> BatchSize
    TargetSpeed --> EpsilonClip
    TargetSpeed --> ValueCoeff
```

**Training Configuration Flow**

The system is designed to work specifically with CARLA's Town07 map, which provides an environment similar to those used in related research papers. Training typically completes in approximately 8 hours on a Nvidia GTX 970 GPU.

Sources: [README.md:84-128](), [README.md:177-202]()

## Performance and Results

The training pipeline produces agents capable of:
- Driving approximately 850 meters along the designated lap in Town07
- Learning to drive reliably in ~8 hours on average
- Following lane center while maintaining target speed
- Generalizing to variations in lighting and weather conditions

The use of VAE-encoded states significantly accelerates training compared to using raw RGB inputs, demonstrating the effectiveness of learned state representations for autonomous driving tasks.

Sources: [README.md:42-44](), [README.md:98-100]()

---

# Page: Model Checkpoints

# Model Checkpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/pretrained_agent/checkpoints/checkpoint](models/pretrained_agent/checkpoints/checkpoint)
- [models/pretrained_agent/checkpoints/model.ckpt-270.data-00000-of-00001](models/pretrained_agent/checkpoints/model.ckpt-270.data-00000-of-00001)
- [models/pretrained_agent/checkpoints/model.ckpt-270.index](models/pretrained_agent/checkpoints/model.ckpt-270.index)
- [models/pretrained_agent/checkpoints/model.ckpt-270.meta](models/pretrained_agent/checkpoints/model.ckpt-270.meta)

</details>



This page describes the structure and contents of saved model checkpoints in the Carla-ppo system. These checkpoints contain trained PPO agent parameters, VAE model weights, optimizer states, and training metadata that enable resuming training or deploying pretrained agents for evaluation.

For information about the training process that creates these checkpoints, see [Training Pipeline](#5). For details about loading and inspecting saved models, see [Agent Inspection Tools](#5.2).

## Checkpoint File Structure

The model checkpoints are stored as TensorFlow checkpoint files in the `models/pretrained_agent/checkpoints/` directory. Each checkpoint consists of three types of files:

```mermaid
graph TB
    subgraph "Checkpoint Files"
        META["checkpoint<br/>(metadata)"]
        DATA["model.ckpt-{step}.data-00000-of-00001<br/>(parameter values)"]
        INDEX["model.ckpt-{step}.index<br/>(parameter index)"]
    end
    
    subgraph "Contents"
        PPO["PPO Agent<br/>Parameters"]
        VAE["VAE Model<br/>Parameters"]
        OPT["Optimizer<br/>States"]
        COUNTERS["Training<br/>Counters"]
    end
    
    META --> PPO
    META --> VAE
    META --> OPT
    META --> COUNTERS
    
    DATA --> PPO
    DATA --> VAE
    DATA --> OPT
    DATA --> COUNTERS
    
    INDEX --> PPO
    INDEX --> VAE
    INDEX --> OPT
    INDEX --> COUNTERS
```

**Sources:** [models/pretrained_agent/checkpoints/checkpoint:1-6](), [models/pretrained_agent/checkpoints/model.ckpt-270.index:1-16]()

The `checkpoint` metadata file tracks available checkpoint versions and identifies the most recent one:

| Field | Purpose |
|-------|---------|
| `model_checkpoint_path` | Path to the latest checkpoint |
| `all_model_checkpoint_paths` | List of all available checkpoint versions |

**Sources:** [models/pretrained_agent/checkpoints/checkpoint:1-6]()

## Model Components

The checkpoint files contain parameters for multiple neural network components that make up the complete PPO+VAE system:

```mermaid
graph LR
    subgraph "PPO Agent Components"
        POLICY["policy/<br/>Action Policy Network"]
        VALUE["value/<br/>Value Function Network"]
        POLICY_OLD["policy_old/<br/>Previous Policy<br/>(for PPO clipping)"]
    end
    
    subgraph "VAE Components"
        ENCODER["vae/encoder/<br/>Image Encoder"]
        DECODER["vae/decoder/<br/>Image Decoder"]
        LATENT["vae/logstd_square/<br/>vae/mean/<br/>Latent Distribution"]
    end
    
    subgraph "Training State"
        ADAM["Adam Optimizer<br/>beta1_power, beta2_power"]
        COUNTERS["Training Counters<br/>episode_counter<br/>train_step_counter<br/>predict_step_counter"]
    end
    
    POLICY --> ADAM
    VALUE --> ADAM
    ENCODER --> COUNTERS
    DECODER --> COUNTERS
```

**Sources:** [models/pretrained_agent/checkpoints/model.ckpt-270.index:1-16]()

### PPO Network Architecture

The PPO agent consists of separate policy and value networks with shared dense layers:

| Component | Parameters | Purpose |
|-----------|------------|---------|
| `policy/dense/kernel`, `policy/dense/bias` | Dense layer weights/biases | Shared feature extraction |
| `policy/dense_1/kernel`, `policy/dense_1/bias` | Hidden layer parameters | Policy network layers |
| `policy/dense_2/kernel`, `policy/dense_2/bias` | Hidden layer parameters | Policy network layers |
| `policy/dense_3/kernel`, `policy/dense_3/bias` | Output layer parameters | Action distribution |
| `policy/action_mean/kernel`, `policy/action_mean/bias` | Action mean output | Mean of action distribution |
| `policy/action_logstd` | Action log standard deviation | Exploration noise parameter |
| `value/kernel`, `value/bias` | Value function output | State value estimation |

**Sources:** [models/pretrained_agent/checkpoints/model.ckpt-270.index:1-16]()

### VAE Network Architecture

The VAE component encodes camera images into latent representations used by the PPO agent:

```mermaid
graph TB
    subgraph "VAE Encoder"
        CONV1["vae/encoder/conv1<br/>Convolutional Layer 1"]
        CONV2["vae/encoder/conv2<br/>Convolutional Layer 2"] 
        CONV3["vae/encoder/conv3<br/>Convolutional Layer 3"]
        CONV4["vae/encoder/conv4<br/>Convolutional Layer 4"]
        DENSE1["vae/encoder/dense1<br/>Dense Layer"]
    end
    
    subgraph "Latent Space"
        MEAN["vae/mean<br/>Latent Mean"]
        LOGSTD["vae/logstd_square<br/>Latent Log Variance"]
    end
    
    subgraph "VAE Decoder"
        DECONV1["vae/decoder/deconv1<br/>Deconvolutional Layer 1"]
        DECONV2["vae/decoder/deconv2<br/>Deconvolutional Layer 2"]
        DECONV3["vae/decoder/deconv3<br/>Deconvolutional Layer 3"]
        DECONV4["vae/decoder/deconv4<br/>Deconvolutional Layer 4"]
    end
    
    CONV1 --> CONV2 --> CONV3 --> CONV4 --> DENSE1
    DENSE1 --> MEAN
    DENSE1 --> LOGSTD
    MEAN --> DECONV1
    LOGSTD --> DECONV1
    DECONV1 --> DECONV2 --> DECONV3 --> DECONV4
```

**Sources:** [models/pretrained_agent/checkpoints/model.ckpt-270.index:1-16]()

## Training State and Metadata

The checkpoints preserve complete training state to enable resuming training from any saved point:

| State Component | Variables | Purpose |
|-----------------|-----------|---------|
| **Adam Optimizer** | `beta1_power`, `beta2_power` | Momentum decay tracking |
| **PPO Training** | `episode_counter`, `train_step_counter` | Episode and training step counts |
| **VAE Training** | `vae/step_idx` | VAE training step counter |
| **Policy Updates** | `predict_step_counter` | Policy prediction step counter |
| **PPO Algorithm** | `policy_old/*` parameters | Previous policy for PPO clipping |

**Sources:** [models/pretrained_agent/checkpoints/model.ckpt-270.index:1-16]()

### Checkpoint Versioning

Multiple checkpoint versions are maintained during training, allowing rollback to earlier model states:

```mermaid
graph LR
    V270["model.ckpt-270<br/>Early Training"]
    V660["model.ckpt-660<br/>Mid Training"] 
    V665["model.ckpt-665<br/>"]
    V690["model.ckpt-690<br/>"]
    V705["model.ckpt-705<br/>Latest"]
    
    V270 --> V660 --> V665 --> V690 --> V705
    
    V705 -.-> CURRENT["Current Model<br/>model_checkpoint_path"]
```

**Sources:** [models/pretrained_agent/checkpoints/checkpoint:1-6]()

## Integration with Training Pipeline

The checkpoint system integrates with the three-phase training pipeline:

```mermaid
graph TB
    subgraph "Data Collection"
        MANUAL["Manual Driving<br/>Data Collection"]
    end
    
    subgraph "VAE Training"
        VAE_TRAIN["VAE Training<br/>Image Reconstruction"]
        VAE_CKPT["VAE Checkpoints<br/>vae/* parameters"]
    end
    
    subgraph "PPO Training"
        PPO_TRAIN["PPO Training<br/>Policy Learning"]
        PPO_CKPT["PPO Checkpoints<br/>policy/*, value/* parameters"]
    end
    
    subgraph "Combined Checkpoint"
        FULL_CKPT["Complete Model<br/>models/pretrained_agent/checkpoints/"]
    end
    
    MANUAL --> VAE_TRAIN
    VAE_TRAIN --> VAE_CKPT
    VAE_CKPT --> PPO_TRAIN
    PPO_TRAIN --> PPO_CKPT
    VAE_CKPT --> FULL_CKPT
    PPO_CKPT --> FULL_CKPT
```

**Sources:** [models/pretrained_agent/checkpoints/checkpoint:1-6](), [models/pretrained_agent/checkpoints/model.ckpt-270.index:1-16]()

The checkpoints enable deployment of the complete trained system including both VAE state representation and PPO decision-making components, providing a self-contained autonomous driving agent ready for evaluation in CARLA environments.

---

# Page: Agent Inspection Tools

# Agent Inspection Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inspect_agent.py](inspect_agent.py)

</details>



This document covers the interactive inspection tools for analyzing trained PPO agents and their associated VAE models. These tools enable researchers to understand agent decision-making processes, explore the learned latent space, and visualize the relationship between VAE-encoded observations and policy outputs.

For information about the structure and format of saved model checkpoints, see [Model Checkpoints](#5.1). For details about the training pipeline that produces these models, see [Training Pipeline](#5).

## Overview

The agent inspection system provides a graphical user interface for interactively exploring trained models. The primary tool is implemented in `inspect_agent.py`, which creates a tkinter-based application that allows real-time manipulation of model inputs and visualization of outputs.

The inspection tool integrates three key components:
- **VAE Model**: For generating images from latent representations and encoding images to latent vectors
- **PPO Agent**: For predicting actions based on encoded states
- **Interactive UI**: For manipulating inputs and displaying results in real-time

Sources: [inspect_agent.py:1-182]()

## System Architecture

The inspection tool follows a modular architecture that separates model loading, user interface, and real-time prediction:

```mermaid
graph TB
    subgraph "Model Loading"
        LoadVAE["load_vae()"]
        LoadPPO["PPO.load_latest_checkpoint()"]
        VAEModel["MlpVAE / ConvVAE"]
        PPOModel["PPO Agent"]
    end
    
    subgraph "User Interface"
        UI["UI Class"]
        ZSliders["Latent Vector Sliders"]
        MeasurementSliders["Input Measurement Sliders"]
        ActionDisplays["Output Action Displays"]
        ImageDisplay["Generated Image Display"]
        BrowseButton["Set z by image Button"]
    end
    
    subgraph "Real-time Processing"
        GenerateFn["generate() Function"]
        VAEGenerate["vae.generate_from_latent()"]
        PPOPredict["model.predict()"]
        StateEncoding["encoded_state Assembly"]
    end
    
    LoadVAE --> VAEModel
    LoadPPO --> PPOModel
    
    UI --> ZSliders
    UI --> MeasurementSliders
    UI --> ActionDisplays
    UI --> ImageDisplay
    UI --> BrowseButton
    
    ZSliders --> GenerateFn
    MeasurementSliders --> GenerateFn
    BrowseButton --> GenerateFn
    
    GenerateFn --> StateEncoding
    GenerateFn --> VAEGenerate
    StateEncoding --> PPOPredict
    
    VAEModel --> VAEGenerate
    PPOModel --> PPOPredict
    
    VAEGenerate --> ImageDisplay
    PPOPredict --> ActionDisplays
```

Sources: [inspect_agent.py:25-38](), [inspect_agent.py:171-179]()

## Interactive Components

The inspection interface consists of several interactive components arranged in a three-column layout:

### Input Measurements Panel

The left panel contains sliders for the three input measurements that supplement the VAE latent vector:

| Measurement | Range | Purpose |
|-------------|-------|---------|
| Steer | [-1, 1] | Current steering input |
| Throttle | [0, 1] | Current throttle input |
| Speed | [0, 50] | Current vehicle speed |

These measurements are combined with the VAE latent vector to form the complete state representation used by the PPO agent.

Sources: [inspect_agent.py:70-87]()

### VAE Latent Space Manipulation

The bottom section provides sliders for each dimension of the VAE latent vector (`z`). The number of sliders corresponds to the VAE's `z_dim` parameter, typically 64 dimensions. Each slider:

- Ranges from -10 to +10 (configurable)
- Updates the latent vector in real-time
- Triggers image generation and policy prediction
- Displays the current value with format `z[i]=value`

The sliders are organized in groups of 16 per column for better visual organization.

Sources: [inspect_agent.py:111-146]()

### Image Generation and Display

The center panel displays the image generated by the VAE from the current latent vector. The image is:

- Generated using `vae.generate_from_latent()`
- Scaled up by a factor of 4 for better visibility
- Updated in real-time as sliders change
- Displayed as a 160x80 pixel image (or the VAE's target shape)

Sources: [inspect_agent.py:158-165](), [inspect_agent.py:172-173]()

### Policy Output Display

The right panel shows the action predicted by the PPO agent:

| Action | Range | Description |
|--------|-------|-------------|
| Steer | [-1, 1] | Predicted steering command |
| Throttle | [0, 1] | Predicted throttle command |

These values are computed using `model.predict()` with the combined encoded state (latent vector + measurements).

Sources: [inspect_agent.py:89-103](), [inspect_agent.py:175-178]()

## VAE Latent Space Exploration

The tool provides two methods for exploring the VAE latent space:

### Manual Latent Vector Manipulation

Users can directly manipulate each dimension of the latent vector using the provided sliders. This allows for:

- **Systematic exploration**: Varying individual dimensions to understand their effects
- **Interpolation**: Moving smoothly between different latent representations
- **Extreme value testing**: Exploring the boundaries of the learned latent space

### Image-Based Latent Vector Setting

The "Set z by image" button allows users to:

1. Load an external image file
2. Preprocess it using `preprocess_frame()`
3. Encode it to a latent vector using the VAE encoder
4. Set all sliders to match the encoded representation

This feature enables analysis of how the VAE encodes real driving scenarios and how the policy responds to them.

Sources: [inspect_agent.py:148-156]()

## Data Flow and State Encoding

The inspection tool follows a specific data flow pattern for real-time updates:

```mermaid
graph LR
    subgraph "User Input"
        ZSliders["z Sliders (64 dims)"]
        MeasSliders["Measurement Sliders (3 dims)"]
        ImageButton["Image Upload"]
    end
    
    subgraph "State Assembly"
        ZVector["z Vector [64]"]
        Measurements["measurements [3]"]
        EncodedState["encoded_state [67]"]
    end
    
    subgraph "Model Inference"
        VAEGen["vae.generate_from_latent()"]
        PPOPred["model.predict()"]
    end
    
    subgraph "Output Display"
        GenImage["Generated Image"]
        Actions["Action Values"]
    end
    
    ZSliders --> ZVector
    MeasSliders --> Measurements
    ImageButton --> ZVector
    
    ZVector --> EncodedState
    Measurements --> EncodedState
    ZVector --> VAEGen
    
    EncodedState --> PPOPred
    
    VAEGen --> GenImage
    PPOPred --> Actions
```

The state encoding process combines the VAE latent vector with the three input measurements to create the complete state representation that the PPO agent was trained on.

Sources: [inspect_agent.py:63-68](), [inspect_agent.py:171-179]()

## Usage Workflow

The typical workflow for using the inspection tool involves:

1. **Model Loading**: The tool loads the specified VAE and PPO models on startup
2. **Initial State**: All sliders start at zero, generating a neutral image and policy output
3. **Exploration**: Users manipulate sliders to explore different regions of the latent space
4. **Analysis**: Observe how changes in latent dimensions affect both image generation and policy decisions
5. **Image Testing**: Load real images to see how they are encoded and what actions they would trigger

The real-time nature of the tool makes it ideal for developing intuition about the learned representations and policy behavior.

Sources: [inspect_agent.py:167-169]()

---

# Page: Utilities and Tools

# Utilities and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CarlaEnv/agents/tools/misc.py](CarlaEnv/agents/tools/misc.py)
- [CarlaEnv/hud.py](CarlaEnv/hud.py)

</details>



This document covers the utility functions and helper tools that support the main system components in the Carla-ppo repository. These utilities provide essential mathematical calculations, spatial operations, debugging visualization, and user interface functionality that enable the navigation agents and training pipeline to operate effectively.

The utilities are organized into two main categories: mathematical/spatial calculations and visualization systems. For information about the navigation agents that use these utilities, see [Navigation System](#4). For details about the training pipeline and model inspection tools, see [Training Pipeline](#5).

## System Overview

The utility system provides foundational support functions across three main areas:

```mermaid
graph TB
    subgraph "Mathematical Utilities"
        MISC["misc.py"]
        SPATIAL["Spatial Calculations"]
        VEHICLE["Vehicle State Functions"]
        DEBUG["Debug Visualization"]
    end
    
    subgraph "Visualization System"
        HUD_CLASS["HUD Class"]
        FADING["FadingText Class"]
        HELP["HelpText Class"]
        PYGAME["Pygame Integration"]
    end
    
    subgraph "Supported Components"
        AGENTS["Navigation Agents"]
        ENV["CARLA Environments"]
        TRAINING["Training Pipeline"]
        INSPECTION["Model Inspection"]
    end
    
    MISC --> SPATIAL
    MISC --> VEHICLE
    MISC --> DEBUG
    
    HUD_CLASS --> FADING
    HUD_CLASS --> HELP
    HUD_CLASS --> PYGAME
    
    SPATIAL --> AGENTS
    VEHICLE --> AGENTS
    DEBUG --> ENV
    
    HUD_CLASS --> ENV
    FADING --> TRAINING
    HELP --> INSPECTION
```

**Sources:** CarlaEnv/agents/tools/misc.py, CarlaEnv/hud.py

## Mathematical and Spatial Utilities

The `misc.py` module provides essential mathematical functions for spatial calculations, vehicle state management, and debugging visualization. These functions are used extensively by the navigation agents for path planning, obstacle detection, and vehicle control.

### Spatial Calculation Functions

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `get_speed(vehicle)` | Calculate vehicle speed in km/h | float |
| `is_within_distance_ahead()` | Check if target is within distance ahead | bool |
| `compute_magnitude_angle()` | Calculate distance and angle to target | tuple |
| `distance_vehicle()` | Distance between vehicle and waypoint | float |
| `vector()` | Unit vector between two locations | list |

### Function Dependencies and Usage

```mermaid
graph LR
    subgraph "Input Data"
        VEHICLE["vehicle"]
        LOCATIONS["carla.Location"]
        WAYPOINTS["carla.Waypoint"]
        TRANSFORMS["carla.Transform"]
    end
    
    subgraph "Core Functions"
        GET_SPEED["get_speed()"]
        DISTANCE_CHECK["is_within_distance_ahead()"]
        MAGNITUDE_ANGLE["compute_magnitude_angle()"]
        DISTANCE_CALC["distance_vehicle()"]
        VECTOR_CALC["vector()"]
    end
    
    subgraph "Mathematical Operations"
        NUMPY["numpy calculations"]
        MATH["math library"]
        TRIGONOMETRY["trigonometric functions"]
    end
    
    subgraph "Consumer Components"
        BASIC_AGENT["BasicAgent"]
        ROAMING_AGENT["RoamingAgent"]
        LOCAL_PLANNER["LocalPlanner"]
    end
    
    VEHICLE --> GET_SPEED
    LOCATIONS --> DISTANCE_CHECK
    LOCATIONS --> MAGNITUDE_ANGLE
    WAYPOINTS --> DISTANCE_CALC
    TRANSFORMS --> DISTANCE_CALC
    LOCATIONS --> VECTOR_CALC
    
    GET_SPEED --> NUMPY
    DISTANCE_CHECK --> MATH
    MAGNITUDE_ANGLE --> TRIGONOMETRY
    DISTANCE_CALC --> MATH
    VECTOR_CALC --> NUMPY
    
    GET_SPEED --> BASIC_AGENT
    DISTANCE_CHECK --> LOCAL_PLANNER
    MAGNITUDE_ANGLE --> ROAMING_AGENT
    DISTANCE_CALC --> BASIC_AGENT
    VECTOR_CALC --> LOCAL_PLANNER
```

**Sources:** CarlaEnv/agents/tools/misc.py:35-108

### Key Spatial Functions

The spatial calculation functions handle coordinate transformations and geometric relationships:

- **`is_within_distance_ahead()`** [CarlaEnv/agents/tools/misc.py:45-69]() determines if a target location is within a specified distance in front of the reference object, using vector dot products to check the forward direction
- **`compute_magnitude_angle()`** [CarlaEnv/agents/tools/misc.py:72-87]() calculates both the distance and relative angle between two locations, essential for navigation decision-making
- **`distance_vehicle()`** [CarlaEnv/agents/tools/misc.py:90-95]() provides simple Euclidean distance calculation between a vehicle and a waypoint
- **`vector()`** [CarlaEnv/agents/tools/misc.py:98-108]() creates normalized unit vectors between locations, with numerical stability handling

### Debug Visualization Support

The `draw_waypoints()` function [CarlaEnv/agents/tools/misc.py:18-32]() provides visual debugging capabilities by drawing waypoint arrows in the CARLA world using the debug drawing API. This function helps developers visualize planned paths during agent development and debugging.

**Sources:** CarlaEnv/agents/tools/misc.py:18-32, CarlaEnv/agents/tools/misc.py:35-108

## Visualization and HUD System

The HUD (Heads-Up Display) system provides real-time visualization of simulation state, vehicle information, and user feedback through a Pygame-based interface. The system consists of three main classes that work together to create an informative overlay during simulation.

### HUD System Architecture

```mermaid
graph TB
    subgraph "HUD Components"
        HUD_MAIN["HUD"]
        FADING_TEXT["FadingText"]
        HELP_TEXT["HelpText"]
    end
    
    subgraph "Display Elements"
        SERVER_INFO["Server FPS/Stats"]
        VEHICLE_INFO["Vehicle State Display"]
        NOTIFICATIONS["Notification System"]
        HELP_OVERLAY["Help Overlay"]
        CONTROL_BARS["Control Input Bars"]
    end
    
    subgraph "Data Sources"
        CARLA_WORLD["carla.World"]
        VEHICLE_ACTOR["carla.Vehicle"]
        PYGAME_CLOCK["pygame.time.Clock"]
        TIMESTAMP["carla.WorldSnapshot"]
    end
    
    subgraph "Rendering System"
        PYGAME_SURFACE["pygame.Surface"]
        FONT_SYSTEM["Font Rendering"]
        ALPHA_BLENDING["Alpha Transparency"]
    end
    
    HUD_MAIN --> FADING_TEXT
    HUD_MAIN --> HELP_TEXT
    
    HUD_MAIN --> SERVER_INFO
    HUD_MAIN --> VEHICLE_INFO
    FADING_TEXT --> NOTIFICATIONS
    HELP_TEXT --> HELP_OVERLAY
    HUD_MAIN --> CONTROL_BARS
    
    CARLA_WORLD --> HUD_MAIN
    VEHICLE_ACTOR --> HUD_MAIN
    PYGAME_CLOCK --> HUD_MAIN
    TIMESTAMP --> HUD_MAIN
    
    HUD_MAIN --> PYGAME_SURFACE
    FADING_TEXT --> FONT_SYSTEM
    HELP_TEXT --> ALPHA_BLENDING
```

**Sources:** CarlaEnv/hud.py:36-225

### HUD Class Implementation

The main `HUD` class [CarlaEnv/hud.py:36-170]() manages the overall display system and provides the following key functionality:

| Method | Purpose | Key Features |
|--------|---------|--------------|
| `__init__(width, height)` | Initialize HUD components | Font selection, component setup |
| `tick(world, clock)` | Update display information | World state gathering, vehicle info |
| `render(display, extra_info)` | Draw HUD to screen | Surface blitting, bar rendering |
| `on_world_tick(timestamp)` | Handle world updates | FPS tracking, time synchronization |

The HUD displays comprehensive simulation information including:
- Server and client FPS [CarlaEnv/hud.py:74-75]()
- Map name and vehicle count [CarlaEnv/hud.py:77-79]()
- Vehicle speed, heading, and location [CarlaEnv/hud.py:96-99]()
- Control input visualization (throttle, steering, brake) [CarlaEnv/hud.py:101-107]()

### Notification and Help Systems

The `FadingText` class [CarlaEnv/hud.py:176-197]() provides temporary notifications with fade-out effects, while the `HelpText` class [CarlaEnv/hud.py:204-224]() displays comprehensive control instructions that can be toggled on/off.

The help system displays the complete control scheme including:
- WASD/Arrow key controls for driving [CarlaEnv/hud.py:6-12]()
- Sensor switching and camera controls [CarlaEnv/hud.py:14-18]()
- Recording and visualization toggles [CarlaEnv/hud.py:20-24]()

**Sources:** CarlaEnv/hud.py:1-25, CarlaEnv/hud.py:36-170, CarlaEnv/hud.py:176-225

## Integration with System Components

The utilities integrate seamlessly with the main system components to provide essential support functionality:

### Navigation Agent Integration

The mathematical utilities in `misc.py` are heavily used by navigation agents for:
- Distance calculations in path planning [CarlaEnv/agents/tools/misc.py:90-95]()
- Obstacle detection using spatial awareness functions [CarlaEnv/agents/tools/misc.py:45-69]()
- Speed monitoring for traffic-aware behavior [CarlaEnv/agents/tools/misc.py:35-42]()

### Environment Integration

The HUD system integrates with CARLA environments through:
- Real-time vehicle state monitoring [CarlaEnv/hud.py:83-108]()
- World information display [CarlaEnv/hud.py:69-80]()
- User feedback during data collection and training [CarlaEnv/hud.py:165-169]()

### Training Pipeline Support

Both utility systems support the training pipeline by:
- Providing debugging visualization during agent development
- Enabling real-time monitoring of agent behavior
- Supporting data collection with visual feedback

**Sources:** CarlaEnv/agents/tools/misc.py:18-108, CarlaEnv/hud.py:36-225

---

# Page: Mathematical and Spatial Utilities

# Mathematical and Spatial Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CarlaEnv/agents/tools/misc.py](CarlaEnv/agents/tools/misc.py)

</details>



This page documents the mathematical and spatial utility functions that support navigation calculations, vehicle state management, and debugging visualization throughout the Carla-ppo system. These utilities provide foundational operations for distance calculations, coordinate transformations, and geometric computations used by the navigation agents and environment systems.

For information about the visualization and display systems that present this spatial data to users, see [Visualization and HUD](#6.2).

## Purpose and Scope

The mathematical utilities module provides core spatial computation functions that are used across multiple system components, particularly in the navigation system and environment wrappers. These functions handle coordinate transformations, distance calculations, angle computations, and debugging visualization for waypoints and vehicle states.

## Utility Function Categories

The spatial utilities can be organized into four main functional categories:

```mermaid
graph TD
    MISC["misc.py<br/>Mathematical Utilities"]
    
    VEHICLE_STATE["Vehicle State<br/>Calculations"]
    SPATIAL_CALC["Spatial Distance<br/>and Angle Calculations"] 
    VECTOR_OPS["Vector Operations<br/>and Transformations"]
    DEBUG_VIZ["Debug Visualization<br/>Functions"]
    
    MISC --> VEHICLE_STATE
    MISC --> SPATIAL_CALC
    MISC --> VECTOR_OPS
    MISC --> DEBUG_VIZ
    
    VEHICLE_STATE --> GET_SPEED["get_speed()"]
    SPATIAL_CALC --> IS_WITHIN["is_within_distance_ahead()"]
    SPATIAL_CALC --> COMPUTE_MAG["compute_magnitude_angle()"]
    SPATIAL_CALC --> DISTANCE_VEH["distance_vehicle()"]
    VECTOR_OPS --> VECTOR_FUNC["vector()"]
    DEBUG_VIZ --> DRAW_WAY["draw_waypoints()"]
```

Sources: [CarlaEnv/agents/tools/misc.py:1-109]()

## Vehicle State Calculations

The vehicle state utilities provide functions for computing dynamic properties of vehicles in the simulation.

### Speed Computation

The `get_speed()` function converts CARLA's velocity vector into a scalar speed value in kilometers per hour:

| Function | Input | Output | Purpose |
|----------|-------|--------|---------|
| `get_speed(vehicle)` | carla.Vehicle | float (km/h) | Convert 3D velocity to scalar speed |

The implementation uses the Euclidean norm of the velocity vector and applies a conversion factor of 3.6 to convert from m/s to km/h.

Sources: [CarlaEnv/agents/tools/misc.py:35-42]()

## Spatial Distance and Angle Calculations

These functions perform geometric calculations between locations and orientations in the CARLA coordinate system.

### Forward Distance Detection

The `is_within_distance_ahead()` function determines if a target location is within a specified distance in front of a reference object:

```mermaid
graph LR
    REF_LOC["Reference Location<br/>current_location"]
    TARGET_LOC["Target Location<br/>target_location"]
    ORIENTATION["Reference Orientation<br/>orientation"]
    
    REF_LOC --> VECTOR_CALC["Calculate Target Vector"]
    TARGET_LOC --> VECTOR_CALC
    VECTOR_CALC --> NORM_CHECK["Check Vector Norm"]
    
    ORIENTATION --> FORWARD_VEC["Calculate Forward Vector"]
    FORWARD_VEC --> DOT_PRODUCT["Compute Dot Product"]
    VECTOR_CALC --> DOT_PRODUCT
    
    NORM_CHECK --> DISTANCE_CHECK["Distance < max_distance"]
    DOT_PRODUCT --> ANGLE_CHECK["Angle < 90 degrees"]
    
    DISTANCE_CHECK --> RESULT["Return True/False"]
    ANGLE_CHECK --> RESULT
```

Sources: [CarlaEnv/agents/tools/misc.py:45-69]()

### Magnitude and Angle Computation

The `compute_magnitude_angle()` function returns both the distance and relative angle between two locations:

| Parameter | Type | Description |
|-----------|------|-------------|
| `target_location` | carla.Location | Location of target object |
| `current_location` | carla.Location | Location of reference object |
| `orientation` | float | Yaw angle of reference object |
| **Returns** | tuple | (distance, angle_degrees) |

Sources: [CarlaEnv/agents/tools/misc.py:72-87]()

### Vehicle-Waypoint Distance

The `distance_vehicle()` function computes the Euclidean distance between a waypoint and a vehicle transform using a simplified 2D calculation:

Sources: [CarlaEnv/agents/tools/misc.py:90-95]()

## Vector Operations and Transformations

### Unit Vector Calculation

The `vector()` function computes the normalized direction vector between two 3D locations:

```mermaid
graph TD
    LOC1["location_1<br/>carla.Location"]
    LOC2["location_2<br/>carla.Location"]
    
    LOC1 --> DIFF["Calculate Difference<br/>x = x2 - x1<br/>y = y2 - y1<br/>z = z2 - z1"]
    LOC2 --> DIFF
    
    DIFF --> NORM["Calculate Norm<br/>sqrt(x² + y² + z²) + ε"]
    
    NORM --> UNIT["Normalize Components<br/>[x/norm, y/norm, z/norm]"]
    
    UNIT --> RESULT["Return Unit Vector<br/>list[float, float, float]"]
```

The function includes a small epsilon value (`np.finfo(float).eps`) to prevent division by zero when the locations are identical.

Sources: [CarlaEnv/agents/tools/misc.py:98-108]()

## Debug Visualization Functions

### Waypoint Visualization

The `draw_waypoints()` function provides visual debugging by drawing arrow representations of waypoints in the CARLA world:

| Parameter | Type | Description |
|-----------|------|-------------|
| `world` | carla.World | CARLA world object for drawing |
| `waypoints` | iterable | Collection of waypoints to visualize |
| `z` | float | Height offset for visualization (default: 0.5m) |

The function draws arrows indicating waypoint position and orientation using CARLA's debug drawing system. Each arrow points in the direction of the waypoint's yaw rotation.

Sources: [CarlaEnv/agents/tools/misc.py:18-32]()

## Mathematical Operations Overview

The utility functions implement several core mathematical operations used throughout the navigation system:

```mermaid
graph TD
    MATH_OPS["Mathematical Operations"]
    
    EUCLIDEAN["Euclidean Distance<br/>norm = √(x² + y² + z²)"]
    DOT_PRODUCT["Dot Product<br/>a · b = |a||b|cos(θ)"]
    TRIGONOMETRY["Trigonometric Functions<br/>cos(), sin(), radians()"]
    VECTOR_NORM["Vector Normalization<br/>v̂ = v / |v|"]
    
    MATH_OPS --> EUCLIDEAN
    MATH_OPS --> DOT_PRODUCT
    MATH_OPS --> TRIGONOMETRY
    MATH_OPS --> VECTOR_NORM
    
    EUCLIDEAN --> DISTANCE_CALC["distance_vehicle()<br/>get_speed()<br/>vector()"]
    DOT_PRODUCT --> ANGLE_CALC["is_within_distance_ahead()<br/>compute_magnitude_angle()"]
    TRIGONOMETRY --> ORIENTATION_CALC["draw_waypoints()<br/>forward vector calculations"]
    VECTOR_NORM --> UNIT_VEC["vector()<br/>normalized direction vectors"]
```

Sources: [CarlaEnv/agents/tools/misc.py:1-109]()

---

# Page: Visualization and HUD

# Visualization and HUD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CarlaEnv/hud.py](CarlaEnv/hud.py)

</details>



This document covers the heads-up display (HUD) system that provides real-time visual feedback during CARLA simulation. The HUD system displays simulation metrics, vehicle status information, controls feedback, notifications, and help text overlays using Pygame rendering.

For information about the CARLA environment integration that uses this HUD system, see [CARLA Environment Integration](#3). For details about the inspection tools that provide additional visualization capabilities, see [Agent Inspection Tools](#5.2).

## Purpose and Components

The HUD system serves as the primary user interface for monitoring simulation state and vehicle behavior during both training and evaluation phases. It consists of three main components: the primary information panel, a notification system for temporary messages, and an interactive help system.

## HUD System Architecture

```mermaid
graph TD
    HUD["HUD Class<br/>Main Display Controller"]
    FadingText["FadingText Class<br/>Notification System"]
    HelpText["HelpText Class<br/>Help Overlay"]
    
    subgraph "Display Components"
        InfoPanel["Information Panel<br/>Simulation & Vehicle Data"]
        Notifications["Fading Notifications<br/>Temporary Messages"]
        HelpOverlay["Help Text Overlay<br/>Control Instructions"]
    end
    
    subgraph "Data Sources"
        WorldData["CARLA World<br/>Simulation State"]
        VehicleData["Vehicle Actor<br/>Transform, Velocity, Control"]
        Clock["Pygame Clock<br/>FPS Timing"]
    end
    
    subgraph "Rendering"
        PygameDisplay["Pygame Display Surface"]
        FontSystem["Font Rendering<br/>Monospace & Default"]
    end
    
    HUD --> InfoPanel
    HUD --> FadingText
    HUD --> HelpText
    
    FadingText --> Notifications
    HelpText --> HelpOverlay
    
    WorldData --> HUD
    VehicleData --> HUD
    Clock --> HUD
    
    InfoPanel --> PygameDisplay
    Notifications --> PygameDisplay
    HelpOverlay --> PygameDisplay
    
    HUD --> FontSystem
    FadingText --> FontSystem
    HelpText --> FontSystem
```

Sources: [CarlaEnv/hud.py:36-63]()

## Information Display System

The primary HUD displays comprehensive simulation and vehicle status information in a semi-transparent overlay panel positioned on the left side of the screen.

### Simulation Metrics

The HUD tracks and displays core simulation performance metrics:

| Metric | Description | Source |
|--------|-------------|---------|
| Server FPS | CARLA server frame rate | `server_clock.get_fps()` |
| Client FPS | Pygame client frame rate | `clock.get_fps()` |
| Map Name | Current CARLA world/town | `world.map.name` |
| Vehicle Count | Active vehicles in simulation | `len(vehicles)` |

The simulation information is updated every frame in the `tick` method [CarlaEnv/hud.py:67-80]().

### Vehicle Status Display

When a vehicle is attached to the HUD via `set_vehicle()`, detailed vehicle information is displayed:

```mermaid
graph LR
    Vehicle["Vehicle Actor"] --> Transform["Transform Data<br/>Location, Rotation"]
    Vehicle --> Velocity["Velocity Vector<br/>3D Speed"]
    Vehicle --> Control["Control State<br/>Throttle, Brake, Steer"]
    
    Transform --> Speed["Speed Calculation<br/>3.6 * sqrt(vx² + vy² + vz²)"]
    Transform --> Heading["Compass Heading<br/>N/S/E/W from Yaw"]
    Transform --> Location["Position Display<br/>(x, y, z)"]
    
    Control --> ControlBars["Visual Control Bars<br/>Throttle/Brake/Steer"]
    Control --> GearInfo["Gear Display<br/>R/N/1-9"]
    Control --> Flags["Boolean Indicators<br/>Reverse, Handbrake, Manual"]
```

Sources: [CarlaEnv/hud.py:83-108]()

### Visual Control Feedback

The HUD renders vehicle control inputs as visual bars and indicators:

- **Analog Controls**: Throttle, brake, and steering are displayed as horizontal bars with normalized values [CarlaEnv/hud.py:134-146]()
- **Boolean Controls**: Reverse, handbrake, and manual transmission are shown as filled/empty rectangles [CarlaEnv/hud.py:135-137]()
- **Gear Display**: Current gear is shown with special formatting for Reverse ("R") and Neutral ("N") [CarlaEnv/hud.py:107]()

## Notification System

The `FadingText` class provides a temporary notification system for user feedback and error reporting.

```mermaid
graph TD
    NotificationAPI["Notification API"]
    FadingText["FadingText Class"]
    
    NotificationAPI --> |"notification(text, seconds)"| FadingText
    NotificationAPI --> |"error(text)"| FadingText
    
    FadingText --> TextSurface["Text Surface<br/>Pygame Rendering"]
    FadingText --> AlphaFade["Alpha Fade Logic<br/>500.0 * seconds_left"]
    FadingText --> Timer["Timer System<br/>Delta Time Tracking"]
    
    Timer --> AlphaFade
    AlphaFade --> TextSurface
    TextSurface --> Display["Display Rendering<br/>Bottom of Screen"]
```

The notification system supports:
- **Standard Notifications**: White text with configurable duration [CarlaEnv/hud.py:165-166]()
- **Error Messages**: Red text with "Error:" prefix [CarlaEnv/hud.py:168-169]()
- **Fade Animation**: Smooth alpha transition over time [CarlaEnv/hud.py:194]()

Sources: [CarlaEnv/hud.py:176-197]()

## Help System

The `HelpText` class displays control instructions extracted from the module docstring, providing contextual help for simulation interaction.

### Control Reference

The help system displays comprehensive control mappings:

| Category | Controls | Function |
|----------|----------|----------|
| Vehicle | W/S, A/D, Q, Space | Throttle/Brake, Steering, Reverse, Handbrake |
| Transmission | M, Comma/Period | Manual mode, Gear up/down |
| Camera | TAB, Backtick, 1-9 | Position, Next sensor, Select sensor |
| Environment | C, Shift+C, Backspace | Weather forward/reverse, Change vehicle |
| System | R, F1, H, ESC | Recording, HUD toggle, Help, Quit |

The help text is rendered as a centered overlay with semi-transparent background when toggled [CarlaEnv/hud.py:204-224]().

Sources: [CarlaEnv/hud.py:1-25](), [CarlaEnv/hud.py:204-224]()

## Rendering Pipeline

The HUD rendering follows a layered approach with alpha blending for visual clarity:

```mermaid
flowchart TD
    RenderCall["render(display, extra_info)"]
    
    subgraph "Layer 1: Info Panel"
        InfoSurface["Semi-transparent Surface<br/>220px width, alpha=100"]
        InfoText["Text Rendering Loop<br/>Monospace Font"]
        ControlBars["Control Bar Drawing<br/>White rectangles"]
    end
    
    subgraph "Layer 2: Notifications"
        FadingRender["FadingText.render()"]
        NotificationSurface["Notification Surface<br/>Bottom position"]
    end
    
    subgraph "Layer 3: Help"
        HelpRender["HelpText.render()"]
        HelpSurface["Help Surface<br/>Center overlay"]
    end
    
    RenderCall --> InfoSurface
    InfoSurface --> InfoText
    InfoText --> ControlBars
    ControlBars --> FadingRender
    FadingRender --> NotificationSurface
    NotificationSurface --> HelpRender
    HelpRender --> HelpSurface
```

The rendering system handles:
- **Font Management**: Automatic monospace font selection with fallbacks [CarlaEnv/hud.py:44-49]()
- **Surface Composition**: Layered rendering with alpha blending [CarlaEnv/hud.py:117-119]()
- **Dynamic Content**: Real-time updates with extra information injection [CarlaEnv/hud.py:124]()

Sources: [CarlaEnv/hud.py:115-153]()

## Integration and Usage

The HUD system integrates with CARLA environments through a simple interface pattern:

1. **Initialization**: Create HUD instance with display dimensions [CarlaEnv/hud.py:41-62]()
2. **Vehicle Attachment**: Link vehicle actor for status monitoring [CarlaEnv/hud.py:64-65]()
3. **Update Loop**: Call `tick()` for data refresh and `render()` for display [CarlaEnv/hud.py:67](), [CarlaEnv/hud.py:115]()
4. **Event Handling**: Process world tick events for timing synchronization [CarlaEnv/hud.py:155-160]()

The HUD can be toggled on/off via `toggle_info()` method and supports runtime customization through the `extra_info` parameter in the render method.

Sources: [CarlaEnv/hud.py:36-170]()

---

# Page: Configuration and Documentation

# Configuration and Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [doc/reward5_formula.png](doc/reward5_formula.png)

</details>



This section covers project configuration, licensing, documentation resources, and development environment setup for the Carla-ppo repository. This includes Git configuration, model storage organization, licensing terms, and additional documentation materials.

For information about system architecture and component organization, see [System Architecture](#2). For details about model checkpoints and storage formats, see [Model Checkpoints](#5.1).

## Project Configuration

The Carla-ppo project follows standard Python project conventions with specific configurations for machine learning model storage and CARLA simulator integration.

### Git Configuration and Ignored Files

The project uses a comprehensive `.gitignore` configuration that manages Python artifacts, development environments, and model storage:

```mermaid
graph TD
    subgraph "Version Control Configuration"
        GITIGNORE[".gitignore"]
        
        subgraph "Python Artifacts"
            PYCACHE["__pycache__/"]
            PYCOMPILED["*.py[cod]"]
            DISTRIBUTIONS["dist/, build/, eggs/"]
        end
        
        subgraph "Development Environment"
            VSCODE[".vscode/"]
            VENV["venv/, ENV/"]
            PYTEST[".pytest_cache/"]
        end
        
        subgraph "Model Storage"
            MODELS["/models/*"]
            PRETRAINED["!/models/pretrained_agent/"]
        end
        
        subgraph "Documentation Build"
            SPHINX["docs/_build/"]
            MKDOCS["/site"]
        end
    end
    
    GITIGNORE --> PYCACHE
    GITIGNORE --> PYCOMPILED
    GITIGNORE --> DISTRIBUTIONS
    GITIGNORE --> VSCODE
    GITIGNORE --> VENV
    GITIGNORE --> PYTEST
    GITIGNORE --> MODELS
    GITIGNORE --> PRETRAINED
    GITIGNORE --> SPHINX
    GITIGNORE --> MKDOCS
```

**Key Configuration Decisions:**

| Category | Pattern | Purpose |
|----------|---------|---------|
| Python Artifacts | `__pycache__/`, `*.py[cod]` | Exclude compiled Python files |
| Model Storage | `/models/*`, `!/models/pretrained_agent/` | Ignore all models except pretrained agent |
| Development | `.vscode/`, `venv/` | Exclude IDE and environment files |
| Documentation | `docs/_build/`, `/site` | Exclude generated documentation |

The most significant configuration is the selective model storage approach where all models in `/models/*` are ignored except for the `/models/pretrained_agent/` directory, which contains the reference pretrained agent for demonstration and evaluation.

Sources: [.gitignore:1-112]()

### Model Storage Configuration

The project implements a selective model storage strategy that balances version control efficiency with reproducibility:

```mermaid
graph LR
    subgraph "Model Storage Strategy"
        MODELS_DIR["/models/"]
        
        subgraph "Ignored Models"
            TRAINING["Training Checkpoints"]
            EXPERIMENTS["Experimental Models"]
            LARGE_FILES["Large Model Files"]
        end
        
        subgraph "Tracked Models"
            PRETRAINED["/models/pretrained_agent/"]
            DEMO_VAE["Demo VAE Models"]
            REFERENCE["Reference Checkpoints"]
        end
    end
    
    MODELS_DIR --> TRAINING
    MODELS_DIR --> EXPERIMENTS
    MODELS_DIR --> LARGE_FILES
    MODELS_DIR --> PRETRAINED
    PRETRAINED --> DEMO_VAE
    PRETRAINED --> REFERENCE
```

This configuration allows developers to train and experiment with models locally while maintaining a clean repository with only essential pretrained models for demonstration and baseline comparison.

Sources: [.gitignore:109-111]()

## Licensing

The project is released under the MIT License, providing broad permissions for use, modification, and distribution.

### License Terms

```
MIT License
Copyright (c) 2019 Marcus Loo Vergara
```

The MIT License grants the following permissions:
- **Use**: Commercial and private use allowed
- **Modify**: Modification and derivative works permitted
- **Distribute**: Distribution of original and modified versions allowed
- **Sublicense**: Sublicensing under different terms permitted

**Key Requirements:**
- Include the original copyright notice and license text
- No warranty or liability provided by the original author

**Limitations:**
- Software provided "as is" without warranty
- Authors not liable for damages or claims

Sources: [LICENSE:1-21]()

## Documentation Resources

The project includes specialized documentation resources for understanding the reinforcement learning methodology and system behavior.

### Research Documentation

```mermaid
graph TD
    subgraph "Documentation Structure"
        DOC_DIR["doc/"]
        
        subgraph "Research Materials"
            REWARD_FORMULA["reward5_formula.png"]
            METHODOLOGY["Research Methodology"]
            FORMULAS["Mathematical Formulations"]
        end
        
        subgraph "Generated Documentation"
            BUILD_DOCS["docs/_build/"]
            SITE["/site"]
            MKDOCS_CONFIG["mkdocs documentation"]
        end
        
        subgraph "Code Documentation"
            WIKI_PAGES["Wiki Pages"]
            INLINE_DOCS["Inline Documentation"]
            COMMENTS["Code Comments"]
        end
    end
    
    DOC_DIR --> REWARD_FORMULA
    DOC_DIR --> METHODOLOGY
    DOC_DIR --> FORMULAS
    BUILD_DOCS --> MKDOCS_CONFIG
    WIKI_PAGES --> INLINE_DOCS
    INLINE_DOCS --> COMMENTS
```

### Reward Formula Documentation

The repository includes visual documentation of the reward function used in the PPO training process. The `doc/reward5_formula.png` file contains mathematical formulations that define the reward structure for the autonomous driving task.

**Documentation Categories:**

| Type | Location | Purpose |
|------|----------|---------|
| Mathematical Formulas | `doc/reward5_formula.png` | Reward function specification |
| Generated Docs | `docs/_build/`, `/site` | Build artifacts (ignored) |
| Code Documentation | Inline comments | Implementation details |
| System Documentation | This wiki | Architecture and usage |

Sources: [doc/reward5_formula.png:1](), [.gitignore:67](), [.gitignore:101]()

## Development Environment Configuration

The project configuration supports multiple development environments and toolchains commonly used in machine learning research.

### Supported Development Tools

```mermaid
graph TB
    subgraph "Development Environment Support"
        DEV_TOOLS["Development Tools"]
        
        subgraph "IDEs and Editors"
            VSCODE[".vscode/"]
            SPYDER[".spyderproject"]
            ROPE[".ropeproject"]
        end
        
        subgraph "Python Environments"
            VENV_DIRS["venv/, ENV/"]
            PYENV[".python-version"]
            PIPENV["Pipfile"]
        end
        
        subgraph "Testing and Quality"
            PYTEST[".pytest_cache/"]
            COVERAGE[".coverage"]
            MYPY[".mypy_cache/"]
        end
        
        subgraph "Documentation Tools"
            SPHINX["Sphinx documentation"]
            MKDOCS["MkDocs documentation"]
            JUPYTER[".ipynb_checkpoints"]
        end
    end
    
    DEV_TOOLS --> VSCODE
    DEV_TOOLS --> SPYDER
    DEV_TOOLS --> ROPE
    DEV_TOOLS --> VENV_DIRS
    DEV_TOOLS --> PYENV
    DEV_TOOLS --> PYTEST
    DEV_TOOLS --> COVERAGE
    DEV_TOOLS --> MYPY
    DEV_TOOLS --> SPHINX
    DEV_TOOLS --> MKDOCS
    DEV_TOOLS --> JUPYTER
```

### Environment Configuration Patterns

The `.gitignore` configuration recognizes common development patterns:

**Python Environment Management:**
- Virtual environments: `venv/`, `ENV/`, `.venv`
- Version management: `.python-version`
- Package management artifacts: `pip-log.txt`

**IDE Integration:**
- VS Code: `.vscode/` directory exclusion
- Spyder: `.spyderproject`, `.spyproject` exclusion
- Rope: `.ropeproject` exclusion

**Testing and Quality Assurance:**
- Pytest: `.pytest_cache/` exclusion
- Coverage: `.coverage`, `.coverage.*` exclusion
- Type checking: `.mypy_cache/` exclusion

Sources: [.gitignore:84-105](), [.gitignore:106-107](), [.gitignore:94-98](), [.gitignore:43-48](), [.gitignore:72-73](), [.gitignore:104]()

## Configuration Best Practices

The project configuration follows several best practices for machine learning research repositories:

### Model Management Strategy

1. **Selective Tracking**: Only essential pretrained models are version controlled
2. **Local Development**: Training experiments remain local until ready for sharing
3. **Reference Models**: Baseline models provide reproducible starting points
4. **Storage Efficiency**: Large model files don't bloat the repository

### Development Workflow Support

1. **Multi-Environment**: Supports various Python environment managers
2. **IDE Agnostic**: Works with multiple development environments
3. **Documentation Integration**: Supports multiple documentation generation tools
4. **Quality Assurance**: Integrates with testing and type checking tools

### Repository Hygiene

1. **Artifact Exclusion**: Compiled and generated files are ignored
2. **Environment Isolation**: Development environments don't interfere
3. **Clean History**: Only source code and essential assets are tracked
4. **Reproducibility**: Essential models and documentation are preserved

Sources: [.gitignore:1-112](), [LICENSE:1-21](), [doc/reward5_formula.png:1]()
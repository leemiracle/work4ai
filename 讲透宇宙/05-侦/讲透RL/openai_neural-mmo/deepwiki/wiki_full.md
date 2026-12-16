# Page: Neural MMO Overview

# Neural MMO Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a high-level introduction to Neural MMO, a massively multi-agent research platform designed for training and evaluating intelligent agents in complex environments. It covers the system's purpose, overall architecture, and key components that enable multi-agent AI research.

For detailed information about running simulations and getting started, see [Getting Started](#2). For implementation details of specific subsystems, see [Core Architecture](#3), [Entity System](#4), [Action System](#5), and [AI and Research Framework](#7).

## What is Neural MMO?

Neural MMO is a research platform that simulates massively multiplayer online role-playing game (MMORPG) environments to study multi-agent AI behavior. The system is designed as a proxy for real-world complexity, providing a persistent world where hundreds of agents can interact simultaneously through resource competition, combat, and economic systems.

The platform addresses the challenge of creating "agents that scale to their environment" and "environments that scale to the real world" by providing:

- **Persistent multi-agent environments** supporting 100+ concurrent agents
- **Complex interaction mechanics** including combat, resource gathering, and item trading  
- **Emergent behavior opportunities** through open-ended gameplay and agent interactions
- **Scalable research infrastructure** with dual API design for different research needs

*Sources: [README.md:19-20](), [README.md:57-61]()*

## System Architecture

Neural MMO follows a modular architecture organized into four main modules that separate engineering concerns from research functionality:

### High-Level Module Structure

```mermaid
graph TB
    subgraph "Research Components"
        Trinity["Trinity<br/>Native Research API<br/>forge/trinity/"]
        Ethyr["Ethyr<br/>Neural Network Tools<br/>forge/ethyr/"]
    end
    
    subgraph "Engineering Components"  
        Blade["Blade<br/>Core Simulation Engine<br/>forge/blade/"]
        Embyr["Embyr<br/>Web-based Renderer<br/>forge/embyr/"]
    end
    
    subgraph "Entry Points"
        Forge["Forge.py<br/>Main Orchestrator"]
        Smith["smith<br/>Environment Factory<br/>forge/trinity/smith.py"]
    end
    
    Forge --> Trinity
    Forge --> Blade
    Trinity --> Smith
    Smith --> Blade
    Trinity --> Ethyr
    Blade --> Embyr
```

*Sources: [README.md:50-56](), [README.md:63-65](), [README.md:102-105]()*

### Core Simulation Architecture

```mermaid
graph TB
    subgraph "forge/blade/core"
        Config["Config<br/>config.py<br/>Game Parameters"]
        Env["Env<br/>env.py<br/>Environment State Manager"]
        Realm["Realm<br/>realm.py<br/>Simulation Orchestrator"]
        Map["Map<br/>map.py<br/>Tile-based World"]
        Tile["Tile<br/>tile.py<br/>Individual Grid Cells"]
    end
    
    subgraph "forge/blade/entity"
        Entity["Entity<br/>Base Agent Class"]
        Player["Player<br/>player.py<br/>Controllable Agents"]
        NPC["NPC<br/>npc/npc.py<br/>Scripted Agents"]
    end
    
    subgraph "forge/blade/action"
        ActionTree["ActionTree<br/>action/tree.py<br/>Action Hierarchy"]
        ActionV2["ActionV2<br/>action/v2.py<br/>Action Implementations"]
    end
    
    Config --> Env
    Env --> Realm
    Realm --> Map
    Map --> Tile
    
    Realm --> Entity
    Entity --> Player
    Entity --> NPC
    
    Player --> ActionTree
    NPC --> ActionTree
    ActionTree --> ActionV2
```

*Sources: [README.md:161-181](), [README.md:166-172]()*

## Core Modules

### Blade: Simulation Engine

Blade (`forge/blade/`) contains the core simulation engine comprising approximately 2,000 lines of code. It implements the persistent world simulation, entity management, and game mechanics:

| Component | File Path | Purpose |
|-----------|-----------|---------|
| **Config** | `forge/blade/core/config.py` | Game parameters, entity stats, spawn locations |
| **Environment** | `forge/blade/core/env.py` | Full game state wrapper, market systems |
| **Realm** | `forge/blade/core/realm.py` | Game loop orchestration, entity updates |
| **Map/Tile** | `forge/blade/core/map.py`, `forge/blade/core/tile.py` | Tile-based world representation |
| **Entities** | `forge/blade/entity/` | Player and NPC agent implementations |
| **Actions** | `forge/blade/action/` | Movement, combat, and interaction systems |
| **Items** | `forge/blade/item/` | Equipment, consumables, economic items |

*Sources: [README.md:161-181]()*

### Trinity: Research API

Trinity (`forge/trinity/`) provides the native research API with approximately 350 lines of code. It implements a three-tier architecture for distributed AI research:

- **Pantheon** (`forge/trinity/pantheon.py`): Cluster-level coordination, gradient aggregation, optimization
- **God** (`forge/trinity/god.py`): Server-level management, entity spawning, population control  
- **Sword** (`forge/trinity/sword.py`): Agent-level execution, neural network inference, rollout collection

*Sources: [README.md:63-72](), [README.md:143-149]()*

### Ethyr: Neural Network Tools

Ethyr (`forge/ethyr/`) contains research utilities and neural network components with approximately 250 lines of code:

- **Rollout Management** (`forge/ethyr/rollouts.py`): Experience collection and aggregation
- **Stimulus Processing** (`forge/ethyr/stim.py`): Observation preprocessing from game state
- **PyTorch Integration** (`forge/ethyr/torch/`): Framework-specific optimization, loss computation, and utilities

*Sources: [README.md:99-100](), [README.md:151-159]()*

### Embyr: Visualization

Embyr (`forge/embyr/`) provides web-based rendering through an independent THREE.js client. It enables real-time visualization of agent behavior and world state for debugging and analysis purposes.

*Sources: [README.md:104-105](), [README.md:182]()*

## Dual API Design

Neural MMO supports two distinct APIs to accommodate different research needs:

### Native API (Trinity)

The native API provides direct integration with the Trinity research framework:

```python
from forge.trinity import smith, Trinity, Pantheon, God, Sword
trinity = Trinity(Pantheon, God, Sword)
envs = smith.Native(config, args, trinity)
envs.run()
```

This approach minimizes inter-process communication overhead and provides 10-1000x better performance than traditional VecEnv approaches for multi-agent scenarios.

*Sources: [README.md:66-72]()*

### VecEnv API (Gym Compatible)

The VecEnv API provides compatibility with standard reinforcement learning frameworks:

```python
from forge.trinity import smith
envs = smith.VecEnv(config, args, step_function)
obs = envs.reset()
actions = your_algorithm_here(obs)
obs, rewards, dones, infos = envs.step(actions)
```

This interface supports external decision-making systems and integrates with existing RL libraries while handling variable agent populations.

*Sources: [README.md:74-90]()*

## Research Platform Features

Neural MMO is specifically designed to support AI research through several key capabilities:

### Multi-Agent Scale
- Supports 100+ concurrent agents in persistent environments
- Handles dynamic agent populations (agents spawn and die during simulation)
- Enables emergent behavior through large-scale interactions

### Configurable Complexity
- Multiple environment configurations (Law vs Chaos modes)
- Adjustable combat mechanics, resource scarcity, and economic systems
- Scalable difficulty as agent capabilities improve

### Analysis Tools
- Built-in experiment management and data collection
- Visualization tools for agent behavior analysis (`figures.py`)
- Tournament systems for cross-validation of approaches

*Sources: [README.md:107-141]()*

The platform represents a significant step toward environments that can scale to real-world complexity while remaining computationally tractable for AI research. Its modular design allows researchers to focus on agent development while providing a robust simulation foundation.

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Forge.py](Forge.py)
- [forge/__init__.py](forge/__init__.py)
- [forge/blade/__init__.py](forge/blade/__init__.py)

</details>



This page covers the basic steps to run your first Neural MMO simulation and understand the main entry points into the system. It provides an overview of the two primary APIs available and basic usage patterns.

For detailed information about running simulations with specific parameters, see [Running Simulations](#2.1). For comprehensive experiment configuration and management, see [Experiment Configuration](#2.2). For understanding the underlying simulation architecture, see [Core Architecture](#3).

## System Entry Points

Neural MMO provides a single main entry point through `Forge.py`, which orchestrates the entire simulation system. The entry point supports two distinct APIs for different use cases:

### Main Entry Point Architecture

```mermaid
graph TB
    CLI["Command Line Interface<br/>Forge.py parseArgs()"]
    
    subgraph "API Selection"
        NativeAPI["Native API<br/>smith.Native()"]
        VecEnvAPI["VecEnv API<br/>smith.VecEnv()"]
    end
    
    subgraph "Core Components"
        Trinity["Trinity Framework<br/>(Pantheon, God, Sword)"]
        ANN["ANN<br/>Artificial Neural Network"]
        Smith["smith Factory<br/>Environment Creation"]
    end
    
    subgraph "Configuration"
        ExpsModule["experiments module<br/>experiments.exps"]
        ConfigDict["Configuration Dictionary<br/>testchaos128"]
    end
    
    CLI --> NativeAPI
    CLI --> VecEnvAPI
    
    NativeAPI --> Trinity
    VecEnvAPI --> ANN
    
    Smith --> NativeAPI
    Smith --> VecEnvAPI
    
    ExpsModule --> ConfigDict
    ConfigDict --> NativeAPI
    ConfigDict --> VecEnvAPI
```

**Sources:** [Forge.py:1-74]()

## Quick Start Examples

The main entry point provides two concrete example implementations that demonstrate the different approaches to using Neural MMO:

### Command Line Usage

```bash
# Run with Native API (default)
python Forge.py --api native --nRealm 1

# Run with VecEnv API 
python Forge.py --api vecenv --nRealm 1

# Enable rendering
python Forge.py --render

# Multiple environments
python Forge.py --nRealm 4
```

### API Implementation Patterns

```mermaid
graph LR
    subgraph "NativeExample Class"
        NativeInit["__init__(config, args)<br/>Creates Trinity + smith.Native"]
        NativeRun["run()<br/>Continuous env.run() loop"]
    end
    
    subgraph "GymExample Class"
        GymInit["__init__(config, args)<br/>Creates VecEnv + ANN"]
        GymStep["step()<br/>Manual action processing"]
        GymRun["run()<br/>Continuous step() loop"]
    end
    
    subgraph "Core Execution"
        TrinityExec["Trinity Framework<br/>Automated AI decisions"]
        ManualExec["Manual Control<br/>Step-by-step execution"]
    end
    
    NativeInit --> NativeRun
    NativeRun --> TrinityExec
    
    GymInit --> GymStep
    GymStep --> GymRun
    GymRun --> ManualExec
```

**Sources:** [Forge.py:20-58]()

## API Overview

### Native API

The Native API uses the Trinity framework for automated AI-driven simulations:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `Trinity` | Hierarchical AI framework | [Forge.py:52]() |
| `Pantheon` | Cluster-level coordination | [Forge.py:6]() |
| `God` | Server-level management | [Forge.py:6]() |
| `Sword` | Agent-level decision making | [Forge.py:6]() |

**Characteristics:**
- Fully automated execution
- Built-in neural network integration
- Optimized for AI research workflows
- Minimal external control required

### VecEnv API

The VecEnv API provides a gym-like interface for external control:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `smith.VecEnv` | Environment wrapper | [Forge.py:25]() |
| `ANN` | Neural network component | [Forge.py:30-31]() |
| Manual stepping | External action control | [Forge.py:35-44]() |

**Characteristics:**
- Step-by-step execution control
- External decision making
- Compatible with standard RL frameworks
- Manual action specification required

### Configuration System

Both APIs use the same configuration system accessed through the `experiments` module:

```mermaid
graph TB
    ExperimentsModule["experiments module"]
    ExpsDict["experiments.exps dictionary"]
    TestChaos["testchaos128 configuration"]
    
    subgraph "Usage Pattern"
        ConfigLoad["config = experiments.exps['testchaos128']"]
        APIInit["Pass config to API constructor"]
    end
    
    ExperimentsModule --> ExpsDict
    ExpsDict --> TestChaos
    TestChaos --> ConfigLoad
    ConfigLoad --> APIInit
```

**Sources:** [Forge.py:5](), [Forge.py:62]()

## Command Line Arguments

The system accepts several command line parameters for customization:

| Argument | Type | Default | Purpose |
|----------|------|---------|---------|
| `--nRealm` | int | 1 | Number of parallel environments |
| `--api` | str | 'native' | API selection (native/vecenv) |
| `--ray` | str | 'default' | Ray execution mode |
| `--render` | flag | False | Enable visualization |

**Sources:** [Forge.py:8-18]()

## Execution Flow

The main execution flow follows this pattern:

```mermaid
graph TD
    Start["python Forge.py"]
    ParseArgs["parseArgs()<br/>Process command line"]
    LoadConfig["Load experiments.exps['testchaos128']"]
    
    subgraph "API Branch"
        CheckAPI["Check args.api value"]
        CreateNative["NativeExample(config, args)"]
        CreateVecEnv["GymExample(config, args)"]
    end
    
    subgraph "Execution Mode"
        CheckRender["Check args.render"]
        RenderMode["example.env.render()"]
        NormalMode["example.run()"]
    end
    
    Start --> ParseArgs
    ParseArgs --> LoadConfig
    LoadConfig --> CheckAPI
    
    CheckAPI -->|"api == 'native'"| CreateNative
    CheckAPI -->|"api == 'vecenv'"| CreateVecEnv
    
    CreateNative --> CheckRender
    CreateVecEnv --> CheckRender
    
    CheckRender -->|"render == True"| RenderMode
    CheckRender -->|"render == False"| NormalMode
```

**Sources:** [Forge.py:59-74]()

## Next Steps

- For detailed simulation execution and parameter tuning, see [Running Simulations](#2.1)
- For experiment configuration and management, see [Experiment Configuration](#2.2) 
- For understanding the underlying simulation engine, see [Environment System](#3.1)
- For AI integration and research workflows, see [AI and Research Framework](#7)

---

# Page: Running Simulations

# Running Simulations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Forge.py](Forge.py)

</details>



This page covers how to launch Neural MMO simulations using the primary entry point `Forge.py`. It explains the two available APIs for running simulations, command line configuration options, and the execution flow for different simulation modes. For information about configuring experiment parameters and settings, see [Experiment Configuration](#2.2). For details about the underlying Trinity research framework, see [Trinity API](#7.1).

## Command Line Interface

Neural MMO simulations are launched through `Forge.py`, which provides a command line interface for configuring simulation parameters. The entry point accepts several key arguments that control how simulations are executed.

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--nRealm` | int | 1 | Number of parallel environments (typically 1 per CPU core) |
| `--api` | str | 'native' | API mode: 'native' for Trinity integration or 'vecenv' for Gym-style interface |
| `--ray` | str | 'default' | Ray execution mode: 'local', 'default', or 'remote' |
| `--render` | bool | False | Enable visual rendering of the simulation |

**Simulation Startup Flow**

```mermaid
flowchart TD
    Start["python Forge.py"] --> ParseArgs["parseArgs()"]
    ParseArgs --> ValidateAPI{"api in ('native', 'vecenv')"}
    ValidateAPI -->|No| Error["AssertionError"]
    ValidateAPI -->|Yes| LoadConfig["experiments.exps['testchaos128']"]
    
    LoadConfig --> APIChoice{"args.api == 'native'"}
    APIChoice -->|Yes| NativeInit["NativeExample(config, args)"]
    APIChoice -->|No| VecEnvInit["GymExample(config, args)"]
    
    NativeInit --> CheckRender{"args.render"}
    VecEnvInit --> CheckRender
    
    CheckRender -->|Yes| EnableRender["example.env.render()"]
    CheckRender -->|No| StartRun["example.run()"]
    EnableRender --> StartRun
```

Sources: [Forge.py:8-74]()

## API Selection

Neural MMO provides two distinct APIs for running simulations, each designed for different use cases and integration patterns.

### Native API

The Native API provides direct integration with the Trinity research framework, offering the most efficient execution path for AI research scenarios. This API is designed for scenarios where neural networks make decisions internally within the simulation loop.

```mermaid
flowchart TD
    NativeExample["NativeExample"] --> CreateTrinity["Trinity(Pantheon, God, Sword)"]
    CreateTrinity --> CreateEnv["smith.Native(config, args, trinity)"]
    CreateEnv --> RunLoop["env.run()"]
    RunLoop --> RunLoop
    
    Trinity["Trinity Framework"] --> Pantheon["Pantheon - Cluster Level"]
    Trinity --> God["God - Server Level"] 
    Trinity --> Sword["Sword - Agent Level"]
```

The Native API initialization creates a Trinity object combining the three hierarchical levels and passes it directly to the simulation environment. The execution consists of a simple infinite loop calling `env.run()`, with all decision-making handled internally by the Trinity framework.

Sources: [Forge.py:50-57]()

### VecEnv API

The VecEnv API provides a Gym-compatible interface for external decision-making systems. This API is designed for scenarios where you want to integrate external RL libraries or custom decision-making logic.

```mermaid
flowchart TD
    GymExample["GymExample"] --> CreateVecEnv["smith.VecEnv(config, args, step_callback)"]
    CreateVecEnv --> ResetEnv["env.reset()"]
    ResetEnv --> CreateANN["ANN(config)"]
    CreateANN --> StepLoop["step() loop"]
    
    StepLoop --> ProcessObs["Process observations"]
    ProcessObs --> GetActions["ann(ent, stim) for each agent"]
    GetActions --> SendActions["env.step(actions)"]
    SendActions --> ReceiveData["obs, rewards, dones, infos"]
    ReceiveData --> StepLoop
```

The VecEnv API requires explicit stepping through the simulation loop, processing observations for each agent, generating actions through an external ANN, and sending those actions back to the environment. This provides more control but requires more communication overhead.

Sources: [Forge.py:23-48]()

## Execution Flow Comparison

The two APIs have fundamentally different execution patterns that affect performance and integration possibilities.

| Aspect | Native API | VecEnv API |
|--------|------------|------------|
| **Decision Making** | Internal (Trinity framework) | External (provided ANN) |
| **Communication** | None (direct integration) | Per-step data exchange |
| **Performance** | High (no serialization overhead) | Lower (communication costs) |
| **Flexibility** | Limited to Trinity components | Full external control |
| **Use Case** | Research with built-in AI | Custom RL integration |

**API Execution Patterns**

```mermaid
sequenceDiagram
    participant F as "Forge.py"
    participant N as "NativeExample"
    participant V as "GymExample"
    participant E as "Environment"
    
    Note over F: Native API Flow
    F->>N: Initialize with Trinity
    N->>E: smith.Native(config, args, trinity)
    loop Simulation
        N->>E: env.run()
        Note over E: Internal decision making via Trinity
    end
    
    Note over F: VecEnv API Flow  
    F->>V: Initialize with step callback
    V->>E: smith.VecEnv(config, args, step)
    V->>E: env.reset()
    loop Simulation
        V->>E: Process observations
        V->>V: Generate actions via ANN
        V->>E: env.step(actions)
        E->>V: Return obs, rewards, dones, infos
    end
```

Sources: [Forge.py:50-57](), [Forge.py:35-44]()

## Rendering and Visualization

Neural MMO supports visual rendering of simulations for debugging and demonstration purposes. When rendering is enabled, it automatically switches to local execution mode with a single core to ensure proper display.

The rendering system intercepts the normal execution flow and provides real-time visualization of the simulation state. This is particularly useful for:

- Debugging agent behaviors
- Demonstrating simulation dynamics
- Educational purposes
- Validating simulation correctness

```mermaid
flowchart TD
    CheckRender{"args.render == True"} 
    CheckRender -->|Yes| ForceLocal["Set local mode, 1 core"]
    CheckRender -->|No| NormalExec["Normal execution"]
    
    ForceLocal --> EnableRender["example.env.render()"]
    EnableRender --> RenderLoop["example.run() with visualization"]
    
    NormalExec --> StandardLoop["example.run()"]
```

Sources: [Forge.py:69-74]()

## Configuration Integration

The simulation runner integrates with the experiment configuration system to load predefined simulation parameters. The default configuration `testchaos128` is loaded from the experiments module, which provides a standardized set of parameters for testing and development.

For detailed information about configuring experiments and understanding the available configuration options, see [Experiment Configuration](#2.2). For understanding how the Trinity framework components (Pantheon, God, Sword) work together in the Native API, see [Trinity API](#7.1).

Sources: [Forge.py:5](), [Forge.py:62]()

---

# Page: Experiment Configuration

# Experiment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs.py](configs.py)
- [experiments.py](experiments.py)

</details>



## Purpose and Scope

This document covers the experiment configuration system in Neural MMO, which allows researchers to define and manage different experimental scenarios. The configuration system provides a flexible framework for controlling simulation parameters, defining experiment types, and organizing experimental runs. 

For information about running configured experiments, see [Running Simulations](#2.1). For details about the underlying core configuration system, see [Core Architecture](#3).

## Configuration System Overview

Neural MMO uses a hierarchical configuration system built on top of the core `Config` class. The experiment configuration layer adds research-specific parameters and experiment management capabilities.

### Configuration Hierarchy

```mermaid
graph TD
    Config["Config<br/>(Core Configuration)"] --> Experiment["Experiment<br/>(Base Experiment Config)"]
    Experiment --> Law["Law<br/>(Foraging Only)"]
    Experiment --> Chaos["Chaos<br/>(Foraging + Combat)"]
    
    Experiment --> |"Parameters"| ModelDir["MODELDIR<br/>Model Storage Path"]
    Experiment --> |"Parameters"| Hidden["HIDDEN<br/>Neural Network Size"]
    Experiment --> |"Parameters"| TestMode["TEST/LOAD/BEST<br/>Execution Modes"]
    
    Law --> |"Damage Override"| NoDamage["All damage = 0"]
    Chaos --> |"Damage Override"| FullDamage["Combat damage enabled"]
    Chaos --> |"Vampirism"| VampSystem["Resource stealing on damage"]
```

Sources: [configs.py:6-21](), [configs.py:23-31](), [configs.py:33-64]()

## Experiment Types

Neural MMO provides two primary experiment configurations that represent different research scenarios:

### Law Configuration

The `Law` experiment type focuses on peaceful foraging scenarios by disabling all combat damage.

| Feature | Setting | Purpose |
|---------|---------|---------|
| Combat Damage | Disabled (returns 0) | Eliminates violent interactions |
| Melee Damage | `MELEEDAMAGE = 0` | No close-range combat |
| Range Damage | `RANGEDAMAGE = 0` | No ranged combat |
| Mage Damage | `MAGEDAMAGE = 0` | No magical combat |

### Chaos Configuration

The `Chaos` experiment type enables full combat mechanics with vampirism effects that allow entities to steal resources from their targets.

| Feature | Setting | Purpose |
|---------|---------|---------|
| Combat Damage | Enabled | Full combat interactions |
| Range Attack Range | 2 tiles (`RANGERANGE = 2`) | Medium-distance attacks |
| Mage Attack Range | 3 tiles (`MAGERANGE = 3`) | Long-distance attacks |
| Vampirism | Enabled (`VAMPYR = 1`) | Resource stealing on damage |

#### Vampirism Mechanics

The `Chaos` configuration implements a vampirism system where attackers gain resources from their targets:

```mermaid
graph LR
    Attacker["Attacker Entity"] --> |"Deals damage"| Target["Target Entity"]
    Target --> |"Loses food/water"| ResourceLoss["Resource Depletion"]
    Attacker --> |"Gains food/water"| ResourceGain["Resource Acquisition"]
    VampFrac["VAMPYR fraction"] --> |"Controls transfer rate"| ResourceLoss
    VampFrac --> ResourceGain
```

Sources: [configs.py:39-50](), [configs.py:53-63]()

## Experiment Setup and Management

The experiment setup system in `experiments.py` provides a framework for creating and organizing experimental runs.

### Experiment Creation Workflow

```mermaid
graph TD
    UserSpec["User Specification<br/>(USER, prefix, settings)"] --> ExpLoop["Experiment Loop<br/>makeExps()"]
    ExpLoop --> |"For each config type"| CreateExp["makeExp()<br/>Create experiment instance"]
    
    CreateExp --> DirSetup["Directory Setup<br/>model/, train/, test/"]
    CreateExp --> ConfigInit["Configuration<br/>Initialize with parameters"]
    CreateExp --> ExpReg["Registration<br/>Add to exps dictionary"]
    
    ConfigParams["Configuration Parameters<br/>NENT, NPOP, MODELDIR"] --> ConfigInit
    
    subgraph "Directory Structure"
        RootDir["resource/exps/{name}/"]
        ModelDir["model/<br/>Trained models"]
        TrainDir["train/<br/>Training logs"]
        TestDir["test/<br/>Test results"]
        
        RootDir --> ModelDir
        RootDir --> TrainDir
        RootDir --> TestDir
    end
    
    DirSetup --> RootDir
```

Sources: [experiments.py:29-49](), [experiments.py:51-60]()

### Key Configuration Parameters

| Parameter | Type | Purpose | Example Values |
|-----------|------|---------|----------------|
| `NENT` | int | Number of entities in simulation | 128 |
| `NPOP` | int | Population size (NENT/16) | 8 |
| `MODELDIR` | str | Model storage directory | `resource/exps/law128/model/` |
| `SAMPLE` | bool | Enable sampling mode | `True`/`False` |
| `TEST` | bool | Enable test mode | `True`/`False` |
| `LOAD` | bool | Load existing models | `True`/`False` |
| `BEST` | bool | Use best model | `True`/`False` |

Sources: [experiments.py:29-47]()

## Core Configuration Parameters

The base `Experiment` class defines several important parameters that control simulation behavior:

### Neural Network Parameters

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `HIDDEN` | 32 | Hidden layer size for neural networks |
| `NATTN` | 2 | Number of attention heads |
| `NPOP` | 1 | Population size |

### Training Parameters

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `ENTROPY` | 0.01 | Entropy regularization coefficient |
| `SHAREINIT` | False | Share initial model weights |
| `AUTO_TARGET` | False | Enable automatic targeting |

### Execution Parameters

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `MODELDIR` | `'resource/logs/'` | Directory for model storage |
| `TEST` | False | Run in test mode |
| `LOAD` | False | Load existing models |
| `BEST` | False | Use best saved model |
| `SAMPLE` | False | Enable sampling during execution |

Sources: [configs.py:7-20]()

## Usage Examples

### Creating a Custom Experiment

To create a custom experiment configuration, extend the base `Experiment` class:

```python
class CustomExperiment(Experiment):
    def defaults(self):
        super().defaults()
        self.CUSTOM_PARAM = value
```

### Setting Up Experiment Runs

The experiment setup follows this pattern from [experiments.py:29-49]():

1. Define experiment parameters (`NENT`, `NPOP`)
2. Create directory structure
3. Initialize configuration object
4. Register in experiment dictionary

This system enables systematic exploration of different simulation scenarios while maintaining organized storage of models, training data, and test results.

Sources: [configs.py:1-64](), [experiments.py:1-61]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [forge/blade/core/__init__.py](forge/blade/core/__init__.py)
- [forge/blade/core/config.py](forge/blade/core/config.py)
- [forge/blade/core/env.py](forge/blade/core/env.py)

</details>



This document covers the fundamental simulation engine components that power Neural MMO. The core architecture consists of four primary systems: configuration management (`Config`), world representation (`Map` and `Tile`), environment state management (`Env`), and simulation orchestration (`Realm`). 

For detailed information about specific components, see [Environment System](#3.1), [World Representation](#3.2), and [Simulation Orchestration](#3.3). For entity management and behavior, see [Entity System](#4). For action processing, see [Action System](#5).

## Core Component Overview

Neural MMO's core architecture follows a modular design where each component has clearly defined responsibilities. The simulation engine is built around a tile-based world representation with centralized environment state management.

### Primary Components

| Component | Class | Purpose | Location |
|-----------|-------|---------|----------|
| Configuration | `Config` | Game parameters and constants | `forge/blade/core/config.py` |
| World Representation | `Map`, `Tile` | Spatial world structure | `forge/blade/core/map.py`, `forge/blade/core/tile.py` |
| Environment State | `Env` | Game state and systems management | `forge/blade/core/env.py` |
| Simulation Control | `VecEnvRealm`, `NativeRealm` | Orchestration and execution modes | `forge/blade/core/realm.py` |

**Core Architecture Diagram**

```mermaid
graph TD
    Config["Config<br/>Game Parameters"] --> Env["Env<br/>Environment Manager"]
    Config --> Map["Map<br/>World Structure"]
    
    Map --> Tile["Tile<br/>Individual Cells"]
    Map --> Env
    
    Env --> VecEnvRealm["VecEnvRealm<br/>External API Mode"]
    Env --> NativeRealm["NativeRealm<br/>AI Research Mode"]
    
    Env --> Exchange["systems.Exchange<br/>Market System"]
    Env --> StatTracker["lib.StatTracker<br/>Statistics"]
    
    subgraph "Core Module"
        Config
        Map
        Tile
        Env
    end
    
    subgraph "Orchestration"
        VecEnvRealm
        NativeRealm
    end
    
    subgraph "Supporting Systems"
        Exchange
        StatTracker
    end
```

Sources: [forge/blade/core/__init__.py:1-4](), [forge/blade/core/env.py:16-46]()

## Configuration System

The `Config` class serves as the central configuration hub for all simulation parameters. It provides default values for world dimensions, entity statistics, and game mechanics while supporting runtime customization.

### Key Configuration Parameters

**World Configuration**
- Map size: 62x62 tiles with 9-tile border (`SZ = 62`, `BORDER = 9`)
- Total dimensions: 71x71 (`R = C = SZ + BORDER`)
- Entity capacity: 256 entities (`NENT = 256`)

**Entity Statistics**
- Base health: 10 points (`HEALTH = 10`)
- Food/Water: 32 points each (`FOOD = WATER = 32`)
- Combat ranges: Melee (1), Range/Mage (4) tiles

**Configuration Architecture**

```mermaid
graph LR
    Config["Config.__init__()"] --> defaults["defaults()<br/>Set base parameters"]
    Config --> kwargs["kwargs<br/>Runtime overrides"]
    Config --> remote["remote flag<br/>Path adjustment"]
    
    defaults --> world_params["World Parameters<br/>SZ=62, BORDER=9<br/>R=C=71"]
    defaults --> entity_params["Entity Parameters<br/>HEALTH=10<br/>FOOD=WATER=32"]
    defaults --> combat_params["Combat Parameters<br/>MELEERANGE=1<br/>RANGERANGE=4"]
    
    Config --> SPAWN["SPAWN()<br/>Border spawn points"]
    Config --> damage_funcs["Damage Functions<br/>MELEEDAMAGE<br/>RANGEDAMAGE<br/>MAGEDAMAGE"]
```

Sources: [forge/blade/core/config.py:4-48]()

## Environment State Management

The `Env` class acts as the central environment manager, coordinating between the world representation, market systems, and statistics tracking. It provides the primary interface for world state queries and updates.

### Environment Components

**Core Systems Integration**
- World management through `core.Map` instance
- Market simulation via `systems.Exchange`
- Performance monitoring with benchmark timers
- Statistics collection through `lib.StatTracker`

**Environment Lifecycle**

```mermaid
graph TD
    init["Env.__init__(config, idx)"] --> load_map["core.Map(config, idx)<br/>Load world representation"]
    init --> setup_market["systems.Exchange()<br/>Initialize market"]
    init --> setup_stats["lib.StatTracker()<br/>Statistics tracking"]
    init --> setup_timers["Benchmark Timers<br/>Performance monitoring"]
    
    load_map --> world_state["World State<br/>self.env.shape<br/>self.spawn"]
    setup_market --> market_items["Market Setup<br/>rawfish.Sardine<br/>knife.Iron<br/>armor.Iron"]
    
    step_method["step(pcs, npcs)"] --> update_stats["stats.update()"]
    step_method --> increment_tick["self.tick += 1"]
    
    stim_method["stim(pos)"] --> get_padded["env.getPadded()<br/>Local stimulus"]
    graphics_method["graphicsData()"] --> return_state["return env, stats"]
```

Sources: [forge/blade/core/env.py:16-58]()

## Architectural Patterns

The core architecture employs several key design patterns that enable modularity and extensibility:

### Dependency Injection Pattern
Configuration is injected into all major components, allowing runtime customization without code modification. The `Config` object flows from initialization through the entire system hierarchy.

### Observer Pattern
The `Env` class coordinates multiple subsystems (market, statistics, timers) without tight coupling. Each subsystem can be updated independently through the central `step()` method.

### Factory Pattern
The core module acts as a factory through its `__init__.py` exports, providing clean access to primary components (`Env`, `Map`, `VecEnvRealm`, `NativeRealm`, `Tile`).

### Layered Architecture
- **Configuration Layer**: `Config` provides parameter management
- **World Layer**: `Map` and `Tile` handle spatial representation  
- **State Layer**: `Env` manages game state and systems
- **Orchestration Layer**: `Realm` classes control execution flow

**Component Dependencies**

```mermaid
graph BT
    Tile --> Map
    Config --> Map
    Config --> Env
    Map --> Env
    Env --> VecEnvRealm
    Env --> NativeRealm
    
    subgraph "Layer 1: Configuration"
        Config
    end
    
    subgraph "Layer 2: World Representation"
        Map
        Tile
    end
    
    subgraph "Layer 3: State Management"
        Env
    end
    
    subgraph "Layer 4: Orchestration"
        VecEnvRealm
        NativeRealm
    end
```

Sources: [forge/blade/core/__init__.py:1-4](), [forge/blade/core/env.py:17-22]()

This modular architecture enables Neural MMO to support both research-focused AI development and standard reinforcement learning interfaces while maintaining clear separation of concerns between world simulation, entity management, and orchestration systems.

---

# Page: Environment System

# Environment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [forge/blade/core/config.py](forge/blade/core/config.py)
- [forge/blade/core/env.py](forge/blade/core/env.py)

</details>



The Environment System serves as the central orchestrator for Neural MMO's game state management, world representation, and agent-environment interaction. This system encompasses the `Env` class that manages the simulation's core state, the market/exchange system, statistics tracking, and provides standardized interfaces for agent observations and actions.

For information about the underlying world representation (maps, tiles, spatial relationships), see [World Representation](#3.2). For details about how the Environment System integrates with simulation orchestration, see [Simulation Orchestration](#3.3).

## Environment System Architecture

The Environment System is built around the `Env` class, which acts as the primary interface between agents and the simulated world. It coordinates multiple subsystems including world state management, economic systems, and observation generation.

```mermaid
graph TD
    subgraph "Environment System Core"
        Env["Env"]
        Config["Config"]
        Map["core.Map"]
        Exchange["systems.Exchange"]
        StatTracker["lib.StatTracker"]
    end
    
    subgraph "External Interfaces"
        Agents["Agents (PCs/NPCs)"]
        Renderer["Graphics Renderer"]
        Realm["Realm Orchestrator"]
    end
    
    subgraph "Internal Components"
        Stimulus["stim()"]
        GraphicsData["graphicsData()"]
        Step["step()"]
        Timers["Benchmark Timers"]
    end
    
    Config --> Env
    Env --> Map
    Env --> Exchange
    Env --> StatTracker
    Env --> Timers
    
    Agents --> Stimulus
    Renderer --> GraphicsData
    Realm --> Step
    
    Stimulus --> Map
    Step --> StatTracker
    Step --> Exchange
    GraphicsData --> Map
    GraphicsData --> StatTracker
```

**Sources:** [forge/blade/core/env.py:1-59]()

## Core Environment Class

The `Env` class is initialized with a `Config` object and environment index, establishing the foundational components for the simulation environment.

### Environment Initialization

During initialization, the `Env` class sets up several critical subsystems:

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `core.Map` | World tile system | Loaded from config map files |
| `systems.Exchange` | Market/trading system | Pre-populated with items |
| `lib.StatTracker` | Performance metrics | Tracks agent statistics |
| Benchmark Timers | Performance monitoring | Multiple timer instances |

The environment establishes key parameters during initialization:

```mermaid
graph LR
    subgraph "Env Initialization"
        Init["__init__(config, idx)"]
        LoadMap["core.Map(config, idx)"]
        SetupMarket["systems.Exchange()"]
        SetupStats["lib.StatTracker()"]
        SetupTimers["Benchmark Timers"]
    end
    
    subgraph "Configuration Parameters"
        StimSize["stimSize = 3"]
        WorldDim["worldDim = 7"]
        Spawn["spawn = config.SPAWN"]
        Shape["shape = env.shape"]
    end
    
    Init --> LoadMap
    Init --> SetupMarket
    Init --> SetupStats
    Init --> SetupTimers
    
    Init --> StimSize
    Init --> WorldDim
    Init --> Spawn
    Init --> Shape
```

**Sources:** [forge/blade/core/env.py:17-46]()

### Market System Integration

The environment pre-configures a market system with specific items and pricing:

- **Sardine** (rawfish): 10 buy orders at price 30
- **Iron Knife**: 20 sell orders at price 50  
- **Iron Armor**: 1 buy order at price 500, 3 sell orders at price 700

**Sources:** [forge/blade/core/env.py:28-37]()

## Configuration System

The `Config` class defines fundamental parameters that govern environment behavior and agent capabilities.

### Core Configuration Parameters

| Parameter Category | Settings | Default Values |
|-------------------|----------|----------------|
| **World Dimensions** | `SZ`, `BORDER`, `R`, `C` | 62x62 map, 9-tile border |
| **Entity Limits** | `NENT`, `STIM` | 256 entities, 7 stimulus range |
| **Agent Stats** | `HEALTH`, `FOOD`, `WATER` | 10, 32, 32 respectively |
| **Combat Ranges** | `MELEERANGE`, `RANGERANGE`, `MAGERANGE` | 1, 4, 4 tiles |

### Spawn Point Generation

The configuration system provides dynamic spawn point generation through the `SPAWN()` method:

```mermaid
graph TD
    subgraph "Spawn Point Algorithm"
        Border["BORDER = 9"]
        Size["SZ = 62"]
        
        TopEdge["Top Edge: (border, border+i)"]
        LeftEdge["Left Edge: (border+i, border)"]
        BottomEdge["Bottom Edge: (R-1, border+i)"]
        RightEdge["Right Edge: (border+i, C-1)"]
        
        RandomSelect["Random Selection from Available Points"]
    end
    
    Border --> TopEdge
    Border --> LeftEdge
    Border --> BottomEdge
    Border --> RightEdge
    
    Size --> TopEdge
    Size --> LeftEdge
    Size --> BottomEdge
    Size --> RightEdge
    
    TopEdge --> RandomSelect
    LeftEdge --> RandomSelect
    BottomEdge --> RandomSelect
    RightEdge --> RandomSelect
```

**Sources:** [forge/blade/core/config.py:34-43]()

### Damage Formula Framework

The configuration system defines placeholder damage formulas for different combat types, returning 0 damage by default:

- `MELEEDAMAGE(ent, targ)`
- `RANGEDAMAGE(ent, targ)` 
- `MAGEDAMAGE(ent, targ)`

**Sources:** [forge/blade/core/config.py:44-48]()

## Environment Lifecycle

The environment operates through a step-based lifecycle that coordinates updates across all subsystems.

### Step Method Execution

The `step()` method serves as the primary update mechanism:

```mermaid
sequenceDiagram
    participant R as "Realm"
    participant E as "Env"
    participant S as "StatTracker"
    participant M as "Market"
    
    R->>E: "step(pcs, npcs)"
    E->>S: "update(pcs, npcs, market)"
    E->>E: "tick += 1"
    E-->>R: "Return"
```

The step process updates statistics for all player characters (`pcs`) and non-player characters (`npcs`), then increments the simulation tick counter.

**Sources:** [forge/blade/core/env.py:55-58]()

## Agent-Environment Interaction

The Environment System provides standardized interfaces for agent observation and rendering systems.

### Stimulus Generation

The `stim()` method generates localized observations for agents:

```mermaid
graph LR
    subgraph "Stimulus Generation"
        AgentPos["Agent Position"]
        StimSize["stimSize = 3"]
        WorldDim["worldDim = 7"]
        
        GetPadded["env.getPadded()"]
        TileIndex["tile.index"]
        NumpyInt8["np.int8 array"]
    end
    
    AgentPos --> GetPadded
    StimSize --> GetPadded
    GetPadded --> TileIndex
    TileIndex --> NumpyInt8
```

The stimulus provides a 7x7 grid (2*stimSize+1) centered on the agent's position, with tile indices converted to int8 format for efficient processing.

**Sources:** [forge/blade/core/env.py:47-49]()

### Graphics Data Interface

The `graphicsData()` method provides rendering systems with access to environment state and statistics:

```python
def graphicsData(self):
    return self.env, self.stats
```

This method returns both the map environment object and the statistics tracker for external visualization systems.

**Sources:** [forge/blade/core/env.py:51-53]()

## Performance Monitoring

The Environment System includes comprehensive performance monitoring through multiple benchmark timers:

- `envTimer`: Environment operation timing
- `entTimer`: Entity processing timing  
- `cpuTimer`: CPU usage tracking
- `handlerTimer`: Handler execution timing
- `statTimer`: Statistics update timing

**Sources:** [forge/blade/core/env.py:41-45]()

---

# Page: World Representation

# World Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [forge/blade/core/map.py](forge/blade/core/map.py)
- [forge/blade/core/tile.py](forge/blade/core/tile.py)

</details>



This document covers the tile-based world representation system in Neural MMO, focusing on how the spatial grid, resource management, and entity positioning work. For information about the simulation orchestration that coordinates world updates, see [Simulation Orchestration](#3.3). For details about how entities interact with the world, see [Base Entity Framework](#4.1).

## Overview

Neural MMO uses a tile-based world representation where the environment is divided into a 2D grid of discrete `Tile` objects managed by a `Map` class. Each tile can contain entities, resources, and has material properties that determine harvesting mechanics and visual representation.

### Tile-Based Grid Architecture

```mermaid
graph TD
    Map["`Map`<br/>forge/blade/core/map.py"] --> TileGrid["`tiles[r,c]`<br/>2D numpy array"]
    TileGrid --> Tile1["`Tile(r=0,c=0)`"]
    TileGrid --> Tile2["`Tile(r=0,c=1)`"]
    TileGrid --> TileN["`Tile(r=H,c=W)`"]
    
    Tile1 --> Material1["`mat: Material`<br/>Water/Grass/Stone"]
    Tile1 --> Entities1["`ents: dict`<br/>Entity IDs"]
    Tile1 --> Capacity1["`capacity: int`<br/>Resource count"]
    
    Material1 --> Respawn["`respawnProb`<br/>Resource regeneration"]
    Material1 --> DropTable["`dropTable`<br/>Harvest rewards"]
    
    UpdateList["`updateList: set`<br/>Tiles needing updates"] --> Tile1
    UpdateList --> Tile2
```

Sources: [forge/blade/core/map.py:1-70](), [forge/blade/core/tile.py:1-48]()

## Map Class Architecture

The `Map` class serves as the primary interface for world representation and spatial operations. It loads world data from TMX files and manages the tile grid throughout simulation.

### Map Initialization and Loading

```mermaid
graph LR
    Config["`config`<br/>Map parameters"] --> MapInit["`Map.__init__`<br/>line 21"]
    TMXFile["`TMX file`<br/>config.ROOT + idx + .suffix"] --> LoadTiled["`loadTiled`<br/>line 7"]
    
    LoadTiled --> PyTMX["`pytmx.TiledMap`<br/>External library"]
    PyTMX --> TileData["`layer.tiles()`<br/>Texture data"]
    TileData --> MaterialEnum["`enums.Material`<br/>Tile types"]
    
    MaterialEnum --> TileCreation["`core.Tile`<br/>Object creation"]
    TileCreation --> TileGrid["`tiles[h,w]`<br/>2D array"]
    
    MapInit --> UpdateList["`updateList: set`<br/>Change tracking"]
    MapInit --> NCounts["`nCounts`<br/>Population size"]
```

Sources: [forge/blade/core/map.py:21-24](), [forge/blade/core/map.py:7-18](), [forge/blade/core/map.py:65-69]()

The map loading process extracts texture information from TMX files and creates corresponding `Tile` objects with appropriate `Material` types. Each tile is initialized with position coordinates and population tracking arrays.

## Tile Class Details

Individual `Tile` objects represent discrete world cells and manage local state including entity occupancy, resource capacity, and material properties.

### Tile State Management

| Property | Type | Purpose |
|----------|------|---------|
| `r, c` | int | Grid coordinates |
| `mat` | Material | Base material type |
| `state` | Material | Current visual state |
| `ents` | dict | Entity ID → Entity mapping |
| `capacity` | int | Current resource count |
| `counts` | np.array | Per-population counters |

Sources: [forge/blade/core/tile.py:6-13]()

### Tile Entity Management

```mermaid
graph TB
    EntityOps["`Tile Entity Operations`"]
    EntityOps --> AddEnt["`addEnt(entID, ent)`<br/>line 19"]
    EntityOps --> DelEnt["`delEnt(entID)`<br/>line 23"]
    EntityOps --> NEnts["`nEnts property`<br/>line 15"]
    
    AddEnt --> Assert1["`assert entID not in ents`<br/>Duplicate check"]
    DelEnt --> Assert2["`assert entID in ents`<br/>Existence check"]
    
    EntDict["`ents: dict`<br/>entID → entity"] --> AddEnt
    EntDict --> DelEnt
    NEnts --> EntDict
```

Sources: [forge/blade/core/tile.py:15-25]()

## Spatial Operations

The `Map` class provides several methods for spatial queries and coordinate-based operations essential for entity perception and movement.

### Spatial Query Methods

```mermaid
graph TD
    SpatialOps["`Map Spatial Operations`"]
    
    SpatialOps --> Stim["`stim(pos, rng)`<br/>line 40"]
    SpatialOps --> GetPadded["`getPadded(mat, pos, sz)`<br/>line 47"]
    SpatialOps --> InBounds["`utils.inBounds(r, c, size)`<br/>Boundary check"]
    
    Stim --> StimLogic["`Extract tiles[rt:rb, cl:cr]`<br/>Direct slice"]
    GetPadded --> PaddedLogic["`Zero-padded extraction`<br/>Safe bounds"]
    
    EntityPos["`Entity position (r, c)`"] --> Stim
    EntityPos --> GetPadded
    
    BoundsCheck["`Boundary validation`"] --> GetPadded
    BoundsCheck --> InBounds
```

Sources: [forge/blade/core/map.py:40-44](), [forge/blade/core/map.py:47-58]()

The `stim` method extracts a square region of tiles around a position for entity perception, while `getPadded` provides bounds-safe extraction with zero-padding for out-of-bounds areas.

## Resource Management and Regeneration

Tiles implement resource harvesting and regeneration mechanics that drive the economic aspects of the simulation.

### Resource Lifecycle

```mermaid
graph LR
    FullCapacity["`static = True`<br/>capacity == mat.capacity"] --> Harvest["`harvest()`<br/>line 40"]
    Harvest --> CapacityCheck{"`capacity > 0?`"}
    
    CapacityCheck -->|Yes| Decrement["`capacity -= 1`<br/>line 45"]
    CapacityCheck -->|No| HarvestFail["`return False`<br/>line 42"]
    
    Decrement --> StateCheck{"`capacity <= 1?`"}
    StateCheck -->|Yes| Degrade["`state = mat.degen()`<br/>line 44"]
    StateCheck -->|No| Success["`return True`"]
    Degrade --> Success
    
    UpdateStep["`step()`<br/>line 27"] --> RespawnCheck{"`rand() < respawnProb?`"}
    RespawnCheck -->|Yes| Respawn["`capacity += 1`<br/>line 30"]
    RespawnCheck -->|No| NoRespawn["`No change`"]
    
    Respawn --> StaticCheck{"`static?`"}
    StaticCheck -->|Yes| ResetState["`state = mat`<br/>line 33"]
```

Sources: [forge/blade/core/tile.py:27-47]()

### Update System Integration

The `Map` maintains an `updateList` set that tracks tiles requiring step updates, optimizing performance by only processing tiles with state changes.

```mermaid
graph TB
    MapStep["`Map.step()`<br/>line 33"] --> UpdateLoop["`for e in updateList.copy()`"]
    
    UpdateLoop --> StaticCheck{"`e.static?`"}
    StaticCheck -->|Yes| RemoveUpdate["`updateList.remove(e)`<br/>line 36"]
    StaticCheck -->|No| TileStep["`e.step()`<br/>line 38"]
    
    HarvestCall["`harvest(r, c)`<br/>line 26"] --> AddUpdate["`updateList.add(tiles[r,c])`<br/>line 27"]
    HarvestCall --> TileHarvest["`tiles[r,c].harvest()`<br/>line 28"]
    
    AddUpdate --> UpdateLoop
```

Sources: [forge/blade/core/map.py:26-38]()

## State Serialization

The map provides methods to extract numerical representations of the world state for neural network processing and visualization.

### Array Extraction Methods

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `inds()` | np.array | 2D array of tile state indices |
| `np()` | np.array | Flattened then reshaped state array |

Sources: [forge/blade/core/map.py:30-31](), [forge/blade/core/map.py:60-63]()

The `np()` method creates a numpy array representation by extracting `state.index` values from all tiles, enabling efficient batch processing for AI agents and rendering systems.

---

# Page: Simulation Orchestration

# Simulation Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [forge/blade/core/realm.py](forge/blade/core/realm.py)

</details>



## Purpose and Scope

The simulation orchestration system coordinates the execution of Neural MMO simulations through the `Realm` framework. This system manages the interaction between environments, entities, and decision-making components, providing two distinct execution modes for different use cases. For details about the underlying environment state management, see [Environment System](#3.1). For information about entity management and lifecycle, see [Entity System](#4).

The realm system serves as the central coordinator that:
- Manages entity spawning and lifecycle
- Orchestrates simulation stepping across multiple components
- Provides different execution modes for AI research vs external control
- Coordinates between world state, entity actions, and decision-making systems

## Realm Architecture Overview

The realm system is built around a base `Realm` class with two specialized implementations for different execution paradigms.

### Core Realm Components

```mermaid
graph TB
    subgraph "Base Realm Framework"
        Realm["Realm<br/>(Base Class)"]
        ActionArgs["ActionArgs<br/>(Action Container)"]
    end
    
    subgraph "Specialized Implementations"
        NativeRealm["NativeRealm<br/>(AI-Driven Execution)"]
        VecEnvRealm["VecEnvRealm<br/>(External Decision Mode)"]
    end
    
    subgraph "Trinity Integration"
        TrinityGod["trinity.god<br/>(Entity Management)"]
        TrinitySword["trinity.sword<br/>(Decision Making)"]
    end
    
    subgraph "Core Dependencies"
        CoreEnv["core.Env<br/>(Environment Manager)"]
        EntityPlayer["entity.Player<br/>(Player Entities)"]
    end
    
    Realm --> NativeRealm
    Realm --> VecEnvRealm
    
    NativeRealm --> TrinityGod
    NativeRealm --> TrinitySword
    VecEnvRealm --> TrinityGod
    
    Realm --> CoreEnv
    Realm --> EntityPlayer
    Realm --> ActionArgs
```

**Realm Base Class Functionality**
- Manages the world environment and entity collection (`desciples`)
- Provides common spawning and culling operations
- Handles world stepping and environment updates
- Generates client data for visualization and analysis

Sources: [forge/blade/core/realm.py:17-79]()

### Execution Modes

The realm system provides two distinct execution modes through specialized subclasses:

| Mode | Class | Purpose | Decision Source |
|------|-------|---------|----------------|
| Native | `NativeRealm` | AI research with integrated neural networks | Trinity sword component |
| VecEnv | `VecEnvRealm` | External control for RL frameworks | External decisions via pickle |

## NativeRealm: AI-Driven Execution

`NativeRealm` provides fully integrated AI execution where decisions are made by neural networks through the Trinity framework.

```mermaid
graph TD
    subgraph "NativeRealm Execution Flow"
        Initialize["__init__<br/>Setup trinity components"]
        RunLoop["run()<br/>Main execution loop"]
        Step["step()<br/>Single simulation step"]
        
        subgraph "Step Components"
            Spawn["spawn()<br/>Create new entities"]
            StepEnv["stepEnv()<br/>Update environment"]
            StepEnts["stepEnts()<br/>Process entity actions"]
            StepWorld["stepWorld()<br/>Apply world changes"]
        end
        
        subgraph "Entity Processing"
            EntityStep["ent.step()<br/>Entity lifecycle"]
            Postmortem["postmortem()<br/>Handle death"]
            GetStim["getStim()<br/>Get observations"]
            SwordDecide["sword.decide()<br/>AI decision"]
            EntityAct["ent.act()<br/>Execute action"]
        end
    end
    
    Initialize --> RunLoop
    RunLoop --> Step
    Step --> Spawn
    Spawn --> StepEnv
    StepEnv --> StepEnts
    StepEnts --> StepWorld
    
    StepEnts --> EntityStep
    EntityStep --> Postmortem
    Postmortem --> GetStim
    GetStim --> SwordDecide
    SwordDecide --> EntityAct
```

**Key NativeRealm Features:**
- Integrates `trinity.god` for entity spawning and management [forge/blade/core/realm.py:84]()
- Uses `trinity.sword` for AI decision-making [forge/blade/core/realm.py:85]()
- Automatically collects rollouts for dead entities [forge/blade/core/realm.py:109]()
- Provides sword update mechanisms for distributed training [forge/blade/core/realm.py:119-131]()

Sources: [forge/blade/core/realm.py:81-135]()

## VecEnvRealm: External Decision Mode

`VecEnvRealm` accepts external decisions and is designed for integration with standard RL frameworks that provide their own decision-making logic.

```mermaid
graph TD
    subgraph "VecEnvRealm Execution Flow"
        ExternalDecisions["External Decisions<br/>(pickled input)"]
        StepMethod["step(decisions)<br/>Process external actions"]
        
        subgraph "Step Processing"
            UnpickleDecisions["pickle.loads(decisions)<br/>Deserialize input"]
            StepEntsExt["stepEnts(decisions)<br/>Apply external decisions"]
            StepWorldExt["stepWorld()<br/>Update world state"]
            SpawnExt["spawn()<br/>Create entities"]
            StepEnvExt["stepEnv()<br/>Update environment"]
        end
        
        subgraph "Output Generation"
            CollectStims["Collect stimuli for all entities"]
            GenerateRewards["Generate rewards (fixed to 1)"]
            PickleOutput["pickle.dumps(output)<br/>Serialize response"]
        end
    end
    
    ExternalDecisions --> StepMethod
    StepMethod --> UnpickleDecisions
    UnpickleDecisions --> StepEntsExt
    StepEntsExt --> StepWorldExt
    StepWorldExt --> SpawnExt
    SpawnExt --> StepEnvExt
    StepEnvExt --> CollectStims
    CollectStims --> GenerateRewards
    GenerateRewards --> PickleOutput
```

**VecEnvRealm Decision Format:**
Each decision tuple contains: `(entID, action, arguments, val)` [forge/blade/core/realm.py:146]()

**Key VecEnvRealm Features:**
- Accepts pickled decision tuples from external sources [forge/blade/core/realm.py:165]()
- Provides standard RL interface with stimuli, rewards, and dones [forge/blade/core/realm.py:171-176]()
- Simplified postmortem handling without rollout collection [forge/blade/core/realm.py:157-162]()
- Reset functionality for episode-based training [forge/blade/core/realm.py:178-181]()

Sources: [forge/blade/core/realm.py:137-182]()

## Simulation Stepping Lifecycle

Both realm types follow a common stepping pattern with different decision-making approaches:

### Common Stepping Operations

| Step | Method | Purpose |
|------|--------|---------|
| 1. Spawn | `spawn()` | Create new entities up to `NENT` limit |
| 2. Environment | `stepEnv()` | Update environment state and tiles |
| 3. Entities | `stepEnts()` | Process entity decisions and actions |
| 4. World | `stepWorld()` | Apply world physics and interactions |

### Entity Action Processing

```mermaid
graph LR
    subgraph "Action Processing Pipeline"
        ActionArgs["ActionArgs<br/>(action, args)"]
        EntityMove["ent.move<br/>(movement action)"]
        EntityAttack["ent.attack<br/>(combat action)"]
        
        subgraph "Action Components"
            MoveAction["move action"]
            MoveArgs["moveArgs"]
            AttackAction["attack action"]
            AttackArgs["attackArgs[0]"]
        end
    end
    
    ActionArgs --> EntityMove
    ActionArgs --> EntityAttack
    
    MoveAction --> EntityMove
    MoveArgs --> EntityMove
    AttackAction --> EntityAttack
    AttackArgs --> EntityAttack
```

The `stepEnt()` method processes actions by creating `ActionArgs` containers for movement and attack actions [forge/blade/core/realm.py:70-76]().

Sources: [forge/blade/core/realm.py:62-78]()

## Entity Lifecycle Management

### Spawning Process

Entities are spawned through the integrated god component:
1. Check entity count against `config.NENT` limit [forge/blade/core/realm.py:43-44]()
2. Request spawn from god component [forge/blade/core/realm.py:46]()
3. Create `entity.Player` instance [forge/blade/core/realm.py:47]()
4. Register entity in tile system [forge/blade/core/realm.py:50-52]()

### Death and Culling

The `cullDead()` method handles entity removal:
1. Remove entity from tile system [forge/blade/core/realm.py:58]()
2. Notify god component for cleanup [forge/blade/core/realm.py:59]()
3. Remove from realm's entity collection [forge/blade/core/realm.py:60]()

The `postmortem()` method determines entity death status based on `ent.alive` and `ent.kill` flags [forge/blade/core/realm.py:106]().

Sources: [forge/blade/core/realm.py:42-61](), [forge/blade/core/realm.py:104-111]()

## Integration with Other Systems

### Environment Integration

The realm maintains references to both the full environment (`self.world`) and the numpy representation (`self.env`) for efficient access [forge/blade/core/realm.py:24](), [forge/blade/core/realm.py:68]().

### Trinity Framework Integration

- **God Component**: Manages entity spawning, tagging, and population control
- **Sword Component**: Provides neural network decision-making and rollout collection
- **ANN Integration**: The sword's neural networks can access world state for visualization [forge/blade/core/realm.py:86]()

### Client Data Generation

The `clientData()` method generates pickled data for visualization systems containing:
- Environment state
- Entity packets for all active entities  
- Neural network visualization values (if available)

Sources: [forge/blade/core/realm.py:31-40]()

## Ray Distribution

Both specialized realm classes use the `@ray.remote` decorator, enabling distributed execution across multiple processes or machines [forge/blade/core/realm.py:80](), [forge/blade/core/realm.py:136]().

Sources: [forge/blade/core/realm.py:80-136]()

---

# Page: Entity System

# Entity System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [forge/blade/entity/__init__.py](forge/blade/entity/__init__.py)
- [forge/blade/entity/entity.py](forge/blade/entity/entity.py)

</details>



The Entity System manages all autonomous agents in Neural MMO, providing the foundational framework for both player characters controlled by AI agents and non-player characters with scripted behaviors. This system defines the common interface and lifecycle management for all entities that can act within the simulation world.

For detailed implementation of the base entity framework, see [Base Entity Framework](#4.1). For player-specific functionality and AI integration, see [Player Characters](#4.2). For NPC behaviors and scripted agents, see [Non-Player Characters](#4.3).

## Entity Hierarchy and Types

The Entity System follows a class-based hierarchy where all agents inherit from a common `Entity` base class. This design ensures consistent behavior patterns while allowing specialization for different agent types.

### Entity Class Structure

```mermaid
classDiagram
    class Entity {
        +pos: tuple
        +alive: bool
        +skills: Skills
        +entityIndex: int
        +health: int
        +lastAttacker: Entity
        +act(world)
        +decide(stimuli)
        +death()
        +registerHit(attacker, dmg)
        +remove(ent)
        +isAlive() bool
        +isPC: bool
    }
    
    class Player {
        +isPC: bool
        +stats: PlayerStats
        +decide(stimuli)
        +act(world)
    }
    
    class NPC {
        +isPC: bool
        +ai_behavior()
        +drop_table()
    }
    
    Entity <|-- Player
    Entity <|-- NPC
    
    Entity --> Skills
    Entity --> DropTable
```

**Sources:** [forge/blade/entity/entity.py:6-38](), [forge/blade/entity/__init__.py:1-3]()

## Core Entity Functionality

All entities share fundamental capabilities managed through the base `Entity` class. These include position tracking, health management, combat interactions, and skill progression.

### Entity Lifecycle and State Management

```mermaid
stateDiagram-v2
    [*] --> Spawned: "Entity.__init__(pos)"
    Spawned --> Active: "Initialize stats and skills"
    Active --> Acting: "act(world) called each tick"
    Acting --> DecisionMaking: "decide(stimuli) for player entities"
    DecisionMaking --> Acting: "Action selected"
    Acting --> TakingDamage: "registerHit(attacker, dmg)"
    TakingDamage --> Active: "health > 0"
    TakingDamage --> Dead: "health <= 0"
    Active --> Dead: "Other death conditions"
    Dead --> Removed: "death() cleanup"
    Removed --> [*]: "remove(ent) from world"
```

The entity lifecycle is managed through several key methods defined in the base class:

- **Initialization**: Entities are created with a position and default state [forge/blade/entity/entity.py:7-14]()
- **Action Processing**: The `act(world)` method is called each simulation tick [forge/blade/entity/entity.py:15-16]()
- **Decision Making**: The `decide(stimuli)` method handles agent decision logic [forge/blade/entity/entity.py:18-19]()
- **Combat Response**: The `registerHit(attacker, dmg)` method processes damage and tracks attackers [forge/blade/entity/entity.py:24-26]()
- **Death Handling**: The `death()` and `remove(ent)` methods manage entity cleanup [forge/blade/entity/entity.py:21-22](), [forge/blade/entity/entity.py:28-31]()

**Sources:** [forge/blade/entity/entity.py:15-33]()

## Integration with Core Systems

The Entity System serves as the primary interface between autonomous agents and the Neural MMO world systems. Entities interact with multiple subsystems to create emergent behaviors.

### Entity System Integration Map

```mermaid
graph TD
    Entity["Entity"] --> Skills["skill.Skills"]
    Entity --> DropTable["droptable system"]
    Entity --> ActionSystem["action system"]
    
    Player["Player"] --> AIDecision["AI Decision Making"]
    Player --> PlayerStats["Player Statistics"]
    
    NPC["NPC"] --> ScriptedAI["Scripted AI Behaviors"]
    NPC --> MobDrops["Mob Drop Tables"]
    
    Environment["Environment/Realm"] --> EntitySpawning["Entity Spawning"]
    Environment --> EntityUpdates["Entity Updates"]
    Environment --> EntityRemoval["Entity Removal"]
    
    EntitySpawning --> Entity
    EntityUpdates --> Entity
    EntityRemoval --> Entity
    
    Entity --> WorldInteraction["World Tile Updates"]
    Entity --> CombatSystem["Combat Resolution"]
    Entity --> ItemSystem["Item Interactions"]
```

### Key Integration Points

**Skills Integration**: Each entity maintains a `Skills` object that tracks progression and capabilities [forge/blade/entity/entity.py:10](). This connects entities to the skill system for stat management and ability unlocking.

**Action System**: Entities interface with the action system through the `act(world)` method, which processes selected actions and applies their effects to the world state.

**Combat System**: The `registerHit(attacker, dmg)` method provides the interface for combat damage application, tracking the last attacker for attribution systems [forge/blade/entity/entity.py:24-26]().

**World State**: Entities maintain their position and can remove themselves from the world grid through the `remove(ent)` method [forge/blade/entity/entity.py:28-31]().

**Sources:** [forge/blade/entity/entity.py:3-4](), [forge/blade/entity/entity.py:10](), [forge/blade/entity/entity.py:24-31]()

## Entity Types and Specialization

The Entity System supports different agent types through inheritance and the `isPC` property, which distinguishes between player characters and non-player characters.

### Player vs NPC Distinction

| Entity Type | `isPC` Value | Purpose | Control Method |
|-------------|-------------|---------|----------------|
| Player Character | `True` | AI-controlled agents for research | Neural networks, external APIs |
| Non-Player Character | `False` | Scripted entities for environment | Built-in AI behaviors |

The base `Entity` class returns `False` for the `isPC` property [forge/blade/entity/entity.py:36-37](), which is overridden in specialized classes to identify entity types.

**Sources:** [forge/blade/entity/entity.py:35-37]()

---

# Page: Base Entity Framework

# Base Entity Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [forge/blade/entity/__init__.py](forge/blade/entity/__init__.py)
- [forge/blade/entity/entity.py](forge/blade/entity/entity.py)

</details>



This document covers the foundational `Entity` base class that serves as the parent class for all agents in Neural MMO. The Entity framework provides core functionality including position management, health systems, skill integration, and lifecycle hooks that are shared across all entity types in the simulation.

For information about specific entity implementations like Player characters, see [Player Characters](#4.2). For Non-Player Character implementations, see [Non-Player Characters](#4.3).

## Entity Class Architecture

The `Entity` class in [forge/blade/entity/entity.py:6-38]() serves as the abstract base class for all agents in the Neural MMO simulation. It defines the core interface and shared functionality that both Player and NPC entities inherit.

### Entity Class Structure

```mermaid
classDiagram
    class Entity {
        +pos: tuple
        +alive: bool
        +skills: Skills
        +entityIndex: int
        +health: int
        +lastAttacker: Entity
        +__init__(pos)
        +act(world)
        +decide(stimuli)
        +death()
        +registerHit(attacker, dmg)
        +remove(ent)
        +isAlive() bool
        +isPC() bool
    }
    
    class Skills {
        <<from skill system>>
    }
    
    class Player {
        +isPC() bool
    }
    
    class NPC {
        +act(world)
        +death()
    }
    
    Entity --> Skills : "composition"
    Entity <|-- Player : "inheritance"
    Entity <|-- NPC : "inheritance"
```

**Sources:** [forge/blade/entity/entity.py:6-38](), [forge/blade/entity/__init__.py:1-3]()

## Core Entity Attributes

The Entity base class manages several fundamental attributes that define an agent's state in the simulation:

| Attribute | Type | Purpose | Default Value |
|-----------|------|---------|---------------|
| `pos` | tuple | World position coordinates (row, col) | Constructor parameter |
| `alive` | bool | Entity lifecycle state | `True` |
| `health` | int | Current health points | `-1` |
| `entityIndex` | int | Unique entity identifier | `0` |
| `lastAttacker` | Entity | Reference to last attacking entity | `None` |
| `skills` | Skills | Skill system integration | `skill.Skills()` |

**Sources:** [forge/blade/entity/entity.py:7-13]()

### Position Management

Entity position is stored as a tuple representing coordinates in the tile-based world grid. The `pos` attribute is set during initialization and used throughout the simulation for spatial operations:

```python
# From entity.py constructor
def __init__(self, pos):
    self.pos = pos
```

The `remove` method [forge/blade/entity/entity.py:28-30]() demonstrates how position is used to clear the entity from the world grid:

```python
def remove(self, ent):
    r, c = self.pos
    ent[r, c] = 0
```

**Sources:** [forge/blade/entity/entity.py:7-8](), [forge/blade/entity/entity.py:28-30]()

## Health and Combat Integration

The Entity class provides a basic health system that integrates with the combat mechanics:

### Health Management

```mermaid
stateDiagram-v2
    [*] --> Alive: "health > 0"
    Alive --> Damaged: "registerHit()"
    Damaged --> Alive: "health > 0"
    Damaged --> Dead: "health <= 0"
    Dead --> [*]: "death()"
```

The `registerHit` method [forge/blade/entity/entity.py:24-26]() handles incoming damage and tracks the attacker:

```python
def registerHit(self, attacker, dmg):
    self.lastAttacker = attacker
    self.health -= dmg
```

The `isAlive` method [forge/blade/entity/entity.py:32-33]() provides a standardized way to check entity vitality:

```python
def isAlive(self):
    return self.health > 0
```

**Sources:** [forge/blade/entity/entity.py:24-26](), [forge/blade/entity/entity.py:32-33]()

## Lifecycle and Decision-Making Hooks

The Entity class defines several abstract methods that subclasses must implement to provide specific behaviors:

### Abstract Method Interface

```mermaid
flowchart TD
    Entity["Entity Base Class"]
    
    act["act(world)"]
    decide["decide(stimuli)"] 
    death["death()"]
    
    Entity --> act
    Entity --> decide
    Entity --> death
    
    act --> PlayerAct["Player Implementation"]
    act --> NPCAct["NPC Implementation"]
    
    decide --> PlayerDecide["Player Decision Logic"]
    decide --> NPCDecide["NPC AI Logic"]
    
    death --> PlayerDeath["Player Death Handling"]
    death --> NPCDeath["NPC Drop Tables"]
```

### Method Signatures

| Method | Parameters | Purpose | Implementation |
|--------|------------|---------|----------------|
| `act(world)` | `world`: Environment state | Perform entity actions in world | Subclass override |
| `decide(stimuli)` | `stimuli`: Input observations | Make decisions based on observations | Subclass override |
| `death()` | None | Handle entity death/cleanup | Subclass override |

All three methods have empty implementations in the base class [forge/blade/entity/entity.py:15-22](), requiring subclasses to provide concrete behavior.

**Sources:** [forge/blade/entity/entity.py:15-22]()

## Entity Type Identification

The Entity class provides a type identification system through the `isPC` property:

```python
@property
def isPC(self):
    return False
```

This property allows the simulation to distinguish between Player Characters (PCs) and Non-Player Characters (NPCs). The base implementation returns `False`, with Player subclasses overriding to return `True`.

**Sources:** [forge/blade/entity/entity.py:35-37]()

## System Integration

The Entity class integrates with several other Neural MMO systems:

### Skills System Integration

Each entity contains a `Skills` object [forge/blade/entity/entity.py:10]() that manages the entity's abilities and progression. This integration is established through the import [forge/blade/entity/entity.py:4]() and initialization in the constructor.

### Action System Integration

The Entity class imports the action system [forge/blade/entity/entity.py:3](), enabling entities to perform actions in the world. The specific action implementations are handled by subclasses through the `act` method.

### Drop Table System

The droptable system [forge/blade/entity/entity.py:4]() is imported but used primarily by NPC subclasses to handle item drops upon death.

**Sources:** [forge/blade/entity/entity.py:3-4](), [forge/blade/entity/entity.py:10]()

---

# Page: Player Characters

# Player Characters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [forge/blade/entity/player.py](forge/blade/entity/player.py)

</details>



Player Characters represent the primary controllable entities in Neural MMO simulations. They are autonomous agents that can move through the world, make decisions, engage in combat, forage for resources, and interact with the environment. Players maintain vital statistics, have decision-making capabilities through AI systems, and follow a structured lifecycle within the simulation.

For information about the base Entity framework that Players inherit from, see [Base Entity Framework](#4.1). For details about Non-Player Characters (NPCs), see [Non-Player Characters](#4.3).

## Player Class Structure

The `Player` class in [forge/blade/entity/player.py]() serves as the core implementation for player characters. Players are built around a stats-based system with three vital resources: health, food, and water.

### Stats System

Players use a `Stat` helper class to manage their vital statistics:

```mermaid
classDiagram
    class Stat {
        -_val: int
        -_max: int
        +increment(amt)
        +decrement(amt)
        +center()
        +val: property
        +max: property
        +packet()
    }
    
    class Player {
        -_health: Stat
        -_food: Stat
        -_water: Stat
        -_pos: tuple
        -_entID: int
        -_timeAlive: int
        -_damage: int
        -_freeze: int
        -_immune: bool
        +step(world)
        +act(world, actions, arguments, val)
        +decide(packets)
        +forage(world)
        +updateStats()
        +applyDamage(damage)
    }
    
    Player --> Stat : "health, food, water"
```

**Sources:** [forge/blade/entity/player.py:6-29](), [forge/blade/entity/player.py:42-44]()

### Player Properties and Access Control

The Player class implements a sophisticated property access system using the `public` set to control which attributes can be accessed externally:

| Property | Type | Description |
|----------|------|-------------|
| `pos` | tuple | Current position (R, C) |
| `lastPos` | tuple | Previous position |
| `health` | Stat | Health points |
| `food` | Stat | Food level |
| `water` | Stat | Water level |
| `entID` | int | Unique entity identifier |
| `name` | str | Player name (Neural_<entID>) |
| `timeAlive` | int | Ticks since spawn |
| `damage` | int | Last damage taken |
| `freeze` | int | Freeze duration |
| `immune` | bool | Immunity status |

**Sources:** [forge/blade/entity/player.py:32-33](), [forge/blade/entity/player.py:65-73]()

## Player Lifecycle

Players follow a structured lifecycle from spawning through death, with each simulation tick involving multiple phases:

```mermaid
graph TD
    A["Player.__init__()"] --> B["Spawn at config.SPAWN()"]
    B --> C["Initialize Stats"]
    C --> D["Set Immunity (15 ticks)"]
    D --> E["Simulation Loop"]
    
    E --> F["step(world)"]
    F --> G["Check Alive Status"]
    G --> H{Alive?}
    H -->|No| Z["Skip Processing"]
    H -->|Yes| I["updateCounts(world)"]
    I --> J["lavaKill(world)"]
    J --> K{In Lava?}
    K -->|Yes| Z
    K -->|No| L["forage(world)"]
    L --> M["updateStats()"]
    M --> N["Update timeAlive"]
    N --> O["updateImmune()"]
    
    E --> P["act(world, actions, arguments, val)"]
    P --> Q["mapAttack()"]
    Q --> R["Execute Actions"]
    R --> S["Update lastPos"]
    
    O --> E
    S --> E
    Z --> T["Player Death/Removal"]
```

**Sources:** [forge/blade/entity/player.py:35-61](), [forge/blade/entity/player.py:144-156](), [forge/blade/entity/player.py:157-165]()

## Vital Statistics Management

Player survival depends on managing three interconnected vital statistics:

### Stats Interaction System

```mermaid
graph TB
    subgraph "Resource Management"
        Food["food Stat"]
        Water["water Stat"] 
        Health["health Stat"]
    end
    
    subgraph "World Interactions"
        Forest["Forest Tiles"]
        WaterTiles["Adjacent Water"]
        Lava["Lava Tiles"]
    end
    
    subgraph "Stat Updates"
        Regen["Health Regeneration"]
        Decay["Resource Decay"]
        Death["Health Loss"]
    end
    
    Forest -->|"harvest()"| Food
    WaterTiles -->|"adjacentMats()"| Water
    
    Food -->|"decrement(1/tick)"| Decay
    Water -->|"decrement(1/tick)"| Decay
    
    Food -->|"<= 0"| Death
    Water -->|"<= 0"| Death
    Death --> Health
    
    Food -->|"> max/2"| Regen
    Water -->|"> max/2"| Regen
    Regen --> Health
    
    Lava -->|"instant"| Death
```

**Sources:** [forge/blade/entity/player.py:94-103](), [forge/blade/entity/player.py:110-122](), [forge/blade/entity/player.py:104-108]()

### Foraging and Resource Collection

Players automatically forage for resources when positioned on appropriate tiles:

- **Food**: Collected from Forest tiles via `world.env.harvest(r, c)` - grants +5 food
- **Water**: Collected when adjacent to Water tiles - grants +5 water  
- **Health Regeneration**: Occurs when both food and water are above half maximum

**Sources:** [forge/blade/entity/player.py:94-103]()

## Combat and Damage System

Players can engage in combat and take damage from various sources:

### Damage Application

```mermaid
graph LR
    subgraph "Damage Sources"
        Combat["Combat Actions"]
        Environment["Environmental"]
    end
    
    subgraph "Damage Processing"
        Immunity["Check immunity"]
        Apply["applyDamage()"]
        Health["Health Reduction"]
    end
    
    subgraph "Immunity System"
        Spawn["Spawn Immunity"]
        Timer["15 Tick Timer"]
        Vulnerable["Becomes Vulnerable"]
    end
    
    Combat --> Immunity
    Environment --> Immunity
    Immunity -->|"!immune"| Apply
    Apply --> Health
    
    Spawn --> Timer
    Timer --> Vulnerable
```

The immunity system protects newly spawned players for 15 ticks to prevent spawn camping:

**Sources:** [forge/blade/entity/player.py:175-179](), [forge/blade/entity/player.py:170-172](), [forge/blade/entity/player.py:60]()

### Attack Mapping

Players track their attack patterns in a 7x7 grid around their position, recording different attack types:

- **Melee**: Index 0
- **Range**: Index 1  
- **Mage**: Index 2

**Sources:** [forge/blade/entity/player.py:127-142]()

## Decision Making and AI Integration

Players make decisions through the `decide()` method, which interfaces with AI systems:

```mermaid
graph LR
    A["Player.decide(packets)"] --> B["self.cpu.decide()"]
    B --> C["AI System Processing"]
    C --> D["Return (action, args)"]
    D --> E["Action Execution"]
    
    F["World State Packets"] --> A
    G["Player State"] --> B
```

The decision-making process is isolated to prevent cheating - players only receive stimuli through the packets parameter and cannot directly access world state.

**Sources:** [forge/blade/entity/player.py:88-92]()

## Data Serialization

Players provide their state through the `packet()` method, which serializes all public properties and current actions:

```python
# Returns dictionary with all public properties
# Special handling for Stat objects and attack actions
```

The packet system ensures consistent data access patterns and supports network communication and logging systems.

**Sources:** [forge/blade/entity/player.py:75-86]()

## Integration with World Systems

Players interact with multiple world systems:

- **Tile System**: Position tracking and tile counting via `updateCounts()`
- **Environment**: Resource harvesting and environmental hazards
- **Action System**: Movement, combat, and interaction execution
- **AI Framework**: Decision making through CPU interfaces

**Sources:** [forge/blade/entity/player.py:123-126](), [forge/blade/entity/player.py:157-165]()

---

# Page: Non-Player Characters

# Non-Player Characters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [forge/blade/entity/npc/__init__.py](forge/blade/entity/npc/__init__.py)
- [forge/blade/entity/npc/mobs.py](forge/blade/entity/npc/mobs.py)
- [forge/blade/entity/npc/npc.py](forge/blade/entity/npc/npc.py)

</details>



This document covers the Non-Player Character (NPC) system in Neural MMO, including NPC behavior types, AI decision-making, and specific mob implementations. NPCs are computer-controlled entities that populate the game world and provide interaction opportunities for player characters. For information about player-controlled entities, see [Player Characters](#4.2). For the broader entity framework that both NPCs and Players inherit from, see [Base Entity Framework](#4.1).

## NPC System Overview

The NPC system provides autonomous agents with predefined behaviors that operate independently in the game world. Unlike players, NPCs have direct access to world state for decision-making and follow scripted behavior patterns rather than learning algorithms.

## NPC Class Hierarchy

NPCs inherit from the base `Entity` class and extend it with autonomous behavior capabilities. The system uses a hierarchical approach to define different behavioral patterns.

### NPC Class Hierarchy Diagram

```mermaid
graph TD
    Entity["Entity<br/>(Base Class)"]
    NPC["NPC<br/>(forge.blade.entity.npc.npc)"]
    Passive["Passive<br/>(Wander Behavior)"]
    PassiveAggressive["PassiveAggressive<br/>(Rage System)"]
    Chicken["Chicken<br/>(mobs.py)"]
    Goblin["Goblin<br/>(mobs.py)"]
    
    Entity --> NPC
    NPC --> Passive
    NPC --> PassiveAggressive
    Passive --> Chicken
    PassiveAggressive --> Goblin
```

Sources: [forge/blade/entity/npc/npc.py:7-53](), [forge/blade/entity/npc/mobs.py:10-47]()

## Base NPC Functionality

The base `NPC` class extends `Entity` with autonomous behavior capabilities and drop mechanics.

### Core NPC Features

| Feature | Purpose | Implementation |
|---------|---------|----------------|
| `expOnKill` | Experience reward for defeating NPC | [forge/blade/entity/npc/npc.py:10]() |
| `drops` | Items dropped when killed | [forge/blade/entity/npc/npc.py:11]() |
| `act()` | Direct world interaction method | [forge/blade/entity/npc/npc.py:14-19]() |
| `decide()` | AI decision-making method | Implemented by subclasses |
| `yieldDrops()` | Transfer drops to killer | [forge/blade/entity/npc/npc.py:21-22]() |

### NPC Action Processing

```mermaid
graph LR
    act["act(world)"] --> decide["decide(world)"]
    decide --> action["action, args"]
    action --> execute["action(world, self, *args)"]
    execute --> lastAction["self.lastAction = action"]
```

Sources: [forge/blade/entity/npc/npc.py:14-19]()

## NPC Behavior Types

The system defines distinct behavioral patterns through inheritance from the base `NPC` class.

### Passive NPCs

Passive NPCs wander randomly and ignore attacks from other entities.

```python
# Behavior: Random movement, no combat response
class Passive(NPC):
    def decide(self, env):
        return Actions.move4(), EmptyArgs
```

**Characteristics:**
- Wander aimlessly using `Actions.move4()`
- No aggressive behavior
- Ignore incoming attacks

Sources: [forge/blade/entity/npc/npc.py:24-30]()

### PassiveAggressive NPCs

PassiveAggressive NPCs become hostile when attacked, using a rage timer system.

```python
# Behavior: Peaceful until attacked, then aggressive for limited time
class PassiveAggressive(NPC):
    def __init__(self, pos, rageTime=5):
        self.rageClock = AI.RageClock(0)
        self.rageTime = rageTime
```

**Rage System Mechanics:**
- Default rage duration: 5 ticks
- Activates `RageClock` when hit via `registerHit()`
- Switches between wandering and search-and-destroy behavior
- Targets `Enums.Entity.NEURAL` entities (players)

Sources: [forge/blade/entity/npc/npc.py:33-51]()

## Specific Mob Implementations

The system includes concrete NPC implementations with unique stats, behaviors, and drop tables.

### Chicken (Passive Mob)

```mermaid
graph TD
    ChickenStats["Chicken Stats<br/>index: 2<br/>maxHealth: 5<br/>expOnKill: 10"]
    ChickenDrops["Drop Table<br/>RawMeat.Chicken (100%)<br/>RawMeat.Chicken (50%)"]
    ChickenAI["AI Behavior<br/>AI.randomOnTurf()<br/>Material.GRASS"]
    
    ChickenStats --> ChickenDrops
    ChickenStats --> ChickenAI
```

**Chicken Properties:**
- Health: 5 HP
- Experience reward: 10 XP
- Habitat: Grass tiles (`Material.GRASS`)
- Guaranteed raw meat drop + 50% chance for additional meat

Sources: [forge/blade/entity/npc/mobs.py:10-24]()

### Goblin (PassiveAggressive Mob)

```mermaid
graph TD
    GoblinStats["Goblin Stats<br/>index: 3<br/>maxHealth: 15<br/>expOnKill: 50<br/>searchRange: 5"]
    GoblinSkills["Combat Skills<br/>melee.exp: Level 5<br/>defense.exp: Level 5"]
    GoblinDrops["Drop Table<br/>RawMeat.Goblin (100%)<br/>Gold 1-100 (50%)<br/>Sword.Copper (20%)"]
    GoblinAI["AI Behavior<br/>AI.randomOnTurf()<br/>Material.FOREST"]
    
    GoblinStats --> GoblinSkills
    GoblinStats --> GoblinDrops
    GoblinStats --> GoblinAI
```

**Goblin Properties:**
- Health: 15 HP
- Experience reward: 50 XP
- Combat skills: Level 5 melee and defense
- Habitat: Forest tiles (`Material.FOREST`)
- Multiple drop types including weapons and gold

Sources: [forge/blade/entity/npc/mobs.py:26-46]()

## NPC AI Decision Making

NPCs use the AI module to make autonomous decisions based on their behavior type and environment state.

### AI Behavior Functions

| Function | Purpose | Used By |
|----------|---------|---------|
| `AI.randomOnTurf()` | Random movement on specific terrain | Chicken, Goblin |
| `AI.searchAndDestroy()` | Aggressive targeting behavior | PassiveAggressive (rage mode) |
| `AI.turfSearchAndDestroy()` | Terrain-specific aggression | Goblin (commented out) |

### NPC Decision Flow

```mermaid
graph TD
    WorldState["world<br/>(Environment State)"]
    NPCDecide["npc.decide(world)"]
    AIFunction["AI.randomOnTurf()<br/>AI.searchAndDestroy()"]
    ActionArgs["action, args"]
    Execution["action(world, self, *args)"]
    
    WorldState --> NPCDecide
    NPCDecide --> AIFunction
    AIFunction --> ActionArgs
    ActionArgs --> Execution
```

Sources: [forge/blade/entity/npc/npc.py:14-19](), [forge/blade/entity/npc/mobs.py:21-46]()

## Drop System Integration

NPCs integrate with the item system through drop tables that determine loot distribution when killed.

### Drop Table Configuration

```python
# Example drop configuration from Goblin
self.drops.add(RawMeat.Goblin, 1)           # 100% chance, 1 item
self.drops.add(Item.Gold, DropTable.Range(1, 100), 0.5)  # 50% chance, 1-100 gold
self.drops.add(Sword.Copper, 1, 0.2)        # 20% chance, 1 sword
```

**Drop Mechanics:**
- Drops transferred to `lastAttacker` via `yieldDrops()`
- Supports quantity ranges and probability chances
- Integration with item system for equipment and consumables

Sources: [forge/blade/entity/npc/npc.py:21-22](), [forge/blade/entity/npc/mobs.py:18-19,37-39]()

## Integration with Core Systems

NPCs integrate with several core Neural MMO systems:

- **Entity System**: Inherit from base `Entity` class for position, health, and skills
- **Action System**: Use action framework for movement and combat
- **Item System**: Drop items through `DropTable` integration
- **AI Module**: Leverage AI functions for autonomous behavior
- **Environment**: Receive world state for decision-making

This integration allows NPCs to function as autonomous agents that enrich the multi-agent environment while providing interaction opportunities for player characters.

Sources: [forge/blade/entity/npc/npc.py:1-53](), [forge/blade/entity/npc/mobs.py:1-48]()

---

# Page: Action System

# Action System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [forge/blade/action/action.py](forge/blade/action/action.py)
- [forge/blade/action/tree.py](forge/blade/action/tree.py)

</details>



The Action System defines how entities perform actions within the Neural MMO simulation world. This system provides a hierarchical framework for organizing all possible entity behaviors, from basic movement and combat to complex economic interactions and skill-based activities. 

For detailed information about the action hierarchy and argument handling, see [Action Framework](#5.1). For specific action implementations and their mechanics, see [Action Implementation](#5.2).

## System Architecture

The Action System is built around two core components: action class definitions that specify available behaviors, and an action tree structure that organizes these actions hierarchically with parameterized arguments.

### Action System Structure

```mermaid
graph TB
    subgraph "Action Definitions"
        ActionPy["action.py<br/>Action Classes"]
        Pass["Pass"]
        Move["Move"] 
        Attack["Attack"]
        Melee["Melee"]
        Range["Range"]
        Mage["Mage"]
        Exchange["Exchange"]
        Buy["Buy"]
        Sell["Sell"]
    end
    
    subgraph "Action Tree Framework"
        TreePy["tree.py<br/>Action Tree System"]
        ActionTree["ActionTree"]
        ActionNode["ActionNode"]
        ActionLeaf["ActionLeaf"]
    end
    
    subgraph "Argument System"
        Args["Args"]
        SetArgs["SetArgs"]
        DiscreteArgs["DiscreteArgs"]
        EmptyArgs["EmptyArgs"]
    end
    
    ActionPy --> Pass
    ActionPy --> Move
    ActionPy --> Attack
    Attack --> Melee
    Attack --> Range
    Attack --> Mage
    ActionPy --> Exchange
    Exchange --> Buy
    Exchange --> Sell
    
    TreePy --> ActionTree
    TreePy --> ActionNode
    TreePy --> ActionLeaf
    TreePy --> Args
    Args --> SetArgs
    Args --> DiscreteArgs
    Args --> EmptyArgs
    
    ActionTree --> ActionNode
    ActionNode --> ActionLeaf
    ActionLeaf --> Args
```

Sources: [forge/blade/action/action.py:1-57](), [forge/blade/action/tree.py:1-71]()

## Action Categories

The action system organizes entity behaviors into several distinct categories, each serving different aspects of gameplay and simulation.

| Category | Actions | Purpose |
|----------|---------|---------|
| Basic | `Pass`, `Move` | Fundamental entity behaviors |
| Combat | `Attack`, `Melee`, `Range`, `Mage` | Player vs player and PvE combat |
| Skills | `Skill`, `Harvest`, `Fish`, `Mine` | Resource gathering and skill progression |
| Crafting | `Process`, `Cook`, `Smith` | Item creation and enhancement |
| Economy | `Exchange`, `Buy`, `Sell`, `CancelOffer` | Market interactions |
| Social | `Message`, `Reproduce` | Communication and population dynamics |

Sources: [forge/blade/action/action.py:1-57]()

### Action Hierarchy

The action classes follow an inheritance structure where specialized actions extend base action types:

```mermaid
graph TD
    Attack["Attack<br/>Base Combat Action"]
    Melee["Melee<br/>Close Combat"]
    Range["Range<br/>Ranged Combat"] 
    Mage["Mage<br/>Magic Combat"]
    
    Exchange["Exchange<br/>Base Market Action"]
    Buy["Buy<br/>Purchase Items"]
    Sell["Sell<br/>List Items"]
    CancelOffer["CancelOffer<br/>Remove Listings"]
    
    Attack --> Melee
    Attack --> Range
    Attack --> Mage
    
    Exchange --> Buy
    Exchange --> Sell
    Exchange --> CancelOffer
```

Sources: [forge/blade/action/action.py:10-20](), [forge/blade/action/action.py:43-53]()

## Action Tree Framework

The `ActionTree` class provides the runtime structure for organizing and selecting actions for entities. It manages the hierarchical relationships between actions and their required arguments.

### ActionTree Components

```mermaid
graph LR
    subgraph "Tree Structure"
        ActionTree["ActionTree<br/>Main Controller"]
        ActionNode["ActionNode<br/>Branch Nodes"]
        ActionLeaf["ActionLeaf<br/>Executable Actions"]
    end
    
    subgraph "Tree Methods"
        Edges["edges()<br/>Get Available Actions"]
        Flat["flat()<br/>Flatten to Action-Arg Pairs"]
        Rand["rand()<br/>Random Action Selection"]
    end
    
    subgraph "Entity Integration"
        World["world<br/>Game State"]
        Entity["entity<br/>Acting Entity"]
        Root["root<br/>Action Root Node"]
    end
    
    ActionTree --> ActionNode
    ActionNode --> ActionLeaf
    ActionTree --> Edges
    ActionTree --> Flat
    ActionTree --> Rand
    ActionTree --> World
    ActionTree --> Entity
    ActionTree --> Root
```

Sources: [forge/blade/action/tree.py:41-71]()

## Argument System

Actions in Neural MMO are parameterized through a flexible argument system that supports different types of action parameters.

### Argument Types

| Argument Type | Properties | Use Case |
|---------------|------------|----------|
| `Args` | Base argument class | Simple parameter passing |
| `SetArgs` | Collection of values | Multiple target selection |
| `DiscreteArgs` | Discrete choice set | Categorical selections |
| `EmptyArgs` | No parameters | Actions requiring no input |

The argument system provides type checking and validation through boolean flags:

```mermaid
graph TD
    Args["Args<br/>Base Class"]
    Properties["isEmpty: False<br/>isSet: False<br/>isDiscrete: False"]
    
    SetArgs["SetArgs<br/>Collection Type"]
    SetProperties["isSet: True<br/>setValue: set()<br/>add(), toList(), empty"]
    
    DiscreteArgs["DiscreteArgs<br/>Choice Type"] 
    DiscreteProperties["isDiscrete: True<br/>Inherits from SetArgs"]
    
    EmptyArgs["EmptyArgs<br/>No Parameters"]
    EmptyProperties["isEmpty: True<br/>Used for parameterless actions"]
    
    Args --> Properties
    SetArgs --> SetProperties
    DiscreteArgs --> DiscreteProperties
    EmptyArgs --> EmptyProperties
```

Sources: [forge/blade/action/tree.py:10-40]()

## Action Execution Flow

Entities interact with the action system through the `ActionTree` which provides available actions based on current world state and entity capabilities.

### Action Selection Process

```mermaid
sequenceDiagram
    participant Entity
    participant ActionTree
    participant ActionNode
    participant ActionLeaf
    participant World
    
    Entity->>ActionTree: Request available actions
    ActionTree->>ActionNode: edges(world, entity)
    ActionNode->>World: Check action availability
    ActionNode->>ActionTree: Return valid actions
    ActionTree->>ActionLeaf: Get action arguments
    ActionLeaf->>Entity: Return action-argument pairs
    Entity->>ActionLeaf: Execute selected action
    ActionLeaf->>World: Apply action effects
```

The `ActionTree` class provides several methods for action selection:
- `flat()`: Returns all valid action-argument combinations as a flattened list
- `rand()`: Selects a random valid action-argument pair
- `actionArgPair()`: Validates and formats the selected action and arguments

Sources: [forge/blade/action/tree.py:50-70]()

## Integration with Game Systems

The Action System serves as the interface between entity decision-making and world state changes. Actions are executed through the `ActionLeaf.__call__()` method which receives world state, the acting entity, and any required arguments.

This system integrates with:
- **Entity System**: Entities use `ActionTree` to determine available actions
- **World Representation**: Actions modify tile-based world state  
- **Item System**: Actions like `Buy`, `Sell`, and crafting actions interact with items
- **Combat System**: `Attack` subclasses implement different combat mechanics

Sources: [forge/blade/action/tree.py:5-9](), [forge/blade/action/tree.py:41-44]()

---

# Page: Action Framework

# Action Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [forge/blade/action/action.py](forge/blade/action/action.py)
- [forge/blade/action/tree.py](forge/blade/action/tree.py)

</details>



This document covers the foundational action system in Neural MMO, including the hierarchical organization of actions, the argument framework, and the action selection mechanism. The action framework provides the structural foundation for how entities interact with the world through a tree-based system of available actions and their parameters.

For detailed information about specific action implementations and mechanics, see [Action Implementation](#5.2).

## Action Class Hierarchy

Neural MMO organizes all possible entity actions into a class-based hierarchy that defines both the structure and inheritance relationships between different action types.

### Core Action Classes

The base action classes are defined in [forge/blade/action/action.py:1-57]() and establish the fundamental categories of actions available to entities:

| Action Category | Base Class | Subclasses | Purpose |
|-----------------|------------|------------|---------|
| Basic Actions | `Pass` | None | No-operation action |
| Movement | `Move` | None | Entity positioning |
| Combat | `Attack` | `Melee`, `Range`, `Mage` | Damage dealing |
| Skills | `Skill` | `Harvest`, `Fish`, `Mine`, `Process`, `Cook`, `Smith` | Resource gathering and crafting |
| Economy | `Exchange` | `Buy`, `Sell`, `CancelOffer` | Market interactions |
| Social | `Message` | None | Communication |
| Lifecycle | `Reproduce` | None | Entity spawning |

```mermaid
graph TD
    Pass["Pass"]
    Move["Move"]
    Attack["Attack"]
    Skill["Skill"]
    Exchange["Exchange"]
    Message["Message"]
    Reproduce["Reproduce"]
    
    Attack --> Melee["Melee"]
    Attack --> Range["Range"]
    Attack --> Mage["Mage"]
    
    Skill --> Harvest["Harvest"]
    Skill --> Fish["Fish"]
    Skill --> Mine["Mine"]
    Skill --> Process["Process"]
    Skill --> Cook["Cook"]
    Skill --> Smith["Smith"]
    
    Exchange --> Buy["Buy"]
    Exchange --> Sell["Sell"]
    Exchange --> CancelOffer["CancelOffer"]
```

**Action Class Inheritance Structure**

Sources: [forge/blade/action/action.py:1-57]()

## ActionTree System

The `ActionTree` class provides the runtime mechanism for managing available actions and their execution context for each entity.

### ActionTree Architecture

```mermaid
graph TD
    ActionTree["ActionTree"]
    ActionNode["ActionNode"]
    ActionLeaf["ActionLeaf"]
    
    ActionTree --> |"contains"| ActionNode
    ActionNode --> |"inheritance"| ActionLeaf
    
    ActionTree --> |"properties"| world["world"]
    ActionTree --> |"properties"| entity["entity"]
    ActionTree --> |"properties"| root["root"]
    ActionTree --> |"properties"| args["args"]
    
    ActionNode --> |"method"| edges["edges(world, entity)"]
    ActionLeaf --> |"method"| call["__call__(world, entity, *args)"]
    
    ActionTree --> |"methods"| flat["flat()"]
    ActionTree --> |"methods"| actions["actions()"]
    ActionTree --> |"methods"| rand["rand()"]
    ActionTree --> |"methods"| actionArgPair["actionArgPair()"]
```

**ActionTree Component Relationships**

The `ActionTree` class [forge/blade/action/tree.py:41-70]() serves as the primary interface for action management:

- **Initialization**: Takes `world`, `entity`, and `rootVersion` parameters to establish the action context
- **Action Discovery**: The `actions()` method retrieves available actions via `root.edges(None, None)`
- **Flattening**: The `flat()` method creates a list of `(action, args)` tuples for all possible action-argument combinations
- **Random Selection**: The `rand()` method provides random action selection from the flattened action space

### Node Types

The system uses two primary node types defined in [forge/blade/action/tree.py:1-9]():

- **ActionNode**: Base class with `edges(world, entity)` method for traversing the action hierarchy
- **ActionLeaf**: Executable action class with `__call__(world, entity, *args)` method for action execution

Sources: [forge/blade/action/tree.py:1-70]()

## Argument Framework

The action system uses a sophisticated argument typing system to handle different parameter requirements for actions.

### Argument Type Hierarchy

```mermaid
graph TD
    Args["Args"]
    
    Args --> Arg["Arg"]
    Args --> SetArgs["SetArgs"]
    Args --> EmptyArgs["EmptyArgs"]
    
    SetArgs --> DiscreteArgs["DiscreteArgs"]
    
    Args --> |"properties"| isEmpty["isEmpty = False"]
    Args --> |"properties"| isSet["isSet = False"]
    Args --> |"properties"| isDiscrete["isDiscrete = False"]
    
    SetArgs --> |"properties"| isSetTrue["isSet = True"]
    SetArgs --> |"methods"| setValue["setValue = set()"]
    SetArgs --> |"methods"| add["add(value)"]
    SetArgs --> |"methods"| toList["toList()"]
    
    DiscreteArgs --> |"properties"| isDiscreteTrue["isDiscrete = True"]
    
    EmptyArgs --> |"properties"| isEmptyTrue["isEmpty = True"]
```

**Argument Type System Architecture**

### Argument Classes

The argument framework [forge/blade/action/tree.py:10-39]() provides several specialized argument types:

| Class | Properties | Methods | Use Case |
|-------|------------|---------|----------|
| `Args` | `isEmpty=False`, `isSet=False`, `isDiscrete=False` | `__init__(value=None)` | Base argument type |
| `Arg` | Inherits from `Args` | Inherits from `Args` | Simple single-value arguments |
| `SetArgs` | `isSet=True` | `add(value)`, `toList()`, `empty` | Multiple value arguments |
| `DiscreteArgs` | `isDiscrete=True` | Inherits from `SetArgs` | Finite choice arguments |
| `EmptyArgs` | `isEmpty=True` | None | Actions requiring no parameters |

### Argument Processing

The `ActionLeaf.__call__` method [forge/blade/action/tree.py:6-8]() handles argument processing by checking for `EmptyArgs` type and converting to an empty list when necessary.

Sources: [forge/blade/action/tree.py:10-39]()

## Action Selection Process

The action framework provides multiple mechanisms for selecting and executing actions within the simulation environment.

### Selection Methods

The `ActionTree` class offers several approaches to action selection:

1. **Flat Selection**: `flat()` method returns all possible `(action, args)` combinations
2. **Random Selection**: `rand()` method provides uniform random selection from available actions
3. **Direct Action Access**: `actions()` method returns available action classes
4. **Structured Selection**: `actionArgPair()` method formats selected actions for execution

### Execution Flow

```mermaid
graph LR
    Entity["Entity"] --> ActionTree["ActionTree(world, entity, rootVersion)"]
    ActionTree --> Discovery["Action Discovery"]
    Discovery --> Available["Available Actions"]
    Available --> Selection["Action Selection"]
    Selection --> Validation["Argument Validation"]
    Validation --> Execution["ActionLeaf.__call__()"]
    Execution --> WorldUpdate["World State Update"]
    
    subgraph "Selection Mechanisms"
        Random["rand()"]
        Manual["Direct Selection"]
        AI["AI Decision"]
    end
    
    Selection --> Random
    Selection --> Manual
    Selection --> AI
```

**Action Selection and Execution Pipeline**

The action selection process follows this sequence:

1. **Tree Initialization**: `ActionTree` constructor establishes the action context for a specific entity
2. **Action Discovery**: The `edges()` method on the root node discovers available actions based on current world and entity state
3. **Selection**: Various selection mechanisms choose an action and its arguments
4. **Validation**: The argument system ensures parameter compatibility
5. **Execution**: The selected `ActionLeaf` executes via its `__call__` method
6. **State Update**: The world and entity states update based on action effects

Sources: [forge/blade/action/tree.py:41-70]()

---

# Page: Action Implementation

# Action Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [forge/blade/action/v2.py](forge/blade/action/v2.py)

</details>



This document covers the concrete implementation of action types in Neural MMO, including movement mechanics, combat systems, and action execution details. This focuses on the specific behavior and mechanics of individual actions rather than the abstract action framework. For information about the action hierarchy and selection system, see [Action Framework](#5.1).

## Purpose and Scope

The action implementation defines how entities actually perform actions in the world, including movement validation, combat damage calculation, target selection, and special effects like freezing. The system implements three primary action categories: movement (`Move`), combat actions (`Melee`, `Range`, `Mage`), and passive actions (`Pass`).

## Core Action Types

The following diagram shows the concrete action classes and their relationships:

**Action Implementation Class Hierarchy**
```mermaid
graph TD
    ActionV2["ActionV2<br/>Base Action Interface"]
    
    Pass["Pass<br/>No-operation Action<br/>Priority: 0"]
    Move["Move<br/>Movement Action<br/>Priority: 1"]
    Attack["Attack<br/>Base Combat Action"]
    
    Melee["Melee<br/>Close Combat<br/>Priority: 2<br/>Range: MELEERANGE"]
    Range["Range<br/>Ranged Combat<br/>Priority: 2<br/>Range: RANGERANGE"] 
    Mage["Mage<br/>Magic Combat<br/>Priority: 2<br/>Range: MAGERANGE<br/>Effect: Freeze"]
    
    ActionV2 --> Pass
    ActionV2 --> Move
    ActionV2 --> Attack
    
    Attack --> Melee
    Attack --> Range
    Attack --> Mage
```

Sources: [forge/blade/action/v2.py:15-127]()

## Movement Implementation

The `Move` action handles entity positioning and world navigation. Movement validation includes boundary checking, tile passability, and freeze status verification.

| Validation Check | Implementation | Location |
|-----------------|----------------|----------|
| Tile Passability | `world.env.tiles[rNew, cNew].state.index in enums.IMPASSIBLE` | [forge/blade/action/v2.py:38]() |
| World Boundaries | `utils.inBounds(rNew, cNew, world.shape)` | [forge/blade/action/v2.py:40]() |
| Freeze Status | `entity.freeze > 0` | [forge/blade/action/v2.py:42]() |

**Movement Execution Flow**
```mermaid
flowchart TD
    Start["Move.call(world, entity, rDelta, cDelta)"]
    CalcPos["Calculate new position<br/>rNew = r + rDelta<br/>cNew = c + cDelta"]
    CheckPass{{"Check tile passability<br/>tiles[rNew, cNew].state.index"}}
    CheckBounds{{"Check world bounds<br/>utils.inBounds(rNew, cNew)"}}
    CheckFreeze{{"Check freeze status<br/>entity.freeze > 0"}}
    UpdatePos["Update entity position<br/>entity._pos = rNew, cNew"]
    RemoveOld["Remove from old tile<br/>tiles[r, c].delEnt(entID)"]
    AddNew["Add to new tile<br/>tiles[r, c].addEnt(entID, entity)"]
    End["Movement complete"]
    Return["Return (no movement)"]
    
    Start --> CalcPos
    CalcPos --> CheckPass
    CheckPass -->|"IMPASSIBLE"| Return
    CheckPass -->|"Passable"| CheckBounds
    CheckBounds -->|"Out of bounds"| Return
    CheckBounds -->|"In bounds"| CheckFreeze
    CheckFreeze -->|"Frozen"| Return
    CheckFreeze -->|"Not frozen"| UpdatePos
    UpdatePos --> RemoveOld
    RemoveOld --> AddNew
    AddNew --> End
```

The movement system provides five directional options: stay in place `(0, 0)`, and four cardinal directions `(0, 1)`, `(1, 0)`, `(0, -1)`, `(-1, 0)`.

Sources: [forge/blade/action/v2.py:33-64]()

## Combat Implementation

Combat actions share a common base implementation through the `Attack` class, with specialized damage calculation and effects for each combat type.

### Target Selection and Range

The `Attack.inRange` method identifies valid targets within attack range using L1 distance calculation:

```mermaid
graph LR
    Stim["stim[r, c]<br/>Local view centered on entity"]
    Range["Range N<br/>Attack range parameter"]
    Search["Search grid<br/>R-N to R+N+1<br/>C-N to C+N+1"]
    Collect["Collect entities<br/>stim[r, c].ents.values()"]
    Return["Return target list"]
    
    Stim --> Search
    Range --> Search
    Search --> Collect
    Collect --> Return
```

Sources: [forge/blade/action/v2.py:67-77]()

### Combat Types and Mechanics

| Combat Type | Range Config | Damage Function | Special Effect |
|------------|--------------|-----------------|----------------|
| `Melee` | `MELEERANGE` | `MELEEDAMAGE` | None |
| `Range` | `RANGERANGE` | `RANGEDAMAGE` | None |
| `Mage` | `MAGERANGE` | `MAGEDAMAGE` | Freeze target for 3 ticks |

**Combat Execution Flow**
```mermaid
flowchart TD
    Start["Combat action call"]
    SelfCheck{{"Self-targeting check<br/>entity.entID == targ.entID"}}
    CalcDamage["Calculate damage<br/>damage = damageF(entity, targ)"]
    ValidateDamage["Assert damage is integer"]
    CheckFreeze{{"Freeze effect?<br/>(Mage action)"}}
    ApplyFreeze["Apply freeze<br/>targ._freeze = 3"]
    Complete["Combat complete"]
    ClearAttack["Clear attack target<br/>entity._attack = None"]
    
    Start --> SelfCheck
    SelfCheck -->|"Self-target"| ClearAttack
    SelfCheck -->|"Valid target"| CalcDamage
    CalcDamage --> ValidateDamage
    ValidateDamage --> CheckFreeze
    CheckFreeze -->|"No freeze"| Complete
    CheckFreeze -->|"Freeze + damage > 0"| ApplyFreeze
    ApplyFreeze --> Complete
    ClearAttack --> Complete
```

Sources: [forge/blade/action/v2.py:84-127]()

## Action Argument System

Actions use an argument generation system to provide valid options for entity decision-making. Each action class implements an `args` method that returns available choices.

### Argument Structure

The `Arg` class defines argument properties:

| Property | Type | Description |
|----------|------|-------------|
| `val` | Any | Argument value |
| `discrete` | Boolean | Whether argument is discrete |
| `min` | Integer | Minimum value (-1 default) |
| `max` | Integer | Maximum value (1 default) |
| `n` | Integer | Number of options (`max - min + 1`) |

**Action Argument Generation**
```mermaid
graph TD
    Entity["Entity requesting action"]
    Stim["stim<br/>Local environment view"]
    Config["config<br/>Game configuration"]
    
    PassArgs["Pass.args()<br/>Returns: [()]"]
    MoveArgs["Move.args()<br/>Returns: 5 direction tuples"]
    AttackArgs["Attack.args()<br/>Returns: [Melee, Range, Mage]"]
    
    MeleeTargets["Melee.args()<br/>Attack.inRange(entity, stim, MELEERANGE)"]
    RangeTargets["Range.args()<br/>Attack.inRange(entity, stim, RANGERANGE)"]
    MageTargets["Mage.args()<br/>Attack.inRange(entity, stim, MAGERANGE)"]
    
    Entity --> PassArgs
    Entity --> MoveArgs
    Entity --> AttackArgs
    
    AttackArgs --> MeleeTargets
    AttackArgs --> RangeTargets
    AttackArgs --> MageTargets
    
    Stim --> MeleeTargets
    Stim --> RangeTargets
    Stim --> MageTargets
    
    Config --> MeleeTargets
    Config --> RangeTargets
    Config --> MageTargets
```

Sources: [forge/blade/action/v2.py:6-14](), [forge/blade/action/v2.py:26-27](), [forge/blade/action/v2.py:54-60](), [forge/blade/action/v2.py:98-127]()

## Action Priority System

Actions are executed based on priority values, with lower numbers indicating higher priority:

- **Priority 0**: `Pass` action (highest priority)
- **Priority 1**: `Move` action  
- **Priority 2**: Combat actions (`Melee`, `Range`, `Mage`)

This priority system ensures that passive actions are processed first, followed by movement, and finally combat actions.

Sources: [forge/blade/action/v2.py:20](), [forge/blade/action/v2.py:34](), [forge/blade/action/v2.py:103](), [forge/blade/action/v2.py:112](), [forge/blade/action/v2.py:121]()

---

# Page: Item System

# Item System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [forge/blade/item/__init__.py](forge/blade/item/__init__.py)
- [forge/blade/item/armor.py](forge/blade/item/armor.py)
- [forge/blade/item/food.py](forge/blade/item/food.py)

</details>



The Item System provides the equipment and consumable mechanics for Neural MMO, enabling entities to craft, equip, and use various items to enhance their capabilities. This system manages item creation, skill requirements, level gating, and the effects items provide to entities.

For information about specific item categories and their properties, see [Item Types and Properties](#6.1). For details on how items are dynamically loaded and integrated with the skill system, see [Item Management and Hooks](#6.2).

## Overview

The item system is built around a hierarchical class structure where all items inherit from a base `Item` class and are categorized into functional types like armor and food. Each item type provides specific benefits to entities and integrates with the skill system for creation and usage requirements.

## Item System Architecture

```mermaid
graph TD
    Item["Item (Base Class)"]
    
    subgraph "Item Categories"
        Armor["Armor"]
        Food["Food"]
    end
    
    subgraph "Armor Types"
        Base["Base"]
        Copper["Copper"]
        Tin["Tin"]
        Iron["Iron"]
    end
    
    subgraph "Food Types"
        Ration["Ration"]
        Shrimp["Shrimp"]
        Sardine["Sardine"]
        Herring["Herring"]
        Chicken["Chicken"]
        Goblin["Goblin"]
    end
    
    subgraph "Skill Integration"
        Smithing["skill.Smithing"]
        Defense["skill.Defense"]
        Cooking["skill.Cooking"]
        Constitution["skill.Constitution"]
    end
    
    subgraph "Recipe System"
        Recipe["systems.Recipe"]
        OreCopper["ore.Copper"]
        OreTin["ore.Tin"]
        OreIron["ore.Iron"]
    end
    
    Item --> Armor
    Item --> Food
    
    Armor --> Base
    Armor --> Copper
    Armor --> Tin
    Armor --> Iron
    
    Food --> Ration
    Food --> Shrimp
    Food --> Sardine
    Food --> Herring
    Food --> Chicken
    Food --> Goblin
    
    Armor --> Smithing
    Armor --> Defense
    Food --> Cooking
    Food --> Constitution
    
    Copper --> Recipe
    Tin --> Recipe
    Iron --> Recipe
    
    Recipe --> OreCopper
    Recipe --> OreTin
    Recipe --> OreIron
```

Sources: [forge/blade/item/armor.py:1-38](), [forge/blade/item/food.py:1-43]()

## Item Properties and Attributes

Items in Neural MMO are defined by several key properties that determine their behavior and requirements:

| Property | Purpose | Example |
|----------|---------|---------|
| `createSkill` | Skill required to craft the item | `skill.Smithing` for armor |
| `useSkill` | Skill associated with item usage | `skill.Defense` for armor |
| `createLevel` | Minimum level required to craft | `10` for Iron armor |
| `useLevel` | Minimum level required to use | `10` for Iron armor |
| `exp` | Experience gained when crafting | `120` for Iron armor |
| `alwaysSucceeds` | Whether crafting always succeeds | `True` for armor |
| `oreReq` | Amount of ore required for crafting | `4` for all armor |
| `defense` | Defense value provided by armor | `105` for Iron armor |
| `heal` | Health restoration provided by food | `5` for Herring |
| `recipe` | Recipe specification for crafting | `Recipe(ore.Iron, 4)` |

Sources: [forge/blade/item/armor.py:6-38](), [forge/blade/item/food.py:4-43]()

## Skill System Integration

```mermaid
graph LR
    subgraph "Creation Skills"
        Smithing["skill.Smithing"]
        Cooking["skill.Cooking"]
    end
    
    subgraph "Usage Skills"
        Defense["skill.Defense"]
        Constitution["skill.Constitution"]
    end
    
    subgraph "Item Categories"
        ArmorItems["Armor Items"]
        FoodItems["Food Items"]
    end
    
    Smithing --> ArmorItems
    Cooking --> FoodItems
    ArmorItems --> Defense
    FoodItems --> Constitution
    
    ArmorItems -.-> "defense bonus"
    FoodItems -.-> "health restoration"
```

Sources: [forge/blade/item/armor.py:7-8](), [forge/blade/item/food.py:5-6]()

The item system integrates with Neural MMO's skill system through two key relationships:

- **Creation Skills**: Determine which skill is required and gains experience when crafting an item
- **Usage Skills**: Determine which skill governs the effectiveness of using an item

## Item Progression and Tiers

Items follow a tiered progression system based on level requirements and material quality:

### Armor Progression

| Tier | Material | Create Level | Use Level | Defense | Experience |
|------|----------|--------------|-----------|---------|------------|
| Base | None | N/A | 1 | 0 | N/A |
| Tier 1 | Copper | 1 | 1 | 55 | 40 |
| Tier 2 | Tin | 5 | 5 | 90 | 80 |
| Tier 3 | Iron | 10 | 10 | 105 | 120 |

### Food Progression

| Type | Create Level | Use Level | Heal Value | Experience |
|------|--------------|-----------|------------|------------|
| Ration | N/A | 1 | 1 | 0 |
| Shrimp | 1 | 1 | 2 | 10 |
| Chicken | 1 | 1 | 3 | 10 |
| Sardine | 5 | 5 | 3 | 20 |
| Goblin | 1 | 5 | 5 | 10 |
| Herring | 10 | 10 | 5 | 30 |

Sources: [forge/blade/item/armor.py:13-38](), [forge/blade/item/food.py:9-43]()

## Recipe and Crafting System

The crafting system uses a recipe-based approach for creating items, particularly armor:

```mermaid
graph TD
    subgraph "Ore Resources"
        OreCopper["ore.Copper"]
        OreTin["ore.Tin"]
        OreIron["ore.Iron"]
    end
    
    subgraph "Recipe System"
        Recipe["systems.Recipe"]
        OreReq["oreReq = 4"]
    end
    
    subgraph "Crafted Armor"
        CopperArmor["Copper Armor"]
        TinArmor["Tin Armor"]
        IronArmor["Iron Armor"]
    end
    
    OreCopper --> Recipe
    OreTin --> Recipe
    OreIron --> Recipe
    
    Recipe --> OreReq
    OreReq --> CopperArmor
    OreReq --> TinArmor
    OreReq --> IronArmor
```

Sources: [forge/blade/item/armor.py:10-36]()

Each armor type requires a specific ore and a fixed amount (4 units) as defined by the `oreReq` property. The `systems.Recipe` class manages the relationship between required materials and the crafted output.

---

# Page: Item Types and Properties

# Item Types and Properties

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [forge/blade/item/armor.py](forge/blade/item/armor.py)
- [forge/blade/item/food.py](forge/blade/item/food.py)

</details>



This document covers the different categories of items available in Neural MMO, their attributes, and their effects on gameplay. Items in Neural MMO are organized into distinct categories with specific properties that determine their creation requirements, usage levels, and in-game effects.

For information about how items are dynamically loaded and managed through the hook system, see [Item Management and Hooks](#6.2). For details on how entities interact with items, see [Player Characters](#4.2) and [Non-Player Characters](#4.3).

## Item Type Hierarchy

The item system is built around a hierarchical class structure where each item category inherits from a base `Item` class and defines category-specific properties.

```mermaid
classDiagram
    class Item {
        +createSkill
        +useSkill
    }
    
    class Armor {
        +createSkill: Smithing
        +useSkill: Defense
        +alwaysSucceeds: true
        +oreReq: 4
        +defense: int
    }
    
    class Food {
        +createSkill: Cooking
        +useSkill: Constitution
        +heal: int
    }
    
    class ArmorBase {
        +useLevel: 1
        +defense: 0
    }
    
    class ArmorCopper {
        +createLevel: 1
        +useLevel: 1
        +exp: 40
        +defense: 55
    }
    
    class ArmorTin {
        +createLevel: 5
        +useLevel: 5
        +exp: 80
        +defense: 90
    }
    
    class ArmorIron {
        +createLevel: 10
        +useLevel: 10
        +exp: 120
        +defense: 105
    }
    
    class FoodRation {
        +useLevel: 1
        +exp: 0
        +heal: 1
    }
    
    class FoodShrimp {
        +createLevel: 1
        +useLevel: 1
        +exp: 10
        +heal: 2
    }
    
    class FoodChicken {
        +createLevel: 1
        +useLevel: 1
        +exp: 10
        +heal: 3
    }
    
    Item <|-- Armor
    Item <|-- Food
    Armor <|-- ArmorBase
    Armor <|-- ArmorCopper
    Armor <|-- ArmorTin
    Armor <|-- ArmorIron
    Food <|-- FoodRation
    Food <|-- FoodShrimp
    Food <|-- FoodChicken
```

Sources: [forge/blade/item/armor.py:6-37](), [forge/blade/item/food.py:4-42]()

## Armor Items

Armor items provide defensive bonuses to entities and are associated with the `Smithing` creation skill and `Defense` usage skill. All armor items require ore components for crafting and provide defense values that scale with their tier.

### Armor Properties

| Property | Description |
|----------|-------------|
| `createSkill` | Always `skill.Smithing` for armor creation |
| `useSkill` | Always `skill.Defense` for armor usage |
| `alwaysSucceeds` | Set to `True` for all armor items |
| `oreReq` | Ore requirement quantity (4 for all armor) |
| `defense` | Defense value provided by the armor |
| `createLevel` | Minimum smithing level required to craft |
| `useLevel` | Minimum defense level required to equip |
| `exp` | Experience points gained when crafting |
| `recipe` | Ore type and quantity required for crafting |

### Armor Tiers

| Armor Type | Create Level | Use Level | Defense | Experience | Ore Required |
|------------|--------------|-----------|---------|------------|--------------|
| Base | - | 1 | 0 | - | - |
| Copper | 1 | 1 | 55 | 40 | Copper x4 |
| Tin | 5 | 5 | 90 | 80 | Tin x4 |
| Iron | 10 | 10 | 105 | 120 | Iron x4 |

Sources: [forge/blade/item/armor.py:13-37]()

## Food Items

Food items restore health to entities and are associated with the `Cooking` creation skill and `Constitution` usage skill. Food items provide healing effects that vary by type and tier.

### Food Properties

| Property | Description |
|----------|-------------|
| `createSkill` | Always `Skill.Cooking` for food creation |
| `useSkill` | Always `Skill.Constitution` for food consumption |
| `heal` | Health points restored when consumed |
| `createLevel` | Minimum cooking level required to prepare |
| `useLevel` | Minimum constitution level required to consume |
| `exp` | Experience points gained when cooking |

### Food Types

| Food Type | Create Level | Use Level | Heal Amount | Experience |
|-----------|--------------|-----------|-------------|------------|
| Ration | - | 1 | 1 | 0 |
| Shrimp | 1 | 1 | 2 | 10 |
| Sardine | 5 | 5 | 3 | 20 |
| Herring | 10 | 10 | 5 | 30 |
| Chicken | 1 | 1 | 3 | 10 |
| Goblin | 1 | 5 | 5 | 10 |

Sources: [forge/blade/item/food.py:9-42]()

## Item-Skill Relationships

Items in Neural MMO are tightly integrated with the skill system, where each item category maps to specific skills for both creation and usage.

```mermaid
graph TD
    subgraph "Skill System Integration"
        SkillSmithing["skill.Smithing"]
        SkillDefense["skill.Defense"]
        SkillCooking["Skill.Cooking"]
        SkillConstitution["Skill.Constitution"]
    end
    
    subgraph "Armor Items"
        ArmorClass["Armor(item.Item)"]
        ArmorCopper["Copper"]
        ArmorTin["Tin"]
        ArmorIron["Iron"]
    end
    
    subgraph "Food Items"
        FoodClass["Food(Item.Item)"]
        FoodShrimp["Shrimp"]
        FoodSardine["Sardine"]
        FoodChicken["Chicken"]
    end
    
    subgraph "Ore System"
        OreCopper["ore.Copper"]
        OreTin["ore.Tin"]
        OreIron["ore.Iron"]
        Recipe["systems.Recipe"]
    end
    
    SkillSmithing --> ArmorClass
    SkillDefense --> ArmorClass
    SkillCooking --> FoodClass
    SkillConstitution --> FoodClass
    
    ArmorClass --> ArmorCopper
    ArmorClass --> ArmorTin
    ArmorClass --> ArmorIron
    
    FoodClass --> FoodShrimp
    FoodClass --> FoodSardine
    FoodClass --> FoodChicken
    
    OreCopper --> Recipe
    OreTin --> Recipe
    OreIron --> Recipe
    Recipe --> ArmorCopper
    Recipe --> ArmorTin
    Recipe --> ArmorIron
```

Sources: [forge/blade/item/armor.py:2-3](), [forge/blade/item/armor.py:7-8](), [forge/blade/item/food.py:1-2](), [forge/blade/item/food.py:5-6]()

## Common Item Attributes

All items in the Neural MMO item system share several common attributes that define their behavior and requirements:

- **Level Requirements**: Items have both creation levels (for crafting) and use levels (for equipping/consuming)
- **Experience Values**: Most items provide experience points when successfully created
- **Skill Associations**: Each item category is linked to specific skills for creation and usage
- **Effect Values**: Items provide quantified benefits (defense for armor, healing for food)

The item system supports progression through increasing level requirements and more powerful effects at higher tiers, encouraging skill development and resource management in the game economy.

Sources: [forge/blade/item/armor.py:1-37](), [forge/blade/item/food.py:1-42]()

---

# Page: Item Management and Hooks

# Item Management and Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [forge/blade/hook/__init__.py](forge/blade/hook/__init__.py)
- [forge/blade/hook/item.py](forge/blade/hook/item.py)
- [forge/blade/hook/modules.py](forge/blade/hook/modules.py)

</details>



This document covers the dynamic item management system in Neural MMO, specifically the hook mechanism that automatically associates items with their corresponding skills at runtime. This system ensures that items are properly linked to the skills that can create or use them without requiring manual configuration.

For information about item types and their properties, see [Item Types and Properties](#6.1). For details about the action system that utilizes these items, see [Action System](#5).

## Purpose and Scope

The hook system in Neural MMO provides a runtime mechanism for dynamically discovering and linking game items to their associated skills. This system eliminates the need for manual registration of item-skill relationships and ensures that new items are automatically integrated into the skill system when added to the codebase.

The hook system operates during initialization to:
- Discover all available item classes
- Extract skill associations from item definitions
- Register items with their corresponding skills
- Maintain a global registry of all items

## Hook System Architecture

The hook system consists of a modular discovery mechanism that scans for and processes different types of game components. The system is designed to be extensible, allowing for different hook types beyond just items.

```mermaid
graph TD
    subgraph "Hook Discovery"
        modules["modules()"]
        hookInit["__init__.py"]
        itemHook["item.py"]
    end
    
    subgraph "Item Processing"
        terminalClasses["utils.terminalClasses()"]
        ItemClass["Item classes"]
        createSkill["createSkill attribute"]
    end
    
    subgraph "Registration"
        skillItems["skill.skillItems list"]
        ItemList["ItemList.items"]
    end
    
    modules --> hookInit
    hookInit --> itemHook
    itemHook --> terminalClasses
    terminalClasses --> ItemClass
    ItemClass --> createSkill
    createSkill --> skillItems
    createSkill --> ItemList
```

**Hook System Flow**

Sources: [forge/blade/hook/__init__.py:1-2](), [forge/blade/hook/modules.py:1-9](), [forge/blade/hook/item.py:1-18]()

## Module Discovery System

The hook system uses a dynamic module discovery mechanism to identify available hook modules within the hook directory. This allows the system to automatically process different types of hooks as they are added.

| Component | Function | Purpose |
|-----------|----------|---------|
| `modules()` | Module discovery | Scans directory for Python modules |
| `glob.glob()` | File matching | Finds all `.py` files in hook directory |
| `basename()` | Name extraction | Extracts module name from file path |

The `modules` function in [forge/blade/hook/modules.py:3-6]() implements the discovery logic:
- Scans the hook directory for Python files
- Excludes `__init__.py` files from processing
- Returns clean module names for dynamic importing

Sources: [forge/blade/hook/modules.py:1-9]()

## Item-Skill Association Process

The core functionality of the item hook system lies in automatically associating items with their corresponding skills. This process uses reflection to discover item classes and their skill relationships.

```mermaid
graph LR
    subgraph "Item Discovery"
        ItemBaseClass["item.Item"]
        terminalClasses["utils.terminalClasses()"]
        AllItemClasses["All item subclasses"]
    end
    
    subgraph "Skill Association"
        createSkillAttr["e.createSkill"]
        skillCheck["skill is not None"]
        skillItemsList["skill.skillItems"]
    end
    
    subgraph "Registration"
        appendToSkill["skill.skillItems += [e]"]
        appendToGlobal["ItemList.items += [e]"]
    end
    
    ItemBaseClass --> terminalClasses
    terminalClasses --> AllItemClasses
    AllItemClasses --> createSkillAttr
    createSkillAttr --> skillCheck
    skillCheck --> skillItemsList
    skillItemsList --> appendToSkill
    appendToSkill --> appendToGlobal
```

**Item-Skill Association Flow**

The association process follows these steps:

1. **Class Discovery**: Uses `utils.terminalClasses()` to find all concrete item subclasses
2. **Skill Extraction**: Checks each item's `createSkill` attribute
3. **List Initialization**: Ensures `skill.skillItems` exists as a list
4. **Bidirectional Registration**: Adds item to both skill's item list and global item registry

Sources: [forge/blade/hook/item.py:9-18]()

## Runtime Item Registration

The `ItemList` class serves as a global registry for all discovered items, providing a centralized access point for the item system.

### ItemList Class Structure

The `ItemList` class in [forge/blade/hook/item.py:6-7]() provides:
- A static `items` list for global item storage
- Runtime population during hook execution
- Centralized access to all registered items

### Hook Execution Process

The `hook()` function in [forge/blade/hook/item.py:9-18]() implements the registration logic:

| Step | Code Line | Action |
|------|-----------|--------|
| 1 | `cls = item.Item` | Get base item class |
| 2 | `utils.terminalClasses(cls)` | Find all item subclasses |
| 3 | `skill = e.createSkill` | Extract skill reference |
| 4 | `skill.skillItems = []` | Initialize skill's item list |
| 5 | `skill.skillItems += [e]` | Add item to skill |
| 6 | `ItemList.items += [e]` | Add to global registry |

The system ensures that:
- Items without associated skills are skipped
- Skill item lists are properly initialized before use
- Both skill-specific and global registries are maintained

Sources: [forge/blade/hook/item.py:6-18]()

## Error Handling and Validation

The hook system includes basic validation to ensure robust operation:

### Skill Validation
The system checks `if skill is not None` in [forge/blade/hook/item.py:13]() to ensure only items with valid skill associations are processed.

### List Initialization
The system validates and initializes skill item lists in [forge/blade/hook/item.py:14-15]() with:
```python
if type(skill.skillItems) != list:
    skill.skillItems = []
```

This ensures that skill objects have properly initialized item containers before items are added.

Sources: [forge/blade/hook/item.py:13-15]()

---

# Page: AI and Research Framework

# AI and Research Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Forge.py](Forge.py)
- [configs.py](configs.py)

</details>



The AI and Research Framework provides the infrastructure for conducting multi-agent artificial intelligence research within Neural MMO. This framework centers around the Trinity API system, which enables distributed AI training and evaluation across multiple agents, environments, and computational resources. The framework supports both direct neural network integration for research workflows and standardized reinforcement learning interfaces for external AI systems.

For information about the underlying simulation components that AI agents interact with, see [Core Architecture](#3). For details about how agents perform actions in the environment, see [Action System](#5).

## Overview

The AI and Research Framework consists of two primary API interfaces and supporting neural network infrastructure:

```mermaid
graph TB
    subgraph "Entry Points"
        Forge["Forge.py<br/>Main Orchestrator"]
    end
    
    subgraph "API Interfaces"
        Native["Native API<br/>smith.Native"]
        VecEnv["VecEnv API<br/>smith.VecEnv"]
    end
    
    subgraph "Trinity System"
        Trinity["Trinity<br/>Research Framework"]
        Pantheon["Pantheon<br/>Cluster Level"]
        God["God<br/>Server Level"]
        Sword["Sword<br/>Agent Level"]
    end
    
    subgraph "Neural Components"
        ANN["ANN<br/>Neural Network"]
        Smith["smith<br/>Environment Factory"]
    end
    
    subgraph "Configuration"
        Experiments["Experiment Configs<br/>Law vs Chaos"]
    end
    
    Forge --> Native
    Forge --> VecEnv
    
    Native --> Trinity
    VecEnv --> ANN
    
    Trinity --> Pantheon
    Trinity --> God
    Trinity --> Sword
    
    Smith --> Native
    Smith --> VecEnv
    
    Experiments --> Trinity
    Experiments --> ANN
```

Sources: [Forge.py:1-75](), [configs.py:1-64]()

## Trinity API Architecture

The Trinity system provides a three-tier hierarchy for distributed AI research:

| Component | Level | Purpose |
|-----------|-------|---------|
| `Pantheon` | Cluster | Gradient aggregation, optimization, model saving |
| `God` | Server | Entity spawning, population management, tagging |
| `Sword` | Agent | Neural networks, action decisions, rollout collection |

The Trinity system is instantiated and used in the Native API approach:

```mermaid
graph LR
    subgraph "Trinity Initialization"
        TrinityClass["Trinity(Pantheon, God, Sword)"]
        PantheonComponent["Pantheon<br/>Cluster Management"]
        GodComponent["God<br/>Server Management"] 
        SwordComponent["Sword<br/>Agent Management"]
    end
    
    subgraph "Native Environment"
        SmithNative["smith.Native(config, args, trinity)"]
        EnvRun["env.run()"]
    end
    
    TrinityClass --> PantheonComponent
    TrinityClass --> GodComponent
    TrinityClass --> SwordComponent
    
    TrinityClass --> SmithNative
    SmithNative --> EnvRun
```

Sources: [Forge.py:6](), [Forge.py:50-57]()

## API Interface Comparison

Neural MMO provides two distinct API interfaces for different research needs:

### Native API

The Native API provides direct integration with the Trinity research framework:

```python
# From Forge.py lines 50-57
class NativeExample:
   def __init__(self, config, args):
      trinity = Trinity(Pantheon, God, Sword)
      self.env = smith.Native(config, args, trinity)

   def run(self):
      while True:
         self.env.run()
```

**Characteristics:**
- Direct Trinity object usage
- Research-focused workflow
- Integrated neural network training
- Optimized for distributed computation

### VecEnv API

The VecEnv API provides a gym-compatible interface for external decision systems:

```python
# From Forge.py lines 23-48
class GymExample:
   def __init__(self, config, args):
      self.env = smith.VecEnv(config, args, self.step)
      self.envsObs = self.env.reset()
      from forge.trinity import ANN 
      self.ann = ANN(config)

   def step(self):
      actions = []
      for obs in self.envsObs: # Environment
         atns = []
         for ob in obs: # Agent
            ent, stim = ob
            action, arguments, atnArgs, val = self.ann(ent, stim)
            atns.append((ent.entID, action, arguments, float(val)))
         actions.append(atns)
      self.envsObs, rews, dones, infos = self.env.step(actions)
```

**Characteristics:**
- External decision-making loop
- Step-based communication
- RL framework compatibility
- Manual action collection and processing

Sources: [Forge.py:20-48](), [Forge.py:50-57]()

## Neural Network Integration

The framework integrates neural networks through the `ANN` (Artificial Neural Network) component:

```mermaid
graph TB
    subgraph "Neural Network Flow"
        EntityStim["Entity + Stimuli<br/>Input"]
        ANNProcess["ANN(ent, stim)<br/>Neural Processing"]
        ActionOutput["action, arguments, atnArgs, val<br/>Output"]
    end
    
    subgraph "ANN Configuration"
        ConfigParams["Config Parameters<br/>HIDDEN, NATTN, ENTROPY"]
        NetworkArch["Network Architecture<br/>Hidden Layers, Attention"]
    end
    
    EntityStim --> ANNProcess
    ANNProcess --> ActionOutput
    ConfigParams --> ANNProcess
    ConfigParams --> NetworkArch
```

The `ANN` component processes entity observations and environmental stimuli to generate:
- `action`: The selected action type
- `arguments`: Action-specific parameters  
- `atnArgs`: Processed action arguments
- `val`: Value estimation for the state

Sources: [Forge.py:29-42]()

## Research Configuration Framework

The framework supports experimental research through configurable parameters:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `HIDDEN` | int | Hidden layer size (default: 32) |
| `NATTN` | int | Number of attention heads (default: 2) |
| `NPOP` | int | Population size (default: 1) |
| `ENTROPY` | float | Entropy regularization (default: 0.01) |
| `SHAREINIT` | bool | Shared initialization |
| `AUTO_TARGET` | bool | Automatic targeting |

### Experiment Types

The framework provides two primary experimental configurations:

**Law Configuration (Foraging Only):**
```python
# From configs.py lines 28-30
def MELEEDAMAGE(self, ent, targ): return 0
def RANGEDAMAGE(self, ent, targ): return 0  
def MAGEDAMAGE(self, ent, targ): return 0
```

**Chaos Configuration (Combat Enabled):**
```python
# From configs.py lines 47-63
def MELEEDAMAGE(self, ent, targ):
   dmg = 10
   targ.applyDamage(dmg)
   self.vamp(ent, targ, self.VAMPYR, dmg)
   return dmg
```

The Chaos configuration includes vampirism mechanics where attacking agents gain resources from their targets.

Sources: [configs.py:6-21](), [configs.py:23-31](), [configs.py:33-63]()

## Environment Factory System

The `smith` factory system creates appropriate environment instances based on the chosen API:

```mermaid
graph LR
    subgraph "Smith Factory"
        SmithModule["smith Module<br/>Environment Factory"]
        NativeFactory["smith.Native<br/>Trinity Integration"]
        VecEnvFactory["smith.VecEnv<br/>Gym Interface"]
    end
    
    subgraph "Configuration Input"
        ConfigObj["config<br/>Experiment Parameters"]
        ArgsObj["args<br/>Runtime Arguments"]
    end
    
    ConfigObj --> SmithModule
    ArgsObj --> SmithModule
    SmithModule --> NativeFactory
    SmithModule --> VecEnvFactory
```

The factory system handles:
- Environment instantiation based on API choice
- Configuration parameter injection
- Runtime argument processing
- Rendering mode setup

Sources: [Forge.py:25](), [Forge.py:53]()

## Usage Patterns

The framework supports different usage patterns depending on research requirements:

### Research Mode (Native API)
- Direct Trinity integration
- Automatic neural network management
- Distributed training capabilities
- Optimized for large-scale experiments

### Development Mode (VecEnv API)  
- External decision control
- Step-by-step debugging capability
- Custom neural network architectures
- Integration with external RL frameworks

The choice between APIs is configured through command-line arguments and determines the execution flow throughout the system.

Sources: [Forge.py:8-18](), [Forge.py:59-74]()

---

# Page: Trinity API

# Trinity API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Forge.py](Forge.py)

</details>



The Trinity API is Neural MMO's research-focused interface designed specifically for distributed AI training and neural network integration. It provides a hierarchical structure for managing multi-agent learning across cluster, server, and agent levels through three core components: Pantheon, God, and Sword. This API enables sophisticated AI research workflows including gradient aggregation, population management, and rollout collection.

For standard reinforcement learning interfaces, see [Neural Network Integration](#7.2). For general simulation entry points, see [Running Simulations](#2.1).

## Overview and Architecture

The Trinity API implements a three-tier hierarchy that maps research abstractions to computational resources:

**Trinity Architecture**

```mermaid
graph TB
    subgraph cluster["Cluster Level"]
        Pantheon["Pantheon<br/>- Gradient aggregation<br/>- Model optimization<br/>- Checkpoint saving"]
    end
    
    subgraph server["Server Level"] 
        God["God<br/>- Entity spawning<br/>- Population management<br/>- Agent tagging"]
    end
    
    subgraph agent["Agent Level"]
        Sword["Sword<br/>- Neural networks<br/>- Action decisions<br/>- Rollout collection"]
    end
    
    Trinity["Trinity(Pantheon, God, Sword)"] --> Pantheon
    Trinity --> God  
    Trinity --> Sword
    
    smith["smith.Native(config, args, trinity)"] --> Trinity
    
    Pantheon --> God
    God --> Sword
```

Sources: [Forge.py:6](), [Forge.py:52]()

## Trinity Components

### Pantheon - Cluster Level Management

The `Pantheon` component operates at the highest level, coordinating across multiple servers and handling distributed learning operations. It manages gradient aggregation from multiple training processes, performs model optimization, and handles checkpoint saving for long-running experiments.

### God - Server Level Orchestration  

The `God` component manages individual server instances, controlling entity spawning policies, population dynamics, and agent identification through tagging systems. This component bridges the gap between cluster-wide coordination and individual agent management.

### Sword - Agent Level Execution

The `Sword` component handles individual agent behavior, containing neural network instances, generating action decisions, and collecting rollout data for training. Each agent in the simulation has an associated Sword instance that manages its AI decision-making process.

**Trinity Component Integration**

```mermaid
graph LR
    subgraph simulation["Simulation Engine"]
        Realm["Realm"]
        Env["Env"] 
        Entity["Entity"]
    end
    
    subgraph trinity_api["Trinity API"]
        Trinity_inst["Trinity instance"]
        Pantheon_inst["Pantheon"]
        God_inst["God"] 
        Sword_inst["Sword"]
    end
    
    subgraph neural["Neural Components"]
        ANN["ANN<br/>(from forge.trinity)"]
    end
    
    smith_Native["smith.Native"] --> Trinity_inst
    Trinity_inst --> Pantheon_inst
    Trinity_inst --> God_inst
    Trinity_inst --> Sword_inst
    
    smith_Native --> Realm
    God_inst --> Entity
    Sword_inst --> ANN
    
    ANN --> Entity
```

Sources: [Forge.py:30-31](), [Forge.py:52-53]()

## Integration with Simulation Engine

The Trinity API integrates with Neural MMO through the `smith` factory system, which creates simulation environments configured for AI research workflows.

### Native API Usage Pattern

The Native API provides direct integration with Trinity components:

```python
# From Forge.py example
trinity = Trinity(Pantheon, God, Sword)
env = smith.Native(config, args, trinity)
```

This pattern allows the simulation engine to directly interface with Trinity components, enabling efficient communication between the neural network decision-making system and the game simulation.

**Trinity Data Flow**

```mermaid
graph TD
    config["Config"] --> smith_Native["smith.Native(config, args, trinity)"]
    args["Args"] --> smith_Native
    trinity_obj["Trinity(Pantheon, God, Sword)"] --> smith_Native
    
    smith_Native --> native_env["Native Environment"]
    
    native_env --> realm_step["Realm.step()"]
    realm_step --> entity_update["Entity Updates"]
    entity_update --> sword_decide["Sword Decision Making"]
    sword_decide --> action_execution["Action Execution"]
    action_execution --> god_management["God Population Management"]
    god_management --> pantheon_learning["Pantheon Learning Updates"]
    
    pantheon_learning --> sword_decide
```

Sources: [Forge.py:52-53](), [Forge.py:55-57]()

## Trinity vs VecEnv API Comparison

Neural MMO provides two distinct API patterns for different use cases:

| Aspect | Trinity (Native) API | VecEnv API |
|--------|---------------------|------------|
| Target Use Case | AI Research & Distributed Learning | Standard RL Training |
| Communication | Direct integration | Step-based communication |
| Neural Network | Embedded in Trinity components | External ANN instance |
| Performance | Optimized for research workflows | Slower due to communication overhead |
| Complexity | Higher (three-tier hierarchy) | Lower (single interface) |

### VecEnv API Pattern

For comparison, the VecEnv API requires external neural network management:

```python
# From Forge.py VecEnv example  
env = smith.VecEnv(config, args, step_function)
ann = ANN(config)  # External ANN management
```

The VecEnv pattern requires manual coordination between the environment and neural networks through step-based communication, while Trinity embeds this coordination within its component hierarchy.

Sources: [Forge.py:20-49](), [Forge.py:64-67]()

## Usage and Execution

Trinity environments are designed for continuous execution rather than episodic training:

```python
class NativeExample:
    def __init__(self, config, args):
        trinity = Trinity(Pantheon, God, Sword)
        self.env = smith.Native(config, args, trinity)
    
    def run(self):
        while True:
            self.env.run()
```

This persistent execution model allows Trinity components to maintain state across simulation steps, enabling sophisticated learning algorithms that require memory and context preservation.

**Trinity Execution Flow**

```mermaid
graph TD
    start["Start"] --> init_trinity["Trinity(Pantheon, God, Sword)"]
    init_trinity --> create_env["smith.Native(config, args, trinity)"]
    create_env --> run_loop["while True: env.run()"]
    
    run_loop --> pantheon_ops["Pantheon Operations<br/>- Gradient aggregation<br/>- Model updates"]
    pantheon_ops --> god_ops["God Operations<br/>- Population management<br/>- Entity spawning"]
    god_ops --> sword_ops["Sword Operations<br/>- Neural decisions<br/>- Rollout collection"]
    sword_ops --> simulation_step["Simulation Step"]
    simulation_step --> run_loop
```

Sources: [Forge.py:50-57]()

---

# Page: Neural Network Integration

# Neural Network Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Forge.py](Forge.py)
- [configs.py](configs.py)

</details>



This document covers how neural networks are integrated into Neural MMO for agent decision-making through the ANN (Artificial Neural Network) system. It details the neural network architecture, configuration parameters, and how networks interface with entities to generate actions and value estimates.

For information about the broader Trinity API framework that hosts these neural networks, see [Trinity API](#7.1). For details about how actions are structured and processed, see [Action Framework](#5.1).

## Neural Network Architecture Overview

Neural MMO integrates neural networks through the `ANN` class, which serves as the primary interface between entities and their decision-making processes. The neural network system is designed to process entity observations and environmental stimuli to produce action decisions and value estimates.

**Neural Network Integration Flow**

```mermaid
graph TD
    Entity["Entity<br/>(agent in simulation)"] --> Stimulus["Stimulus<br/>(observations/state)"]
    Stimulus --> ANN["ANN<br/>(neural network)"]
    ANN --> ActionDecision["Action Decision<br/>(action, arguments, value)"]
    ActionDecision --> ActionExecution["Action Execution<br/>(in environment)"]
    
    Config["Config<br/>(HIDDEN, NATTN, ENTROPY)"] --> ANN
    Trinity["Trinity API<br/>(Pantheon, God, Sword)"] --> ANN
    
    ANN --> ValueEstimate["Value Estimate<br/>(predicted reward)"]
    ANN --> ActionArguments["Action Arguments<br/>(parameters for action)"]
```

Sources: [Forge.py:29-42]()

## ANN Class Integration

The `ANN` class is imported from `forge.trinity` and serves as the core neural network component. It takes a configuration object during initialization and provides a callable interface for decision-making.

**ANN Usage Pattern**

```mermaid
graph LR
    ConfigInit["Config Initialization<br/>(experiment parameters)"] --> ANNInit["ANN(config)<br/>(network creation)"]
    ANNInit --> EntityStim["Entity + Stimulus<br/>(input preparation)"]
    EntityStim --> ANNCall["ann(ent, stim)<br/>(forward pass)"]
    ANNCall --> OutputTuple["(action, arguments, atnArgs, val)<br/>(decision outputs)"]
    
    OutputTuple --> ActionID["action<br/>(selected action type)"]
    OutputTuple --> Arguments["arguments<br/>(action parameters)"]
    OutputTuple --> AtnArgs["atnArgs<br/>(processed arguments)"]
    OutputTuple --> Value["val<br/>(value estimate)"]
```

The ANN is instantiated in the VecEnv API example and used for each agent's decision-making process:

- Input: Entity object and stimulus (observations)
- Output: Action selection, arguments, and value estimate
- Integration: Used within the step function for environment interaction

Sources: [Forge.py:30-31](), [Forge.py:41]()

## Decision-Making Process

The neural network decision-making process operates on a per-agent basis within each environment step. Each entity receives stimuli from the environment, which are processed by the neural network to generate action decisions.

**Decision Flow in VecEnv API**

```mermaid
graph TD
    EnvStep["Environment Step<br/>(simulation update)"] --> ObsLoop["Observation Loop<br/>(for each environment)"]
    ObsLoop --> AgentLoop["Agent Loop<br/>(for each agent obs)"]
    AgentLoop --> EntityStim["Entity-Stimulus Pair<br/>(ent, stim)"]
    EntityStim --> ANNCall["ann(ent, stim)<br/>(neural network call)"]
    ANNCall --> ActionOutput["Action Output<br/>(action, arguments, atnArgs, val)"]
    ActionOutput --> ActionTuple["Action Tuple<br/>(entID, action, arguments, float(val))"]
    ActionTuple --> ActionList["Actions List<br/>(collected for env)"]
    ActionList --> EnvExecute["env.step(actions)<br/>(execute all actions)"]
```

The process involves:
1. Iterating through environment observations
2. Processing each agent's entity-stimulus pair through the ANN
3. Collecting action decisions with entity IDs
4. Executing all actions simultaneously in the environment

Sources: [Forge.py:36-44]()

## Configuration Parameters

Neural network behavior is controlled through configuration parameters defined in the experiment configs. These parameters affect network architecture, training dynamics, and population management.

| Parameter | Purpose | Default Value | Usage |
|-----------|---------|---------------|-------|
| `HIDDEN` | Hidden layer size | 32 | Neural network architecture |
| `NATTN` | Number of attention heads | 2 | Attention mechanism configuration |
| `NPOP` | Population size | 1 | Number of parallel populations |
| `ENTROPY` | Entropy regularization | 0.01 | Training stability |
| `SHAREINIT` | Shared initialization | False | Population initialization strategy |

**Configuration Impact on Neural Networks**

```mermaid
graph LR
    ExperimentConfig["Experiment Config<br/>(Law/Chaos)"] --> NetworkParams["Network Parameters<br/>(HIDDEN, NATTN)"]
    ExperimentConfig --> TrainingParams["Training Parameters<br/>(ENTROPY, NPOP)"]
    ExperimentConfig --> InitParams["Initialization Parameters<br/>(SHAREINIT)"]
    
    NetworkParams --> ANNArchitecture["ANN Architecture<br/>(layer sizes, attention)"]
    TrainingParams --> ANNTraining["ANN Training<br/>(regularization, populations)"]
    InitParams --> ANNInit["ANN Initialization<br/>(weight sharing)"]
    
    ANNArchitecture --> DecisionQuality["Decision Quality"]
    ANNTraining --> LearningStability["Learning Stability"]
    ANNInit --> PopulationDiversity["Population Diversity"]
```

Sources: [configs.py:10](), [configs.py:15](), [configs.py:16](), [configs.py:18](), [configs.py:17]()

## API Integration Patterns

Neural networks integrate differently depending on the API used. The Native API uses the Trinity system directly, while the VecEnv API provides a Gym-compatible interface with explicit neural network management.

**API Comparison for Neural Network Integration**

```mermaid
graph TB
    subgraph "Native API Integration"
        NativeAPI["smith.Native(config, args, trinity)"] --> TrinitySystem["Trinity System<br/>(Pantheon, God, Sword)"]
        TrinitySystem --> InternalANN["Internal ANN Management<br/>(automatic decision-making)"]
    end
    
    subgraph "VecEnv API Integration"
        VecEnvAPI["smith.VecEnv(config, args, step_fn)"] --> ExternalANN["External ANN<br/>ANN(config)"]
        ExternalANN --> ManualDecisions["Manual Decision Loop<br/>(ann(ent, stim))"]
    end
    
    subgraph "Shared Components"
        ConfigSystem["Config System<br/>(HIDDEN, NATTN, etc.)"] --> NativeAPI
        ConfigSystem --> VecEnvAPI
        
        ActionSystem["Action System<br/>(action execution)"] --> InternalANN
        ActionSystem --> ManualDecisions
    end
```

Key differences:
- **Native API**: Neural networks are managed internally by the Trinity system
- **VecEnv API**: Neural networks are explicitly instantiated and called by user code
- **Configuration**: Both APIs use the same configuration parameters
- **Output**: Both produce the same action tuple format

Sources: [Forge.py:25](), [Forge.py:52-53](), [Forge.py:30-31]()

## Neural Network Output Processing

The ANN generates structured outputs that interface with the action system. Each neural network call produces multiple components that are used for action execution and learning.

**Output Structure and Usage**

```mermaid
graph LR
    ANNOutput["ann(ent, stim)<br/>(neural network call)"] --> ActionComponent["action<br/>(action type identifier)"]
    ANNOutput --> ArgumentsComponent["arguments<br/>(raw action parameters)"]
    ANNOutput --> ProcessedArgsComponent["atnArgs<br/>(processed arguments)"]
    ANNOutput --> ValueComponent["val<br/>(value estimate)"]
    
    ActionComponent --> ActionExecution["Action Execution<br/>(environment update)"]
    ArgumentsComponent --> ActionExecution
    ProcessedArgsComponent --> ActionExecution
    ValueComponent --> LearningUpdate["Learning Update<br/>(training signal)"]
    
    ValueComponent --> FloatConversion["float(val)<br/>(type conversion)"]
    FloatConversion --> ActionTuple["(entID, action, arguments, float(val))<br/>(final action format)"]
```

The output components serve different purposes:
- `action`: Specifies which action type to execute
- `arguments`: Raw parameters for the action
- `atnArgs`: Processed/validated action arguments
- `val`: Value estimate for learning and evaluation

Sources: [Forge.py:41-42]()

---

# Page: Analysis and Visualization

# Analysis and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [figures.py](figures.py)

</details>



This document covers the analysis and visualization tools provided by Neural MMO for processing experiment results and generating insights about agent behavior. The system provides automated data processing pipelines that transform raw simulation logs into statistical summaries and visual plots.

For information about configuring experiments that generate the data analyzed here, see [Experiment Configuration](#2.2). For details about the logging infrastructure that captures the raw data, see [AI and Research Framework](#7).

## Overview

The analysis system processes pickled experiment logs to generate statistical summaries and visualizations of agent behavior across multiple dimensions. The primary entry point is `figures.py`, which provides a complete pipeline from raw log files to publication-ready plots.

```mermaid
graph TD
    subgraph "Data Sources"
        LogFiles["Pickled Log Files<br/>(logs.p)"]
        ExpConfigs["Experiment Configs<br/>(experiments.py)"]
    end
    
    subgraph "Processing Pipeline"
        DataLoader["Data Loading<br/>pickle.load()"]
        BlobProcessor["Blob Processing<br/>mergePops()"]
        StatCalculator["Statistics Calculation<br/>InkWell methods"]
        DataTransformer["Data Transformation<br/>flip(), compress()"]
    end
    
    subgraph "Visualization Generation"
        PlotGenerator["Plot Generation<br/>plot(), plots()"]
        PopAnalysis["Population Analysis<br/>popPlots()"]
        IndividualAnalysis["Individual Analysis<br/>individual()"]
    end
    
    subgraph "Output"
        PNGFiles["PNG Plot Files"]
        SavedPlots["Organized Directory<br/>Structure"]
    end
    
    LogFiles --> DataLoader
    ExpConfigs --> DataLoader
    DataLoader --> BlobProcessor
    BlobProcessor --> StatCalculator
    StatCalculator --> DataTransformer
    DataTransformer --> PlotGenerator
    PlotGenerator --> PopAnalysis
    PopAnalysis --> IndividualAnalysis
    IndividualAnalysis --> PNGFiles
    PNGFiles --> SavedPlots
```

**Data Flow Architecture**

Sources: [figures.py:129-157]()

## Data Processing Components

### Log Data Loading and Organization

The system loads experiment data from pickled log files stored in the `resource/exps/` directory structure. Each experiment produces a `logs.p` file containing serialized agent behavior data.

```mermaid
graph LR
    subgraph "File Structure"
        ResourceDir["resource/exps/"]
        ExpDir["experiment_name/"]
        ModelDir["model/"]
        LogFile["logs.p"]
    end
    
    subgraph "Loading Process"
        FileReader["Pickle File Reader"]
        BlobAccumulator["Blob Accumulator"]
        ErrorHandler["EOFError Handler"]
    end
    
    subgraph "Data Organization"
        BlobList["List of Agent Blobs"]
        GroupMapping["Group ID Mapping"]
        PopulationData["Population Data"]
    end
    
    ResourceDir --> ExpDir
    ExpDir --> ModelDir
    ModelDir --> LogFile
    LogFile --> FileReader
    FileReader --> BlobAccumulator
    BlobAccumulator --> ErrorHandler
    ErrorHandler --> BlobList
    BlobList --> GroupMapping
    GroupMapping --> PopulationData
```

**Log File Processing Pipeline**

The `individual()` function coordinates the processing of experiment data by merging agent logs according to population groupings defined by the `makeAccum()` function.

Sources: [figures.py:98-116](), [figures.py:141-153]()

### Population Aggregation Strategies

The system supports three aggregation strategies for organizing agent data:

| Strategy | Function | Description |
|----------|----------|-------------|
| `pops` | Each agent as separate population | `dict((idx, idx) for idx in range(config.NPOP))` |
| `single` | All agents in one population | `dict((idx, 0) for idx in range(config.NPOP))` |
| `split` | Two-population split | Separate mappings for `NPOP1` and `NPOP2` |

```mermaid
graph TD
    subgraph "Aggregation Strategies"
        makeAccum["makeAccum(config, form)"]
        
        subgraph "Strategy Types"
            Pops["'pops'<br/>Individual Tracking"]
            Single["'single'<br/>Combined Analysis"]
            Split["'split'<br/>Two-Group Comparison"]
        end
        
        subgraph "Output Mappings"
            PopsMap["agent_id -> agent_id"]
            SingleMap["agent_id -> 0"]
            SplitMap["agent_id -> group_id"]
        end
    end
    
    makeAccum --> Pops
    makeAccum --> Single
    makeAccum --> Split
    
    Pops --> PopsMap
    Single --> SingleMap
    Split --> SplitMap
    
    subgraph "Processing Functions"
        mergePops["mergePops(blobs, idMap)"]
        group["group(blobs, idmaps)"]
    end
    
    PopsMap --> mergePops
    SingleMap --> mergePops
    SplitMap --> mergePops
    mergePops --> group
```

**Population Aggregation System**

Sources: [figures.py:118-128](), [figures.py:77-96]()

## Statistics Calculation

### InkWell Integration

The system leverages the `InkWell` logging class to calculate various agent behavior statistics. These methods process lists of agent behavior "blobs" to extract meaningful metrics.

```mermaid
graph LR
    subgraph "InkWell Statistics"
        BlobList["Agent Blob List"]
        
        subgraph "Statistic Categories"
            Counts["InkWell.counts()<br/>Event Frequencies"]
            Unique["InkWell.unique()<br/>Unique Behaviors"]
            Explore["InkWell.explore()<br/>Exploration Metrics"]
            Lifetime["InkWell.lifetime()<br/>Survival Statistics"]
            Reward["InkWell.reward()<br/>Reward Accumulation"]
            Value["InkWell.value()<br/>Value Functions"]
        end
        
        subgraph "Output Structure"
            LogsDict["Aggregated Logs Dictionary"]
        end
    end
    
    BlobList --> Counts
    BlobList --> Unique
    BlobList --> Explore
    BlobList --> Lifetime
    BlobList --> Reward
    BlobList --> Value
    
    Counts --> LogsDict
    Unique --> LogsDict
    Explore --> LogsDict
    Lifetime --> LogsDict
    Reward --> LogsDict
    Value --> LogsDict
```

**Statistics Extraction Pipeline**

The `individual()` function merges these statistics using dictionary unpacking to create comprehensive agent behavior profiles.

Sources: [figures.py:105-113]()

### Data Transformation Functions

#### Data Compression and Filtering

The system provides functions for compressing time-series data and applying smoothing filters:

- `compress(x, split)`: Reduces data density by averaging over windows
- `meanfilter(x, n=1)`: Applies moving average smoothing
- `flip(popLogs)`: Reorganizes data from agent-centric to metric-centric view

```mermaid
graph TD
    subgraph "Data Transformation"
        RawData["Raw Time Series Data"]
        
        subgraph "Compression"
            compress["compress(x, split)"]
            WindowSize["Window Size Calculation<br/>1 + len(x) // 20"]
            MeanAggregation["Mean Aggregation<br/>np.mean(x[idx:(idx+n)])"]
        end
        
        subgraph "Filtering"
            meanfilter["meanfilter(x, n=1)"]
            MovingAverage["Moving Average<br/>Window-based Smoothing"]
        end
        
        subgraph "Reorganization"
            flip["flip(popLogs)"]
            DataRestructure["Agent->Metric to<br/>Metric->Agent"]
        end
        
        subgraph "Output"
            ProcessedData["Processed Data Arrays"]
            ReorganizedData["Reorganized Data Structure"]
        end
    end
    
    RawData --> compress
    RawData --> meanfilter
    
    compress --> WindowSize
    WindowSize --> MeanAggregation
    MeanAggregation --> ProcessedData
    
    meanfilter --> MovingAverage
    MovingAverage --> ProcessedData
    
    RawData --> flip
    flip --> DataRestructure
    DataRestructure --> ReorganizedData
```

**Data Processing Functions**

Sources: [figures.py:37-54](), [figures.py:65-75]()

## Visualization Generation

### Plot Creation Functions

The system provides two main plotting functions for different visualization needs:

#### Single Series Plotting

The `plot()` function creates visualizations for individual data series with color-coded representations.

```mermaid
graph LR
    subgraph "Single Plot Function"
        PlotInput["plot(x, idxs, label, idx, path)"]
        
        subgraph "Styling"
            ColorSelection["Neon.color12()[idx % 12]"]
            DarkTheme["loglib.dark()"]
            ColorNorm["c.norm"]
        end
        
        subgraph "Plotting"
            DataPlot["loglib.plot(x, inds=idxs)"]
            Styling["loglib.godsword()"]
            FileSave["loglib.save(path + label + '.png')"]
        end
        
        subgraph "Cleanup"
            PlotClose["plt.close()"]
        end
    end
    
    PlotInput --> ColorSelection
    ColorSelection --> DarkTheme
    DarkTheme --> ColorNorm
    ColorNorm --> DataPlot
    DataPlot --> Styling
    Styling --> FileSave
    FileSave --> PlotClose
```

**Single Series Plot Generation**

#### Multi-Series Plotting

The `plots()` function handles multiple data series on the same plot, with automatic color cycling and data compression.

Sources: [figures.py:16-35]()

### Population Analysis Workflow

The `popPlots()` function orchestrates the generation of all visualizations for a given experiment:

```mermaid
graph TD
    subgraph "Population Plot Generation"
        popPlots["popPlots(popLogs, path, split)"]
        
        subgraph "Data Processing"
            KeyIteration["Iterate over popLogs.items()"]
            DataCompression["Apply compression/filtering"]
            PlotGeneration["Call plots() for each metric"]
        end
        
        subgraph "File Organization"
            PathConstruction["Construct file paths"]
            DirectoryCreation["Create output directories"]
            FileNaming["Generate descriptive filenames"]
        end
        
        subgraph "Output Management"
            IndexTracking["Track plot indices"]
            ProgressReporting["Print progress messages"]
            FileOutput["Save PNG files"]
        end
    end
    
    popPlots --> KeyIteration
    KeyIteration --> DataCompression
    DataCompression --> PlotGeneration
    
    popPlots --> PathConstruction
    PathConstruction --> DirectoryCreation
    DirectoryCreation --> FileNaming
    
    PlotGeneration --> IndexTracking
    IndexTracking --> ProgressReporting
    ProgressReporting --> FileOutput
```

**Population Analysis Orchestration**

Sources: [figures.py:55-63]()

## Experiment Analysis Workflow

### Main Execution Pipeline

The main execution block processes all configured experiments automatically:

```mermaid
graph TD
    subgraph "Main Execution Flow"
        MainBlock["if __name__ == '__main__'"]
        
        subgraph "Configuration"
            ArgParsing["Command Line Arguments<br/>sys.argv[1]"]
            DirectorySetup["Log Directory Setup<br/>resource/exps/"]
            FilePatterns["File Pattern Definition<br/>/model/logs.p"]
        end
        
        subgraph "Experiment Processing"
            ExpIteration["for name, config in experiments.exps.items()"]
            FileLoading["Load Pickled Data<br/>pickle.load(f)"]
            ErrorHandling["Handle EOFError<br/>for file continuation"]
        end
        
        subgraph "Analysis Generation"
            SplitDetermination["Determine train/test split<br/>config.TEST"]
            AccumGeneration["Generate accumulation map<br/>makeAccum(config)"]
            IndividualAnalysis["Run individual() analysis"]
        end
        
        subgraph "Output and Logging"
            ProgressTracking["Print blob lengths"]
            SuccessLogging["Print success messages"]
            ErrorReporting["Print error messages"]
        end
    end
    
    MainBlock --> ArgParsing
    ArgParsing --> DirectorySetup
    DirectorySetup --> FilePatterns
    
    FilePatterns --> ExpIteration
    ExpIteration --> FileLoading
    FileLoading --> ErrorHandling
    
    ErrorHandling --> SplitDetermination
    SplitDetermination --> AccumGeneration
    AccumGeneration --> IndividualAnalysis
    
    IndividualAnalysis --> ProgressTracking
    ProgressTracking --> SuccessLogging
    SuccessLogging --> ErrorReporting
```

**Complete Analysis Pipeline Execution**

### Directory Structure and Output Organization

The system creates organized directory structures for experiment outputs:

| Directory Level | Purpose | Example |
|----------------|---------|---------|
| `resource/exps/` | Root experiment directory | Base path |
| `experiment_name/` | Individual experiment folder | `law_vs_chaos/` |
| `train/` or `test/` | Training vs testing data | Based on `config.TEST` |
| `*.png` | Generated plot files | `population_0.png` |

Sources: [figures.py:129-157]()

## Integration Points

### Experiment Configuration Integration

The analysis system integrates with the experiment configuration system through the `experiments.exps` dictionary, which provides access to all configured experiments and their parameters.

### Logging System Integration

The system depends on the `InkWell` logging infrastructure from `forge.blade.lib.log` to extract meaningful statistics from raw agent behavior data.

### Color and Styling Integration

The system uses the `Neon` color system from `forge.blade.lib.enums` to provide consistent, readable visualizations across all generated plots.

Sources: [figures.py:1-14]()

---

# Page: Developer Reference

# Developer Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [forge/__init__.py](forge/__init__.py)
- [forge/blade/__init__.py](forge/blade/__init__.py)
- [forge/blade/core/__init__.py](forge/blade/core/__init__.py)

</details>



This document provides technical reference information for developers working with or extending the Neural MMO codebase. It covers module organization, key extension points, API patterns, and development guidelines.

For information about running simulations and basic usage, see [Getting Started](#2). For details about specific system components, refer to the individual system documentation pages ([Core Architecture](#3), [Entity System](#4), [Action System](#5), etc.).

## Module Structure and Organization

Neural MMO follows a hierarchical module structure with clear separation of concerns. The codebase is organized into several major subsystems, each with distinct responsibilities.

### Core Module Hierarchy

```mermaid
graph TD
    forge["forge/"] --> blade["blade/"]
    blade --> core["core/"]
    blade --> entity["entity/"]
    blade --> action["action/"]
    blade --> item["item/"]
    blade --> trinity["trinity/"]
    
    core --> env["env.py<br/>Env"]
    core --> map["map.py<br/>Map"]
    core --> realm["realm.py<br/>VecEnvRealm, NativeRealm"]
    core --> tile["tile.py<br/>Tile"]
    core --> config["config.py<br/>Config"]
    
    entity --> entity_base["entity.py<br/>Entity"]
    entity --> player["player.py<br/>Player"]
    entity --> npc["npc.py<br/>NPC"]
    
    action --> action_tree["action_tree.py<br/>ActionTree"]
    action --> action_v2["action_v2.py<br/>ActionV2"]
    action --> move["move.py<br/>Move"]
    action --> attack["attack/<br/>Melee, Range, Mage"]
    
    item --> item_base["item.py<br/>Item"]
    item --> armor["armor.py<br/>Armor"]
    item --> food["food.py<br/>Food"]
    item --> weapon["weapon.py<br/>Weapons"]
    
    trinity --> pantheon["pantheon.py<br/>Pantheon"]
    trinity --> god["god.py<br/>God"]
    trinity --> sword["sword.py<br/>Sword"]
    trinity --> ann["ann.py<br/>ANN"]
```

**Main Module Structure:**
- `forge/` - Root package
- `forge/blade/` - Core simulation components
- `forge/blade/core/` - Environment, world, and orchestration
- `forge/blade/entity/` - Agent and character systems
- `forge/blade/action/` - Action definitions and processing
- `forge/blade/item/` - Item system and economy
- `forge/trinity/` - AI research framework

Sources: [forge/__init__.py:1](), [forge/blade/__init__.py:1](), [forge/blade/core/__init__.py:1-4]()

### Import Patterns and Dependencies

The codebase follows consistent import patterns with core modules exposing their main classes through `__init__.py` files.

**Core Module Exports:**

| Module | Exported Classes | Purpose |
|--------|------------------|---------|
| `forge.blade.core` | `Env`, `Map`, `VecEnvRealm`, `NativeRealm`, `Tile` | Simulation engine components |
| `forge.blade.entity` | `Entity`, `Player`, `NPC` | Agent and character types |
| `forge.blade.action` | `ActionTree`, `ActionV2`, action implementations | Action system |
| `forge.blade.item` | Item types and management | Equipment and economy |
| `forge.trinity` | `Pantheon`, `God`, `Sword`, `ANN` | AI research framework |

Sources: [forge/blade/core/__init__.py:1-4]()

## Key Extension Points

Neural MMO provides several well-defined extension points for customizing and extending functionality.

### Configuration Extension

```mermaid
graph LR
    BaseConfig["Config<br/>(base class)"] --> CustomConfig["Custom Config<br/>(inheritance)"]
    CustomConfig --> parameters["Parameter Overrides<br/>• Map size<br/>• Entity counts<br/>• Game mechanics"]
    CustomConfig --> experiments["Experiment Types<br/>• Law vs Chaos<br/>• Custom scenarios"]
    
    parameters --> env_creation["Environment Creation"]
    experiments --> env_creation
```

**Configuration Extension Points:**
- Inherit from base `Config` class
- Override parameter methods for custom game mechanics
- Define new experiment types with different rule sets
- Customize map generation and entity spawning parameters

Sources: Configuration system analysis from high-level architecture

### Entity Type Extension

```mermaid
graph TD
    Entity["Entity<br/>(base class)"] --> custom_entity["Custom Entity Types"]
    Player["Player<br/>(player agents)"] --> custom_player["Custom Player Variants"]
    NPC["NPC<br/>(scripted agents)"] --> custom_npc["Custom NPC Behaviors"]
    
    custom_entity --> lifecycle["Lifecycle Methods<br/>• spawn()<br/>• update()<br/>• die()"]
    custom_player --> ai_integration["AI Integration<br/>• decision_making()<br/>• action_selection()"]
    custom_npc --> behavior_scripts["Behavior Scripts<br/>• movement_patterns()<br/>• interaction_logic()"]
```

**Entity Extension Points:**
- Inherit from `Entity` base class for new agent types
- Override `Player` class for custom player behaviors
- Extend `NPC` class for new scripted agent types
- Implement custom AI decision-making logic

Sources: Entity system analysis from high-level architecture

### Action System Extension

```mermaid
graph LR
    ActionTree["ActionTree<br/>(action registry)"] --> new_actions["New Action Types"]
    ActionV2["ActionV2<br/>(action interface)"] --> action_impl["Action Implementation<br/>• execute()<br/>• validate()<br/>• effects()"]
    
    new_actions --> registration["Action Registration<br/>• Add to tree<br/>• Define arguments<br/>• Set prerequisites"]
    action_impl --> world_effects["World Effects<br/>• Entity updates<br/>• Environment changes<br/>• Resource consumption"]
```

**Action Extension Points:**
- Add new action types to `ActionTree`
- Implement `ActionV2` interface for custom actions
- Define action arguments and validation logic
- Implement world state modification effects

Sources: Action system analysis from high-level architecture

## API Patterns and Interfaces

Neural MMO implements consistent API patterns across its major systems.

### Dual API Architecture

```mermaid
graph TB
    client["Client Code"] --> api_choice{"API Choice"}
    
    api_choice -->|Research/Custom| native["Native API<br/>forge.blade"]
    api_choice -->|Standard RL| vecenv["VecEnv API<br/>gym interface"]
    
    native --> trinity_integration["Trinity Integration<br/>• Pantheon<br/>• God<br/>• Sword"]
    vecenv --> gym_integration["Gym Integration<br/>• step()<br/>• reset()<br/>• render()"]
    
    trinity_integration --> realm_native["NativeRealm"]
    gym_integration --> realm_vecenv["VecEnvRealm"]
    
    realm_native --> core_simulation["Core Simulation<br/>• Env<br/>• Map<br/>• Entities"]
    realm_vecenv --> core_simulation
```

**API Design Principles:**
- **Native API**: Direct access to all simulation components for research
- **VecEnv API**: Gym-compatible interface for standard RL workflows
- **Realm Pattern**: Orchestration layer that adapts APIs to core simulation
- **Consistent Interfaces**: Common patterns across action, entity, and environment APIs

Sources: API architecture analysis from system diagrams

### Factory Pattern Usage

```mermaid
graph LR
    smith["smith Factory"] --> env_creation["Environment Creation"]
    env_creation --> native_env["Native Environment<br/>• Trinity integration<br/>• Direct control"]
    env_creation --> vecenv_env["VecEnv Environment<br/>• Gym interface<br/>• Standard RL"]
    
    config_input["Configuration"] --> smith
    api_type["API Type"] --> smith
    
    native_env --> simulation["Core Simulation"]
    vecenv_env --> simulation
```

**Factory Pattern Benefits:**
- Consistent environment creation across API types
- Configuration-driven instantiation
- Separation of creation logic from simulation logic
- Support for different execution modes

Sources: Factory pattern analysis from system architecture

## Development Workflow Considerations

### Testing and Debugging

**Key Testing Entry Points:**
- `Forge.py` - Main simulation orchestrator for integration testing
- Individual module tests for unit testing
- Configuration validation for parameter testing
- API compatibility testing across Native and VecEnv interfaces

**Debugging Strategies:**
- Use `experiments.py` for controlled test scenarios
- Leverage built-in statistics and logging systems
- Utilize visualization tools in `figures.py` for analysis
- Monitor entity lifecycle through realm orchestration

### Performance Considerations

**Optimization Points:**
- Tile-based spatial indexing for efficient entity queries
- Batch processing in action execution
- Memory management in entity lifecycle
- Vectorized operations in neural network integration

**Scaling Factors:**
- Map size affects memory usage and spatial queries
- Entity count impacts simulation step performance
- Action complexity influences processing time
- Neural network size affects AI decision speed

Sources: Performance considerations derived from system architecture analysis

### Extension Development Guidelines

**Best Practices:**
1. **Inherit from Base Classes**: Use provided base classes (`Entity`, `ActionV2`, `Config`) for consistency
2. **Follow Module Structure**: Place extensions in appropriate module hierarchy
3. **Implement Required Interfaces**: Ensure compatibility with existing APIs
4. **Test Across API Types**: Verify functionality works with both Native and VecEnv APIs
5. **Document Configuration Changes**: Update configuration schemas for new parameters

**Common Extension Patterns:**
- Configuration inheritance for experiment variants
- Entity subclassing for new agent types
- Action registration for new behaviors
- Hook system usage for item and skill extensions

Sources: Development patterns derived from module structure and extension point analysis
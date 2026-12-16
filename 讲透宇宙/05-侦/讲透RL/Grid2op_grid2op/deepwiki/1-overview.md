<!-- source: DeepWiki mcp.deepwiki.com · repo Grid2op/grid2op · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG.rst](CHANGELOG.rst)
- [Dockerfile](Dockerfile)
- [MANIFEST.in](MANIFEST.in)
- [docs/conf.py](docs/conf.py)
- [docs/grid2op.rst](docs/grid2op.rst)
- [docs/index.rst](docs/index.rst)
- [docs/mdp.rst](docs/mdp.rst)
- [docs/modeled_elements.rst](docs/modeled_elements.rst)
- [docs/quickstart.rst](docs/quickstart.rst)
- [grid2op/Converter/BackendConverter.py](grid2op/Converter/BackendConverter.py)
- [grid2op/Space/GridObjects.py](grid2op/Space/GridObjects.py)
- [grid2op/Space/SerializableSpace.py](grid2op/Space/SerializableSpace.py)
- [grid2op/__init__.py](grid2op/__init__.py)
- [grid2op/tests/BaseBackendTest.py](grid2op/tests/BaseBackendTest.py)
- [grid2op/tests/helper_list_test.py](grid2op/tests/helper_list_test.py)
- [grid2op/tests/test_Action.py](grid2op/tests/test_Action.py)
- [grid2op/tests/test_Agent.py](grid2op/tests/test_Agent.py)
- [grid2op/tests/test_Environment.py](grid2op/tests/test_Environment.py)
- [grid2op/tests/test_Observation.py](grid2op/tests/test_Observation.py)
- [grid2op/tests/test_PandaPowerBackend.py](grid2op/tests/test_PandaPowerBackend.py)
- [grid2op/tests/test_Rules.py](grid2op/tests/test_Rules.py)
- [setup.py](setup.py)
- [utils/make_release.py](utils/make_release.py)
- [utils/templateDockerFile](utils/templateDockerFile)
- [utils/templateDockerFile_light](utils/templateDockerFile_light)
- [utils/templateDockerFile_test](utils/templateDockerFile_test)

</details>



This document provides a high-level technical overview of Grid2Op, a Python framework for power system simulation and sequential decision making. It covers the main architectural components, core workflows, and how the codebase is organized to support reinforcement learning research on power grids.

For specific implementation details of individual modules, see the dedicated pages for each component. For installation and basic usage, see [Getting Started](#2).

## What is Grid2Op

Grid2Op is a modular Python framework designed to model sequential decision making on power grids, primarily serving as a testbed for reinforcement learning agents that control power system operations. The framework abstracts power grid operations into a Markov Decision Process (MDP) where agents observe grid states, take actions to modify grid topology or generation dispatch, and receive rewards based on system performance.

The framework is backend-agnostic, meaning it can work with different power flow solvers while maintaining a consistent interface for agents. This separation allows researchers to focus on control algorithms without being tied to specific power system simulation tools.

**Sources:** [grid2op/__init__.py:10-12](), [docs/index.rst:12-18](), [setup.py:105]()

## Core Architecture

Grid2Op follows a layered architecture with distinct separation of concerns between simulation, agent interface, and external integrations:

### High-Level System Components

```mermaid
graph TB
    subgraph "Core Simulation Engine"
        ENV["Environment<br/>Central Orchestrator"]
        BACKEND["Backend<br/>Power Flow Computation"]
        CHRONICS["ChronicsHandler<br/>Time Series Data"]
        GRIDOBJ["GridObjects<br/>Static Grid Info"]
    end
    
    subgraph "Agent Interface Layer"
        ACTION["Action System<br/>Grid Modifications"]
        OBS["Observation System<br/>Grid State Info"]
        REWARD["Reward System<br/>Performance Evaluation"]
        RULES["Rules System<br/>Action Validation"]
    end
    
    subgraph "RL Framework Integration"
        GYMCOMPAT["GymEnv Wrapper<br/>OpenAI Gym/Gymnasium"]
        SPACES["Action/Observation Spaces<br/>ML-Compatible Formats"]
        CONVERTERS["Converters<br/>Data Transformation"]
    end
    
    subgraph "Environment Management"
        MAKE["grid2op.make()<br/>Environment Factory"]
        RUNNER["Runner<br/>Simulation Execution"]
        EPISODES["EpisodeData<br/>Result Storage"]
        MULTIMIX["MultiMixEnvironment<br/>Multi-Scenario Training"]
    end
    
    ENV --> BACKEND
    ENV --> CHRONICS
    ENV --> GRIDOBJ
    ENV --> ACTION
    ENV --> OBS
    ENV --> REWARD
    ENV --> RULES
    
    MAKE --> ENV
    RUNNER --> ENV
    RUNNER --> EPISODES
    
    GYMCOMPAT --> ENV
    GYMCOMPAT --> SPACES
    SPACES --> CONVERTERS
    
    MULTIMIX --> ENV
```

**Sources:** [grid2op/__init__.py:16-45](), [grid2op/Space/GridObjects.py:44-199](), [grid2op/tests/test_Environment.py:19-26]()

### Core Simulation Loop

The central simulation follows a standard RL pattern where the `Environment` class orchestrates interactions between all components:

```mermaid
graph LR
    AGENT["Agent<br/>Decision Maker"]
    ENV["Environment<br/>env.step()"]
    
    AGENT -->|"BaseAction"| ENV
    ENV -->|"BaseObservation,<br/>reward, done, info"| AGENT
    
    subgraph "Environment Internal Processing"
        BACKEND["Backend<br/>runpf()"]
        CHRONICS["ChronicsHandler<br/>next_time_step()"]
        RULES["RulesChecker<br/>legal_action()"]
        REWARD_CALC["BaseReward<br/>__call__()"]
    end
    
    ENV --> BACKEND
    ENV --> CHRONICS
    ENV --> RULES
    ENV --> REWARD_CALC
```

**Sources:** [grid2op/tests/test_Environment.py:184-188](), [grid2op/tests/BaseBackendTest.py:225-232]()

## Key Components

### Environment and Backend System

The `Environment` class serves as the central coordinator, while `Backend` implementations handle power flow computations. The framework supports multiple backends including `PandaPowerBackend` and `LightSimBackend`.

```mermaid
graph TB
    subgraph "Environment Layer"
        ENV["Environment<br/>Central Controller"]
        PARAMS["Parameters<br/>Game Configuration"]
        OPPONENT["Opponent<br/>Adversarial Actions"]
    end
    
    subgraph "Backend Layer"
        BACKEND["Backend (Abstract)"]
        PANDAPOWER["PandaPowerBackend<br/>pandapower solver"]
        LIGHTSIM["LightSimBackend<br/>lightsim2grid solver"]
        CONVERTER["BackendConverter<br/>Backend Mapping"]
    end
    
    subgraph "Data Layer"
        GRIDOBJECTS["GridObjects<br/>Static Grid Information"]
        CHRONICS["ChronicsHandler<br/>Time Series Management"]
    end
    
    ENV --> BACKEND
    ENV --> PARAMS
    ENV --> OPPONENT
    
    BACKEND --> PANDAPOWER
    BACKEND --> LIGHTSIM
    BACKEND --> CONVERTER
    
    BACKEND --> GRIDOBJECTS
    ENV --> CHRONICS
```

**Sources:** [grid2op/tests/test_Environment.py:38-50](), [grid2op/tests/test_PandaPowerBackend.py:16](), [grid2op/Converter/BackendConverter.py:27-86]()

### Action and Observation System

Actions represent modifications agents can make to the grid (topology changes, generator dispatch, line status), while observations provide the current grid state. The `GridObjects` class defines the static structure that both systems build upon.

```mermaid
graph TB
    subgraph "Static Grid Structure"
        GRIDOBJ["GridObjects<br/>name_line, name_gen, name_load<br/>n_line, n_gen, n_load<br/>sub_info, dim_topo"]
    end
    
    subgraph "Action System"
        ACTIONSPACE["ActionSpace<br/>sample(), legal_action()"]
        BASEACTION["BaseAction<br/>set_bus, change_bus<br/>set_line_status, redispatch"]
        COMPLETEACTION["CompleteAction<br/>Concrete Implementation"]
    end
    
    subgraph "Observation System"
        OBSSPACE["ObservationSpace<br/>observation template"]
        BASEOBS["BaseObservation<br/>prod_p, load_p, line_status<br/>topo_vect, rho"]
        COMPLETEOBS["CompleteObservation<br/>Concrete Implementation"]
    end
    
    GRIDOBJ --> ACTIONSPACE
    GRIDOBJ --> OBSSPACE
    ACTIONSPACE --> BASEACTION
    BASEACTION --> COMPLETEACTION
    OBSSPACE --> BASEOBS
    BASEOBS --> COMPLETEOBS
```

**Sources:** [grid2op/Space/GridObjects.py:200-304](), [grid2op/tests/test_Action.py:30-46](), [grid2op/tests/test_Observation.py:21-28]()

### Time Series and Data Management

The framework handles time-varying data through `ChronicsHandler` and various time series classes that provide load/generation forecasts and grid modifications over time.

```mermaid
graph TB
    subgraph "Time Series Sources"
        CSV["CSV Files<br/>load_p.csv, prod_p.csv"]
        NPY["NumPy Arrays<br/>FromNPY"]
        CHRONIX["Chronix2Grid<br/>Generated Scenarios"]
        HANDLERS["Custom Handlers<br/>FromHandlers"]
    end
    
    subgraph "Data Processing"
        CHRONICSHANDLER["ChronicsHandler<br/>chronicsClass, path<br/>next_time_step()"]
        MULTIFOLDER["Multifolder<br/>Episode Management"]
        CACHE["MultifolderWithCache<br/>Performance Optimization"]
    end
    
    subgraph "Grid State Management"
        GRIDSTATE["GridStateFromFile<br/>State Loading"]
        CHANGENOTHING["ChangeNothing<br/>Static Scenarios"]
        FROMEPISODE["FromOneEpisodeData<br/>Replay Data"]
    end
    
    CSV --> CHRONICSHANDLER
    NPY --> CHRONICSHANDLER
    CHRONIX --> CHRONICSHANDLER
    HANDLERS --> CHRONICSHANDLER
    
    CHRONICSHANDLER --> MULTIFOLDER
    MULTIFOLDER --> CACHE
    
    CHRONICSHANDLER --> GRIDSTATE
    CHRONICSHANDLER --> CHANGENOTHING
    CHRONICSHANDLER --> FROMEPISODE
```

**Sources:** [grid2op/tests/test_Environment.py:45-50](), [CHANGELOG.rst:546-548]()

## Environment Creation and Execution

### Environment Factory System

Grid2Op provides a factory pattern through `grid2op.make()` for creating environments with different configurations and datasets.

```mermaid
graph TB
    subgraph "User Entry Points"
        MAKE_CALL["grid2op.make(env_name)"]
        MAKE_PATH["make_from_dataset_path(path)"]
        UPDATE["update_env()"]
        LIST["list_available_*_env()"]
    end
    
    subgraph "Environment Factory"
        MAKE["Make Module<br/>MakeEnv.py"]
        DOWNLOAD["Download System<br/>Dataset Management"]
        CONFIG["Config Loading<br/>Parameter Validation"]
    end
    
    subgraph "Environment Types"
        SINGLE["Standard Environment"]
        MULTIMIX["MultiMixEnvironment<br/>Multiple Scenarios"]
        TIMEDOUT["TimedOutEnvironment<br/>Time Constraints"]
        MASKED["MaskedEnvironment<br/>Line Masking"]
    end
    
    MAKE_CALL --> MAKE
    MAKE_PATH --> MAKE
    UPDATE --> DOWNLOAD
    LIST --> MAKE
    
    MAKE --> CONFIG
    MAKE --> DOWNLOAD
    
    MAKE --> SINGLE
    MAKE --> MULTIMIX
    SINGLE --> TIMEDOUT
    SINGLE --> MASKED
```

**Sources:** [grid2op/__init__.py:48-55](), [CHANGELOG.rst:458]()

### Simulation Execution

The `Runner` class provides batch simulation capabilities for evaluating agents across multiple episodes and scenarios.

```mermaid
graph TB
    subgraph "Execution Control"
        RUNNER["Runner<br/>run(), run_one_episode()"]
        MULTIPROC["MultiProcess<br/>Parallel Execution"]
        TIMEOUT["Timeout Management"]
    end
    
    subgraph "Data Storage"
        EPISODES["EpisodeData<br/>observations, actions, rewards"]
        EPISODEREPLAY["EpisodeReplay<br/>Analysis Tools"]
        STORAGE["Result Storage<br/>Disk Persistence"]
    end
    
    subgraph "Environment Management"
        ENV["Environment Instance"]
        AGENT["Agent Instance"]
        CHRONICS["Time Series Data"]
    end
    
    RUNNER --> ENV
    RUNNER --> AGENT
    RUNNER --> CHRONICS
    RUNNER --> MULTIPROC
    RUNNER --> TIMEOUT
    
    RUNNER --> EPISODES
    EPISODES --> EPISODEREPLAY
    EPISODES --> STORAGE
```

**Sources:** [CHANGELOG.rst:329-332](), [CHANGELOG.rst:396]()

## Integration Points

### RL Framework Compatibility

Grid2Op provides seamless integration with standard RL frameworks through gymnasium-compatible wrappers and space converters.

| Component | Purpose | Key Classes |
|-----------|---------|-------------|
| `GymEnv` | Gymnasium wrapper | `env.action_space`, `env.observation_space` |
| `BoxGymObsSpace` | Continuous observation spaces | Flattened vector representations |
| `DiscreteActSpace` | Discrete action spaces | Enumerated action sets |
| `MultiDiscreteActSpace` | Hybrid action spaces | Multiple discrete dimensions |

**Sources:** [setup.py:52-57](), [CHANGELOG.rst:40-58]()

### Backend Ecosystem

The framework supports multiple power flow solvers through a common `Backend` interface, enabling users to switch between different simulation engines while maintaining consistent agent interfaces.

| Backend | Description | Use Case |
|---------|-------------|----------|
| `PandaPowerBackend` | pandapower-based solver | Default, full feature support |
| `LightSimBackend` | lightsim2grid high-performance | Fast simulation, large grids |
| `BackendConverter` | Backend mapping/translation | Cross-backend compatibility |

**Sources:** [grid2op/tests/test_PandaPowerBackend.py:16](), [grid2op/Converter/BackendConverter.py:86-104]()

This architecture enables Grid2Op to serve as a flexible platform for power system research, supporting everything from simple rule-based controllers to sophisticated deep reinforcement learning agents while maintaining consistent interfaces and data representations across different use cases.

---


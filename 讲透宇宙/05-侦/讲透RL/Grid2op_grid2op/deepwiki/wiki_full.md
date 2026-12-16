# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [MANIFEST.in](MANIFEST.in)
- [docs/conf.py](docs/conf.py)
- [docs/makeenv.rst](docs/makeenv.rst)
- [getting_started/00_Introduction.ipynb](getting_started/00_Introduction.ipynb)
- [getting_started/00_SmallExample.ipynb](getting_started/00_SmallExample.ipynb)
- [getting_started/01_Grid2opFramework.ipynb](getting_started/01_Grid2opFramework.ipynb)
- [getting_started/02_Observation.ipynb](getting_started/02_Observation.ipynb)
- [getting_started/03_Action.ipynb](getting_started/03_Action.ipynb)
- [getting_started/04_TrainingAnAgent.ipynb](getting_started/04_TrainingAnAgent.ipynb)
- [getting_started/05_StudyYourAgent.ipynb](getting_started/05_StudyYourAgent.ipynb)
- [getting_started/06_Redispatching_Curtailment.ipynb](getting_started/06_Redispatching_Curtailment.ipynb)
- [getting_started/07_MultiEnv.ipynb](getting_started/07_MultiEnv.ipynb)
- [getting_started/08_PlottingCapabilities.ipynb](getting_started/08_PlottingCapabilities.ipynb)
- [getting_started/09_EnvironmentModifications.ipynb](getting_started/09_EnvironmentModifications.ipynb)
- [getting_started/10_StorageUnits.ipynb](getting_started/10_StorageUnits.ipynb)
- [getting_started/11_IntegrationWithExistingRLFrameworks.ipynb](getting_started/11_IntegrationWithExistingRLFrameworks.ipynb)
- [grid2op/__init__.py](grid2op/__init__.py)
- [grid2op/tests/helper_list_test.py](grid2op/tests/helper_list_test.py)
- [grid2op/tests/test_notebooks_getting_started.py](grid2op/tests/test_notebooks_getting_started.py)
- [setup.py](setup.py)
- [utils/make_release.py](utils/make_release.py)
- [utils/templateDockerFile](utils/templateDockerFile)
- [utils/templateDockerFile_light](utils/templateDockerFile_light)
- [utils/templateDockerFile_test](utils/templateDockerFile_test)

</details>



This document covers the basic installation, setup, and initial usage of Grid2Op for new users. It introduces the core concepts and provides essential examples to get you up and running with power grid simulations and reinforcement learning environments.

For advanced simulation features and multi-environment training, see [Multi-Environment Training](#4.3). For detailed action and observation manipulation, see [Actions and Observations](#3.2). For integration with machine learning frameworks, see [RL Framework Integration](#5).

## Installation and Setup

Grid2Op can be installed via pip with various optional dependencies depending on your use case.

### Basic Installation

```bash
pip install grid2op
```

### Installation with Optional Features

For a complete installation with visualization, faster backends, and RL framework compatibility:

```bash
pip install grid2op[optional]
```

The package includes several optional dependency groups as defined in [setup.py:37-84]():

- `optional`: Includes visualization tools, faster backends, and utility packages
- `gym`/`gymnasium`: For OpenAI Gym/Gymnasium compatibility  
- `docs`: Documentation building dependencies
- `test`: Testing and development dependencies

### System Requirements

Grid2Op requires Python 3.8 or higher and has core dependencies on numpy, scipy, pandas, and pandapower for power flow computations [setup.py:25-36]().

Sources: [setup.py:1-127](), [grid2op/__init__.py:14]()

## Basic Usage Workflow

The fundamental Grid2Op workflow involves creating an environment, resetting it to get initial observations, and stepping through time by applying actions.

### Environment Creation Flow

```mermaid
graph TD
    User["User Code"] --> make["grid2op.make()"]
    make --> EnvFactory["Environment Factory"]
    EnvFactory --> Backend["Backend System"]
    EnvFactory --> Chronics["Time Series Data"]
    EnvFactory --> Spaces["Action/Observation Spaces"]
    
    Backend --> Environment["Grid2Op Environment"]
    Chronics --> Environment
    Spaces --> Environment
    
    Environment --> reset["env.reset()"]
    Environment --> step["env.step(action)"]
    
    reset --> InitialObs["Initial Observation"]
    step --> StepResults["obs, reward, done, info"]
```

### Core Interaction Loop

```mermaid
graph LR
    Agent["Agent"] --> ActionSpace["action_space()"]
    ActionSpace --> Action["BaseAction"]
    Action --> step["env.step()"]
    step --> Observation["BaseObservation"]
    step --> Reward["reward"]
    step --> Done["done"]
    step --> Info["info"]
    
    Observation --> Agent
    Reward --> Agent
    Done --> Agent
```

Sources: [grid2op/__init__.py:48-55](), [getting_started/01_Grid2opFramework.ipynb:98-103]()

## Creating Your First Environment

The primary entry point for Grid2Op is the `grid2op.make()` function, which creates and configures a complete simulation environment.

### Basic Environment Creation

```python
import grid2op

# Create a test environment  
env = grid2op.make("l2rpn_case14_sandbox", test=True)

# Get initial state
obs = env.reset()

# Take a do-nothing action
action = env.action_space()
obs, reward, done, info = env.step(action)
```

### Available Environments

You can list available environments using the utility functions exported by the main module [grid2op/__init__.py:38-44]():

```python
# List environments available for download
remote_envs = grid2op.list_available_remote_env()

# List already downloaded environments  
local_envs = grid2op.list_available_local_env()

# List test environments included with the package
test_envs = grid2op.list_available_test_env()
```

### Environment Configuration

The `make` function accepts numerous parameters for customization [docs/makeenv.rst:133-162]():

```python
env = grid2op.make(
    "l2rpn_case14_sandbox",
    backend=LightSimBackend(),  # Faster power flow solver
    reward_class=EconomicReward,  # Custom reward function
    param=custom_parameters,  # Game configuration parameters
    test=False  # Use full dataset (will download if needed)
)
```

Sources: [grid2op/__init__.py:48-55](), [docs/makeenv.rst:17-23](), [getting_started/01_Grid2opFramework.ipynb:98-143]()

## Key System Components

Grid2Op is built around several core classes that handle different aspects of the power grid simulation.

### Main Classes and Entry Points

```mermaid
graph TB
    subgraph "User Interface"
        make["grid2op.make()"]
        update_env["grid2op.update_env()"]
        list_envs["grid2op.list_available_*_env()"]
    end
    
    subgraph "Core Classes"
        Environment["Environment"]
        Action["Action"] 
        Observation["Observation"]
        Backend["Backend"]
        Chronics["Chronics"]
        Parameters["Parameters"]
        Reward["Reward"]
        Runner["Runner"]
    end
    
    subgraph "Specialized Systems"
        Agent["Agent"]
        PlotGrid["PlotGrid"]
        Episode["Episode"]
        VoltageControler["VoltageControler"]
    end
    
    make --> Environment
    Environment --> Action
    Environment --> Observation  
    Environment --> Backend
    Environment --> Chronics
    Environment --> Parameters
    Environment --> Reward
    
    Runner --> Environment
    Agent --> Action
    PlotGrid --> Observation
```

### Core Workflow Components

The main simulation loop involves these key interactions:

1. **Environment**: Central orchestrator that manages the power grid state
2. **Action**: Represents modifications to the grid (topology changes, redispatch, etc.)  
3. **Observation**: Contains the current state of the grid (flows, voltages, topology)
4. **Backend**: Handles power flow computations (PandaPowerBackend, LightSimBackend)
5. **Chronics**: Manages time series data for loads and generation

Sources: [grid2op/__init__.py:16-45](), [getting_started/01_Grid2opFramework.ipynb:75-94]()

## Basic Action and Observation Usage

### Creating Actions

Actions are created through the environment's action space and can modify various grid elements:

```python
# Get the action space
action_space = env.action_space

# Create a do-nothing action
do_nothing = action_space()

# Create actions using dictionaries
line_action = action_space({"set_line_status": [(0, 1)]})  # Connect line 0
topo_action = action_space({"set_bus": {"loads_id": [(0, 2)]}})  # Move load 0 to bus 2
```

### Reading Observations

Observations provide comprehensive information about the grid state:

```python
# Access basic grid information
print(f"Number of generators: {obs.n_gen}")
print(f"Number of loads: {obs.n_load}")  
print(f"Number of powerlines: {obs.n_line}")

# Check power flows and topology
line_flows = obs.rho  # Line loading as percentage of thermal limit
topology = obs.topo_vect  # Bus assignment for all grid elements
```

Sources: [getting_started/03_Action.ipynb:224-288](), [getting_started/02_Observation.ipynb:136-226]()

## Command Line Interface

Grid2Op provides several command line utilities for environment management and testing [setup.py:118-124]():

```bash
# Download environments
grid2op.download

# Test installation  
grid2op.testinstall

# Replay episodes
grid2op.replay

# Main CLI interface
grid2op.main
```

Sources: [setup.py:117-124]()

## Performance Optimization

For better simulation performance, especially during training:

### Using Faster Backends

```python
from lightsim2grid import LightSimBackend

env = grid2op.make("env_name", backend=LightSimBackend())
```

### Environment Caching

The system supports caching downloaded environments locally. The default cache location can be queried and modified:

```python
# Get current cache directory
cache_dir = grid2op.get_current_local_dir()

# Change cache directory  
grid2op.change_local_dir("/custom/path")
```

Sources: [docs/makeenv.rst:105-128](), [getting_started/04_TrainingAnAgent.ipynb:147-159]()

## Next Steps

After setting up your basic environment:

1. **Learn the Grid2Op Framework**: Explore [Core Environment System](#3) for detailed understanding of the simulation engine
2. **Practice with Actions**: See [Actions and Observations](#3.2) for comprehensive action manipulation
3. **Train Agents**: Follow [RL Framework Integration](#5) for machine learning integration
4. **Run Simulations**: Use [Simulation and Execution](#4) for batch experiments and analysis
5. **Visualize Results**: Check [Visualization and Analysis](#7) for plotting and analysis tools

The `getting_started/` directory contains detailed Jupyter notebooks demonstrating these concepts with hands-on examples.

Sources: [getting_started/](), [grid2op/__init__.py:1-63]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [Dockerfile](Dockerfile)
- [MANIFEST.in](MANIFEST.in)
- [docs/conf.py](docs/conf.py)
- [grid2op/__init__.py](grid2op/__init__.py)
- [grid2op/tests/helper_list_test.py](grid2op/tests/helper_list_test.py)
- [grid2op/tests/test_BackendAction.py](grid2op/tests/test_BackendAction.py)
- [grid2op/tests/test_soft_overflows.py](grid2op/tests/test_soft_overflows.py)
- [setup.py](setup.py)
- [utils/make_release.py](utils/make_release.py)
- [utils/templateDockerFile](utils/templateDockerFile)
- [utils/templateDockerFile_light](utils/templateDockerFile_light)
- [utils/templateDockerFile_test](utils/templateDockerFile_test)

</details>



This document covers the installation process, dependency management, and initial configuration for Grid2Op. It explains how to install the framework, verify the installation, and set up the development environment.

For information about creating and using environments after installation, see [Basic Usage Examples](#2.2). For details about the package structure and development setup, see [Package Structure and Dependencies](#9.1).

## System Requirements

Grid2Op requires Python 3.8 or higher and supports multiple operating systems through its CI/CD pipeline. The framework is tested on Linux, macOS, and Windows platforms.

**Python Version Support:**
- Python 3.8, 3.9, 3.10, 3.11, 3.12
- Python 3.7 support was deprecated
- Python 3.13 support is in development

**Platform Support:**
- Linux (Ubuntu and CentOS via manylinux)
- macOS (latest)
- Windows (Windows 2019+)

Sources: [setup.py:90-104](), [.github/workflows/main.yml:20-50](), [setup.py:110]()

## Installation Methods

### Standard Installation

The simplest way to install Grid2Op is using pip:

```bash
pip install grid2op
```

### Development Installation

For development or to access the latest features:

```bash
git clone https://github.com/Grid2Op/grid2op.git
cd grid2op
pip install -e .
```

### Installation with Optional Dependencies

Grid2Op provides several optional dependency groups for different use cases:

```bash
# Install with optional features
pip install grid2op[optional]

# Install with specific extras
pip install grid2op[gym,plot,docs]
```

Sources: [setup.py:37-84](), [setup.py:114-115]()

## Dependency Architecture

```mermaid
graph TD
    subgraph "Core Dependencies"
        NUMPY["numpy"]
        SCIPY["scipy>=1.4.1"]
        PANDAS["pandas>=1.0.3"]
        PANDAPOWER["pandapower>=2.2.2,<3"]
        TQDM["tqdm>=4.45.0"]
        NETWORKX["networkx>=2.4"]
        REQUESTS["requests>=2.23.0"]
        PACKAGING["packaging"]
        TYPING["typing_extensions"]
    end
    
    subgraph "Optional Dependencies"
        MATPLOTLIB["matplotlib>=3.2.1"]
        PLOTLY["plotly>=4.5.4"]
        NUMBA["numba>=0.48.0"]
        JUPYTER["jupyter-client>=6.1.0"]
        LIGHTSIM["lightsim2grid"]
        PSUTIL["psutil>=5.7.0"]
    end
    
    subgraph "RL Framework Support"
        GYM["gym>=0.17.2"]
        GYMNASIUM["gymnasium"]
    end
    
    subgraph "Documentation"
        SPHINX["sphinx<7.0.0,>=2.4.4"]
        NUMPYDOC["numpydoc>=0.9.2"]
        RTD["sphinx-rtd-theme>=0.4.3"]
    end
    
    subgraph "Testing"
        NBCONVERT["nbconvert"]
        JINJA2["jinja2"]
    end
    
    GRID2OP["grid2op"] --> NUMPY
    GRID2OP --> SCIPY
    GRID2OP --> PANDAS
    GRID2OP --> PANDAPOWER
    GRID2OP --> TQDM
    GRID2OP --> NETWORKX
    GRID2OP --> REQUESTS
    GRID2OP --> PACKAGING
    GRID2OP --> TYPING
```

**Dependency Categories:**

| Category | Purpose | Key Packages |
|----------|---------|--------------|
| `required` | Core functionality | numpy, scipy, pandas, pandapower |
| `optional` | Enhanced features | matplotlib, plotly, numba, lightsim2grid |
| `gym` | OpenAI Gym support | gym>=0.17.2 |
| `gymnasium` | Gymnasium support | gymnasium |
| `docs` | Documentation building | sphinx, numpydoc |
| `test` | Testing framework | lightsim2grid, numba, gymnasium |
| `plot` | Visualization | imageio |
| `api` | Web API | flask, flask_wtf, ujson |
| `chronix2grid` | Time series generation | ChroniX2Grid>=1.2.0.post1 |

Sources: [setup.py:24-84](), [setup.py:86-89]()

## Command Line Tools

Grid2Op provides several command-line utilities after installation:

```mermaid
graph LR
    subgraph "Entry Points"
        MAIN["grid2op.main"]
        DOWNLOAD["grid2op.download"]
        REPLAY["grid2op.replay"]
        TESTINSTALL["grid2op.testinstall"]
    end
    
    subgraph "Command Line Module"
        CMDLINE["grid2op.command_line"]
    end
    
    MAIN --> CMDLINE
    DOWNLOAD --> CMDLINE
    REPLAY --> CMDLINE
    TESTINSTALL --> CMDLINE
```

**Available Commands:**
- `grid2op.main` - Main command-line interface
- `grid2op.download` - Download environment datasets
- `grid2op.replay` - Replay saved episodes
- `grid2op.testinstall` - Test installation validity

Sources: [setup.py:117-124]()

## Installation Verification

### Basic Import Test

Verify that Grid2Op can be imported and basic functionality works:

```python
import grid2op
print(f"Grid2Op version: {grid2op.__version__}")

# Test basic environment creation
env = grid2op.make("l2rpn_case14_sandbox", test=True)
print(f"Environment created: {env}")
env.close()
```

### Command Line Verification

Use the built-in test command:

```bash
grid2op.testinstall
```

### Comprehensive Test Suite

Run the full test suite to verify installation:

```python
import grid2op.tests
# Run specific test module
python -m unittest grid2op.tests.test_BackendAction -v
```

Sources: [.github/workflows/main.yml:77-81](), [setup.py:122](), [grid2op/tests/test_BackendAction.py:17-25]()

## Build and Distribution Pipeline

```mermaid
graph TD
    subgraph "Source Code"
        SETUP["setup.py"]
        MANIFEST["MANIFEST.in"]
        GRIDOP["grid2op/"]
    end
    
    subgraph "Build Process"
        WHEEL["bdist_wheel"]
        SDIST["sdist"]
        TEST["Package Tests"]
    end
    
    subgraph "Distribution"
        PYPI["PyPI"]
        DOCKER["Docker Hub"]
        GITHUB["GitHub Releases"]
    end
    
    SETUP --> WHEEL
    SETUP --> SDIST
    MANIFEST --> WHEEL
    GRIDOP --> WHEEL
    
    WHEEL --> TEST
    SDIST --> TEST
    
    TEST --> PYPI
    TEST --> DOCKER
    TEST --> GITHUB
```

**Build Artifacts:**
- Wheel distributions for multiple Python versions and platforms
- Source distribution (sdist)
- Docker images with different configurations
- GitHub releases with tagged versions

Sources: [.github/workflows/main.yml:67-71](), [.github/workflows/main.yml:182-184](), [MANIFEST.in:1-6]()

## Docker Installation

### Pre-built Docker Images

Grid2Op provides several Docker image variants:

```bash
# Latest stable version
docker pull bdonnot/grid2op:latest

# Specific version
docker pull bdonnot/grid2op:1.11.0

# Light version (minimal dependencies)
docker pull bdonnot/grid2op:1.11.0-light

# Test version (development)
docker pull bdonnot/grid2op:test
```

### Docker Image Structure

```mermaid
graph TB
    subgraph "Base Image"
        PYTHON["python:3.8-buster"]
    end
    
    subgraph "System Dependencies"
        APT["apt packages"]
        BUILD["build-essential"]
        GIT["git"]
    end
    
    subgraph "Grid2Op Installation"
        CLONE["git clone Grid2Op"]
        CHECKOUT["git checkout version"]
        INSTALL["pip install"]
    end
    
    subgraph "Image Variants"
        FULL["Full: .[optional,challenge]"]
        LIGHT["Light: ."]
        TEST["Test: -e .[optional]"]
    end
    
    PYTHON --> APT
    APT --> BUILD
    BUILD --> GIT
    GIT --> CLONE
    CLONE --> CHECKOUT
    CHECKOUT --> INSTALL
    
    INSTALL --> FULL
    INSTALL --> LIGHT
    INSTALL --> TEST
```

Sources: [Dockerfile:9-44](), [utils/templateDockerFile:9-44](), [utils/templateDockerFile_light:9-44](), [utils/templateDockerFile_test:9-40]()

## Version Management

Grid2Op uses semantic versioning with the following version information stored in multiple files:

**Version Locations:**
- `grid2op.__version__` - Runtime version string
- `setup.py` - Package version
- `docs/conf.py` - Documentation version
- `Dockerfile` - Docker image version

**Version Pattern:**
```
MAJOR.MINOR.PATCH[.postN][.rcN][.preN][.devN]
```

Sources: [grid2op/__init__.py:14](), [utils/make_release.py:75-84](), [docs/conf.py:25-26]()

## Python Version Compatibility

Grid2Op handles different Python versions with conditional dependencies:

| Python Version | Special Handling |
|---------------|------------------|
| 3.7 | Deprecated, requires `typing_extensions` and `importlib_metadata` |
| 3.8-3.11 | Full support with all features |
| 3.12 | Limited `numba` support |
| 3.13 | In development |

Sources: [setup.py:90-104]()

## Troubleshooting Common Issues

### Import Errors

If you encounter import errors, ensure all required dependencies are installed:

```bash
pip install --upgrade grid2op[optional]
```

### Backend Issues

Grid2Op requires a power flow backend. The default is PandaPower, but LightSim2Grid offers better performance:

```bash
pip install lightsim2grid
```

### Platform-Specific Issues

Windows users may need Visual Studio Build Tools for certain dependencies. macOS users should ensure Xcode Command Line Tools are installed.

Sources: [setup.py:25-36](), [setup.py:73-77]()

---

# Page: Basic Usage Examples

# Basic Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yml](.readthedocs.yml)
- [getting_started/ml_agent.py](getting_started/ml_agent.py)
- [grid2op/Download/__init__.py](grid2op/Download/__init__.py)
- [grid2op/Download/download.py](grid2op/Download/download.py)
- [grid2op/Episode/__init__.py](grid2op/Episode/__init__.py)
- [grid2op/PlotGrid/__init__.py](grid2op/PlotGrid/__init__.py)
- [grid2op/command_line.py](grid2op/command_line.py)
- [grid2op/main.py](grid2op/main.py)

</details>



This document provides essential examples for getting started with Grid2Op, covering environment creation, basic agent interaction, and simulation execution. These examples demonstrate the core workflow patterns that form the foundation of Grid2Op usage.

For detailed installation instructions, see [Installation and Setup](#2.1). For comprehensive information about environment configuration and management, see [Environment Creation and Management](#3.1).

## Environment Creation and Basic Setup

The most fundamental operation in Grid2Op is creating an environment using the `grid2op.make()` function. This function handles environment setup, dataset downloading, and configuration automatically.

```python
import grid2op

# Create an environment - will download if not present
env = grid2op.make("l2rpn_case14_sandbox")

# Reset environment to initial state
obs = env.reset()
```

The `make()` function from [grid2op/MakeEnv/Make.py]() automatically handles:
- Dataset downloading via [grid2op/Download/DownloadDataset.py]()
- Environment configuration and validation
- Backend initialization (typically `PandaPowerBackend`)
- Action and observation space setup

### Basic Environment Components

```mermaid
graph TB
    subgraph "Environment Creation Flow"
        MAKE["grid2op.make()"]
        DOWNLOAD["DownloadDataset"]
        ENV["Environment"]
        BACKEND["PandaPowerBackend"]
        SPACES["Action/Observation Spaces"]
    end
    
    subgraph "Core Components"
        CHRONICS["ChronicsHandler"]
        RULES["RulesChecker"]
        REWARD["BaseReward"]
        PARAMS["Parameters"]
    end
    
    MAKE --> DOWNLOAD
    MAKE --> ENV
    ENV --> BACKEND
    ENV --> SPACES
    ENV --> CHRONICS
    ENV --> RULES
    ENV --> REWARD
    ENV --> PARAMS
    
    MAKE --> |"Returns configured"| ENV
```

Sources: [grid2op/MakeEnv/Make.py](), [grid2op/Download/DownloadDataset.py](), [grid2op/Environment/BaseEnv.py]()

## Basic Agent Interaction Loop

The core interaction pattern follows the standard reinforcement learning loop: observe, act, step, repeat.

### Step-by-Step Interaction

```mermaid
graph LR
    subgraph "Agent-Environment Loop"
        OBS["obs = env.reset()"]
        ACTION["action = agent.act(obs)"]
        STEP["obs, reward, done, info = env.step(action)"]
        CHECK{"done?"}
    end
    
    OBS --> ACTION
    ACTION --> STEP
    STEP --> CHECK
    CHECK --> |"No"| ACTION
    CHECK --> |"Yes"| OBS
```

### Key Code Entities in Basic Loop

| Component | Class/Function | Purpose |
|-----------|----------------|---------|
| Environment | `BaseEnv.reset()` | Initialize episode |
| Environment | `BaseEnv.step()` | Execute action, advance time |
| Agent | `BaseAgent.act()` | Choose action from observation |
| Action | `BaseAction` | Grid modification commands |
| Observation | `BaseObservation` | Current grid state |

Sources: [grid2op/Environment/BaseEnv.py](), [grid2op/Agent/BaseAgent.py](), [grid2op/Action/BaseAction.py](), [grid2op/Observation/BaseObservation.py]()

## Running Simulations with Runner

The `Runner` class from [grid2op/Runner/Runner.py]() provides a higher-level interface for executing complete simulations and collecting results.

### Runner Configuration

```mermaid
graph TB
    subgraph "Runner Setup"
        RUNNER["Runner"]
        AGENT["Agent Class"]
        ENV_CONFIG["Environment Config"]
        PARAMS["Parameters"]
    end
    
    subgraph "Execution"
        RUN["runner.run()"]
        EPISODES["Multiple Episodes"]
        RESULTS["EpisodeData"]
    end
    
    RUNNER --> AGENT
    RUNNER --> ENV_CONFIG
    RUNNER --> PARAMS
    RUNNER --> RUN
    RUN --> EPISODES
    EPISODES --> RESULTS
```

The `main_run()` function in [grid2op/main.py:26-63]() demonstrates typical `Runner` usage:

```python
runner = Runner(
    init_grid_path=init_grid_path,
    path_chron=path_chron,
    parameters_path=parameters_path,
    backendClass=PandaPowerBackend,
    agentClass=DoNothingAgent,
    rewardClass=FlatReward,
    observationClass=CompleteObservation,
    legalActClass=AlwaysLegal,
)

results = runner.run(nb_episode=3, nb_process=1, path_save=path_save)
```

Sources: [grid2op/main.py:26-63](), [grid2op/Runner/Runner.py]()

## Command-Line Usage

Grid2Op provides several command-line entry points for common tasks:

### Available Commands

| Command | Function | Purpose |
|---------|----------|---------|
| `grid2op.main` | `main_cli()` | Run simulations from command line |
| `grid2op.download` | `downloadEntryPoint()` | Download datasets |
| `grid2op.replay` | `replayEntryPoint()` | Replay episodes |
| `grid2op.testinstall` | `testinstall()` | Verify installation |

### Command-Line Simulation Example

The `main_cli()` function in [grid2op/main.py:109-156]() shows command-line argument processing:

```bash
python -m grid2op.main \
    --path_casefile /path/to/grid \
    --path_chronics /path/to/chronics \
    --nb_episode 10 \
    --nb_process 2 \
    --path_save /path/to/results
```

Sources: [grid2op/main.py:109-156](), [grid2op/command_line.py:41-47]()

## Dataset Download and Management

The download system automatically handles dataset acquisition and management:

### Download Process Flow

```mermaid
graph TB
    subgraph "Dataset Management"
        MAKE_CALL["grid2op.make('env_name')"]
        CHECK["Dataset exists?"]
        DOWNLOAD["main_download()"]
        EXTRACT["Extract/Validate"]
        READY["Environment Ready"]
    end
    
    MAKE_CALL --> CHECK
    CHECK --> |"No"| DOWNLOAD
    CHECK --> |"Yes"| READY
    DOWNLOAD --> EXTRACT
    EXTRACT --> READY
```

The `main_download()` function in [grid2op/Download/DownloadDataset.py]() handles:
- URL resolution and validation
- File download with progress tracking
- Archive extraction and verification
- Path configuration

Sources: [grid2op/Download/DownloadDataset.py](), [grid2op/Download/download.py:21-42]()

## Installation Verification

The `testinstall()` function in [grid2op/command_line.py:62-100]() provides a quick way to verify Grid2Op installation:

```python
# Run basic installation tests
python -c "import grid2op; grid2op.testinstall()"
```

This executes a subset of the test suite focused on core functionality validation.

Sources: [grid2op/command_line.py:62-100]()

## Example Progression

### 1. Minimal Example
```python
import grid2op
from grid2op.Agent import DoNothingAgent

env = grid2op.make("l2rpn_case14_sandbox")
agent = DoNothingAgent(env.action_space)

obs = env.reset()
for i in range(100):
    action = agent.act(obs, None, None)
    obs, reward, done, info = env.step(action)
    if done:
        break
```

### 2. Runner Example
```python
from grid2op.Runner import Runner
from grid2op.Agent import DoNothingAgent

runner = Runner(
    init_grid_path="path/to/grid",
    path_chron="path/to/chronics",
    agentClass=DoNothingAgent
)

results = runner.run(nb_episode=5)
```

### 3. ML Agent Integration
Advanced users can integrate machine learning agents using the patterns shown in [getting_started/ml_agent.py](), which demonstrates `DeepQAgent` with neural network integration.

Sources: [getting_started/ml_agent.py:467-512]()

---

# Page: Core Environment System

# Core Environment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG.rst](CHANGELOG.rst)
- [grid2op/Action/_backendAction.py](grid2op/Action/_backendAction.py)
- [grid2op/Action/actionSpace.py](grid2op/Action/actionSpace.py)
- [grid2op/Action/baseAction.py](grid2op/Action/baseAction.py)
- [grid2op/Action/serializableActionSpace.py](grid2op/Action/serializableActionSpace.py)
- [grid2op/Backend/backend.py](grid2op/Backend/backend.py)
- [grid2op/Backend/educPandaPowerBackend.py](grid2op/Backend/educPandaPowerBackend.py)
- [grid2op/Backend/pandaPowerBackend.py](grid2op/Backend/pandaPowerBackend.py)
- [grid2op/Converter/BackendConverter.py](grid2op/Converter/BackendConverter.py)
- [grid2op/Environment/baseEnv.py](grid2op/Environment/baseEnv.py)
- [grid2op/Environment/environment.py](grid2op/Environment/environment.py)
- [grid2op/Observation/baseObservation.py](grid2op/Observation/baseObservation.py)
- [grid2op/Space/GridObjects.py](grid2op/Space/GridObjects.py)
- [grid2op/Space/SerializableSpace.py](grid2op/Space/SerializableSpace.py)
- [grid2op/tests/BaseBackendTest.py](grid2op/tests/BaseBackendTest.py)
- [grid2op/tests/aaa_test_backend_interface.py](grid2op/tests/aaa_test_backend_interface.py)
- [grid2op/tests/test_Action.py](grid2op/tests/test_Action.py)
- [grid2op/tests/test_Agent.py](grid2op/tests/test_Agent.py)
- [grid2op/tests/test_Environment.py](grid2op/tests/test_Environment.py)
- [grid2op/tests/test_Observation.py](grid2op/tests/test_Observation.py)
- [grid2op/tests/test_PandaPowerBackend.py](grid2op/tests/test_PandaPowerBackend.py)
- [grid2op/tests/test_Rules.py](grid2op/tests/test_Rules.py)
- [grid2op/tests/test_n_busbar_per_sub.py](grid2op/tests/test_n_busbar_per_sub.py)
- [grid2op/tests/test_shedding.py](grid2op/tests/test_shedding.py)

</details>



This document covers the central Environment system that orchestrates power grid simulations in Grid2Op. The Environment acts as the main controller, coordinating the Backend (power flow computation), ChronicsHandler (time series data), Actions and Observations (agent interface), and various other components to provide a complete reinforcement learning environment for power system operations.

For information about creating and managing environments, see [Environment Creation and Management](#3.1). For details about the Action and Observation systems, see [Actions and Observations](#3.2). For Backend implementation details, see [Backend System](#3.3).

## Architecture Overview

The core environment system consists of several interconnected components that work together to simulate power grid operations:

```mermaid
graph TB
    subgraph "Core Environment System"
        ENV["Environment<br/>(environment.py)"]
        BASEENV["BaseEnv<br/>(baseEnv.py)"]
        GRIDOBJ["GridObjects<br/>(GridObjects.py)"]
    end
    
    subgraph "Power System Components"
        BACKEND["Backend<br/>(backend.py)"]
        CHRONICS["ChronicsHandler<br/>(Chronics module)"]
        PARAMS["Parameters<br/>(Parameters.py)"]
    end
    
    subgraph "Agent Interface"
        ACTSPACE["ActionSpace<br/>(Action module)"]
        OBSSPACE["ObservationSpace<br/>(Observation module)"]
        REWARD["RewardHelper<br/>(Reward module)"]
        RULES["RulesChecker<br/>(Rules module)"]
    end
    
    subgraph "Advanced Features"
        OPPONENT["BaseOpponent<br/>(Opponent module)"]
        VOLTAGE["VoltageController<br/>(VoltageControler module)"]
        ATTENTION["AttentionBudget<br/>(operator_attention module)"]
    end
    
    ENV --> BASEENV
    BASEENV --> GRIDOBJ
    ENV --> BACKEND
    ENV --> CHRONICS
    ENV --> PARAMS
    ENV --> ACTSPACE
    ENV --> OBSSPACE
    ENV --> REWARD
    ENV --> RULES
    ENV --> OPPONENT
    ENV --> VOLTAGE
    ENV --> ATTENTION
    
    BACKEND --> GRIDOBJ
    ACTSPACE --> GRIDOBJ
    OBSSPACE --> GRIDOBJ
```

The `Environment` class inherits from `BaseEnv`, which provides core functionality, while `BaseEnv` inherits from `GridObjects` for static grid information management.

Sources: [grid2op/Environment/environment.py:39-127](), [grid2op/Environment/baseEnv.py:93-370](), [grid2op/Space/GridObjects.py:44-613]()

## Key Components

### Environment Classes

The environment system uses a hierarchical class structure:

| Class | File | Purpose |
|-------|------|---------|
| `GridObjects` | `GridObjects.py` | Static grid topology and object information |
| `BaseEnv` | `baseEnv.py` | Core environment functionality and state management |
| `Environment` | `environment.py` | Complete environment implementation with RL interface |

The `Environment` class serves as the main entry point, implementing the standard RL environment interface with methods like `step()`, `reset()`, and `close()`.

### Core Simulation Components

```mermaid
graph LR
    subgraph "Environment Internal State"
        CURRENT_OBS["current_obs<br/>(BaseObservation)"]
        DONE["done<br/>(bool)"]
        REWARD["current_reward<br/>(float)"]
        TIME["nb_time_step<br/>(int)"]
    end
    
    subgraph "Power System State"
        BACKEND_STATE["Backend Internal State"]
        CHRONICS_STATE["ChronicsHandler State"]
        TOPO_STATE["Topology State"]
        INJECTION_STATE["Injection State"]
    end
    
    subgraph "Agent Interface State"
        ACTION_COOLDOWN["Action Cooldowns"]
        MAINTENANCE["Maintenance Schedule"]
        OVERFLOW["Overflow Counters"]
    end
    
    CURRENT_OBS --> BACKEND_STATE
    CURRENT_OBS --> TOPO_STATE
    CURRENT_OBS --> INJECTION_STATE
    BACKEND_STATE --> TOPO_STATE
    CHRONICS_STATE --> INJECTION_STATE
```

Sources: [grid2op/Environment/baseEnv.py:180-314](), [grid2op/Environment/environment.py:39-75]()

### Backend Integration

The Backend provides the power flow computation engine:

```mermaid
graph TB
    ENV_BACKEND["env.backend<br/>(Backend instance)"]
    BACKEND_ACTION["_BackendAction<br/>(_backendAction.py)"]
    
    subgraph "Backend Interface"
        LOAD_GRID["load_grid_public()"]
        APPLY_ACTION["apply_action_public()"]
        RUN_PF["runpf()"]
        GET_TOPO["get_topo_vect()"]
        GET_FLOWS["get_line_flows()"]
    end
    
    subgraph "Power Flow Results"
        TOPO_VECT["topo_vect"]
        LINE_STATUS["line_status"]
        POWER_FLOWS["p_or, q_or, p_ex, q_ex"]
        VOLTAGES["v_or, v_ex"]
        CURRENTS["a_or, a_ex"]
    end
    
    ENV_BACKEND --> BACKEND_ACTION
    BACKEND_ACTION --> APPLY_ACTION
    APPLY_ACTION --> RUN_PF
    RUN_PF --> GET_TOPO
    RUN_PF --> GET_FLOWS
    GET_TOPO --> TOPO_VECT
    GET_FLOWS --> POWER_FLOWS
    GET_FLOWS --> VOLTAGES
    GET_FLOWS --> CURRENTS
```

Sources: [grid2op/Backend/backend.py:46-490](), [grid2op/Environment/baseEnv.py:575-580]()

## Environment Lifecycle

### Initialization Process

The environment initialization involves several coordinated steps:

```mermaid
graph TD
    INIT_START["Environment.__init__()"]
    INIT_BASEENV["BaseEnv.__init__()"]
    INIT_BACKEND["_init_backend()"]
    
    subgraph "Backend Setup"
        LOAD_GRID["backend.load_grid_public()"]
        LOAD_REDISP["backend.load_redispacthing_data()"]
        LOAD_STORAGE["backend.load_storage_data()"]
        ASSERT_GRID["backend.assert_grid_correct()"]
    end
    
    subgraph "Space Creation"
        CREATE_ACT_SPACE["Create ActionSpace"]
        CREATE_OBS_SPACE["Create ObservationSpace"]
        SETUP_HELPERS["Setup helper objects"]
    end
    
    subgraph "Component Initialization"
        INIT_CHRONICS["Initialize ChronicsHandler"]
        INIT_REWARD["Initialize RewardHelper"]
        INIT_RULES["Initialize RulesChecker"]
        INIT_OPPONENT["Initialize Opponent"]
    end
    
    INIT_START --> INIT_BASEENV
    INIT_BASEENV --> INIT_BACKEND
    INIT_BACKEND --> LOAD_GRID
    LOAD_GRID --> LOAD_REDISP
    LOAD_REDISP --> LOAD_STORAGE
    LOAD_STORAGE --> ASSERT_GRID
    ASSERT_GRID --> CREATE_ACT_SPACE
    CREATE_ACT_SPACE --> CREATE_OBS_SPACE
    CREATE_OBS_SPACE --> SETUP_HELPERS
    SETUP_HELPERS --> INIT_CHRONICS
    INIT_CHRONICS --> INIT_REWARD
    INIT_REWARD --> INIT_RULES
    INIT_RULES --> INIT_OPPONENT
```

Sources: [grid2op/Environment/environment.py:79-226](), [grid2op/Environment/baseEnv.py:332-370](), [grid2op/Environment/environment.py:227-408]()

### Simulation Loop

The main simulation loop is implemented in the `step()` method:

```mermaid
graph TD
    STEP_START["env.step(action)"]
    VALIDATE_ACTION["Validate Action"]
    CONVERT_ACTION["Convert to BackendAction"]
    
    subgraph "Environment Updates"
        UPDATE_CHRONICS["Update ChronicsHandler"]
        UPDATE_INJECTION["Update Injections"]
        UPDATE_MAINTENANCE["Update Maintenance"]
        UPDATE_HAZARDS["Update Hazards"]
    end
    
    subgraph "Power System Simulation"
        APPLY_ACTION["backend.apply_action_public()"]
        RUN_POWERFLOW["backend.runpf()"]
        CHECK_DIVERGENCE["Check Convergence"]
        HANDLE_CASCADING["Handle Cascading Failures"]
    end
    
    subgraph "State Processing"
        UPDATE_STATE["Update Environment State"]
        COMPUTE_REWARD["Compute Reward"]
        CREATE_OBS["Create Observation"]
        CHECK_DONE["Check Done Condition"]
    end
    
    STEP_START --> VALIDATE_ACTION
    VALIDATE_ACTION --> CONVERT_ACTION
    CONVERT_ACTION --> UPDATE_CHRONICS
    UPDATE_CHRONICS --> UPDATE_INJECTION
    UPDATE_INJECTION --> UPDATE_MAINTENANCE
    UPDATE_MAINTENANCE --> UPDATE_HAZARDS
    UPDATE_HAZARDS --> APPLY_ACTION
    APPLY_ACTION --> RUN_POWERFLOW
    RUN_POWERFLOW --> CHECK_DIVERGENCE
    CHECK_DIVERGENCE --> HANDLE_CASCADING
    HANDLE_CASCADING --> UPDATE_STATE
    UPDATE_STATE --> COMPUTE_REWARD
    COMPUTE_REWARD --> CREATE_OBS
    CREATE_OBS --> CHECK_DONE
    CHECK_DONE --> STEP_END["Return (obs, reward, done, info)"]
```

Sources: [grid2op/Environment/baseEnv.py:1900-2100](), [grid2op/Environment/baseEnv.py:2500-2800]()

## Component Interactions

### Action Processing Pipeline

The environment processes agent actions through several validation and transformation stages:

```mermaid
graph LR
    AGENT_ACTION["Agent Action<br/>(BaseAction)"]
    RULES_CHECK["RulesChecker.legal_action()"]
    BACKEND_ACTION["_BackendAction"]
    
    subgraph "Action Validation"
        CHECK_COOLDOWN["Check Cooldowns"]
        CHECK_AMBIGUOUS["Check Ambiguity"]
        CHECK_LEGAL["Check Rules"]
    end
    
    subgraph "Action Conversion"
        CONVERT_TOPO["Convert Topology"]
        CONVERT_INJECTION["Convert Injections"]
        CONVERT_LINE_STATUS["Convert Line Status"]
    end
    
    AGENT_ACTION --> CHECK_COOLDOWN
    CHECK_COOLDOWN --> CHECK_AMBIGUOUS
    CHECK_AMBIGUOUS --> CHECK_LEGAL
    CHECK_LEGAL --> RULES_CHECK
    RULES_CHECK --> CONVERT_TOPO
    CONVERT_TOPO --> CONVERT_INJECTION
    CONVERT_INJECTION --> CONVERT_LINE_STATUS
    CONVERT_LINE_STATUS --> BACKEND_ACTION
```

Sources: [grid2op/Environment/baseEnv.py:1550-1650](), [grid2op/Action/_backendAction.py:1-100]()

### Observation Generation

Observations are created by aggregating information from multiple sources:

```mermaid
graph TB
    subgraph "Data Sources"
        BACKEND_DATA["Backend State"]
        ENV_STATE["Environment State"]
        CHRONICS_DATA["Chronics Data"]
        FORECAST_DATA["Forecast Data"]
    end
    
    subgraph "Observation Components"
        TOPO_VECT["topo_vect"]
        LINE_STATUS["line_status"]
        POWER_FLOWS["p_or, q_or, p_ex, q_ex"]
        INJECTIONS["gen_p, gen_q, load_p, load_q"]
        TIME_DATA["timestep_overflow, time_before_cooldown"]
        MAINTENANCE["time_next_maintenance"]
    end
    
    OBSERVATION["BaseObservation"]
    
    BACKEND_DATA --> TOPO_VECT
    BACKEND_DATA --> LINE_STATUS
    BACKEND_DATA --> POWER_FLOWS
    BACKEND_DATA --> INJECTIONS
    ENV_STATE --> TIME_DATA
    ENV_STATE --> MAINTENANCE
    CHRONICS_DATA --> INJECTIONS
    
    TOPO_VECT --> OBSERVATION
    LINE_STATUS --> OBSERVATION
    POWER_FLOWS --> OBSERVATION
    INJECTIONS --> OBSERVATION
    TIME_DATA --> OBSERVATION
    MAINTENANCE --> OBSERVATION
```

Sources: [grid2op/Environment/baseEnv.py:2800-3000](), [grid2op/Observation/baseObservation.py:47-500]()

## Environment State Management

The environment maintains several types of state information:

### Grid Topology State

```mermaid
graph LR
    subgraph "Topology Tracking"
        TOPO_VECT["_topo_vect<br/>(current topology)"]
        LINE_STATUS["_line_status<br/>(line connections)"]
        BUS_STATE["Bus configurations"]
    end
    
    subgraph "Action Cooldowns"
        LINE_COOLDOWN["_times_before_line_status_actionable"]
        SUB_COOLDOWN["_times_before_topology_actionable"]
    end
    
    subgraph "Overflow Protection"
        OVERFLOW_COUNT["_timestep_overflow"]
        PROTECTION_COUNT["_protection_counter"]
        HARD_OVERFLOW["_hard_overflow_threshold"]
    end
    
    TOPO_VECT --> BUS_STATE
    LINE_STATUS --> BUS_STATE
    LINE_COOLDOWN --> OVERFLOW_COUNT
    SUB_COOLDOWN --> OVERFLOW_COUNT
    OVERFLOW_COUNT --> PROTECTION_COUNT
```

Sources: [grid2op/Environment/baseEnv.py:453-500](), [grid2op/Environment/baseEnv.py:465-480]()

### Time Series Management

The environment coordinates with the ChronicsHandler to manage time-varying data:

| State Variable | Type | Purpose |
|----------------|------|---------|
| `nb_time_step` | `int` | Current simulation time step |
| `time_stamp` | `datetime` | Current simulation time |
| `_injection` | `dict` | Current load/generation injections |
| `_maintenance` | `np.ndarray` | Scheduled maintenance events |
| `_hazards` | `np.ndarray` | Forced outage events |

Sources: [grid2op/Environment/baseEnv.py:446-510](), [grid2op/Chronics/chronicsHandler.py:1-100]()

## Error Handling and Game Over Conditions

The environment implements comprehensive error handling and game termination logic:

```mermaid
graph TD
    STEP_EXECUTION["Step Execution"]
    
    subgraph "Error Conditions"
        DIVERGENCE["Power Flow Divergence"]
        CASCADING["Cascading Failures"]
        RULES_VIOLATION["Rules Violation"]
        BACKEND_ERROR["Backend Error"]
    end
    
    subgraph "Game Over Triggers"
        NO_SOLUTION["No Power Flow Solution"]
        ISLANDING["Grid Islanding"]
        OVERFLOW_LIMIT["Overflow Time Limit"]
        EPISODE_LENGTH["Max Episode Length"]
    end
    
    subgraph "Error Handling"
        CATCH_EXCEPTION["Catch Exception"]
        SET_DONE["Set done=True"]
        CREATE_ERROR_OBS["Create Error Observation"]
        LOG_ERROR["Log Error Information"]
    end
    
    STEP_EXECUTION --> DIVERGENCE
    STEP_EXECUTION --> CASCADING
    STEP_EXECUTION --> RULES_VIOLATION
    STEP_EXECUTION --> BACKEND_ERROR
    
    DIVERGENCE --> NO_SOLUTION
    CASCADING --> ISLANDING
    OVERFLOW_LIMIT --> SET_DONE
    EPISODE_LENGTH --> SET_DONE
    
    NO_SOLUTION --> CATCH_EXCEPTION
    ISLANDING --> CATCH_EXCEPTION
    CATCH_EXCEPTION --> SET_DONE
    SET_DONE --> CREATE_ERROR_OBS
    CREATE_ERROR_OBS --> LOG_ERROR
```

Sources: [grid2op/Environment/baseEnv.py:2200-2400](), [grid2op/Environment/baseEnv.py:3200-3400]()

The Core Environment System provides a robust and flexible foundation for power system reinforcement learning, coordinating all aspects of the simulation while maintaining clear interfaces between components and comprehensive error handling.

---

# Page: Environment Creation and Management

# Environment Creation and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/makeenv.rst](docs/makeenv.rst)
- [grid2op/Environment/maskedEnvironment.py](grid2op/Environment/maskedEnvironment.py)
- [grid2op/Environment/multiMixEnv.py](grid2op/Environment/multiMixEnv.py)
- [grid2op/Environment/timedOutEnv.py](grid2op/Environment/timedOutEnv.py)
- [grid2op/Episode/CompactEpisodeData.py](grid2op/Episode/CompactEpisodeData.py)
- [grid2op/MakeEnv/Make.py](grid2op/MakeEnv/Make.py)
- [grid2op/MakeEnv/MakeFromPath.py](grid2op/MakeEnv/MakeFromPath.py)
- [grid2op/MakeEnv/UpdateEnv.py](grid2op/MakeEnv/UpdateEnv.py)
- [grid2op/Observation/serializableObservationSpace.py](grid2op/Observation/serializableObservationSpace.py)
- [grid2op/Runner/aux_fun.py](grid2op/Runner/aux_fun.py)
- [grid2op/Runner/runner.py](grid2op/Runner/runner.py)
- [grid2op/tests/test_CompactEpisodeData.py](grid2op/tests/test_CompactEpisodeData.py)
- [grid2op/tests/test_MakeEnv.py](grid2op/tests/test_MakeEnv.py)
- [grid2op/tests/test_generate_classes.py](grid2op/tests/test_generate_classes.py)

</details>



This document covers the system for creating, configuring, and managing Grid2Op environments. It explains the factory functions for environment creation, different environment types, and tools for executing and managing simulation episodes.

For information about the internal workings of environments and their core simulation loops, see [Core Environment System](#3). For details about integrating environments with RL frameworks, see [RL Framework Integration](#5).

## Environment Factory System

Grid2Op provides a unified factory system for creating environments through the `make()` function and its underlying implementation. This system handles environment discovery, downloading, configuration loading, and instantiation.

### Environment Creation Flow

The environment creation process follows a hierarchical approach, starting with user-friendly entry points and delegating to specialized creation functions:

```mermaid
graph TB
    subgraph "User Entry Points"
        MAKE["make()"]
        MAKE_PATH["make_from_dataset_path()"]
    end
    
    subgraph "Discovery & Download"
        CHECK_PATH["Check if path exists"]
        CHECK_CACHE["Check local cache"]
        DOWNLOAD["Download from remote"]
        FETCH["_fecth_environments()"]
    end
    
    subgraph "Configuration Loading"
        LOAD_CONFIG["Load config.py"]
        LOAD_PARAMS["Load parameters.json"]
        LOAD_LAYOUT["Load grid_layout.json"]
        VALIDATE["_check_kwargs()"]
    end
    
    subgraph "Component Initialization"
        INIT_BACKEND["Initialize Backend"]
        INIT_CHRONICS["Initialize ChronicsHandler"]
        INIT_SPACES["Initialize Action/Observation Spaces"]
        INIT_RULES["Initialize Rules & Rewards"]
    end
    
    subgraph "Environment Types"
        STANDARD["Environment"]
        MULTIMIX["MultiMixEnvironment"]
        TIMEDOUT["TimedOutEnvironment"]
        MASKED["MaskedEnvironment"]
    end
    
    MAKE --> CHECK_PATH
    MAKE --> CHECK_CACHE
    CHECK_CACHE --> DOWNLOAD
    DOWNLOAD --> FETCH
    
    MAKE --> MAKE_PATH
    MAKE_PATH --> LOAD_CONFIG
    LOAD_CONFIG --> LOAD_PARAMS
    LOAD_CONFIG --> LOAD_LAYOUT
    LOAD_CONFIG --> VALIDATE
    
    VALIDATE --> INIT_BACKEND
    VALIDATE --> INIT_CHRONICS
    VALIDATE --> INIT_SPACES
    VALIDATE --> INIT_RULES
    
    INIT_RULES --> STANDARD
    STANDARD --> MULTIMIX
    STANDARD --> TIMEDOUT
    STANDARD --> MASKED
```

**Sources:** [grid2op/MakeEnv/Make.py:287-558](), [grid2op/MakeEnv/MakeFromPath.py:130-300]()

### Core Factory Functions

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `make()` | Main entry point for environment creation | `dataset`, `test`, `backend`, `reward_class` |
| `make_from_dataset_path()` | Creates environment from local dataset path | `dataset_path`, plus all environment configuration options |
| `_fecth_environments()` | Downloads environment data from remote repository | `dataset_name` |
| `_aux_make_multimix()` | Factory function for MultiMix environments | `dataset_path`, `test`, environment configuration |

**Sources:** [grid2op/MakeEnv/Make.py:287-557](), [grid2op/MakeEnv/MakeFromPath.py:130-950]()

### Configuration System

Environment configuration is loaded from multiple sources with a clear precedence hierarchy:

```mermaid
graph TB
    subgraph "Configuration Sources"
        CONFIG_PY["config.py"]
        PARAMS_JSON["parameters.json"]
        DIFFICULTY["difficulty_levels.json"]
        KWARGS["Keyword Arguments"]
    end
    
    subgraph "Configuration Categories"
        BACKEND_CFG["Backend Configuration"]
        CHRONICS_CFG["Chronics Configuration"]
        RULES_CFG["Rules & Rewards"]
        OPPONENT_CFG["Opponent Configuration"]
        SPACES_CFG["Action/Observation Spaces"]
    end
    
    subgraph "Validation & Defaults"
        CHECK_KWARGS["_check_kwargs()"]
        GET_DEFAULT["_get_default_aux()"]
        VALIDATE_TYPES["Type Validation"]
    end
    
    CONFIG_PY --> BACKEND_CFG
    CONFIG_PY --> CHRONICS_CFG
    CONFIG_PY --> RULES_CFG
    
    PARAMS_JSON --> RULES_CFG
    DIFFICULTY --> RULES_CFG
    KWARGS --> BACKEND_CFG
    KWARGS --> CHRONICS_CFG
    KWARGS --> RULES_CFG
    KWARGS --> OPPONENT_CFG
    KWARGS --> SPACES_CFG
    
    BACKEND_CFG --> CHECK_KWARGS
    CHRONICS_CFG --> CHECK_KWARGS
    RULES_CFG --> CHECK_KWARGS
    OPPONENT_CFG --> CHECK_KWARGS
    SPACES_CFG --> CHECK_KWARGS
    
    CHECK_KWARGS --> GET_DEFAULT
    GET_DEFAULT --> VALIDATE_TYPES
```

**Sources:** [grid2op/MakeEnv/MakeFromPath.py:342-895](), [grid2op/MakeEnv/get_default_aux.py]()

## Environment Types and Specializations

Grid2Op supports multiple environment types that extend the base `Environment` class with specialized behaviors:

### Environment Type Hierarchy

```mermaid
graph TB
    subgraph "Base Environment"
        BASE_ENV["Environment"]
    end
    
    subgraph "Multi-Environment Systems"
        MULTIMIX["MultiMixEnvironment"]
        RUNNER_ENV["Runner-managed Environments"]
    end
    
    subgraph "Specialized Environments"
        TIMEDOUT["TimedOutEnvironment"]
        MASKED["MaskedEnvironment"]
    end
    
    subgraph "RL Integration Wrappers"
        GYM_ENV["GymEnv"]
        BOX_GYM["BoxGymSpace"]
        DISCRETE_GYM["DiscreteSpace"]
    end
    
    BASE_ENV --> MULTIMIX
    BASE_ENV --> TIMEDOUT
    BASE_ENV --> MASKED
    BASE_ENV --> RUNNER_ENV
    
    BASE_ENV --> GYM_ENV
    GYM_ENV --> BOX_GYM
    GYM_ENV --> DISCRETE_GYM
    
    MULTIMIX -.->|"contains multiple"| BASE_ENV
```

**Sources:** [grid2op/Environment/multiMixEnv.py:76-240](), [grid2op/Environment/timedOutEnv.py:22-95](), [grid2op/Environment/maskedEnvironment.py:21-88]()

### MultiMixEnvironment

The `MultiMixEnvironment` manages multiple sub-environments (called "mixes") for training agents across diverse scenarios:

| Feature | Implementation | Purpose |
|---------|---------------|---------|
| Mix Discovery | `os.listdir(envs_dir)` filtering | Automatically discover available mixes |
| Environment Creation | `_aux_create_a_mix()` | Create individual environments for each mix |
| Mix Selection | `__getitem__()`, `__iter__()` | Allow access to specific mixes or iteration |
| Backend Sharing | `_ptr_backend_obj_first_env` | Efficiently share backend instances across mixes |

**Sources:** [grid2op/Environment/multiMixEnv.py:214-451]()

### Specialized Environment Behaviors

#### TimedOutEnvironment
- **Purpose**: Simulates time pressure by injecting "do nothing" actions when agent response exceeds timeout
- **Key Method**: `step()` with time tracking via `time.perf_counter()`
- **Configuration**: `time_out_ms` parameter controls timeout threshold

#### MaskedEnvironment  
- **Purpose**: Prevents line disconnections for specified lines during overflows
- **Key Mechanism**: Sets infinite thermal limits via `_hard_overflow_threshold` and `_nb_ts_max_protection_counter`
- **Configuration**: `lines_of_interest` mask array

**Sources:** [grid2op/Environment/timedOutEnv.py:99-174](), [grid2op/Environment/maskedEnvironment.py:107-111]()

## Environment Management with Runner

The `Runner` class provides a comprehensive system for executing simulation episodes, supporting both single and multi-process execution:

### Runner Architecture

```mermaid
graph TB
    subgraph "Runner Configuration"
        RUNNER_INIT["Runner.__init__()"]
        ENV_PARAMS["Environment Parameters"]
        AGENT_CONFIG["Agent Configuration"]
        EXECUTION_CONFIG["Execution Configuration"]
    end
    
    subgraph "Execution Modes"
        SEQUENTIAL["_run_sequential()"]
        PARALLEL["_run_parrallel()"]
        SINGLE["run_one_episode()"]
    end
    
    subgraph "Episode Execution"
        NEW_ENV["_new_env()"]
        RUN_EPISODE["_aux_run_one_episode()"]
        EPISODE_DATA["EpisodeData/CompactEpisodeData"]
    end
    
    subgraph "Multi-Processing"
        PROCESS_POOL["multiprocessing.Pool"]
        ONE_PROCESS["_aux_one_process_parrallel()"]
        EPISODE_WORKER["Episode Worker Process"]
    end
    
    RUNNER_INIT --> ENV_PARAMS
    RUNNER_INIT --> AGENT_CONFIG
    RUNNER_INIT --> EXECUTION_CONFIG
    
    ENV_PARAMS --> SEQUENTIAL
    ENV_PARAMS --> PARALLEL
    ENV_PARAMS --> SINGLE
    
    SEQUENTIAL --> NEW_ENV
    PARALLEL --> PROCESS_POOL
    SINGLE --> NEW_ENV
    
    NEW_ENV --> RUN_EPISODE
    RUN_EPISODE --> EPISODE_DATA
    
    PROCESS_POOL --> ONE_PROCESS
    ONE_PROCESS --> EPISODE_WORKER
    EPISODE_WORKER --> RUN_EPISODE
```

**Sources:** [grid2op/Runner/runner.py:351-700](), [grid2op/Runner/aux_fun.py:40-103]()

### Episode Data Management

The Runner supports two episode data formats optimized for different use cases:

| Format | Class | Storage Method | Use Case |
|--------|-------|----------------|----------|
| Standard | `EpisodeData` | Numpy arrays in memory/disk | Detailed analysis, backward compatibility |
| Compact | `CompactEpisodeData` | Compressed .npz files | Efficient storage, large-scale experiments |

**Episode Data Components:**
- **Actions**: Agent actions as vector representations
- **Observations**: Environment states as vector representations  
- **Rewards**: Scalar reward values and auxiliary rewards
- **Environment Actions**: Grid modifications (maintenance, attacks)
- **Metadata**: Episode configuration and execution statistics

**Sources:** [grid2op/Runner/aux_fun.py:106-346](), [grid2op/Episode/CompactEpisodeData.py:16-155]()

### Parallel Execution System

The Runner implements robust multi-process execution with platform-specific optimizations:

```mermaid
graph TB
    subgraph "Process Management"
        MAIN_PROCESS["Main Process"]
        WORKER_POOL["Worker Process Pool"]
        EPISODE_DIST["Episode Distribution"]
    end
    
    subgraph "Worker Process"
        WORKER_INIT["Worker Initialization"]
        ENV_COPY["Environment Copy"]
        AGENT_COPY["Agent Copy"]
        EPISODE_EXEC["Episode Execution"]
    end
    
    subgraph "Result Aggregation"
        RESULT_COLLECT["Result Collection"]
        EPISODE_SAVE["Episode Data Saving"]
        METADATA_MERGE["Metadata Merging"]
    end
    
    MAIN_PROCESS --> EPISODE_DIST
    EPISODE_DIST --> WORKER_POOL
    WORKER_POOL --> WORKER_INIT
    
    WORKER_INIT --> ENV_COPY
    WORKER_INIT --> AGENT_COPY
    ENV_COPY --> EPISODE_EXEC
    AGENT_COPY --> EPISODE_EXEC
    
    EPISODE_EXEC --> RESULT_COLLECT
    RESULT_COLLECT --> EPISODE_SAVE
    RESULT_COLLECT --> METADATA_MERGE
```

**Platform Considerations:**
- **Windows**: Uses spawn method by default for process creation
- **Linux/macOS**: Supports fork method for faster process creation
- **Context Control**: `mp_context` parameter allows custom multiprocessing contexts

**Sources:** [grid2op/Runner/runner.py:1200-1350](), [grid2op/Runner/aux_fun.py:40-103]()

## Configuration and Customization

### Environment Parameters

The environment creation system supports extensive customization through keyword arguments:

| Category | Key Parameters | Default Values |
|----------|---------------|----------------|
| **Backend** | `backend`, `grid_path` | `PandaPowerBackend`, auto-detected |
| **Chronics** | `chronics_class`, `data_feeding_kwargs` | `Multifolder`, path-based |
| **Rules & Rewards** | `reward_class`, `gamerules_class`, `other_rewards` | `L2RPNReward`, `DefaultRules`, `{}` |
| **Spaces** | `action_class`, `observation_class` | `BaseAction`, `CompleteObservation` |
| **Opponent** | `opponent_class`, `opponent_init_budget` | `BaseOpponent`, `0.0` |

**Sources:** [grid2op/MakeEnv/MakeFromPath.py:48-107]()

### Environment Discovery and Caching

Grid2Op maintains a local cache system for downloaded environments and supports automatic updates:

```mermaid
graph LR
    subgraph "Environment Sources"
        REMOTE["Remote Repository"]
        LOCAL_CACHE["Local Cache"]
        LOCAL_PATH["Custom Path"]
    end
    
    subgraph "Discovery Process"
        LIST_REMOTE["list_available_remote_env()"]
        LIST_LOCAL["list_available_local_env()"]
        CHECK_UPDATES["update_env()"]
    end
    
    subgraph "Cache Management"
        DOWNLOAD["Download to Cache"]
        VERIFY["Hash Verification"]
        UPDATE["Update Files"]
    end
    
    REMOTE --> LIST_REMOTE
    LOCAL_CACHE --> LIST_LOCAL
    LIST_REMOTE --> DOWNLOAD
    LOCAL_CACHE --> CHECK_UPDATES
    CHECK_UPDATES --> VERIFY
    VERIFY --> UPDATE
    DOWNLOAD --> LOCAL_CACHE
    LOCAL_PATH --> LOCAL_CACHE
```

**Cache Operations:**
- **Location**: `~/.grid2opdata/` (configurable via `~/.grid2opconfig.json`)
- **Discovery**: `list_available_local_env()`, `list_available_remote_env()`
- **Updates**: `update_env()` with hash-based change detection
- **Management**: `get_current_local_dir()`, `change_local_dir()`

**Sources:** [grid2op/MakeEnv/Make.py:189-205](), [grid2op/MakeEnv/UpdateEnv.py:32-160]()

# Environment Creation and Management

This document covers the system for creating, configuring, and managing Grid2Op environments. It explains the factory functions for environment creation, different environment types, and tools for executing and managing simulation episodes.

For information about the internal workings of environments and their core simulation loops, see [Core Environment System](#3). For details about integrating environments with RL frameworks, see [RL Framework Integration](#5).

---

# Page: Actions and Observations

# Actions and Observations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG.rst](CHANGELOG.rst)
- [_profiling/profiler_gym_compat.py](_profiling/profiler_gym_compat.py)
- [grid2op/Converter/BackendConverter.py](grid2op/Converter/BackendConverter.py)
- [grid2op/Environment/_env_prev_state.py](grid2op/Environment/_env_prev_state.py)
- [grid2op/Environment/_obsEnv.py](grid2op/Environment/_obsEnv.py)
- [grid2op/Observation/completeObservation.py](grid2op/Observation/completeObservation.py)
- [grid2op/Observation/observationSpace.py](grid2op/Observation/observationSpace.py)
- [grid2op/Reward/alertReward.py](grid2op/Reward/alertReward.py)
- [grid2op/Reward/redispReward.py](grid2op/Reward/redispReward.py)
- [grid2op/Space/GridObjects.py](grid2op/Space/GridObjects.py)
- [grid2op/Space/SerializableSpace.py](grid2op/Space/SerializableSpace.py)
- [grid2op/data_test/5bus_example_forecasts/parameters.json](grid2op/data_test/5bus_example_forecasts/parameters.json)
- [grid2op/l2rpn_utils/idf_2023.py](grid2op/l2rpn_utils/idf_2023.py)
- [grid2op/tests/BaseBackendTest.py](grid2op/tests/BaseBackendTest.py)
- [grid2op/tests/_aux_test_gym_compat.py](grid2op/tests/_aux_test_gym_compat.py)
- [grid2op/tests/automatic_classes.py](grid2op/tests/automatic_classes.py)
- [grid2op/tests/test_Action.py](grid2op/tests/test_Action.py)
- [grid2op/tests/test_Agent.py](grid2op/tests/test_Agent.py)
- [grid2op/tests/test_Environment.py](grid2op/tests/test_Environment.py)
- [grid2op/tests/test_Observation.py](grid2op/tests/test_Observation.py)
- [grid2op/tests/test_PandaPowerBackend.py](grid2op/tests/test_PandaPowerBackend.py)
- [grid2op/tests/test_Rules.py](grid2op/tests/test_Rules.py)
- [grid2op/tests/test_alert_gym_compat.py](grid2op/tests/test_alert_gym_compat.py)
- [grid2op/tests/test_alert_trust_score.py](grid2op/tests/test_alert_trust_score.py)
- [grid2op/tests/test_attached_envs.py](grid2op/tests/test_attached_envs.py)
- [grid2op/tests/test_detached_properly_updated.py](grid2op/tests/test_detached_properly_updated.py)
- [grid2op/tests/test_detached_simulate.py](grid2op/tests/test_detached_simulate.py)
- [grid2op/tests/test_issue_418.py](grid2op/tests/test_issue_418.py)
- [grid2op/tests/test_multi_steps_env.py](grid2op/tests/test_multi_steps_env.py)
- [grid2op/tests/test_multi_steps_forecasts.py](grid2op/tests/test_multi_steps_forecasts.py)
- [grid2op/tests/test_no_backend_copy.py](grid2op/tests/test_no_backend_copy.py)
- [grid2op/tests/test_simulate_disco_load.py](grid2op/tests/test_simulate_disco_load.py)

</details>



This document provides a comprehensive guide to Grid2op's Action and Observation systems, which define how agents interact with power grid environments. Actions represent modifications an agent can make to the grid, while observations represent the current state of the grid that the agent perceives.

For information about the broader environment system that orchestrates these interactions, see [Environment Creation and Management](#3.1). For details about the underlying grid representation, see [Backend System](#3.3).

## Overview

Grid2op implements a standard reinforcement learning interface where agents interact with the environment through a well-defined action-observation loop. The agent sends actions to modify the grid state, and the environment responds with observations describing the resulting grid state.

### Core Interaction Flow

```mermaid
graph LR
    Agent["Agent"] 
    Env["Environment"]
    
    Agent -->|"BaseAction"| Env
    Env -->|"BaseObservation + reward + done + info"| Agent
    
    subgraph "Action System"
        ActionSpace["ActionSpace"]
        BaseAction["BaseAction"]
        CompleteAction["CompleteAction"]
    end
    
    subgraph "Observation System"  
        ObservationSpace["ObservationSpace"]
        BaseObservation["BaseObservation"]
        CompleteObservation["CompleteObservation"]
    end
    
    ActionSpace --> BaseAction
    BaseAction --> CompleteAction
    ObservationSpace --> BaseObservation
    BaseObservation --> CompleteObservation
```

**Sources:** [grid2op/tests/test_Environment.py:184-188](), [grid2op/tests/test_Action.py:348-395](), [grid2op/tests/test_Observation.py:38-52]()

## Action System

Actions represent modifications that an agent can make to the power grid. The action system is built around the `ActionSpace` class, which generates `BaseAction` instances that encapsulate grid modifications.

### Action Architecture

```mermaid
graph TB
    subgraph "Action Creation"
        ActionSpace["ActionSpace"]
        Helper["helper_action_env"]
        Rules["RulesChecker"]
    end
    
    subgraph "Action Types"
        BaseAction["BaseAction"]
        CompleteAction["CompleteAction"]
        PlayableAction["PlayableAction"]
        PowerlineSetAction["PowerlineSetAction"]
    end
    
    subgraph "Action Categories"
        Topology["Topology Actions<br/>set_bus, change_bus"]
        LineStatus["Line Status Actions<br/>set_line_status, change_line_status"]
        Injection["Injection Actions<br/>load_p, load_q, prod_v"]
        Redispatch["Redispatch Actions<br/>redispatch, curtailment"]
        Storage["Storage Actions<br/>storage_power"]
    end
    
    ActionSpace --> BaseAction
    BaseAction --> CompleteAction
    BaseAction --> PlayableAction
    BaseAction --> PowerlineSetAction
    
    CompleteAction --> Topology
    CompleteAction --> LineStatus
    CompleteAction --> Injection
    CompleteAction --> Redispatch
    CompleteAction --> Storage
    
    Rules --> ActionSpace
    Helper --> ActionSpace
```

**Sources:** [grid2op/tests/test_Action.py:370-376](), [grid2op/Space/GridObjects.py:555-583](), [grid2op/tests/test_attached_envs.py:42-44]()

### Action Components

Actions in Grid2op can modify several aspects of the power grid:

| Component | Description | Key Attributes |
|-----------|-------------|----------------|
| **Topology** | Bus assignments for grid elements | `set_bus`, `change_bus` |
| **Line Status** | Connection status of power lines | `set_line_status`, `change_line_status` |
| **Injections** | Load and generation values | `load_p`, `load_q`, `prod_v` |
| **Redispatch** | Generator output adjustments | `redispatch` |
| **Storage** | Battery/storage operations | `storage_power` |
| **Curtailment** | Renewable generation limits | `curtailment` |

**Sources:** [grid2op/tests/test_Action.py:495-537](), [grid2op/Space/GridObjects.py:555-598]()

### Action Creation and Validation

```mermaid
graph LR
    subgraph "Action Creation Flow"
        Dict["Action Dictionary"]
        ActionSpace_create["ActionSpace.__call__()"]
        BaseAction_init["BaseAction.__init__()"]
        Validation["Action Validation"]
        FinalAction["Valid BaseAction"]
    end
    
    Dict --> ActionSpace_create
    ActionSpace_create --> BaseAction_init
    BaseAction_init --> Validation
    Validation --> FinalAction
    
    subgraph "Validation Components"
        Rules["game_rules.legal_action()"]
        Ambiguous["AmbiguousAction check"]
        Illegal["IllegalAction check"]
    end
    
    Validation --> Rules
    Validation --> Ambiguous
    Validation --> Illegal
```

**Sources:** [grid2op/tests/test_Action.py:388-389](), [grid2op/tests/test_Rules.py:106-160]()

## Observation System

Observations provide agents with information about the current state of the power grid. The observation system is centered around the `ObservationSpace` class, which manages `BaseObservation` instances containing comprehensive grid state data.

### Observation Architecture

```mermaid
graph TB
    subgraph "Observation Management"
        ObservationSpace["ObservationSpace"]
        ObsEnv["_ObsEnv"]
        BackendObs["Backend Observation"]
    end
    
    subgraph "Observation Types"
        BaseObservation["BaseObservation"]
        CompleteObservation["CompleteObservation"]
    end
    
    subgraph "Observation Data"
        GridState["Grid State Data<br/>gen_p, load_p, line_status"]
        Topology["Topology Data<br/>topo_vect, bus assignments"]
        Flows["Power Flows<br/>p_or, q_or, v_or, a_or"]
        Time["Time Information<br/>year, month, day, hour"]
        Forecasts["Forecast Data<br/>simulate(), get_forecast_env()"]
    end
    
    ObservationSpace --> BaseObservation
    BaseObservation --> CompleteObservation
    ObsEnv --> ObservationSpace
    BackendObs --> ObsEnv
    
    CompleteObservation --> GridState
    CompleteObservation --> Topology  
    CompleteObservation --> Flows
    CompleteObservation --> Time
    CompleteObservation --> Forecasts
```

**Sources:** [grid2op/Observation/observationSpace.py:22-60](), [grid2op/Observation/completeObservation.py:12-18](), [grid2op/tests/test_Observation.py:53-112]()

### Observation Content

Observations contain comprehensive information about the power grid state:

| Category | Description | Key Attributes |
|----------|-------------|----------------|
| **Generators** | Production units state | `gen_p`, `gen_q`, `gen_v` |
| **Loads** | Consumption points state | `load_p`, `load_q`, `load_v` |
| **Power Lines** | Transmission lines state | `p_or`, `q_or`, `v_or`, `a_or`, `p_ex`, `q_ex`, `v_ex`, `a_ex` |
| **Topology** | Grid connectivity | `topo_vect`, `line_status` |
| **Time** | Simulation time | `year`, `month`, `day`, `hour_of_day`, `minute_of_hour` |
| **Operational** | Grid operations | `target_dispatch`, `actual_dispatch`, `storage_charge` |

**Sources:** [grid2op/Observation/completeObservation.py:22-80](), [grid2op/tests/test_Observation.py:305-767]()

### Observation Capabilities

```mermaid
graph LR
    subgraph "Observation Features"
        Simulate["obs.simulate(action)"]
        ForecastEnv["obs.get_forecast_env()"]
        StateOf["obs.state_of(element)"]
        Connectivity["obs.get_energy_graph()"]
    end
    
    subgraph "Simulation Results"
        SimObs["Simulated Observation"]
        SimReward["Simulated Reward"] 
        SimDone["Simulated Done"]
        SimInfo["Simulated Info"]
    end
    
    subgraph "Forecast Environment"
        ForecastObs["Future Observations"]
        ForecastActions["Forecast Actions"]
    end
    
    Simulate --> SimObs
    Simulate --> SimReward
    Simulate --> SimDone
    Simulate --> SimInfo
    
    ForecastEnv --> ForecastObs
    ForecastEnv --> ForecastActions
```

**Sources:** [grid2op/Environment/_obsEnv.py:31-39](), [grid2op/tests/test_Observation.py:1760-1800]()

## GridObjects Foundation

Both actions and observations inherit from the `GridObjects` class, which provides the fundamental grid topology information and element indexing system.

### GridObjects Structure

```mermaid
graph TB
    subgraph "Grid Element Organization"
        GridObjects["GridObjects"]
        
        Substations["Substations<br/>n_sub, name_sub, sub_info"]
        Generators["Generators<br/>n_gen, name_gen, gen_to_subid"]
        Loads["Loads<br/>n_load, name_load, load_to_subid"] 
        Lines["Power Lines<br/>n_line, name_line, line_or_to_subid, line_ex_to_subid"]
        Storage["Storage Units<br/>n_storage, name_storage, storage_to_subid"]
    end
    
    subgraph "Topology Mapping"
        TopoVect["topo_vect mapping"]
        PosMapping["Position mappings<br/>load_pos_topo_vect, gen_pos_topo_vect"]
        SubMapping["Substation mappings<br/>load_to_sub_pos, gen_to_sub_pos"]
    end
    
    GridObjects --> Substations
    GridObjects --> Generators
    GridObjects --> Loads
    GridObjects --> Lines
    GridObjects --> Storage
    
    GridObjects --> TopoVect
    GridObjects --> PosMapping
    GridObjects --> SubMapping
```

**Sources:** [grid2op/Space/GridObjects.py:44-200](), [grid2op/Space/GridObjects.py:507-549]()

## Action-Observation Integration

The action and observation systems work together to enable agent-environment interaction through several key integration points.

### Environment Step Process

```mermaid
graph LR
    subgraph "Environment Step"
        ActionReceived["Action Received"]
        ActionValidation["Validate Action"]
        BackendApply["Apply to Backend"]
        PowerFlow["Run PowerFlow"]
        ObsCreation["Create Observation"]
        RewardCalc["Calculate Reward"]
        InfoGather["Gather Info"]
    end
    
    ActionReceived --> ActionValidation
    ActionValidation --> BackendApply
    BackendApply --> PowerFlow
    PowerFlow --> ObsCreation
    ObsCreation --> RewardCalc
    RewardCalc --> InfoGather
    
    subgraph "Return Values"
        ReturnObs["BaseObservation"]
        ReturnReward["float reward"]
        ReturnDone["bool done"]
        ReturnInfo["dict info"]
    end
    
    ObsCreation --> ReturnObs
    RewardCalc --> ReturnReward
    InfoGather --> ReturnDone
    InfoGather --> ReturnInfo
```

**Sources:** [grid2op/tests/test_Environment.py:184-188](), [grid2op/Environment/_obsEnv.py:200-250]()

### Observation Simulation

One of the key features is the ability to simulate actions within observations without affecting the main environment:

```mermaid
graph TB
    subgraph "Observation Simulation"
        CurrentObs["Current Observation"]
        SimulateCall["obs.simulate(action)"]
        ObsEnvCopy["_ObsEnv Copy"]
        SimulatedStep["Simulated env.step()"]
        SimResults["Simulation Results"]
    end
    
    CurrentObs --> SimulateCall
    SimulateCall --> ObsEnvCopy
    ObsEnvCopy --> SimulatedStep
    SimulatedStep --> SimResults
    
    subgraph "Use Cases"
        Planning["Action Planning"]
        Safety["Safety Checking"]
        Optimization["Grid Optimization"]
    end
    
    SimResults --> Planning
    SimResults --> Safety
    SimResults --> Optimization
```

**Sources:** [grid2op/Environment/_obsEnv.py:31-39](), [grid2op/Observation/observationSpace.py:165-200]()

This action-observation system provides a comprehensive interface for agents to understand and control power grid operations, enabling sophisticated decision-making in complex electrical network scenarios.

---

# Page: Backend System

# Backend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.gitignore](.gitignore)
- [CHANGELOG.rst](CHANGELOG.rst)
- [grid2op/Action/_backendAction.py](grid2op/Action/_backendAction.py)
- [grid2op/Action/actionSpace.py](grid2op/Action/actionSpace.py)
- [grid2op/Action/baseAction.py](grid2op/Action/baseAction.py)
- [grid2op/Action/serializableActionSpace.py](grid2op/Action/serializableActionSpace.py)
- [grid2op/Backend/backend.py](grid2op/Backend/backend.py)
- [grid2op/Backend/educPandaPowerBackend.py](grid2op/Backend/educPandaPowerBackend.py)
- [grid2op/Backend/pandaPowerBackend.py](grid2op/Backend/pandaPowerBackend.py)
- [grid2op/Converter/BackendConverter.py](grid2op/Converter/BackendConverter.py)
- [grid2op/Environment/baseEnv.py](grid2op/Environment/baseEnv.py)
- [grid2op/Environment/environment.py](grid2op/Environment/environment.py)
- [grid2op/Observation/baseObservation.py](grid2op/Observation/baseObservation.py)
- [grid2op/Space/GridObjects.py](grid2op/Space/GridObjects.py)
- [grid2op/Space/SerializableSpace.py](grid2op/Space/SerializableSpace.py)
- [grid2op/tests/BaseBackendTest.py](grid2op/tests/BaseBackendTest.py)
- [grid2op/tests/aaa_test_backend_interface.py](grid2op/tests/aaa_test_backend_interface.py)
- [grid2op/tests/test_Action.py](grid2op/tests/test_Action.py)
- [grid2op/tests/test_Agent.py](grid2op/tests/test_Agent.py)
- [grid2op/tests/test_BackendAction.py](grid2op/tests/test_BackendAction.py)
- [grid2op/tests/test_Environment.py](grid2op/tests/test_Environment.py)
- [grid2op/tests/test_Observation.py](grid2op/tests/test_Observation.py)
- [grid2op/tests/test_PandaPowerBackend.py](grid2op/tests/test_PandaPowerBackend.py)
- [grid2op/tests/test_Rules.py](grid2op/tests/test_Rules.py)
- [grid2op/tests/test_n_busbar_per_sub.py](grid2op/tests/test_n_busbar_per_sub.py)
- [grid2op/tests/test_shedding.py](grid2op/tests/test_shedding.py)
- [grid2op/tests/test_soft_overflows.py](grid2op/tests/test_soft_overflows.py)

</details>



## Purpose and Scope

The Backend System is the core computational engine in Grid2Op responsible for power flow calculations and grid state management. It provides an abstraction layer between Grid2Op's high-level simulation environment and underlying power system solvers, enabling different power flow engines to be used interchangeably while maintaining a consistent interface.

This document covers the backend architecture, interface specifications, concrete implementations, and integration patterns. For information about the higher-level Environment orchestration, see [Core Environment System](#3). For details about how actions are processed before reaching the backend, see [Actions and Observations](#3.2).

## Backend Architecture Overview

The Backend System follows an abstract base class pattern with pluggable implementations for different power flow solvers:

### Backend Class Hierarchy

```mermaid
classDiagram
    GridObjects <|-- Backend
    Backend <|-- PandaPowerBackend
    Backend <|-- BackendConverter
    PandaPowerBackend <|-- EducPandaPowerBackend
    
    class GridObjects {
        +n_line: int
        +n_gen: int
        +n_load: int
        +n_sub: int
        +name_line: np.ndarray
        +topo_vect_to_sub: np.ndarray
    }
    
    class Backend {
        <<abstract>>
        +_grid: Any
        +thermal_limit_a: np.ndarray
        +comp_time: float
        +load_grid()*
        +apply_action()*
        +runpf()*
        +get_topo_vect()*
        +generators_info()*
        +loads_info()*
        +lines_or_info()*
        +lines_ex_info()*
    }
    
    class PandaPowerBackend {
        +prod_pu_to_kv: np.ndarray
        +load_pu_to_kv: np.ndarray
        +p_or: np.ndarray
        +q_or: np.ndarray
        +v_or: np.ndarray
        +runpf()
        +apply_action()
    }
    
    class BackendConverter {
        +source_backend: Backend
        +target_backend: Backend
        +convert_action()
        +convert_observation()
    }
```

**Sources:** [grid2op/Backend/backend.py:46-119](), [grid2op/Backend/pandaPowerBackend.py:45-118](), [grid2op/Converter/BackendConverter.py:27-30]()

## Backend Interface and Abstract Methods

The `Backend` class defines the core interface that all backend implementations must satisfy:

### Essential Abstract Methods

```mermaid
graph TB
    subgraph "Backend Interface"
        LoadGrid["load_grid()"]
        ApplyAction["apply_action()"]
        RunPF["runpf()"]
        GetTopo["get_topo_vect()"]
        GenInfo["generators_info()"]
        LoadInfo["loads_info()"]
        LineOrInfo["lines_or_info()"]
        LineExInfo["lines_ex_info()"]
    end
    
    subgraph "Optional Methods"
        Reset["reset()"]
        Copy["copy()"]
        Close["close()"]
        GetLineStatus["get_line_status()"]
        GetLineFlow["get_line_flow()"]
    end
    
    subgraph "Capability Declaration"
        CanHandle2Bus["can_handle_more_than_2_busbar()"]
        CannotHandle2Bus["cannot_handle_more_than_2_busbar()"]
        CanDetach["can_handle_detachment()"]
        CannotDetach["cannot_handle_detachment()"]
    end
    
    LoadGrid --> ApplyAction
    ApplyAction --> RunPF
    RunPF --> GetTopo
    RunPF --> GenInfo
    RunPF --> LoadInfo
    RunPF --> LineOrInfo
    RunPF --> LineExInfo
```

**Sources:** [grid2op/Backend/backend.py:70-98](), [grid2op/Backend/backend.py:203-321]()

### Backend Lifecycle and Capabilities

The backend must declare its capabilities during initialization:

| Method | Purpose | Required |
|--------|---------|----------|
| `load_grid()` | Load power grid from file | Yes |
| `can_handle_more_than_2_busbar()` | Declare support for >2 busbars | Recommended |
| `can_handle_detachment()` | Declare support for load/gen shedding | Recommended |
| `apply_action()` | Modify grid state | Yes |
| `runpf()` | Execute power flow computation | Yes |
| `get_topo_vect()` | Return topology vector | Yes |

**Sources:** [grid2op/Backend/backend.py:203-321](), [grid2op/Backend/backend.py:410-439]()

## Backend Implementations

### PandaPowerBackend

The primary backend implementation uses the pandapower library for power flow calculations:

```mermaid
graph TB
    subgraph "PandaPowerBackend Components"
        PPGrid["pandapower.network"]
        PUConv["Per-unit Converters"]
        StateArrays["State Arrays"]
        ThermalLimits["Thermal Limits"]
    end
    
    subgraph "Conversion Arrays"
        ProdPUKV["prod_pu_to_kv"]
        LoadPUKV["load_pu_to_kv"]
        LineOrPUKV["lines_or_pu_to_kv"]
        LineExPUKV["lines_ex_pu_to_kv"]
    end
    
    subgraph "Result Arrays"
        Por["p_or, q_or, v_or, a_or"]
        Pex["p_ex, q_ex, v_ex, a_ex"]
        LoadRes["load_p, load_q, load_v"]
        ProdRes["prod_p, prod_q, prod_v"]
    end
    
    PPGrid --> PUConv
    PUConv --> StateArrays
    StateArrays --> ThermalLimits
    
    ProdPUKV --> Por
    LoadPUKV --> Pex
    LineOrPUKV --> LoadRes
    LineExPUKV --> ProdRes
```

**Sources:** [grid2op/Backend/pandaPowerBackend.py:67-118](), [grid2op/Backend/pandaPowerBackend.py:145-178]()

### BackendConverter

Enables translation between different backend implementations:

**Sources:** [grid2op/Converter/BackendConverter.py:27-70]()

## Integration with Environment

The Backend integrates with the Environment through a well-defined interaction pattern:

### Environment-Backend Interaction Flow

```mermaid
sequenceDiagram
    participant Env as "Environment"
    participant BkAct as "_BackendAction"
    participant Backend as "Backend"
    participant Solver as "Power Flow Solver"
    
    Env->>BkAct: create backend action
    Env->>Backend: apply_action_public(backend_action)
    Backend->>Backend: apply_action(backend_action)
    Backend->>Solver: modify grid state
    Env->>Backend: runpf()
    Backend->>Solver: run power flow
    Solver-->>Backend: converged results
    Backend-->>Env: power flow status
    Env->>Backend: get_topo_vect()
    Backend-->>Env: topology vector
    Env->>Backend: generators_info()
    Backend-->>Env: generator data
    Env->>Backend: loads_info()
    Backend-->>Env: load data
    Env->>Backend: lines_or_info(), lines_ex_info()
    Backend-->>Env: line flow data
```

**Sources:** [grid2op/Environment/baseEnv.py:575-580](), [grid2op/Backend/backend.py:441-488]()

### Backend State Management

The backend maintains internal state and provides public interfaces:

```mermaid
graph LR
    subgraph "Public API"
        LoadGridPub["load_grid_public()"]
        ApplyActPub["apply_action_public()"]
        ResetPub["reset_public()"]
        CopyPub["copy_public()"]
    end
    
    subgraph "Internal Implementation"
        LoadGrid["load_grid()"]
        ApplyAct["apply_action()"]
        Reset["reset()"]
        Copy["copy()"]
    end
    
    subgraph "State Tracking"
        LoadBusTarget["_load_bus_target"]
        GenBusTarget["_gen_bus_target"]
        StorageBusTarget["_storage_bus_target"]
        ShuntBusTarget["_shunt_bus_target"]
    end
    
    LoadGridPub --> LoadGrid
    ApplyActPub --> ApplyAct
    ResetPub --> Reset
    CopyPub --> Copy
    
    ApplyAct --> LoadBusTarget
    ApplyAct --> GenBusTarget
    ApplyAct --> StorageBusTarget
    ApplyAct --> ShuntBusTarget
```

**Sources:** [grid2op/Backend/backend.py:367-410](), [grid2op/Backend/backend.py:192-201]()

## Backend Action System

The backend processes actions through the `_BackendAction` intermediary:

### Backend Action Processing

```mermaid
graph TB
    subgraph "Action Flow"
        UserAct["BaseAction"]
        EnvAct["Environment Action Processing"]
        BkAct["_BackendAction"]
        Backend["Backend.apply_action()"]
    end
    
    subgraph "_BackendAction Components"
        ActiveBus["active_bus"]
        Injections["prod_p, prod_v, load_p, load_q, storage"]
        Topology["topo__"]
        Shunts["shunts__"]
    end
    
    subgraph "Backend State Updates"
        GridMod["Grid Modifications"]
        BusTargets["Bus Target Arrays"]
        PowerFlow["Power Flow Setup"]
    end
    
    UserAct --> EnvAct
    EnvAct --> BkAct
    BkAct --> Backend
    
    BkAct --> ActiveBus
    BkAct --> Injections
    BkAct --> Topology
    BkAct --> Shunts
    
    Backend --> GridMod
    Backend --> BusTargets
    Backend --> PowerFlow
```

**Sources:** [grid2op/Action/_backendAction.py:458-465](), [grid2op/Backend/backend.py:466-488]()

## Power Flow Computation Process

The backend orchestrates power flow computation through a standardized process:

### Power Flow Execution Pipeline

```mermaid
graph TB
    subgraph "Pre-Computation"
        ValidateGrid["Validate Grid State"]
        PrepareInputs["Prepare Solver Inputs"]
        SetBoundaries["Set Boundary Conditions"]
    end
    
    subgraph "Power Flow Solver"
        Initialize["Initialize Solution"]
        Iterate["Newton-Raphson Iterations"]
        Converge["Check Convergence"]
        Results["Extract Results"]
    end
    
    subgraph "Post-Computation"
        ConvertUnits["Convert Units"]
        UpdateArrays["Update State Arrays"]
        CheckLimits["Check Thermal Limits"]
        UpdateStatus["Update Line Status"]
    end
    
    ValidateGrid --> PrepareInputs
    PrepareInputs --> SetBoundaries
    SetBoundaries --> Initialize
    
    Initialize --> Iterate
    Iterate --> Converge
    Converge --> Iterate
    Converge --> Results
    
    Results --> ConvertUnits
    ConvertUnits --> UpdateArrays
    UpdateArrays --> CheckLimits
    CheckLimits --> UpdateStatus
```

**Sources:** [grid2op/Backend/pandaPowerBackend.py:1055-1200](), [grid2op/Backend/backend.py:892-950]()

### Thermal Limit Monitoring

The backend continuously monitors thermal limits and line status:

| Array | Purpose | Updates |
|-------|---------|---------|
| `thermal_limit_a` | Thermal limits in amperes | Static |
| `_timestep_overflow` | Overflow duration tracking | Each step |
| `line_status` | Line connection status | After power flow |
| `a_or`, `a_ex` | Current flows | After power flow |

**Sources:** [grid2op/Backend/backend.py:155](), [grid2op/Backend/pandaPowerBackend.py:177]()

---

# Page: Data Management and Chronics

# Data Management and Chronics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [grid2op/Chronics/GSFFWFWM.py](grid2op/Chronics/GSFFWFWM.py)
- [grid2op/Chronics/chronicsHandler.py](grid2op/Chronics/chronicsHandler.py)
- [grid2op/Chronics/fromChronix2grid.py](grid2op/Chronics/fromChronix2grid.py)
- [grid2op/Chronics/fromNPY.py](grid2op/Chronics/fromNPY.py)
- [grid2op/Chronics/gridStateFromFile.py](grid2op/Chronics/gridStateFromFile.py)
- [grid2op/Chronics/gridStateFromFileWithForecasts.py](grid2op/Chronics/gridStateFromFileWithForecasts.py)
- [grid2op/Chronics/gridValue.py](grid2op/Chronics/gridValue.py)
- [grid2op/Chronics/handlers/__init__.py](grid2op/Chronics/handlers/__init__.py)
- [grid2op/Chronics/handlers/baseHandler.py](grid2op/Chronics/handlers/baseHandler.py)
- [grid2op/Chronics/handlers/csvForecastHandler.py](grid2op/Chronics/handlers/csvForecastHandler.py)
- [grid2op/Chronics/handlers/csvHandler.py](grid2op/Chronics/handlers/csvHandler.py)
- [grid2op/Chronics/handlers/csvMaintenanceHandler.py](grid2op/Chronics/handlers/csvMaintenanceHandler.py)
- [grid2op/Chronics/handlers/do_nothing_handler.py](grid2op/Chronics/handlers/do_nothing_handler.py)
- [grid2op/Chronics/handlers/jsonMaintenanceHandler.py](grid2op/Chronics/handlers/jsonMaintenanceHandler.py)
- [grid2op/Chronics/handlers/load_q_from_p_handler.py](grid2op/Chronics/handlers/load_q_from_p_handler.py)
- [grid2op/Chronics/handlers/noisyForecastHandler.py](grid2op/Chronics/handlers/noisyForecastHandler.py)
- [grid2op/Chronics/handlers/perfectForecastHandler.py](grid2op/Chronics/handlers/perfectForecastHandler.py)
- [grid2op/Chronics/handlers/persitenceForecastHandler.py](grid2op/Chronics/handlers/persitenceForecastHandler.py)
- [grid2op/Chronics/multiFolder.py](grid2op/Chronics/multiFolder.py)
- [grid2op/Chronics/multifolderWithCache.py](grid2op/Chronics/multifolderWithCache.py)
- [grid2op/Chronics/time_series_from_handlers.py](grid2op/Chronics/time_series_from_handlers.py)
- [grid2op/Episode/EpisodeData.py](grid2op/Episode/EpisodeData.py)
- [grid2op/dtypes.py](grid2op/dtypes.py)
- [grid2op/tests/test_ChronicsHandler.py](grid2op/tests/test_ChronicsHandler.py)
- [grid2op/tests/test_EpisodeData.py](grid2op/tests/test_EpisodeData.py)
- [grid2op/tests/test_MultifolderWithCache_seed.py](grid2op/tests/test_MultifolderWithCache_seed.py)
- [grid2op/tests/test_Runner.py](grid2op/tests/test_Runner.py)
- [grid2op/tests/test_chronics_npy.py](grid2op/tests/test_chronics_npy.py)
- [grid2op/tests/test_ts_handlers.py](grid2op/tests/test_ts_handlers.py)

</details>



This document covers Grid2Op's data management system for time-series data that drives power system simulations. The chronics system provides the temporal evolution of loads, generation, maintenance schedules, and other grid parameters that create realistic simulation scenarios.

For information about the core simulation engine that consumes this data, see [Core Environment System](#3). For details about running simulations across multiple scenarios, see [Simulation and Execution](#4).

## Architecture Overview

Grid2Op's chronics system follows a layered architecture that separates data sources, processing logic, and consumption interfaces:

```mermaid
graph TB
    subgraph "Data Sources"
        CSV["CSV Files<br/>(load_p.csv, prod_p.csv, etc.)"]
        NPY["NumPy Arrays<br/>(FromNPY)"]
        GENERATED["Generated Data<br/>(FromChronix2grid)"]
        HANDLERS["Handler-Based<br/>(FromHandlers)"]
    end
    
    subgraph "Chronics Processing Layer"
        GRIDVALUE["GridValue<br/>(Base Class)"]
        GSFF["GridStateFromFile"]
        GSFFWF["GridStateFromFileWithForecasts"]
        MULTIFOLDER["Multifolder"]
        CACHE["MultifolderWithCache"]
    end
    
    subgraph "Interface Layer"
        CHRONICSHANDLER["ChronicsHandler"]
    end
    
    subgraph "Environment Consumption"
        ENV["Environment"]
        OBS["Observations"]
        FORECASTS["Forecasts"]
    end
    
    CSV --> GSFF
    CSV --> GSFFWF
    NPY --> GRIDVALUE
    GENERATED --> GRIDVALUE
    HANDLERS --> GRIDVALUE
    
    GSFF --> MULTIFOLDER
    GSFFWF --> MULTIFOLDER
    MULTIFOLDER --> CACHE
    
    GRIDVALUE --> CHRONICSHANDLER
    MULTIFOLDER --> CHRONICSHANDLER
    CACHE --> CHRONICSHANDLER
    
    CHRONICSHANDLER --> ENV
    ENV --> OBS
    ENV --> FORECASTS
```

Sources: [grid2op/Chronics/gridValue.py:28-90](), [grid2op/Chronics/chronicsHandler.py:22-49](), [grid2op/Chronics/multiFolder.py:23-58]()

## Core Chronics Classes

### GridValue Base Class

The `GridValue` class provides the fundamental interface for all chronics implementations:

```mermaid
classDiagram
    class GridValue {
        +time_interval: timedelta
        +current_datetime: datetime
        +max_iter: int
        +curr_iter: int
        +maintenance_time: ndarray
        +maintenance_duration: ndarray
        +hazard_duration: ndarray
        +initialize()*
        +load_next()*
        +next_chronics()*
        +done()*
        +forecasts()*
    }
    
    class GridStateFromFile {
        +path: str
        +load_p: ndarray
        +load_q: ndarray
        +prod_p: ndarray
        +prod_v: ndarray
        +maintenance: ndarray
        +hazards: ndarray
    }
    
    class GridStateFromFileWithForecasts {
        +load_p_forecast: ndarray
        +load_q_forecast: ndarray
        +prod_p_forecast: ndarray
        +prod_v_forecast: ndarray
        +h_forecast: tuple
    }
    
    class FromNPY {
        +change_chronics()
        +change_forecasts()
        +change_i_start()
        +change_i_end()
    }
    
    class FromHandlers {
        +gen_p_handler: BaseHandler
        +load_p_handler: BaseHandler
        +gen_p_for_handler: BaseHandler
        +maintenance_handler: BaseHandler
    }
    
    GridValue <|-- GridStateFromFile
    GridStateFromFile <|-- GridStateFromFileWithForecasts
    GridValue <|-- FromNPY
    GridValue <|-- FromHandlers
```

Sources: [grid2op/Chronics/gridValue.py:28-287](), [grid2op/Chronics/gridStateFromFile.py:35-122](), [grid2op/Chronics/gridStateFromFileWithForecasts.py:26-40]()

### File-Based Chronics

`GridStateFromFile` reads chronics data from CSV files with a standardized structure:

| File | Purpose | Format |
|------|---------|---------|
| `prod_p.csv` | Generator active power | Columns: generators, Rows: timesteps |
| `prod_v.csv` | Generator voltage setpoints | Columns: generators, Rows: timesteps |
| `load_p.csv` | Load active power | Columns: loads, Rows: timesteps |
| `load_q.csv` | Load reactive power | Columns: loads, Rows: timesteps |
| `maintenance.csv` | Maintenance schedules | Boolean matrix: lines × timesteps |
| `hazards.csv` | Hazard events | Boolean matrix: lines × timesteps |

Sources: [grid2op/Chronics/gridStateFromFile.py:63-83](), [grid2op/tests/test_ChronicsHandler.py:386-398]()

## Handler System

The modern handler system (`FromHandlers`) provides modular data management through specialized handler classes:

```mermaid
graph TB
    subgraph "Handler Types"
        CSVH["CSVHandler<br/>Read CSV files"]
        DONOTHING["DoNothingHandler<br/>Constant values"]
        CSVFORE["CSVForecastHandler<br/>CSV forecasts"]
        PERFECT["PerfectForecastHandler<br/>Perfect forecasts"]
        NOISY["NoisyForecastHandler<br/>Add forecast noise"]
        MAINTENANCE["CSVMaintenanceHandler<br/>Maintenance schedules"]
    end
    
    subgraph "Data Categories"
        ENV_DATA["Environment Data<br/>load_p, load_q<br/>gen_p, gen_v"]
        FORECAST_DATA["Forecast Data<br/>load_p_for, load_q_for<br/>gen_p_for, gen_v_for"]
        MAINT_DATA["Maintenance Data<br/>maintenance<br/>hazards"]
    end
    
    subgraph "FromHandlers Coordinator"
        FROMHANDLERS["FromHandlers"]
    end
    
    CSVH --> ENV_DATA
    DONOTHING --> ENV_DATA
    CSVFORE --> FORECAST_DATA
    PERFECT --> FORECAST_DATA
    NOISY --> FORECAST_DATA
    MAINTENANCE --> MAINT_DATA
    
    ENV_DATA --> FROMHANDLERS
    FORECAST_DATA --> FROMHANDLERS
    MAINT_DATA --> FROMHANDLERS
```

### Handler Configuration Example

```python
env = grid2op.make(env_name,
                   data_feeding_kwargs={
                       "gridvalueClass": FromHandlers,
                       "gen_p_handler": CSVHandler("prod_p"),
                       "load_p_handler": CSVHandler("load_p"),
                       "gen_v_handler": DoNothingHandler(),
                       "load_q_handler": CSVHandler("load_q"),
                       "gen_p_for_handler": PerfectForecastHandler("prod_p_forecasted"),
                       "load_p_for_handler": NoisyForecastHandler("load_p_forecasted")
                   })
```

Sources: [grid2op/Chronics/time_series_from_handlers.py:27-120](), [grid2op/Chronics/handlers/__init__.py:9-33](), [grid2op/tests/test_ts_handlers.py:76-87]()

## Data Flow and Lifecycle

The chronics system follows a structured data flow through the simulation lifecycle:

```mermaid
sequenceDiagram
    participant ENV as "Environment"
    participant CH as "ChronicsHandler"
    participant GV as "GridValue/Chronics"
    participant H as "Handlers (if used)"
    
    Note over ENV,H: Initialization Phase
    ENV->>CH: initialize()
    CH->>GV: initialize(order_backend_*)
    GV->>H: initialize() for each handler
    
    Note over ENV,H: Episode Start
    ENV->>CH: reset()
    CH->>GV: next_chronics()
    GV->>H: next_chronics() for each handler
    
    Note over ENV,H: Simulation Steps
    loop Each Time Step
        ENV->>CH: load_next()
        CH->>GV: load_next()
        GV->>H: load_next() for each handler
        H-->>GV: current data
        GV-->>CH: injection data + maintenance + hazards
        CH-->>ENV: processed grid state
        
        opt Forecast Request
            ENV->>CH: forecasts()
            CH->>GV: forecasts()
            GV->>H: forecast() for each forecast handler
            H-->>GV: forecast data
            GV-->>CH: forecast scenarios
            CH-->>ENV: forecast data
        end
    end
```

Sources: [grid2op/Chronics/chronicsHandler.py:116-179](), [grid2op/Chronics/time_series_from_handlers.py:265-301]()

## Episode and Scenario Management

### Multifolder Structure

The `Multifolder` class manages multiple simulation scenarios stored in directory structures:

```
chronics_path/
├── scenario_001/
│   ├── load_p.csv
│   ├── prod_p.csv
│   └── maintenance.csv
├── scenario_002/
│   ├── load_p.csv
│   ├── prod_p.csv
│   └── maintenance.csv
└── scenario_003/
    ├── load_p.csv
    ├── prod_p.csv
    └── maintenance.csv
```

The scenarios are processed in alphabetical order and can be filtered:

```python
# Filter scenarios by name pattern
env.chronics_handler.real_data.set_filter(
    lambda path: "february" in path
)
env.chronics_handler.reset()
```

Sources: [grid2op/Chronics/multiFolder.py:23-115](), [grid2op/Chronics/multiFolder.py:246-287]()

### Episode Lifecycle Management

```mermaid
stateDiagram-v2
    [*] --> Initialized: initialize()
    Initialized --> ScenarioReady: next_chronics()
    ScenarioReady --> StepActive: load_next()
    StepActive --> StepActive: load_next()
    StepActive --> ScenarioComplete: done() == True
    ScenarioComplete --> ScenarioReady: next_chronics()
    ScenarioComplete --> [*]: all scenarios complete
    
    note right of StepActive
        Each step provides:
        - Injection data
        - Maintenance schedules
        - Hazard events
        - Forecast data (if available)
    end note
```

Sources: [grid2op/Chronics/gridValue.py:150-230](), [grid2op/Chronics/multiFolder.py:290-330]()

## Performance Optimization

### MultifolderWithCache

The `MultifolderWithCache` class provides significant performance improvements by preloading scenarios into memory:

```mermaid
graph LR
    subgraph "Without Cache"
        DISK1["Disk I/O<br/>Every Reset"]
        SLOW["Slow Performance<br/>~8600 reads for<br/>few dozen steps"]
    end
    
    subgraph "With Cache"
        PRELOAD["Preload All<br/>Scenarios"]
        MEMORY["In-Memory<br/>Access"]
        FAST["Fast Performance<br/>No disk I/O during<br/>simulation"]
    end
    
    subgraph "Usage Pattern"
        CREATE["env.chronics_handler.reset()"]
        FILTER["set_filter() (optional)"]
        LOAD["Load into cache"]
        SIMULATE["Fast simulation"]
    end
    
    CREATE --> FILTER
    FILTER --> LOAD
    LOAD --> SIMULATE
```

### Cache Configuration

```python
# Create environment with cache
env = grid2op.make(env_name, chronics_class=MultifolderWithCache)

# Optional: Filter scenarios
env.chronics_handler.real_data.set_filter(
    lambda x: re.match(".*december.*", x) is not None
)

# Load cache (required step)
env.chronics_handler.reset()

# Now simulation is fast
obs = env.reset()
```

Sources: [grid2op/Chronics/multifolderWithCache.py:19-99](), [grid2op/Chronics/multifolderWithCache.py:168-221]()

## Data Types and Validation

### Supported Data Types

| Data Type | Shape | Description | Required |
|-----------|--------|-------------|----------|
| `load_p` | (timesteps, n_loads) | Load active power | Yes |
| `load_q` | (timesteps, n_loads) | Load reactive power | Yes |
| `prod_p` | (timesteps, n_gens) | Generator active power | Yes |
| `prod_v` | (timesteps, n_gens) | Generator voltage setpoints | Yes |
| `maintenance` | (timesteps, n_lines) | Maintenance boolean matrix | No |
| `hazards` | (timesteps, n_lines) | Hazard boolean matrix | No |
| `*_forecast` | (timesteps, h_forecast, n_elements) | Forecast arrays | No |

### Name Mapping

The `names_chronics_to_backend` parameter handles mismatches between data file names and backend element names:

```python
names_chronics_to_backend = {
    "loads": {
        "2_C-10.61": "load_1_0",  # file name -> backend name
        "3_C151.15": "load_2_1",
    },
    "lines": {
        "1_2_1": "0_1_0",
        "1_5_2": "0_4_1",
    },
    "prods": {
        "1_G137.1": "gen_0_4",
        "3_G36.31": "gen_2_1",
    }
}
```

Sources: [grid2op/tests/test_Runner.py:68-111](), [grid2op/Chronics/gridStateFromFile.py:434-498]()

## Configuration and Customization

### Environment Creation

Chronics can be configured during environment creation:

```python
# Using specific chronics class
env = grid2op.make(env_name,
                   chronics_class=GridStateFromFileWithForecasts,
                   chronics_path="/path/to/data")

# Using handler-based approach
env = grid2op.make(env_name,
                   data_feeding_kwargs={
                       "gridvalueClass": FromHandlers,
                       "load_p_handler": CSVHandler("load_p"),
                       # ... other handlers
                   })

# Using numpy arrays directly
env = grid2op.make(env_name,
                   chronics_class=FromNPY,
                   data_feeding_kwargs={
                       "load_p": load_p_array,
                       "prod_p": prod_p_array,
                       # ... other arrays
                   })
```

### Runtime Configuration

```python
# Change maximum iterations
env.set_max_iter(288)  # One day at 5-minute intervals

# Change chunk size for memory efficiency
env.set_chunk_size(50)

# Fast forward through chronics
env.fast_forward_chronics(100)  # Skip first 100 steps
```

Sources: [grid2op/tests/test_ts_handlers.py:76-120](), [grid2op/tests/test_chronics_npy.py:44-78](), [grid2op/Chronics/chronicsHandler.py:199-240]()

---

# Page: Simulation and Execution

# Simulation and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [grid2op/Environment/maskedEnvironment.py](grid2op/Environment/maskedEnvironment.py)
- [grid2op/Environment/multiMixEnv.py](grid2op/Environment/multiMixEnv.py)
- [grid2op/Environment/timedOutEnv.py](grid2op/Environment/timedOutEnv.py)
- [grid2op/Episode/CompactEpisodeData.py](grid2op/Episode/CompactEpisodeData.py)
- [grid2op/Episode/EpisodeData.py](grid2op/Episode/EpisodeData.py)
- [grid2op/MakeEnv/Make.py](grid2op/MakeEnv/Make.py)
- [grid2op/MakeEnv/MakeFromPath.py](grid2op/MakeEnv/MakeFromPath.py)
- [grid2op/Observation/serializableObservationSpace.py](grid2op/Observation/serializableObservationSpace.py)
- [grid2op/Runner/aux_fun.py](grid2op/Runner/aux_fun.py)
- [grid2op/Runner/runner.py](grid2op/Runner/runner.py)
- [grid2op/tests/test_ChronicsHandler.py](grid2op/tests/test_ChronicsHandler.py)
- [grid2op/tests/test_CompactEpisodeData.py](grid2op/tests/test_CompactEpisodeData.py)
- [grid2op/tests/test_EpisodeData.py](grid2op/tests/test_EpisodeData.py)
- [grid2op/tests/test_Runner.py](grid2op/tests/test_Runner.py)
- [grid2op/tests/test_generate_classes.py](grid2op/tests/test_generate_classes.py)

</details>



This page covers the systems responsible for running power grid simulations, executing episodes, and managing simulation results in Grid2Op. These systems orchestrate the interaction between agents and environments, handle data storage, and provide both single-episode and batch execution capabilities.

For information about creating and configuring environments, see [Core Environment System](#3). For details about integrating with RL frameworks, see [RL Framework Integration](#5).

## Core Simulation Architecture

The simulation and execution system in Grid2Op is built around several key components that work together to orchestrate power grid simulations.

```mermaid
graph TB
    subgraph "Simulation Control"
        RUNNER["Runner<br/>Main Orchestrator"]
        AUX_RUN["_aux_run_one_episode()<br/>Episode Execution"]
        AUX_PAR["_aux_one_process_parrallel()<br/>Parallel Helper"]
    end
    
    subgraph "Environment Management"
        MAKE["grid2op.make()<br/>Environment Factory"]
        ENV["Environment<br/>Grid Simulation"]
        MULTIMIX["MultiMixEnvironment<br/>Multi-Scenario"]
        TIMEDOUT["TimedOutEnvironment<br/>Time Constraints"]
        MASKED["MaskedEnvironment<br/>Line Masking"]
    end
    
    subgraph "Episode Storage"
        EPISODE["EpisodeData<br/>Standard Storage"]
        COMPACT["CompactEpisodeData<br/>Efficient Storage"]
        DISK["Disk Storage<br/>.npz/.json files"]
    end
    
    subgraph "Execution Modes"
        SEQ["_run_sequential()<br/>Single Process"]
        PAR["_run_parrallel()<br/>Multi Process"]
        BATCH["run()<br/>Batch Execution"]
    end
    
    RUNNER --> AUX_RUN
    RUNNER --> SEQ
    RUNNER --> PAR
    PAR --> AUX_PAR
    AUX_PAR --> AUX_RUN
    
    MAKE --> ENV
    MAKE --> MULTIMIX
    ENV --> TIMEDOUT
    ENV --> MASKED
    
    AUX_RUN --> ENV
    AUX_RUN --> EPISODE
    AUX_RUN --> COMPACT
    EPISODE --> DISK
    COMPACT --> DISK
    
    SEQ --> BATCH
    PAR --> BATCH
    
    style RUNNER fill:#e1f5fe,stroke:#01579b,stroke-width:3px
    style AUX_RUN fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
    style ENV fill:#e8f5e8,stroke:#1b5e20,stroke-width:2px
```

Sources: [grid2op/Runner/runner.py:62-1158](), [grid2op/Runner/aux_fun.py:40-103](), [grid2op/MakeEnv/Make.py:287-557]()

## Episode Execution Flow

The core simulation loop follows a well-defined pattern that handles agent-environment interaction, data collection, and state management.

```mermaid
graph TB
    subgraph "Episode Initialization"
        RESET["env.reset()"]
        SEED["Agent/Env Seeding"]
        INIT_OBS["Initial Observation"]
        ALLOC["Memory Allocation"]
    end
    
    subgraph "Step Loop"
        GET_ACT["agent.act(obs, reward)"]
        ENV_STEP["env.step(action)"]
        STORE_DATA["Store Episode Data"]
        CHECK_DONE["Check Done/Max Iter"]
    end
    
    subgraph "Data Management"
        ACTIONS["actions[t] = action"]
        OBS["observations[t+1] = obs"]
        REWARDS["rewards[t] = reward"]
        ENV_ACTS["env_actions[t] = env_action"]
        TIMES["times[t] = duration"]
        LEGAL["legal[t] = action_legal"]
    end
    
    subgraph "Episode Completion"
        EPISODE_DATA["EpisodeData Creation"]
        SAVE_DISK["Save to Disk"]
        RETURN_STATS["Return Statistics"]
    end
    
    RESET --> SEED
    SEED --> INIT_OBS
    INIT_OBS --> ALLOC
    ALLOC --> GET_ACT
    
    GET_ACT --> ENV_STEP
    ENV_STEP --> STORE_DATA
    STORE_DATA --> CHECK_DONE
    CHECK_DONE -->|Continue| GET_ACT
    CHECK_DONE -->|Done| EPISODE_DATA
    
    STORE_DATA --> ACTIONS
    STORE_DATA --> OBS
    STORE_DATA --> REWARDS
    STORE_DATA --> ENV_ACTS
    STORE_DATA --> TIMES
    STORE_DATA --> LEGAL
    
    EPISODE_DATA --> SAVE_DISK
    SAVE_DISK --> RETURN_STATS
    
    style GET_ACT fill:#fff3e0,stroke:#e65100,stroke-width:2px
    style ENV_STEP fill:#e8f5e8,stroke:#1b5e20,stroke-width:2px
    style STORE_DATA fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
```

Sources: [grid2op/Runner/aux_fun.py:106-350](), [grid2op/Episode/EpisodeData.py:166-339]()

## Runner System Architecture

The `Runner` class serves as the main orchestrator for simulation execution, providing both high-level interfaces and low-level control over simulation parameters.

```mermaid
graph TB
    subgraph "Runner Core"
        RUNNER_INIT["Runner.__init__()<br/>Setup Configuration"]
        RUN_METHOD["run()<br/>Main Entry Point"]
        RUN_ONE["run_one_episode()<br/>Single Episode"]
    end
    
    subgraph "Execution Strategies"
        RUN_SEQ["_run_sequential()<br/>Single Thread"]
        RUN_PAR["_run_parrallel()<br/>Multi Thread"]
        NEW_ENV["_new_env()<br/>Environment Factory"]
    end
    
    subgraph "Configuration"
        PARAMS["parameters: Parameters"]
        BACKEND["backendClass: Backend"]
        AGENT["agentClass/agentInstance"]
        CHRONICS["chronics_handler"]
        SPACES["action/observation spaces"]
    end
    
    subgraph "Results"
        STATS["Episode Statistics"]
        EPISODE_DATA["Detailed Episode Data"]
        PATHS["File Paths"]
    end
    
    RUNNER_INIT --> PARAMS
    RUNNER_INIT --> BACKEND
    RUNNER_INIT --> AGENT
    RUNNER_INIT --> CHRONICS
    RUNNER_INIT --> SPACES
    
    RUN_METHOD --> RUN_SEQ
    RUN_METHOD --> RUN_PAR
    RUN_ONE --> NEW_ENV
    RUN_SEQ --> RUN_ONE
    RUN_PAR --> RUN_ONE
    
    RUN_ONE --> STATS
    RUN_ONE --> EPISODE_DATA
    RUN_ONE --> PATHS
    
    style RUNNER_INIT fill:#e1f5fe,stroke:#01579b,stroke-width:3px
    style RUN_METHOD fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
    style NEW_ENV fill:#e8f5e8,stroke:#1b5e20,stroke-width:2px
```

Sources: [grid2op/Runner/runner.py:351-768](), [grid2op/Runner/runner.py:810-1028]()

## Episode Data Storage

Grid2Op provides two main approaches for storing episode data, each optimized for different use cases.

| Storage Type | Class | Use Case | Storage Format | Memory Efficiency |
|--------------|--------|----------|----------------|-------------------|
| Standard | `EpisodeData` | Analysis & Debugging | Individual .npz files | Moderate |
| Compact | `CompactEpisodeData` | Large-scale Training | Single .npz archive | High |

```mermaid
graph TB
    subgraph "Episode Data Types"
        EPISODE["EpisodeData<br/>Standard Format"]
        COMPACT["CompactEpisodeData<br/>Compact Format"]
    end
    
    subgraph "Data Components"
        ACTIONS["actions: Action vectors"]
        OBS["observations: Observation vectors"]
        REWARDS["rewards: Reward values"]
        ENV_ACTS["env_actions: Environment modifications"]
        ATTACKS["attacks: Opponent actions"]
        META["meta: Episode metadata"]
        TIMES["times: Execution timings"]
        LEGAL["legal/ambiguous: Action validity"]
    end
    
    subgraph "Storage Backend"
        NPZ["NumPy .npz Archives"]
        JSON["JSON Metadata"]
        DISK["Disk Storage"]
    end
    
    subgraph "Access Methods"
        FROM_DISK["from_disk()<br/>Load from storage"]
        TO_DISK["to_disk()<br/>Save to storage"]
        LIST_EP["list_episode()<br/>Discover episodes"]
    end
    
    EPISODE --> ACTIONS
    EPISODE --> OBS
    EPISODE --> REWARDS
    EPISODE --> ENV_ACTS
    EPISODE --> ATTACKS
    EPISODE --> META
    EPISODE --> TIMES
    EPISODE --> LEGAL
    
    COMPACT --> ACTIONS
    COMPACT --> OBS
    COMPACT --> REWARDS
    COMPACT --> ENV_ACTS
    COMPACT --> ATTACKS
    COMPACT --> META
    COMPACT --> TIMES
    COMPACT --> LEGAL
    
    ACTIONS --> NPZ
    OBS --> NPZ
    REWARDS --> NPZ
    META --> JSON
    
    NPZ --> DISK
    JSON --> DISK
    
    DISK --> FROM_DISK
    TO_DISK --> DISK
    LIST_EP --> DISK
    
    style EPISODE fill:#e1f5fe,stroke:#01579b,stroke-width:2px
    style COMPACT fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
    style NPZ fill:#e8f5e8,stroke:#1b5e20,stroke-width:2px
```

Sources: [grid2op/Episode/EpisodeData.py:29-131](), [grid2op/Episode/CompactEpisodeData.py:16-79]()

## Advanced Execution Scenarios

Grid2Op supports several specialized environment types that extend the basic simulation capabilities for specific research and operational scenarios.

### MultiMixEnvironment

The `MultiMixEnvironment` enables training across multiple environment configurations, each representing different operational scenarios or grid topologies.

```mermaid
graph TB
    subgraph "MultiMix Structure"
        MULTIMIX["MultiMixEnvironment<br/>Container"]
        MIX1["Mix 1<br/>Environment A"]
        MIX2["Mix 2<br/>Environment B"] 
        MIX3["Mix N<br/>Environment N"]
    end
    
    subgraph "Mix Selection"
        CURRENT["current_env<br/>Active Mix"]
        INDEX["env_index<br/>Current Index"]
        ITERATOR["__iter__()<br/>Mix Iterator"]
        GETITEM["__getitem__()<br/>Direct Access"]
    end
    
    subgraph "Shared Components"
        GRID["GridObjects<br/>Shared Grid Structure"]
        SPACES["Action/Observation Spaces"]
        BACKEND["Backend Configuration"]
    end
    
    MULTIMIX --> MIX1
    MULTIMIX --> MIX2
    MULTIMIX --> MIX3
    
    MULTIMIX --> CURRENT
    MULTIMIX --> INDEX
    MULTIMIX --> ITERATOR
    MULTIMIX --> GETITEM
    
    MIX1 --> GRID
    MIX2 --> GRID
    MIX3 --> GRID
    
    GRID --> SPACES
    GRID --> BACKEND
    
    style MULTIMIX fill:#e1f5fe,stroke:#01579b,stroke-width:3px
    style CURRENT fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
```

Sources: [grid2op/Environment/multiMixEnv.py:76-552]()

### Specialized Environment Wrappers

Grid2Op provides environment wrappers that modify simulation behavior for specific research scenarios.

| Environment Type | Class | Purpose | Key Features |
|------------------|--------|---------|--------------|
| Timed | `TimedOutEnvironment` | Real-time constraints | Automatic do-nothing actions on timeout |
| Masked | `MaskedEnvironment` | Line protection | Prevents disconnection of specified lines |

```mermaid
graph TB
    subgraph "Base Environment"
        BASE["Environment<br/>Core Simulation"]
    end
    
    subgraph "Timing Wrapper"
        TIMED["TimedOutEnvironment<br/>Time Constraints"]
        TIMEOUT["time_out_ms<br/>Action Timeout"]
        DN_ACTS["Do-Nothing Actions<br/>On Timeout"]
    end
    
    subgraph "Masking Wrapper"
        MASKED["MaskedEnvironment<br/>Line Protection"]
        MASK["lines_of_interest<br/>Protected Lines"]
        INF_LIMITS["Infinite Thermal Limits<br/>For Masked Lines"]
    end
    
    BASE --> TIMED
    BASE --> MASKED
    
    TIMED --> TIMEOUT
    TIMED --> DN_ACTS
    
    MASKED --> MASK
    MASKED --> INF_LIMITS
    
    style BASE fill:#e8f5e8,stroke:#1b5e20,stroke-width:2px
    style TIMED fill:#fff3e0,stroke:#e65100,stroke-width:2px
    style MASKED fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
```

Sources: [grid2op/Environment/timedOutEnv.py:22-95](), [grid2op/Environment/maskedEnvironment.py:21-127]()

## Parallel Execution and Batch Processing

The Runner supports both sequential and parallel execution modes for large-scale experiments and batch processing.

```mermaid
graph TB
    subgraph "Execution Control"
        RUN["runner.run()<br/>Main Interface"]
        NB_PROC["nb_process<br/>Process Count"]
        NB_EP["nb_episode<br/>Episode Count"]
    end
    
    subgraph "Sequential Mode"
        SEQ["_run_sequential()<br/>Single Process"]
        SEQ_LOOP["Episode Loop<br/>One by One"]
    end
    
    subgraph "Parallel Mode"
        PAR["_run_parrallel()<br/>Multi Process"]
        POOL["Pool(nb_process)<br/>Process Pool"]
        WORKER["_aux_one_process_parrallel()<br/>Worker Function"]
        EPISODE_SPLIT["Episode Distribution<br/>Across Workers"]
    end
    
    subgraph "Process Coordination"
        SEEDS["env_seeds/agent_seeds<br/>Reproducibility"]
        PARAMS["Parameter Copying<br/>Per Process"]
        RESULTS["Result Aggregation<br/>Cross-Process"]
    end
    
    RUN --> NB_PROC
    RUN --> NB_EP
    
    NB_PROC -->|== 1| SEQ
    NB_PROC -->|> 1| PAR
    
    SEQ --> SEQ_LOOP
    
    PAR --> POOL
    PAR --> EPISODE_SPLIT
    POOL --> WORKER
    
    WORKER --> SEEDS
    WORKER --> PARAMS
    WORKER --> RESULTS
    
    style RUN fill:#e1f5fe,stroke:#01579b,stroke-width:3px
    style PAR fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
    style WORKER fill:#e8f5e8,stroke:#1b5e20,stroke-width:2px
```

Sources: [grid2op/Runner/runner.py:969-1028](), [grid2op/Runner/aux_fun.py:40-103]()

## Key APIs and Usage Patterns

### Basic Runner Usage

```python
# Create and configure runner
runner = Runner(**env.get_params_for_runner(), agentClass=MyAgent)

# Run multiple episodes
results = runner.run(nb_episode=10, max_iter=100)

# Run with detailed episode data
results = runner.run(nb_episode=5, add_detailed_output=True)
for episode_id, name, reward, steps, max_steps, episode_data in results:
    # Access detailed episode information
    actions = episode_data.actions
    observations = episode_data.observations
```

### Parallel Execution

```python
# Parallel execution with seeding
results = runner.run(
    nb_episode=20,
    nb_process=4,
    env_seeds=[1, 2, 3, 4] * 5,  # Reproducible seeds
    agent_seeds=[10, 20, 30, 40] * 5
)
```

### Episode Data Management

```python
# Save episodes to disk
runner.run(nb_episode=5, path_save="/path/to/results")

# Load episodes from disk
episodes = EpisodeData.list_episode("/path/to/results")
for path, episode_name in episodes:
    episode = EpisodeData.from_disk(path, episode_name)
    # Analyze episode data
```

Sources: [grid2op/Runner/runner.py:1088-1158](), [grid2op/Episode/EpisodeData.py:437-514]()

---

# Page: Runner System

# Runner System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [grid2op/Episode/EpisodeData.py](grid2op/Episode/EpisodeData.py)
- [grid2op/MakeEnv/UpdateEnv.py](grid2op/MakeEnv/UpdateEnv.py)
- [grid2op/tests/test_ChronicsHandler.py](grid2op/tests/test_ChronicsHandler.py)
- [grid2op/tests/test_EpisodeData.py](grid2op/tests/test_EpisodeData.py)
- [grid2op/tests/test_MakeEnv.py](grid2op/tests/test_MakeEnv.py)
- [grid2op/tests/test_Runner.py](grid2op/tests/test_Runner.py)

</details>



## Purpose and Scope

The Runner System provides the core infrastructure for orchestrating simulation execution and managing multiple episodes in Grid2Op. It serves as the primary interface for running agents against power grid environments, handling both sequential and parallel execution modes, and managing episode data storage and retrieval.

For information about episode data storage and analysis, see [Episode Management](#4.2). For multi-environment training scenarios, see [Multi-Environment Training](#4.3).

## Overview

The `Runner` class is the central component responsible for executing simulation episodes. It coordinates the interaction between agents, environments, and chronics data while providing flexible execution modes and comprehensive result management. The Runner abstracts the complexity of episode execution, allowing users to focus on agent development and evaluation.

**Runner Architecture and Data Flow**

```mermaid
graph TB
    subgraph "Runner System"
        R["Runner"]
        CONFIG["Configuration"]
        EXEC["Execution Engine"]
        STORAGE["Episode Storage"]
    end
    
    subgraph "Input Components"
        ENV["Environment"]
        AGENT["Agent"]
        CHRONICS["Chronics"]
        PARAMS["Parameters"]
    end
    
    subgraph "Execution Modes"
        SEQ["Sequential Execution"]
        PAR["Parallel Execution"]
        SINGLE["Single Episode"]
    end
    
    subgraph "Output Management"
        EPISODES["EpisodeData"]
        RESULTS["Result Tuples"]
        DISK["Disk Storage"]
    end
    
    R --> CONFIG
    R --> EXEC
    R --> STORAGE
    
    ENV --> R
    AGENT --> R
    CHRONICS --> R
    PARAMS --> R
    
    EXEC --> SEQ
    EXEC --> PAR
    EXEC --> SINGLE
    
    STORAGE --> EPISODES
    STORAGE --> RESULTS
    STORAGE --> DISK
```

Sources: [grid2op/tests/test_Runner.py:118-129](), [grid2op/Episode/EpisodeData.py:29-131]()

## Core Components

### Runner Class

The `Runner` class serves as the main orchestrator for simulation execution. It encapsulates environment configuration, agent management, and episode execution logic.

**Key Responsibilities:**
- Environment initialization and configuration
- Agent lifecycle management
- Episode execution coordination
- Result collection and storage
- Resource management for parallel execution

**Runner Configuration and Dependencies**

```mermaid
graph TB
    subgraph "Runner Configuration"
        RUNNER["Runner"]
        INIT_PARAMS["Initialization Parameters"]
        RUNTIME_PARAMS["Runtime Parameters"]
    end
    
    subgraph "Environment Setup"
        GRID_PATH["init_grid_path"]
        ENV_PATH["init_env_path"]
        CHRON_PATH["path_chron"]
        BACKEND["backendClass"]
    end
    
    subgraph "Agent Configuration"
        AGENT_CLASS["agentClass"]
        AGENT_INSTANCE["agentInstance"]
        AGENT_SEEDS["agent_seeds"]
    end
    
    subgraph "Execution Control"
        MAX_ITER["max_iter"]
        NB_EPISODE["nb_episode"]
        NB_PROCESS["nb_process"]
        EPISODE_ID["episode_id"]
    end
    
    RUNNER --> INIT_PARAMS
    RUNNER --> RUNTIME_PARAMS
    
    INIT_PARAMS --> GRID_PATH
    INIT_PARAMS --> ENV_PATH
    INIT_PARAMS --> CHRON_PATH
    INIT_PARAMS --> BACKEND
    INIT_PARAMS --> AGENT_CLASS
    
    RUNTIME_PARAMS --> MAX_ITER
    RUNTIME_PARAMS --> NB_EPISODE
    RUNTIME_PARAMS --> NB_PROCESS
    RUNTIME_PARAMS --> EPISODE_ID
    RUNTIME_PARAMS --> AGENT_SEEDS
    RUNTIME_PARAMS --> AGENT_INSTANCE
```

Sources: [grid2op/tests/test_Runner.py:118-129](), [grid2op/tests/test_Runner.py:342-346]()

### Execution Engine

The execution engine handles the actual running of episodes through different modes:

**Sequential Execution (`_run_sequential`)**
- Executes episodes one after another in a single process
- Suitable for debugging and development
- Provides deterministic execution order

**Parallel Execution (`_run_parrallel`)**
- Distributes episodes across multiple processes
- Significantly improves execution speed for large-scale evaluations
- Requires careful seed management for reproducibility

**Single Episode Execution (`run_one_episode`)**
- Executes a single episode with detailed output options
- Provides comprehensive episode data including actions, observations, and rewards
- Supports both summary and detailed output modes

Sources: [grid2op/tests/test_Runner.py:156-165](), [grid2op/tests/test_Runner.py:227-244]()

## Execution Modes

### Sequential Mode

Sequential execution processes episodes one at a time within a single process. This mode is ideal for development, debugging, and scenarios where deterministic execution order is required.

```python
# Sequential execution example from tests
res = runner._run_sequential(nb_episode=3, path_save=f)
```

### Parallel Mode

Parallel execution distributes episodes across multiple processes to improve performance. The Runner manages process coordination and result aggregation.

```python
# Parallel execution example from tests
res = runner._run_parrallel(nb_episode=2, nb_process=2, max_iter=10)
```

**Parallel Execution Flow**

```mermaid
graph TB
    subgraph "Main Process"
        RUNNER["Runner"]
        COORDINATOR["Process Coordinator"]
        COLLECTOR["Result Collector"]
    end
    
    subgraph "Worker Processes"
        P1["Process 1"]
        P2["Process 2"]
        PN["Process N"]
    end
    
    subgraph "Episode Distribution"
        EP1["Episode 1"]
        EP2["Episode 2"]
        EPM["Episode M"]
    end
    
    subgraph "Result Aggregation"
        RESULTS["Aggregated Results"]
        EPISODES["Episode Data"]
    end
    
    RUNNER --> COORDINATOR
    COORDINATOR --> P1
    COORDINATOR --> P2
    COORDINATOR --> PN
    
    EP1 --> P1
    EP2 --> P2
    EPM --> PN
    
    P1 --> COLLECTOR
    P2 --> COLLECTOR
    PN --> COLLECTOR
    
    COLLECTOR --> RESULTS
    COLLECTOR --> EPISODES
```

Sources: [grid2op/tests/test_Runner.py:138-154](), [grid2op/Runner/aux_fun.py:30]()

### Single Episode Mode

Single episode execution provides the most detailed output and is primarily used for analysis and debugging.

```python
# Single episode with detailed output
_, _, cum_reward, timestep, max_ts, episode_data = runner.run_one_episode(
    max_iter=10, detailed_output=True
)
```

Sources: [grid2op/tests/test_EpisodeData.py:180-182]()

## Configuration and Parameters

### Initialization Parameters

The Runner requires several parameters for initialization:

| Parameter | Type | Description |
|-----------|------|-------------|
| `init_grid_path` | str | Path to the grid configuration file |
| `init_env_path` | str | Path to the environment configuration |
| `path_chron` | str | Path to chronics data |
| `backendClass` | class | Backend class for power flow computation |
| `agentClass` | class | Agent class for decision making |
| `rewardClass` | class | Reward function class |
| `max_iter` | int | Maximum iterations per episode |

### Runtime Parameters

The `run()` method accepts various parameters for execution control:

| Parameter | Type | Description |
|-----------|------|-------------|
| `nb_episode` | int | Number of episodes to run |
| `nb_process` | int | Number of parallel processes |
| `max_iter` | int | Maximum steps per episode |
| `episode_id` | list | Specific episode IDs to run |
| `env_seeds` | list | Environment seeds for reproducibility |
| `agent_seeds` | list | Agent seeds for reproducibility |
| `path_save` | str | Path for saving episode data |
| `add_detailed_output` | bool | Include detailed episode data |

Sources: [grid2op/tests/test_Runner.py:329-355](), [grid2op/tests/test_Runner.py:647-664]()

## Integration with Other Systems

### Environment Integration

The Runner integrates closely with the Grid2Op environment system:

```python
# Creating a runner from environment parameters
runner = Runner(**env.get_params_for_runner())
```

**Runner-Environment Integration**

```mermaid
graph TB
    subgraph "Environment System"
        ENV["Environment"]
        BACKEND["Backend"]
        CHRONICS["ChronicsHandler"]
        SPACES["Action/Observation Spaces"]
    end
    
    subgraph "Runner System"
        RUNNER["Runner"]
        EXECUTOR["Episode Executor"]
        MANAGER["Resource Manager"]
    end
    
    subgraph "Agent System"
        AGENT["Agent"]
        POLICY["Policy"]
        SEEDS["Agent Seeds"]
    end
    
    subgraph "Data Management"
        EPISODE_DATA["EpisodeData"]
        STORAGE["Disk Storage"]
        RESULTS["Result Tuples"]
    end
    
    ENV --> RUNNER
    BACKEND --> RUNNER
    CHRONICS --> RUNNER
    SPACES --> RUNNER
    
    RUNNER --> EXECUTOR
    RUNNER --> MANAGER
    
    AGENT --> EXECUTOR
    POLICY --> EXECUTOR
    SEEDS --> EXECUTOR
    
    EXECUTOR --> EPISODE_DATA
    EXECUTOR --> STORAGE
    EXECUTOR --> RESULTS
```

Sources: [grid2op/tests/test_Runner.py:316-326](), [grid2op/tests/test_MakeEnv.py:104-105]()

### Agent Integration

The Runner supports both agent classes and agent instances:

```python
# Using agent class
runner = Runner(agentClass=RandomAgent, **other_params)

# Using agent instance
my_agent = CustomAgent(action_space)
runner = Runner(agentInstance=my_agent, **other_params)
```

### Seed Management

The Runner provides comprehensive seed management for reproducible experiments:

```python
# Setting seeds for reproducibility
res = runner.run(
    nb_episode=3,
    env_seeds=[1, 2, 3],
    agent_seeds=[5, 6, 7]
)
```

Sources: [grid2op/tests/test_Runner.py:328-360](), [grid2op/tests/test_Runner.py:362-399]()

### Episode Data Storage

The Runner automatically manages episode data storage when a save path is provided:

```python
# Running with episode data storage
res = runner.run(
    nb_episode=2,
    path_save="/path/to/save/episodes"
)
```

The Runner creates structured directories for each episode and saves comprehensive simulation data including actions, observations, rewards, and metadata.

Sources: [grid2op/tests/test_EpisodeData.py:143-160](), [grid2op/tests/test_EpisodeData.py:212-227]()

---

# Page: Episode Management

# Episode Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [grid2op/Episode/EpisodeData.py](grid2op/Episode/EpisodeData.py)
- [grid2op/Episode/EpisodeReplay.py](grid2op/Episode/EpisodeReplay.py)
- [grid2op/Plot/EpisodeReplay.py](grid2op/Plot/EpisodeReplay.py)
- [grid2op/PlotGrid/BasePlot.py](grid2op/PlotGrid/BasePlot.py)
- [grid2op/PlotGrid/LayoutUtil.py](grid2op/PlotGrid/LayoutUtil.py)
- [grid2op/PlotGrid/PlotMatplot.py](grid2op/PlotGrid/PlotMatplot.py)
- [grid2op/PlotGrid/PlotPlotly.py](grid2op/PlotGrid/PlotPlotly.py)
- [grid2op/PlotGrid/PlotUtil.py](grid2op/PlotGrid/PlotUtil.py)
- [grid2op/tests/BaseRedispTest.py](grid2op/tests/BaseRedispTest.py)
- [grid2op/tests/test_ChronicsHandler.py](grid2op/tests/test_ChronicsHandler.py)
- [grid2op/tests/test_EpisodeData.py](grid2op/tests/test_EpisodeData.py)
- [grid2op/tests/test_RedispatchEnv.py](grid2op/tests/test_RedispatchEnv.py)
- [grid2op/tests/test_Runner.py](grid2op/tests/test_Runner.py)

</details>



Episode management in Grid2Op provides a comprehensive system for storing, retrieving, and analyzing simulation episodes. This system captures all relevant data from agent-environment interactions during simulation runs, enabling detailed post-hoc analysis, visualization, and replay of agent behavior.

For information about running simulations that generate episodes, see [Runner System](#4.1). For visualization and plotting capabilities, see [Visualization and Analysis](#7).

## Core Architecture

The episode management system is built around the `EpisodeData` class, which serves as the central data structure for storing all information related to a single simulation episode.

### EpisodeData Structure

```mermaid
graph TB
    subgraph "EpisodeData Class"
        ED["EpisodeData"]
        ED --> ACT["actions: CollectionWrapper"]
        ED --> OBS["observations: CollectionWrapper"] 
        ED --> ENV["env_actions: CollectionWrapper"]
        ED --> ATT["attacks: CollectionWrapper"]
        ED --> REW["rewards: numpy.array"]
        ED --> META["meta: dict"]
        ED --> TIMES["times: numpy.array"]
        ED --> PARAMS["parameters: dict"]
    end
    
    subgraph "File Storage"
        DIR["Episode Directory"]
        DIR --> ACTFILE["actions.npz"]
        DIR --> OBSFILE["observations.npz"]
        DIR --> ENVFILE["env_modifications.npz"]
        DIR --> ATTFILE["opponent_attack.npz"]
        DIR --> REWFILE["rewards.npz"]
        DIR --> METAFILE["episode_meta.json"]
        DIR --> PARAMFILE["_parameters.json"]
        DIR --> TIMEFILE["episode_times.json"]
    end
    
    ED -.->|"to_disk()"| DIR
    DIR -.->|"from_disk()"| ED
```

**Episode Data Components Diagram**

Sources: [grid2op/Episode/EpisodeData.py:29-194](), [grid2op/Episode/EpisodeData.py:133-151]()

### File Organization

Episodes are stored in a hierarchical directory structure where each episode gets its own subdirectory containing standardized files:

| File Name | Type | Content |
|-----------|------|---------|
| `episode_meta.json` | JSON | Metadata (cumulative reward, timestamps, grid info) |
| `_parameters.json` | JSON | Environment parameters used |
| `episode_times.json` | JSON | Execution timing information |
| `actions.npz` | NPZ | Agent actions as vectorized arrays |
| `observations.npz` | NPZ | Environment observations |
| `env_modifications.npz` | NPZ | Environment-imposed changes |
| `rewards.npz` | NPZ | Rewards received at each timestep |
| `opponent_attack.npz` | NPZ | Opponent/adversarial actions |

Sources: [grid2op/Episode/EpisodeData.py:138-151](), [grid2op/Episode/EpisodeData.py:778-839]()

## Episode Creation and Storage

Episodes are primarily created during `Runner` execution, with the `EpisodeData` class handling both real-time data collection and disk serialization.

### Creation Workflow

```mermaid
sequenceDiagram
    participant R as "Runner"
    participant E as "Environment" 
    participant ED as "EpisodeData"
    participant FS as "File System"
    
    R->>+ED: Initialize episode storage
    R->>+E: Run simulation step
    E->>E: Execute agent action
    E-->>R: Return obs, reward, done, info
    R->>ED: incr_store(obs, action, reward, ...)
    ED->>ED: Update collections
    Note over R,ED: Repeat for each timestep
    R->>ED: set_meta(env, timestep, cum_reward, ...)
    R->>ED: to_disk()
    ED->>FS: Write all episode files
```

**Episode Storage Workflow**

The `incr_store()` method is called at each simulation timestep to incrementally build the episode data:

```python
def incr_store(self, efficient_storing, time_step, time_step_duration, 
               reward, env_act, act, obs, opp_attack, info)
```

Sources: [grid2op/Episode/EpisodeData.py:633-733](), [grid2op/tests/test_Runner.py:180-182]()

### Storage Modes

The system supports two storage approaches:

- **Efficient Storage**: Pre-allocates arrays for known episode length, enabling fast in-place updates
- **Dynamic Storage**: Uses concatenation for unknown episode lengths (less efficient)

The mode is determined by the `efficient_storing` parameter passed to storage methods.

Sources: [grid2op/Episode/EpisodeData.py:693-733]()

## Episode Loading and Access

### Loading Episodes from Disk

The `from_disk()` class method reconstructs `EpisodeData` objects from stored files:

```python
episode_data = EpisodeData.from_disk(agent_path="/path/to/results", name="episode_001")
```

### Episode Discovery

The `list_episode()` static method scans directories to find valid episodes:

```python
episodes = EpisodeData.list_episode("/path/to/agent/results")
for full_path, episode_name in episodes:
    episode = EpisodeData.from_disk(full_path, episode_name)
```

### Data Access Patterns

```mermaid
graph LR
    subgraph "EpisodeData Access"
        ED["EpisodeData"] 
        ED --> CW1["actions[i]"]
        ED --> CW2["observations[i]"] 
        ED --> CW3["rewards[i]"]
        ED --> META["meta['cumulative_reward']"]
    end
    
    subgraph "Iteration Patterns"
        ITER1["for action in episode.actions"]
        ITER2["for obs in episode.observations"]
        ITER3["episode.go_to(timestep)"]
        ITER4["episode.reboot()"]
    end
    
    ED --> ITER1
    ED --> ITER2
    ED --> ITER3
    ED --> ITER4
```

**Episode Data Access Patterns**

Sources: [grid2op/Episode/EpisodeData.py:408-436](), [grid2op/Episode/EpisodeData.py:437-570]()

## Episode Analysis and Visualization

### EpisodeReplay System

The `EpisodeReplay` class provides visualization capabilities for stored episodes:

```mermaid
graph TB
    subgraph "Episode Replay Architecture"
        ER["EpisodeReplay"]
        ER --> ED["EpisodeData.from_disk()"]
        ER --> PLOT["PlotMatplot/PlotPlotly"]
        ER --> VIZ["Visualization Loop"]
    end
    
    subgraph "Output Formats"
        VIZ --> DISP["Interactive Display"]
        VIZ --> GIF["GIF Export"]
        VIZ --> IMG["Frame Images"]
    end
    
    subgraph "Replay Controls"
        CTRL["Replay Parameters"]
        CTRL --> FPS["fps: frame rate"]
        CTRL --> RANGE["start_step, end_step"]
        CTRL --> INFO["line_info, gen_info, load_info"]
    end
    
    CTRL --> VIZ
```

**Episode Replay System Architecture**

The replay system supports multiple visualization backends and export formats:

```python
replay = EpisodeReplay(agent_path="/path/to/results")
replay.replay_episode(episode_id="episode_001", 
                      fps=2.0, 
                      gif_name="simulation", 
                      line_info="rho")
```

Sources: [grid2op/Episode/EpisodeReplay.py:20-210](), [grid2op/Episode/EpisodeReplay.py:67-186]()

### Integration with Plotting System

Episode visualization leverages the Grid2Op plotting infrastructure:

- **PlotMatplot**: Matplotlib-based rendering for static and animated plots
- **PlotPlotly**: Interactive web-based visualizations
- **PlotPyGame**: Real-time display (deprecated)

Sources: [grid2op/Episode/EpisodeReplay.py:130-136](), [grid2op/PlotGrid/PlotMatplot.py:70-152]()

## Advanced Features

### Backward Compatibility

The episode system maintains backward compatibility across Grid2Op versions through version detection and automatic data migration:

```mermaid
graph TB
    subgraph "Version Compatibility System"
        VER["Episode Version Detection"]
        VER --> V1["Grid2Op ≤ 1.4.0"]
        VER --> V2["Grid2Op ≥ 1.5.0"] 
        VER --> V3["Current Version"]
    end
    
    subgraph "Migration Handling"
        WARN["Compatibility Warnings"]
        CONVERT["Data Format Conversion"]
        LOAD["Safe Loading"]
    end
    
    V1 --> WARN
    V2 --> CONVERT
    V3 --> LOAD
```

**Version Compatibility Management**

The system uses `grid2op.info` files and metadata to detect episode versions and apply appropriate loading strategies.

Sources: [grid2op/Episode/EpisodeData.py:539-545](), [grid2op/tests/test_Runner.py:483-578]()

### Legal and Ambiguous Action Tracking

Recent versions track action legality and ambiguity for detailed analysis:

```python
# Access action legality information
legal_actions = episode_data.legal      # Boolean array
ambiguous_actions = episode_data.ambiguous  # Boolean array
```

This feature enables analysis of agent decision quality and rule compliance.

Sources: [grid2op/Episode/EpisodeData.py:287-289](), [grid2op/Episode/EpisodeData.py:725-732](), [grid2op/tests/test_Runner.py:605-644]()

### Serialization Optimization

The system provides memory and disk efficiency through:

- **Compressed Storage**: NPZ format with compression for numerical data
- **Selective Loading**: Option to load only actions and observations (`_only_act_obs=True`)
- **Efficient Updates**: In-place array updates during episode recording

Sources: [grid2op/Episode/EpisodeData.py:471-485](), [grid2op/Episode/EpisodeData.py:810-830]()

## Integration Points

The episode management system integrates with several other Grid2Op components:

### Runner Integration

Episodes are automatically created when using `Runner.run()` with `path_save` parameter:

```python
runner = Runner(**env.get_params_for_runner())
results = runner.run(nb_episode=5, path_save="/results/agent_logs")
```

### Multi-Environment Support

Episode management works seamlessly with `MultiMixEnvironment` and parallel execution scenarios, maintaining separate episode records for each simulation thread.

### Opponent and Security Features

Episodes capture adversarial actions and alert information when opponent systems are active, enabling security analysis and attack pattern recognition.

Sources: [grid2op/tests/test_EpisodeData.py:229-271](), [grid2op/Episode/EpisodeData.py:219-224]()

---

# Page: Multi-Environment Training

# Multi-Environment Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [grid2op/Environment/maskedEnvironment.py](grid2op/Environment/maskedEnvironment.py)
- [grid2op/Environment/multiMixEnv.py](grid2op/Environment/multiMixEnv.py)
- [grid2op/Environment/timedOutEnv.py](grid2op/Environment/timedOutEnv.py)
- [grid2op/Episode/CompactEpisodeData.py](grid2op/Episode/CompactEpisodeData.py)
- [grid2op/MakeEnv/Make.py](grid2op/MakeEnv/Make.py)
- [grid2op/MakeEnv/MakeFromPath.py](grid2op/MakeEnv/MakeFromPath.py)
- [grid2op/Observation/serializableObservationSpace.py](grid2op/Observation/serializableObservationSpace.py)
- [grid2op/Runner/aux_fun.py](grid2op/Runner/aux_fun.py)
- [grid2op/Runner/runner.py](grid2op/Runner/runner.py)
- [grid2op/data/l2rpn_case14_sandbox_diff_grid/config.py](grid2op/data/l2rpn_case14_sandbox_diff_grid/config.py)
- [grid2op/tests/test_CompactEpisodeData.py](grid2op/tests/test_CompactEpisodeData.py)
- [grid2op/tests/test_MultiMix.py](grid2op/tests/test_MultiMix.py)
- [grid2op/tests/test_MultiProcess.py](grid2op/tests/test_MultiProcess.py)
- [grid2op/tests/test_generate_classes.py](grid2op/tests/test_generate_classes.py)
- [grid2op/tests/test_runner_kwargs_backend.py](grid2op/tests/test_runner_kwargs_backend.py)

</details>



This document covers Grid2Op's advanced multi-environment training capabilities, including the `MultiMixEnvironment` system for managing multiple scenario variations and parallel processing support for scaling training workloads. 

For basic single-environment simulation execution, see [Runner System](#4.1). For episode data management and storage, see [Episode Management](#4.2).

## Overview

Multi-environment training in Grid2Op enables training and evaluation across diverse scenarios simultaneously. This is accomplished through several key systems:

- **MultiMixEnvironment**: Manages multiple sub-environments sharing the same grid topology but different chronics/scenarios
- **Parallel Processing**: Executes multiple environment instances concurrently using multiprocessing
- **Environment Wrappers**: Specialized environment types like `MaskedEnvironment` and `TimedOutEnvironment`
- **Runner Integration**: Batch execution across multiple environments with result aggregation

## MultiMixEnvironment Architecture

### Core Components

The `MultiMixEnvironment` serves as the primary interface for multi-scenario training, implementing a superset of the standard `Environment` interface while managing multiple sub-environments internally.

```mermaid
graph TB
    subgraph "MultiMixEnvironment Structure"
        MME["MultiMixEnvironment<br/>Central Coordinator"]
        
        subgraph "Sub-Environments (Mixes)"
            ENV1["Environment<br/>Mix: case14_001"]
            ENV2["Environment<br/>Mix: case14_002"] 
            ENV3["Environment<br/>Mix: case14_N"]
        end
        
        subgraph "Shared Components"
            GRID["GridObjects<br/>Common Grid Topology"]
            BACKEND["Backend<br/>Power Flow Solver"]
            SPACES["Action/Observation Spaces"]
        end
        
        subgraph "Mix-Specific Components"
            CHRON1["ChronicsHandler<br/>Scenario 1 Data"]
            CHRON2["ChronicsHandler<br/>Scenario 2 Data"]
            CHRON3["ChronicsHandler<br/>Scenario N Data"]
        end
    end
    
    MME --> ENV1
    MME --> ENV2  
    MME --> ENV3
    
    ENV1 --> GRID
    ENV2 --> GRID
    ENV3 --> GRID
    
    ENV1 --> CHRON1
    ENV2 --> CHRON2
    ENV3 --> CHRON3
    
    GRID --> BACKEND
    GRID --> SPACES
```

Sources: [grid2op/Environment/multiMixEnv.py:76-500](), [grid2op/tests/test_MultiMix.py:27-373]()

### Environment Creation and Management

The `MultiMixEnvironment` initializes by scanning a directory structure containing multiple sub-environment folders, each representing a different scenario or "mix":

```mermaid
graph LR
    subgraph "MultiMix Directory Structure"
        ROOT["multimix_dataset/"]
        
        subgraph "Mix Directories"
            MIX1["case14_001/<br/>chronics, config"]
            MIX2["case14_002/<br/>chronics, config"]
            MIX3["case14_N/<br/>chronics, config"]
        end
        
        subgraph "Shared Files"
            MULTIMIX[".multimix<br/>marker file"]
            GRID["grid.json<br/>shared topology"]
        end
    end
    
    ROOT --> MIX1
    ROOT --> MIX2
    ROOT --> MIX3
    ROOT --> MULTIMIX
    ROOT --> GRID
    
    subgraph "Environment Creation Flow"
        SCAN["_aux_create_a_mix()"]
        BACKEND_SHARE["Backend Sharing Logic"]
        CLASS_GEN["Class Generation"]
    end
    
    MIX1 --> SCAN
    MIX2 --> SCAN
    MIX3 --> SCAN
    SCAN --> BACKEND_SHARE
    BACKEND_SHARE --> CLASS_GEN
```

Sources: [grid2op/Environment/multiMixEnv.py:254-315](), [grid2op/MakeEnv/Make.py:241-244]()

### Backend Sharing and Resource Management

The `MultiMixEnvironment` implements sophisticated backend sharing to optimize memory usage while maintaining isolation between mixes:

| Component | Sharing Strategy | Implementation |
|-----------|------------------|----------------|
| **Backend Class** | Shared definition, separate instances | `_aux_make_backend_from_cls()` |
| **Grid Topology** | Fully shared via `GridObjects` | `init_grid()` inheritance |
| **Chronics Data** | Mix-specific instances | Individual `ChronicsHandler` per mix |
| **Action/Observation Spaces** | Shared structure, separate state | Type sharing with instance isolation |

Sources: [grid2op/Environment/multiMixEnv.py:368-451](), [grid2op/Environment/multiMixEnv.py:245-252]()

## Parallel Processing Support

### Runner Multiprocessing Architecture

The `Runner` class provides built-in support for parallel execution across multiple environments using Python's multiprocessing capabilities:

```mermaid
graph TB
    subgraph "Parallel Execution Flow"
        RUNNER["Runner<br/>Main Process"]
        
        subgraph "Process Pool Management"
            POOL["multiprocessing.Pool<br/>or mp_context.Pool"]
            PROC1["Process 1<br/>Episodes [0,2,4...]"]
            PROC2["Process 2<br/>Episodes [1,3,5...]"] 
            PROCN["Process N<br/>Episodes [...]"]
        end
        
        subgraph "Per-Process Resources"
            ENV1["Environment Copy<br/>Process 1"]
            ENV2["Environment Copy<br/>Process 2"]
            ENVN["Environment Copy<br/>Process N"]
            
            AGENT1["Agent Instance<br/>Process 1"]
            AGENT2["Agent Instance<br/>Process 2"]
            AGENTN["Agent Instance<br/>Process N"]
        end
        
        subgraph "Result Aggregation"
            RESULTS["Episode Results<br/>Collection"]
            EPISODES["EpisodeData<br/>Storage"]
        end
    end
    
    RUNNER --> POOL
    POOL --> PROC1
    POOL --> PROC2
    POOL --> PROCN
    
    PROC1 --> ENV1
    PROC2 --> ENV2
    PROCN --> ENVN
    
    PROC1 --> AGENT1
    PROC2 --> AGENT2
    PROCN --> AGENTN
    
    PROC1 --> RESULTS
    PROC2 --> RESULTS
    PROCN --> RESULTS
    
    RESULTS --> EPISODES
```

Sources: [grid2op/Runner/runner.py:39-43](), [grid2op/Runner/aux_fun.py:40-103]()

### Multiprocessing Context Configuration

The `Runner` supports configurable multiprocessing contexts for platform-specific optimization:

```mermaid
graph LR
    subgraph "Multiprocessing Context Options"
        DEFAULT["Default Pool<br/>Platform Default"]
        SPAWN["Spawn Context<br/>ctx.Pool(nb_process)"]
        FORK["Fork Context<br/>Linux/Unix Only"]
        FORKSERVER["ForkServer Context<br/>Hybrid Approach"]
    end
    
    subgraph "Platform Considerations"
        WINDOWS["Windows<br/>spawn only"]
        LINUX["Linux<br/>fork, spawn, forkserver"]
        MACOS["macOS<br/>spawn, fork limited"]
    end
    
    subgraph "Configuration Methods"
        MP_CONTEXT["mp_context parameter<br/>in Runner.__init__()"]
        GET_CONTEXT["mp.get_context('spawn')"]
    end
    
    DEFAULT --> MP_CONTEXT
    SPAWN --> MP_CONTEXT
    FORK --> MP_CONTEXT
    FORKSERVER --> MP_CONTEXT
    
    MP_CONTEXT --> GET_CONTEXT
```

Sources: [grid2op/Runner/runner.py:174-208](), [grid2op/Runner/runner.py:576]()

## Environment Wrappers

### MaskedEnvironment

The `MaskedEnvironment` wrapper selectively disables automatic line disconnection for specified power lines, allowing controlled training scenarios:

```mermaid
graph TB
    subgraph "MaskedEnvironment Logic"
        BASE["Base Environment"]
        MASK["Line Interest Mask<br/>Boolean Array"]
        
        subgraph "Overflow Handling"
            PROTECTED["Protected Lines<br/>mask[i] = True"]
            UNPROTECTED["Unprotected Lines<br/>mask[i] = False"]
        end
        
        subgraph "Modified Parameters"
            INF_THERMAL["INF_VAL_THM_LIM<br/>~1e-7 * float_max"]
            INF_TS["INF_VAL_TS_OVERFLOW_ALLOW<br/>int_max - 1"]
        end
    end
    
    BASE --> MASK
    MASK --> PROTECTED
    MASK --> UNPROTECTED
    
    PROTECTED --> INF_THERMAL
    PROTECTED --> INF_TS
    
    UNPROTECTED -.-> BASE
```

Sources: [grid2op/Environment/maskedEnvironment.py:21-211](), [grid2op/Environment/maskedEnvironment.py:58-61]()

### TimedOutEnvironment

The `TimedOutEnvironment` enforces real-time constraints by automatically inserting "do nothing" actions when agent response time exceeds configured thresholds:

| Time Range | Behavior | Implementation |
|------------|----------|----------------|
| `< time_out_ms` | Normal action execution | Standard `step()` |
| `time_out_ms` to `2×time_out_ms` | 1 do-nothing + agent action | `floor()` calculation |
| `2×time_out_ms` to `3×time_out_ms` | 2 do-nothing + agent action | Multiple `step()` calls |
| `> n×time_out_ms` | n do-nothing + agent action | Loop execution |

Sources: [grid2op/Environment/timedOutEnv.py:99-174](), [grid2op/Environment/timedOutEnv.py:146-174]()

## Integration with Runner

### MultiMix Execution Patterns

The `Runner` integrates seamlessly with `MultiMixEnvironment` through specialized execution patterns:

```mermaid
graph TB
    subgraph "MultiMix Runner Integration"
        DETECT["_aux_is_multimix()<br/>Detection Logic"]
        FACTORY["_aux_make_multimix()<br/>Factory Function"]
        
        subgraph "Execution Modes"
            SEQUENTIAL["Sequential Mode<br/>One mix at a time"]
            PARALLEL["Parallel Mode<br/>Multiple mixes concurrent"]
            MIXED["Mixed Mode<br/>Per-mix parallelization"]
        end
        
        subgraph "Mix Iteration Strategies"
            ORDERED["Ordered Iteration<br/>Deterministic sequence"]
            RANDOM["Random Selection<br/>mix.reset(random=True)"]
            CUSTOM["Custom Selection<br/>Manual mix access"]
        end
    end
    
    DETECT --> FACTORY
    FACTORY --> SEQUENTIAL
    FACTORY --> PARALLEL
    FACTORY --> MIXED
    
    SEQUENTIAL --> ORDERED
    PARALLEL --> RANDOM
    MIXED --> CUSTOM
```

Sources: [grid2op/MakeEnv/Make.py:436-450](), [grid2op/Environment/multiMixEnv.py:188-209]()

### Episode Distribution and Result Aggregation

The `Runner` distributes episodes across available mixes and processes, then aggregates results for analysis:

```mermaid
graph LR
    subgraph "Episode Distribution Strategy"
        EPISODES["Total Episodes<br/>nb_episode=100"]
        
        subgraph "Distribution Logic"
            ROUND_ROBIN["Round Robin<br/>episode_id % num_mixes"]
            SEQUENTIAL_MIX["Sequential by Mix<br/>Complete mix before next"]
            RANDOM_MIX["Random Mix Selection<br/>Balanced sampling"]
        end
        
        subgraph "Result Collection"
            EPISODE_DATA["EpisodeData Objects"]
            COMPACT_DATA["CompactEpisodeData"]
            AGGREGATED["Aggregated Statistics"]
        end
    end
    
    EPISODES --> ROUND_ROBIN
    EPISODES --> SEQUENTIAL_MIX
    EPISODES --> RANDOM_MIX
    
    ROUND_ROBIN --> EPISODE_DATA
    SEQUENTIAL_MIX --> COMPACT_DATA
    RANDOM_MIX --> AGGREGATED
```

Sources: [grid2op/Runner/aux_fun.py:40-103](), [grid2op/Episode/CompactEpisodeData.py:16-79]()

## Advanced Use Cases

### Multi-Process Multi-Mix Training

For large-scale training scenarios, Grid2Op supports nested parallelization combining `MultiMixEnvironment` with multiprocessing:

```mermaid
graph TB
    subgraph "Nested Parallel Architecture"
        MAIN["Main Training Process"]
        
        subgraph "Process Pool"
            PROC1["Process 1<br/>MultiMixEnvironment"]
            PROC2["Process 2<br/>MultiMixEnvironment"]
            PROCN["Process N<br/>MultiMixEnvironment"]
        end
        
        subgraph "Per-Process Mix Distribution"
            MIX1_1["Mix 1<br/>Process 1"]
            MIX1_2["Mix 2<br/>Process 1"]
            
            MIX2_1["Mix 1<br/>Process 2"]
            MIX2_2["Mix 2<br/>Process 2"]
            
            MIXN_1["Mix 1<br/>Process N"]
            MIXN_2["Mix 2<br/>Process N"]
        end
        
        subgraph "Resource Optimization"
            BACKEND_POOL["Backend Instance Pool"]
            MEMORY_SHARE["Shared Memory Regions"]
            RESULT_QUEUE["Result Collection Queue"]
        end
    end
    
    MAIN --> PROC1
    MAIN --> PROC2
    MAIN --> PROCN
    
    PROC1 --> MIX1_1
    PROC1 --> MIX1_2
    PROC2 --> MIX2_1
    PROC2 --> MIX2_2
    PROCN --> MIXN_1
    PROCN --> MIXN_2
    
    MIX1_1 --> BACKEND_POOL
    MIX2_1 --> MEMORY_SHARE
    MIXN_1 --> RESULT_QUEUE
```

Sources: [grid2op/Runner/runner.py:176-208](), [grid2op/Environment/multiMixEnv.py:434-451]()

### Custom Environment Wrapper Patterns

Grid2Op's wrapper architecture supports composable environment modifications for specialized training scenarios:

| Wrapper Type | Primary Use Case | Key Methods |
|--------------|------------------|-------------|
| **MaskedEnvironment** | Selective line protection | `_reset_vectors_and_timings()` |
| **TimedOutEnvironment** | Real-time training simulation | `step()`, `steps()` |
| **Custom Wrappers** | Domain-specific constraints | `init_obj_from_kwargs()` |

Sources: [grid2op/Environment/maskedEnvironment.py:128-211](), [grid2op/Environment/timedOutEnv.py:197-281]()

---

# Page: RL Framework Integration

# RL Framework Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [grid2op/Observation/completeObservation.py](grid2op/Observation/completeObservation.py)
- [grid2op/Reward/alertReward.py](grid2op/Reward/alertReward.py)
- [grid2op/Reward/redispReward.py](grid2op/Reward/redispReward.py)
- [grid2op/gym_compat/base_gym_attr_converter.py](grid2op/gym_compat/base_gym_attr_converter.py)
- [grid2op/gym_compat/box_gym_actspace.py](grid2op/gym_compat/box_gym_actspace.py)
- [grid2op/gym_compat/box_gym_obsspace.py](grid2op/gym_compat/box_gym_obsspace.py)
- [grid2op/gym_compat/continuous_to_discrete.py](grid2op/gym_compat/continuous_to_discrete.py)
- [grid2op/gym_compat/discrete_gym_actspace.py](grid2op/gym_compat/discrete_gym_actspace.py)
- [grid2op/gym_compat/gym_act_space.py](grid2op/gym_compat/gym_act_space.py)
- [grid2op/gym_compat/gym_obs_space.py](grid2op/gym_compat/gym_obs_space.py)
- [grid2op/gym_compat/gym_space_converter.py](grid2op/gym_compat/gym_space_converter.py)
- [grid2op/gym_compat/gymenv.py](grid2op/gym_compat/gymenv.py)
- [grid2op/gym_compat/multi_to_tuple_converter.py](grid2op/gym_compat/multi_to_tuple_converter.py)
- [grid2op/gym_compat/multidiscrete_gym_actspace.py](grid2op/gym_compat/multidiscrete_gym_actspace.py)
- [grid2op/gym_compat/scaler_attr_converter.py](grid2op/gym_compat/scaler_attr_converter.py)
- [grid2op/gym_compat/utils.py](grid2op/gym_compat/utils.py)
- [grid2op/l2rpn_utils/idf_2023.py](grid2op/l2rpn_utils/idf_2023.py)
- [grid2op/tests/_aux_test_gym_compat.py](grid2op/tests/_aux_test_gym_compat.py)
- [grid2op/tests/test_alert_gym_compat.py](grid2op/tests/test_alert_gym_compat.py)
- [grid2op/tests/test_alert_trust_score.py](grid2op/tests/test_alert_trust_score.py)
- [grid2op/tests/test_attached_envs.py](grid2op/tests/test_attached_envs.py)
- [grid2op/tests/test_issue_418.py](grid2op/tests/test_issue_418.py)

</details>



This page documents Grid2Op's reinforcement learning framework integration system, which provides compatibility with standard RL frameworks like OpenAI Gym and Gymnasium. The system transforms Grid2Op's native environment interface into standard RL interfaces that can be used with popular RL libraries.

For information about the core Grid2Op environment system, see [Core Environment System](#3). For details about action and observation systems, see [Actions and Observations](#3.2).

## Purpose and Architecture

The RL framework integration system serves as a compatibility layer that wraps Grid2Op environments to conform to standard RL framework APIs. It handles the translation between Grid2Op's power system specific data structures and the standardized spaces expected by RL frameworks.

### System Architecture

```mermaid
graph TB
    subgraph "RL Frameworks"
        RLLIB["Ray RLLib"]
        SB3["Stable Baselines3"]
        CUSTOM["Custom RL Agents"]
    end
    
    subgraph "Grid2Op RL Integration"
        GYMENV["GymEnv<br/>Main Wrapper"]
        
        subgraph "Action Space Converters"
            GYMACT["GymActionSpace<br/>(Dict)"]
            BOXACT["BoxGymActSpace<br/>(Box)"]
            MULTIACT["MultiDiscreteActSpace<br/>(MultiDiscrete)"]
            DISCACT["DiscreteActSpace<br/>(Discrete)"]
        end
        
        subgraph "Observation Space Converters"
            GYMOBS["GymObservationSpace<br/>(Dict)"]
            BOXOBS["BoxGymObsSpace<br/>(Box)"]
        end
        
        subgraph "Data Converters"
            C2D["ContinuousToDiscreteConverter"]
            SCALER["ScalerAttrConverter"]
            MULTI2TUPLE["MultiToTupleConverter"]
        end
    end
    
    subgraph "Grid2Op Core"
        ENV["Environment"]
        ACTSPACE["ActionSpace"]
        OBSSPACE["ObservationSpace"]
        ACTION["BaseAction"]
        OBS["BaseObservation"]
    end
    
    RLLIB --> GYMENV
    SB3 --> GYMENV
    CUSTOM --> GYMENV
    
    GYMENV --> GYMACT
    GYMENV --> GYMOBS
    GYMENV --> BOXACT
    GYMENV --> BOXOBS
    GYMENV --> MULTIACT
    GYMENV --> DISCACT
    
    GYMACT --> ENV
    GYMOBS --> ENV
    BOXACT --> ACTSPACE
    BOXOBS --> OBSSPACE
    
    C2D --> BOXACT
    C2D --> MULTIACT
    SCALER --> BOXOBS
    MULTI2TUPLE --> MULTIACT
    
    ENV --> ACTION
    ENV --> OBS
```

Sources: [grid2op/gym_compat/gymenv.py:1-369](), [grid2op/gym_compat/gym_act_space.py:1-410](), [grid2op/gym_compat/gym_obs_space.py:1-503]()

## Core Components

The system consists of four main component categories:

| Component Type | Classes | Purpose |
|---|---|---|
| Environment Wrapper | `GymEnv`, `GymnasiumEnv` | Main API compatibility layer |
| Action Space Converters | `GymActionSpace`, `BoxGymActSpace`, `MultiDiscreteActSpace`, `DiscreteActSpace` | Convert Grid2Op actions to Gym spaces |
| Observation Space Converters | `GymObservationSpace`, `BoxGymObsSpace` | Convert Grid2Op observations to Gym spaces |
| Data Transformers | `ContinuousToDiscreteConverter`, `ScalerAttrConverter`, `MultiToTupleConverter` | Transform data representations |

### Framework Compatibility

The system maintains compatibility with both legacy Gym and modern Gymnasium packages through dynamic inheritance:

```mermaid
graph TB
    subgraph "Dynamic Inheritance Strategy"
        CHECK["check_gym_version()"]
        
        subgraph "Gym Available"
            LEGACYENV["GymEnv_Legacy<br/>gym < 0.26"]
            MODERNENV["GymEnv_Modern<br/>gym >= 0.26"]
        end
        
        subgraph "Gymnasium Available"
            GYMNASIUMENV["GymnasiumEnv<br/>gymnasium"]
        end
        
        FINALENV["GymEnv<br/>(Final Class)"]
    end
    
    CHECK --> LEGACYENV
    CHECK --> MODERNENV
    CHECK --> GYMNASIUMENV
    
    LEGACYENV --> FINALENV
    MODERNENV --> FINALENV
    GYMNASIUMENV --> FINALENV
```

Sources: [grid2op/gym_compat/gymenv.py:257-368](), [grid2op/gym_compat/utils.py:99-111]()

## Action Space Converters

Grid2Op provides multiple action space representations to accommodate different RL algorithm requirements.

### Action Space Types

```mermaid
graph TB
    subgraph "Grid2Op ActionSpace"
        G2OPACT["BaseAction<br/>set_bus, set_line_status<br/>redispatch, curtail, etc."]
    end
    
    subgraph "Gym Action Space Representations"
        DICTACT["GymActionSpace<br/>Dict Space<br/>Human-readable keys"]
        BOXACT["BoxGymActSpace<br/>Box Space<br/>Continuous vector"]
        MULTIACT["MultiDiscreteActSpace<br/>MultiDiscrete Space<br/>Multiple discrete choices"]
        DISCACT["DiscreteActSpace<br/>Discrete Space<br/>Single action ID"]
    end
    
    G2OPACT --> DICTACT
    G2OPACT --> BOXACT
    G2OPACT --> MULTIACT
    G2OPACT --> DISCACT
    
    DICTACT --> |"from_gym()"| G2OPACT
    BOXACT --> |"from_gym()"| G2OPACT
    MULTIACT --> |"from_gym()"| G2OPACT
    DISCACT --> |"from_gym()"| G2OPACT
```

### Dict Action Space (GymActionSpace)

The `GymActionSpace` provides a dictionary-based representation where each action type is a separate key:

```mermaid
graph LR
    subgraph "Dict Action Space Structure"
        REDISPATCH["redispatch<br/>Box(n_gen)"]
        SETBUS["set_bus<br/>Box(dim_topo)"]
        SETLINE["set_line_status<br/>Box(n_line)"]
        CURTAIL["curtail<br/>Box(n_gen)"]
        STORAGE["set_storage<br/>Box(n_storage)"]
    end
    
    GYMDICT["gym_action<br/>{dict}"] --> REDISPATCH
    GYMDICT --> SETBUS
    GYMDICT --> SETLINE
    GYMDICT --> CURTAIL
    GYMDICT --> STORAGE
```

Sources: [grid2op/gym_compat/gym_act_space.py:95-119](), [grid2op/gym_compat/gym_act_space.py:317-346]()

### Box Action Space (BoxGymActSpace)

The `BoxGymActSpace` flattens all actions into a single continuous vector:

```mermaid
graph TB
    subgraph "Box Action Space Processing"
        GYMVEC["gym_action<br/>np.array[n]"]
        
        subgraph "Vector Segments"
            SEG1["redispatch<br/>[0:n_redisp]"]
            SEG2["curtail<br/>[n_redisp:n_redisp+n_curtail]"]
            SEG3["set_storage<br/>[...]"]
            SEG4["set_bus<br/>[...]"]
        end
        
        GRIDACT["Grid2Op BaseAction"]
    end
    
    GYMVEC --> SEG1
    GYMVEC --> SEG2
    GYMVEC --> SEG3
    GYMVEC --> SEG4
    
    SEG1 --> GRIDACT
    SEG2 --> GRIDACT
    SEG3 --> GRIDACT
    SEG4 --> GRIDACT
```

Sources: [grid2op/gym_compat/box_gym_actspace.py:588-631](), [grid2op/gym_compat/box_gym_actspace.py:545-587]()

## Observation Space Converters

Observation space converters transform Grid2Op's rich observation data into formats suitable for RL algorithms.

### Observation Space Architecture

```mermaid
graph TB
    subgraph "Grid2Op Observation"
        G2OPOBS["BaseObservation<br/>gen_p, load_p, line_status<br/>topo_vect, rho, etc."]
    end
    
    subgraph "Gym Observation Representations"
        DICTOBS["GymObservationSpace<br/>Dict Space<br/>All attributes as dict keys"]
        BOXOBS["BoxGymObsSpace<br/>Box Space<br/>Selected attributes as vector"]
    end
    
    subgraph "Customization Options"
        ATTRSEL["attr_to_keep<br/>Select specific attributes"]
        TRANSFORM["subtract/divide<br/>Data normalization"]
        FUNCTS["functs<br/>Custom transformations"]
    end
    
    G2OPOBS --> DICTOBS
    G2OPOBS --> BOXOBS
    
    ATTRSEL --> BOXOBS
    TRANSFORM --> BOXOBS
    FUNCTS --> BOXOBS
```

### Box Observation Space Processing

The `BoxGymObsSpace` allows fine-grained control over which observation attributes to include:

```mermaid
graph TB
    subgraph "BoxGymObsSpace Data Flow"
        GRID2OPOBS["Grid2Op Observation"]
        
        subgraph "Attribute Processing"
            EXTRACT["Extract attributes<br/>attr_to_keep"]
            SUBTRACT["Apply subtract<br/>normalization"]
            DIVIDE["Apply divide<br/>scaling"]
            FUNCTS["Apply custom<br/>functions"]
        end
        
        GYMVEC["Gym Vector<br/>np.array"]
    end
    
    GRID2OPOBS --> EXTRACT
    EXTRACT --> SUBTRACT
    SUBTRACT --> DIVIDE
    DIVIDE --> FUNCTS
    FUNCTS --> GYMVEC
```

Sources: [grid2op/gym_compat/box_gym_obsspace.py:789-817](), [grid2op/gym_compat/box_gym_obsspace.py:781-788]()

## Environment Wrapper

The `GymEnv` class serves as the main interface between Grid2Op environments and RL frameworks.

### GymEnv Core Methods

```mermaid
graph TB
    subgraph "GymEnv API Methods"
        RESET["reset(seed, options)<br/>Returns: obs, info"]
        STEP["step(action)<br/>Returns: obs, reward, terminated, truncated, info"]
        CLOSE["close()<br/>Cleanup resources"]
        RENDER["render()<br/>Visualization"]
        SEED["seed(seed)<br/>Random seeding"]
    end
    
    subgraph "Internal Processing"
        ACTCONV["action_space.from_gym()<br/>Convert gym → grid2op"]
        G2OPSTEP["init_env.step()<br/>Execute on Grid2Op env"]
        OBSCONV["observation_space.to_gym()<br/>Convert grid2op → gym"]
    end
    
    STEP --> ACTCONV
    ACTCONV --> G2OPSTEP
    G2OPSTEP --> OBSCONV
    OBSCONV --> STEP
```

### Environment Creation Flow

```mermaid
graph TB
    subgraph "GymEnv Initialization"
        GRID2OPENV["Grid2Op Environment"]
        GYMENV["GymEnv(env)"]
        
        subgraph "Space Configuration"
            ACTSPACE["action_space<br/>GymActionSpace"]
            OBSSPACE["observation_space<br/>GymObservationSpace"]
        end
        
        subgraph "Customization"
            CUSTOMACT["gym_env.action_space =<br/>BoxGymActSpace(...)"]
            CUSTOMOBS["gym_env.observation_space =<br/>BoxGymObsSpace(...)"]
        end
    end
    
    GRID2OPENV --> GYMENV
    GYMENV --> ACTSPACE
    GYMENV --> OBSSPACE
    
    ACTSPACE --> CUSTOMACT
    OBSSPACE --> CUSTOMOBS
```

Sources: [grid2op/gym_compat/gymenv.py:107-133](), [grid2op/gym_compat/gymenv.py:138-154]()

## Data Transformation Pipeline

The system includes several data transformation utilities for adapting representations to specific RL algorithm requirements.

### Converter Classes

```mermaid
graph TB
    subgraph "Data Transformation Converters"
        C2D["ContinuousToDiscreteConverter<br/>Bins continuous values<br/>into discrete choices"]
        
        SCALER["ScalerAttrConverter<br/>Normalize data<br/>(subtract mean, divide std)"]
        
        M2T["MultiToTupleConverter<br/>Convert MultiBinary/MultiDiscrete<br/>to Tuple of Discrete"]
        
        BASE["BaseGymAttrConverter<br/>Base converter interface"]
    end
    
    subgraph "Usage Context"
        BOXSPACE["BoxGymActSpace<br/>BoxGymObsSpace"]
        MULTISPACE["MultiDiscreteActSpace"]
        FRAMEWORKS["RL Frameworks<br/>(e.g., Ray RLLib)"]
    end
    
    BASE --> C2D
    BASE --> SCALER
    BASE --> M2T
    
    C2D --> MULTISPACE
    SCALER --> BOXSPACE
    M2T --> FRAMEWORKS
```

Sources: [grid2op/gym_compat/continuous_to_discrete.py:15-73](), [grid2op/gym_compat/scaler_attr_converter.py:16-43](), [grid2op/gym_compat/multi_to_tuple_converter.py:58-86]()

## Usage Patterns

### Basic GymEnv Usage

The most common pattern for integrating Grid2Op with RL frameworks:

```python
# Basic setup
env = grid2op.make("environment_name")
gym_env = GymEnv(env)

# Use with RL framework
obs, info = gym_env.reset()
action = agent.predict(obs)
obs, reward, terminated, truncated, info = gym_env.step(action)
```

### Custom Action Space Configuration

```python
# Box action space for continuous control
gym_env.action_space = BoxGymActSpace(
    env.action_space,
    attr_to_keep=['redispatch', 'curtail', 'set_storage']
)

# Discrete action space for discrete algorithms  
gym_env.action_space = DiscreteActSpace(
    env.action_space,
    attr_to_keep=['set_bus', 'set_line_status']
)
```

Sources: [grid2op/gym_compat/gymenv.py:77-105](), [grid2op/gym_compat/box_gym_actspace.py:72-84](), [grid2op/gym_compat/discrete_gym_actspace.py:138-152]()

---

# Page: Gym Compatibility Layer

# Gym Compatibility Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [getting_started/00_Introduction.ipynb](getting_started/00_Introduction.ipynb)
- [getting_started/00_SmallExample.ipynb](getting_started/00_SmallExample.ipynb)
- [getting_started/01_Grid2opFramework.ipynb](getting_started/01_Grid2opFramework.ipynb)
- [getting_started/02_Observation.ipynb](getting_started/02_Observation.ipynb)
- [getting_started/03_Action.ipynb](getting_started/03_Action.ipynb)
- [getting_started/04_TrainingAnAgent.ipynb](getting_started/04_TrainingAnAgent.ipynb)
- [getting_started/05_StudyYourAgent.ipynb](getting_started/05_StudyYourAgent.ipynb)
- [getting_started/06_Redispatching_Curtailment.ipynb](getting_started/06_Redispatching_Curtailment.ipynb)
- [getting_started/07_MultiEnv.ipynb](getting_started/07_MultiEnv.ipynb)
- [getting_started/08_PlottingCapabilities.ipynb](getting_started/08_PlottingCapabilities.ipynb)
- [getting_started/09_EnvironmentModifications.ipynb](getting_started/09_EnvironmentModifications.ipynb)
- [getting_started/10_StorageUnits.ipynb](getting_started/10_StorageUnits.ipynb)
- [getting_started/11_IntegrationWithExistingRLFrameworks.ipynb](getting_started/11_IntegrationWithExistingRLFrameworks.ipynb)
- [grid2op/gym_compat/base_gym_attr_converter.py](grid2op/gym_compat/base_gym_attr_converter.py)
- [grid2op/gym_compat/box_gym_actspace.py](grid2op/gym_compat/box_gym_actspace.py)
- [grid2op/gym_compat/box_gym_obsspace.py](grid2op/gym_compat/box_gym_obsspace.py)
- [grid2op/gym_compat/continuous_to_discrete.py](grid2op/gym_compat/continuous_to_discrete.py)
- [grid2op/gym_compat/discrete_gym_actspace.py](grid2op/gym_compat/discrete_gym_actspace.py)
- [grid2op/gym_compat/gym_act_space.py](grid2op/gym_compat/gym_act_space.py)
- [grid2op/gym_compat/gym_obs_space.py](grid2op/gym_compat/gym_obs_space.py)
- [grid2op/gym_compat/gym_space_converter.py](grid2op/gym_compat/gym_space_converter.py)
- [grid2op/gym_compat/gymenv.py](grid2op/gym_compat/gymenv.py)
- [grid2op/gym_compat/multi_to_tuple_converter.py](grid2op/gym_compat/multi_to_tuple_converter.py)
- [grid2op/gym_compat/multidiscrete_gym_actspace.py](grid2op/gym_compat/multidiscrete_gym_actspace.py)
- [grid2op/gym_compat/scaler_attr_converter.py](grid2op/gym_compat/scaler_attr_converter.py)
- [grid2op/gym_compat/utils.py](grid2op/gym_compat/utils.py)
- [grid2op/tests/test_notebooks_getting_started.py](grid2op/tests/test_notebooks_getting_started.py)

</details>



## Purpose and Scope

The Gym Compatibility Layer provides seamless integration between Grid2Op power system environments and standardized reinforcement learning frameworks, specifically OpenAI Gym and Gymnasium. This system transforms Grid2Op's specialized power grid actions and observations into standardized RL interface formats, enabling the use of existing RL algorithms and frameworks with power system simulation.

For information about the underlying Grid2Op environment system, see [3.0](#3). For details about training agents using this compatibility layer, see [5.2](#5.2).

## Architecture Overview

The compatibility layer consists of three main components: the core environment wrapper, action space converters, and observation space converters. These components work together to bridge the gap between Grid2Op's domain-specific interface and the standardized gym interface.

### System Architecture

```mermaid
graph TB
    subgraph "Grid2Op Core"
        G2OP_ENV["Grid2Op Environment"]
        G2OP_ACT["Grid2Op Actions"]
        G2OP_OBS["Grid2Op Observations"]
    end
    
    subgraph "Gym Compatibility Layer"
        GYM_ENV["GymEnv<br/>Main Wrapper"]
        
        subgraph "Action Converters"
            GYM_ACT_SPACE["GymActionSpace<br/>Dict Space"]
            BOX_ACT["BoxGymActSpace<br/>Continuous Actions"]
            MULTI_DISC["MultiDiscreteActSpace<br/>Multiple Discrete"]
            DISC_ACT["DiscreteActSpace<br/>Single Discrete"]
        end
        
        subgraph "Observation Converters"
            GYM_OBS_SPACE["GymObservationSpace<br/>Dict Space"]
            BOX_OBS["BoxGymObsSpace<br/>Continuous Observations"]
        end
        
        subgraph "Utility Converters"
            CONT_TO_DISC["ContinuousToDiscreteConverter"]
            SCALER["ScalerAttrConverter"]
            MULTI_TO_TUPLE["MultiToTupleConverter"]
        end
    end
    
    subgraph "RL Framework Interface"
        GYM_INTERFACE["Gym/Gymnasium<br/>Standardized Interface"]
        RL_AGENTS["RL Algorithms<br/>& Frameworks"]
    end
    
    G2OP_ENV --> GYM_ENV
    G2OP_ACT --> GYM_ACT_SPACE
    G2OP_ACT --> BOX_ACT
    G2OP_ACT --> MULTI_DISC
    G2OP_ACT --> DISC_ACT
    G2OP_OBS --> GYM_OBS_SPACE
    G2OP_OBS --> BOX_OBS
    
    GYM_ENV --> GYM_INTERFACE
    GYM_ACT_SPACE --> GYM_ENV
    BOX_ACT --> GYM_ENV
    MULTI_DISC --> GYM_ENV
    DISC_ACT --> GYM_ENV
    GYM_OBS_SPACE --> GYM_ENV
    BOX_OBS --> GYM_ENV
    
    CONT_TO_DISC --> BOX_ACT
    CONT_TO_DISC --> MULTI_DISC
    SCALER --> BOX_OBS
    MULTI_TO_TUPLE --> MULTI_DISC
    
    GYM_INTERFACE --> RL_AGENTS
```

Sources: [grid2op/gym_compat/gymenv.py:35-369](), [grid2op/gym_compat/gym_act_space.py:23-384](), [grid2op/gym_compat/gym_obs_space.py:25-503]()

### Framework Compatibility Matrix

| Component | Gym Legacy | Gym Modern | Gymnasium |
|-----------|------------|------------|-----------|
| `GymEnv` | `GymEnv_Legacy` | `GymEnv_Modern` | `GymnasiumEnv` |
| Action Spaces | `LegacyGymActionSpace` | `LegacyGymActionSpace` | `GymnasiumActionSpace` |
| Observation Spaces | `LegacyGymObservationSpace` | `LegacyGymObservationSpace` | `GymnasiumObservationSpace` |

The system automatically detects available frameworks and provides appropriate implementations.

Sources: [grid2op/gym_compat/utils.py:17-134](), [grid2op/gym_compat/gymenv.py:257-368]()

## Core Environment Wrapper

The `GymEnv` class serves as the primary interface, wrapping a Grid2Op environment to provide a standard gymnasium-compatible interface.

### GymEnv Implementation Hierarchy

```mermaid
graph TB
    AUX_GYM_ENV["__AuxGymEnv<br/>Core Implementation"]
    
    subgraph "Gym Legacy Support"
        LEG_GYM_ENV["LegacyGymEnv<br/>gym.Env"]
        GYM_ENV_LEGACY["GymEnv_Legacy<br/>gym < 0.26"]
        GYM_ENV_MODERN["GymEnv_Modern<br/>gym >= 0.26"]
    end
    
    subgraph "Gymnasium Support"
        GYMNASIUM_ENV["GymnasiumEnv<br/>gymnasium.Env"]
    end
    
    AUX_GYM_ENV --> LEG_GYM_ENV
    AUX_GYM_ENV --> GYMNASIUM_ENV
    LEG_GYM_ENV --> GYM_ENV_LEGACY
    LEG_GYM_ENV --> GYM_ENV_MODERN
    
    GYM_ENV_LEGACY -.-> |"reset() -> ObsType"| RESET_OLD
    GYM_ENV_MODERN -.-> |"reset() -> Tuple[ObsType, Info]"| RESET_NEW
    GYMNASIUM_ENV -.-> |"reset() -> Tuple[ObsType, Info]"| RESET_NEW
    
    GYM_ENV_LEGACY -.-> |"step() -> (obs, reward, done, info)"| STEP_OLD
    GYM_ENV_MODERN -.-> |"step() -> (obs, reward, done, truncated, info)"| STEP_NEW
    GYMNASIUM_ENV -.-> |"step() -> (obs, reward, done, truncated, info)"| STEP_NEW
```

### Key Methods and Workflow

The `GymEnv` wrapper implements the standard gym interface methods while managing the conversion between Grid2Op and gym formats:

| Method | Legacy Gym | Modern Gym/Gymnasium | Grid2Op Interaction |
|--------|------------|---------------------|-------------------|
| `reset()` | Returns `ObsType` | Returns `Tuple[ObsType, Info]` | Calls `env.reset()` |
| `step()` | Returns `(obs, reward, done, info)` | Returns `(obs, reward, done, truncated, info)` | Calls `env.step(action)` |
| `render()` | Returns render output | Returns render output | Calls `env.render()` |

The conversion process involves:
1. **Action Conversion**: `action_space.from_gym(gym_action)` → `grid2op_action`
2. **Environment Step**: `grid2op_obs, reward, done, info = env.step(grid2op_action)`
3. **Observation Conversion**: `gym_obs = observation_space.to_gym(grid2op_obs)`

Sources: [grid2op/gym_compat/gymenv.py:138-210](), [grid2op/gym_compat/gymenv.py:269-368]()

## Action Space Converters

The system provides multiple action space representations to accommodate different RL algorithm requirements.

### Action Space Types Overview

```mermaid
graph TB
    subgraph "Grid2Op Actions"
        G2OP_ACTION["BaseAction<br/>Grid2Op Native"]
    end
    
    subgraph "Action Space Converters"
        GYM_ACT_SPACE["GymActionSpace<br/>Dict-based Default"]
        BOX_ACT_SPACE["BoxGymActSpace<br/>Continuous Vector"]
        MULTI_DISC_SPACE["MultiDiscreteActSpace<br/>Multiple Discrete"]
        DISC_ACT_SPACE["DiscreteActSpace<br/>Single Discrete ID"]
    end
    
    subgraph "Gym/Gymnasium Spaces"
        DICT_SPACE["Dict Space<br/>OrderedDict"]
        BOX_SPACE["Box Space<br/>numpy.ndarray"]
        MULTIDISC_SPACE["MultiDiscrete Space<br/>numpy.ndarray"]
        DISCRETE_SPACE["Discrete Space<br/>int"]
    end
    
    G2OP_ACTION --> GYM_ACT_SPACE
    G2OP_ACTION --> BOX_ACT_SPACE
    G2OP_ACTION --> MULTI_DISC_SPACE
    G2OP_ACTION --> DISC_ACT_SPACE
    
    GYM_ACT_SPACE --> DICT_SPACE
    BOX_ACT_SPACE --> BOX_SPACE
    MULTI_DISC_SPACE --> MULTIDISC_SPACE
    DISC_ACT_SPACE --> DISCRETE_SPACE
```

### BoxGymActSpace - Continuous Actions

The `BoxGymActSpace` converts Grid2Op actions into continuous vector representations suitable for algorithms requiring continuous action spaces.

**Supported Action Types**:
- `redispatch`: Generator power adjustments
- `curtail`/`curtail_mw`: Renewable energy curtailment
- `set_storage`: Storage unit power settings
- `set_bus`/`change_bus`: Topology modifications (discretized)
- `set_line_status`/`change_line_status`: Line status changes (discretized)

**Key Features**:
- Scaling and normalization support via `multiply` and `add` parameters
- Custom transformation functions via `functs` parameter
- Automatic dtype promotion and bounds calculation

Sources: [grid2op/gym_compat/box_gym_actspace.py:44-201](), [grid2op/gym_compat/box_gym_actspace.py:588-631]()

### MultiDiscreteActSpace - Multiple Discrete Actions

The `MultiDiscreteActSpace` represents actions as arrays of discrete choices, allowing simultaneous actions across multiple grid components.

**Action Encoding Examples**:
- `set_line_status`: 3 choices per line (disconnect=-1, no-op=0, connect=1)
- `set_bus`: `n_busbar_per_sub + 2` choices per element (disconnect=-1, no-op=0, bus1=1, bus2=2, ...)
- `redispatch`: User-defined bins for continuous dispatch values

**Special Representations**:
- `sub_set_bus`/`sub_change_bus`: Per-substation topology actions
- `one_sub_set`/`one_sub_change`: Single substation modification per step
- `one_line_set`/`one_line_change`: Single line modification per step

Sources: [grid2op/gym_compat/multidiscrete_gym_actspace.py:25-173](), [grid2op/gym_compat/multidiscrete_gym_actspace.py:238-342]()

### DiscreteActSpace - Single Discrete Actions

The `DiscreteActSpace` maps each possible action to a unique integer ID, similar to the `IdToAct` converter but in gym format.

**Usage Pattern**:
1. **Initialization**: Build action list from `attr_to_keep` specifications
2. **Action Selection**: Agent outputs single integer representing action ID
3. **Conversion**: `from_gym(action_id)` returns corresponding Grid2Op action

**Advantages**:
- Simple interface for discrete RL algorithms
- Reduced action space compared to MultiDiscrete
- Built-in "do nothing" action (typically ID 0)

Sources: [grid2op/gym_compat/discrete_gym_actspace.py:23-146](), [grid2op/gym_compat/discrete_gym_actspace.py:242-339]()

## Observation Space Converters

Observation converters transform Grid2Op's rich observation data into formats suitable for RL algorithms.

### Observation Space Architecture

```mermaid
graph TB
    subgraph "Grid2Op Observations"
        G2OP_OBS["BaseObservation<br/>Rich Grid State"]
        OBS_ATTRS["Observation Attributes<br/>gen_p, load_p, topo_vect, etc."]
    end
    
    subgraph "Observation Converters"
        GYM_OBS_SPACE["GymObservationSpace<br/>Dict-based"]
        BOX_OBS_SPACE["BoxGymObsSpace<br/>Continuous Vector"]
    end
    
    subgraph "Data Processing"
        ATTR_FILTER["Attribute Filtering<br/>attr_to_keep"]
        SCALING["Scaling & Normalization<br/>subtract, divide"]
        CUSTOM_FUNCS["Custom Functions<br/>functs parameter"]
    end
    
    subgraph "Gym Spaces"
        DICT_OBS["Dict Space<br/>per-attribute"]
        BOX_OBS["Box Space<br/>concatenated vector"]
    end
    
    G2OP_OBS --> OBS_ATTRS
    OBS_ATTRS --> GYM_OBS_SPACE
    OBS_ATTRS --> BOX_OBS_SPACE
    
    BOX_OBS_SPACE --> ATTR_FILTER
    BOX_OBS_SPACE --> SCALING
    BOX_OBS_SPACE --> CUSTOM_FUNCS
    
    ATTR_FILTER --> BOX_OBS
    SCALING --> BOX_OBS
    CUSTOM_FUNCS --> BOX_OBS
    
    GYM_OBS_SPACE --> DICT_OBS
```

### BoxGymObsSpace - Vectorized Observations

The `BoxGymObsSpace` concatenates selected observation attributes into a single continuous vector, suitable for neural networks and algorithms expecting fixed-size inputs.

**Available Attributes** (from `ALL_ATTR_OBS`):
- **Temporal**: `year`, `month`, `day`, `hour_of_day`, `minute_of_hour`, `day_of_week`
- **Generation**: `gen_p`, `gen_q`, `gen_v`, `gen_margin_up`, `gen_margin_down`
- **Load**: `load_p`, `load_q`, `load_v`
- **Lines**: `p_or`, `q_or`, `v_or`, `a_or`, `p_ex`, `q_ex`, `v_ex`, `a_ex`, `rho`
- **Topology**: `topo_vect`, `line_status`
- **Operations**: `time_before_cooldown_line`, `time_before_cooldown_sub`

**Processing Features**:
- **Scaling**: `subtract` and `divide` parameters for normalization
- **Custom Functions**: `functs` parameter for complex transformations
- **Bounds Calculation**: Automatic low/high bounds based on grid parameters

Sources: [grid2op/gym_compat/box_gym_obsspace.py:88-197](), [grid2op/gym_compat/box_gym_obsspace.py:664-779]()

### GymObservationSpace - Dict-based Observations

The `GymObservationSpace` preserves the structure of Grid2Op observations by mapping each attribute to its own gym space within a `Dict` space.

**Space Type Mapping**:
- **Discrete attributes**: `year`, `month`, `day` → `Discrete` spaces
- **Boolean attributes**: `line_status`, alarms → `MultiBinary` spaces  
- **Continuous attributes**: `gen_p`, `load_p`, flows → `Box` spaces with appropriate bounds

**Bounds Calculation Examples**:
- `gen_p`: `[gen_pmin - tolerance, gen_pmax + tolerance]` (accounts for redispatch precision)
- `rho`: `[0, +inf]` (line loading ratio)
- `topo_vect`: `[-1, n_busbar_per_sub]` (bus assignments)

Sources: [grid2op/gym_compat/gym_obs_space.py:235-408](), [grid2op/gym_compat/gym_obs_space.py:433-452]()

## Utility Converters and Data Transformation

The system includes specialized converters for specific data transformation needs.

### Converter Hierarchy

```mermaid
graph TB
    subgraph "Base Converter Classes"
        BASE_CONV["__AuxBaseGymAttrConverter<br/>Base Interface"]
        LEGACY_CONV["BaseLegacyGymAttrConverter"]
        GYMNASIUM_CONV["BaseGymnasiumAttrConverter"]
    end
    
    subgraph "Specialized Converters"
        CONT_TO_DISC["ContinuousToDiscreteConverter<br/>Binning Continuous Values"]
        SCALER["ScalerAttrConverter<br/>Normalization & Scaling"]
        MULTI_TO_TUPLE["MultiToTupleConverter<br/>Framework Compatibility"]
    end
    
    BASE_CONV --> LEGACY_CONV
    BASE_CONV --> GYMNASIUM_CONV
    
    LEGACY_CONV --> CONT_TO_DISC
    LEGACY_CONV --> SCALER
    LEGACY_CONV --> MULTI_TO_TUPLE
    
    GYMNASIUM_CONV --> CONT_TO_DISC
    GYMNASIUM_CONV --> SCALER
    GYMNASIUM_CONV --> MULTI_TO_TUPLE
```

### ContinuousToDiscreteConverter

Transforms continuous spaces into discrete bins using `np.linspace` for uniform distribution.

**Configuration Parameters**:
- `nb_bins`: Number of discrete bins (recommended: odd numbers like 3, 7, 9)
- `init_space`: Source continuous space (`Box` type)

**Binning Process**:
1. **Forward**: Continuous value → bin index via `np.digitize`
2. **Reverse**: Bin index → bin center value

Sources: [grid2op/gym_compat/continuous_to_discrete.py:15-73](), [grid2op/gym_compat/continuous_to_discrete.py:144-191]()

### ScalerAttrConverter  

Provides normalization and scaling capabilities for observation attributes.

**Scaling Operations**:
- **Centering**: Subtract mean or custom offset
- **Normalization**: Divide by standard deviation or custom scale
- **Combined**: `(x - offset) / scale`

Sources: [grid2op/gym_compat/scaler_attr_converter.py:16-95]()

### MultiToTupleConverter

Converts `MultiBinary` and `MultiDiscrete` spaces to `Tuple` of `Discrete` spaces for framework compatibility (e.g., Ray RLLib).

**Conversion Logic**:
- `MultiBinary(n)` → `Tuple[Discrete(2), Discrete(2), ..., Discrete(2)]` (n times)
- `MultiDiscrete([a, b, c])` → `Tuple[Discrete(a), Discrete(b), Discrete(c)]`

Sources: [grid2op/gym_compat/multi_to_tuple_converter.py:58-86](), [grid2op/gym_compat/multi_to_tuple_converter.py:103-144]()

## Usage Patterns and Integration

### Basic Environment Setup

The most common pattern involves creating a `GymEnv` wrapper and customizing the action/observation spaces:

```python
# Basic setup
env = grid2op.make("environment_name")
gym_env = GymEnv(env)

# Customize action space
gym_env.action_space = BoxGymActSpace(env.action_space, 
                                     attr_to_keep=['redispatch', 'curtail'])

# Customize observation space  
gym_env.observation_space = BoxGymObsSpace(env.observation_space,
                                          attr_to_keep=['gen_p', 'load_p', 'rho'])
```

### Framework-Specific Considerations

**Version Detection**: The system automatically detects available frameworks via `GYM_AVAILABLE` and `GYMNASIUM_AVAILABLE` flags and provides appropriate implementations.

**Seeding**: Gym compatibility spaces require independent seeding via `space.seed()` methods, separate from the Grid2Op environment seeding.

**Performance**: The conversion adds computational overhead. For high-performance training, consider:
- Using `lightsim2grid` backend
- Limiting `attr_to_keep` to essential attributes
- Caching conversion results where possible

Sources: [grid2op/gym_compat/utils.py:99-134](), [grid2op/gym_compat/gymenv.py:229-251](), [getting_started/11_IntegrationWithExistingRLFrameworks.ipynb:174-181]()

---

# Page: Converters and Data Transformation

# Converters and Data Transformation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [grid2op/Converter/AnalogStateConverter.py](grid2op/Converter/AnalogStateConverter.py)
- [grid2op/Converter/ConnectivityConverter.py](grid2op/Converter/ConnectivityConverter.py)
- [grid2op/Converter/Converters.py](grid2op/Converter/Converters.py)
- [grid2op/Converter/GymConverter.py](grid2op/Converter/GymConverter.py)
- [grid2op/Converter/IdToAct.py](grid2op/Converter/IdToAct.py)
- [grid2op/Converter/ToVect.py](grid2op/Converter/ToVect.py)
- [grid2op/gym_compat/base_gym_attr_converter.py](grid2op/gym_compat/base_gym_attr_converter.py)
- [grid2op/gym_compat/box_gym_actspace.py](grid2op/gym_compat/box_gym_actspace.py)
- [grid2op/gym_compat/box_gym_obsspace.py](grid2op/gym_compat/box_gym_obsspace.py)
- [grid2op/gym_compat/continuous_to_discrete.py](grid2op/gym_compat/continuous_to_discrete.py)
- [grid2op/gym_compat/discrete_gym_actspace.py](grid2op/gym_compat/discrete_gym_actspace.py)
- [grid2op/gym_compat/gym_act_space.py](grid2op/gym_compat/gym_act_space.py)
- [grid2op/gym_compat/gym_obs_space.py](grid2op/gym_compat/gym_obs_space.py)
- [grid2op/gym_compat/gym_space_converter.py](grid2op/gym_compat/gym_space_converter.py)
- [grid2op/gym_compat/gymenv.py](grid2op/gym_compat/gymenv.py)
- [grid2op/gym_compat/multi_to_tuple_converter.py](grid2op/gym_compat/multi_to_tuple_converter.py)
- [grid2op/gym_compat/multidiscrete_gym_actspace.py](grid2op/gym_compat/multidiscrete_gym_actspace.py)
- [grid2op/gym_compat/scaler_attr_converter.py](grid2op/gym_compat/scaler_attr_converter.py)
- [grid2op/gym_compat/utils.py](grid2op/gym_compat/utils.py)
- [grid2op/tests/test_BackendConverter.py](grid2op/tests/test_BackendConverter.py)
- [grid2op/tests/test_Converter.py](grid2op/tests/test_Converter.py)
- [grid2op/tests/test_GridObjects.py](grid2op/tests/test_GridObjects.py)
- [grid2op/tests/test_GymConverter.py](grid2op/tests/test_GymConverter.py)
- [grid2op/tests/test_PlotGrid.py](grid2op/tests/test_PlotGrid.py)
- [grid2op/tests/test_issue_235.py](grid2op/tests/test_issue_235.py)
- [grid2op/tests/test_noisy_obs.py](grid2op/tests/test_noisy_obs.py)
- [grid2op/tests/test_redisp_extreme.py](grid2op/tests/test_redisp_extreme.py)

</details>



This document covers Grid2Op's converter and data transformation system, which bridges Grid2Op's power system representations with machine learning frameworks, particularly OpenAI Gym and Gymnasium. The system enables reinforcement learning algorithms to work seamlessly with Grid2Op environments by providing various data format conversions and transformations.

For information about the core RL integration wrapper, see [Gym Compatibility Layer](#5.1).

## Architecture Overview

The converter system consists of three main layers: the Gym compatibility wrapper, space converters for actions and observations, and utility converters for data transformation.

### Converter Architecture

```mermaid
graph TB
    subgraph "Grid2Op Native"
        G2OP_ENV["Environment"]
        G2OP_ACT["BaseAction"]
        G2OP_OBS["BaseObservation"]
        G2OP_ACTSPACE["ActionSpace"]
        G2OP_OBSSPACE["ObservationSpace"]
    end
    
    subgraph "Gym Compatibility Layer"
        GYM_ENV["GymEnv"]
        GYM_ACTSPACE["GymActionSpace"]
        GYM_OBSSPACE["GymObservationSpace"]
    end
    
    subgraph "Space Converters"
        BOX_ACT["BoxGymActSpace"]
        MULTI_ACT["MultiDiscreteActSpace"]
        DISCRETE_ACT["DiscreteActSpace"]
        BOX_OBS["BoxGymObsSpace"]
    end
    
    subgraph "Utility Converters"
        CONT_TO_DISC["ContinuousToDiscreteConverter"]
        MULTI_TO_TUPLE["MultiToTupleConverter"]
        SCALER["ScalerAttrConverter"]
    end
    
    subgraph "Core Converters"
        ID_TO_ACT["IdToAct"]
        CONNECTIVITY["ConnectivityConverter"]
        TO_VECT["ToVect"]
    end
    
    G2OP_ENV --> GYM_ENV
    G2OP_ACTSPACE --> GYM_ACTSPACE
    G2OP_OBSSPACE --> GYM_OBSSPACE
    
    GYM_ACTSPACE --> BOX_ACT
    GYM_ACTSPACE --> MULTI_ACT
    GYM_ACTSPACE --> DISCRETE_ACT
    GYM_OBSSPACE --> BOX_OBS
    
    BOX_ACT --> CONT_TO_DISC
    MULTI_ACT --> MULTI_TO_TUPLE
    BOX_OBS --> SCALER
    
    G2OP_ACTSPACE --> ID_TO_ACT
    G2OP_ACTSPACE --> CONNECTIVITY
    G2OP_ACTSPACE --> TO_VECT
```

Sources: [grid2op/gym_compat/gymenv.py:35-133](), [grid2op/gym_compat/gym_act_space.py:23-175](), [grid2op/Converter/Converters.py:11-22]()

## Gym Compatibility Layer

The `GymEnv` class serves as the primary wrapper that makes Grid2Op environments compatible with Gym/Gymnasium interfaces.

### GymEnv Core Structure

```mermaid
graph LR
    subgraph "GymEnv Wrapper"
        GYM_ENV["__AuxGymEnv"]
        ACTION_SPACE_TYPE["_ActionSpaceType"]
        OBS_SPACE_TYPE["_ObservationSpaceType"]
    end
    
    subgraph "Conversion Methods"
        FROM_GYM["from_gym()"]
        TO_GYM["to_gym()"]
        AUX_STEP["_aux_step()"]
        AUX_RESET["_aux_reset()"]
    end
    
    subgraph "Version Support"
        LEGACY["GymEnv_Legacy"]
        MODERN["GymEnv_Modern"] 
        GYMNASIUM["GymnasiumEnv"]
    end
    
    GYM_ENV --> ACTION_SPACE_TYPE
    GYM_ENV --> OBS_SPACE_TYPE
    GYM_ENV --> FROM_GYM
    GYM_ENV --> TO_GYM
    GYM_ENV --> AUX_STEP
    GYM_ENV --> AUX_RESET
    
    GYM_ENV --> LEGACY
    GYM_ENV --> MODERN
    GYM_ENV --> GYMNASIUM
```

The wrapper handles different Gym/Gymnasium versions through inheritance and provides conversion methods for seamless integration.

Sources: [grid2op/gym_compat/gymenv.py:107-134](), [grid2op/gym_compat/gymenv.py:257-368]()

## Action Space Converters

Grid2Op provides several action space converters to handle different types of RL algorithms and action representations.

### Action Space Converter Hierarchy

```mermaid
graph TB
    subgraph "Base Action Conversion"
        GYM_ACTION_SPACE["GymActionSpace"]
        DICT_SPACE["Dict Space"]
    end
    
    subgraph "Continuous Actions"
        BOX_GYM_ACT["BoxGymActSpace"]
        BOX_SPACE["Box Space"]
        CONTINUOUS_ATTRS["redispatch<br/>curtail<br/>set_storage"]
    end
    
    subgraph "Discrete Actions"
        MULTI_DISCRETE["MultiDiscreteActSpace"]
        DISCRETE_ACT["DiscreteActSpace"]
        DISCRETE_ATTRS["set_line_status<br/>change_line_status<br/>set_bus<br/>change_bus"]
    end
    
    subgraph "ID-Based Actions"
        ID_TO_ACT["IdToAct"]
        UNARY_ACTIONS["All Unary Actions"]
    end
    
    GYM_ACTION_SPACE --> DICT_SPACE
    BOX_GYM_ACT --> BOX_SPACE
    BOX_GYM_ACT --> CONTINUOUS_ATTRS
    
    MULTI_DISCRETE --> DISCRETE_ATTRS
    DISCRETE_ACT --> ID_TO_ACT
    DISCRETE_ACT --> UNARY_ACTIONS
```

### Key Action Converters

| Converter | Space Type | Use Case | Key Methods |
|-----------|------------|----------|-------------|
| `GymActionSpace` | Dict | Default converter, preserves all action types | `from_gym()`, `to_gym()` |
| `BoxGymActSpace` | Box | Continuous control algorithms | `from_gym()`, `get_indexes()` |
| `MultiDiscreteActSpace` | MultiDiscrete | Multi-dimensional discrete actions | `from_gym()`, custom sub-actions |
| `DiscreteActSpace` | Discrete | Single discrete action selection | Uses `IdToAct` internally |

Sources: [grid2op/gym_compat/gym_act_space.py:94-175](), [grid2op/gym_compat/box_gym_actspace.py:44-201](), [grid2op/gym_compat/multidiscrete_gym_actspace.py:25-173](), [grid2op/gym_compat/discrete_gym_actspace.py:23-208]()

## Observation Space Converters

Observation converters transform Grid2Op's detailed power system observations into formats suitable for ML algorithms.

### Observation Space Architecture

```mermaid
graph TB
    subgraph "Base Observation Conversion"
        GYM_OBS_SPACE["GymObservationSpace"]
        OBS_DICT["Dict Space"]
        ALL_ATTRS["All Grid Attributes"]
    end
    
    subgraph "Vectorized Observations"
        BOX_GYM_OBS["BoxGymObsSpace"]
        VECTOR_SPACE["Box Space"]
        SELECTED_ATTRS["Selected Attributes"]
    end
    
    subgraph "Attribute Processing"
        ATTR_SELECTION["attr_to_keep"]
        NORMALIZATION["subtract/divide"]
        CUSTOM_FUNCTS["functs parameter"]
    end
    
    subgraph "Observation Attributes"
        TIME_ATTRS["year, month, day<br/>hour_of_day"]
        POWER_ATTRS["gen_p, load_p<br/>p_or, p_ex"]
        TOPO_ATTRS["topo_vect<br/>line_status"]
        FLOW_ATTRS["rho, a_or, a_ex<br/>v_or, v_ex"]
    end
    
    GYM_OBS_SPACE --> OBS_DICT
    GYM_OBS_SPACE --> ALL_ATTRS
    
    BOX_GYM_OBS --> VECTOR_SPACE
    BOX_GYM_OBS --> SELECTED_ATTRS
    BOX_GYM_OBS --> ATTR_SELECTION
    BOX_GYM_OBS --> NORMALIZATION
    BOX_GYM_OBS --> CUSTOM_FUNCTS
    
    ALL_ATTRS --> TIME_ATTRS
    ALL_ATTRS --> POWER_ATTRS
    ALL_ATTRS --> TOPO_ATTRS
    ALL_ATTRS --> FLOW_ATTRS
```

### BoxGymObsSpace Features

The `BoxGymObsSpace` provides vectorized observations with customization options:

- **Attribute Selection**: Choose specific grid attributes via `attr_to_keep`
- **Normalization**: Apply `subtract` and `divide` transformations
- **Custom Functions**: Use `functs` parameter for complex transformations
- **Index Mapping**: `get_indexes()` method to locate specific attributes in the vector

Sources: [grid2op/gym_compat/gym_obs_space.py:25-175](), [grid2op/gym_compat/box_gym_obsspace.py:88-197](), [grid2op/gym_compat/box_gym_obsspace.py:23-81]()

## Core Converter Framework

The core converter framework provides specialized converters for specific use cases beyond basic Gym compatibility.

### Core Converter Types

```mermaid
graph LR
    subgraph "Base Framework"
        CONVERTER_BASE["Converter"]
        ACTION_SPACE_INHERIT["ActionSpace"]
    end
    
    subgraph "ID-Based Conversion"
        ID_TO_ACT["IdToAct"]
        UNARY_ACTIONS["Unary Actions"]
        ACTION_MAPPING["Integer to Action"]
    end
    
    subgraph "Connectivity-Based"
        CONNECTIVITY["ConnectivityConverter"]
        PAIR_CONNECTIONS["Element Pairs"]
        CONFLICT_RESOLUTION["Conflict Resolution"]
    end
    
    subgraph "Vector Conversion"
        TO_VECT["ToVect"]
        NUMPY_ARRAYS["NumPy Arrays"]
        VECTOR_OPS["Vector Operations"]
    end
    
    CONVERTER_BASE --> ACTION_SPACE_INHERIT
    CONVERTER_BASE --> ID_TO_ACT
    CONVERTER_BASE --> CONNECTIVITY
    CONVERTER_BASE --> TO_VECT
    
    ID_TO_ACT --> UNARY_ACTIONS
    ID_TO_ACT --> ACTION_MAPPING
    
    CONNECTIVITY --> PAIR_CONNECTIONS
    CONNECTIVITY --> CONFLICT_RESOLUTION
    
    TO_VECT --> NUMPY_ARRAYS
    TO_VECT --> VECTOR_OPS
```

### IdToAct Converter

The `IdToAct` converter maps integer IDs to specific Grid2Op actions:

- **Unary Actions**: Generates all possible single-concept actions
- **Action Types**: Line operations, topology changes, redispatch, curtailment, storage
- **Persistence**: Save/load action sets for reproducibility
- **Initialization**: Configure which action types to include

Sources: [grid2op/Converter/IdToAct.py:18-68](), [grid2op/Converter/IdToAct.py:81-170]()

## Data Transformation Utilities

Utility converters handle specific data transformation needs for different RL algorithms and frameworks.

### Transformation Utility Flow

```mermaid
graph TB
    subgraph "Continuous to Discrete"
        CONT_TO_DISC["ContinuousToDiscreteConverter"]
        BINNING["Binning Strategy"]
        NB_BINS["nb_bins Parameter"]
    end
    
    subgraph "Multi to Tuple"
        MULTI_TO_TUPLE["MultiToTupleConverter"]
        FRAMEWORK_COMPAT["Framework Compatibility"]
        TUPLE_CONVERSION["MultiBinary/MultiDiscrete to Tuple"]
    end
    
    subgraph "Scaling Operations"
        SCALER["ScalerAttrConverter"]
        NORMALIZE["Normalization"]
        STANDARDIZE["Standardization"]
    end
    
    subgraph "Base Attribute Conversion"
        BASE_ATTR["BaseGymAttrConverter"]
        GYM_TO_G2OP["gym_to_g2op()"]
        G2OP_TO_GYM["g2op_to_gym()"]
    end
    
    CONT_TO_DISC --> BINNING
    CONT_TO_DISC --> NB_BINS
    
    MULTI_TO_TUPLE --> FRAMEWORK_COMPAT
    MULTI_TO_TUPLE --> TUPLE_CONVERSION
    
    SCALER --> NORMALIZE
    SCALER --> STANDARDIZE
    
    BASE_ATTR --> GYM_TO_G2OP
    BASE_ATTR --> G2OP_TO_GYM
    
    CONT_TO_DISC --> BASE_ATTR
    MULTI_TO_TUPLE --> BASE_ATTR
    SCALER --> BASE_ATTR
```

### ContinuousToDiscreteConverter

This converter discretizes continuous action/observation spaces using binning:

- **Binning Strategy**: Uses `np.linspace` to create bins
- **Odd Bins Recommended**: Better symmetry around zero
- **Bidirectional Conversion**: Continuous to discrete IDs and back to representative values

Sources: [grid2op/gym_compat/continuous_to_discrete.py:15-73](), [grid2op/gym_compat/continuous_to_discrete.py:97-139]()

## Usage Patterns

### Basic Gym Environment Setup

```python
# From gymenv.py usage examples
import grid2op
from grid2op.gym_compat import GymEnv

env = grid2op.make("l2rpn_case14_sandbox")
gym_env = GymEnv(env)
```

### Custom Action Space Configuration

```python
# From box_gym_actspace.py examples
from grid2op.gym_compat import BoxGymActSpace

gym_env.action_space = BoxGymActSpace(
    env.action_space,
    attr_to_keep=['redispatch', 'curtail'],
    multiply={"redispatch": env.gen_max_ramp_up},
    add={"redispatch": 0.5 * env.gen_max_ramp_up}
)
```

### Discrete Action Space Setup

```python
# From discrete_gym_actspace.py examples  
from grid2op.gym_compat import DiscreteActSpace

gym_env.action_space = DiscreteActSpace(
    env.action_space,
    attr_to_keep=['set_line_status', 'set_bus', 'redispatch']
)
```

### Vector Observation Space

```python
# From box_gym_obsspace.py examples
from grid2op.gym_compat import BoxGymObsSpace

gym_env.observation_space = BoxGymObsSpace(
    env.observation_space,
    attr_to_keep=['load_p', 'gen_p', 'rho'],
    subtract={"gen_p": 0.5 * env.gen_pmax},
    divide={"gen_p": env.gen_pmax}
)
```

Sources: [grid2op/gym_compat/gymenv.py:77-91](), [grid2op/gym_compat/box_gym_actspace.py:97-106](), [grid2op/gym_compat/discrete_gym_actspace.py:67-82](), [grid2op/gym_compat/box_gym_obsspace.py:136-148]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [grid2op/Opponent/__init__.py](grid2op/Opponent/__init__.py)
- [grid2op/Reward/_alertCostScore.py](grid2op/Reward/_alertCostScore.py)
- [grid2op/Reward/_alertTrustScore.py](grid2op/Reward/_alertTrustScore.py)
- [grid2op/Reward/_assistantScore.py](grid2op/Reward/_assistantScore.py)
- [grid2op/Reward/_newRenewableSourcesUsageScore.py](grid2op/Reward/_newRenewableSourcesUsageScore.py)
- [grid2op/tests/test_Opponent.py](grid2op/tests/test_Opponent.py)
- [grid2op/tests/test_RewardAlertCostScore.py](grid2op/tests/test_RewardAlertCostScore.py)
- [grid2op/tests/test_RewardNewRenewableSourcesUsageScore.py](grid2op/tests/test_RewardNewRenewableSourcesUsageScore.py)
- [grid2op/tests/test_issue_238.py](grid2op/tests/test_issue_238.py)
- [grid2op/tests/test_score_idf_2023.py](grid2op/tests/test_score_idf_2023.py)
- [grid2op/utils/l2rpn_idf_2023_scores.py](grid2op/utils/l2rpn_idf_2023_scores.py)

</details>



## Purpose and Scope

This document covers Grid2Op's advanced features designed for complex power system scenarios including adversarial simulation, security analysis, and specialized scoring systems. These features enable sophisticated testing environments where agents must handle unpredictable attacks, monitor system security, and optimize renewable energy usage.

For basic environment usage, see [Core Environment System](#3). For RL integration, see [RL Framework Integration](#5). For standard visualization tools, see [Visualization and Analysis](#7).

## Overview of Advanced Features

Grid2Op provides three main categories of advanced features that work together to create realistic and challenging simulation environments:

### Advanced Feature Categories

```mermaid
graph TB
    subgraph "Advanced Features"
        OPPONENT["`**Opponent System**
        BaseOpponent
        RandomLineOpponent
        WeightedRandomOpponent
        GeometricOpponent`"]
        
        ALERT["`**Alert & Reward Systems**
        _AlertTrustScore
        _AlertCostScore
        _NewRenewableSourcesUsageScore`"]
        
        SIMULATION["`**Simulation Features**
        obs.simulate()
        get_forecast_env()
        State prediction`"]
    end
    
    subgraph "Core Environment"
        ENV["`**Environment**
        Core simulation loop`"]
        OBS["`**Observation**
        Grid state monitoring`"]
        ACTION["`**Action**
        Agent decisions`"]
    end
    
    subgraph "Competition Frameworks"
        L2RPN2023["`**ScoreL2RPN2023**
        Combined scoring`"]
        STATS["`**EpisodeStatistics**
        Performance tracking`"]
    end
    
    OPPONENT --> ENV
    ALERT --> ENV
    SIMULATION --> OBS
    ENV --> L2RPN2023
    ALERT --> L2RPN2023
    STATS --> L2RPN2023
    
    ENV --> OBS
    OBS --> ACTION
    ACTION --> ENV
```

**Sources:** [grid2op/Opponent/__init__.py:1-25](), [grid2op/Reward/_alertTrustScore.py:1-40](), [grid2op/utils/l2rpn_idf_2023_scores.py:16-50]()

### Feature Integration Architecture

The advanced features integrate seamlessly with Grid2Op's core simulation engine to provide enhanced capabilities:

```mermaid
graph TB
    subgraph "Environment Creation"
        MAKE["`**grid2op.make()**
        Environment factory`"]
        PARAMS["`**Parameters**
        Configuration`"]
    end
    
    subgraph "Opponent Integration"
        OPPSPACE["`**OpponentSpace**
        Attack coordination`"]
        BUDGET["`**BaseActionBudget**
        Resource management`"]
        OPPONENTS["`**Opponent Classes**
        Attack strategies`"]
    end
    
    subgraph "Alert & Scoring"
        ALERTSYS["`**Alert System**
        Security monitoring`"]
        REWARDS["`**Reward Classes**
        Performance evaluation`"]
        SCORER["`**Score Calculators**
        Competition metrics`"]
    end
    
    subgraph "Simulation Enhancement"
        FORECAST["`**Forecast Environment**
        Future state prediction`"]
        SIMULATE["`**simulate() Method**
        Action preview`"]
    end
    
    MAKE --> OPPSPACE
    MAKE --> ALERTSYS
    MAKE --> REWARDS
    PARAMS --> OPPSPACE
    PARAMS --> ALERTSYS
    
    OPPSPACE --> BUDGET
    OPPSPACE --> OPPONENTS
    ALERTSYS --> REWARDS
    REWARDS --> SCORER
    FORECAST --> SIMULATE
```

**Sources:** [grid2op/tests/test_Opponent.py:88-152](), [grid2op/Reward/_alertTrustScore.py:52-67](), [grid2op/utils/l2rpn_idf_2023_scores.py:76-116]()

## Opponent System Integration

The opponent system provides adversarial agents that simulate realistic attack scenarios on the power grid. These opponents can disconnect power lines, creating challenging situations for the main agent.

### Opponent Classes and Capabilities

| Opponent Class | Purpose | Key Features |
|---|---|---|
| `BaseOpponent` | Abstract base class | Defines attack interface |
| `RandomLineOpponent` | Random line attacks | Attacks specified lines randomly |
| `WeightedRandomOpponent` | Probability-based attacks | Uses line utilization for targeting |
| `GeometricOpponent` | Geometric distribution attacks | Configurable attack timing |
| `FromEpisodeDataOpponent` | Replay-based attacks | Uses recorded attack patterns |

### Opponent Configuration

```mermaid
graph LR
    subgraph "Environment Configuration"
        MAKE["`**grid2op.make()**`"]
        OPPCLASS["`**opponent_class**
        RandomLineOpponent`"]
        BUDGET["`**opponent_budget_class**
        BaseActionBudget`"]
        DURATION["`**opponent_attack_duration**
        Attack length`"]
        COOLDOWN["`**opponent_attack_cooldown**
        Recovery time`"]
    end
    
    subgraph "Opponent Execution"
        OPPSPACE["`**OpponentSpace**
        _oppSpace`"]
        ATTACK["`**attack() Method**
        Generate attacks`"]
        LASTATTACK["`**last_attack**
        Recent attack info`"]
    end
    
    MAKE --> OPPCLASS
    MAKE --> BUDGET
    MAKE --> DURATION
    MAKE --> COOLDOWN
    OPPCLASS --> OPPSPACE
    OPPSPACE --> ATTACK
    ATTACK --> LASTATTACK
```

**Sources:** [grid2op/tests/test_Opponent.py:157-210](), [grid2op/Opponent/__init__.py:1-25]()

## Alert and Reward Systems

The alert and reward systems provide security monitoring capabilities and specialized performance metrics for competition scenarios.

### Alert-Based Scoring

The alert system allows agents to signal potential security issues before they occur, with specialized scoring functions to evaluate performance:

```mermaid
graph TB
    subgraph "Alert System Components"
        ALERTACTION["`**Alert Action**
        raise_alert`"]
        ALERTOBS["`**Alert Observation**
        active_alert`"]
        ALERTTIME["`**Alert Timing**
        time_since_last_alert`"]
    end
    
    subgraph "Scoring Components"
        TRUSTSCORE["`**_AlertTrustScore**
        Confidence evaluation`"]
        COSTSCORE["`**_AlertCostScore**
        Alert cost penalty`"]
        NRESSCORE["`**_NewRenewableSourcesUsageScore**
        Renewable usage`"]
    end
    
    subgraph "Competition Integration"
        L2RPN2023["`**ScoreL2RPN2023**
        Combined scoring`"]
        WEIGHTS["`**Score Weights**
        op_score: 0.6
        assistant: 0.25
        nres: 0.15`"]
    end
    
    ALERTACTION --> TRUSTSCORE
    ALERTOBS --> TRUSTSCORE
    ALERTTIME --> TRUSTSCORE
    TRUSTSCORE --> L2RPN2023
    COSTSCORE --> L2RPN2023
    NRESSCORE --> L2RPN2023
    L2RPN2023 --> WEIGHTS
```

**Sources:** [grid2op/Reward/_alertTrustScore.py:13-50](), [grid2op/utils/l2rpn_idf_2023_scores.py:86-102](), [grid2op/Reward/_newRenewableSourcesUsageScore.py:13-35]()

### Reward System Architecture

The reward system provides specialized metrics for evaluating agent performance in complex scenarios:

| Reward Class | Purpose | Score Range | Usage |
|---|---|---|---|
| `_AlertTrustScore` | Alert accuracy assessment | [-3, 1] | Competition evaluation |
| `_AlertCostScore` | Alert cost penalty | [-1, 1] | Alert optimization |
| `_NewRenewableSourcesUsageScore` | Renewable energy usage | [-1, 1] | Sustainability metrics |
| `ScoreL2RPN2023` | Combined competition score | Weighted average | L2RPN competitions |

**Sources:** [grid2op/Reward/_alertTrustScore.py:32-50](), [grid2op/Reward/_alertCostScore.py:20-40](), [grid2op/utils/l2rpn_idf_2023_scores.py:136-187]()

## Simulation and Forecasting Features

Advanced simulation features enable agents to preview action outcomes and plan future strategies through forecasting capabilities.

### Simulation Methods

```mermaid
graph TB
    subgraph "Observation Methods"
        OBS["`**BaseObservation**
        Grid state`"]
        SIMULATE["`**simulate()**
        Action preview`"]
        FORECAST["`**get_forecast_env()**
        Future environment`"]
    end
    
    subgraph "Simulation Capabilities"
        PREVIEW["`**Action Preview**
        What-if analysis`"]
        FORECAST_ENV["`**Forecast Environment**
        Future state simulation`"]
        MULTITIME["`**Multi-timestep**
        Extended planning`"]
    end
    
    subgraph "Use Cases"
        PLANNING["`**Strategic Planning**
        Multi-step optimization`"]
        SAFETY["`**Safety Analysis**
        Risk assessment`"]
        VALIDATION["`**Action Validation**
        Feasibility check`"]
    end
    
    OBS --> SIMULATE
    OBS --> FORECAST
    SIMULATE --> PREVIEW
    FORECAST --> FORECAST_ENV
    PREVIEW --> PLANNING
    FORECAST_ENV --> PLANNING
    PREVIEW --> SAFETY
    FORECAST_ENV --> SAFETY
    SIMULATE --> VALIDATION
```

**Sources:** [grid2op/tests/test_Opponent.py:678-739](), [grid2op/tests/test_RewardNewRenewableSourcesUsageScore.py:188-195]()

### Integration with Advanced Features

The simulation features work seamlessly with opponents and alert systems to provide comprehensive scenario analysis:

```mermaid
graph LR
    subgraph "Simulation Context"
        REALENV["`**Real Environment**
        Main simulation`"]
        SIMENV["`**Simulated Environment**
        Preview context`"]
        FORECASTENV["`**Forecast Environment**
        Future prediction`"]
    end
    
    subgraph "Feature Isolation"
        OPPISOLATION["`**Opponent Isolation**
        No budget impact`"]
        ALERTISOLATION["`**Alert Isolation**
        No alert tracking`"]
        REWARDISOLATION["`**Reward Isolation**
        No score impact`"]
    end
    
    REALENV --> SIMENV
    REALENV --> FORECASTENV
    SIMENV --> OPPISOLATION
    SIMENV --> ALERTISOLATION
    SIMENV --> REWARDISOLATION
```

**Sources:** [grid2op/tests/test_Opponent.py:715-720](), [grid2op/tests/test_RewardNewRenewableSourcesUsageScore.py:184-186](), [grid2op/tests/test_RewardAlertCostScore.py:109-123]()

## Usage Patterns and Configuration

### Environment Setup with Advanced Features

Advanced features are typically configured during environment creation:

```python
# Example configuration combining multiple advanced features
env = grid2op.make(
    "environment_name",
    opponent_class=WeightedRandomOpponent,
    opponent_budget_class=BaseActionBudget,
    opponent_attack_duration=48,
    opponent_attack_cooldown=100,
    kwargs_opponent={
        "lines_attacked": ["1_3_3", "1_4_4", "3_6_15"],
        "rho_normalization": [1, 1, 1]
    },
    reward_class=_AlertTrustScore
)
```

### Competition Integration

The L2RPN 2023 scoring system demonstrates how advanced features integrate for comprehensive agent evaluation:

```mermaid
graph TB
    subgraph "Score Components"
        OPSCORE["`**Operational Score**
        L2RPNSandBoxScore
        Weight: 0.6`"]
        ASSISTSCORE["`**Assistant Score**
        _AlertTrustScore
        Weight: 0.25`"]
        NRESSCORE["`**Renewable Score**
        _NewRenewableSourcesUsageScore
        Weight: 0.15`"]
    end
    
    subgraph "Final Scoring"
        COMBINED["`**Combined Score**
        ScoreL2RPN2023`"]
        SCALING["`**Score Scaling**
        assistant: ×100
        nres: ×100`"]
        BOUNDS["`**Score Bounds**
        min_assistant: -300
        min_nres: -100`"]
    end
    
    OPSCORE --> COMBINED
    ASSISTSCORE --> COMBINED
    NRESSCORE --> COMBINED
    COMBINED --> SCALING
    COMBINED --> BOUNDS
```

**Sources:** [grid2op/utils/l2rpn_idf_2023_scores.py:86-135](), [grid2op/tests/test_score_idf_2023.py:40-65]()

For detailed information about each advanced feature category, see:
- [Opponent System](#6.1) - Comprehensive adversarial simulation
- [Alert and Reward Systems](#6.2) - Security monitoring and specialized scoring
- [Simulation Features](#6.3) - Forecasting and state prediction capabilities

---

# Page: Opponent System

# Opponent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG.rst](CHANGELOG.rst)
- [grid2op/Converter/BackendConverter.py](grid2op/Converter/BackendConverter.py)
- [grid2op/Opponent/__init__.py](grid2op/Opponent/__init__.py)
- [grid2op/Space/GridObjects.py](grid2op/Space/GridObjects.py)
- [grid2op/Space/SerializableSpace.py](grid2op/Space/SerializableSpace.py)
- [grid2op/tests/BaseBackendTest.py](grid2op/tests/BaseBackendTest.py)
- [grid2op/tests/test_Action.py](grid2op/tests/test_Action.py)
- [grid2op/tests/test_Agent.py](grid2op/tests/test_Agent.py)
- [grid2op/tests/test_Environment.py](grid2op/tests/test_Environment.py)
- [grid2op/tests/test_Observation.py](grid2op/tests/test_Observation.py)
- [grid2op/tests/test_Opponent.py](grid2op/tests/test_Opponent.py)
- [grid2op/tests/test_PandaPowerBackend.py](grid2op/tests/test_PandaPowerBackend.py)
- [grid2op/tests/test_Rules.py](grid2op/tests/test_Rules.py)
- [grid2op/tests/test_issue_238.py](grid2op/tests/test_issue_238.py)

</details>



The Opponent System provides adversarial simulation capabilities within Grid2Op, allowing environments to simulate attacks on power grid infrastructure. This system enables testing of grid robustness and agent performance under adversarial conditions by automatically generating actions that can disconnect power lines or modify grid topology during episodes.

For information about alert and reward systems that work alongside opponents, see [Alert and Reward Systems](#6.2).

## Purpose and Architecture

The Opponent System simulates malicious actors that can attack power grid infrastructure by disconnecting power lines or performing other disruptive actions. The system operates with configurable budgets, attack durations, and cooldown periods to create realistic attack scenarios.

### High-Level Architecture

```mermaid
graph TB
    ENV["Environment"] --> OPP_SPACE["OpponentSpace"]
    OPP_SPACE --> OPPONENT["BaseOpponent"]
    OPP_SPACE --> BUDGET["BaseActionBudget"] 
    
    OPPONENT --> RANDOM["RandomLineOpponent"]
    OPPONENT --> WEIGHTED["WeightedRandomOpponent"]
    OPPONENT --> GEOMETRIC["GeometricOpponent"]
    
    BUDGET --> UNLIMITED["UnlimitedBudget"]
    BUDGET --> NEVER["NeverAttackBudget"]
    
    OPP_SPACE --> ACTION_SPACE["Opponent ActionSpace"]
    ACTION_SPACE --> POWERLINE_SET["PowerlineSetAction"]
    ACTION_SPACE --> TOPOLOGY["TopologyAction"]
    
    ENV --> |"step()"| ATTACK_FLOW["Attack Execution Flow"]
    ATTACK_FLOW --> |"attack()"| OPPONENT
    ATTACK_FLOW --> |"update_budget()"| BUDGET
```

Sources: [grid2op/Opponent/__init__.py:1-25](), [grid2op/tests/test_Opponent.py:14-30]()

## Core Classes and Components

### BaseOpponent

The `BaseOpponent` class serves as the abstract base for all opponent implementations. It defines the core interface for attack behavior and manages the random number generation for opponent actions.

```mermaid
graph TB
    BASE["BaseOpponent"] --> |"inherits"| RANDOM_OPP["RandomLineOpponent"]
    BASE --> |"inherits"| WEIGHTED_OPP["WeightedRandomOpponent"] 
    BASE --> |"inherits"| GEOMETRIC_OPP["GeometricOpponent"]
    BASE --> |"inherits"| MULTI_AREA["GeometricOpponentMultiArea"]
    BASE --> |"inherits"| EPISODE_DATA["FromEpisodeDataOpponent"]
    
    BASE --> |"uses"| ACTION_SPACE["action_space"]
    BASE --> |"uses"| SPACE_PRNG["space_prng"]
    
    RANDOM_OPP --> |"attacks"| RANDOM_LINES["Random Power Lines"]
    WEIGHTED_OPP --> |"attacks"| WEIGHTED_LINES["Weighted Power Lines"]
    GEOMETRIC_OPP --> |"uses"| GEOMETRIC_DIST["Geometric Distribution"]
```

Sources: [grid2op/Opponent/baseOpponent.py](), [grid2op/tests/test_Opponent.py:46-61]()

### OpponentSpace

The `OpponentSpace` class manages the opponent's state, budget tracking, and attack execution within the environment. It serves as the interface between the environment and the opponent implementation.

| Attribute | Type | Description |
|-----------|------|-------------|
| `opponent` | `BaseOpponent` | Active opponent instance |
| `budget` | `float` | Current available attack budget |
| `attack_max_duration` | `int` | Maximum attack duration in timesteps |
| `attack_cooldown` | `int` | Cooldown period between attacks |
| `last_attack` | `BaseAction` | Last executed attack action |

Sources: [grid2op/Opponent/opponentSpace.py](), [grid2op/tests/test_Opponent.py:174-175]()

## Attack Mechanics

### Attack Execution Flow

The opponent system integrates with the environment's step cycle to execute attacks based on configured parameters and opponent behavior.

```mermaid
sequenceDiagram
    participant ENV as "Environment"
    participant OPP_SPACE as "OpponentSpace" 
    participant OPPONENT as "BaseOpponent"
    participant BUDGET as "BaseActionBudget"
    
    ENV->>OPP_SPACE: step() calls opponent attack
    OPP_SPACE->>BUDGET: check available budget
    BUDGET-->>OPP_SPACE: budget amount
    
    alt Budget Available and Not in Cooldown
        OPP_SPACE->>OPPONENT: attack(obs, agent_action, env_action, budget, previous_fails)
        OPPONENT-->>OPP_SPACE: attack_action, attack_duration
        OPP_SPACE->>BUDGET: consume_budget(attack_cost)
        OPP_SPACE->>ENV: return attack_action
    else No Attack Conditions Met
        OPP_SPACE->>ENV: return None (no attack)
    end
    
    ENV->>ENV: apply opponent action to grid
```

Sources: [grid2op/tests/test_Opponent.py:56-61](), [grid2op/tests/test_Opponent.py:173-175]()

### Attack Types and Targeting

Different opponent implementations use various strategies to select attack targets:

- **RandomLineOpponent**: Randomly selects from a predefined list of attackable power lines
- **WeightedRandomOpponent**: Uses line flow ratios (rho values) to weight attack probabilities
- **GeometricOpponent**: Employs geometric probability distributions for attack timing and targeting

Sources: [grid2op/Opponent/__init__.py:6-11](), [grid2op/tests/test_Opponent.py:218-229]()

## Budget System

### Budget Management

The budget system controls when and how frequently opponents can execute attacks:

```mermaid
graph LR
    INIT_BUDGET["opponent_init_budget"] --> CURRENT["Current Budget"]
    BUDGET_PER_TS["opponent_budget_per_ts"] --> |"each timestep"| CURRENT
    CURRENT --> |"attack cost"| ATTACK_ACTION["Attack Execution"]
    ATTACK_ACTION --> |"budget consumed"| REMAINING["Remaining Budget"]
    REMAINING --> CURRENT
```

| Budget Parameter | Description | Default Behavior |
|------------------|-------------|------------------|
| `opponent_init_budget` | Initial budget at episode start | Set via environment configuration |
| `opponent_budget_per_ts` | Budget replenishment per timestep | Allows sustained attack campaigns |
| Attack cost | Budget consumed per attack action | Typically 1.0 per attack |

Sources: [grid2op/tests/test_Opponent.py:119-128](), [grid2op/tests/test_Opponent.py:182-210]()

### Budget Classes

```mermaid
graph TB
    BASE_BUDGET["BaseActionBudget"] --> UNLIMITED["UnlimitedBudget"]
    BASE_BUDGET --> NEVER["NeverAttackBudget"]
    BASE_BUDGET --> CUSTOM["Custom Budget Classes"]
    
    UNLIMITED --> |"allows"| INFINITE_ATTACKS["Infinite Attacks"]
    NEVER --> |"blocks"| NO_ATTACKS["No Attacks"]
    CUSTOM --> |"implements"| BUDGET_LOGIC["Custom Budget Logic"]
```

Sources: [grid2op/Opponent/baseActionBudget.py](), [grid2op/Opponent/unlimitedBudget.py](), [grid2op/Opponent/neverAttackBudget.py]()

## Environment Integration

### Configuration Parameters

Opponents are configured when creating Grid2Op environments using these parameters:

```python
# Example opponent configuration
env = grid2op.make(
    "environment_name",
    opponent_class=WeightedRandomOpponent,
    opponent_action_class=PowerlineSetAction,
    opponent_budget_class=BaseActionBudget,
    opponent_init_budget=100.0,
    opponent_budget_per_ts=1.0,
    opponent_attack_duration=48,
    opponent_attack_cooldown=100,
    kwargs_opponent={
        "lines_attacked": ["1_3_3", "1_4_4"],
        "rho_normalization": [1.0, 1.0]
    }
)
```

Sources: [grid2op/tests/test_Opponent.py:158-167](), [grid2op/tests/test_issue_238.py:22-45]()

### Attack Duration and Cooldown

The opponent system manages attack campaigns with configurable durations and cooldown periods:

- **Attack Duration**: Number of consecutive timesteps an attack persists
- **Attack Cooldown**: Minimum timesteps between attack campaigns  
- **Attack Continuation**: Mechanism for multi-timestep attacks via `tell_attack_continues()`

Sources: [grid2op/tests/test_Opponent.py:34-36](), [grid2op/tests/test_Opponent.py:74-84]()

### Integration with Action Spaces

Opponents use specialized action classes that define the types of attacks they can perform:

| Action Class | Attack Capability | Use Case |
|--------------|------------------|----------|
| `PowerlineSetAction` | Disconnect/reconnect power lines | Line-based attacks |
| `TopologyAction` | Modify substation topology | Complex grid manipulation |
| `CompleteAction` | Full action space access | Advanced attack scenarios |

Sources: [grid2op/tests/test_Opponent.py:142-151](), [grid2op/tests/test_issue_238.py:37]()

## Usage Examples and Testing

### Basic Opponent Setup

The test suite demonstrates various opponent configurations and validates their behavior:

```python
# Test with WeightedRandomOpponent
opponent_attack_duration = 48
opponent_attack_cooldown = 100 
lines_attacked = ["1_3_3", "1_4_4", "3_6_15"]
rho_normalization = [1, 1, 1]
```

Sources: [grid2op/tests/test_Opponent.py:34-37]()

### Budget Validation Tests

The system includes comprehensive tests for budget management:

- Budget consumption validation during attacks
- Budget replenishment per timestep
- Attack blocking when insufficient budget
- Budget reset on environment reset

Sources: [grid2op/tests/test_Opponent.py:211-247](), [grid2op/tests/test_Opponent.py:182-210]()

### Multi-Process Compatibility

The opponent system is designed to work with Grid2Op's multi-process environments, maintaining proper state isolation and random number generation across processes.

Sources: [grid2op/tests/test_Opponent.py:28-29]()

---

# Page: Alert and Reward Systems

# Alert and Reward Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [grid2op/Observation/completeObservation.py](grid2op/Observation/completeObservation.py)
- [grid2op/Reward/__init__.py](grid2op/Reward/__init__.py)
- [grid2op/Reward/_alertCostScore.py](grid2op/Reward/_alertCostScore.py)
- [grid2op/Reward/_alertTrustScore.py](grid2op/Reward/_alertTrustScore.py)
- [grid2op/Reward/_assistantScore.py](grid2op/Reward/_assistantScore.py)
- [grid2op/Reward/_newRenewableSourcesUsageScore.py](grid2op/Reward/_newRenewableSourcesUsageScore.py)
- [grid2op/Reward/alertReward.py](grid2op/Reward/alertReward.py)
- [grid2op/Reward/redispReward.py](grid2op/Reward/redispReward.py)
- [grid2op/data_test/l2rpn_idf_2023_with_alert/difficulty_levels.json](grid2op/data_test/l2rpn_idf_2023_with_alert/difficulty_levels.json)
- [grid2op/l2rpn_utils/idf_2023.py](grid2op/l2rpn_utils/idf_2023.py)
- [grid2op/tests/_aux_test_gym_compat.py](grid2op/tests/_aux_test_gym_compat.py)
- [grid2op/tests/test_Reward.py](grid2op/tests/test_Reward.py)
- [grid2op/tests/test_RewardAlertCostScore.py](grid2op/tests/test_RewardAlertCostScore.py)
- [grid2op/tests/test_RewardNewRenewableSourcesUsageScore.py](grid2op/tests/test_RewardNewRenewableSourcesUsageScore.py)
- [grid2op/tests/test_alert_gym_compat.py](grid2op/tests/test_alert_gym_compat.py)
- [grid2op/tests/test_alert_trust_score.py](grid2op/tests/test_alert_trust_score.py)
- [grid2op/tests/test_attached_envs.py](grid2op/tests/test_attached_envs.py)
- [grid2op/tests/test_issue_418.py](grid2op/tests/test_issue_418.py)
- [grid2op/tests/test_score_idf_2023.py](grid2op/tests/test_score_idf_2023.py)
- [grid2op/utils/l2rpn_idf_2023_scores.py](grid2op/utils/l2rpn_idf_2023_scores.py)

</details>



This document covers Grid2Op's alert system and specialized reward mechanisms designed for security monitoring and competition scenarios. The alert system enables agents to raise warnings about potential line overloads before attacks occur, while the reward systems evaluate agent performance across multiple dimensions including operational efficiency, security awareness, and renewable energy utilization.

For general reward system concepts and basic reward classes, see [Advanced Features](#6). For opponent and attack simulation, see [Opponent System](#6.1).

## Purpose and Scope

The alert and reward systems provide sophisticated evaluation mechanisms for power grid management scenarios, particularly:

- **Security Alert System**: Allows agents to raise alerts about potential line overloads before opponent attacks
- **Multi-dimensional Scoring**: Evaluates agents across operational cost, assistant confidence, and renewable energy usage
- **Competition Integration**: Provides standardized scoring for L2RPN competitions
- **Performance Evaluation**: Delayed and sparse reward mechanisms that reflect real-world power system challenges

## Alert System Architecture

The alert system enables proactive security monitoring where agents can raise warnings about potential line vulnerabilities before attacks occur.

### Alert System Overview

```mermaid
graph TB
    subgraph "Agent Actions"
        AGENT["Agent"]
        RAISE_ALERT["raise_alert Action"]
    end
    
    subgraph "Environment Alert Tracking"
        ALERT_TRACKER["Alert State Tracking"]
        ATTACK_TRACKER["Attack State Tracking"]
        TIME_WINDOW["ALERT_TIME_WINDOW"]
    end
    
    subgraph "Alert Reward Computation"
        ALERT_REWARD["AlertReward"]
        TRUST_SCORE["_AlertTrustScore"]
        COST_SCORE["_AlertCostScore"]
    end
    
    subgraph "Observation System"
        ACTIVE_ALERT["active_alert"]
        ALERT_DURATION["alert_duration"] 
        TIME_SINCE_ALERT["time_since_last_alert"]
        TIME_SINCE_ATTACK["time_since_last_attack"]
        ATTACK_UNDER_ALERT["attack_under_alert"]
        TOTAL_ALERTS["total_number_of_alert"]
        ALERT_USED["was_alert_used_after_attack"]
    end
    
    AGENT --> RAISE_ALERT
    RAISE_ALERT --> ALERT_TRACKER
    ALERT_TRACKER --> TIME_WINDOW
    ATTACK_TRACKER --> TIME_WINDOW
    TIME_WINDOW --> ALERT_REWARD
    TIME_WINDOW --> TRUST_SCORE
    TIME_WINDOW --> COST_SCORE
    
    ALERT_TRACKER --> ACTIVE_ALERT
    ALERT_TRACKER --> ALERT_DURATION
    ALERT_TRACKER --> TIME_SINCE_ALERT
    ATTACK_TRACKER --> TIME_SINCE_ATTACK
    ALERT_TRACKER --> ATTACK_UNDER_ALERT
    ALERT_TRACKER --> TOTAL_ALERTS
    ALERT_REWARD --> ALERT_USED
```

Sources: [grid2op/Reward/alertReward.py:16-208](), [grid2op/Observation/completeObservation.py:125-137](), [grid2op/l2rpn_utils/idf_2023.py:20-21]()

### Alert Action and Environment Integration

Agents raise alerts through the `raise_alert` action attribute, specifying which lines they believe are at risk:

```mermaid
graph LR
    subgraph "Action Space"
        ACTION["BaseAction"]
        RAISE_ALERT_ATTR["_raise_alert"]
    end
    
    subgraph "Environment Processing" 
        UPDATE_ALERT["_update_alert()"]
        UPDATE_ATTACK["_update_attack()"]
        CIRCULAR_BUFFER["Circular Buffer Storage"]
    end
    
    subgraph "Alert State Tracking"
        TS_ATTACK["_ts_attack[timestep, line_id]"]
        ALERT_LAUNCHED["_alert_launched[timestep, line_id]"]
        CURRENT_ID["_current_id"]
        NROWS_ARRAY["_nrows_array"]
    end
    
    ACTION --> RAISE_ALERT_ATTR
    RAISE_ALERT_ATTR --> UPDATE_ALERT
    UPDATE_ALERT --> ALERT_LAUNCHED
    UPDATE_ATTACK --> TS_ATTACK
    ALERT_LAUNCHED --> CIRCULAR_BUFFER
    TS_ATTACK --> CIRCULAR_BUFFER
    CIRCULAR_BUFFER --> CURRENT_ID
    CIRCULAR_BUFFER --> NROWS_ARRAY
```

Sources: [grid2op/Reward/alertReward.py:125-157](), [grid2op/l2rpn_utils/idf_2023.py:31]()

## Reward System Architecture

The reward system provides multiple evaluation mechanisms, from basic alert rewards to sophisticated competition scoring systems.

### Reward Class Hierarchy

```mermaid
graph TB
    subgraph "Base Reward Infrastructure"
        BASE_REWARD["BaseReward"]
        REWARD_HELPER["RewardHelper"]
    end
    
    subgraph "Alert-Based Rewards"
        ALERT_REWARD["AlertReward"]
        ALERT_TRUST["_AlertTrustScore"]
        ALERT_COST["_AlertCostScore"]
    end
    
    subgraph "Operational Rewards"
        L2RPN_SANDBOX["L2RPNSandBoxScore"]
        NRES_SCORE["_NewRenewableSourcesUsageScore"]
        REDISP_REWARD["RedispReward"]
    end
    
    subgraph "Competition Scoring"
        SCORE_L2RPN_2023["ScoreL2RPN2023"]
        SCORE_L2RPN_2020["ScoreL2RPN2020"]
    end
    
    BASE_REWARD --> ALERT_REWARD
    BASE_REWARD --> ALERT_TRUST
    BASE_REWARD --> ALERT_COST
    BASE_REWARD --> L2RPN_SANDBOX
    BASE_REWARD --> NRES_SCORE
    BASE_REWARD --> REDISP_REWARD
    
    REWARD_HELPER --> BASE_REWARD
    SCORE_L2RPN_2020 --> SCORE_L2RPN_2023
    
    L2RPN_SANDBOX --> SCORE_L2RPN_2023
    ALERT_TRUST --> SCORE_L2RPN_2023
    NRES_SCORE --> SCORE_L2RPN_2023
```

Sources: [grid2op/Reward/__init__.py:1-57](), [grid2op/utils/l2rpn_idf_2023_scores.py:86-90]()

## Alert-Based Rewards

Alert rewards evaluate the timing and accuracy of security warnings relative to opponent attacks.

### AlertReward Computation Logic

The `AlertReward` class implements a delayed reward mechanism based on alert timing relative to attacks:

```mermaid
graph TB
    subgraph "Alert Timing Evaluation"
        ATTACK_OCCURS["Attack Occurs"]
        ALERT_BEFORE["Alert Sent Before Attack?"]
        SURVIVAL_CHECK["Survive ALERT_TIME_WINDOW?"]
    end
    
    subgraph "Reward Outcomes"
        BLACKOUT_ALERT["Blackout + Alert: reward_max_blackout"]
        BLACKOUT_NO_ALERT["Blackout + No Alert: reward_min_blackout"] 
        SURVIVE_ALERT["Survive + Alert: reward_min_no_blackout"]
        SURVIVE_NO_ALERT["Survive + No Alert: reward_max_no_blackout"]
        END_BONUS["Episode Complete: reward_end_episode_bonus"]
    end
    
    ATTACK_OCCURS --> ALERT_BEFORE
    ALERT_BEFORE --> SURVIVAL_CHECK
    
    SURVIVAL_CHECK -->|"Blackout + Alert"| BLACKOUT_ALERT
    SURVIVAL_CHECK -->|"Blackout + No Alert"| BLACKOUT_NO_ALERT
    SURVIVAL_CHECK -->|"Survive + Alert"| SURVIVE_ALERT  
    SURVIVAL_CHECK -->|"Survive + No Alert"| SURVIVE_NO_ALERT
    SURVIVAL_CHECK -->|"Episode Complete"| END_BONUS
```

Sources: [grid2op/Reward/alertReward.py:25-44](), [grid2op/Reward/alertReward.py:172-207]()

### Alert Trust Score for Competitions

The `_AlertTrustScore` class provides normalized scoring for competition scenarios:

```mermaid
graph LR
    subgraph "Score Computation"
        CUMULATED_REWARD["cumulated_reward"]
        MIN_MAX_CALC["_compute_min_max_reward()"]
        NORMALIZATION["_normalisation_fun()"]
    end
    
    subgraph "Normalization Parameters"
        MIN_SCORE["min_score = -3.0"]
        MAX_SCORE["max_score = 1.0"]  
        BLACKOUT_FLAG["blackout_encountered"]
    end
    
    subgraph "Attack Tracking"
        TOTAL_ATTACKS["total_nb_attacks"]
        LAST_ATTACKS["nb_last_attacks"]
        TIME_WINDOW_CALC["time_window calculation"]
    end
    
    CUMULATED_REWARD --> MIN_MAX_CALC
    TOTAL_ATTACKS --> MIN_MAX_CALC
    LAST_ATTACKS --> MIN_MAX_CALC
    MIN_MAX_CALC --> NORMALIZATION
    MIN_SCORE --> NORMALIZATION
    MAX_SCORE --> NORMALIZATION
    BLACKOUT_FLAG --> NORMALIZATION
    TIME_WINDOW_CALC --> LAST_ATTACKS
```

Sources: [grid2op/Reward/_alertTrustScore.py:136-148](), [grid2op/Reward/_alertTrustScore.py:150-163]()

## Competition Scoring Systems

Grid2Op provides comprehensive scoring systems for L2RPN competitions that combine multiple evaluation dimensions.

### L2RPN 2023 Competition Scoring

The `ScoreL2RPN2023` class combines three scoring components with configurable weights:

```mermaid
graph TB
    subgraph "Score Components"
        OP_SCORE["Grid Operational Cost (L2RPNSandBoxScore)"]
        ASSISTANT_SCORE["Assistant Confidence (_AlertTrustScore)"]
        NRES_SCORE["New Renewable Sources Usage (_NewRenewableSourcesUsageScore)"]
    end
    
    subgraph "Weight Configuration"
        WEIGHT_OP["weight_op_score = 0.6"]
        WEIGHT_ASSISTANT["weight_assistant_score = 0.25"] 
        WEIGHT_NRES["weight_nres_score = 0.15"]
    end
    
    subgraph "Scaling and Limits"
        SCALE_ASSISTANT["scale_assistant_score = 100.0"]
        SCALE_NRES["scale_nres_score = 100.0"]
        MIN_ASSISTANT["min_assistant_score = -300"]
        MIN_NRES["min_nres_score = -100"]
    end
    
    subgraph "Final Score Computation"
        EPISODE_SCORE["ep_score = weight_op * op_score + weight_nres * nres_score + weight_assistant * assistant_score"]
    end
    
    OP_SCORE --> WEIGHT_OP
    ASSISTANT_SCORE --> WEIGHT_ASSISTANT
    NRES_SCORE --> WEIGHT_NRES
    
    WEIGHT_OP --> EPISODE_SCORE
    WEIGHT_ASSISTANT --> EPISODE_SCORE
    WEIGHT_NRES --> EPISODE_SCORE
    
    SCALE_ASSISTANT --> ASSISTANT_SCORE
    SCALE_NRES --> NRES_SCORE
    MIN_ASSISTANT --> ASSISTANT_SCORE
    MIN_NRES --> NRES_SCORE
```

Sources: [grid2op/utils/l2rpn_idf_2023_scores.py:86-101](), [grid2op/utils/l2rpn_idf_2023_scores.py:184-186]()

### Episode Score Computation Pipeline

```mermaid
graph LR
    subgraph "Episode Execution"
        AGENT_ACTION["Agent Actions"]
        ENV_STEP["Environment Steps"] 
        REWARD_COMPUTE["Reward Computation"]
    end
    
    subgraph "Score Aggregation"
        OP_REWARD["Operational Rewards"]
        ASSISTANT_REWARD["Assistant Rewards"]
        NRES_REWARD["NRES Rewards"]
        SCORE_COMBINE["_compute_episode_score()"]
    end
    
    subgraph "Statistics and Metadata"
        EP_METADATA["Episode Metadata"]
        DN_METADATA["DoNothing Metadata"] 
        NO_OV_METADATA["No Overflow Metadata"]
        EPISODE_STATS["EpisodeStatistics"]
    end
    
    AGENT_ACTION --> ENV_STEP
    ENV_STEP --> REWARD_COMPUTE
    REWARD_COMPUTE --> OP_REWARD
    REWARD_COMPUTE --> ASSISTANT_REWARD
    REWARD_COMPUTE --> NRES_REWARD
    
    OP_REWARD --> SCORE_COMBINE
    ASSISTANT_REWARD --> SCORE_COMBINE
    NRES_REWARD --> SCORE_COMBINE
    
    EP_METADATA --> SCORE_COMBINE
    DN_METADATA --> SCORE_COMBINE
    NO_OV_METADATA --> SCORE_COMBINE
    EPISODE_STATS --> SCORE_COMBINE
```

Sources: [grid2op/utils/l2rpn_idf_2023_scores.py:136-187]()

## Renewable Energy Usage Scoring

The `_NewRenewableSourcesUsageScore` evaluates how effectively agents utilize renewable energy sources through curtailment decisions.

### Renewable Energy Score Computation

| Component | Description | Formula |
|-----------|-------------|---------|
| **Curtailment Tracking** | Monitors renewable generation before and after curtailment | `gen_res_p_curtailed_list[timestep]` |
| **Usage Ratio** | Percentage of available renewable energy actually used | `100 * curtailed_sum / before_curtail_sum` |
| **Surlinear Function** | Rewards higher renewable usage with accelerating returns | `_surlinear_func_curtailment(ratio)` |
| **Score Range** | Output normalized to [-1, 1] with center at 80% usage | Domain: [50, 100], Range: [-1, 1] |

Sources: [grid2op/Reward/_newRenewableSourcesUsageScore.py:49-66](), [grid2op/Reward/_newRenewableSourcesUsageScore.py:77-83]()

## Integration with Environment

The alert and reward systems integrate deeply with the Grid2Op environment through observation spaces, action spaces, and parameter configuration.

### Alert System Environment Integration

| Environment Component | Alert Integration | Code Reference |
|----------------------|-------------------|----------------|
| **Action Space** | `raise_alert` attribute for line alerts | `ActionIDF2023.authorized_keys` |
| **Observation Space** | Alert status and timing attributes | `CompleteObservation.attr_list_vect` |
| **Parameters** | `ALERT_TIME_WINDOW` configuration | `difficulty_levels.json` |
| **Opponent System** | Attack detection and timing | `AlertReward._update_attack()` |

### Alert-Related Observation Attributes

```mermaid
graph TB
    subgraph "Alert State Observations"
        ACTIVE_ALERT["active_alert: Current alerts"]
        ALERT_DURATION["alert_duration: Duration of active alerts"]
        TIME_SINCE_ALERT["time_since_last_alert: Time since last alert per line"]
        TOTAL_ALERTS["total_number_of_alert: Total alerts sent"]
    end
    
    subgraph "Attack State Observations"  
        TIME_SINCE_ATTACK["time_since_last_attack: Time since attack per line"]
        ATTACK_UNDER_ALERT["attack_under_alert: Which attacked lines had alerts"]
        ALERT_USED["was_alert_used_after_attack: Alert usage in reward computation"]
    end
    
    subgraph "Environment State"
        CURRENT_STEP["current_step: Episode timestep"]
        OPPONENT_INFO["opponent_attack_line: Current attack info"]
        TIME_WINDOW_PARAM["ALERT_TIME_WINDOW: Parameter"]
    end
    
    CURRENT_STEP --> ACTIVE_ALERT
    OPPONENT_INFO --> TIME_SINCE_ATTACK
    TIME_WINDOW_PARAM --> ALERT_USED
    ACTIVE_ALERT --> ATTACK_UNDER_ALERT
```

Sources: [grid2op/Observation/completeObservation.py:125-137](), [grid2op/data_test/l2rpn_idf_2023_with_alert/difficulty_levels.json:17-34]()

The alert and reward systems provide Grid2Op with sophisticated evaluation mechanisms that go beyond simple operational metrics to include security awareness, renewable energy optimization, and competition-grade scoring. These systems enable realistic evaluation of power grid management strategies in complex, multi-objective scenarios.

---

# Page: Simulation Features

# Simulation Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [README.md](README.md)
- [_profiling/profiler_assessment.py](_profiling/profiler_assessment.py)
- [_profiling/profiler_gym_compat.py](_profiling/profiler_gym_compat.py)
- [_profiling/profiler_train.py](_profiling/profiler_train.py)
- [_profiling/utils_benchmark.py](_profiling/utils_benchmark.py)
- [binder/environment.yml](binder/environment.yml)
- [getting_started/12_DetachmentOfLoadsAndGenerators.ipynb](getting_started/12_DetachmentOfLoadsAndGenerators.ipynb)
- [grid2op/Environment/_env_prev_state.py](grid2op/Environment/_env_prev_state.py)
- [grid2op/Environment/_obsEnv.py](grid2op/Environment/_obsEnv.py)
- [grid2op/Observation/observationSpace.py](grid2op/Observation/observationSpace.py)
- [grid2op/data/rte_case14_opponent/config.py](grid2op/data/rte_case14_opponent/config.py)
- [grid2op/data_test/5bus_example_forecasts/parameters.json](grid2op/data_test/5bus_example_forecasts/parameters.json)
- [grid2op/simulator/simulator.py](grid2op/simulator/simulator.py)
- [grid2op/tests/automatic_classes.py](grid2op/tests/automatic_classes.py)
- [grid2op/tests/test_detached_properly_updated.py](grid2op/tests/test_detached_properly_updated.py)
- [grid2op/tests/test_detached_simulate.py](grid2op/tests/test_detached_simulate.py)
- [grid2op/tests/test_gym_asynch_env.py](grid2op/tests/test_gym_asynch_env.py)
- [grid2op/tests/test_multi_steps_env.py](grid2op/tests/test_multi_steps_env.py)
- [grid2op/tests/test_multi_steps_forecasts.py](grid2op/tests/test_multi_steps_forecasts.py)
- [grid2op/tests/test_no_backend_copy.py](grid2op/tests/test_no_backend_copy.py)
- [grid2op/tests/test_simulate_disco_load.py](grid2op/tests/test_simulate_disco_load.py)
- [grid2op/tests/test_simulator.py](grid2op/tests/test_simulator.py)

</details>



This document covers Grid2Op's advanced simulation capabilities including forecasting, state prediction, and the standalone `Simulator` class. These features enable agents to predict future grid states and evaluate potential actions before executing them.

For basic action simulation within environments, see [Actions and Observations](#3.2). For multi-environment training scenarios, see [Multi-Environment Training](#4.3).

## Purpose and Scope

Grid2Op provides several simulation features that allow agents to:
- Simulate actions from current observations to predict outcomes (`obs.simulate()`)
- Perform multi-step ahead forecasting with configurable time horizons
- Chain multiple simulations together for complex scenario planning
- Use standalone simulators for advanced prediction workflows
- Access dedicated forecast environments for specialized use cases

## Basic Simulation

The primary simulation feature is the `simulate()` method available on all observations, which allows agents to test actions without affecting the main environment state.

```mermaid
graph TB
    subgraph "Basic Simulation Flow"
        OBS["BaseObservation"]
        ACT["BaseAction"]
        SIM_METHOD["obs.simulate(action)"]
        OBSENV["_ObsEnv<br/>(Internal Forecast Environment)"]
        RESULT["Simulated Observation<br/>Reward, Done, Info"]
    end
    
    OBS --> SIM_METHOD
    ACT --> SIM_METHOD
    SIM_METHOD --> OBSENV
    OBSENV --> RESULT
    
    subgraph "Backend Copying"
        MAIN_BACKEND["Main Environment Backend"]
        COPY_BACKEND["Copied Backend for Simulation"]
        MAIN_BACKEND -.-> COPY_BACKEND
    end
    
    OBSENV --> COPY_BACKEND
```

**Basic Simulation Architecture**

The simulation mechanism creates an isolated copy of the environment state to test actions:

- **ObservationSpace**: Manages simulation infrastructure via `obs_env` attribute
- **_ObsEnv**: Internal environment class that handles actual simulation execution  
- **Backend Copying**: Ensures simulations don't affect the main environment state
- **Forecast Data**: Uses chronics data to provide realistic future conditions

Sources: [grid2op/Observation/observationSpace.py:453-500](), [grid2op/Environment/_obsEnv.py:31-46]()

## Multi-Step Forecasting

Grid2Op supports forecasting multiple time steps ahead by specifying a `time_step` parameter in the `simulate()` method:

```mermaid
graph LR
    subgraph "Multi-Step Forecasting"
        T0["Current State<br/>t=0"]
        T1["Forecast State<br/>t+1"]
        T2["Forecast State<br/>t+2"]
        TN["Forecast State<br/>t+n"]
    end
    
    T0 -->|"simulate(action, time_step=1)"| T1
    T0 -->|"simulate(action, time_step=2)"| T2  
    T0 -->|"simulate(action, time_step=n)"| TN
    
    subgraph "Forecast Data Management"
        CHRONICS["ChronicsHandler<br/>Time Series Data"]
        FORECAST_INJ["Forecasted Injections<br/>Load/Generation"]
        MAINTENANCE["Maintenance Schedule"]
        COOLDOWNS["Cooldown States"]
    end
    
    CHRONICS --> FORECAST_INJ
    CHRONICS --> MAINTENANCE
    T1 --> COOLDOWNS
    T2 --> COOLDOWNS
    TN --> COOLDOWNS
```

**Multi-Step Forecasting Components**

Multi-step forecasting automatically handles time-dependent grid phenomena:

| Component | Description | Implementation |
|-----------|-------------|----------------|
| **Cooldown Evolution** | Line/substation cooldowns decrease over time | [grid2op/tests/test_multi_steps_forecasts.py:130-155]() |
| **Maintenance Progression** | Scheduled maintenance events are applied | [grid2op/tests/test_multi_steps_forecasts.py:167-238]() |
| **Injection Updates** | Load and generation forecasts from chronics | [grid2op/Environment/_obsEnv.py:398-427]() |
| **Topology Persistence** | Grid topology changes persist across steps | [grid2op/tests/test_multi_steps_forecasts.py:282-312]() |

Sources: [grid2op/tests/test_multi_steps_forecasts.py:24-76](), [grid2op/Environment/_obsEnv.py:324-427]()

## Advanced Simulation with Simulator Class

The `Simulator` class provides a more powerful simulation interface that supports chaining predictions and advanced state management:

```mermaid
graph TB
    subgraph "Simulator Architecture"
        SIM_CLASS["Simulator"]
        BACKEND_COPY["Backend Copy"]
        CURRENT_OBS["current_obs"]
        PREDICT_METHOD["predict()"]
    end
    
    subgraph "Simulator Operations"
        SET_STATE["set_state()"]
        PREDICT_CHAIN["Chained Predictions"]
        COPY_SIM["copy()"]
        CHANGE_BACKEND["change_backend()"]
    end
    
    subgraph "State Management"
        GEN_SETPOINTS["Generator Setpoints"]
        LOAD_VALUES["Load Values"]
        TOPOLOGY["Grid Topology"]
        REDISPATCH["Redispatch Actions"]
        STORAGE["Storage Operations"]
        CURTAILMENT["Curtailment Actions"]
    end
    
    SIM_CLASS --> BACKEND_COPY
    SIM_CLASS --> CURRENT_OBS
    SIM_CLASS --> PREDICT_METHOD
    
    SET_STATE --> SIM_CLASS
    PREDICT_CHAIN --> PREDICT_METHOD
    COPY_SIM --> SIM_CLASS
    CHANGE_BACKEND --> BACKEND_COPY
    
    PREDICT_METHOD --> GEN_SETPOINTS
    PREDICT_METHOD --> LOAD_VALUES
    PREDICT_METHOD --> TOPOLOGY
    PREDICT_METHOD --> REDISPATCH
    PREDICT_METHOD --> STORAGE
    PREDICT_METHOD --> CURTAILMENT
```

**Simulator Class Features**

The `Simulator` class offers advanced capabilities beyond basic observation simulation:

- **Chained Predictions**: `simulator.predict(action1).predict(action2)` for multi-action scenarios
- **Stateless Operation**: No time progression, cooldowns, or automatic disconnections
- **Custom Injection**: Specify new load/generation values independently of chronics
- **Backend Flexibility**: Change solver types during simulation
- **Complex Actions**: Handles redispatch, storage, and curtailment with economic dispatch

Example workflow:
```python
simulator = obs.get_simulator()
result1 = simulator.predict(action1)
result2 = result1.predict(action2, new_load_p=modified_loads)
```

Sources: [grid2op/simulator/simulator.py:29-43](), [grid2op/simulator/simulator.py:507-567]()

## Forecast Environments

For advanced use cases, Grid2Op provides access to dedicated forecast environments that maintain full environment functionality:

```mermaid
graph TB
    subgraph "Forecast Environment Access"
        OBS["BaseObservation"]
        GET_FORECAST["obs.get_forecast_env()"]
        FORECAST_ENV["ForecastEnv<br/>(Full Environment Copy)"]
        ENV_METHODS["Standard Environment Methods<br/>step(), reset(), etc."]
    end
    
    subgraph "Forecast Environment Features"
        TIME_SYNC["Time Synchronization"]
        COOLDOWN_MGMT["Cooldown Management"]
        MAINTENANCE_SCHED["Maintenance Scheduling"]
        STATE_PERSIST["State Persistence"]
    end
    
    subgraph "Use Cases"
        COMPLEX_SIM["Complex Multi-Step Simulations"]
        AGENT_TESTING["Agent Testing in Forecast Conditions"]
        SCENARIO_PLANNING["Scenario Planning"]
        ROLLOUT_SIM["Rollout Simulations"]
    end
    
    OBS --> GET_FORECAST
    GET_FORECAST --> FORECAST_ENV
    FORECAST_ENV --> ENV_METHODS
    
    FORECAST_ENV --> TIME_SYNC
    FORECAST_ENV --> COOLDOWN_MGMT
    FORECAST_ENV --> MAINTENANCE_SCHED
    FORECAST_ENV --> STATE_PERSIST
    
    FORECAST_ENV --> COMPLEX_SIM
    FORECAST_ENV --> AGENT_TESTING
    FORECAST_ENV --> SCENARIO_PLANNING
    FORECAST_ENV --> ROLLOUT_SIM
```

**Forecast Environment Capabilities**

Forecast environments provide full environment functionality with time-accurate state evolution:

| Feature | Description | Implementation Details |
|---------|-------------|----------------------|
| **State Inheritance** | Inherits current grid state and parameters | [grid2op/tests/test_multi_steps_env.py:54-82]() |
| **Time Progression** | Handles cooldowns and maintenance realistically | [grid2op/tests/test_multi_steps_env.py:87-109]() |
| **Action Validation** | Enforces same rules as main environment | [grid2op/tests/test_multi_steps_env.py:160-195]() |
| **Chronics Integration** | Uses forecast data for realistic conditions | [grid2op/Environment/_obsEnv.py:324-427]() |

Sources: [grid2op/tests/test_multi_steps_env.py:23-82](), [grid2op/tests/test_multi_steps_forecasts.py:241-312]()

## Implementation Architecture

The simulation system is built on a layered architecture that separates concerns and enables different simulation modes:

```mermaid
graph TB
    subgraph "Simulation Layer Architecture"
        APP_LAYER["Application Layer<br/>Agent Simulation Logic"]
        SIM_API["Simulation API<br/>obs.simulate(), Simulator.predict()"]
        CORE_SIM["Core Simulation Engine<br/>ObservationSpace, _ObsEnv"]
        BACKEND_LAYER["Backend Layer<br/>PowerFlow Computation"]
        DATA_LAYER["Data Layer<br/>Chronics, Forecasts"]
    end
    
    subgraph "Key Components"
        OBS_SPACE["ObservationSpace<br/>observationSpace.py"]
        OBS_ENV["_ObsEnv<br/>_obsEnv.py"]
        SIMULATOR["Simulator<br/>simulator.py"]
        CHRONICS_HANDLER["ChronicsHandler<br/>Time Series Management"]
        BACKEND_MGMT["Backend Management<br/>Copying & State Updates"]
    end
    
    APP_LAYER --> SIM_API
    SIM_API --> CORE_SIM
    CORE_SIM --> BACKEND_LAYER
    BACKEND_LAYER --> DATA_LAYER
    
    OBS_SPACE --> CORE_SIM
    OBS_ENV --> CORE_SIM
    SIMULATOR --> SIM_API
    CHRONICS_HANDLER --> DATA_LAYER
    BACKEND_MGMT --> BACKEND_LAYER
```

**Simulation System Components**

The simulation architecture provides multiple interfaces while maintaining consistent underlying mechanics:

- **ObservationSpace**: Manages simulation infrastructure and backend copying [grid2op/Observation/observationSpace.py:62-136]()
- **_ObsEnv**: Internal environment for forecast execution [grid2op/Environment/_obsEnv.py:47-135]()
- **Simulator**: Standalone simulation class for advanced use cases [grid2op/simulator/simulator.py:44-92]()
- **Backend Copying**: Ensures simulation isolation through `copy_public()` [grid2op/Observation/observationSpace.py:244-262]()
- **Chronics Integration**: Provides forecast data for realistic simulations [grid2op/Environment/_obsEnv.py:395-427]()

Sources: [grid2op/Observation/observationSpace.py:22-60](), [grid2op/Environment/_obsEnv.py:31-100](), [grid2op/simulator/simulator.py:29-92]()

---

# Page: Visualization and Analysis

# Visualization and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [getting_started/test_episodereplay.py](getting_started/test_episodereplay.py)
- [grid2op/Episode/EpisodeReplay.py](grid2op/Episode/EpisodeReplay.py)
- [grid2op/Plot/BasePlot.py](grid2op/Plot/BasePlot.py)
- [grid2op/Plot/EpisodeReplay.py](grid2op/Plot/EpisodeReplay.py)
- [grid2op/Plot/PlotMatplotlib.py](grid2op/Plot/PlotMatplotlib.py)
- [grid2op/Plot/PlotPlotly.py](grid2op/Plot/PlotPlotly.py)
- [grid2op/Plot/PlotPyGame.py](grid2op/Plot/PlotPyGame.py)
- [grid2op/Plot/Plotting.py](grid2op/Plot/Plotting.py)
- [grid2op/Plot/__init__.py](grid2op/Plot/__init__.py)
- [grid2op/PlotGrid/BasePlot.py](grid2op/PlotGrid/BasePlot.py)
- [grid2op/PlotGrid/LayoutUtil.py](grid2op/PlotGrid/LayoutUtil.py)
- [grid2op/PlotGrid/PlotMatplot.py](grid2op/PlotGrid/PlotMatplot.py)
- [grid2op/PlotGrid/PlotPlotly.py](grid2op/PlotGrid/PlotPlotly.py)
- [grid2op/PlotGrid/PlotUtil.py](grid2op/PlotGrid/PlotUtil.py)
- [grid2op/tests/BaseRedispTest.py](grid2op/tests/BaseRedispTest.py)
- [grid2op/tests/test_RedispatchEnv.py](grid2op/tests/test_RedispatchEnv.py)

</details>



This page covers Grid2Op's visualization and analysis capabilities, which provide tools for displaying power grid states, analyzing agent performance, and creating visual representations of simulation episodes. The system offers both static plotting of grid observations and dynamic episode replay functionality with video export capabilities.

For information about episode data storage and management, see [Episode Management](#4.2).

## System Overview

Grid2Op's visualization system is built around two main components: the modern **PlotGrid** module for static grid visualization, and the **EpisodeReplay** system for dynamic episode analysis. The PlotGrid module provides flexible plotting backends (matplotlib and plotly) with customizable display options, while EpisodeReplay enables frame-by-frame episode visualization with video export.

### Visualization Architecture

```mermaid
graph TB
    subgraph "Visualization Layer"
        PLOTMATPLOT["PlotMatplot<br/>matplotlib backend"]
        PLOTPLOTLY["PlotPlotly<br/>plotly backend"]
        EPISODEREPLAY["EpisodeReplay<br/>episode visualization"]
    end
    
    subgraph "Core Plotting System"
        BASEPLOT["BasePlot<br/>abstract interface"]
        PLOTUTIL["PlotUtil<br/>geometric utilities"]
        LAYOUTUTIL["LayoutUtil<br/>layout computation"]
    end
    
    subgraph "Data Sources"
        OBSERVATION["BaseObservation<br/>grid state"]
        EPISODEDATA["EpisodeData<br/>episode records"]
        OBSSPACE["ObservationSpace<br/>grid metadata"]
    end
    
    subgraph "Output Formats"
        MATPLOTLIB["matplotlib.figure.Figure"]
        PLOTLYOBJ["plotly.graph_objects.Figure"]
        NUMPY["numpy arrays"]
        GIFVIDEO["GIF/Video files"]
    end
    
    BASEPLOT --> PLOTMATPLOT
    BASEPLOT --> PLOTPLOTLY
    PLOTUTIL --> BASEPLOT
    LAYOUTUTIL --> BASEPLOT
    
    OBSERVATION --> PLOTMATPLOT
    OBSERVATION --> PLOTPLOTLY
    OBSSPACE --> BASEPLOT
    
    EPISODEDATA --> EPISODEREPLAY
    PLOTMATPLOT --> EPISODEREPLAY
    
    PLOTMATPLOT --> MATPLOTLIB
    PLOTMATPLOT --> NUMPY
    PLOTPLOTLY --> PLOTLYOBJ
    EPISODEREPLAY --> GIFVIDEO
```

Sources: [grid2op/PlotGrid/BasePlot.py:22-45](), [grid2op/PlotGrid/PlotMatplot.py:70-152](), [grid2op/Episode/EpisodeReplay.py:20-56]()

## PlotGrid Module

The PlotGrid module provides the core visualization infrastructure through an abstract base class and concrete implementations for different plotting backends.

### BasePlot Abstract Interface

The `BasePlot` class defines the common interface and core functionality for all plotting implementations:

| Method | Purpose | Parameters |
|--------|---------|------------|
| `plot_obs()` | Plot grid observation with data | `observation`, `line_info`, `load_info`, `gen_info` |
| `plot_info()` | Plot custom data on grid | `line_values`, `load_values`, `gen_values` |
| `plot_layout()` | Plot grid layout without data | None |

The plotting process follows a consistent pattern across implementations:

```mermaid
graph LR
    INPUT["Grid Observation"] --> LAYOUT["Compute Layout"]
    LAYOUT --> ELEMENTS["Draw Grid Elements"]
    ELEMENTS --> LEGEND["Add Legend"]
    LEGEND --> OUTPUT["Return Figure"]
    
    subgraph "Grid Elements"
        SUBS["draw_substation()"]
        LINES["draw_powerline()"]
        LOADS["draw_load()"]
        GENS["draw_gen()"]
        STORAGE["draw_storage()"]
    end
```

Sources: [grid2op/PlotGrid/BasePlot.py:83-156](), [grid2op/PlotGrid/BasePlot.py:512-697]()

### PlotMatplot Implementation

`PlotMatplot` provides matplotlib-based plotting with extensive customization options:

**Key Features:**
- **Substations**: Drawn as circles with configurable radius and colors
- **Power Lines**: Colored by thermal loading (`rho`) with flow direction arrows
- **Loads/Generators**: Polygon shapes with customizable resolution and colors
- **Buses**: Small circles indicating connection status (bus 1/2 or disconnected)

**Color Palette System:**
```mermaid
graph TB
    ASSIGN["assign_line_palette()"] --> COLORS["Color Scheme Array"]
    ASSIGN_GEN["assign_gen_palette()"] --> GEN_COLORS["Generator Colors"]
    
    COLORS --> LINE_DRAW["Line Drawing"]
    GEN_COLORS --> GEN_DRAW["Generator Drawing"]
    
    RESTORE_LINE["restore_line_palette()"] --> COLORS
    RESTORE_GEN["restore_gen_palette()"] --> GEN_COLORS
```

**Configuration Parameters:**

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `width`, `height` | 1280, 720 | Figure dimensions in pixels |
| `sub_radius` | 15 | Substation circle radius |
| `load_radius`, `gen_radius` | 8 | Load and generator shape size |
| `line_color_scheme` | ["blue", "orange", "red"] | Power line color progression |

Sources: [grid2op/PlotGrid/PlotMatplot.py:154-246](), [grid2op/PlotGrid/PlotMatplot.py:725-767](), [grid2op/PlotGrid/PlotMatplot.py:768-828]()

### Layout Computation

The `LayoutUtil` module computes optimal positioning for grid elements using NetworkX graph algorithms:

```mermaid
graph TB
    OBSSPACE["ObservationSpace"] --> GRAPH["NetworkX Graph"]
    GRAPH --> ALGO["Graph Layout Algorithm"]
    ALGO --> POSITIONS["Element Positions"]
    
    subgraph "Layout Algorithms"
        KAMADA["kamada_kawai_layout<br/>force-directed"]
        SPRING["spring_layout<br/>physics-based"]
    end
    
    subgraph "Position Types"
        SUB_POS["Substation Positions"]
        LOAD_POS["Load Positions"]
        GEN_POS["Generator Positions"]
        STOR_POS["Storage Positions"]
    end
    
    ALGO --> KAMADA
    ALGO --> SPRING
    POSITIONS --> SUB_POS
    POSITIONS --> LOAD_POS
    POSITIONS --> GEN_POS
    POSITIONS --> STOR_POS
```

The `layout_obs_sub_load_and_gen()` function is the primary entry point for layout computation, handling both automatic layout generation and refinement of existing layouts.

Sources: [grid2op/PlotGrid/LayoutUtil.py:56-111](), [grid2op/PlotGrid/LayoutUtil.py:152-190]()

## Information Display System

Grid2Op supports displaying various types of information on grid elements:

### Line Information Types
- **`rho`**: Thermal loading percentage (default)
- **`a`**: Current flow in amperes  
- **`p`**: Active power flow in MW
- **`v`**: Voltage magnitude in kV

### Load/Generator Information Types
- **`p`**: Active power in MW
- **`v`**: Voltage magnitude in kV

### Usage Example Pattern

```python
# Basic observation plotting
plot_helper = PlotMatplot(env.observation_space)
fig = plot_helper.plot_obs(obs, line_info="rho", load_info="p")

# Custom data projection
thermal_limits = env.get_thermal_limit()
fig = plot_helper.plot_info(line_values=thermal_limits, line_unit="A")
```

Sources: [grid2op/PlotGrid/BasePlot.py:708-856](), [grid2op/PlotGrid/BasePlot.py:62-66]()

## Episode Replay System

The `EpisodeReplay` class provides dynamic visualization of complete episodes with video export capabilities.

### Episode Replay Architecture

```mermaid
graph TB
    EPISODE_DATA["EpisodeData.from_disk()"] --> OBSERVATIONS["Observation Sequence"]
    OBSERVATIONS --> PLOT_RUNNER["PlotMatplot Instance"]
    PLOT_RUNNER --> FRAMES["Frame Generation"]
    FRAMES --> EXPORT["Video Export"]
    
    subgraph "Frame Processing"
        OBS_RENDER["plot_obs()"]
        NUMPY_CONVERT["convert_figure_to_numpy_HWC()"]
        TIMING["FPS Control"]
    end
    
    subgraph "Export Formats"
        GIF["GIF Files"]
        MP4["MP4 Videos"]
        PNG_SEQ["PNG Sequences"]
    end
    
    FRAMES --> OBS_RENDER
    OBS_RENDER --> NUMPY_CONVERT
    NUMPY_CONVERT --> TIMING
    
    EXPORT --> GIF
    EXPORT --> MP4
    EXPORT --> PNG_SEQ
```

### Key Methods

| Method | Purpose | Key Parameters |
|--------|---------|----------------|
| `replay_episode()` | Main replay function | `episode_id`, `fps`, `gif_name`, `display` |
| Frame control | Segment selection | `start_step`, `end_step` |
| Information display | Customizable data | `line_info`, `load_info`, `gen_info` |

**Video Export Process:**
1. Load episode data from disk using `EpisodeData.from_disk()`
2. Create `PlotMatplot` instance with specified dimensions
3. Iterate through observations, rendering each frame
4. Convert matplotlib figures to numpy arrays via `convert_figure_to_numpy_HWC()`
5. Export frame sequence using `imageio.mimwrite()`

Sources: [grid2op/Episode/EpisodeReplay.py:67-117](), [grid2op/Episode/EpisodeReplay.py:144-210]()

### Video Export Dependencies

The episode replay system requires additional dependencies for video generation:

- **`imageio`**: Core video writing functionality
- **`pygifsicle`**: GIF optimization (optional, reduces file size ~3x)

```python
# Usage example
episode_replay = EpisodeReplay(agent_path="logs/")
episode_replay.replay_episode(
    episode_id="000", 
    fps=2.0,
    gif_name="episode_visualization",
    start_step=0,
    end_step=100
)
```

Sources: [grid2op/Episode/EpisodeReplay.py:188-210](), [grid2op/Episode/EpisodeReplay.py:212-237]()

## Integration with Analysis Workflows

The visualization system integrates with Grid2Op's broader analysis capabilities:

### Runner Integration
Episodes generated by the `Runner` system can be directly visualized:

```mermaid
graph LR
    RUNNER["Runner.run()"] --> EPISODE_SAVE["Episode Storage"]
    EPISODE_SAVE --> EPISODE_REPLAY["EpisodeReplay"]
    EPISODE_REPLAY --> VIDEO_OUTPUT["Video Analysis"]
    
    RUNNER --> REAL_TIME["Real-time Plotting"]
    REAL_TIME --> PLOT_OBS["plot_obs()"]
```

### Performance Analysis
The visualization system supports comparative analysis through:
- **Multi-episode comparison**: Visualizing different agent strategies
- **Temporal analysis**: Tracking grid state evolution over time  
- **Statistical overlay**: Projecting computed metrics onto grid topology

Sources: [grid2op/Episode/EpisodeReplay.py:20-43](), [getting_started/test_episodereplay.py:32-43]()

---

# Page: Configuration and Parameters

# Configuration and Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [grid2op/Agent/agentWithConverter.py](grid2op/Agent/agentWithConverter.py)
- [grid2op/Agent/deltaRedispatchRandomAgent.py](grid2op/Agent/deltaRedispatchRandomAgent.py)
- [grid2op/Agent/doNothing.py](grid2op/Agent/doNothing.py)
- [grid2op/Agent/fromActionsListAgent.py](grid2op/Agent/fromActionsListAgent.py)
- [grid2op/Agent/mlAgent.py](grid2op/Agent/mlAgent.py)
- [grid2op/Agent/oneChangeThenNothing.py](grid2op/Agent/oneChangeThenNothing.py)
- [grid2op/Parameters.py](grid2op/Parameters.py)
- [grid2op/tests/test_AgentsFast.py](grid2op/tests/test_AgentsFast.py)
- [grid2op/tests/test_ObservationHazard_Maintenance.py](grid2op/tests/test_ObservationHazard_Maintenance.py)
- [grid2op/tests/test_RunnerFast.py](grid2op/tests/test_RunnerFast.py)
- [grid2op/tests/test_action_set_orig_state.py](grid2op/tests/test_action_set_orig_state.py)
- [grid2op/tests/test_action_set_orig_state_options.py](grid2op/tests/test_action_set_orig_state_options.py)
- [grid2op/tests/test_issue_396.py](grid2op/tests/test_issue_396.py)
- [grid2op/tests/test_soft_overflow_threshold.py](grid2op/tests/test_soft_overflow_threshold.py)
- [grid2op/typing_variables.py](grid2op/typing_variables.py)

</details>



This page covers Grid2Op's configuration and parameter system, which controls the behavior of power grid simulations and environments. The primary focus is on the `Parameters` class that defines game rules and simulation settings, as well as the typing system that ensures type safety across the codebase.

For information about environment creation and management, see [Environment Creation and Management](#3.1). For details about the core simulation loop, see [Core Environment System](#3).

## Overview

Grid2Op's configuration system centers around the `Parameters` class, which defines how the power grid simulation behaves. These parameters control critical aspects like thermal protection, action limitations, storage behavior, and simulation modes. The system also includes comprehensive type definitions to ensure proper data handling across all components.

The configuration system serves several key purposes:
- **Safety Controls**: Define when and how power lines are automatically disconnected due to overloads
- **Action Constraints**: Limit what actions agents can perform to maintain realistic operation
- **Simulation Modes**: Control whether to use AC or DC power flow approximations
- **Storage Behavior**: Configure initial conditions and loss characteristics for energy storage
- **Alert Systems**: Set timing parameters for alarms and security monitoring

## Parameters Class Architecture

```mermaid
graph TB
    subgraph "Parameter Categories"
        SAFETY["Safety & Protection<br/>• NO_OVERFLOW_DISCONNECTION<br/>• HARD_OVERFLOW_THRESHOLD<br/>• SOFT_OVERFLOW_THRESHOLD<br/>• NB_TIMESTEP_OVERFLOW_ALLOWED"]
        
        LIMITS["Action Limitations<br/>• MAX_SUB_CHANGED<br/>• MAX_LINE_STATUS_CHANGED<br/>• NB_TIMESTEP_COOLDOWN_LINE<br/>• NB_TIMESTEP_COOLDOWN_SUB"]
        
        SIMULATION["Simulation Control<br/>• ENV_DC<br/>• FORECAST_DC<br/>• ENV_DOES_REDISPATCHING<br/>• STOP_EP_IF_GEN_BREAK_CONSTRAINTS"]
        
        STORAGE["Storage Management<br/>• INIT_STORAGE_CAPACITY<br/>• ACTIVATE_STORAGE_LOSS<br/>• LIMIT_INFEASIBLE_CURTAILMENT_STORAGE_ACTION"]
        
        MONITORING["Alert & Monitoring<br/>• ALARM_BEST_TIME<br/>• ALARM_WINDOW_SIZE<br/>• ALERT_TIME_WINDOW<br/>• MAX_SIMULATE_PER_STEP"]
    end
    
    subgraph "Configuration Sources"
        JSON["JSON Files"]
        DICT["Python Dictionaries"]
        DEFAULT["Default Values"]
    end
    
    subgraph "Core Class"
        PARAMS["Parameters Class<br/>grid2op/Parameters.py"]
    end
    
    subgraph "Usage Context"
        ENV["Environment"]
        BACKEND["Backend"]
        RULES["Rules Checker"]
        CHRONICS["Chronics Handler"]
    end
    
    JSON --> PARAMS
    DICT --> PARAMS
    DEFAULT --> PARAMS
    
    PARAMS --> SAFETY
    PARAMS --> LIMITS
    PARAMS --> SIMULATION
    PARAMS --> STORAGE
    PARAMS --> MONITORING
    
    PARAMS --> ENV
    PARAMS --> BACKEND
    PARAMS --> RULES
    PARAMS --> CHRONICS
```

The `Parameters` class provides a centralized configuration system with methods for loading, validation, and serialization.

Sources: [grid2op/Parameters.py:15-202]()

## Core Parameter Categories

### Safety and Protection Parameters

These parameters control the automatic protection systems that disconnect power lines during dangerous conditions:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `NO_OVERFLOW_DISCONNECTION` | bool | False | Disable automatic line disconnection on overflow |
| `HARD_OVERFLOW_THRESHOLD` | float | 2.0 | Immediate disconnection threshold (multiple of thermal limit) |
| `SOFT_OVERFLOW_THRESHOLD` | float | 1.0 | Delayed protection threshold (multiple of thermal limit) |
| `NB_TIMESTEP_OVERFLOW_ALLOWED` | int | 2 | Steps allowed above soft threshold before disconnection |
| `NB_TIMESTEP_RECONNECTION` | int | 10 | Forced disconnection duration in timesteps |

The soft overflow threshold mechanism allows for more realistic protection behavior where lines aren't immediately disconnected at 100% capacity but rather after sustained overloads.

Sources: [grid2op/Parameters.py:24-68](), [grid2op/tests/test_soft_overflow_threshold.py:15-266]()

### Action Limitation Parameters

These parameters constrain agent actions to maintain realistic operation:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `MAX_SUB_CHANGED` | int | 1 | Maximum substations modifiable per timestep |
| `MAX_LINE_STATUS_CHANGED` | int | 1 | Maximum line status changes per timestep |
| `NB_TIMESTEP_COOLDOWN_LINE` | int | 0 | Cooldown period after line status change |
| `NB_TIMESTEP_COOLDOWN_SUB` | int | 0 | Cooldown period after substation modification |

These limitations prevent unrealistic rapid-fire changes that would be impossible in real power system operation.

Sources: [grid2op/Parameters.py:39-51](), [grid2op/Parameters.py:80-86]()

### Simulation Control Parameters

Control the accuracy and behavior of power flow calculations:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `ENV_DC` | bool | False | Use DC approximation for environment power flow |
| `FORECAST_DC` | bool | False | Use DC approximation for forecast simulations (deprecated) |
| `ENV_DOES_REDISPATCHING` | bool | True | Environment handles redispatching vs backend |
| `STOP_EP_IF_GEN_BREAK_CONSTRAINTS` | bool | False | End episode on generator constraint violations |

The DC approximation trades accuracy for computational speed, useful for training phases or when high-speed simulation is required.

Sources: [grid2op/Parameters.py:69-201]()

## Configuration Loading and Validation

```mermaid
graph TD
    subgraph "Loading Sources"
        JSON_FILE["JSON File Path"]
        DICT_INPUT["Dictionary Input"]
        DEFAULT_VALS["Default Values"]
    end
    
    subgraph "Loading Methods"
        INIT_JSON["init_from_json()"]
        INIT_DICT["init_from_dict()"]
        CONSTRUCTOR["Parameters.__init__()"]
    end
    
    subgraph "Validation Process"
        TYPE_CHECK["Type Conversion<br/>dt_int, dt_float, dt_bool"]
        RANGE_CHECK["Range Validation<br/>check_valid()"]
        CONSISTENCY["Consistency Checks<br/>Threshold relationships"]
    end
    
    subgraph "Output"
        VALIDATED_PARAMS["Validated Parameters"]
        ERROR_HANDLING["Warning/Error Messages"]
    end
    
    JSON_FILE --> INIT_JSON
    DICT_INPUT --> INIT_DICT
    DEFAULT_VALS --> CONSTRUCTOR
    
    INIT_JSON --> TYPE_CHECK
    INIT_DICT --> TYPE_CHECK
    CONSTRUCTOR --> TYPE_CHECK
    
    TYPE_CHECK --> RANGE_CHECK
    RANGE_CHECK --> CONSISTENCY
    
    CONSISTENCY --> VALIDATED_PARAMS
    CONSISTENCY --> ERROR_HANDLING
```

The validation process ensures parameters are not only the correct type but also within valid ranges and maintain logical consistency.

Sources: [grid2op/Parameters.py:322-450](), [grid2op/Parameters.py:535-805]()

## Type System and Type Safety

Grid2Op includes comprehensive type definitions to ensure data integrity across the system:

### Core Type Definitions

```python
# Step information from env.step()
STEP_INFO_TYPING = Dict[Literal["disc_lines", "is_illegal", "is_ambiguous", ...], Any]

# Action dictionary representation
DICT_ACT_TYPING = Dict[Literal["set_line_status", "change_line_status", "set_bus", ...], Any]

# Reset options for env.reset()
RESET_OPTIONS_TYPING = Union[Dict[Literal["time serie id"], int], 
                            Dict[Literal["init state"], DICT_ACT_TYPING], ...]

# Grid object as dictionary
CLS_AS_DICT_TYPING = Dict[str, Union[int, str, np.ndarray, List[Union[int, str, float, bool]]]]
```

These type definitions provide IDE support, enable static type checking, and serve as documentation for expected data structures.

Sources: [grid2op/typing_variables.py:14-73]()

### Integration with Environment System

The configuration system integrates deeply with Grid2Op's core components:

```mermaid
graph LR
    subgraph "Parameter Flow"
        PARAMS["Parameters Instance"]
        ENV_INIT["Environment.__init__()"]
        ENV_RESET["Environment.reset()"]
        ENV_STEP["Environment.step()"]
    end
    
    subgraph "Affected Components"
        BACKEND["Backend Power Flow"]
        RULES["Rules Validation"]
        CHRONICS["Time Series Data"]
        REWARD["Reward Calculation"]
    end
    
    subgraph "Runtime Checks"
        OVERFLOW_CHECK["Overflow Detection"]
        ACTION_VALID["Action Validation"]
        COOLDOWN_TRACK["Cooldown Tracking"]
        SIMULATION_LIMIT["Simulation Limits"]
    end
    
    PARAMS --> ENV_INIT
    ENV_INIT --> ENV_RESET
    ENV_RESET --> ENV_STEP
    
    ENV_STEP --> BACKEND
    ENV_STEP --> RULES
    ENV_STEP --> CHRONICS
    ENV_STEP --> REWARD
    
    PARAMS --> OVERFLOW_CHECK
    PARAMS --> ACTION_VALID
    PARAMS --> COOLDOWN_TRACK
    PARAMS --> SIMULATION_LIMIT
```

Parameters influence every aspect of simulation behavior, from basic power flow calculations to complex protection system logic.

Sources: [grid2op/tests/test_ObservationHazard_Maintenance.py:117-135](), [grid2op/tests/test_AgentsFast.py:42-46]()

## Parameter Serialization and Persistence

The Parameters class provides comprehensive serialization support:

### JSON Configuration Files
```python
# Load from JSON file
params = Parameters.from_json("config.json")

# Save to JSON format
params_dict = params.to_dict()
with open("config.json", "w") as f:
    json.dump(params_dict, f)
```

### Dictionary Operations
```python
# Initialize from dictionary
config_dict = {
    "NO_OVERFLOW_DISCONNECTION": True,
    "MAX_SUB_CHANGED": 2,
    "HARD_OVERFLOW_THRESHOLD": 1.5
}
params = Parameters()
params.init_from_dict(config_dict)

# Export to dictionary
serialized = params.to_dict()
```

The serialization system handles type conversion and provides backward compatibility for parameter name changes.

Sources: [grid2op/Parameters.py:452-533]()

## Advanced Configuration Features

### Deprecated Parameter Handling
The system gracefully handles deprecated parameters like `FORECAST_DC`, issuing warnings while maintaining backward compatibility:

```python
# Deprecated parameter usage triggers warning
if "FORECAST_DC" in dict_:
    warnings.warn("The FORECAST_DC attributes is deprecated...")
```

### Dynamic Parameter Updates
Parameters can be modified at runtime through environment methods, allowing for adaptive simulation behavior based on training progress or experimental requirements.

### Environment-Specific Overrides
Different environment instances can use different parameter sets, enabling comparative studies and specialized training scenarios.

Sources: [grid2op/Parameters.py:372-380](), [grid2op/tests/test_action_set_orig_state_options.py:24-95]()

## Integration with Testing Framework

The parameter system is extensively tested across various scenarios:

- **Overflow behavior testing** with different threshold combinations
- **Action limitation validation** ensuring constraints are properly enforced  
- **Serialization roundtrip testing** to verify data integrity
- **Environment integration testing** across multiple backends
- **Edge case handling** for invalid parameter combinations

These tests ensure the configuration system remains reliable as Grid2Op evolves and provide examples of proper parameter usage.

Sources: [grid2op/tests/test_soft_overflow_threshold.py:30-265](), [grid2op/tests/test_RunnerFast.py:25-52](), [grid2op/tests/test_action_set_orig_state.py:46-185]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [Dockerfile](Dockerfile)
- [MANIFEST.in](MANIFEST.in)
- [docs/conf.py](docs/conf.py)
- [grid2op/__init__.py](grid2op/__init__.py)
- [grid2op/tests/helper_list_test.py](grid2op/tests/helper_list_test.py)
- [grid2op/tests/test_BackendAction.py](grid2op/tests/test_BackendAction.py)
- [grid2op/tests/test_soft_overflows.py](grid2op/tests/test_soft_overflows.py)
- [setup.py](setup.py)
- [utils/make_release.py](utils/make_release.py)
- [utils/templateDockerFile](utils/templateDockerFile)
- [utils/templateDockerFile_light](utils/templateDockerFile_light)
- [utils/templateDockerFile_test](utils/templateDockerFile_test)

</details>



This page covers the development infrastructure, testing framework, and deployment processes for Grid2Op. It provides information for developers contributing to the codebase, maintainers managing releases, and users who need to understand the testing and build systems.

For information about the package structure and dependencies from a user perspective, see [Package Structure and Dependencies](#9.1). For details about the testing framework and how to run tests, see [Testing Framework](#9.2).

## Package Structure and Dependencies

Grid2Op is organized as a standard Python package with comprehensive dependency management and build configuration defined in `setup.py`. The package supports multiple installation modes through extras requirements.

### Core Dependencies

The package defines several categories of dependencies:

| Category | Purpose | Key Dependencies |
|----------|---------|------------------|
| `required` | Core functionality | `numpy`, `scipy`, `pandas`, `pandapower`, `tqdm`, `networkx` |
| `optional` | Enhanced features | `matplotlib`, `plotly`, `numba`, `lightsim2grid`, `gymnasium` |
| `test` | Testing infrastructure | `lightsim2grid`, `numba`, `gymnasium`, `nbconvert` |
| `docs` | Documentation generation | `sphinx`, `numpydoc`, `sphinx-rtd-theme` |
| `gym` | Legacy OpenAI Gym support | `gym>=0.17.2` |

The dependency management includes Python version-specific handling, particularly for Python 3.7 compatibility and Python 3.12 adjustments where certain packages may not be available.

### Console Scripts and Entry Points

Grid2Op provides several command-line utilities defined in the entry points:

```mermaid
graph TB
    subgraph "Console Scripts"
        MAIN["grid2op.main"]
        DOWNLOAD["grid2op.download"]
        REPLAY["grid2op.replay"]
        TESTINSTALL["grid2op.testinstall"]
    end
    
    subgraph "Command Line Module"
        CMDLINE["grid2op.command_line"]
    end
    
    MAIN --> CMDLINE
    DOWNLOAD --> CMDLINE
    REPLAY --> CMDLINE
    TESTINSTALL --> CMDLINE
```

### Test Suite Configuration

The package includes a custom test suite discovery mechanism that automatically finds and runs tests from the `grid2op/tests` directory using the pattern `test_*.py`.

Sources: [setup.py:15-18](), [setup.py:24-126]()

## Testing Framework

Grid2Op employs a comprehensive testing framework built on Python's `unittest` module with custom test discovery and execution patterns.

### Test Discovery and Execution

The testing system uses a custom test suite function that discovers tests from the `grid2op/tests` directory:

```mermaid
graph TB
    subgraph "Test Discovery"
        LOADER["unittest.TestLoader"]
        DISCOVER["discover('grid2op/tests', pattern='test_*.py')"]
        SUITE["test_suite"]
    end
    
    subgraph "Test Execution"
        SETUP["setUp()"]
        TEARDOWN["tearDown()"]
        TESTCASE["TestCase methods"]
    end
    
    LOADER --> DISCOVER
    DISCOVER --> SUITE
    SUITE --> SETUP
    SETUP --> TESTCASE
    TESTCASE --> TEARDOWN
```

### Test Patterns and Conventions

The codebase follows specific testing patterns, as demonstrated in test files:

**Backend Testing**: Tests like `TestXXXBus` provide comprehensive validation of backend implementations by comparing reference and test backends across multiple scenarios.

**Environment Testing**: Tests validate environment behavior through agent interactions, using both `DoNothingAgent` and `RandomAgent` for comprehensive coverage.

**Component Testing**: Individual components like `ValueStore` and `_BackendAction` have dedicated test classes that validate their core functionality.

### Test Environment Management

Test environments are created with specific configurations to ensure reproducible testing:

```python
# Pattern used in tests
with warnings.catch_warnings():
    warnings.filterwarnings("ignore")
    self.env = grid2op.make("test_environment", test=True, _add_to_name=type(self).__name__)
```

Sources: [setup.py:15-18](), [grid2op/tests/test_BackendAction.py:184-212](), [grid2op/tests/helper_list_test.py:1-19]()

## CI/CD Pipeline

Grid2Op uses GitHub Actions for continuous integration and deployment, with a comprehensive multi-platform build system.

### Build Matrix and Platforms

The CI pipeline supports multiple Python versions and operating systems:

```mermaid
graph TB
    subgraph "Build Matrix"
        LINUX["Linux (manylinux_2_28)"]
        MACOS["macOS (macos-latest)"]
        WINDOWS["Windows (windows-2019)"]
    end
    
    subgraph "Python Versions"
        PY38["Python 3.8"]
        PY39["Python 3.9"]
        PY310["Python 3.10"]
        PY311["Python 3.11"]
        PY312["Python 3.12"]
    end
    
    subgraph "Build Outputs"
        WHEEL["Wheel Packages"]
        SDIST["Source Distribution"]
        ARTIFACTS["Build Artifacts"]
    end
    
    LINUX --> PY38
    LINUX --> PY39
    LINUX --> PY310
    LINUX --> PY311
    LINUX --> PY312
    
    MACOS --> PY38
    MACOS --> PY39
    MACOS --> PY310
    MACOS --> PY311
    MACOS --> PY312
    
    WINDOWS --> PY38
    WINDOWS --> PY39
    WINDOWS --> PY310
    WINDOWS --> PY311
    WINDOWS --> PY312
    
    PY38 --> WHEEL
    PY39 --> WHEEL
    PY310 --> WHEEL
    PY311 --> WHEEL
    PY312 --> WHEEL
    
    WHEEL --> ARTIFACTS
    SDIST --> ARTIFACTS
```

### Build Process

The CI pipeline follows a structured build process:

1. **Source Checkout**: Uses `actions/checkout@v4` with submodule support
2. **Python Setup**: Configures Python environment for each version
3. **Dependency Installation**: Installs build dependencies (`pip`, `wheel`, `setuptools`)
4. **Package Building**: Executes `python setup.py bdist_wheel`
5. **Installation Testing**: Verifies the built package can be imported
6. **Artifact Collection**: Uploads wheels and source distributions

### Automatic Class Generation Testing

A specialized test job validates that Grid2Op's automatic class generation works across different platforms:

```mermaid
graph LR
    subgraph "Auto Class Test"
        CHECKOUT["Checkout Sources"]
        SETUP["Setup Python"]
        BUILD["Build Package"]
        INSTALL["Install Package"]
        TEST["Test Auto Generation"]
    end
    
    CHECKOUT --> SETUP
    SETUP --> BUILD
    BUILD --> INSTALL
    INSTALL --> TEST
```

This test runs `python -m unittest grid2op/tests/automatic_classes.py -f` to ensure the dynamic class generation system works properly.

Sources: [.github/workflows/main.yml:1-277]()

## Documentation System

Grid2Op uses Sphinx for documentation generation with a comprehensive configuration supporting multiple output formats and extensions.

### Sphinx Configuration

The documentation system is configured in `docs/conf.py` with the following key components:

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| Extensions | Feature support | `sphinx.ext.autodoc`, `sphinx.ext.napoleon`, `sphinx_rtd_theme` |
| Theme | Visual presentation | `sphinx_rtd_theme` with custom CSS |
| Auto-documentation | API reference | `autodocsumm` for module summaries |
| Math rendering | LaTeX support | `sphinx.ext.imgmath` |

### Documentation Build Process

```mermaid
graph TB
    subgraph "Documentation Sources"
        RST["RST Files"]
        DOCSTRINGS["Python Docstrings"]
        CONFIG["docs/conf.py"]
    end
    
    subgraph "Sphinx Processing"
        AUTODOC["sphinx.ext.autodoc"]
        NAPOLEON["sphinx.ext.napoleon"]
        THEME["sphinx_rtd_theme"]
    end
    
    subgraph "Output Formats"
        HTML["HTML Documentation"]
        PDF["PDF Documentation"]
    end
    
    RST --> AUTODOC
    DOCSTRINGS --> AUTODOC
    CONFIG --> AUTODOC
    AUTODOC --> NAPOLEON
    NAPOLEON --> THEME
    THEME --> HTML
    THEME --> PDF
```

### Version Management

Documentation versions are automatically managed through the configuration, with version numbers extracted from the main package and formatted appropriately for documentation display.

Sources: [docs/conf.py:1-89]()

## Release Management

Grid2Op includes sophisticated release management tools that automate version updates, Docker image creation, and release artifact generation.

### Version Update Process

The release process is managed by `utils/make_release.py`, which performs coordinated updates across multiple files:

```mermaid
graph TB
    subgraph "Version Update Targets"
        SETUP["setup.py"]
        INIT["grid2op/__init__.py"]
        DOCS["docs/conf.py"]
        DOCKER["Dockerfile"]
    end
    
    subgraph "Release Process"
        VALIDATE["Version Validation"]
        UPDATE["File Updates"]
        STAGE["Git Staging"]
        GENERATE["Test Data Generation"]
    end
    
    subgraph "Docker Images"
        STANDARD["Standard Image"]
        LIGHT["Light Image"]
        TEST["Test Image"]
    end
    
    VALIDATE --> UPDATE
    UPDATE --> SETUP
    UPDATE --> INIT
    UPDATE --> DOCS
    UPDATE --> DOCKER
    UPDATE --> STAGE
    STAGE --> GENERATE
    GENERATE --> STANDARD
    GENERATE --> LIGHT
    GENERATE --> TEST
```

### Docker Image Management

The system maintains multiple Docker image variants through template files:

| Template | Purpose | Features |
|----------|---------|----------|
| `templateDockerFile` | Standard release | Full installation with optional dependencies |
| `templateDockerFile_light` | Lightweight | Minimal installation |
| `templateDockerFile_test` | Development | Editable installation for testing |

### Release Validation

The release system includes comprehensive validation:

- **Version Format Validation**: Ensures semantic versioning compliance
- **Version Progression**: Prevents downgrade releases
- **Pre-release Detection**: Handles release candidates and development versions
- **Test Data Generation**: Creates compatibility test data for each release

### Automated Release Workflow

```mermaid
graph LR
    subgraph "Pre-Release Steps"
        VERSION["Version Input"]
        VALIDATE["Validation"]
        UPDATE["File Updates"]
    end
    
    subgraph "Release Actions"
        COMMIT["Git Commit"]
        TAG["Git Tag"]
        BUILD["Docker Build"]
        PUSH["Docker Push"]
    end
    
    VERSION --> VALIDATE
    VALIDATE --> UPDATE
    UPDATE --> COMMIT
    COMMIT --> TAG
    TAG --> BUILD
    BUILD --> PUSH
```

Sources: [utils/make_release.py:1-236](), [utils/templateDockerFile:1-44](), [utils/templateDockerFile_light:1-44](), [utils/templateDockerFile_test:1-40]()

## Development Tools and Utilities

Grid2Op provides several utilities to support development and testing workflows.

### Container Support

The project includes comprehensive Docker support for different development scenarios:

**Development Container**: Based on Python 3.8 with full development environment setup, including build tools and Git access.

**Testing Container**: Configured for running tests in isolated environments with all test dependencies.

**Production Container**: Optimized for deployment with minimal dependencies.

### Package Management

The package includes sophisticated dependency management with conditional requirements based on Python version and platform capabilities. The `MANIFEST.in` file controls package distribution, excluding test files and Python cache directories while including essential data files.

### Development Scripts

The `helper_list_test.py` utility provides test discovery and listing capabilities, allowing developers to enumerate available tests programmatically.

Sources: [Dockerfile:1-44](), [MANIFEST.in:1-6](), [grid2op/tests/helper_list_test.py:1-19]()

---

# Page: Package Structure and Dependencies

# Package Structure and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yml](.readthedocs.yml)
- [Dockerfile](Dockerfile)
- [MANIFEST.in](MANIFEST.in)
- [docs/conf.py](docs/conf.py)
- [grid2op/Download/__init__.py](grid2op/Download/__init__.py)
- [grid2op/Download/download.py](grid2op/Download/download.py)
- [grid2op/Episode/__init__.py](grid2op/Episode/__init__.py)
- [grid2op/PlotGrid/__init__.py](grid2op/PlotGrid/__init__.py)
- [grid2op/__init__.py](grid2op/__init__.py)
- [grid2op/command_line.py](grid2op/command_line.py)
- [grid2op/main.py](grid2op/main.py)
- [grid2op/tests/helper_list_test.py](grid2op/tests/helper_list_test.py)
- [setup.py](setup.py)
- [utils/make_release.py](utils/make_release.py)
- [utils/templateDockerFile](utils/templateDockerFile)
- [utils/templateDockerFile_light](utils/templateDockerFile_light)
- [utils/templateDockerFile_test](utils/templateDockerFile_test)

</details>



This document describes the Grid2Op package structure, dependency management, and build system configuration. It covers the organization of modules, required and optional dependencies, entry points, and distribution mechanisms.

For information about the testing infrastructure and CI/CD processes, see [Testing Framework](#9.2). For details about the core environment system architecture, see [Core Environment System](#3).

## Package Structure Overview

Grid2Op follows a hierarchical package structure with the main `grid2op` package containing specialized submodules for different aspects of power system simulation.

### Core Package Architecture

```mermaid
graph TD
    subgraph "grid2op Package Root"
        INIT["grid2op/__init__.py<br/>Main Package Exports"]
        MAKE["MakeEnv/<br/>Environment Factory"]
        ACTION["Action/<br/>Grid Modifications"]
        OBS["Observation/<br/>Grid State"]
        ENV["Environment/<br/>Core Simulation"]
        BACKEND["Backend/<br/>Power Flow Solvers"]
        CHRONICS["Chronics/<br/>Time Series Data"]
        RUNNER["Runner/<br/>Simulation Execution"]
        AGENT["Agent/<br/>Decision Making"]
        REWARD["Reward/<br/>Performance Evaluation"]
        RULES["Rules/<br/>Action Validation"]
        PARAMS["Parameters/<br/>Configuration"]
        EPISODE["Episode/<br/>Result Storage"]
        PLOT["PlotGrid/<br/>Visualization"]
        DOWNLOAD["Download/<br/>Dataset Management"]
        VOLTCTRL["VoltageController/<br/>Grid Control"]
        EXCEPTIONS["Exceptions/<br/>Error Handling"]
        UTILS["utils/<br/>Utility Functions"]
        TESTS["tests/<br/>Test Suite"]
        GYMCOMPAT["gym_compat/<br/>RL Integration"]
        SPACE["Space/<br/>Action/Observation Spaces"]
        CONVERTER["Converter/<br/>Data Transformation"]
        OPPONENT["Opponent/<br/>Adversarial Simulation"]
        ALERT["Alert/<br/>Security Monitoring"]
        SIMULATOR["Simulator/<br/>Forecasting"]
        TYPING["typing_variables/<br/>Type Definitions"]
        MULTIMIX["MakeEnv/MultiMixEnv/<br/>Multi-Environment"]
        CMDLINE["command_line.py<br/>CLI Entry Points"]
        MAIN["main.py<br/>Main CLI Logic"]
    end
    
    INIT --> MAKE
    INIT --> ACTION
    INIT --> OBS
    INIT --> ENV
    INIT --> BACKEND
    INIT --> CHRONICS
    INIT --> RUNNER
    INIT --> AGENT
    INIT --> REWARD
    INIT --> RULES
    INIT --> PARAMS
    INIT --> EPISODE
    INIT --> PLOT
    INIT --> DOWNLOAD
    INIT --> VOLTCTRL
    INIT --> EXCEPTIONS
    INIT --> UTILS
    INIT --> TESTS
    
    MAKE --> MULTIMIX
    ENV --> BACKEND
    ENV --> CHRONICS
    ENV --> ACTION
    ENV --> OBS
    ENV --> REWARD
    ENV --> RULES
    ENV --> PARAMS
    ENV --> OPPONENT
    ENV --> ALERT
    ENV --> SIMULATOR
    ENV --> VOLTCTRL
    
    GYMCOMPAT --> SPACE
    GYMCOMPAT --> CONVERTER
    
    RUNNER --> EPISODE
    RUNNER --> AGENT
    
    CMDLINE --> MAIN
    CMDLINE --> DOWNLOAD
```

Sources: [grid2op/__init__.py:16-45](), [setup.py:112]()

### Main Package Exports

The main package exports are defined in `grid2op/__init__.py` and include all major components:

```mermaid
graph LR
    subgraph "Public API (__all__)"
        CORE_CLASSES["Core Classes:<br/>Action, Agent, Backend<br/>Environment, Observation<br/>Parameters, Rules, Reward<br/>Runner, Episode"]
        VISUALIZATION["Visualization:<br/>Plot, PlotGrid"]
        UTILITIES["Utilities:<br/>Download, VoltageControler<br/>tests, main, command_line<br/>utils"]
        FACTORY_FUNCTIONS["Factory Functions:<br/>make(), update_env()<br/>list_available_*_env()<br/>get_current_local_dir()<br/>change_local_dir()"]
        OPTIONAL_COMPONENTS["Optional Components:<br/>create_test_suite"]
    end
    
    CORE_CLASSES --> FACTORY_FUNCTIONS
    UTILITIES --> FACTORY_FUNCTIONS
    VISUALIZATION --> FACTORY_FUNCTIONS
    FACTORY_FUNCTIONS --> OPTIONAL_COMPONENTS
```

Sources: [grid2op/__init__.py:16-45](), [grid2op/__init__.py:48-55](), [grid2op/__init__.py:57-62]()

## Dependency Management

Grid2Op uses a structured dependency system with required core dependencies and optional extras for enhanced functionality.

### Core Dependencies

The required dependencies provide the fundamental functionality for power system simulation:

| Dependency | Version Constraint | Purpose |
|------------|-------------------|---------|
| `numpy` | Latest | Numerical computations |
| `scipy` | `>=1.4.1` | Scientific computing |
| `pandas` | `>=1.0.3` | Data manipulation |
| `pandapower` | `>=2.2.2,<3` | Power flow computation |
| `tqdm` | `>=4.45.0` | Progress bars |
| `networkx` | `>=2.4` | Graph operations |
| `requests` | `>=2.23.0` | HTTP requests |
| `packaging` | Latest | Version handling |
| `typing_extensions` | Latest | Type hints |

Sources: [setup.py:24-36]()

### Optional Dependencies

Optional dependencies are organized into functional groups:

```mermaid
graph TD
    subgraph "Optional Dependency Groups"
        OPTIONAL["optional<br/>Enhanced Features"]
        GYM_OLD["gym<br/>Legacy OpenAI Gym"]
        GYMNASIUM["gymnasium<br/>Modern Gymnasium"]
        DOCS["docs<br/>Documentation"]
        API["api<br/>Web API"]
        PLOT["plot<br/>Visualization"]
        TEST["test<br/>Testing"]
        CHRONIX["chronix2grid<br/>Data Generation"]
    end
    
    OPTIONAL --> |"matplotlib, plotly<br/>seaborn, imageio<br/>numba, lightsim2grid"| PLOT
    OPTIONAL --> |"jupyter-client<br/>nbformat"| DOCS
    OPTIONAL --> |"psutil, pygifsicle"| TEST
    
    GYM_OLD --> |"gym>=0.17.2"| GYMNASIUM
    GYMNASIUM --> |"gymnasium"| TEST
    
    DOCS --> |"sphinx, numpydoc<br/>sphinx-rtd-theme"| OPTIONAL
    
    API --> |"flask, flask_wtf<br/>ujson"| OPTIONAL
    
    TEST --> |"lightsim2grid<br/>numba, nbconvert"| OPTIONAL
    
    CHRONIX --> |"ChroniX2Grid>=1.2.0.post1"| OPTIONAL
```

Sources: [setup.py:37-84]()

### Python Version Compatibility

Grid2Op handles different Python versions with conditional dependency requirements:

```mermaid
graph TB
    subgraph "Python Version Support"
        PY38["Python 3.8+<br/>Baseline Support"]
        PY37["Python 3.7<br/>Legacy Support"]
        PY312["Python 3.12<br/>Latest Support"]
    end
    
    PY37 --> |"typing_extensions<br/>importlib_metadata<br/>pandapower<2.12"| PY38
    PY38 --> |"Standard Dependencies"| PY312
    PY312 --> |"Excludes numba<br/>Excludes gym<br/>Excludes stable-baselines3"| PY38
```

Sources: [setup.py:90-104](), [setup.py:110]()

## Entry Points and Command Line Interface

Grid2Op provides several command-line entry points for different functionalities:

### Command Line Entry Points

```mermaid
graph LR
    subgraph "Console Scripts"
        MAIN_ENTRY["grid2op.main"]
        DOWNLOAD_ENTRY["grid2op.download"]
        REPLAY_ENTRY["grid2op.replay"]
        TEST_ENTRY["grid2op.testinstall"]
    end
    
    subgraph "Implementation Functions"
        MAIN_FUNC["command_line:main"]
        DOWNLOAD_FUNC["command_line:download"]
        REPLAY_FUNC["command_line:replay"]
        TEST_FUNC["command_line:testinstall"]
    end
    
    MAIN_ENTRY --> MAIN_FUNC
    DOWNLOAD_ENTRY --> DOWNLOAD_FUNC
    REPLAY_ENTRY --> REPLAY_FUNC
    TEST_ENTRY --> TEST_FUNC
```

Sources: [setup.py:117-124]()

### Command Line Implementation

The command line functionality is implemented through several modules:

```mermaid
graph TD
    subgraph "Command Line Architecture"
        CLI_MODULE["command_line.py<br/>Entry Point Router"]
        MAIN_MODULE["main.py<br/>Main CLI Logic"]
        DOWNLOAD_MODULE["Download/download.py<br/>Dataset Download"]
        REPLAY_MODULE["Episode/EpisodeReplay.py<br/>Episode Replay"]
        TEST_SUITE["Test Suite Runner"]
    end
    
    CLI_MODULE --> |"mainEntryPoint()"| MAIN_MODULE
    CLI_MODULE --> |"downloadEntryPoint()"| DOWNLOAD_MODULE
    CLI_MODULE --> |"replayEntryPoint()"| REPLAY_MODULE
    CLI_MODULE --> |"testinstall()"| TEST_SUITE
    
    MAIN_MODULE --> |"main_run()"| SIMULATION["Simulation Execution"]
    DOWNLOAD_MODULE --> |"main_download()"| DATASET["Dataset Management"]
    TEST_SUITE --> |"unittest.TestLoader()"| TESTS["Test Discovery"]
```

Sources: [grid2op/command_line.py:16-17](), [grid2op/command_line.py:41-46](), [grid2op/command_line.py:49-60](), [grid2op/command_line.py:62-100]()

## Build and Distribution System

Grid2Op uses setuptools for package building and distribution with specific configuration for different deployment scenarios.

### Package Configuration

```mermaid
graph TB
    subgraph "Setup Configuration"
        SETUPPY["setup.py<br/>Package Definition"]
        MANIFEST["MANIFEST.in<br/>File Inclusion"]
        DOCKERFILE["Dockerfile<br/>Container Build"]
        READTHEDOCS[".readthedocs.yml<br/>Documentation Build"]
    end
    
    subgraph "Build Artifacts"
        WHEEL["Python Wheel<br/>Distribution Package"]
        DOCKER_IMAGE["Docker Image<br/>Container Runtime"]
        DOCS_SITE["Documentation Site<br/>ReadTheDocs"]
    end
    
    SETUPPY --> |"setuptools.setup()"| WHEEL
    DOCKERFILE --> |"docker build"| DOCKER_IMAGE
    READTHEDOCS --> |"sphinx build"| DOCS_SITE
    MANIFEST --> |"include/exclude rules"| WHEEL
```

Sources: [setup.py:105-126](), [MANIFEST.in:1-6](), [Dockerfile:9-44](), [.readthedocs.yml:1-17]()

### Package Manifest

The `MANIFEST.in` file defines which files are included in the distribution package:

| Rule | Pattern | Purpose |
|------|---------|---------|
| `recursive-include` | `grid2op/data *.bz2 *.json *.zip` | Data files |
| `recursive-include` | `grid2op/data *.csv *.py *.info` | Configuration files |
| `global-exclude` | `*/__pycache__/*` | Exclude cache files |
| `global-exclude` | `*.pyc` | Exclude compiled Python |
| `global-exclude` | `grid2op/data_test/*` | Exclude test data |
| `global-exclude` | `grid2op/tests/*` | Exclude test suite |

Sources: [MANIFEST.in:1-6]()

## Development and Release Management

Grid2Op includes automated tooling for version management and release processes.

### Release Automation

```mermaid
graph TB
    subgraph "Release Process"
        RELEASE_SCRIPT["utils/make_release.py<br/>Version Update Script"]
        VERSION_FILES["Version Files:<br/>setup.py<br/>grid2op/__init__.py<br/>docs/conf.py<br/>Dockerfile"]
        DOCKER_TEMPLATES["Docker Templates:<br/>templateDockerFile<br/>templateDockerFile_test<br/>templateDockerFile_light"]
        GIT_OPERATIONS["Git Operations:<br/>Stage Changes<br/>Create Tags<br/>Push Changes"]
    end
    
    subgraph "Deployment Targets"
        PYPI["PyPI Package<br/>pip install"]
        DOCKER_HUB["Docker Hub<br/>Container Images"]
        GITHUB["GitHub Releases<br/>Source Code"]
    end
    
    RELEASE_SCRIPT --> VERSION_FILES
    RELEASE_SCRIPT --> DOCKER_TEMPLATES
    RELEASE_SCRIPT --> GIT_OPERATIONS
    
    VERSION_FILES --> PYPI
    DOCKER_TEMPLATES --> DOCKER_HUB
    GIT_OPERATIONS --> GITHUB
```

Sources: [utils/make_release.py:29-50](), [utils/make_release.py:96-177](), [utils/templateDockerFile:1-44](), [utils/templateDockerFile_test:1-40](), [utils/templateDockerFile_light:1-44]()

### Docker Deployment

Grid2Op provides multiple Docker image variants for different use cases:

| Image Type | Template | Purpose |
|------------|----------|---------|
| Production | `templateDockerFile` | Standard deployment |
| Development | `templateDockerFile_test` | Testing and development |
| Lightweight | `templateDockerFile_light` | Minimal deployment |

Sources: [utils/templateDockerFile:1-44](), [utils/templateDockerFile_test:1-40](), [utils/templateDockerFile_light:1-44]()

### Optional Module Loading

Several modules use conditional imports to handle optional dependencies gracefully:

```mermaid
graph LR
    subgraph "Optional Import Pattern"
        TRY_IMPORT["try:<br/>import module"]
        SUCCESS["Add to __all__"]
        FAIL["ImportError:<br/>Silent fail"]
    end
    
    subgraph "Examples"
        EPISODE_REPLAY["Episode/EpisodeReplay"]
        PLOT_MATPLOT["PlotGrid/PlotMatplot"]
        PLOT_PLOTLY["PlotGrid/PlotPlotly"]
        CREATE_TEST["_create_test_suite"]
    end
    
    TRY_IMPORT --> SUCCESS
    TRY_IMPORT --> FAIL
    
    EPISODE_REPLAY --> TRY_IMPORT
    PLOT_MATPLOT --> TRY_IMPORT
    PLOT_PLOTLY --> TRY_IMPORT
    CREATE_TEST --> TRY_IMPORT
```

Sources: [grid2op/Episode/__init__.py:7-12](), [grid2op/PlotGrid/__init__.py:21-32](), [grid2op/__init__.py:57-62]()

## Package Data and Resources

Grid2Op includes various data files and resources that are distributed with the package:

### Data Organization

```mermaid
graph TD
    subgraph "Data Directory Structure"
        DATA_ROOT["grid2op/data/<br/>Package Data"]
        CONFIG_FILES["Configuration Files:<br/>*.json, *.csv"]
        COMPRESSED_DATA["Compressed Data:<br/>*.bz2, *.zip"]
        GRID_DEFINITIONS["Grid Definitions:<br/>*.py files"]
        METADATA["Metadata:<br/>*.info files"]
        MULTIMIX_CONFIG[".multimix<br/>Multi-environment Config"]
        STORAGE_CONFIG["storage_units_charac.csv<br/>Storage Configuration"]
    end
    
    DATA_ROOT --> CONFIG_FILES
    DATA_ROOT --> COMPRESSED_DATA
    DATA_ROOT --> GRID_DEFINITIONS
    DATA_ROOT --> METADATA
    DATA_ROOT --> MULTIMIX_CONFIG
    DATA_ROOT --> STORAGE_CONFIG
```

Sources: [MANIFEST.in:1]()

This package structure enables Grid2Op to provide a comprehensive power system simulation platform with modular components, flexible dependency management, and robust distribution mechanisms for both development and production environments.

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.gitignore](.gitignore)
- [CHANGELOG.rst](CHANGELOG.rst)
- [grid2op/Converter/BackendConverter.py](grid2op/Converter/BackendConverter.py)
- [grid2op/Space/GridObjects.py](grid2op/Space/GridObjects.py)
- [grid2op/Space/SerializableSpace.py](grid2op/Space/SerializableSpace.py)
- [grid2op/tests/BaseBackendTest.py](grid2op/tests/BaseBackendTest.py)
- [grid2op/tests/test_Action.py](grid2op/tests/test_Action.py)
- [grid2op/tests/test_Agent.py](grid2op/tests/test_Agent.py)
- [grid2op/tests/test_BackendAction.py](grid2op/tests/test_BackendAction.py)
- [grid2op/tests/test_Environment.py](grid2op/tests/test_Environment.py)
- [grid2op/tests/test_Observation.py](grid2op/tests/test_Observation.py)
- [grid2op/tests/test_PandaPowerBackend.py](grid2op/tests/test_PandaPowerBackend.py)
- [grid2op/tests/test_Rules.py](grid2op/tests/test_Rules.py)
- [grid2op/tests/test_soft_overflows.py](grid2op/tests/test_soft_overflows.py)

</details>



The Grid2Op testing framework provides comprehensive test coverage for all components of the power system simulation platform. This system includes unit tests, integration tests, backend compatibility tests, and automated CI/CD pipelines to ensure code quality and cross-platform compatibility.

For information about the package structure and dependencies, see [Package Structure and Dependencies](#9.1). For API reference and usage examples, see [API Reference](#10).

## Unit Testing Infrastructure

Grid2Op uses Python's `unittest` framework as the foundation for its testing infrastructure. The test suite is organized into focused test modules that target specific components of the system.

### Core Test Components

```mermaid
graph TB
    subgraph "Test Infrastructure"
        UT["unittest.TestCase"]
        HT["HelperTests"]
        MB["MakeBackend"]
    end
    
    subgraph "Component Tests"
        TO["test_Observation.py"]
        TA["test_Action.py"] 
        TE["test_Environment.py"]
        TR["test_Rules.py"]
        TAG["test_Agent.py"]
    end
    
    subgraph "Backend Tests"
        BT["BaseBackendTest"]
        TPP["test_PandaPowerBackend.py"]
        TBA["test_BackendAction.py"]
    end
    
    subgraph "Specialized Tests"
        TSO["test_soft_overflows.py"]
        BC["BackendConverter tests"]
    end
    
    UT --> TO
    UT --> TA
    UT --> TE
    UT --> TR
    UT --> TAG
    UT --> TSO
    
    HT --> TO
    HT --> TA
    HT --> TAG
    
    MB --> BT
    BT --> TPP
    BT --> TBA
    
    UT --> BT
```

The testing framework follows a hierarchical structure where specialized helper classes provide common functionality:

- `unittest.TestCase`: Python's standard testing base class
- `HelperTests`: Grid2Op-specific test utilities and common setup
- `MakeBackend`: Factory pattern for creating backend instances during testing

**Sources:** [grid2op/tests/test_Observation.py:14-16](), [grid2op/tests/BaseBackendTest.py:71-74](), [grid2op/tests/helper_path_test.py]()

## Base Test Classes

The testing framework employs inheritance patterns to enable comprehensive testing of different backend implementations while avoiding code duplication.

### Backend Test Hierarchy

```mermaid
graph TB
    subgraph "Abstract Base Tests"
        MB["MakeBackend"]
        BTN["BaseTestNames"]
        BTLC["BaseTestLoadingCase"] 
        BTLBF["BaseTestLoadingBackendFunc"]
        BTTA["BaseTestTopoAction"]
        BTECF["BaseTestEnvPerformsCorrectCascadingFailures"]
    end
    
    subgraph "Concrete Implementations"
        TN["TestNames"]
        TLC["TestLoadingCase"]
        TLBF["TestLoadingBackendFunc"] 
        TTA["TestTopoAction"]
        TECF["TestEnvPerformsCorrectCascadingFailures"]
    end
    
    subgraph "Backend Specific"
        PPB["PandaPowerBackend"]
        LSB["LightSimBackend"]
        CB["CustomBackend"]
    end
    
    MB --> BTN
    MB --> BTLC
    MB --> BTLBF
    MB --> BTTA
    MB --> BTECF
    
    BTN --> TN
    BTLC --> TLC
    BTLBF --> TLBF
    BTTA --> TTA
    BTECF --> TECF
    
    PPB -.-> TN
    PPB -.-> TLC
    PPB -.-> TLBF
    
    LSB -.-> TN
    LSB -.-> TLC
    
    CB -.-> TN
```

Each base test class focuses on specific functionality:

- `BaseTestNames`: Validates proper naming conventions and element identification
- `BaseTestLoadingCase`: Tests grid loading and basic backend initialization
- `BaseTestLoadingBackendFunc`: Tests backend mathematical operations and power flow calculations
- `BaseTestTopoAction`: Tests topology modification capabilities
- `BaseTestEnvPerformsCorrectCascadingFailures`: Tests cascading failure simulation

**Sources:** [grid2op/tests/BaseBackendTest.py:71-207](), [grid2op/tests/test_PandaPowerBackend.py:38-149]()

### Test Implementation Pattern

```python
class TestLoadingCase(BaseTestLoadingCase, unittest.TestCase):
    def make_backend(self, detailed_infos_for_cascading_failures=False):
        return PandaPowerBackend(
            detailed_infos_for_cascading_failures=detailed_infos_for_cascading_failures
        )
```

This pattern allows the same comprehensive test suite to be applied to any backend implementation by simply providing a `make_backend()` method.

**Sources:** [grid2op/tests/test_PandaPowerBackend.py:45-49]()

## Backend Testing Framework

The backend testing framework provides automated validation that backend implementations correctly interface with Grid2Op's core systems.

### Backend Test Categories

```mermaid
graph LR
    subgraph "Grid Loading Tests"
        GL["Grid File Loading"]
        GV["Grid Validation"] 
        GN["Name Consistency"]
    end
    
    subgraph "Power Flow Tests"
        PF["Power Flow Convergence"]
        VV["Voltage Validation"]
        KCL["Kirchhoff's Laws"]
    end
    
    subgraph "Action Tests"
        TA["Topology Actions"]
        SA["Status Actions"] 
        IA["Injection Actions"]
        STA["Storage Actions"]
    end
    
    subgraph "Simulation Tests"
        CF["Cascading Failures"]
        CP["Copy Operations"]
        ST["State Management"]
    end
    
    GL --> PF
    GV --> TA
    GN --> SA
    
    PF --> CF
    VV --> ST
    KCL --> CP
    
    TA --> CF
    SA --> CF
    IA --> ST
    STA --> ST
```

The framework validates backends across multiple dimensions:

1. **Grid Loading**: Ensures backends can load grid files and extract topology information
2. **Mathematical Correctness**: Validates power flow calculations and physical laws
3. **Action Handling**: Tests all types of grid modifications (topology, status, injections)
4. **Simulation Fidelity**: Verifies proper handling of complex scenarios

**Sources:** [grid2op/tests/BaseBackendTest.py:208-430](), [grid2op/tests/BaseBackendTest.py:850-1200]()

### Backend API Validation

The testing framework includes comprehensive validation of the backend API through the `AAATestBackendAPI` test suite:

```python
def test_01load_grid(self):
    # Tests backend grid loading capabilities
def test_02_convert_all(self):  
    # Tests data type conversions
def test_03_runpf(self):
    # Tests power flow execution
```

**Sources:** [grid2op/tests/BaseBackendTest.py:1500-2000]()

## CI/CD Pipeline

Grid2Op employs a comprehensive CI/CD pipeline that ensures code quality across multiple platforms and Python versions.

### Pipeline Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        PUSH["Git Push"]
        TAG["Version Tag"]
        PR["Pull Request"]
    end
    
    subgraph "Build Matrix"
        LB["Linux Build<br/>Python 3.8-3.12"]
        MB["macOS Build<br/>Python 3.8-3.12"] 
        WB["Windows Build<br/>Python 3.8-3.12"]
    end
    
    subgraph "Test Phases"
        WT["Wheel Testing"]
        IT["Import Testing"]
        AT["Auto Class Testing"]
        FT["Full Test Suite"]
    end
    
    subgraph "Packaging"
        WP["Wheel Packaging"]
        SA["Source Archive"]
        AR["Artifact Upload"]
    end
    
    PUSH --> LB
    PUSH --> MB
    PUSH --> WB
    TAG --> LB
    TAG --> MB  
    TAG --> WB
    
    LB --> WT
    MB --> WT
    WB --> WT
    
    WT --> IT
    IT --> AT
    AT --> FT
    
    FT --> WP
    WP --> SA
    SA --> AR
```

The pipeline validates Grid2Op across:

- **Multiple Python Versions**: 3.8, 3.9, 3.10, 3.11, 3.12
- **Multiple Platforms**: Linux (manylinux), macOS, Windows
- **Package Installation**: Wheel building and installation testing
- **Import Validation**: Ensures all modules can be imported correctly
- **Automatic Class Generation**: Tests dynamic class creation features

**Sources:** [.github/workflows/main.yml:1-277]()

### Build Stages

The CI pipeline executes the following stages:

1. **Source Checkout**: Retrieves code with submodules
2. **Environment Setup**: Configures Python and dependencies  
3. **Wheel Building**: Creates distribution packages
4. **Installation Testing**: Validates package installation
5. **Import Testing**: Verifies all modules import correctly
6. **Feature Testing**: Tests automatic class generation
7. **Artifact Collection**: Stores build outputs

**Sources:** [.github/workflows/main.yml:52-277]()

## Test Organization

Grid2Op's test suite is organized into focused modules that provide comprehensive coverage of the system's functionality.

### Test Module Structure

| Module | Purpose | Key Classes |
|--------|---------|-------------|
| `test_Observation.py` | Observation system validation | `TestBasisObsBehaviour` |
| `test_Action.py` | Action system validation | `TestActionBase`, action type tests |  
| `test_Environment.py` | Environment functionality | `BaseTestLoadingBackendPandaPower` |
| `test_Rules.py` | Game rules validation | `TestLoadingBackendFunc` |
| `test_Agent.py` | Agent behavior testing | `TestAgent` |
| `test_PandaPowerBackend.py` | PandaPower backend tests | Backend-specific test classes |
| `test_BackendAction.py` | Backend action validation | `TestSuitePandaPowerBackend` |
| `BaseBackendTest.py` | Backend testing framework | Base test class hierarchy |

**Sources:** [grid2op/tests/test_Observation.py:38-304](), [grid2op/tests/test_Action.py:348-395](), [grid2op/tests/test_Environment.py:34-350]()

### Test Data Management

The testing framework uses standardized test environments and data:

- **Test Grids**: Standardized power grid configurations for consistent testing
- **Chronics Data**: Time series data for temporal testing scenarios  
- **Reference Values**: Expected outputs for validation
- **Mock Objects**: Simplified objects for isolated unit testing

**Sources:** [grid2op/tests/helper_path_test.py](), [grid2op/tests/test_Environment.py:45-99]()

## Running Tests

### Local Test Execution

Tests can be executed using Python's unittest framework:

```bash
# Run all tests
python -m unittest discover grid2op/tests/

# Run specific test module  
python -m unittest grid2op.tests.test_Environment

# Run specific test class
python -m unittest grid2op.tests.test_Environment.TestLoadingBackendPandaPower

# Run with verbose output
python -m unittest discover grid2op/tests/ -v
```

### Test Configuration

Tests support various configuration options through environment variables and test parameters:

- **Backend Selection**: Tests can be run with different backend implementations
- **Timeout Settings**: Configurable timeouts for long-running tests
- **Debug Mode**: Enhanced output for test debugging
- **Platform-Specific Settings**: OS-specific test configurations

**Sources:** [grid2op/tests/test_Environment.py:28-52](), [grid2op/tests/BaseBackendTest.py:215-234]()

### Coverage and Reporting

The testing framework supports code coverage analysis:

```bash
# Run tests with coverage
python -m coverage run -m unittest discover grid2op/tests/
python -m coverage xml -i
```

**Sources:** [.github/workflows/main.yml:86-97]()

## Contributing Tests

### Test Development Guidelines

When contributing new tests to Grid2Op:

1. **Inherit from Base Classes**: Use existing base test classes when possible
2. **Follow Naming Conventions**: Use descriptive test method names with `test_` prefix
3. **Include Setup/Teardown**: Properly initialize and clean up test resources
4. **Handle Warnings**: Use `warnings.catch_warnings()` for expected warnings
5. **Validate Edge Cases**: Test boundary conditions and error scenarios

### Backend Test Implementation

New backend implementations should provide comprehensive test coverage:

```python
class TestNewBackend(BaseTestLoadingCase, unittest.TestCase):
    def make_backend(self, detailed_infos_for_cascading_failures=False):
        return NewBackend(
            detailed_infos_for_cascading_failures=detailed_infos_for_cascading_failures
        )
```

All base test classes should be implemented to ensure full compatibility with the Grid2Op framework.

**Sources:** [grid2op/tests/test_PandaPowerBackend.py:38-149](), [grid2op/tests/BaseBackendTest.py:71-430]()

### Test Data and Fixtures

New tests should use the established test data patterns and helper utilities provided by the framework. This ensures consistency and maintainability across the test suite.

**Sources:** [grid2op/tests/helper_path_test.py](), [grid2op/tests/test_Observation.py:53-304]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yml](.readthedocs.yml)
- [docs/makeenv.rst](docs/makeenv.rst)
- [grid2op/Download/__init__.py](grid2op/Download/__init__.py)
- [grid2op/Download/download.py](grid2op/Download/download.py)
- [grid2op/Episode/__init__.py](grid2op/Episode/__init__.py)
- [grid2op/PlotGrid/__init__.py](grid2op/PlotGrid/__init__.py)
- [grid2op/command_line.py](grid2op/command_line.py)
- [grid2op/main.py](grid2op/main.py)

</details>



This page provides comprehensive documentation for Grid2Op's programmatic API and command-line interfaces. It covers the main entry points, module structure, and key functions that users interact with when working with Grid2Op.

For information about specific environment creation and management, see [Environment Creation and Management](#3.1). For details about the core simulation system, see [Core Environment System](#3).

## Main API Entry Points

Grid2Op provides several primary entry points for users to interact with the framework. The most important is the `grid2op.make()` function, which serves as the main environment factory.

### Environment Creation API

```mermaid
graph TD
    MAKE_FUNC["grid2op.make()"]
    MAKE_FROM_PATH["make_from_dataset_path()"]
    UPDATE_ENV["update_env()"]
    LIST_LOCAL["list_available_local_env()"]
    LIST_REMOTE["list_available_remote_env()"]
    
    MAKE_FUNC --> ENV_INSTANCE["Environment Instance"]
    MAKE_FROM_PATH --> ENV_INSTANCE
    UPDATE_ENV --> CACHE_UPDATE["Cache Update"]
    LIST_LOCAL --> LOCAL_ENVS["Local Environment List"]
    LIST_REMOTE --> REMOTE_ENVS["Remote Environment List"]
    
    MAKE_FUNC --> DOWNLOAD_CHECK["Download Check"]
    DOWNLOAD_CHECK --> AUTO_DOWNLOAD["Automatic Download"]
    AUTO_DOWNLOAD --> ENV_INSTANCE
```

**Core Functions:**
- `grid2op.make(env_name, **kwargs)` - Primary environment creation function
- `make_from_dataset_path(dataset_path, **kwargs)` - Create environment from local path
- `update_env(env_name)` - Update downloaded environment
- `list_available_local_env()` - List locally available environments
- `list_available_remote_env()` - List remotely available environments

**Configuration Functions:**
- `get_current_local_dir()` - Get current cache directory
- `change_local_dir(new_path)` - Change cache directory location

Sources: [docs/makeenv.rst:1-196](), [grid2op/MakeEnv/PathUtils.py:16]()

### Environment Factory Parameters

The `grid2op.make()` function accepts numerous parameters for customization:

| Parameter | Type | Description |
|-----------|------|-------------|
| `dataset_path` | str | Environment name or path |
| `backend` | Backend | Power flow computation backend |
| `reward_class` | BaseReward | Reward function class |
| `other_reward` | dict | Additional reward functions |
| `difficulty` | str/int | Difficulty level |
| `param` | Parameters | Game parameters |
| `chronics_class` | GridValue | Time series data handler |
| `n_busbar` | int | Number of busbars per substation |

Sources: [docs/makeenv.rst:141-163]()

## Command-Line Interface

Grid2Op provides several command-line tools for different operations. These are accessible through entry points defined in the package.

### CLI Architecture

```mermaid
graph TD
    CLI_MAIN["grid2op (main CLI)"]
    CLI_DOWNLOAD["grid2op-download"]
    CLI_REPLAY["grid2op-replay"]
    CLI_TEST["grid2op-testinstall"]
    
    CLI_MAIN --> MAIN_FUNC["main()"]
    CLI_DOWNLOAD --> DOWNLOAD_FUNC["download()"]
    CLI_REPLAY --> REPLAY_FUNC["replay()"]
    CLI_TEST --> TEST_FUNC["testinstall()"]
    
    MAIN_FUNC --> MAIN_CLI["main_cli()"]
    DOWNLOAD_FUNC --> DOWNLOAD_MAIN["download.main()"]
    REPLAY_FUNC --> REPLAY_MAIN["EpisodeReplay.main()"]
    TEST_FUNC --> TEST_RUNNER["unittest.TestLoader"]
    
    MAIN_CLI --> RUNNER_EXEC["Runner Execution"]
    DOWNLOAD_MAIN --> DATASET_DOWNLOAD["Dataset Download"]
    REPLAY_MAIN --> EPISODE_REPLAY["Episode Replay"]
    TEST_RUNNER --> TEST_EXECUTION["Test Execution"]
```

### Main CLI Tool

The primary command-line interface allows running Grid2Op simulations directly:

**Usage:**
```bash
grid2op --path_casefile PATH --path_chronics PATH [options]
```

**Arguments:**
- `--path_casefile` (required) - Path to case file describing the power grid
- `--path_chronics` (required) - Path to chronics (temporal data)  
- `--path_parameters` - Path to game parameters
- `--nb_episode` - Number of episodes to run (default: 3)
- `--nb_process` - Number of processes to use (default: 1)
- `--path_save` - Path to save results

Sources: [grid2op/main.py:66-106](), [grid2op/command_line.py:41-42]()

### Download CLI Tool

**Usage:**
```bash
grid2op-download --name ENV_NAME [--path_save PATH]
```

**Arguments:**
- `--name` - Environment name to download (default: "l2rpn_case14_sandbox")
- `--path_save` - Download destination path

Sources: [grid2op/Download/download.py:44-61](), [grid2op/command_line.py:45-46]()

### Test Installation Tool

**Usage:**
```bash
grid2op-testinstall
```

Runs a basic test suite to verify Grid2Op installation and functionality.

Sources: [grid2op/command_line.py:62-100]()

### Episode Replay Tool

**Usage:**
```bash
grid2op-replay
```

Launches the episode replay interface for analyzing previously recorded episodes.

Sources: [grid2op/command_line.py:49-60]()

## Module Structure API

Grid2Op is organized into several major modules, each providing specific functionality through well-defined APIs.

### Core Modules

```mermaid
graph TD
    GRID2OP["grid2op"]
    
    GRID2OP --> MAKEENV["MakeEnv"]
    GRID2OP --> ENVIRONMENT["Environment"]
    GRID2OP --> ACTION["Action"]
    GRID2OP --> OBSERVATION["Observation"]
    GRID2OP --> BACKEND["Backend"]
    GRID2OP --> CHRONICS["Chronics"]
    GRID2OP --> REWARD["Reward"]
    GRID2OP --> RULES["Rules"]
    GRID2OP --> RUNNER["Runner"]
    GRID2OP --> EPISODE["Episode"]
    
    MAKEENV --> MAKE_FUNC["make()"]
    MAKEENV --> PATH_UTILS["PathUtils"]
    MAKEENV --> UPDATE_ENV_FUNC["update_env()"]
    
    EPISODE --> EPISODE_DATA["EpisodeData"]
    EPISODE --> EPISODE_REPLAY["EpisodeReplay"]
    EPISODE --> COMPACT_EPISODE["CompactEpisodeData"]
    
    GRID2OP --> PLOTGRID["PlotGrid"]
    GRID2OP --> DOWNLOAD["Download"]
    GRID2OP --> GYMCOMPAT["gym_compat"]
    
    PLOTGRID --> BASE_PLOT["BasePlot"]
    PLOTGRID --> PLOT_MATPLOT["PlotMatplot"]
    PLOTGRID --> PLOT_PLOTLY["PlotPlotly"]
```

### Public API Exports

Each module exports specific classes and functions through its `__init__.py` file:

**Episode Module:**
- `EpisodeData` - Core episode data structure
- `CompactEpisodeData` - Memory-efficient episode storage
- `EpisodeReplay` - Episode replay functionality (optional)

**PlotGrid Module:**
- `BasePlot` - Base plotting interface
- `PlotMatplot` - Matplotlib-based plotting (optional)
- `PlotPlotly` - Plotly-based plotting (optional)
- Color and type constants for visualization

Sources: [grid2op/Episode/__init__.py:1-12](), [grid2op/PlotGrid/__init__.py:1-32]()

## Key Classes and Functions

### Environment Management

The environment management system provides the primary interface for creating and configuring Grid2Op environments.

```mermaid
graph TD
    ENV_FACTORY["Environment Factory"]
    
    ENV_FACTORY --> MAKE_MAIN["make()"]
    ENV_FACTORY --> MAKE_FROM_PATH["make_from_dataset_path()"]
    ENV_FACTORY --> VALIDATION["Parameter Validation"]
    ENV_FACTORY --> DOWNLOAD_SYSTEM["Download System"]
    
    MAKE_MAIN --> ENV_RESOLUTION["Environment Resolution"]
    ENV_RESOLUTION --> LOCAL_CHECK["Local Environment Check"]
    ENV_RESOLUTION --> REMOTE_DOWNLOAD["Remote Download"]
    ENV_RESOLUTION --> TEST_ENV["Test Environment"]
    
    MAKE_FROM_PATH --> DIRECT_LOAD["Direct Path Loading"]
    VALIDATION --> PARAM_CHECK["Parameter Checking"]
    DOWNLOAD_SYSTEM --> CACHE_MGMT["Cache Management"]
    
    LOCAL_CHECK --> ENV_INSTANCE["Environment Instance"]
    REMOTE_DOWNLOAD --> ENV_INSTANCE
    TEST_ENV --> ENV_INSTANCE
    DIRECT_LOAD --> ENV_INSTANCE
```

### Runner System

The `Runner` class orchestrates simulation execution and provides batch processing capabilities.

**Key Functions:**
- `runner.run(nb_episode, nb_process, path_save)` - Execute simulation
- `runner.run_one_episode()` - Run single episode
- Constructor parameters for customization

**Runner Configuration:**
- `init_grid_path` - Path to grid configuration
- `path_chron` - Path to chronics data
- `parameters_path` - Path to parameters
- `backendClass` - Backend implementation
- `agentClass` - Agent implementation
- `rewardClass` - Reward function
- `observationClass` - Observation class
- `legalActClass` - Legal action checker

Sources: [grid2op/main.py:48-62]()

### Cache Management API

Grid2Op provides functions for managing the local environment cache:

```mermaid
graph LR
    CACHE_API["Cache Management API"]
    
    CACHE_API --> GET_DIR["get_current_local_dir()"]
    CACHE_API --> CHANGE_DIR["change_local_dir()"]
    CACHE_API --> LIST_LOCAL["list_available_local_env()"]
    CACHE_API --> LIST_REMOTE["list_available_remote_env()"]
    CACHE_API --> UPDATE_ENV["update_env()"]
    
    GET_DIR --> CURRENT_PATH["Current Cache Path"]
    CHANGE_DIR --> NEW_PATH["Updated Cache Path"]
    LIST_LOCAL --> LOCAL_ENVS["Local Environment List"]
    LIST_REMOTE --> REMOTE_ENVS["Remote Environment List"]
    UPDATE_ENV --> UPDATED_ENV["Updated Environment"]
```

**Cache Functions:**
- `get_current_local_dir()` - Returns current cache directory
- `change_local_dir(new_path)` - Changes cache directory location  
- `list_available_local_env()` - Lists locally available environments
- `list_available_remote_env()` - Lists remotely available environments
- `update_env(env_name)` - Updates specific environment

Sources: [docs/makeenv.rst:105-128]()

### Error Handling and Validation

The API includes comprehensive error handling and validation:

- `EnvError` - Raised when environment creation fails
- Parameter validation for all configuration options
- Network connectivity checks for remote operations
- Path validation for local operations

**Security Considerations:**
- The `grid2op.make()` function can execute arbitrary code
- Only use trusted environment sources
- Validate paths and parameters before use

Sources: [docs/makeenv.rst:36-39](), [docs/makeenv.rst:101]()
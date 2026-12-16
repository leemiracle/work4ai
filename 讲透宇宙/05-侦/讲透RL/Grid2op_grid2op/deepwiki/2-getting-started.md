<!-- source: DeepWiki mcp.deepwiki.com · repo Grid2op/grid2op · page 2 Getting Started · fetched 2026-11-13 -->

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


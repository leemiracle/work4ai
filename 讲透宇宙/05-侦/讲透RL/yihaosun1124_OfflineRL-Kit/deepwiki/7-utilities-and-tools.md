<!-- source: DeepWiki mcp.deepwiki.com · repo yihaosun1124/OfflineRL-Kit · page 7 Utilities and Tools · fetched 2026-11-13 -->

# Utilities and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [offlinerlkit/buffer/buffer.py](offlinerlkit/buffer/buffer.py)
- [offlinerlkit/utils/plotter.py](offlinerlkit/utils/plotter.py)
- [offlinerlkit/utils/termination_fns.py](offlinerlkit/utils/termination_fns.py)
- [run_example/plotter.py](run_example/plotter.py)
- [setup.py](setup.py)

</details>



This document covers the utility components and tools provided by OfflineRL-Kit for visualization, data management, environment handling, and experiment support. These utilities complement the core policy implementations and training infrastructure by providing essential supporting functionality for research and development workflows.

For information about core policy training components, see [Training Infrastructure](#5). For logging and experiment tracking specifically, see [Logging and Experiment Management](#7.2).

## Overview

OfflineRL-Kit provides several categories of utilities that support the offline RL research workflow:

- **Visualization Tools**: Plotting utilities for training curves and result analysis
- **Data Management**: Buffer implementations and dataset handling utilities  
- **Environment Utilities**: Task-specific termination functions and environment helpers
- **Package Dependencies**: Core library dependencies and setup configuration

```mermaid
graph TB
    subgraph "OfflineRL-Kit Utilities"
        subgraph "Visualization & Plotting"
            PLOTTER_RUN["run_example/plotter.py"]
            PLOTTER_UTILS["offlinerlkit/utils/plotter.py"]
            MERGE_CSV["merge_csv()"]
            PLOT_FIGURE["plot_figure()"]
            SMOOTH["smooth()"]
        end
        
        subgraph "Data Management"
            REPLAY_BUFFER["ReplayBuffer"]
            LOAD_DATASET["load_dataset()"]
            NORMALIZE_OBS["normalize_obs()"]
            SAMPLE["sample()"]
        end
        
        subgraph "Environment Utils"
            TERM_FNS["termination_fns.py"]
            GET_TERM_FN["get_termination_fn()"]
            TASK_SPECIFIC["Task-specific functions"]
        end
        
        subgraph "Dependencies"
            SETUP_PY["setup.py"]
            TORCH_DEP["PyTorch"]
            MATPLOTLIB_DEP["matplotlib"]
            PANDAS_DEP["pandas"]
        end
    end
    
    subgraph "Core Training System"
        TRAINERS["Policy Trainers"]
        POLICIES["Policy Implementations"]
        EXPERIMENTS["Experiment Scripts"]
    end
    
    PLOTTER_RUN --> EXPERIMENTS
    PLOTTER_UTILS --> EXPERIMENTS
    REPLAY_BUFFER --> TRAINERS
    TERM_FNS --> POLICIES
    
    MERGE_CSV --> PLOTTER_RUN
    PLOT_FIGURE --> PLOTTER_RUN
    SMOOTH --> PLOTTER_RUN
    
    LOAD_DATASET --> REPLAY_BUFFER
    NORMALIZE_OBS --> REPLAY_BUFFER
    SAMPLE --> REPLAY_BUFFER
    
    GET_TERM_FN --> TERM_FNS
    TASK_SPECIFIC --> TERM_FNS
    
    TORCH_DEP --> SETUP_PY
    MATPLOTLIB_DEP --> SETUP_PY
    PANDAS_DEP --> SETUP_PY
```

Sources: [run_example/plotter.py:1-190](), [offlinerlkit/utils/plotter.py:1-136](), [offlinerlkit/buffer/buffer.py:1-115](), [offlinerlkit/utils/termination_fns.py:1-150](), [setup.py:1-25]()

## Visualization and Plotting

### Plotting Utilities

OfflineRL-Kit provides comprehensive plotting utilities for visualizing training progress and comparing algorithm performance. There are two main plotting modules with similar functionality:

| Component | Location | Purpose |
|-----------|----------|---------|
| `plotter.py` | `run_example/` | Standalone plotting script for experiment results |
| `plotter.py` | `offlinerlkit/utils/` | Utility module version with similar functionality |

#### Core Plotting Functions

The plotting utilities provide several key functions for data processing and visualization:

**Data Merging and Processing**:
- `merge_csv()`: Aggregates multiple CSV files from different experiment runs
- `csv2numpy()`: Converts CSV data to numpy arrays for plotting
- `smooth()`: Applies smoothing to noisy training curves

**Visualization**:
- `plot_figure()`: Creates matplotlib figures with error bars and multiple algorithm comparisons
- Predefined color scheme for consistent visualization across experiments

```mermaid
flowchart TD
    subgraph "Plotting Workflow"
        CSV_FILES["CSV Log Files<br/>policy_training_progress.csv"]
        MERGE_CSV["merge_csv()"]
        MERGED_DATA["Merged Statistics<br/>mean, std"]
        CSV2NUMPY["csv2numpy()"]
        NUMPY_DATA["NumPy Arrays<br/>x, y, error"]
        SMOOTH_FN["smooth()"]
        SMOOTHED["Smoothed Curves"]
        PLOT_FIGURE["plot_figure()"]
        MATPLOTLIB["matplotlib Figure"]
    end
    
    subgraph "Input Parameters"
        QUERY_X["query_x: 'timestep'"]
        QUERY_Y["query_y: 'eval/normalized_episode_reward'"]
        SMOOTH_RADIUS["smooth_radius: 10"]
        COLORS["color_list: COLORS"]
    end
    
    CSV_FILES --> MERGE_CSV
    MERGE_CSV --> MERGED_DATA
    MERGED_DATA --> CSV2NUMPY
    CSV2NUMPY --> NUMPY_DATA
    NUMPY_DATA --> SMOOTH_FN
    SMOOTH_FN --> SMOOTHED
    SMOOTHED --> PLOT_FIGURE
    PLOT_FIGURE --> MATPLOTLIB
    
    QUERY_X --> MERGE_CSV
    QUERY_Y --> MERGE_CSV
    SMOOTH_RADIUS --> SMOOTH_FN
    COLORS --> PLOT_FIGURE
```

Sources: [run_example/plotter.py:26-56](), [run_example/plotter.py:73-108](), [run_example/plotter.py:59-71]()

#### Command Line Interface

The standalone plotter supports extensive command-line configuration:

```bash
python run_example/plotter.py \
    --root-dir log \
    --task walker2d-medium-v2 \
    --algos cql iql edac \
    --query-file policy_training_progress.csv \
    --query-x timestep \
    --query-y eval/normalized_episode_reward \
    --xlabel "Training Steps" \
    --ylabel "Normalized Return" \
    --smooth 10 \
    --output-path results.png \
    --figsize 8 6 \
    --dpi 500
```

Key parameters include:
- `--root-dir`: Base directory containing experiment logs
- `--task`: Environment task name (e.g., `walker2d-medium-v2`)
- `--algos`: List of algorithm names to plot
- `--query-file`: CSV file to read from each experiment directory
- `--query-x/--query-y`: Column names for x and y axes
- `--smooth`: Smoothing radius for curve smoothing

Sources: [run_example/plotter.py:151-190]()

### Color Schemes and Styling

Both plotting utilities use a consistent color scheme for algorithm comparison:

| Color | Hex Code | Usage |
|-------|----------|-------|
| Blue | `#318DE9` | Primary algorithm |
| Orange | `#FF7D00` | Secondary algorithm |
| Red | `#E52B50` | Comparison baseline |
| Purple | `#8D6AB8` / `#7B68EE` | Additional algorithms |
| Green | `#00CD66` | Specialized variants |
| Yellow | `#FFD700` | Supplementary results |

The plotters automatically apply seaborn styling and support both individual plots and batch processing of multiple experiment directories.

Sources: [run_example/plotter.py:14-23](), [offlinerlkit/utils/plotter.py:11-20]()

## Data Management Utilities

### ReplayBuffer Implementation

The `ReplayBuffer` class provides efficient storage and sampling of offline datasets for training:

```mermaid
classDiagram
    class ReplayBuffer {
        -_max_size: int
        -_ptr: int
        -_size: int
        -observations: np.ndarray
        -next_observations: np.ndarray
        -actions: np.ndarray
        -rewards: np.ndarray
        -terminals: np.ndarray
        -device: torch.device
        +add(obs, next_obs, action, reward, terminal)
        +add_batch(obss, next_obss, actions, rewards, terminals)
        +load_dataset(dataset: Dict)
        +normalize_obs(eps: float)
        +sample(batch_size: int)
        +sample_all()
    }
    
    class TrainingDataflow {
        <<interface>>
        +load_d4rl_dataset()
        +preprocess_data()
        +sample_batch()
    }
    
    ReplayBuffer --> TrainingDataflow
```

#### Core Buffer Operations

**Data Loading**:
- `load_dataset()`: Loads complete offline datasets (e.g., from D4RL)
- `add()` / `add_batch()`: Incremental data addition
- Automatic type conversion and validation

**Data Preprocessing**:
- `normalize_obs()`: Standardizes observations with mean/std normalization
- Returns normalization parameters for consistent preprocessing

**Sampling**:
- `sample()`: Random batch sampling for training
- `sample_all()`: Complete dataset retrieval
- Automatic device placement (CPU/GPU)

Sources: [offlinerlkit/buffer/buffer.py:7-115]()

#### Buffer Configuration

The `ReplayBuffer` constructor requires specification of data dimensions and types:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `buffer_size` | `int` | Maximum number of transitions |
| `obs_shape` | `Tuple` | Observation dimensionality |
| `obs_dtype` | `np.dtype` | Observation data type |
| `action_dim` | `int` | Action space dimensionality |
| `action_dtype` | `np.dtype` | Action data type |
| `device` | `str` | Target device for tensors |

The buffer maintains circular storage with automatic pointer management and size tracking.

Sources: [offlinerlkit/buffer/buffer.py:8-32]()

## Environment Utilities

### Termination Functions

The framework provides environment-specific termination functions for accurate episode boundary detection during model-based rollouts:

```mermaid
graph TB
    subgraph "Termination Function System"
        GET_TERM_FN["get_termination_fn(task)"]
        
        subgraph "Locomotion Tasks"
            WALKER2D["termination_fn_walker2d()"]
            HOPPER["termination_fn_hopper()"]
            HALFCHEETAH["termination_fn_halfcheetah()"]
            ANT["termination_fn_ant()"]
            HUMANOID["termination_fn_humanoid()"]
        end
        
        subgraph "Manipulation Tasks"
            PEN["termination_fn_pen()"]
            DOOR["terminaltion_fn_door()"]
        end
        
        subgraph "Navigation Tasks"
            POINT2D["termination_fn_point2denv()"]
            POINT2DWALL["termination_fn_point2dwallenv()"]
        end
        
        subgraph "Control Tasks"
            PENDULUM["termination_fn_pendulum()"]
        end
        
        UNNORM["obs_unnormalization()"]
    end
    
    GET_TERM_FN --> WALKER2D
    GET_TERM_FN --> HOPPER
    GET_TERM_FN --> HALFCHEETAH
    GET_TERM_FN --> ANT
    GET_TERM_FN --> HUMANOID
    GET_TERM_FN --> PEN
    GET_TERM_FN --> DOOR
    GET_TERM_FN --> POINT2D
    GET_TERM_FN --> POINT2DWALL
    GET_TERM_FN --> PENDULUM
    
    UNNORM --> WALKER2D
    UNNORM --> HOPPER
    UNNORM --> HALFCHEETAH
    UNNORM --> ANT
    UNNORM --> HUMANOID
```

Sources: [offlinerlkit/utils/termination_fns.py:123-150]()

#### Task-Specific Termination Logic

Each environment implements custom termination conditions based on physical constraints:

**Locomotion Tasks**:
- **Walker2D**: Height (0.8-2.0), angle (-1.0-1.0), finite observations
- **Hopper**: Height > 0.7, angle < 0.2, finite observations
- **HalfCheetah**: Observation bounds (-100, 100)
- **Ant**: X-position (0.2-1.0), finite observations

**Manipulation Tasks**:
- **Pen**: Object height > 0.075
- **Door**: Never terminates (continuous task)

**Control Tasks**:
- **Pendulum**: Never terminates (continuous control)

Sources: [offlinerlkit/utils/termination_fns.py:63-76](), [offlinerlkit/utils/termination_fns.py:18-30](), [offlinerlkit/utils/termination_fns.py:10-16]()

#### Observation Unnormalization

The `obs_unnormalization()` wrapper enables termination functions to work with normalized observations:

```python
def obs_unnormalization(termination_fn, obs_mean, obs_std):
    def thunk(obs, act, next_obs):
        obs = obs*obs_std + obs_mean
        next_obs = next_obs*obs_std + obs_mean
        return termination_fn(obs, act, next_obs)
    return thunk
```

This allows model-based algorithms to use normalized observations while maintaining correct termination logic.

Sources: [offlinerlkit/utils/termination_fns.py:3-8]()

## Package Dependencies and Setup

### Core Dependencies

OfflineRL-Kit requires several key dependencies for functionality across domains:

| Category | Dependencies | Purpose |
|----------|-------------|---------|
| **Deep Learning** | `torch` | Neural network implementation |
| **Data Processing** | `numpy`, `pandas` | Numerical computation and data handling |
| **Visualization** | `matplotlib` | Plotting and figure generation |
| **Environment** | `gym>=0.15.4,<=0.24.1` | RL environment interface |
| **Logging** | `tensorboard`, `tqdm` | Experiment tracking and progress bars |
| **Optional** | `ray==1.13.0` | Distributed hyperparameter tuning |

### Package Configuration

The setup configuration defines the package structure and metadata:

```python
# Package identification
name='offlinerlkit'
version="0.0.1"
author='Yihao Sun'
maintainer='yihaosun1124'

# Auto-discovery of modules
packages=find_packages()

# Compatibility
platforms=["all"]
```

The package uses `find_packages()` for automatic module discovery, ensuring all utilities and tools are properly included in the installation.

Sources: [setup.py:3-24]()

### Installation and Usage

The utilities can be used directly after package installation:

```bash
# Install OfflineRL-Kit with dependencies
pip install -e .

# Use plotting utilities
python run_example/plotter.py --help

# Import utilities in code
from offlinerlkit.buffer import ReplayBuffer
from offlinerlkit.utils.termination_fns import get_termination_fn
```

All utilities integrate seamlessly with the core training infrastructure and can be used independently for custom research workflows.

Sources: [setup.py:1-25]()

---


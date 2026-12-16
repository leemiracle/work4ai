<!-- source: DeepWiki mcp.deepwiki.com · repo mimoralea/gdrl · page 5 Results and Data Management · fetched 2026-11-13 -->

# Results and Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [notebooks/results/ddqn/max_rt.npy](notebooks/results/ddqn/max_rt.npy)
- [notebooks/results/ddqn/max_sec.npy](notebooks/results/ddqn/max_sec.npy)
- [notebooks/results/per/max_rt.npy](notebooks/results/per/max_rt.npy)
- [notebooks/results/per/max_sec.npy](notebooks/results/per/max_sec.npy)
- [notebooks/results/per/mean_rt.npy](notebooks/results/per/mean_rt.npy)
- [notebooks/results/per/mean_sec.npy](notebooks/results/per/mean_sec.npy)
- [notebooks/results/per/min_rt.npy](notebooks/results/per/min_rt.npy)
- [notebooks/results/per/min_sec.npy](notebooks/results/per/min_sec.npy)

</details>



This document explains how the GDRL codebase stores, organizes, and manages experimental results from reinforcement learning training runs. It covers the directory structure for persisted data, metric naming conventions, the NumPy-based persistence format, and patterns for loading results for subsequent analysis and visualization.

For information about the training loops that generate these results, see [Training Loop Structure](#7.1). For details on visualization utilities that consume these results, see [Analysis and Visualization](#5.4).

---

## Overview

The GDRL system implements a two-phase workflow: a training phase that executes RL algorithms and persists performance metrics, followed by an analysis phase that loads these metrics for visualization and comparison. This separation enables iterative analysis without re-running computationally expensive training experiments. All results are stored as NumPy binary files (`.npy`) in a structured directory hierarchy under `notebooks/results/`.

**Sources**: [README.md:1-145](), Diagram 6 from high-level architecture

---

## 5.1 Results Directory Structure

The results directory follows a hierarchical organization where each subdirectory corresponds to a specific deep RL algorithm. The structure enables systematic comparison of different algorithms on the same tasks.

### Directory Layout

```mermaid
graph TD
    Results["notebooks/results/"]
    
    Results --> DQN["dqn/"]
    Results --> DDQN["ddqn/"]
    Results --> PER["per/"]
    Results --> DDPG["ddpg/"]
    Results --> Dueling["dueling_ddqn/"]
    
    DQN --> DQN_max_rt["max_rt.npy"]
    DQN --> DQN_mean_rt["mean_rt.npy"]
    DQN --> DQN_min_rt["min_rt.npy"]
    DQN --> DQN_max_sec["max_sec.npy"]
    DQN --> DQN_mean_sec["mean_sec.npy"]
    DQN --> DQN_min_sec["min_sec.npy"]
    
    DDQN --> DDQN_max_rt["max_rt.npy"]
    DDQN --> DDQN_mean_rt["mean_rt.npy"]
    DDQN --> DDQN_min_rt["min_rt.npy"]
    DDQN --> DDQN_max_sec["max_sec.npy"]
    DDQN --> DDQN_mean_sec["mean_sec.npy"]
    DDQN --> DDQN_min_sec["min_sec.npy"]
    
    PER --> PER_max_rt["max_rt.npy"]
    PER --> PER_mean_rt["mean_rt.npy"]
    PER --> PER_min_rt["min_rt.npy"]
    PER --> PER_max_sec["max_sec.npy"]
    PER --> PER_mean_sec["mean_sec.npy"]
    PER --> PER_min_sec["min_sec.npy"]
    
    DDPG --> DDPG_files["*.npy files"]
    Dueling --> Dueling_files["*.npy files"]
```

**Directory Organization by Algorithm**

| Algorithm Directory | Purpose | Chapters |
|-------------------|---------|----------|
| `results/dqn/` | Deep Q-Network baseline results | Chapter 9 |
| `results/ddqn/` | Double DQN results | Chapter 9 |
| `results/per/` | Prioritized Experience Replay results | Chapter 10 |
| `results/dueling_ddqn/` | Dueling DQN architecture results | Chapter 10 |
| `results/ddpg/` | Deep Deterministic Policy Gradient results | Chapter 12 |

Each algorithm directory contains a standardized set of `.npy` files storing aggregated statistics across training episodes. This structure facilitates cross-algorithm performance comparisons by maintaining consistent file naming across all directories.

**Sources**: [notebooks/results/ddqn/max_rt.npy:1-6](), [notebooks/results/per/max_rt.npy:1-6](), [notebooks/results/ddqn/max_sec.npy:1-6](), [README.md:113-144]()

---

## 5.2 Performance Metrics

The codebase tracks multiple performance metrics during training and computes statistical aggregations (maximum, minimum, mean) for each metric type. The file naming convention uses a two-part pattern: `{statistic}_{metric}.npy`.

### Metric Naming Convention

```mermaid
graph LR
    FileFormat["File Pattern: {statistic}_{metric}.npy"]
    
    FileFormat --> Statistics["Statistics"]
    FileFormat --> Metrics["Metrics"]
    
    Statistics --> max["max"]
    Statistics --> mean["mean"]
    Statistics --> min["min"]
    
    Metrics --> rt["rt (return/reward total)"]
    Metrics --> sec["sec (seconds/duration)"]
    Metrics --> r["r (reward per step)"]
    Metrics --> s["s (state count)"]
    Metrics --> t["t (time steps)"]
```

**Metric Definitions**

| Metric Code | Full Name | Description | Typical Use |
|------------|-----------|-------------|-------------|
| `rt` | Return/Reward Total | Cumulative reward over full episode | Primary performance indicator |
| `sec` | Seconds/Duration | Episode wall-clock time in seconds | Training efficiency measurement |
| `r` | Reward | Per-step reward values | Step-level reward analysis |
| `s` | State | State-related metrics | State space coverage |
| `t` | Time/Steps | Number of timesteps per episode | Episode length tracking |

**Statistical Aggregations**

| Statistic | Computation | Purpose |
|-----------|------------|---------|
| `max` | Maximum value across episodes | Best-case performance |
| `mean` | Average value across episodes | Expected performance |
| `min` | Minimum value across episodes | Worst-case performance |

### Example File Interpretation

- `max_rt.npy`: Maximum return (total reward) achieved in any episode
- `mean_sec.npy`: Average episode duration in seconds
- `min_rt.npy`: Minimum return achieved in any episode

The arrays stored in these files typically have shape `(n_episodes,)` where `n_episodes` is the total number of training episodes (commonly 10,000 based on the file structure).

**Sources**: [notebooks/results/ddqn/max_rt.npy:1-6](), [notebooks/results/per/mean_sec.npy:1-6](), [notebooks/results/per/min_rt.npy:1-6]()

---

## 5.3 Data Persistence with NumPy

All metrics are persisted using NumPy's binary `.npy` format via `numpy.save()` and loaded with `numpy.load()`. This format provides efficient storage and fast loading for numerical arrays.

### Data Flow from Training to Persistence

```mermaid
graph TB
    TrainingLoop["Training Loop<br/>(Episode Iteration)"]
    
    TrainingLoop --> MetricCollection["Metric Collection<br/>Per Episode"]
    
    MetricCollection --> Rewards["episode_rewards[]"]
    MetricCollection --> Durations["episode_durations[]"]
    MetricCollection --> Returns["episode_returns[]"]
    
    Rewards --> Aggregation["Statistical Aggregation"]
    Durations --> Aggregation
    Returns --> Aggregation
    
    Aggregation --> MaxCalc["max(values)"]
    Aggregation --> MeanCalc["mean(values)"]
    Aggregation --> MinCalc["min(values)"]
    
    MaxCalc --> SaveMax["numpy.save()<br/>max_*.npy"]
    MeanCalc --> SaveMean["numpy.save()<br/>mean_*.npy"]
    MinCalc --> SaveMin["numpy.save()<br/>min_*.npy"]
    
    SaveMax --> ResultsDir["results/{algorithm}/"]
    SaveMean --> ResultsDir
    SaveMin --> ResultsDir
```

### File Format Specification

Each `.npy` file contains a NumPy array with the following characteristics:

**Array Properties**

| Property | Value | Notes |
|----------|-------|-------|
| Format | NumPy binary (`.npy`) | Created by `numpy.save()` |
| Data type | `float64` (`<f8`) | Double precision floating point |
| Shape | `(10000,)` | One value per training episode |
| Fortran order | False | C-contiguous array layout |
| Byte order | Little-endian (`<`) | Standard for x86 architecture |

### Typical Persistence Pattern

Training notebooks follow this pattern for saving results:

```python
# During training: collect metrics
episode_returns = []
episode_durations = []

for episode in range(n_episodes):
    # ... training logic ...
    episode_returns.append(total_reward)
    episode_durations.append(episode_time)

# After training: compute and save statistics
import numpy as np

results_dir = f'results/{algorithm_name}/'
np.save(f'{results_dir}max_rt.npy', np.array([max(episode_returns[:i+1]) 
                                                for i in range(len(episode_returns))]))
np.save(f'{results_dir}mean_rt.npy', np.array([np.mean(episode_returns[:i+1]) 
                                                 for i in range(len(episode_returns))]))
np.save(f'{results_dir}min_rt.npy', np.array([min(episode_returns[:i+1]) 
                                                for i in range(len(episode_returns))]))
```

Note: The arrays often store running statistics, where each index `i` contains the statistic computed over all episodes from 0 to `i`, enabling progressive learning curve visualization.

**Sources**: [notebooks/results/ddqn/max_rt.npy:1-6](), [notebooks/results/per/max_sec.npy:1-6](), Diagram 6 from high-level architecture

---

## 5.4 Analysis and Visualization

Analysis notebooks load the persisted `.npy` files to generate performance plots, compare algorithms, and evaluate training progress. This separation of concerns allows researchers to experiment with visualization techniques without re-executing expensive training runs.

### Analysis Workflow

```mermaid
graph TB
    subgraph "Analysis Phase"
        AnalysisNB["Analysis Notebook"]
        
        AnalysisNB --> LoadResults["numpy.load()"]
        
        LoadResults --> DQN_data["DQN Results<br/>max_rt, mean_rt, etc."]
        LoadResults --> DDQN_data["DDQN Results<br/>max_rt, mean_rt, etc."]
        LoadResults --> PER_data["PER Results<br/>max_rt, mean_rt, etc."]
        
        DQN_data --> Compare["Algorithm Comparison"]
        DDQN_data --> Compare
        PER_data --> Compare
        
        Compare --> Matplotlib["matplotlib/seaborn<br/>Plotting"]
        
        Matplotlib --> LearningCurves["Learning Curves"]
        Matplotlib --> Performance["Performance Comparison"]
        Matplotlib --> Efficiency["Training Efficiency"]
    end
    
    subgraph "Persisted Data"
        ResultFiles["results/{algorithm}/"]
        ResultFiles --> MaxRT["max_rt.npy"]
        ResultFiles --> MeanRT["mean_rt.npy"]
        ResultFiles --> MeanSec["mean_sec.npy"]
    end
    
    ResultFiles --> LoadResults
```

### Common Loading Patterns

**Loading Single Algorithm Results**

```python
import numpy as np

# Load all metrics for one algorithm
algorithm = 'ddqn'
results_path = f'results/{algorithm}/'

max_returns = np.load(f'{results_path}max_rt.npy')
mean_returns = np.load(f'{results_path}mean_rt.npy')
min_returns = np.load(f'{results_path}min_rt.npy')

max_durations = np.load(f'{results_path}max_sec.npy')
mean_durations = np.load(f'{results_path}mean_sec.npy')
```

**Cross-Algorithm Comparison**

```python
import numpy as np
import matplotlib.pyplot as plt

algorithms = ['dqn', 'ddqn', 'per']
results = {}

for algo in algorithms:
    results[algo] = {
        'returns': np.load(f'results/{algo}/mean_rt.npy'),
        'durations': np.load(f'results/{algo}/mean_sec.npy')
    }

# Plot learning curves
for algo in algorithms:
    plt.plot(results[algo]['returns'], label=algo.upper())
plt.xlabel('Episode')
plt.ylabel('Mean Return')
plt.legend()
plt.show()
```

### Typical Visualizations

| Visualization Type | Data Sources | Purpose |
|-------------------|--------------|---------|
| Learning Curves | `mean_rt.npy` across episodes | Track learning progress |
| Performance Bands | `max_rt.npy`, `min_rt.npy`, `mean_rt.npy` | Show performance variance |
| Training Efficiency | `mean_sec.npy` | Compare computational cost |
| Convergence Analysis | `max_rt.npy` plateau detection | Identify optimal stopping point |
| Algorithm Comparison | Multiple `mean_rt.npy` files | Benchmark different methods |

### Integration with Model Checkpoints

While metric files track performance over time, model checkpoints (saved separately, typically in `checkpoint_dir/`) can be loaded to demonstrate trained agent behavior at specific episodes. Analysis workflows often combine loading metrics for plotting with loading checkpoints for qualitative evaluation:

```python
# Load metrics for quantitative analysis
max_performance_episode = np.argmax(np.load('results/ddqn/max_rt.npy'))

# Load corresponding checkpoint for demonstration (separate system)
checkpoint_path = f'checkpoint_dir/model.{max_performance_episode}.tar'
# ... load and evaluate checkpoint ...
```

For details on checkpoint management and agent demonstration, see [Model Checkpointing and Evaluation](#7.2).

**Sources**: [notebooks/results/ddqn/max_rt.npy:1-6](), [notebooks/results/per/mean_rt.npy:1-6](), [notebooks/results/per/mean_sec.npy:1-6](), Diagram 6 from high-level architecture

---

## Data File Characteristics

### File Size and Memory Considerations

Each `.npy` file storing 10,000 float64 values occupies approximately 80KB (10,000 × 8 bytes). A complete results directory for one algorithm with 6 metric files totals approximately 480KB, making the persistence system lightweight and suitable for version control systems.

### Array Shape Consistency

All metric arrays maintain consistent shape `(10000,)` across algorithms, which:
- Simplifies cross-algorithm comparison (no shape matching required)
- Enables direct array operations (e.g., `ddqn_returns - dqn_returns`)
- Facilitates batch processing across multiple algorithms

### Data Integrity

The NumPy binary format includes a header specifying data type, shape, and byte order, providing automatic validation when loading files. Attempting to load a corrupted file raises a `ValueError`, preventing silent data corruption.

**Sources**: [notebooks/results/ddqn/max_rt.npy:1-6](), [notebooks/results/per/max_sec.npy:1-6](), [notebooks/results/ddqn/max_sec.npy:1-6]()

---


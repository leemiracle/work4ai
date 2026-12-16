<!-- source: DeepWiki mcp.deepwiki.com · repo baturaysaglam/RIS-MISO-Deep-Reinforcement-Learning · page 6 Experiments and Results · fetched 2026-12-07 -->

# Experiments and Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)

</details>



This page documents the experimental framework, output organization, and result interpretation for the RIS-MISO Deep Reinforcement Learning system. It explains the five experiment types available, the directory structure and data format for saved results, and how to analyze learning curves to assess training performance.

For details on running training experiments, see [Training from Scratch (main.py)](#4.1). For reproducing published results from the paper, see [Reproducing Paper Results (reproduce.py)](#4.2). For configuration parameter reference, see [Configuration Parameters](#4.3).

---

## Overview of Experimental Framework

The system supports five distinct experiment types, each designed to study different aspects of the RIS-MISO optimization problem. All experiments use the DDPG algorithm to train neural network policies that jointly optimize transmit beamforming matrices and RIS phase shifts.

### Experiment Type Selection

The experiment type is specified via the `--experiment_type` argument in [main.py:20]():

| Experiment Type | Purpose | Varied Parameter | Output Directory |
|----------------|---------|------------------|------------------|
| `custom` | User-defined configuration | All parameters user-specified | `./Learning Curves/custom/` |
| `power` | Transmission power sweep | `--power_t` (dB) | `./Learning Curves/power/` |
| `rsi_elements` | RIS surface size study | `--num_RIS_elements` | `./Learning Curves/rsi_elements/` |
| `learning_rate` | Optimizer learning rate sweep | `--lr` | `./Learning Curves/learning_rate/` |
| `decay` | Weight decay regularization sweep | `--decay` | `./Learning Curves/decay/` |

Each experiment type produces learning curve data organized in dedicated subdirectories, enabling systematic comparison across parameter settings.

**Sources:** [main.py:20](), [README.md:16-18](), [README.md:69-71]()

---

## File Naming Convention and Organization

### Naming Scheme

Training results are saved with filenames that encode the system configuration parameters, following the pattern defined in [main.py:57]():

```
{num_antennas}_{num_RIS_elements}_{num_users}_{power_t}_{lr}_{decay}.npy
```

**Example:** `4_4_4_30_0.001_1e-05.npy` represents:
- M = 4 antennas at base station
- N = 4 RIS elements
- K = 4 users
- power_t = 30 dB transmit power
- lr = 0.001 learning rate
- decay = 1e-05 weight decay

This naming convention allows immediate identification of experiment parameters without inspecting file contents.

### Directory Creation

The system automatically creates output directories during training [main.py:59-63]():

```mermaid
graph TB
    subgraph "Directory Initialization"
        check_lc["Check if ./Learning Curves/{experiment_type}/ exists"]
        create_lc["os.makedirs('./Learning Curves/{experiment_type}/')"]
        check_models["Check if --save_model flag set"]
        check_models_dir["Check if ./Models/ exists"]
        create_models["os.makedirs('./Models/')"]
    end
    
    start[Training Start] --> check_lc
    check_lc -->|Does not exist| create_lc
    check_lc -->|Exists| check_models
    create_lc --> check_models
    check_models -->|True| check_models_dir
    check_models -->|False| training[Begin Training Loop]
    check_models_dir -->|Does not exist| create_models
    check_models_dir -->|Exists| training
    create_models --> training
```

**Sources:** [main.py:57](), [main.py:59-63]()

---

## Data Format and Structure

### Result Array Structure

Training data is stored as NumPy arrays with the following characteristics:

**Shape:** `(num_episodes, num_time_steps_per_episode)`  
**Data Type:** `float64`  
**Contents:** Instantaneous reward values at each timestep

The nested list structure in [main.py:104-158]() accumulates rewards in two levels:

1. **Timestep Level** (`eps_rewards`): Collects rewards within a single episode [main.py:143]()
2. **Episode Level** (`instant_rewards`): Aggregates all episodes [main.py:158]()

```mermaid
graph LR
    subgraph "Data Collection Process"
        ts1["Timestep 1:<br/>reward_1"]
        ts2["Timestep 2:<br/>reward_2"]
        tsN["Timestep N:<br/>reward_N"]
        
        ep1["Episode 1:<br/>[r_1, r_2, ..., r_N]"]
        ep2["Episode 2:<br/>[r_1, r_2, ..., r_N]"]
        epM["Episode M:<br/>[r_1, r_2, ..., r_N]"]
        
        final["instant_rewards:<br/>[[ep1], [ep2], ..., [epM]]"]
    end
    
    ts1 --> ep1
    ts2 --> ep1
    tsN --> ep1
    
    ep1 --> final
    ep2 --> final
    epM --> final
    
    final --> save["np.save()<br/>./Learning Curves/{type}/{filename}_episode_{num}.npy"]
```

### Incremental Saving

Results are saved incrementally at episode completion [main.py:160]() with filenames appending episode numbers:

```
{base_filename}_episode_1.npy
{base_filename}_episode_2.npy
{base_filename}_episode_M.npy
```

This incremental saving prevents data loss during long training runs and enables early termination without losing partial results.

**Sources:** [main.py:104](), [main.py:143](), [main.py:158](), [main.py:160](), [README.md:10]()

---

## Output Directory Structure

### Learning Curves Directory

The `./Learning Curves/` directory organizes results by experiment type:

```
./Learning Curves/
├── custom/
│   └── {M}_{N}_{K}_{power_t}_{lr}_{decay}.npy
├── power/
│   ├── -10.npy
│   ├── 0.npy
│   ├── 10.npy
│   ├── 20.npy
│   └── 30.npy
├── rsi_elements/
│   └── (various N values).npy
├── learning_rate/
│   ├── 0.0001.npy
│   ├── 0.001.npy
│   ├── 0.01.npy
│   └── 1e-05.npy
└── decay/
    ├── 0.0001.npy
    ├── 0.001.npy
    ├── 1e-05.npy
    └── 1e-06.npy
```

Each subdirectory corresponds to an experiment type specified in [main.py:20](). For parameter sweep experiments (power, rsi_elements, learning_rate, decay), filenames typically contain only the swept parameter value.

### Models Directory

When the `--save_model` flag is set, trained model checkpoints are saved to `./Models/` [main.py:163]():

```
./Models/
├── {filename}_actor
├── {filename}_critic
├── {filename}_actor_optimizer
└── {filename}_critic_optimizer
```

The DDPG agent's `save()` method persists four components:
- Actor network weights
- Critic network weights
- Actor optimizer state (including momentum buffers)
- Critic optimizer state

This complete checkpoint enables training resumption or deployment without retraining.

**Sources:** [main.py:59-63](), [main.py:163](), [README.md:16-18]()

---

## Experiment Type Details

### Custom Experiments

**Purpose:** Flexible experimentation with arbitrary parameter combinations  
**Configuration:** All parameters specified via command-line arguments  
**Use Case:** Preliminary exploration, debugging, non-standard configurations

Custom experiments provide maximum flexibility for exploring parameter combinations not covered by standardized sweeps. Results are saved with full parameter specification in the filename.

### Power Experiments

**Purpose:** Study impact of transmit power constraints on achievable sum rate  
**Parameter:** `--power_t` (transmission power in dB)  
**Typical Values:** -10, 0, 10, 20, 30 dB

Power experiments characterize the relationship between available transmit power and system performance. Higher power typically enables better beamforming but may increase inter-user interference.

### RIS Elements Experiments

**Purpose:** Analyze scalability with RIS surface size  
**Parameter:** `--num_RIS_elements` (N)  
**Motivation:** Determine minimum RIS size for target performance

RIS element count directly affects the degrees of freedom available for phase shift optimization. Larger surfaces provide finer control over reflected signal paths but increase computational complexity.

### Learning Rate Experiments

**Purpose:** Tune optimizer convergence properties  
**Parameter:** `--lr` (learning rate for both actor and critic)  
**Typical Values:** 1e-5, 1e-4, 1e-3, 1e-2  
**Trade-off:** Higher learning rates converge faster but may be unstable

Learning rate significantly impacts training dynamics. Too low causes slow convergence; too high causes oscillation or divergence. See [Training Stability Issues](#9.1) for discussion of the deadly triad problem.

### Decay Experiments

**Purpose:** Study weight decay regularization effects  
**Parameter:** `--decay` (L2 regularization strength)  
**Typical Values:** 1e-6, 1e-5, 1e-4, 1e-3  
**Effect:** Prevents overfitting by penalizing large network weights

Weight decay adds L2 penalty to the loss function, encouraging simpler policies. Appropriate decay values improve generalization without sacrificing performance.

**Sources:** [main.py:20](), [main.py:35-49](), [README.md:69-71]()

---

## Data Loading and Interpretation

### Loading Saved Results

Results are loaded using NumPy:

```python
import numpy as np

# Load complete training results
results = np.load('./Learning Curves/custom/4_4_4_30_0.001_1e-05_episode_10.npy')

# Shape: (num_episodes, num_time_steps_per_episode)
print(f"Shape: {results.shape}")

# Access specific episode
episode_5_rewards = results[4]  # Zero-indexed

# Compute episode statistics
mean_reward_per_episode = np.mean(results, axis=1)
max_reward_per_timestep = np.max(results, axis=0)
```

### Interpreting Learning Curves

The saved data enables multiple analysis perspectives:

**Episode-Level Analysis:**
- Plot cumulative reward per episode: `np.sum(results, axis=1)`
- Track learning progress: are cumulative rewards increasing?
- Identify convergence: when does performance plateau?

**Timestep-Level Analysis:**
- Within-episode dynamics: `results[episode_idx, :]`
- Early vs. late timestep performance
- Exploration vs. exploitation phases

**Aggregated Analysis:**
- Mean reward across all timesteps: `np.mean(results)`
- Variance indicating stability: `np.var(results)`
- Maximum achieved reward: `np.max(results)`

```mermaid
graph TB
    subgraph "Analysis Workflow"
        load["Load .npy file<br/>results = np.load(...)"]
        
        episode_analysis["Episode-Level Analysis<br/>Cumulative Reward per Episode<br/>Learning Progress Tracking"]
        
        timestep_analysis["Timestep-Level Analysis<br/>Within-Episode Dynamics<br/>Exploration Patterns"]
        
        aggregate_analysis["Aggregate Analysis<br/>Overall Performance Metrics<br/>Stability Assessment"]
        
        visualization["Visualization<br/>matplotlib plotting<br/>Learning curves"]
    end
    
    load --> episode_analysis
    load --> timestep_analysis
    load --> aggregate_analysis
    
    episode_analysis --> visualization
    timestep_analysis --> visualization
    aggregate_analysis --> visualization
    
    visualization --> insights["Insights:<br/>- Convergence achieved?<br/>- Stability maintained?<br/>- Hyperparameters appropriate?"]
```

**Sources:** [README.md:10](), [main.py:104-160]()

---

## Reproducing Paper Results

The `reproduce.py` script generates figures 4-12 from the research paper using pre-saved training data. It reads results from experiment-specific subdirectories:

**Figures 4-12 Mapping:**
- Figures use data from `./Learning Curves/power/`, `./Learning Curves/learning_rate/`, and `./Learning Curves/decay/`
- The script performs post-processing (smoothing, averaging) for publication-quality plots
- Results should be generated via [main.py]() before running [reproduce.py]()

**Usage:**
```bash
python reproduce.py --figure_num 4
```

This loads the corresponding experimental data and generates the specified figure. Generated plots are saved to `./Learning Figures/`.

**Sources:** [README.md:40-50](), [README.md:16-18]()

---

## Training Progress Monitoring

### Real-Time Console Output

During training, [main.py:141]() prints per-timestep progress:

```
Time step: 1 Episode Num: 1 Reward: 5.234
Time step: 2 Episode Num: 1 Reward: 5.478
...
Time step: 10000 Episode Num: 1 Reward: 6.891

Total T: 10000 Episode Num: 1 Episode T: 10000 Max. Reward: 7.123
```

**Metrics Displayed:**
- Current timestep within episode
- Episode number
- Instantaneous reward
- Maximum reward achieved across training [main.py:135-136]()

### Episode Completion Summary

At episode end [main.py:148](), a summary line reports:
- Total timesteps across all episodes
- Episode number
- Timesteps in completed episode
- Maximum reward observed

This real-time feedback enables monitoring of training health and early detection of divergence issues (see [Training Stability Issues](#9.1)).

**Sources:** [main.py:141](), [main.py:148](), [main.py:135-136]()

---

## Recommended Training Duration

### Updated Guidelines

Per [README.md:12](), after computational complexity improvements, recommended settings are:

**num_time_steps_per_episode:** Approximately 10,000 (reduced from 20,000)  
**Rationale:** Reduced complexity from power computation fixes enables faster convergence

**Important Warning:** Do not significantly increase training duration beyond recommendations. The DDPG algorithm combines three factors that cause instability (the "deadly triad"):
1. Off-policy learning (experience replay)
2. Deep function approximation (neural networks)
3. Bootstrapping (TD learning)

Extended training may cause sudden, catastrophic divergence where the learned policy becomes infeasible. Monitor learning curves for signs of instability.

**Sources:** [README.md:12](), [main.py:39]()

---

## File Access Patterns

### Read vs. Write Operations

```mermaid
graph TB
    subgraph "Training Execution (main.py)"
        train_start["Training Start"]
        collect_data["Collect Rewards<br/>eps_rewards list"]
        episode_end["Episode End"]
        write_npy["Write .npy file<br/>np.save(instant_rewards)"]
        save_model_check{"--save_model<br/>flag set?"}
        write_model["Write Model Checkpoints<br/>agent.save()"]
        train_end["Training End"]
    end
    
    subgraph "Analysis/Reproduction (reproduce.py)"
        repro_start["Reproduce Script Start"]
        read_npy["Read .npy file<br/>np.load()"]
        process["Post-process Data<br/>Smoothing, Averaging"]
        generate_fig["Generate Figure<br/>matplotlib.pyplot"]
        save_fig["Save to ./Learning Figures/"]
    end
    
    train_start --> collect_data
    collect_data --> episode_end
    episode_end --> write_npy
    write_npy --> save_model_check
    save_model_check -->|Yes| write_model
    save_model_check -->|No| train_end
    write_model --> train_end
    
    repro_start --> read_npy
    read_npy --> process
    process --> generate_fig
    generate_fig --> save_fig
    
    write_npy -.creates.-> npy_files[(*.npy files)]
    write_model -.creates.-> model_files[(Model Checkpoints)]
    npy_files -.read by.-> read_npy
```

**Key Insight:** Training scripts write results; analysis scripts read them. No in-place modification occurs, ensuring reproducibility.

**Sources:** [main.py:160](), [main.py:163](), [README.md:40-50]()

---

## Summary

This experimental framework provides a systematic approach to studying RIS-MISO system optimization:

| Component | Location | Purpose |
|-----------|----------|---------|
| Experiment Type Selection | [main.py:20]() | Determines parameter sweep configuration |
| File Naming | [main.py:57]() | Encodes configuration in filename |
| Directory Creation | [main.py:59-63]() | Organizes results by experiment type |
| Data Collection | [main.py:104-158]() | Accumulates episode and timestep rewards |
| Result Saving | [main.py:160]() | Persists training data as .npy files |
| Model Checkpointing | [main.py:163]() | Saves trained networks for deployment |

Results are stored in standardized formats enabling both automated reproduction of paper figures and custom analysis of training dynamics. The incremental saving mechanism ensures data preservation even during early termination or training instability events.

**Sources:** [main.py:1-164](), [README.md:1-115]()

---


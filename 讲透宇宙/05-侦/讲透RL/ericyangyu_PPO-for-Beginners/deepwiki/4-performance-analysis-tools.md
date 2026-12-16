<!-- source: DeepWiki mcp.deepwiki.com · repo ericyangyu/PPO-for-Beginners · page 4 Performance Analysis Tools · fetched 2026-12-07 -->

# Performance Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graph_code/README.md](graph_code/README.md)
- [graph_code/generate_data.bash](graph_code/generate_data.bash)
- [graph_code/make_graph.py](graph_code/make_graph.py)
- [graph_code/run.py](graph_code/run.py)

</details>



This document describes the performance analysis tools provided in the PPO for Beginners repository. These tools allow users to generate, collect, and visualize performance data to compare the PPO implementation against other implementations (specifically Stable Baselines PPO2). The primary focus is on evaluating agent performance across multiple environments and random seeds.

> **Warning**: As noted in the documentation, the code in the `graph_code` directory is out of date but is still useful for understanding performance analysis methodologies.

Sources: [graph_code/README.md:1-5]()

## Overview of Performance Analysis Components

The performance analysis system consists of several key components that work together to generate comparative performance data and visualizations.

```mermaid
flowchart TD
    A["generate_data.bash"] -->|"Executes with seeds"| B["run.py"]
    B -->|"Training with custom PPO"| C["PPO for Beginners"]
    B -->|"Training with baseline"| D["Stable Baselines PPO2"]
    C -->|"Writes logs"| E["graph_data directory"]
    D -->|"Writes logs"| E
    E -->|"Provides data to"| F["make_graph.py"]
    F -->|"Generates"| G["Performance Comparison Graphs"]
```

**Performance Analysis System Components**

Sources: [graph_code/README.md:28-33](), [graph_code/generate_data.bash:32-37]()

The tools primarily enable:
1. Running multiple training sessions with different random seeds
2. Collecting performance metrics from both PPO implementations
3. Processing and analyzing the collected data
4. Visualizing performance comparisons with statistical significance

## Data Generation Process

The data generation process uses shell scripting to automate multiple training runs across different environments and random seeds.

### Using generate_data.bash

The `generate_data.bash` script handles the generation of performance data by:
1. Creating random seeds within specified bounds
2. Setting up directory structure for data collection
3. Running both PPO implementations with identical seeds and environments
4. Saving output logs to organized directories

Basic usage:

```
./generate_data.bash <environment name 1> <environment name 2> ...
```

Example:

```
./generate_data.bash Pendulum-v0 BipedalWalker-v3
```

Configuration parameters (can be modified in the script):
- `NUM_SEEDS`: Number of random seeds to test per environment (default: 5)
- `SEED_LOWER_BOUND`: Lower bound of random seeds (default: 0)
- `SEED_UPPER_BOUND`: Upper bound of random seeds (default: 1000)

Sources: [graph_code/README.md:9-26](), [graph_code/generate_data.bash:1-40]()

### Data Generation Workflow

```mermaid
sequenceDiagram
    participant User
    participant GenScript as "generate_data.bash"
    participant RunScript as "run.py"
    participant PFB as "PPO for Beginners"
    participant SB as "Stable Baselines PPO2"
    participant DataDir as "graph_data/{env}/"
    
    User->>GenScript: ./generate_data.bash Pendulum-v0
    GenScript->>GenScript: Generate random seeds
    GenScript->>DataDir: Create directory structure
    GenScript->>DataDir: Save seed list to seeds.txt
    
    loop For each seed
        GenScript->>RunScript: Run with stable_baselines_ppo2
        RunScript->>SB: Train with parameters for environment
        SB->>DataDir: Output logs to stable_baselines/seed_X.txt
        
        GenScript->>RunScript: Run with ppo_for_beginners
        RunScript->>PFB: Train with parameters for environment
        PFB->>DataDir: Output logs to ppo_for_beginners/seed_X.txt
    end
    
    GenScript->>User: Notify completion
```

**Data Generation Sequence**

Sources: [graph_code/generate_data.bash:16-40](), [graph_code/run.py:94-107]()

### Implementation Details

The `run.py` script serves as an intermediary that calls either the Stable Baselines PPO2 or PPO for Beginners implementation based on command-line arguments. It sets appropriate hyperparameters for each environment:

| Environment | Timesteps | PPO for Beginners Parameters | Stable Baselines Parameters |
|-------------|-----------|------------------------------|----------------------------|
| Pendulum-v0 | 1,005,000 | timesteps_per_batch: 2048, gamma: 0.99, lr: 3e-4 | n_steps: 2048, gamma: 0.99, learning_rate: 3e-4 |
| BipedalWalker-v3 | 1,405,000 | timesteps_per_batch: 2048, gamma: 0.99, lr: 2.5e-4 | n_steps: 2048, gamma: 0.99, learning_rate: 2.5e-4 |
| LunarLanderContinuous-v2 | 1,005,000 | timesteps_per_batch: 1024, gamma: 0.999, lr: 2.5e-4 | n_steps: 1024, gamma: 0.999, learning_rate: not specified |
| MountainCarContinuous-v0 | 405,000 | timesteps_per_batch: 256, gamma: 0.99, lr: 5e-3 | n_steps: 256, gamma: 0.99, learning_rate: not specified |

Sources: [graph_code/run.py:10-92]()

## Data Organization

The generated data is organized in a hierarchical directory structure to facilitate easy analysis and comparison.

```mermaid
graph TD
    A["graph_data/"] -->|"Environment 1"| B["Pendulum-v0/"]
    A -->|"Environment 2"| C["BipedalWalker-v3/"]
    A -->|"Environment N"| D["..."]
    
    B --> B1["seeds.txt"]
    B --> B2["stable_baselines/"]
    B --> B3["ppo_for_beginners/"]
    
    B2 --> B21["seed_1.txt"]
    B2 --> B22["seed_2.txt"]
    B2 --> B23["..."]
    
    B3 --> B31["seed_1.txt"]
    B3 --> B32["seed_2.txt"]
    B3 --> B33["..."]
```

**Data Organization Structure**

Each environment directory contains:
- `seeds.txt`: A list of all random seeds used for training
- `stable_baselines/`: Directory containing output logs from Stable Baselines PPO2
- `ppo_for_beginners/`: Directory containing output logs from PPO for Beginners

Each log file (e.g., `seed_1.txt`) contains the training output for a specific seed, including timesteps and episodic rewards.

Sources: [graph_code/README.md:34-38](), [graph_code/generate_data.bash:16-25]()

## Data Visualization

The visualization component (`make_graph.py`) processes the generated data and creates comparative performance graphs.

### Using make_graph.py

After generating data with `generate_data.bash`, you can create visualizations with:

```
python make_graph.py
```

This script will:
1. Locate and read all data files in the `graph_data` directory
2. Extract performance metrics (timesteps and average episodic returns)
3. Calculate statistical measures (means, upper and lower bounds)
4. Generate plots comparing PPO for Beginners vs. Stable Baselines PPO2

Sources: [graph_code/README.md:14-17](), [graph_code/make_graph.py:341-355]()

### Visualization Process

```mermaid
flowchart TD
    A["make_graph.py"] -->|"1. Find data files"| B["get_file_locations()"]
    B -->|"Return file paths"| C["extract_data()"]
    
    C -->|"2a. Process PPO data"| D["extract_ppo_for_beginners_data()"]
    C -->|"2b. Process SB data"| E["extract_stable_baselines_data()"]
    
    D -->|"Timesteps/rewards"| F["clip_data()"]
    E -->|"Timesteps/rewards"| F
    
    F -->|"3a. Calculate statistics"| G["calculate_means()"]
    F -->|"3b. Calculate statistics"| H["calculate_lower_bounds()"]
    F -->|"3c. Calculate statistics"| I["calculate_upper_bounds()"]
    
    G -->|"Statistical data"| J["graph_data()"]
    H -->|"Statistical data"| J
    I -->|"Statistical data"| J
    
    J -->|"4. Generate visualization"| K["matplotlib plots"]
```

**Visualization Data Processing**

Sources: [graph_code/make_graph.py:8-339]()

### Generated Visualizations

The visualization system creates plots showing:
- Average episodic return over training timesteps
- Performance comparison between PPO for Beginners and Stable Baselines PPO2
- Statistical variance across multiple seeds (shown as shaded regions)

Each plot includes:
- Blue line: Stable Baselines PPO2 average performance
- Green line: PPO for Beginners average performance
- Shaded regions: Variance across seeds (indicating robustness)
- X-axis: Average total timesteps
- Y-axis: Average episodic return

This allows users to visually assess:
1. Which implementation performs better on average
2. Whether the performance difference is statistically significant
3. How performance evolves during training
4. Consistency across random seeds

Sources: [graph_code/make_graph.py:298-339]()

## Extracting and Processing Data

The data extraction process involves parsing log files to extract relevant performance metrics.

```mermaid
flowchart TD
    A["Training log file"] --> B{"Log source?"}
    
    B -->|"PPO for Beginners"| C["extract_ppo_for_beginners_data()"]
    B -->|"Stable Baselines"| D["extract_stable_baselines_data()"]
    
    C -->|"Parse format:\nTimesteps So Far: X\nAverage Episodic Return: Y"| E["Timesteps/Returns arrays"]
    D -->|"Parse format:\ntotal_timesteps | X\nep_reward_mean | Y"| E
    
    E --> F["Statistical processing"]
    F --> G["clip_data()"]
    G --> H["calculate_means()"]
    G --> I["calculate_lower_bounds()"]
    G --> J["calculate_upper_bounds()"]
```

**Data Extraction and Processing**

The system handles different log formats:
- PPO for Beginners logs (lines containing "Timesteps So Far" and "Average Episodic Return")
- Stable Baselines logs (lines containing "total_timesteps" and "ep_reward_mean")

The extracted data is then:
1. Clipped to ensure consistent lengths across trials
2. Processed to calculate statistical measures (means, bounds)
3. Prepared for visualization

Sources: [graph_code/make_graph.py:63-175]()

## Comparing Implementations

The performance analysis tools are specifically designed to enable direct comparison between:
1. The PPO for Beginners implementation
2. The Stable Baselines PPO2 implementation (as a baseline)

This comparison helps:
- Validate the correctness of the PPO for Beginners implementation
- Understand performance characteristics across different environments
- Identify areas for potential improvement

The system ensures fair comparison by:
- Using identical random seeds for both implementations
- Running on the same environments
- Using comparable hyperparameters
- Showing statistical significance through variance visualization

Sources: [graph_code/README.md:5-7](), [graph_code/run.py:10-92]()

## Summary

The performance analysis tools provide a comprehensive framework for evaluating and comparing PPO implementations:

1. **Data Generation**: Automated through `generate_data.bash`, running multiple training sessions
2. **Data Organization**: Structured hierarchically by environment and implementation
3. **Data Processing**: Extracting metrics and calculating statistics with `make_graph.py`
4. **Visualization**: Creating comparative performance plots with statistical significance

These tools enable both visual assessment and rigorous performance comparison, helping users understand the characteristics and effectiveness of the PPO implementation across different environments.

For information on actually training models, see [Training Process](#2.3).

Sources: [graph_code/README.md:1-41]()

---


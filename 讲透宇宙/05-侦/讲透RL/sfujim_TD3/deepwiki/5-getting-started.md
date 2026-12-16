<!-- source: DeepWiki mcp.deepwiki.com · repo sfujim/TD3 · page 5 Getting Started · fetched 2026-11-13 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)

</details>



This page provides a practical guide for setting up and running experiments with the TD3 (Twin Delayed Deep Deterministic Policy Gradients) repository. It covers installation requirements, basic usage patterns, command-line interface options, and how to interpret the experimental outputs.

For detailed information about the algorithm implementations, see [Algorithm Implementations](#2). For comprehensive documentation of the training pipeline and experiment management, see [Training and Experimentation](#3).

## Prerequisites and Dependencies

The TD3 repository requires specific versions of key dependencies to ensure reproducibility and compatibility with the research results.

### System Requirements

| Component | Version | Purpose |
|-----------|---------|---------|
| Python | 3.7 | Base runtime environment |
| PyTorch | 1.2 | Neural network training and inference |
| OpenAI Gym | Latest | Environment interface and API |
| MuJoCo | Latest | Physics simulation for continuous control |
| NumPy | Latest | Data processing and result storage |

### Environment Setup

The system is designed to work with MuJoCo continuous control environments through the OpenAI Gym interface. Ensure MuJoCo is properly installed and licensed before proceeding with experiments.

Sources: [README.md:6]()

## Quick Start Guide

The repository provides two primary usage patterns: running complete experimental suites for research reproducibility, or executing single environment experiments for development and testing.

### Complete Experimental Suite

For reproducing the paper results across all environments and seeds:

```bash
./run_experiments.sh
```

This command executes the full experimental protocol with 10 random seeds across 8 different MuJoCo environments, generating comprehensive comparative data.

### Single Environment Experiments

For targeted experimentation on specific environments:

```bash
python main.py --env HalfCheetah-v2
```

This approach allows for focused testing and hyperparameter exploration on individual environments.

### Basic Workflow Diagram

```mermaid
flowchart TD
    A["User Input"] --> B{"Experiment Type?"}
    B -->|"Full Suite"| C["./run_experiments.sh"]
    B -->|"Single Environment"| D["python main.py"]
    
    C --> E["run_experiments.sh"]
    E --> F["Multiple main.py calls"]
    F --> G["8 environments × 10 seeds"]
    
    D --> H["main.py"]
    H --> I["Single experiment"]
    
    G --> J["learning_curves/*.npy"]
    I --> J
    J --> K["Results Analysis"]
    
    style E fill:#f9f9f9
    style H fill:#f9f9f9
    style J fill:#e8f5e8
```

Sources: [README.md:9-16](), [main.py:35-53]()

## Command Line Interface

The `main.py` script provides extensive configuration options through command-line arguments, enabling fine-tuned control over training parameters and experimental conditions.

### Core Configuration Arguments

```mermaid
graph TB
    subgraph "Algorithm Selection"
        A["--policy"] --> B["TD3 (default)"]
        A --> C["DDPG"]
        A --> D["OurDDPG"]
    end
    
    subgraph "Environment Configuration"
        E["--env"] --> F["HalfCheetah-v2 (default)"]
        E --> G["Ant-v2, Hopper-v2, etc."]
        H["--seed"] --> I["Random seed (default: 0)"]
    end
    
    subgraph "Training Parameters"
        J["--max_timesteps"] --> K["1e6 (default)"]
        L["--start_timesteps"] --> M["25e3 (default)"]
        N["--eval_freq"] --> O["5e3 (default)"]
        P["--batch_size"] --> Q["256 (default)"]
    end
    
    subgraph "Algorithm-Specific"
        R["--policy_noise"] --> S["0.2 (TD3 only)"]
        T["--noise_clip"] --> U["0.5 (TD3 only)"]
        V["--policy_freq"] --> W["2 (TD3 only)"]
    end
    
    style B fill:#e8f5e8
    style K fill:#f0f0f0
    style S fill:#fff3e0
```

### Argument Reference Table

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--policy` | str | "TD3" | Algorithm selection: TD3, DDPG, or OurDDPG |
| `--env` | str | "HalfCheetah-v2" | OpenAI Gym environment name |
| `--seed` | int | 0 | Random seed for reproducibility |
| `--start_timesteps` | int | 25000 | Initial random exploration steps |
| `--eval_freq` | int | 5000 | Evaluation frequency in timesteps |
| `--max_timesteps` | int | 1000000 | Maximum training timesteps |
| `--expl_noise` | float | 0.1 | Gaussian exploration noise standard deviation |
| `--batch_size` | int | 256 | Training batch size |
| `--discount` | float | 0.99 | Reward discount factor |
| `--tau` | float | 0.005 | Target network update rate |
| `--policy_noise` | float | 0.2 | Target policy smoothing noise (TD3) |
| `--noise_clip` | float | 0.5 | Target policy noise clipping range (TD3) |
| `--policy_freq` | int | 2 | Delayed policy update frequency (TD3) |
| `--save_model` | flag | False | Enable model saving |
| `--load_model` | str | "" | Model file to load ("default" for auto-naming) |

Sources: [main.py:37-52]()

## Understanding Experimental Outputs

The system generates structured outputs in multiple formats to support both immediate monitoring and post-experiment analysis.

### File Organization Structure

```mermaid
graph TD
    A["Repository Root"] --> B["results/"]
    A --> C["models/"]
    A --> D["learning_curves/"]
    
    B --> E["{policy}_{env}_{seed}.npy"]
    C --> F["{policy}_{env}_{seed}"]
    D --> G["Environment Directories"]
    
    G --> H["Algorithm-specific Files"]
    H --> I["Seed-indexed Results"]
    
    E --> J["Evaluation Arrays"]
    J --> K["201 Data Points"]
    K --> L["Average Rewards"]
    
    style E fill:#e8f5e8
    style K fill:#f0f0f0
```

### Data Format Specification

Each experiment generates a NumPy array containing exactly **201 evaluation points**:

- **Index 0**: Initial random policy performance (unused in paper)
- **Indices 1-200**: Policy evaluations every 5,000 timesteps
- **Each evaluation**: Average reward over 10 episodes with no exploration
- **Total coverage**: 1,000,000 timesteps of training

### Evaluation Process Flow

```mermaid
sequenceDiagram
    participant T as "Training Loop"
    participant E as "eval_policy()"
    participant G as "Gym Environment"
    participant S as "Storage"
    
    T->>E: Every 5000 timesteps
    E->>G: Create eval environment
    G->>G: Set seed + 100
    
    loop 10 episodes
        E->>G: Reset environment
        loop Until episode done
            E->>G: Select action (no noise)
            G->>E: Return state, reward
        end
    end
    
    E->>E: Calculate average reward
    E->>T: Return performance
    T->>S: Append to evaluations list
    S->>S: Save as {policy}_{env}_{seed}.npy
```

### Example Output Files

```
results/
├── TD3_HalfCheetah-v2_0.npy    # Seed 0 results
├── TD3_HalfCheetah-v2_1.npy    # Seed 1 results
└── TD3_Ant-v2_0.npy            # Different environment

models/                          # Optional, if --save_model used
├── TD3_HalfCheetah-v2_0         # Model parameters
└── TD3_HalfCheetah-v2_0_actor   # Actor network
```

Sources: [README.md:25](), [main.py:13-32](), [main.py:148-152]()

## Common Usage Patterns

### Development and Testing

```bash
# Quick test on simple environment
python main.py --env InvertedPendulum-v2 --max_timesteps 100000

# Test different algorithm
python main.py --policy DDPG --env HalfCheetah-v2

# Save trained model
python main.py --env Hopper-v2 --save_model

# Load and continue training
python main.py --env Hopper-v2 --load_model default
```

### Hyperparameter Exploration

```bash
# Modify exploration noise
python main.py --env Walker2d-v2 --expl_noise 0.2

# Adjust TD3-specific parameters
python main.py --policy TD3 --policy_noise 0.1 --policy_freq 3

# Change evaluation frequency
python main.py --env Ant-v2 --eval_freq 10000
```

### Reproducibility Testing

```bash
# Test specific seed
python main.py --env HalfCheetah-v2 --seed 42

# Multiple seeds for statistics
for seed in {0..4}; do
    python main.py --env Hopper-v2 --seed $seed
done
```

Sources: [main.py:35-153]()

## Next Steps

After running initial experiments, explore the following areas for deeper understanding:

- **Algorithm Details**: See [TD3 Algorithm](#2.1) for implementation specifics and [DDPG Variants](#2.2) for comparison algorithms
- **Training Pipeline**: See [Training Pipeline](#3.1) for detailed training loop mechanics
- **Experiment Management**: See [Experiment Management](#3.2) for automated experiment orchestration
- **Results Analysis**: See [Results and Data Format](#3.3) for comprehensive output interpretation
- **Supporting Infrastructure**: See [Utilities and Infrastructure](#4.1) for ReplayBuffer and other components

The modular design of the repository allows for incremental exploration of these components based on your specific research or development needs.

Sources: [README.md:1-39]()
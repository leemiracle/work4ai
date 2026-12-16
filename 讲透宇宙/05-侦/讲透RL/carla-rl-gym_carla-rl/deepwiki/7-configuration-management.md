<!-- source: DeepWiki mcp.deepwiki.com · repo carla-rl-gym/carla-rl · page 7 Configuration Management · fetched 2026-12-07 -->

# Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [client/arguments.py](client/arguments.py)

</details>



## Purpose and Scope

This document covers the configuration management system in the CARLA RL framework, which provides a two-tier approach for configuring experiments, training parameters, and algorithm settings. The system separates model-specific configuration (handled through YAML files) from execution-specific parameters (handled through command-line arguments).

For information about setting up the development environment and Docker configuration, see [Development Environment](#8). For details about specific agent configurations, see [Reinforcement Learning Agents](#4).

## Configuration System Overview

The CARLA RL framework uses a dual configuration approach that separates concerns between reproducible model parameters and runtime execution settings.

### Configuration Architecture

```mermaid
graph TB
    subgraph "Configuration Sources"
        CLI["Command Line Arguments<br/>arguments.py"]
        YAML["YAML Config Files<br/>client/config/*.yaml"]
    end
    
    subgraph "Configuration Processing"
        PARSER["argparse.ArgumentParser<br/>get_args()"]
        LOADER["YAML Loader<br/>train.py"]
    end
    
    subgraph "Application Components"
        TRAIN["train.py<br/>Main Training Script"]
        AGENT["RL Agents<br/>A2C, PPO, etc."]
        BENCH["Benchmarking<br/>DrivingBenchmark"]
    end
    
    CLI --> PARSER
    YAML --> LOADER
    PARSER --> TRAIN
    LOADER --> TRAIN
    TRAIN --> AGENT
    TRAIN --> BENCH
    
    PARSER -.->|"Execution Parameters<br/>Intervals, Ports, Paths"| TRAIN
    LOADER -.->|"Model Parameters<br/>Hyperparameters, Architecture"| AGENT
```

**Configuration Separation Principle**

The system follows a clear separation of concerns:

| Configuration Type | Source | Purpose | Examples |
|-------------------|--------|---------|----------|
| **Model Configuration** | YAML files | Reproducible algorithm parameters | Learning rate, network architecture, optimizer settings |
| **Execution Configuration** | Command-line arguments | Runtime and infrastructure settings | Log intervals, save paths, port numbers |

Sources: [README.md:37-38](), [client/arguments.py:1-27]()

## Command-Line Arguments

The `arguments.py` module defines all command-line parameters that control training execution and infrastructure settings.

### Argument Categories

```mermaid
graph LR
    subgraph "Command Line Arguments"
        EXP["--experiment-name<br/>Experiment Identifier"]
        CONFIG["--config<br/>YAML File Path"]
        
        subgraph "Infrastructure"
            PORT["--starting-port<br/>CARLA Server Port"]
            CUDA["--no-cuda<br/>GPU Disable Flag"]
        end
        
        subgraph "Intervals"
            LOG["--log-interval<br/>Logging Frequency"]
            VIDEO["--video-interval<br/>Video Creation"]
            SAVE["--save-interval<br/>Checkpoint Saving"]
            EVAL["--eval-interval<br/>Evaluation Runs"]
        end
        
        subgraph "Persistence"
            SAVEDIR["--save-dir<br/>Output Directory"]
            RESUME["--resume-training<br/>Checkpoint Resume"]
        end
    end
    
    CONFIG -.->|"Points to"| YAML["YAML Config Files"]
```

### Core Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--experiment-name` | string | `'debug'` | Unique identifier for the experiment |
| `--config` | string | `None` | Path to YAML configuration file |
| `--starting-port` | int | `2000` | Starting port for CARLA server connection |
| `--save-dir` | string | `'./outputs'` | Directory for models, logs, and videos |

### Interval Controls

| Argument | Type | Default | Purpose |
|----------|------|---------|---------|
| `--log-interval` | int | `10` | Updates between log entries |
| `--video-interval` | int | `100` | Episodes between video recordings |
| `--save-interval` | int | `1000` | Updates between model checkpoints |
| `--eval-interval` | int | `None` | Updates between evaluation runs |

### Hardware and Persistence

| Argument | Type | Default | Purpose |
|----------|------|---------|---------|
| `--no-cuda` | flag | `False` | Disable CUDA training |
| `--resume-training` | string | `None` | Path to checkpoint for resuming |

Sources: [client/arguments.py:5-26]()

## YAML Configuration Files

YAML configuration files contain all model-specific and algorithm-specific parameters required to reproduce experimental results.

### Configuration File Structure

The framework includes several predefined configuration files in the `client/config/` directory:

```mermaid
graph TB
    subgraph "Configuration Hierarchy"
        BASE["base.yaml<br/>Common Parameters"]
        
        subgraph "Algorithm Configs"
            A2C["a2c.yaml<br/>Advantage Actor-Critic"]
            ACKTR["acktr.yaml<br/>Actor-Critic with Kronecker-Factored Trust Region"]
            PPO["ppo.yaml<br/>Proximal Policy Optimization"]
            HER["her.yaml<br/>Hindsight Experience Replay"]
        end
    end
    
    BASE -.->|"Extends/Inherits"| A2C
    BASE -.->|"Extends/Inherits"| ACKTR
    BASE -.->|"Extends/Inherits"| PPO
    BASE -.->|"Extends/Inherits"| HER
```

### Configuration Categories

YAML files typically contain the following parameter categories:

| Category | Purpose | Examples |
|----------|---------|----------|
| **Agent Configuration** | RL algorithm settings | Learning rate, discount factor, entropy coefficient |
| **Network Architecture** | Neural network structure | Hidden layers, activation functions, layer sizes |
| **Training Parameters** | Training procedure settings | Batch size, number of steps, rollout length |
| **Environment Settings** | CARLA-specific parameters | Action space, observation preprocessing, reward shaping |

### Example Usage Patterns

```bash
# Train with A2C configuration
python client/train.py --config client/config/a2c.yaml

# Train with PPO configuration and custom experiment name
python client/train.py --config client/config/ppo.yaml --experiment-name ppo_town01_experiment

# Resume training from checkpoint
python client/train.py --config client/config/a2c.yaml --resume-training ./outputs/model_checkpoint.pt
```

Sources: [README.md:35](), [README.md:46-60]()

## Hyperparameter Tuning

The framework provides tools for systematic hyperparameter exploration through parallel testing.

### Hyperparameter Testing Pipeline

```mermaid
sequenceDiagram
    participant User as "User"
    participant Script as "test_hyperparameters_parallel.py"
    participant Config as "Base Config YAML"
    participant Train as "train.py Instances"
    participant Results as "Results Collection"
    
    User->>Script: "Execute with parameter ranges"
    Script->>Config: "Load base configuration"
    Script->>Script: "Generate parameter combinations"
    
    loop "For each parameter combination"
        Script->>Train: "Launch training with modified config"
        Train->>Results: "Write metrics and logs"
    end
    
    Script->>Results: "Aggregate and compare results"
    Script->>User: "Report best configurations"
```

### Hyperparameter Override System

The hyperparameter tuning script allows overriding specific parameters from the base configuration:

| Override Type | Mechanism | Use Case |
|---------------|-----------|----------|
| **Learning Rate** | Command-line parameter | Test different optimization speeds |
| **Network Architecture** | Config modification | Experiment with model complexity |
| **Training Length** | Parameter substitution | Compare convergence rates |
| **Environment Settings** | Config override | Test robustness across scenarios |

Sources: [README.md:41-42]()

## Configuration Integration

### Training Script Integration

```mermaid
graph TB
    subgraph "train.py Initialization"
        START["Script Start"]
        ARGS["Parse Arguments<br/>get_args()"]
        YAML_LOAD["Load YAML Config<br/>config file"]
        MERGE["Merge Configurations"]
        
        subgraph "Component Initialization"
            AGENT_INIT["Initialize Agent<br/>with config parameters"]
            ENV_INIT["Setup CARLA Environment<br/>with execution parameters"]
            LOG_INIT["Setup Logging<br/>with interval settings"]
        end
    end
    
    START --> ARGS
    ARGS --> YAML_LOAD
    YAML_LOAD --> MERGE
    MERGE --> AGENT_INIT
    MERGE --> ENV_INIT
    MERGE --> LOG_INIT
    
    ARGS -.->|"--config path"| YAML_LOAD
    ARGS -.->|"Execution settings"| ENV_INIT
    ARGS -.->|"Logging intervals"| LOG_INIT
    YAML_LOAD -.->|"Model parameters"| AGENT_INIT
```

### Configuration Validation

The system performs automatic validation and setup:

| Validation | Location | Purpose |
|------------|----------|---------|
| **CUDA Availability** | `arguments.py:25` | Automatically detect and configure GPU usage |
| **Config File Existence** | `train.py` loading | Verify YAML file accessibility |
| **Port Availability** | CARLA client connection | Ensure server communication |
| **Directory Creation** | Output path setup | Create necessary directories for results |

Sources: [client/arguments.py:25]()

## Best Practices

### Configuration Management Guidelines

| Practice | Rationale | Implementation |
|----------|-----------|----------------|
| **Separate Model from Execution** | Ensure reproducibility | Use YAML for model params, CLI args for execution |
| **Version Control Configs** | Track experimental changes | Commit YAML files with descriptive names |
| **Document Parameter Changes** | Maintain experiment history | Use meaningful experiment names and comments |
| **Validate Configurations** | Prevent runtime errors | Test configs with short runs before full training |

### Recommended Workflow

1. **Start with Base Configuration**: Copy `base.yaml` for new experiments
2. **Modify Algorithm Parameters**: Adjust learning rates, network architecture in YAML
3. **Set Execution Parameters**: Use command-line args for logging, saving intervals
4. **Test Configuration**: Run short experiments to validate setup
5. **Run Full Training**: Execute with validated configuration
6. **Document Results**: Save configurations with experimental results

Sources: [README.md:37-42]()

---


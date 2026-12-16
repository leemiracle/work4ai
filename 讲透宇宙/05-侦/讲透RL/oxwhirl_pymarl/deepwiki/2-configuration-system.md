<!-- source: DeepWiki mcp.deepwiki.com · repo oxwhirl/pymarl · page 2 Configuration System · fetched 2026-11-13 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config/default.yaml](src/config/default.yaml)

</details>



The PyMARL Configuration System provides a flexible, structured method for defining and customizing experiment parameters. This system allows users to control all aspects of their multi-agent reinforcement learning experiments without modifying code directly. For specific details about configuring environments, see [Environment Configuration](#2.1). For algorithm-specific configuration details, see [Algorithm Configuration](#2.2).

## Overview

The configuration system in PyMARL organizes settings hierarchically through YAML files. It follows a layered approach that combines default settings with specialized configuration files and command-line overrides.

```mermaid
flowchart TD
    A["Command Line Arguments"] --> B["main.py"]
    B -->|"Parse Arguments"| C["Load Configurations"]
    C -->|"--env-config"| D["Environment Config"]
    C -->|"--config"| E["Algorithm Config"]
    
    subgraph "Environment Configs"
        D --> SC2["sc2.yaml"]
        D --> SC2Beta["sc2_beta.yaml"]
    end
    
    subgraph "Algorithm Configs"
        E --> QMIX["qmix.yaml"]
        E --> VDN["vdn.yaml"]
        E --> COMA["coma.yaml"]
        E --> IQL["iql.yaml"]
        E --> QTRAN["qtran.yaml"]
    end
    
    F["default.yaml"] --> G["Base Configuration"]
    SC2 --> G
    SC2Beta --> G
    QMIX --> G
    VDN --> G
    COMA --> G
    IQL --> G
    QTRAN --> G
    
    G --> H["Complete Configuration"]
    H --> I["Sacred Experiment"]
```

Sources: [src/config/default.yaml]()

## Default Configuration

The default configuration file (`default.yaml`) serves as the foundation for all experiments and contains baseline settings across several categories:

### PyMARL Options

These settings control the basic behavior of the PyMARL framework:

```
runner: "episode"            # Runner type
mac: "basic_mac"             # Multi-agent controller
env: "sc2"                   # Default environment
batch_size_run: 1            # Parallel environment count
test_nepisode: 20            # Test episode count
test_interval: 2000          # Testing frequency
```

### Logging Options

These settings define how experiment results are saved and monitored:

```
use_tensorboard: False       # TensorBoard integration
save_model: False            # Model checkpointing
save_model_interval: 2000000 # Checkpoint frequency
checkpoint_path: ""          # Load model from path
local_results_path: "results" # Results storage location
```

### RL Hyperparameters

These settings control the learning algorithm behavior:

```
gamma: 0.99                  # Discount factor
batch_size: 32               # Training batch size
buffer_size: 32              # Replay buffer capacity
lr: 0.0005                   # Learning rate for agents
critic_lr: 0.0005            # Learning rate for critics
grad_norm_clip: 10           # Gradient clipping threshold
```

### Agent Parameters

These settings define the agent architecture and inputs:

```
agent: "rnn"                 # Agent network architecture
rnn_hidden_dim: 64           # RNN hidden dimension
obs_agent_id: True           # Include agent ID in observations
obs_last_action: True        # Include last action in observations
```

Sources: [src/config/default.yaml:3-47]()

## Configuration Mapping to Code

The configuration parameters directly influence which code components are used in an experiment. The following diagram illustrates how key configuration values map to code entities:

```mermaid
graph TD
    subgraph "Configuration Parameters"
        Runner["runner: 'episode'"]
        MAC["mac: 'basic_mac'"]
        Env["env: 'sc2'"]
        Agent["agent: 'rnn'"]
        UseReplayBuffer["buffer_size: 32"]
    end
    
    subgraph "Code Components"
        RunnerClass["EpisodeRunner class"]
        MACClass["BasicMAC class"]
        EnvClass["SC2Env class"]
        AgentClass["RNNAgent class"]
        ReplayBuffer["ReplayBuffer class"]
    end
    
    Runner --> RunnerClass
    MAC --> MACClass
    Env --> EnvClass
    Agent --> AgentClass
    UseReplayBuffer --> ReplayBuffer
```

Sources: [src/config/default.yaml:4-7](), [src/config/default.yaml:40-41]()

## Configuration Loading Sequence

When launching PyMARL, the configuration system follows this sequence:

1. Parse command-line arguments
2. Load `default.yaml` as the base configuration
3. Load environment-specific configuration (e.g., `sc2.yaml`) based on `--env-config`
4. Load algorithm-specific configuration (e.g., `qmix.yaml`) based on `--config`
5. Merge configurations with later ones overriding earlier ones
6. Apply any direct command-line overrides
7. Initialize Sacred experiment with the complete configuration

```mermaid
sequenceDiagram
    participant User
    participant Main as "main.py"
    participant Default as "default.yaml"
    participant EnvConfig as "Environment Config"
    participant AlgConfig as "Algorithm Config"
    participant Sacred as "Sacred Experiment"
    
    User->>Main: Run with args
    Main->>Default: Load base config
    Main->>EnvConfig: Load based on --env-config
    Main->>AlgConfig: Load based on --config
    Main->>Main: Merge configurations
    Main->>Main: Apply command-line overrides
    Main->>Sacred: Initialize with config
    Sacred->>User: Run experiment
```

Sources: [src/config/default.yaml]()

## Command-Line Usage

The configuration system can be controlled via command-line arguments:

```
python src/main.py --config=qmix --env-config=sc2 with env_args.map_name=3m
```

Key command-line parameters:

- `--config`: Specifies which algorithm configuration to use
- `--env-config`: Specifies which environment configuration to use
- `with key=value`: Directly override specific configuration settings
- `--checkpoint_path`: Load a saved model (for evaluation or continued training)
- `--save_replay`: Save StarCraft II replays (with loaded checkpoint)

Sources: [src/config/default.yaml:21-27]()

## Configuration Categories

The full configuration is divided into logical sections:

| Category | Description | Example Parameters |
|----------|-------------|-------------------|
| PyMARL Options | Core framework settings | runner, mac, env, batch_size_run |
| Logging Options | Results and model saving | use_tensorboard, save_model, checkpoint_path |
| RL Hyperparameters | Learning algorithm parameters | gamma, batch_size, lr, grad_norm_clip |
| Agent Parameters | Agent architecture and inputs | agent, rnn_hidden_dim, obs_agent_id |
| Experiment Parameters | Experiment identification | repeat_id, label |
| Environment Arguments | Environment-specific settings | env_args.map_name, env_args.seed |

Sources: [src/config/default.yaml:3-47]()

## Sacred Integration

PyMARL uses Sacred for experiment management, which provides:

1. Automatic logging of all configuration parameters
2. Metrics tracking and result storage
3. Experiment organization and reproducibility

The configuration system directly feeds into Sacred's experiment infrastructure, ensuring all parameters are properly tracked and available for analysis.

Sources: [src/config/default.yaml:45-47]()

## Extending the Configuration System

To add custom parameters:

1. For global defaults: Modify `default.yaml`
2. For environment-specific settings: Create/modify environment config files
3. For algorithm-specific settings: Create/modify algorithm config files
4. For temporary changes: Use command-line overrides

When adding new components that require configuration, follow the existing pattern of reading values from the configuration dictionary provided by Sacred.

Sources: [src/config/default.yaml]()

---


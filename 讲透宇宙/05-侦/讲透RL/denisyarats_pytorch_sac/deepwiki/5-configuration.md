<!-- source: DeepWiki mcp.deepwiki.com · repo denisyarats/pytorch_sac · page 5 Configuration · fetched 2026-12-07 -->

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/agent/sac.yaml](config/agent/sac.yaml)
- [config/train.yaml](config/train.yaml)

</details>



This page provides a comprehensive overview of the configuration system used in the PyTorch SAC implementation. The project uses Hydra, a powerful configuration framework that enables modular, composable, and hierarchical configuration management. For specific details about training parameters or agent configuration options, see [Training Configuration](#5.1) and [Agent Configuration](#5.2) respectively.

## Configuration System Overview

The PyTorch SAC implementation uses YAML-based configuration files that define all parameters for training runs and agent behavior. The configuration system serves several key purposes:

- Defines hyperparameters for the SAC algorithm
- Specifies environment settings
- Controls training loop behavior
- Configures logging and output directories
- Enables reproducible experiments through consistent parameter management

```mermaid
graph TD
    subgraph "Configuration System"
        ConfigFiles["Configuration Files"]
        HydraCore["Hydra Core"]
        CommandLine["Command Line Overrides"]
        ConfigObject["Composed Config Object"]
    end
    
    subgraph "Code Components"
        Train["train.py"]
        SACAgent["agent/sac.py"]
        Environment["Environment Setup"]
        ReplayBuffer["replay_buffer.py"]
        Logger["logger.py"]
    end
    
    ConfigFiles --> HydraCore
    CommandLine --> HydraCore
    HydraCore --> ConfigObject
    
    ConfigObject --> Train
    ConfigObject --> SACAgent
    ConfigObject --> Environment
    ConfigObject --> ReplayBuffer
    ConfigObject --> Logger
```

Sources: [config/train.yaml:1-34](), [config/agent/sac.yaml:1-40]()

## Configuration Files Structure

The configuration is organized into multiple YAML files with a hierarchical relationship:

```mermaid
graph TD
    subgraph "Configuration Files"
        TrainYAML["config/train.yaml"]
        AgentFolder["config/agent/"]
        SACYaml["config/agent/sac.yaml"]
    end
    
    TrainYAML -->|"imports via defaults: [agent: sac]"| SACYaml
    AgentFolder -->|"contains"| SACYaml
    
    subgraph "Configuration Components"
        TrainConfig["Training Parameters"]
        EnvConfig["Environment Settings"]
        LogConfig["Logging Settings"]
        HydraConfig["Hydra Output Settings"]
        
        AgentConfig["Agent Parameters"]
        CriticConfig["Critic Network Params"]
        ActorConfig["Actor Network Params"]
    end
    
    TrainYAML --> TrainConfig
    TrainYAML --> EnvConfig
    TrainYAML --> LogConfig
    TrainYAML --> HydraConfig
    
    SACYaml --> AgentConfig
    SACYaml --> CriticConfig
    SACYaml --> ActorConfig
```

Sources: [config/train.yaml:1-34](), [config/agent/sac.yaml:1-40]()

### Main Configuration Files

The configuration system consists of two primary files:

1. **Training Configuration** (`config/train.yaml`): Contains high-level training parameters, environment settings, evaluation settings, and output directory configuration.

2. **Agent Configuration** (`config/agent/sac.yaml`): Contains parameters specific to the SAC agent, including network architectures, learning rates, and algorithm-specific parameters.

## Key Configuration Parameters

The following tables summarize the most important configuration parameters in each file:

### Training Configuration Parameters

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `env` | `cheetah_run` | Environment name to use for training |
| `num_train_steps` | `1e6` | Total number of training steps |
| `replay_buffer_capacity` | `${num_train_steps}` | Size of replay buffer (references num_train_steps) |
| `num_seed_steps` | `5000` | Initial random steps to fill replay buffer |
| `eval_frequency` | `10000` | How often to run evaluation episodes |
| `num_eval_episodes` | `10` | Number of episodes for each evaluation |
| `device` | `cuda` | Device to use for training (cuda or cpu) |
| `log_frequency` | `10000` | How often to log training metrics |
| `seed` | `1` | Random seed for reproducibility |

Sources: [config/train.yaml:4-27]()

### Agent Configuration Parameters

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `agent.name` | `sac` | Name identifier for the agent |
| `agent.class` | `agent.sac.SACAgent` | Python class path for the agent |
| `discount` | `0.99` | Discount factor for future rewards |
| `init_temperature` | `0.1` | Initial entropy temperature parameter |
| `batch_size` | `1024` | Batch size for training updates |
| `actor_lr` | `1e-4` | Learning rate for actor network |
| `critic_lr` | `1e-4` | Learning rate for critic networks |
| `alpha_lr` | `1e-4` | Learning rate for temperature parameter |
| `critic_tau` | `0.005` | Soft update coefficient for target networks |

Sources: [config/agent/sac.yaml:1-23]()

### Network Configuration Parameters

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `hidden_dim` | `1024` | Hidden dimension for both actor and critic networks |
| `hidden_depth` | `2` | Number of hidden layers in networks |
| `log_std_bounds` | `[-5, 2]` | Min/max bounds for the log standard deviation in actor |

Sources: [config/agent/sac.yaml:25-40]()

## Configuration Flow and Parameter Resolution

The configuration system uses Hydra's parameter interpolation to reference values defined elsewhere in the configuration. This diagram illustrates how parameters flow through the system:

```mermaid
flowchart TD
    subgraph "Parameter Resolution"
        CLI["Command Line Arguments"]
        YAML["YAML Files"]
        Hydra["Hydra Configuration Engine"]
        Config["Resolved Configuration Object"]
        
        YAML --> Hydra
        CLI -->|"Overrides"| Hydra
        Hydra -->|"Resolves Interpolations\n${...}"| Config
    end
    
    subgraph "Key Interpolations"
        ReplayBuffer["replay_buffer_capacity: ${num_train_steps}"]
        DeviceInterp["device: ${device}"]
        ObsDimInterp["obs_dim: ${agent.params.obs_dim}"]
        ActionDimInterp["action_dim: ${agent.params.action_dim}"]
        OutputDir["dir: ./exp/${now:%Y.%m.%d}/${now:%H%M}_${agent.name}_${experiment}"]
    end
    
    Config -->|"Contains resolved values of"| ReplayBuffer
    Config -->|"Contains resolved values of"| DeviceInterp
    Config -->|"Contains resolved values of"| ObsDimInterp
    Config -->|"Contains resolved values of"| ActionDimInterp
    Config -->|"Contains resolved values of"| OutputDir
```

Sources: [config/train.yaml:10](), [config/train.yaml:31-34](), [config/agent/sac.yaml:8](), [config/agent/sac.yaml:28-29](), [config/agent/sac.yaml:36-37]()

## Dynamic Parameters

Some parameters are marked with `???` in the configuration files and are populated dynamically at runtime:

- `obs_dim`: Observation dimension, determined from the environment
- `action_dim`: Action dimension, determined from the environment
- `action_range`: Min/max action values, determined from the environment

These parameters are set by the training script after environment initialization and before agent creation.

Sources: [config/agent/sac.yaml:5-7]()

## Hydra Features Used

The configuration system leverages several Hydra features:

1. **Defaults**: The main configuration includes the agent configuration through the `defaults` directive
   ```yaml
   defaults:
       - agent: sac
   ```

2. **Interpolation**: References to other configuration values using `${...}` syntax
   ```yaml
   replay_buffer_capacity: ${num_train_steps}
   ```

3. **Structured Output Directories**: Automatic creation of timestamped experiment directories
   ```yaml
   hydra:
       name: ${env}
       run:
           dir: ./exp/${now:%Y.%m.%d}/${now:%H%M}_${agent.name}_${experiment}
   ```

4. **Command Line Overrides**: The ability to override any configuration parameter from the command line

Sources: [config/train.yaml:1-2](), [config/train.yaml:10](), [config/train.yaml:31-34]()

## Configuration Usage in Training Loop

The following diagram illustrates how the configuration parameters are used throughout the training process:

```mermaid
sequenceDiagram
    participant Train as "train.py"
    participant Environment
    participant SAC as "SACAgent"
    participant Replay as "ReplayBuffer"
    participant Logger
    
    Note over Train: Load Configuration
    
    Train->>Environment: Create(env_name=config.env)
    Environment-->>Train: Return environment instance
    
    Train->>Train: Populate dynamic parameters<br>(obs_dim, action_dim, action_range)
    
    Train->>SAC: Create(agent_cfg=config.agent)
    Train->>Replay: Create(capacity=config.replay_buffer_capacity)
    Train->>Logger: Create(logdir=hydra.run.dir, log_frequency=config.log_frequency)
    
    Note over Train: Start Training Loop
    
    loop For num_seed_steps
        Train->>Environment: Take random actions
        Train->>Replay: Add experiences
    end
    
    loop For remaining num_train_steps
        Train->>SAC: Select action(obs)
        Train->>Environment: Step(action)
        Train->>Replay: Add experience
        
        Train->>Replay: Sample batch(batch_size=config.agent.batch_size)
        Train->>SAC: Update(batch)
        
        critical Evaluation (every eval_frequency steps)
            Train->>Environment: Run eval_episodes
            Train->>Logger: Log eval metrics
        end
    end
```

Sources: [config/train.yaml:4-15](), [config/agent/sac.yaml:22]()

## Customizing Configuration

To customize the configuration for your own experiments, you can:

1. **Modify Configuration Files**: Edit the YAML files directly to change default parameters
2. **Command Line Overrides**: Override parameters when launching training, for example:
   ```bash
   python train.py env=humanoid_walk seed=42 agent.params.batch_size=512
   ```
3. **Create New Configuration Files**: Create specialized configurations for different experiments or environments

---


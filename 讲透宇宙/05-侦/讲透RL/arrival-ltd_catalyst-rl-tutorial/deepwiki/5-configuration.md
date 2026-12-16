<!-- source: DeepWiki mcp.deepwiki.com · repo arrival-ltd/catalyst-rl-tutorial · page 5 Configuration · fetched 2026-12-07 -->

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/config.yml](configs/config.yml)
- [configs/config_inference.yml](configs/config_inference.yml)
- [scripts/prepare_configs.sh](scripts/prepare_configs.sh)

</details>



This page provides an overview of the configuration system used in the Catalyst RL Tutorial repository. The configuration system allows you to customize various aspects of the environment, agent architecture, and training/inference parameters without modifying the code. For detailed information about specific training settings, see [Training Configuration](#5.1), and for inference settings, see [Inference Configuration](#5.2).

## Configuration System Overview

The Catalyst RL Tutorial uses YAML configuration files to define all aspects of the reinforcement learning system. These configuration files provide a declarative way to specify the environment, agent architecture, algorithm parameters, and training/inference settings.

```mermaid
flowchart TD
    subgraph "Configuration Files"
        config["config.yml\n(Training)"]
        config_inference["config_inference.yml\n(Inference)"]
    end
    
    subgraph "Configuration Processor"
        prepare_configs["prepare_configs.sh"]
    end
    
    subgraph "Environment Variables"
        LOGDIR["LOGDIR"]
        DBPORT["DBPORT"]
        EXP_CONFIG["EXP_CONFIG"]
    end
    
    subgraph "Runtime Components"
        Trainer["Trainer"]
        Sampler["Sampler"]
        Environment["CoppeliaSimEnvWrapper"]
        Agent["TD3 Agent"]
        MongoDB["MongoDB"]
    end
    
    LOGDIR --> prepare_configs
    DBPORT --> prepare_configs
    EXP_CONFIG --> prepare_configs
    
    prepare_configs --> config
    prepare_configs --> config_inference
    
    config --> Trainer
    config --> Sampler
    config --> Environment
    config --> Agent
    config --> MongoDB
    
    config_inference --> Sampler
    config_inference --> Environment
    config_inference --> Agent
```

Sources: [configs/config.yml](), [configs/config_inference.yml](), [scripts/prepare_configs.sh]()

## Configuration File Structure

The configuration files are organized into several main sections, each controlling different aspects of the system:

| Section | Purpose |
|---------|---------|
| `args` | General arguments like log directory and execution mode |
| `db` | Database configuration for storing experiences |
| `environment` | Environment specification |
| `agents` | Actor and critic network architectures |
| `algorithm` | RL algorithm parameters (TD3) |
| `trainer` | Training process parameters |
| `sampler` | Experience collection parameters |

Sources: [configs/config.yml:1-124](), [configs/config_inference.yml:1-104]()

Let's look at the structure of these configuration files in more detail:

```mermaid
classDiagram
    class ConfigYML {
        args
        db
        environment
        agents
        algorithm
        trainer
        sampler
    }
    
    class ConfigInferenceYML {
        args
        environment
        agents
        algorithm
        sampler
    }
    
    class Args {
        logdir: string
        expdir: string
        vis: int
        infer: int
        valid: int
        train: int
        resume: string
    }
    
    class DB {
        db: string
        port: int
        prefix: string
    }
    
    class Environment {
        environment: string
    }
    
    class Agents {
        actor: ActorConfig
        critic: CriticConfig
    }
    
    class Algorithm {
        algorithm: string
        n_step: int
        gamma: float
        actor_tau: float
        critic_tau: float
        num_critics: int
        action_noise_std: float
        action_noise_clip: float
        critic_loss_params: object
        actor_optimizer_params: object
        critic_optimizer_params: object
        actor_grad_clip_params: object
    }
    
    class Trainer {
        batch_size: int
        num_workers: int
        epoch_len: int
        replay_buffer_size: int
        replay_buffer_mode: string
        min_num_transitions: int
        save_period: int
        weights_sync_period: int
        target_update_period: int
        max_updates_per_sample: int
    }
    
    class Sampler {
        weights_sync_period: int
        exploration_params: list
    }
    
    ConfigYML --> Args
    ConfigYML --> DB
    ConfigYML --> Environment
    ConfigYML --> Agents
    ConfigYML --> Algorithm
    ConfigYML --> Trainer
    ConfigYML --> Sampler
    
    ConfigInferenceYML --> Args
    ConfigInferenceYML --> Environment
    ConfigInferenceYML --> Agents
    ConfigInferenceYML --> Algorithm
    ConfigInferenceYML --> Sampler
```

Sources: [configs/config.yml:1-124](), [configs/config_inference.yml:1-104]()

## Main Configuration Sections

### Args Section

The `args` section contains general configuration parameters:

```yaml
args:
  logdir: ./logs/rl-gym-td3  # Directory for storing logs
  expdir: src                # Experiment directory
  vis: 0                     # Visualization flag
  infer: 0                   # Inference mode flag
  valid: 0                   # Validation mode flag
  train: 1                   # Training mode flag
```

For inference configuration, there's an additional `resume` parameter to specify the path to a pretrained model:

```yaml
args:
  # ...
  resume:  # path to converged policy
```

Sources: [configs/config.yml:1-9](), [configs/config_inference.yml:1-10]()

### Environment Section

The `environment` section specifies the environment wrapper class:

```yaml
environment:
  environment: CoppeliaSimEnvWrapper
```

Sources: [configs/config.yml:15-16](), [configs/config_inference.yml:11-12]()

### Agents Section

The `agents` section defines the architecture of the actor and critic networks:

#### Actor Configuration

```yaml
agents:
  actor:
    agent: UR5Actor
    
    state_net_params:
      image_net_params:
        history_len: 1
        channels: [16, 32, 32, 32, 16]
        use_bias: True
        use_groups: False
        use_normalization: True
        use_dropout: False
        activation: ReLU
      main_net_params:
        features: [256, 256]
        use_bias: False
        use_normalization: False
        use_dropout: False
        activation: ReLU
    policy_head_params:
      in_features: 256
      policy_type: null
      out_activation: Tanh
```

#### Critic Configuration

```yaml
agents:
  critic:
    agent: UR5StateActionCritic
    
    state_action_net_params:
      image_net_params:
        history_len: 1
        channels: [16, 32, 32, 32, 16]
        use_bias: True
        use_groups: False
        use_normalization: True
        use_dropout: False
        activation: ReLU
      action_net_params:
        features: [64, 64]
        use_bias: False
        use_normalization: False
        use_dropout: False
        activation: ReLU
      main_net_params:
        features: [256, 256]
        use_bias: False
        use_normalization: False
        use_dropout: False
        activation: ReLU
    value_head_params:
      in_features: 256
      out_features: 1
```

Sources: [configs/config.yml:18-70](), [configs/config_inference.yml:14-65]()

### Algorithm Section

The `algorithm` section configures the TD3 reinforcement learning algorithm:

```yaml
algorithm:
  algorithm: TD3
  
  n_step: 1
  gamma: 0.99
  actor_tau: 0.01
  critic_tau: 0.01
  
  num_critics: 2
  action_noise_std: 0.1
  action_noise_clip: 0.5
  
  critic_loss_params:
    criterion: HuberLoss
    clip_delta: 1.0
  
  actor_optimizer_params:
    optimizer: Adam
    lr: 0.0003
  critic_optimizer_params:
    optimizer: Adam
    lr: 0.0003
  
  actor_grad_clip_params:
    func: clip_grad_value_
    clip_value: 1.0
```

Sources: [configs/config.yml:72-98](), [configs/config_inference.yml:68-93]()

### Trainer Section

The `trainer` section is only present in the training configuration and defines parameters for the training process:

```yaml
trainer:
  batch_size: 16              # Number of transitions per batch
  num_workers: 4              # Number of parallel workers
  epoch_len: 250              # Number of batches per epoch
  
  replay_buffer_size: 1000000 # Maximum transitions in buffer
  replay_buffer_mode: memmap  # Storage mode for replay buffer
  min_num_transitions: 2000   # Minimum transitions before training
  
  save_period: 50             # Epochs between model saves
  weights_sync_period: 1      # Epochs between weight syncs
  target_update_period: 1     # Batches between target network updates
  
  max_updates_per_sample: 32  # Maximum updates for each sample
```

Sources: [configs/config.yml:99-113]()

### Sampler Section

The `sampler` section defines parameters for collecting experiences:

```yaml
sampler:
  weights_sync_period: 1       # Period for syncing weights
  
  exploration_params:          # Exploration strategies
    - exploration: GaussNoise  # Gaussian noise exploration
      probability: 0.9         # 90% probability to use this strategy
      sigma: 0.1               # Standard deviation of noise
    
    - exploration: NoExploration  # No exploration
      probability: 0.1           # 10% probability to use this strategy
```

Sources: [configs/config.yml:114-124](), [configs/config_inference.yml:95-104]()

## Configuration Processing

The configuration files are processed by the `prepare_configs.sh` script before being used by the system. This script modifies the configuration files based on environment variables:

```mermaid
flowchart LR
    subgraph "Environment Variables"
        DBPORT["DBPORT\n(Database Port)"]
        LOGDIR["LOGDIR\n(Log Directory)"]
        EXP_CONFIG["EXP_CONFIG\n(Config File Path)"]
    end
    
    subgraph "Script Actions"
        A["Set Default Values\nif Not Provided"]
        B["Create Directories\nfor Logs and MongoDB"]
        C["Update MongoDB Config"]
        D["Update Experiment Config"]
        E["Export TB_LOGDIR\nfor TensorBoard"]
    end
    
    subgraph "Configuration Files"
        F["config.yml or\nconfig_inference.yml"]
        G["_mongod.conf"]
    end
    
    DBPORT --> A
    LOGDIR --> A
    EXP_CONFIG --> A
    
    A --> B
    B --> C
    C --> G
    B --> D
    D --> F
    B --> E
```

The script performs the following actions:

1. Sets default values for environment variables if not provided
2. Creates necessary directories for logs and MongoDB data
3. Updates the MongoDB configuration file
4. Updates the experiment configuration file with the correct log directory and database port
5. Exports the TensorBoard log directory as an environment variable

Sources: [scripts/prepare_configs.sh:1-31]()

## Differences Between Training and Inference Configurations

The main differences between the training configuration (`config.yml`) and the inference configuration (`config_inference.yml`) are:

| Feature | Training Configuration | Inference Configuration |
|---------|------------------------|-------------------------|
| Execution Mode | `train: 1, infer: 0` | `train: 0, infer: 1` |
| Model Loading | Not specified | `resume` path for loading a trained model |
| DB Configuration | Included | Not included (not needed for inference) |
| Trainer Section | Included | Not included (not needed for inference) |

Sources: [configs/config.yml:1-9, 10-14, 99-113](), [configs/config_inference.yml:1-10]()

## Configuration and Code Relationship

The configuration values directly map to the components in the codebase. Here's how the configuration sections relate to the code:

```mermaid
flowchart TD
    subgraph "Configuration Sections"
        args["args"]
        env["environment"]
        agents["agents"]
        algorithm["algorithm"]
        trainer["trainer"]
        sampler["sampler"]
    end
    
    subgraph "Code Components"
        CoppeliaSimEnvWrapper["CoppeliaSimEnvWrapper"]
        UR5Actor["UR5Actor"]
        UR5StateActionCritic["UR5StateActionCritic"]
        TD3["TD3Algorithm"]
        TrainerComponent["Trainer"]
        SamplerComponent["Sampler"]
        MongoDB["MongoDB"]
    end
    
    args --> TrainerComponent
    args --> SamplerComponent
    
    env --> CoppeliaSimEnvWrapper
    
    agents --> UR5Actor
    agents --> UR5StateActionCritic
    
    algorithm --> TD3
    
    trainer --> TrainerComponent
    trainer --> MongoDB
    
    sampler --> SamplerComponent
```

## Customizing Configurations

To customize the configuration for your needs:

1. **Environment Settings**: Modify the `environment` section to configure the simulation environment
2. **Neural Network Architecture**: Modify the `agents` section to adjust network architectures
3. **Algorithm Parameters**: Modify the `algorithm` section to tune TD3 hyperparameters
4. **Training Process**: Modify the `trainer` section to adjust batch sizes, replay buffer, etc.
5. **Exploration Strategy**: Modify the `sampler` section to change exploration behavior

When making changes to the configuration, consider the following best practices:

1. Create a backup of the original configuration file before making changes
2. Make changes incrementally and test after each change
3. Use environment variables with `prepare_configs.sh` for parameters that change frequently
4. For significant architectural changes, reference the agent implementations to ensure compatibility

---


<!-- source: DeepWiki mcp.deepwiki.com · repo ugr-sail/sinergym · page 10 Advanced Topics · fetched 2026-12-07 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/pages/modules/sinergym.utils.wrappers.ReduceObservationWrapper.rst](docs/source/pages/modules/sinergym.utils.wrappers.ReduceObservationWrapper.rst)
- [docs/source/pages/usage-example.rst](docs/source/pages/usage-example.rst)
- [examples/basic_example.ipynb](examples/basic_example.ipynb)
- [examples/change_environment.ipynb](examples/change_environment.ipynb)
- [examples/drl.ipynb](examples/drl.ipynb)
- [examples/logging_unused_variables.ipynb](examples/logging_unused_variables.ipynb)
- [examples/personalize_loggerwrapper.ipynb](examples/personalize_loggerwrapper.ipynb)
- [examples/rule_controller_example.ipynb](examples/rule_controller_example.ipynb)
- [examples/wrappers_examples.ipynb](examples/wrappers_examples.ipynb)
- [scripts/train/sweep_confs/launch_agent.py](scripts/train/sweep_confs/launch_agent.py)
- [scripts/train/sweep_confs/launch_agent_conf.yaml](scripts/train/sweep_confs/launch_agent_conf.yaml)
- [scripts/train/sweep_confs/sweep_examples/A2C_sweep_example.yaml](scripts/train/sweep_confs/sweep_examples/A2C_sweep_example.yaml)
- [scripts/train/sweep_confs/sweep_examples/DDPG_sweep_example.yaml](scripts/train/sweep_confs/sweep_examples/DDPG_sweep_example.yaml)
- [scripts/train/sweep_confs/sweep_examples/DQN_sweep_example.yaml](scripts/train/sweep_confs/sweep_examples/DQN_sweep_example.yaml)
- [scripts/train/sweep_confs/sweep_examples/PPO_sweep_example.yaml](scripts/train/sweep_confs/sweep_examples/PPO_sweep_example.yaml)
- [scripts/train/sweep_confs/sweep_examples/SAC_sweep_example.yaml](scripts/train/sweep_confs/sweep_examples/SAC_sweep_example.yaml)
- [scripts/train/sweep_confs/sweep_examples/TD3_sweep_example.yaml](scripts/train/sweep_confs/sweep_examples/TD3_sweep_example.yaml)
- [scripts/train/sweep_confs/train_agent_sweep_conf.py](scripts/train/sweep_confs/train_agent_sweep_conf.py)

</details>



This document covers advanced usage patterns, customization techniques, and sophisticated experimentation workflows in Sinergym. For basic environment setup, see [Core Architecture](#3). For standard agent training workflows, see [Deep Reinforcement Learning](#7.2). For basic wrapper usage, see [Wrapper System](#5).

The advanced topics covered include hyperparameter optimization using Weights & Biases sweeps, custom environment and wrapper creation, advanced logging configurations, multi-objective optimization, and complex wrapper composition patterns.

## Hyperparameter Optimization and Systematic Experimentation

Sinergym provides a comprehensive framework for hyperparameter optimization using Weights & Biases (WandB) sweeps. This system enables systematic experimentation across multiple algorithm configurations and environment parameters.

### Sweep Configuration Architecture

```mermaid
graph TB
    subgraph "Sweep Configuration System"
        A[launch_agent_conf.yaml] --> B[launch_agent.py]
        B --> C[train_agent_sweep_conf.py]
        C --> D[wandb.agent]
        
        E[Algorithm YAML Files] --> F[sweep_examples/]
        F --> G[PPO_sweep_example.yaml]
        F --> H[DQN_sweep_example.yaml]
        F --> I[SAC_sweep_example.yaml]
        
        A --> J["sweep_id"]
        A --> K["entity"]
        A --> L["project"]
        A --> M["parallel_agents"]
        
        G --> N["algorithm_parameters"]
        G --> O["env_params"]
        G --> P["wrappers"]
        G --> Q["evaluation"]
    end
    
    subgraph "WandB Integration"
        D --> R["wandb.init"]
        R --> S["experiment tracking"]
        S --> T["hyperparameter logging"]
        T --> U["artifact management"]
    end
```

The sweep system uses a hierarchical configuration approach where `launch_agent_conf.yaml` defines the sweep execution parameters, while algorithm-specific YAML files define the hyperparameter search spaces.

Sources: [scripts/train/sweep_confs/launch_agent_conf.yaml:1-18](), [scripts/train/sweep_confs/launch_agent.py:15-104](), [scripts/train/sweep_confs/sweep_examples/PPO_sweep_example.yaml:1-174]()

### Training Script Integration

```mermaid
graph LR
    subgraph "Training Execution Flow"
        A["train()"] --> B["wandb.init()"]
        B --> C["experiment_name generation"]
        C --> D["model loading logic"]
        D --> E["env_params processing"]
        E --> F["wrappers configuration"]
        F --> G["create_environment()"]
        G --> H["algorithm instantiation"]
        H --> I["model.learn()"]
        I --> J["evaluation callbacks"]
        J --> K["artifact upload"]
    end
    
    subgraph "Configuration Processing"
        L["process_environment_parameters()"] --> E
        M["process_algorithm_parameters()"] --> H
        N["import_from_path()"] --> H
        O["deep_update()"] --> E
    end
    
    subgraph "Cloud Integration"
        P["gcloud.init_storage_client()"] --> D
        Q["gcloud.read_from_bucket()"] --> D
        R["wandb.Api().artifact()"] --> D
    end
```

The `train_agent_sweep_conf.py` script provides a complete training pipeline with support for model loading from various sources (local, WandB artifacts, Google Cloud), environment configuration, and automatic artifact management.

Sources: [scripts/train/sweep_confs/train_agent_sweep_conf.py:31-280]()

### Multi-Algorithm Support

The sweep system supports all major Stable Baselines 3 algorithms with algorithm-specific parameter configurations:

| Algorithm | Configuration File | Key Parameters |
|-----------|-------------------|----------------|
| PPO | `PPO_sweep_example.yaml` | `learning_rate`, `n_steps`, `batch_size`, `n_epochs` |
| DQN | `DQN_sweep_example.yaml` | `learning_rate`, `buffer_size`, `target_update_interval` |
| SAC | `SAC_sweep_example.yaml` | `learning_rate`, `batch_size`, `ent_coef` |
| TD3 | `TD3_sweep_example.yaml` | `learning_rate`, `policy_delay`, `target_policy_noise` |
| A2C | `A2C_sweep_example.yaml` | `learning_rate`, `n_steps`, `gae_lambda` |
| DDPG | `DDPG_sweep_example.yaml` | `learning_rate`, `tau`, `action_noise` |

Sources: [scripts/train/sweep_confs/sweep_examples/PPO_sweep_example.yaml:20-78](), [scripts/train/sweep_confs/sweep_examples/DQN_sweep_example.yaml:20-72](), [scripts/train/sweep_confs/sweep_examples/SAC_sweep_example.yaml:20-77]()

## Custom Environment Creation and Modification

Sinergym provides extensive capabilities for environment customization through parameter overrides and component substitution.

### Environment Parameter Override System

```mermaid
graph TB
    subgraph "Environment Customization Pipeline"
        A["gym.make(env_id)"] --> B["Base Environment"]
        B --> C["Parameter Override"]
        C --> D["Building Model Adaptation"]
        D --> E["Weather Data Processing"]
        E --> F["Action/Observation Space Updates"]
        F --> G["Customized Environment"]
        
        H["reward"] --> C
        I["weather_files"] --> C
        J["weather_variability"] --> C
        K["time_variables"] --> C
        L["variables"] --> C
        M["meters"] --> C
        N["actuators"] --> C
        O["action_space"] --> C
    end
    
    subgraph "ModelJSON System"
        D --> P["ModelJSON.adapt_variables_to_cfg_and_building()"]
        D --> Q["ModelJSON.adapt_weather_to_building()"]
        D --> R["ModelJSON.save_building_model()"]
    end
```

The environment creation system automatically handles building model adaptation when parameters are overridden, ensuring consistency between the building configuration and the simulation parameters.

Sources: [examples/change_environment.ipynb:305-381](), [examples/change_environment.ipynb:436-480]()

### Custom Reward Function Integration

```mermaid
graph LR
    subgraph "Reward System Architecture"
        A["BaseReward"] --> B["LinearReward"]
        A --> C["ExpReward"]
        A --> D["Custom Reward Classes"]
        
        E["reward_kwargs"] --> F["temperature_variables"]
        E --> G["energy_variables"]
        E --> H["range_comfort_winter"]
        E --> I["range_comfort_summer"]
        E --> J["energy_weight"]
        
        F --> K["reward calculation"]
        G --> K
        H --> K
        I --> K
        J --> K
    end
    
    subgraph "Multi-Objective Support"
        L["MultiObjectiveReward"] --> M["reward_terms"]
        M --> N["energy_term"]
        M --> O["comfort_term"]
        N --> P["reward vector"]
        O --> P
    end
```

Custom reward functions can be integrated by subclassing from `BaseReward` and defining the reward calculation logic. The `MultiObjectiveReward` wrapper enables vector-valued rewards for multi-objective optimization.

Sources: [examples/change_environment.ipynb:137-146](), [examples/wrappers_examples.ipynb:66-97]()

## Advanced Wrapper Composition Patterns

Sinergym's wrapper system supports complex composition patterns for sophisticated environment modifications.

### Wrapper Layer Architecture

```mermaid
graph TB
    subgraph "Wrapper Composition Stack"
        A["EplusEnv"] --> B["Data Transformation Layer"]
        B --> C["Action/Observation Modification Layer"]
        C --> D["Logging and Monitoring Layer"]
        D --> E["Evaluation and Callbacks Layer"]
        
        B --> F["NormalizeObservation"]
        B --> G["NormalizeAction"]
        B --> H["DatetimeWrapper"]
        B --> I["MultiObsWrapper"]
        
        C --> J["IncrementalWrapper"]
        C --> K["DiscretizeEnv"]
        C --> L["PreviousObservationWrapper"]
        C --> M["WeatherForecastingWrapper"]
        
        D --> N["LoggerWrapper"]
        D --> O["CSVLogger"]
        D --> P["WandBLogger"]
        D --> Q["ReduceObservationWrapper"]
        
        E --> R["LoggerEvalCallback"]
        E --> S["MultiObjectiveReward"]
        E --> T["EnergyCostWrapper"]
    end
```

The wrapper order is critical for proper functionality. For example, applying `LoggerWrapper` before `ReduceObservationWrapper` ensures that removed variables are still logged.

Sources: [examples/wrappers_examples.ipynb:734-756](), [examples/logging_unused_variables.ipynb:173-179]()

### Advanced Wrapper Usage Patterns

```mermaid
graph LR
    subgraph "Observation Space Manipulation"
        A["Original Observation Space"] --> B["NormalizeObservation"]
        B --> C["LoggerWrapper"]
        C --> D["ReduceObservationWrapper"]
        D --> E["Final Observation Space"]
        
        F["Variables to Monitor"] --> C
        G["Variables to Remove"] --> D
        H["Normalization Parameters"] --> B
    end
    
    subgraph "Action Space Transformation"
        I["Continuous Action Space"] --> J["NormalizeAction"]
        J --> K["DiscretizeEnv"]
        K --> L["DiscreteIncrementalWrapper"]
        L --> M["Final Action Space"]
        
        N["normalize_range"] --> J
        O["action_mapping"] --> K
        P["initial_values, delta_temp"] --> L
    end
```

Advanced wrapper patterns include observation space reduction while maintaining full logging, action space transformations with multiple layers, and complex normalization schemes.

Sources: [examples/wrappers_examples.ipynb:256-334](), [examples/wrappers_examples.ipynb:321-364](), [examples/logging_unused_variables.ipynb:26-180]()

### Custom Logger Development

```mermaid
graph TB
    subgraph "Custom Logger Architecture"
        A["BaseLoggerWrapper"] --> B["calculate_custom_metrics()"]
        A --> C["get_episode_summary()"]
        A --> D["logger_class parameter"]
        
        E["CustomLoggerWrapper"] --> F["custom_variables"]
        E --> G["summary_variables"]
        F --> H["obs combination logic"]
        G --> I["episode data processing"]
        
        J["LoggerStorage"] --> K["observations"]
        J --> L["actions"]
        J --> M["rewards"]
        J --> N["infos"]
        
        O["Output Wrappers"] --> P["CSVLogger"]
        O --> Q["WandBLogger"]
        P --> R["CSV files"]
        Q --> S["WandB artifacts"]
    end
```

Custom loggers extend `BaseLoggerWrapper` and implement abstract methods for metric calculation and episode summarization. The logging system separates data collection from output formatting.

Sources: [examples/personalize_loggerwrapper.ipynb:77-117](), [examples/personalize_loggerwrapper.ipynb:150-196]()

## Cloud Deployment and Distributed Training

The sweep system integrates with Google Cloud Platform for distributed hyperparameter optimization.

### Cloud Infrastructure Integration

```mermaid
graph LR
    subgraph "Cloud Deployment Pipeline"
        A["launch_agent.py"] --> B["multiprocessing.Process"]
        B --> C["wandb.agent()"]
        C --> D["train.train()"]
        
        E["Google Cloud Storage"] --> F["model artifacts"]
        F --> G["gcloud.read_from_bucket()"]
        G --> H["local model loading"]
        
        I["WandB Artifacts"] --> J["api.artifact()"]
        J --> K["artifact.download()"]
        K --> L["local artifact access"]
        
        M["autodelete configuration"] --> N["gcloud.delete_instance_MIG_from_container()"]
    end
    
    subgraph "Parallel Execution"
        O["parallel_agents"] --> P["Process 1"]
        O --> Q["Process 2"]
        O --> R["Process N"]
        S["sequential_experiments"] --> T["experiments per process"]
    end
```

The cloud deployment system supports automatic resource cleanup, parallel agent execution, and seamless integration with Google Cloud storage for model artifacts.

Sources: [scripts/train/sweep_confs/launch_agent.py:75-103](), [scripts/train/sweep_confs/train_agent_sweep_conf.py:88-100]()

### Multi-Environment Experimentation

```mermaid
graph TB
    subgraph "Environment Variability System"
        A["weather_variability"] --> B["weather noise injection"]
        B --> C["drybulb temperature variation"]
        B --> D["wind speed variation"]
        
        E["weather_files list"] --> F["random weather selection"]
        F --> G["building location adaptation"]
        G --> H["design day updates"]
        
        I["env_params"] --> J["seed configuration"]
        I --> K["reward function selection"]
        I --> L["timestep configuration"]
        I --> M["episode length configuration"]
    end
```

The system supports stochastic environments with weather variability, multiple weather file selection, and comprehensive environment parameter configuration for robust experimentation.

Sources: [examples/change_environment.ipynb:194-239](), [scripts/train/sweep_confs/sweep_examples/PPO_sweep_example.yaml:120-134]()

---


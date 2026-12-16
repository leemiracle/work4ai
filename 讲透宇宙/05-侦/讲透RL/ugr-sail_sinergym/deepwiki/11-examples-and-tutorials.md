<!-- source: DeepWiki mcp.deepwiki.com · repo ugr-sail/sinergym · page 11 Examples and Tutorials · fetched 2026-12-07 -->

# Examples and Tutorials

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
- [scripts/try_env.py](scripts/try_env.py)
- [sinergym/utils/controllers.py](sinergym/utils/controllers.py)
- [tests/test_controller.py](tests/test_controller.py)
- [try_env.py](try_env.py)

</details>



This page provides comprehensive examples and tutorials for using Sinergym's building energy simulation framework. The tutorials progress from basic environment usage to advanced customization scenarios, covering rule-based controllers, deep reinforcement learning integration, wrapper system usage, and environment modification.

For information about the core architecture components, see [Core Architecture](#3). For deployment and infrastructure details, see [Cloud Deployment and Infrastructure](#9).

## Tutorial Categories Overview

Sinergym tutorials are organized into progressive categories that build upon each other, each targeting specific aspects of the framework:

```mermaid
graph TB
    A["Basic Usage"] --> B["Controller Strategies"]
    A --> C["Wrapper System"]
    B --> D["Deep RL Integration"]
    C --> D
    D --> E["Environment Customization"]
    C --> F["Logging & Monitoring"]
    E --> G["Advanced Topics"]
    F --> G
    
    subgraph "Code Entities"
        H["gym.make()"]
        I["sinergym.utils.controllers"]
        J["sinergym.utils.wrappers"]
        K["stable_baselines3"]
        L["EplusEnv"]
        M["ModelJSON"]
    end
    
    A -.-> H
    A -.-> L
    B -.-> I
    C -.-> J
    D -.-> K
    E -.-> M
    F -.-> J
```

Sources: [examples/basic_example.ipynb:10-25](), [examples/drl.ipynb:10-28](), [examples/wrappers_examples.ipynb:10-24](), [sinergym/utils/controllers.py:1-10]()

## Basic Environment Usage

The fundamental pattern for using Sinergym follows the standard Gymnasium API. The framework provides ready-to-use environments through the registration system.

### Simple Environment Interaction

The most basic example demonstrates environment creation, interaction loop, and resource cleanup:

```mermaid
graph LR
    A["gym.make()"] --> B["env.reset()"]
    B --> C["env.action_space.sample()"]
    C --> D["env.step(action)"]
    D --> E["env.close()"]
    
    subgraph "Returns"
        F["obs, info"]
        G["obs, reward, terminated, truncated, info"]
    end
    
    B --> F
    D --> G
    D --> C
```

**Core Components:**
- `gym.make()` - Environment factory using registered environment IDs
- `env.reset()` - Initialize episode and return initial observation
- `env.step()` - Execute action and advance simulation
- `env.action_space.sample()` - Random action sampling
- `env.close()` - Resource cleanup

Sources: [try_env.py:22-57](), [examples/basic_example.ipynb:65-171](), [scripts/try_env.py:22-58]()

### Environment Information Access

Sinergym environments expose configuration through wrapper attributes:

```mermaid
graph TB
    A["Environment Instance"] --> B["env.get_wrapper_attr()"]
    B --> C["'observation_variables'"]
    B --> D["'action_variables'"]
    B --> E["'workspace_path'"]
    B --> F["'timestep_per_episode'"]
    
    G["EplusEnv Core"] --> H["ModelJSON"]
    G --> I["Action/Observation Spaces"]
    H --> J["Building Configuration"]
    I --> K["Variable Definitions"]
```

Sources: [examples/change_environment.ipynb:360-364](), [examples/drl.ipynb:381]()

## Rule-Based Controllers

Sinergym provides pre-built rule-based controllers and supports custom controller development through the `sinergym.utils.controllers` module.

### Built-in Controllers

```mermaid
graph TB
    A["sinergym.utils.controllers"] --> B["RandomController"]
    A --> C["RBC5Zone"]
    A --> D["RBCDatacenter"]
    A --> E["RBCIncrementalDatacenter"]
    
    B --> F["act() -> random_action"]
    C --> G["act(observation) -> seasonal_setpoints"]
    D --> H["act() -> fixed_datacenter_range"]
    E --> I["act(observation) -> incremental_adjustments"]
    
    subgraph "Controller Pattern"
        J["__init__(env)"]
        K["act(observation=None)"]
        L["Returns action"]
    end
    
    F --> L
    G --> L
    H --> L
    I --> L
```

**Controller Implementations:**
- `RandomController` - Random action selection from action space
- `RBC5Zone` - Seasonal comfort ranges based on ASHRAE Standard 55-2004
- `RBCDatacenter` - Fixed temperature ranges for data centers (18-27°C)
- `RBCIncrementalDatacenter` - Dynamic temperature adjustments based on current conditions

Sources: [sinergym/utils/controllers.py:11-154](), [examples/rule_controller_example.ipynb:117-189](), [tests/test_controller.py:5-51]()

### Custom Controller Development

Controllers inherit from base classes and implement the `act()` method:

```mermaid
graph TB
    A["Base Controller Class"] --> B["__init__(env)"]
    A --> C["act(observation)"]
    
    D["Custom Controller"] --> E["Inherit from RBC5Zone"]
    D --> F["Override act() method"]
    D --> G["Access env attributes"]
    
    H["Environment Access"] --> I["env.get_wrapper_attr()"]
    H --> J["observation_variables"]
    H --> K["action_space.high/low"]
    
    F --> L["Custom Logic Implementation"]
    L --> M["Return action tuple/array"]
```

Sources: [examples/rule_controller_example.ipynb:120-189]()

## Deep Reinforcement Learning Integration

Sinergym integrates seamlessly with Stable Baselines 3 for deep reinforcement learning applications.

### Training Pipeline

```mermaid
graph TB
    A["Environment Creation"] --> B["gym.make(env_id)"]
    B --> C["Wrapper Application"]
    C --> D["Model Initialization"]
    D --> E["Training Loop"]
    E --> F["Model Saving"]
    
    subgraph "Wrappers"
        G["NormalizeObservation"]
        H["NormalizeAction"]
        I["LoggerWrapper"]
        J["CSVLogger"]
        K["WandBLogger"]
    end
    
    C --> G
    C --> H
    C --> I
    C --> J
    C --> K
    
    subgraph "SB3 Integration"
        L["stable_baselines3.PPO"]
        M["model.learn()"]
        N["LoggerEvalCallback"]
    end
    
    D --> L
    E --> M
    E --> N
```

**Key Components:**
- `stable_baselines3` algorithms (PPO, A2C, SAC, etc.)
- `LoggerEvalCallback` - Evaluation during training
- `WandBOutputFormat` - Weights & Biases integration
- Normalization wrappers for stable training

Sources: [examples/drl.ipynb:54-600]()

### Model Evaluation

```mermaid
graph TB
    A["Trained Model"] --> B["Model Loading"]
    B --> C["Evaluation Environment"]
    C --> D["Wrapper Consistency"]
    D --> E["Evaluation Loop"]
    
    F["Critical Requirements"] --> G["Same wrappers as training"]
    F --> H["Calibration data (mean/var)"]
    F --> I["automatic_update=False"]
    
    J["NormalizeObservation"] --> K["mean parameter"]
    J --> L["var parameter"]
    J --> M["automatic_update flag"]
```

Sources: [examples/drl.ipynb:677-756]()

## Wrapper System Usage

Sinergym's wrapper system provides modular functionality for observation/action transformation, logging, and environment modification.

### Wrapper Categories and Application Order

```mermaid
graph TB
    A["Base Environment"] --> B["Data Transformation"]
    B --> C["Action/Observation Modification"]
    C --> D["Logging & Monitoring"]
    D --> E["Evaluation & Callbacks"]
    
    subgraph "sinergym.utils.wrappers"
        F["NormalizeObservation"]
        G["NormalizeAction"]
        H["DatetimeWrapper"]
        I["MultiObsWrapper"]
        J["LoggerWrapper"]
        K["CSVLogger"]
        L["WandBLogger"]
        M["ReduceObservationWrapper"]
    end
    
    B --> F
    B --> G
    B --> H
    C --> I
    C --> M
    D --> J
    D --> K
    D --> L
```

**Wrapper Application Pattern:**
1. **Normalization** - Apply first for numerical stability
2. **Observation Modification** - Transform observation space
3. **Logging** - Monitor interactions before final transformations
4. **Output** - CSV/WandB logging for data persistence

Sources: [examples/wrappers_examples.ipynb:212-757]()

### Advanced Wrapper Combinations

```mermaid
graph LR
    A["MultiObjectiveReward"] --> B["PreviousObservationWrapper"]
    B --> C["DatetimeWrapper"]
    C --> D["DiscreteIncrementalWrapper"]
    D --> E["NormalizeObservation"]
    E --> F["LoggerWrapper"]
    F --> G["MultiObsWrapper"]
    
    H["Wrapper Order"] --> I["Affects Data Flow"]
    I --> J["Logger captures transformations"]
    I --> K["Final observation space"]
```

Sources: [examples/wrappers_examples.ipynb:740-757]()

## Environment Customization

Sinergym environments can be extensively customized through the `gym.make()` constructor parameters.

### Customizable Components

```mermaid
graph TB
    A["gym.make() Parameters"] --> B["reward / reward_kwargs"]
    A --> C["weather_files / weather_variability"]
    A --> D["time_variables / variables / meters / actuators"]
    A --> E["action_space"]
    A --> F["env_name / max_ep_store"]
    A --> G["config_params"]
    
    H["ModelJSON Manager"] --> I["Building Model Adaptation"]
    I --> J["Weather File Integration"]
    I --> K["Variable/Actuator Updates"]
    I --> L["Output Configuration"]
    
    B --> M["Custom Reward Function"]
    C --> N["Weather Data Modification"]
    D --> O["Observation/Action Space Redefinition"]
    G --> P["EnergyPlus Parameters"]
```

**Customization Examples:**
- **Reward Functions** - `ExpReward`, `LinearReward`, custom implementations
- **Weather Data** - Single/multiple files, stochastic variations
- **Spaces** - Custom observation variables, action actuators
- **Building Parameters** - Direct EnergyPlus configuration updates

Sources: [examples/change_environment.ipynb:99-441]()

### Building Model Integration

```mermaid
graph TB
    A["Custom Variables"] --> B["EnergyPlus Output:Variable"]
    C["Custom Meters"] --> D["EnergyPlus Output:Meter"]
    E["Custom Actuators"] --> F["EnergyPlus Actuators"]
    
    G["ModelJSON.update_building_model()"] --> H["Variable Updates"]
    G --> I["Weather Adaptation"]
    G --> J["Episode Configuration"]
    
    K["Automatic Validation"] --> L["Space Consistency"]
    K --> M["EnergyPlus Compatibility"]
    K --> N["Variable Existence"]
```

Sources: [examples/change_environment.ipynb:305-382]()

## Advanced Logging and Monitoring

### Custom Logger Development

```mermaid
graph TB
    A["BaseLoggerWrapper"] --> B["calculate_custom_metrics()"]
    A --> C["get_episode_summary()"]
    A --> D["logger_class parameter"]
    
    E["LoggerStorage"] --> F["Data Collection"]
    F --> G["observations"]
    F --> H["actions"]
    F --> I["rewards"]
    F --> J["infos"]
    
    K["Custom Implementation"] --> L["CustomLoggerWrapper"]
    L --> M["custom_variables"]
    L --> N["summary_variables"]
    
    O["Output Integration"] --> P["CSVLogger"]
    O --> Q["WandBLogger"]
```

Sources: [examples/personalize_loggerwrapper.ipynb:78-118]()

### Monitoring Unused Variables

```mermaid
graph TB
    A["Full Observation Space"] --> B["LoggerWrapper"]
    B --> C["ReduceObservationWrapper"]
    C --> D["Final Agent Observation"]
    
    E["Logging Strategy"] --> F["Monitor all variables"]
    E --> G["Remove from agent observation"]
    E --> H["Maintain in info dict"]
    
    I["info['removed_observation']"] --> J["Monitored but hidden variables"]
    K["CSV/WandB Output"] --> L["Complete variable tracking"]
```

**Use Case:** Monitor EnergyPlus variables not needed for control but useful for analysis.

Sources: [examples/logging_unused_variables.ipynb:14-246]()

## Training Scripts and Automation

### Script-Based Training

```mermaid
graph TB
    A["scripts/train_agent.py"] --> B["JSON Configuration"]
    B --> C["Environment Setup"]
    C --> D["Model Training"]
    D --> E["Evaluation"]
    E --> F["Model Saving"]
    
    G["Configuration Parameters"] --> H["Environment ID"]
    G --> I["Algorithm Settings"]
    G --> J["Training Episodes"]
    G --> K["Evaluation Frequency"]
    
    L["Output Management"] --> M["Model Files"]
    L --> N["Training Logs"]
    L --> O["Evaluation Metrics"]
```

Sources: [examples/drl.ipynb:38-41]()

### Integration with External Tools

```mermaid
graph TB
    A["Weights & Biases"] --> B["WandBLogger"]
    A --> C["Hyperparameter Tracking"]
    A --> D["Artifact Management"]
    
    E["Google Cloud Platform"] --> F["Compute Engine"]
    E --> G["Cloud Storage"]
    E --> H["Container Registry"]
    
    I["GitHub Actions"] --> J["CI/CD Pipeline"]
    I --> K["Automated Testing"]
    I --> L["Docker Building"]
```

Sources: [examples/drl.ipynb:218-357]()

# Examples and Tutorials

Examples and tutorials provide practical guidance for using Sinergym's building energy simulation framework. The tutorials are organized progressively from basic environment usage to advanced customization scenarios, covering rule-based controllers, deep reinforcement learning integration, wrapper system usage, and environment modification.

For information about the core architecture components, see [Core Architecture](#3). For deployment and infrastructure details, see [Cloud Deployment and Infrastructure](#9).

## Tutorial Categories Overview

Sinergym tutorials are organized into progressive categories that build upon each other, each targeting specific aspects of the framework:

```mermaid
graph TB
    A["Basic Usage"] --> B["Controller Strategies"]
    A --> C["Wrapper System"]
    B --> D["Deep RL Integration"]
    C --> D
    D --> E["Environment Customization"]
    C --> F["Logging & Monitoring"]
    E --> G["Advanced Topics"]
    F --> G
    
    subgraph "Code Entities"
        H["gym.make()"]
        I["sinergym.utils.controllers"]
        J["sinergym.utils.wrappers"]
        K["stable_baselines3"]
        L["EplusEnv"]
        M["ModelJSON"]
    end
    
    A -.-> H
    A -.-> L
    B -.-> I
    C -.-> J
    D -.-> K
    E -.-> M
    F -.-> J
```

Sources: [examples/basic_example.ipynb:10-25](), [examples/drl.ipynb:10-28](), [examples/wrappers_examples.ipynb:10-24](), [sinergym/utils/controllers.py:1-10]()

## Basic Environment Usage

The fundamental pattern for using Sinergym follows the standard Gymnasium API. The framework provides ready-to-use environments through the registration system.

### Simple Environment Interaction

The most basic example demonstrates environment creation, interaction loop, and resource cleanup:

```mermaid
graph LR
    A["gym.make()"] --> B["env.reset()"]
    B --> C["env.action_space.sample()"]
    C --> D["env.step(action)"]
    D --> E["env.close()"]
    
    subgraph "Returns"
        F["obs, info"]
        G["obs, reward, terminated, truncated, info"]
    end
    
    B --> F
    D --> G
    D --> C
```

**Core Components:**
- `gym.make()` - Environment factory using registered environment IDs
- `env.reset()` - Initialize episode and return initial observation
- `env.step()` - Execute action and advance simulation
- `env.action_space.sample()` - Random action sampling
- `env.close()` - Resource cleanup

Sources: [try_env.py:22-57](), [examples/basic_example.ipynb:65-171](), [scripts/try_env.py:22-58]()

### Environment Information Access

Sinergym environments expose configuration through wrapper attributes:

```mermaid
graph TB
    A["Environment Instance"] --> B["env.get_wrapper_attr()"]
    B --> C["'observation_variables'"]
    B --> D["'action_variables'"]
    B --> E["'workspace_path'"]
    B --> F["'timestep_per_episode'"]
    
    G["EplusEnv Core"] --> H["ModelJSON"]
    G --> I["Action/Observation Spaces"]
    H --> J["Building Configuration"]
    I --> K["Variable Definitions"]
```

Sources: [examples/change_environment.ipynb:360-364](), [examples/drl.ipynb:381]()

## Rule-Based Controllers

Sinergym provides pre-built rule-based controllers and supports custom controller development through the `sinergym.utils.controllers` module.

### Built-in Controllers

```mermaid
graph TB
    A["sinergym.utils.controllers"] --> B["RandomController"]
    A --> C["RBC5Zone"]
    A --> D["RBCDatacenter"]
    A --> E["RBCIncrementalDatacenter"]
    
    B --> F["act() -> random_action"]
    C --> G["act(observation) -> seasonal_setpoints"]
    D --> H["act() -> fixed_datacenter_range"]
    E --> I["act(observation) -> incremental_adjustments"]
    
    subgraph "Controller Pattern"
        J["__init__(env)"]
        K["act(observation=None)"]
        L["Returns action"]
    end
    
    F --> L
    G --> L
    H --> L
    I --> L
```

**Controller Implementations:**
- `RandomController` - Random action selection from action space
- `RBC5Zone` - Seasonal comfort ranges based on ASHRAE Standard 55-2004
- `RBCDatacenter` - Fixed temperature ranges for data centers (18-27°C)
- `RBCIncrementalDatacenter` - Dynamic temperature adjustments based on current conditions

Sources: [sinergym/utils/controllers.py:11-154](), [examples/rule_controller_example.ipynb:117-189](), [tests/test_controller.py:5-51]()

### Custom Controller Development

Controllers inherit from base classes and implement the `act()` method:

```mermaid
graph TB
    A["Base Controller Class"] --> B["__init__(env)"]
    A --> C["act(observation)"]
    
    D["Custom Controller"] --> E["Inherit from RBC5Zone"]
    D --> F["Override act() method"]
    D --> G["Access env attributes"]
    
    H["Environment Access"] --> I["env.get_wrapper_attr()"]
    H --> J["observation_variables"]
    H --> K["action_space.high/low"]
    
    F --> L["Custom Logic Implementation"]
    L --> M["Return action tuple/array"]
```

Sources: [examples/rule_controller_example.ipynb:120-189]()

## Deep Reinforcement Learning Integration

Sinergym integrates seamlessly with Stable Baselines 3 for deep reinforcement learning applications.

### Training Pipeline

```mermaid
graph TB
    A["Environment Creation"] --> B["gym.make(env_id)"]
    B --> C["Wrapper Application"]
    C --> D["Model Initialization"]
    D --> E["Training Loop"]
    E --> F["Model Saving"]
    
    subgraph "Wrappers"
        G["NormalizeObservation"]
        H["NormalizeAction"]
        I["LoggerWrapper"]
        J["CSVLogger"]
        K["WandBLogger"]
    end
    
    C --> G
    C --> H
    C --> I
    C --> J
    C --> K
    
    subgraph "SB3 Integration"
        L["stable_baselines3.PPO"]
        M["model.learn()"]
        N["LoggerEvalCallback"]
    end
    
    D --> L
    E --> M
    E --> N
```

**Key Components:**
- `stable_baselines3` algorithms (PPO, A2C, SAC, etc.)
- `LoggerEvalCallback` - Evaluation during training
- `WandBOutputFormat` - Weights & Biases integration
- Normalization wrappers for stable training

Sources: [examples/drl.ipynb:54-600]()

### Model Evaluation

```mermaid
graph TB
    A["Trained Model"] --> B["Model Loading"]
    B --> C["Evaluation Environment"]
    C --> D["Wrapper Consistency"]
    D --> E["Evaluation Loop"]
    
    F["Critical Requirements"] --> G["Same wrappers as training"]
    F --> H["Calibration data (mean/var)"]
    F --> I["automatic_update=False"]
    
    J["NormalizeObservation"] --> K["mean parameter"]
    J --> L["var parameter"]
    J --> M["automatic_update flag"]
```

Sources: [examples/drl.ipynb:677-756]()

## Wrapper System Usage

Sinergym's wrapper system provides modular functionality for observation/action transformation, logging, and environment modification.

### Wrapper Categories and Application Order

```mermaid
graph TB
    A["Base Environment"] --> B["Data Transformation"]
    B --> C["Action/Observation Modification"]
    C --> D["Logging & Monitoring"]
    D --> E["Evaluation & Callbacks"]
    
    subgraph "sinergym.utils.wrappers"
        F["NormalizeObservation"]
        G["NormalizeAction"]
        H["DatetimeWrapper"]
        I["MultiObsWrapper"]
        J["LoggerWrapper"]
        K["CSVLogger"]
        L["WandBLogger"]
        M["ReduceObservationWrapper"]
    end
    
    B --> F
    B --> G
    B --> H
    C --> I
    C --> M
    D --> J
    D --> K
    D --> L
```

**Wrapper Application Pattern:**
1. **Normalization** - Apply first for numerical stability
2. **Observation Modification** - Transform observation space
3. **Logging** - Monitor interactions before final transformations
4. **Output** - CSV/WandB logging for data persistence

Sources: [examples/wrappers_examples.ipynb:212-757]()

### Advanced Wrapper Combinations

```mermaid
graph LR
    A["MultiObjectiveReward"] --> B["PreviousObservationWrapper"]
    B --> C["DatetimeWrapper"]
    C --> D["DiscreteIncrementalWrapper"]
    D --> E["NormalizeObservation"]
    E --> F["LoggerWrapper"]
    F --> G["MultiObsWrapper"]
    
    H["Wrapper Order"] --> I["Affects Data Flow"]
    I --> J["Logger captures transformations"]
    I --> K["Final observation space"]
```

Sources: [examples/wrappers_examples.ipynb:740-757]()

## Environment Customization

Sinergym environments can be extensively customized through the `gym.make()` constructor parameters.

### Customizable Components

```mermaid
graph TB
    A["gym.make() Parameters"] --> B["reward / reward_kwargs"]
    A --> C["weather_files / weather_variability"]
    A --> D["time_variables / variables / meters / actuators"]
    A --> E["action_space"]
    A --> F["env_name / max_ep_store"]
    A --> G["config_params"]
    
    H["ModelJSON Manager"] --> I["Building Model Adaptation"]
    I --> J["Weather File Integration"]
    I --> K["Variable/Actuator Updates"]
    I --> L["Output Configuration"]
    
    B --> M["Custom Reward Function"]
    C --> N["Weather Data Modification"]
    D --> O["Observation/Action Space Redefinition"]
    G --> P["EnergyPlus Parameters"]
```

**Customization Examples:**
- **Reward Functions** - `ExpReward`, `LinearReward`, custom implementations
- **Weather Data** - Single/multiple files, stochastic variations
- **Spaces** - Custom observation variables, action actuators
- **Building Parameters** - Direct EnergyPlus configuration updates

Sources: [examples/change_environment.ipynb:99-441]()

### Building Model Integration

```mermaid
graph TB
    A["Custom Variables"] --> B["EnergyPlus Output:Variable"]
    C["Custom Meters"] --> D["EnergyPlus Output:Meter"]
    E["Custom Actuators"] --> F["EnergyPlus Actuators"]
    
    G["ModelJSON.update_building_model()"] --> H["Variable Updates"]
    G --> I["Weather Adaptation"]
    G --> J["Episode Configuration"]
    
    K["Automatic Validation"] --> L["Space Consistency"]
    K --> M["EnergyPlus Compatibility"]
    K --> N["Variable Existence"]
```

Sources: [examples/change_environment.ipynb:305-382]()

## Advanced Logging and Monitoring

### Custom Logger Development

```mermaid
graph TB
    A["BaseLoggerWrapper"] --> B["calculate_custom_metrics()"]
    A --> C["get_episode_summary()"]
    A --> D["logger_class parameter"]
    
    E["LoggerStorage"] --> F["Data Collection"]
    F --> G["observations"]
    F --> H["actions"]
    F --> I["rewards"]
    F --> J["infos"]
    
    K["Custom Implementation"] --> L["CustomLoggerWrapper"]
    L --> M["custom_variables"]
    L --> N["summary_variables"]
    
    O["Output Integration"] --> P["CSVLogger"]
    O --> Q["WandBLogger"]
```

Sources: [examples/personalize_loggerwrapper.ipynb:78-118]()

### Monitoring Unused Variables

```mermaid
graph TB
    A["Full Observation Space"] --> B["LoggerWrapper"]
    B --> C["ReduceObservationWrapper"]
    C --> D["Final Agent Observation"]
    
    E["Logging Strategy"] --> F["Monitor all variables"]
    E --> G["Remove from agent observation"]
    E --> H["Maintain in info dict"]
    
    I["info['removed_observation']"] --> J["Monitored but hidden variables"]
    K["CSV/WandB Output"] --> L["Complete variable tracking"]
```

**Use Case:** Monitor EnergyPlus variables not needed for control but useful for analysis.

Sources: [examples/logging_unused_variables.ipynb:14-246]()

## Training Scripts and Automation

### Script-Based Training

```mermaid
graph TB
    A["scripts/train_agent.py"] --> B["JSON Configuration"]
    B --> C["Environment Setup"]
    C --> D["Model Training"]
    D --> E["Evaluation"]
    E --> F["Model Saving"]
    
    G["Configuration Parameters"] --> H["Environment ID"]
    G --> I["Algorithm Settings"]
    G --> J["Training Episodes"]
    G --> K["Evaluation Frequency"]
    
    L["Output Management"] --> M["Model Files"]
    L --> N["Training Logs"]
    L --> O["Evaluation Metrics"]
```

Sources: [examples/drl.ipynb:38-41]()

### Integration with External Tools

```mermaid
graph TB
    A["Weights & Biases"] --> B["WandBLogger"]
    A --> C["Hyperparameter Tracking"]
    A --> D["Artifact Management"]
    
    E["Google Cloud Platform"] --> F["Compute Engine"]
    E --> G["Cloud Storage"]
    E --> H["Container Registry"]
    
    I["GitHub Actions"] --> J["CI/CD Pipeline"]
    I --> K["Automated Testing"]
    I --> L["Docker Building"]
```

Sources: [examples/drl.ipynb:218-357]()

## Common Usage Patterns

| Tutorial Type | Primary Files | Key Classes | Use Case |
|---------------|---------------|-------------|----------|
| Basic Usage | `try_env.py`, `basic_example.ipynb` | `gym.make()`, `EplusEnv` | First-time users, environment exploration |
| Rule Controllers | `rule_controller_example.ipynb` | `RandomController`, `RBC5Zone`, `RBCDatacenter` | Baseline comparisons, simple control strategies |
| Deep RL | `drl.ipynb` | `stable_baselines3.PPO`, `LoggerEvalCallback` | Advanced AI training, performance optimization |
| Wrappers | `wrappers_examples.ipynb` | `NormalizeAction`, `LoggerWrapper`, `CSVLogger` | Data preprocessing, logging, space transformation |
| Customization | `change_environment.ipynb` | `ModelJSON`, custom reward functions | Domain-specific adaptations, research scenarios |
| Advanced Logging | `personalize_loggerwrapper.ipynb` | `BaseLoggerWrapper`, `LoggerStorage` | Custom metrics, specialized monitoring |

Sources: [try_env.py:1-58](), [examples/basic_example.ipynb:1-249](), [examples/rule_controller_example.ipynb:1-296](), [examples/drl.ipynb:1-1127](), [examples/wrappers_examples.ipynb:1-820](), [examples/change_environment.ipynb:1-498](), [examples/personalize_loggerwrapper.ipynb:1-289]()

---


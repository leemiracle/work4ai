<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/planet · page 2 Configuration System · fetched 2026-11-24 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [planet/models/drnn.py](planet/models/drnn.py)
- [planet/scripts/configs.py](planet/scripts/configs.py)

</details>



The Configuration System serves as the central orchestrator for all components in PlaNet, providing a unified interface for configuring models, training schedules, data processing, and task definitions. This system transforms user parameters into a comprehensive configuration object that controls every aspect of the training and evaluation process.

For information about model architectures themselves, see [Models](#3). For details about training execution, see [Training System](#4). For environment handling specifics, see [Control and Environment System](#5).

## Configuration Architecture Overview

The configuration system follows a hierarchical assembly pattern where specialized configuration functions build different aspects of the system configuration:

**Configuration Assembly Architecture**
```mermaid
graph TD
    A["default()"] --> B["_data_processing()"]
    A --> C["_model_components()"]
    A --> D["_tasks()"]  
    A --> E["_loss_functions()"]
    A --> F["_training_schedule()"]
    
    G["debug()"] --> H["Parameter Defaults"]
    G --> A
    
    B --> I["tools.AttrDict config"]
    C --> I
    D --> I
    E --> I
    F --> I
    
    I --> J["Complete Configuration Object"]
    
    subgraph "Data Processing Config"
        K["batch_shape"]
        L["preprocess_fn"] 
        M["data_loader"]
        N["bound_action"]
    end
    
    subgraph "Model Components Config"
        O["cell (SSM/RSSM/DRNN)"]
        P["encoder/decoder"]
        Q["heads"]
        R["activation"]
    end
    
    subgraph "Task Config"
        S["tasks list"]
        T["isolate_envs"]
        U["state_components"]
    end
    
    B --> K
    B --> L
    B --> M  
    B --> N
    
    C --> O
    C --> P
    C --> Q
    C --> R
    
    D --> S
    D --> T
    D --> U
```

The system uses `tools.AttrDict` as the primary configuration container, which provides both dictionary and attribute access patterns. Each configuration function receives the growing configuration object and user parameters, then adds its specific settings.

Sources: [planet/scripts/configs.py:41-49](), [planet/scripts/configs.py:52-77]()

## Configuration Process Flow

The configuration process follows a specific sequence that builds dependencies correctly:

**Configuration Flow and Dependencies**
```mermaid
graph LR
    subgraph "Input"
        A["User Parameters"] --> B["params object"]
    end
    
    subgraph "Core Assembly"
        B --> C["default(config, params)"]
        C --> D["_data_processing()"]
        D --> E["_model_components()"]  
        E --> F["_tasks()"]
        F --> G["_loss_functions()"]
        G --> H["_training_schedule()"]
    end
    
    subgraph "Configuration Binding"
        I["tools.bind()"] --> J["Configured Functions"]
        K["ACTIVATIONS dict"] --> L["Activation Selection"]
        M["getattr(networks, ...)"] --> N["Network Selection"]
        O["getattr(models, ...)"] --> P["Model Selection"]
    end
    
    subgraph "Output"
        H --> Q["Complete config object"]
        Q --> R["Training System"]
        Q --> S["Model System"]
        Q --> T["Environment System"]
    end
    
    E --> I
    E --> K
    E --> M
    E --> O
```

The `tools.bind()` function is extensively used to create partially applied functions with configuration baked in, enabling lazy evaluation and consistent parameterization across the system.

Sources: [planet/scripts/configs.py:41-49](), [planet/scripts/configs.py:84-87](), [planet/scripts/configs.py:112-116]()

## Data Processing Configuration

The `_data_processing()` function configures the entire data pipeline:

| Configuration Item | Purpose | Default/Options |
|-------------------|---------|-----------------|
| `batch_shape` | Batch dimensions for training | `(50, 50)` |
| `num_chunks` | Data chunking strategy | `1` |
| `preprocess_fn` | Image preprocessing | `tools.preprocess.preprocess` with configurable bits |
| `postprocess_fn` | Image postprocessing | `tools.preprocess.postprocess` |
| `data_loader` | Episode loading strategy | `cache`, `recent`, `reload`, `dummy` |
| `bound_action` | Action bounding strategy | `clip` |

The data loader selection supports different loading strategies through a dictionary lookup:

```python
config.data_loader = {
    'cache': tools.bind(tools.numpy_episodes.cache_loader, ...),
    'recent': tools.bind(tools.numpy_episodes.recent_loader, ...),
    'reload': tools.numpy_episodes.reload_loader,
    'dummy': tools.numpy_episodes.dummy_loader,
}[params.get('loader', 'recent')]
```

Sources: [planet/scripts/configs.py:80-103]()

## Model Components Configuration

The `_model_components()` function handles the most complex configuration decisions, selecting and configuring model architectures:

**Model Selection Logic**
```mermaid
graph TD
    A["params.get('model', 'rssm')"] --> B{Model Type}
    
    B -->|"model == 'ssm'"| C["models.SSM"]
    B -->|"model == 'rssm'"| D["models.RSSM"] 
    B -->|"model == 'drnn'"| E["models.DRNN"]
    
    C --> F["tools.bind(models.SSM, state_size, size, ...)"]
    D --> G["tools.bind(models.RSSM, state_size, size, size, ...)"]
    E --> H["tools.bind(models.DRNN, state_size, size, size, ...)"]
    
    F --> I["config.cell"]
    G --> I
    H --> I
    
    subgraph "Network Configuration"
        J["getattr(networks, network_name)"] --> K["Network Selection"]
        K --> L["config.encoder"]
        K --> M["config.decoder"]
    end
    
    subgraph "Head Configuration"
        N["config.heads.image = config.decoder"]
        O["Dynamic head creation for state_components"]
    end
```

The system supports three model architectures with different parameter sets:

- **SSM**: `state_size`, `size`, `mean_only`, `activation`, `min_stddev`
- **RSSM**: `state_size`, `size`, `size`, `future_rnn`, `mean_only`, `min_stddev`, `activation`, `model_layers`
- **DRNN**: `state_size`, `size`, `size`, `mean_only`, `min_stddev`, `activation`, plus connection flags

Sources: [planet/scripts/configs.py:106-151](), [planet/scripts/configs.py:31-38]()

## Task Configuration System

The `_tasks()` function configures RL tasks and environments:

```mermaid
graph TD
    A["params.get('tasks', ['cheetah_run'])"] --> B["Task Name List"]
    B --> C["getattr(tasks_lib, name)"]
    C --> D["Task Object Creation"]
    
    D --> E{Multiple Tasks?}
    E -->|Yes| F["common_spaces_ctor()"]
    E -->|No| G["Single Task Setup"]
    
    F --> H["SelectObservations wrapper"]
    F --> I["PadActions wrapper"]
    F --> J["Unified Action Spaces"]
    
    G --> K["Direct Task Usage"]
    J --> K
    
    K --> L["config.tasks"]
    
    subgraph "Head Configuration"
        M["Task State Components"] --> N{Component Type}
        N -->|reward| O["Head Network Creation"]
        N -->|diagnostic| P["Conditional Head Creation"]
        O --> Q["config.heads[name]"]
        P --> Q
    end
    
    L --> M
```

The task system handles both single and multi-task scenarios. For multi-task setups, it ensures action space compatibility through `PadActions` wrapper and observation consistency through `SelectObservations`.

Sources: [planet/scripts/configs.py:154-176](), [planet/scripts/configs.py:158-168]()

## Training Schedule Configuration

The `_training_schedule()` function sets up comprehensive training and data collection schedules:

| Schedule Component | Purpose | Configuration |
|-------------------|---------|---------------|
| `random_collects` | Initial data collection | `_initial_collection()` |
| `train_collects` | Active training data | `_active_collection()` with train parameters |
| `test_collects` | Evaluation data | `_active_collection()` with test parameters |

**Collection Configuration Structure**
```mermaid
graph TD
    A["_training_schedule()"] --> B["_initial_collection()"]
    A --> C["_active_collection() [train]"]
    A --> D["_active_collection() [test]"]
    
    B --> E["Random seed episodes"]
    E --> F["Per-task train/test splits"]
    
    C --> G["Training collection schedule"]
    D --> H["Test collection schedule"]
    
    G --> I["_define_simulation()"]
    H --> I
    
    I --> J["Planner Configuration"]
    J --> K["control.planning.cross_entropy_method"]
    
    subgraph "Collection Parameters"
        L["horizon"]
        M["batch_size"] 
        N["objective"]
        O["action_noise"]
        P["after/every/until"]
    end
    
    I --> L
    I --> M
    I --> N
    I --> O
    I --> P
```

The collection system uses a sophisticated scheduling mechanism where simulations are defined with specific triggers (`after`, `every`, `until`) and exploration parameters.

Sources: [planet/scripts/configs.py:202-228](), [planet/scripts/configs.py:231-243](), [planet/scripts/configs.py:246-283]()

## Debug Configuration

The `debug()` function provides a fast-running configuration for development and testing:

**Debug Configuration Overrides**
```mermaid
graph LR
    A["debug(config, params)"] --> B["Debug Defaults"]
    B --> C["Small Parameters"]
    C --> D["default(config, params)"]
    D --> E["config.debug = True"]
    
    subgraph "Debug Overrides"
        F["action_repeat = 50"]
        G["num_seed_episodes = 1"]
        H["train_steps = 10"]
        I["test_steps = 10"]
        J["max_steps = 500"]
        K["model_size = 10"]
        L["state_size = 5"]
        M["batch_shape = [5, 10]"]
    end
    
    B --> F
    B --> G
    B --> H
    B --> I
    B --> J
    B --> K
    B --> L
    B --> M
```

The debug configuration dramatically reduces all size parameters while maintaining the same configuration structure, enabling rapid iteration during development.

Sources: [planet/scripts/configs.py:52-77]()

## Configuration Usage Patterns

The configuration system is typically used through the training entry point:

1. **Parameter Assembly**: User provides parameters (command line, config files)
2. **Configuration Selection**: Choose between `default()` or `debug()` 
3. **Component Configuration**: Each subsystem reads its configuration
4. **Lazy Evaluation**: `tools.bind()` creates configured functions for later use

The resulting configuration object serves as a contract between the configuration system and all other components, ensuring consistent parameterization across the entire PlaNet system.

Sources: [planet/scripts/configs.py:1-304]()

---


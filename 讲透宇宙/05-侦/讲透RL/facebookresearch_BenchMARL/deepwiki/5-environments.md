<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/BenchMARL · page 5 Environments · fetched 2026-11-13 -->

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [benchmarl/environments/common.py](benchmarl/environments/common.py)
- [benchmarl/models/__init__.py](benchmarl/models/__init__.py)
- [docs/source/concepts/components.rst](docs/source/concepts/components.rst)
- [docs/source/usage/notebooks.rst](docs/source/usage/notebooks.rst)
- [test/test_task.py](test/test_task.py)

</details>



This document covers BenchMARL's environment system, which provides a unified interface for integrating multiple multi-agent reinforcement learning environments. The environment system enables standardized benchmarking across different MARL scenarios through the `TaskClass` and `Task` abstractions. For information about algorithms that train on these environments, see [Algorithms](#4). For model architectures used with environments, see [Models](#6).

## Environment System Architecture

The BenchMARL environment system provides a two-layer abstraction that separates environment definitions from task configurations, enabling reproducible benchmarking across diverse MARL scenarios.

```mermaid
graph TB
    subgraph "Core Abstractions"
        TaskEnum["Task Enum<br/>VMAS.BALANCE, SMAC.3M_VS_3Z"]
        TaskClass["TaskClass<br/>Environment Interface"]
        TaskConfig["TaskConfig<br/>Task Parameters"]
    end
    
    subgraph "Environment Creation"
        get_env_fun["get_env_fun()<br/>TorchRL Environment Factory"]
        EnvBase["torchrl.EnvBase<br/>Vectorized Environment"]
        Transforms["Environment Transforms<br/>RewardSum, etc."]
    end
    
    subgraph "Environment Specifications"
        obs_spec["observation_spec()<br/>Agent Perceptions"]
        action_spec["action_spec()<br/>Action Spaces"]
        state_spec["state_spec()<br/>Global State"]
        group_map["group_map()<br/>Agent Groupings"]
        action_mask["action_mask_spec()<br/>Valid Actions"]
    end
    
    subgraph "Environment Properties"
        supports_cont["supports_continuous_actions()"]
        supports_disc["supports_discrete_actions()"]
        max_steps["max_steps()"]
        has_render["has_render()"]
    end
    
    TaskEnum --> TaskClass
    TaskConfig --> TaskClass
    TaskClass --> get_env_fun
    get_env_fun --> EnvBase
    EnvBase --> Transforms
    
    TaskClass --> obs_spec
    TaskClass --> action_spec
    TaskClass --> state_spec
    TaskClass --> group_map
    TaskClass --> action_mask
    
    TaskClass --> supports_cont
    TaskClass --> supports_disc
    TaskClass --> max_steps
    TaskClass --> has_render
```

The `TaskClass` serves as the primary interface, implementing abstract methods that define how environments are created and configured. Each environment type inherits from `TaskClass` and implements environment-specific logic. The `Task` enum provides a catalog of available scenarios within each environment.

Sources: [benchmarl/environments/common.py:57-328](), [docs/source/concepts/components.rst:71-96]()

## Supported Environment Ecosystems

BenchMARL integrates five major multi-agent environment ecosystems, each providing different types of scenarios and capabilities:

```mermaid
graph TB
    subgraph "VMAS Ecosystem"
        VMAS_ENV["VmasTask<br/>27 Scenarios"]
        VMAS_PROPS["Vectorized: Yes<br/>Global State: No<br/>Actions: Continuous + Discrete<br/>Cooperation: Mixed"]
    end
    
    subgraph "SMACv2 Ecosystem"
        SMAC_ENV["Smacv2Task<br/>15 Combat Scenarios"]
        SMAC_PROPS["Vectorized: No<br/>Global State: Yes<br/>Actions: Discrete<br/>Cooperation: Cooperative"]
    end
    
    subgraph "PettingZoo Ecosystem"
        PETTING_ENV["PettingZooTask<br/>10 Classic Games"]
        PETTING_PROPS["Vectorized: No<br/>Global State: Mixed<br/>Actions: Continuous + Discrete<br/>Cooperation: Mixed"]
    end
    
    subgraph "MeltingPot Ecosystem"
        MELTING_ENV["MeltingPotTask<br/>49 Social Scenarios"]
        MELTING_PROPS["Vectorized: No<br/>Global State: Yes<br/>Actions: Discrete<br/>Cooperation: Mixed"]
    end
    
    subgraph "MAgent2 Ecosystem"
        MAGENT_ENV["MAgentTask<br/>1 Large-Scale Scenario"]
        MAGENT_PROPS["Vectorized: No<br/>Global State: Yes<br/>Actions: Discrete<br/>Cooperation: Group-based"]
    end
    
    VMAS_ENV --> VMAS_PROPS
    SMAC_ENV --> SMAC_PROPS
    PETTING_ENV --> PETTING_PROPS
    MELTING_ENV --> MELTING_PROPS
    MAGENT_ENV --> MAGENT_PROPS
```

### Environment Characteristics Comparison

| Environment | Tasks | Vectorized | Global State | Reward Function | Action Space | Cooperation Type |
|-------------|-------|------------|--------------|-----------------|--------------|------------------|
| **VMAS** | 27 | Yes | No | Shared + Independent + Global | Continuous + Discrete | Cooperative + Competitive |
| **SMACv2** | 15 | No | Yes | Global | Discrete | Cooperative |
| **PettingZoo** | 10 | No | Mixed | Shared + Independent | Continuous + Discrete | Cooperative + Competitive |
| **MeltingPot** | 49 | No | Yes | Independent | Discrete | Cooperative + Competitive |
| **MAgent2** | 1 | No | Yes | Global in groups | Discrete | Cooperative + Competitive |

Sources: [README.md:250-260](), [docs/source/concepts/components.rst:81-95]()

## Task Configuration System

The task configuration system uses a combination of YAML files and Python dataclasses to define environment parameters while maintaining type safety and reproducibility.

```mermaid
graph LR
    subgraph "Configuration Sources"
        YAML["YAML Config Files<br/>benchmarl/conf/task/"]
        Dataclass["TaskConfig Dataclass<br/>Type Validation"]
        Override["Runtime Overrides<br/>Hydra Parameters"]
    end
    
    subgraph "Loading Process"
        get_from_yaml["Task.get_from_yaml()"]
        type_check["_type_check_task_config()"]
        task_instance["TaskClass Instance"]
    end
    
    subgraph "Task Usage"
        get_task["Task.get_task()"]
        experiment["Experiment Integration"]
        env_creation["Environment Creation"]
    end
    
    YAML --> get_from_yaml
    Dataclass --> type_check
    Override --> type_check
    get_from_yaml --> type_check
    type_check --> task_instance
    task_instance --> get_task
    get_task --> experiment
    experiment --> env_creation
```

### Configuration Loading Patterns

Tasks can be loaded and configured in multiple ways:

**From YAML (Recommended for Reproducibility):**
```python
# Load default configuration
task = VmasTask.BALANCE.get_from_yaml()

# Load from custom path
task = VmasTask.BALANCE.get_from_yaml(path="/custom/config.yaml")
```

**With Custom Configuration:**
```python
# Override specific parameters
task = VmasTask.BALANCE.get_task(config={"n_agents": 4, "lidar_range": 0.3})
```

**Via Hydra Overrides:**
```bash
python benchmarl/run.py task=vmas/balance task.n_agents=4
```

Sources: [benchmarl/environments/common.py:368-416](), [README.md:390-406]()

## Environment Integration Patterns

BenchMARL environments follow consistent integration patterns that enable seamless switching between different MARL scenarios while maintaining algorithm compatibility.

```mermaid
graph TB
    subgraph "Environment Factory Pattern"
        task_class["TaskClass.get_env_fun()"]
        factory_func["Callable[[], EnvBase]"]
        torchrl_env["TorchRL Environment"]
    end
    
    subgraph "Specification System"
        obs_composite["Composite Observation Spec<br/>Per-group specifications"]
        action_composite["Composite Action Spec<br/>Per-group specifications"]
        state_optional["Optional State Spec<br/>Global state if available"]
        mask_optional["Optional Action Mask Spec<br/>Valid action constraints"]
    end
    
    subgraph "Transform Pipeline"
        reward_sum["RewardSum Transform<br/>Episodic reward tracking"]
        env_transforms["Environment Transforms<br/>Task-specific modifications"]
        replay_transforms["Replay Buffer Transforms<br/>Group-specific processing"]
    end
    
    subgraph "Integration Points"
        group_mapping["Agent Group Mapping<br/>Team/individual assignments"]
        render_callback["Render Callback<br/>Visualization support"]
        log_info["Logging Information<br/>Task-specific metrics"]
    end
    
    task_class --> factory_func
    factory_func --> torchrl_env
    
    torchrl_env --> obs_composite
    torchrl_env --> action_composite
    torchrl_env --> state_optional
    torchrl_env --> mask_optional
    
    torchrl_env --> reward_sum
    reward_sum --> env_transforms
    env_transforms --> replay_transforms
    
    torchrl_env --> group_mapping
    torchrl_env --> render_callback
    torchrl_env --> log_info
```

### Core Integration Methods

Each `TaskClass` implementation must provide these essential methods:

- **`get_env_fun()`**: Returns a factory function that creates a `torchrl.EnvBase` environment
- **`group_map()`**: Maps agent groups to individual agent names for parameter sharing
- **Specification Methods**: Define observation, action, state, and mask specifications
- **Support Methods**: Indicate compatibility with continuous/discrete actions
- **Utility Methods**: Provide max steps, rendering capability, and logging information

### Transform Integration

Environments can specify custom transforms at multiple levels:

- **Environment Transforms**: Applied to the environment itself via `get_env_transforms()`
- **Replay Buffer Transforms**: Applied per-group via `get_replay_buffer_transforms()`
- **Reward Transforms**: Standard `RewardSum` transform via `get_reward_sum_transform()`

Sources: [benchmarl/environments/common.py:80-315](), [benchmarl/environments/common.py:259-293]()

---


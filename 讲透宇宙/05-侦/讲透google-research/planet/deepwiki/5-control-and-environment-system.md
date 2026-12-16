<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/planet · page 5 Control and Environment System · fetched 2026-11-24 -->

# Control and Environment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [planet/control/simulate.py](planet/control/simulate.py)
- [planet/control/wrappers.py](planet/control/wrappers.py)

</details>



This document covers PlaNet's control and environment system, which provides a standardized interface between the model-based learning algorithms and diverse reinforcement learning environments. The system handles environment abstraction, batch processing, simulation orchestration, and integration with planning algorithms.

For information about the planning algorithms themselves, see [Planning and Control](#5.3). For details about specific wrapper implementations, see [Environment Wrappers](#5.1). For simulation orchestration details, see [Simulation Engine](#5.2).

## Architecture Overview

The control and environment system serves as the bridge between PlaNet's neural network models and external environments like DeepMind Control Suite and OpenAI Gym. It provides environment standardization, batch processing capabilities, and simulation orchestration.

```mermaid
graph TD
    subgraph "External Environments"
        A[dm_control] --> B["DeepMindWrapper"]
        C[gym] --> D["Gym Environment"]
        E[custom] --> F["Custom Environment"]
    end
    
    subgraph "Wrapper Pipeline"
        G["ObservationDict"] --> H["PixelObservations"]
        H --> I["NormalizeActions"] 
        I --> J["MaximumDuration"]
        J --> K["CollectGymDataset"]
    end
    
    subgraph "Batch Processing"
        L["Async"] --> M["BatchEnv"]
        M --> N["InGraphBatchEnv"]
    end
    
    subgraph "Simulation System"
        O["simulate()"] --> P["collect_rollouts()"]
        P --> Q["simulate_step()"]
        Q --> R["MPCAgent"]
    end
    
    B --> G
    D --> G
    F --> G
    
    K --> L
    N --> O
    R --> S["Model Training"]
    
    style B fill:#f9f9f9
    style N fill:#f9f9f9
    style O fill:#f9f9f9
```

**Title:** Control and Environment System Architecture

Sources: [planet/control/wrappers.py:1-750](), [planet/control/simulate.py:1-246]()

## Environment Wrapper System

The wrapper system provides a composable pipeline for standardizing diverse environments. Each wrapper implements a specific transformation while maintaining the OpenAI Gym interface.

### Core Wrapper Classes

| Wrapper Class | Purpose |
|---------------|---------|
| `ObservationDict` | Converts scalar observations to dictionary format |
| `PixelObservations` | Adds rendered pixel observations to observation space |
| `NormalizeActions` | Normalizes action space to [-1, 1] range |
| `ActionRepeat` | Repeats actions for multiple environment steps |
| `MaximumDuration` | Limits episode length |
| `DeepMindWrapper` | Adapts DeepMind Control Suite to Gym interface |
| `CollectGymDataset` | Collects episodes and saves them as datasets |
| `Async` | Enables asynchronous environment execution |

```mermaid
graph LR
    subgraph "Observation Processing"
        A["ObservationDict"] --> B["SelectObservations"]
        B --> C["ConcatObservation"]
        C --> D["PixelObservations"]
        D --> E["ProcessObservation"]
    end
    
    subgraph "Action Processing"  
        F["NormalizeActions"] --> G["PadActions"]
        G --> H["ActionRepeat"]
    end
    
    subgraph "Episode Control"
        I["MaximumDuration"] --> J["MinimumDuration"]
    end
    
    subgraph "Data Collection"
        K["CollectGymDataset"] --> L["ConvertTo32Bit"]
    end
    
    E --> F
    H --> I  
    J --> K
    L --> M["Final Environment"]
    
    style A fill:#f9f9f9
    style F fill:#f9f9f9
    style I fill:#f9f9f9
    style K fill:#f9f9f9
```

**Title:** Environment Wrapper Pipeline

### Key Wrapper Implementations

The `DeepMindWrapper` class [planet/control/wrappers.py:270-317]() adapts DeepMind Control Suite environments to the OpenAI Gym interface:

```python
class DeepMindWrapper(object):
  def __init__(self, env, render_size=(64, 64), camera_id=0)
  def step(self, action)  # Returns (obs, reward, done, info)
  def reset(self)         # Returns initial observation
```

The `PixelObservations` wrapper [planet/control/wrappers.py:131-181]() adds visual observations by rendering the environment:

```python
class PixelObservations(object):
  def __init__(self, env, size=(64, 64), dtype=np.uint8, key='image')
  def _render_image(self)  # Renders and processes image
```

The `Async` wrapper [planet/control/wrappers.py:560-750]() enables parallel environment execution using either threads or processes:

```python
class Async(object):
  def __init__(self, constructor, strategy='thread')
  def step(self, action, blocking=True)
  def reset(self, blocking=True)
```

Sources: [planet/control/wrappers.py:270-317](), [planet/control/wrappers.py:131-181](), [planet/control/wrappers.py:560-750]()

## Simulation Engine

The simulation engine orchestrates episode collection and provides integration with the planning system. The main entry point is the `simulate()` function [planet/control/simulate.py:33-58]().

```mermaid
graph TD
    subgraph "Simulation Orchestration"
        A["simulate()"] --> B["collect_rollouts()"]
        B --> C["define_batch_env()"]
        B --> D["MPCAgent()"]
        B --> E["tf.scan()"]
    end
    
    subgraph "Batch Environment Setup"
        F["env_ctor"] --> G["factory()"]
        G --> H["BatchEnv()"]
        H --> I["InGraphBatchEnv()"]
    end
    
    subgraph "Episode Collection Loop"
        J["simulate_fn()"] --> K["simulate_step()"]
        K --> L["_define_step()"]
        K --> M["_define_begin_episode()"]
        K --> N["_define_end_episode()"]
    end
    
    C --> F
    I --> J
    E --> J
    
    style A fill:#f9f9f9
    style H fill:#f9f9f9
    style K fill:#f9f9f9
```

**Title:** Simulation Engine Flow

### Core Simulation Functions

The `simulate()` function provides the main interface for episode collection:

- **Parameters**: `step`, `env_ctor`, `duration`, `num_agents`, `agent_config`
- **Returns**: Summary tensors, mean return, cleanup function
- **Purpose**: Orchestrates rollout collection and summary generation

The `collect_rollouts()` function [planet/control/simulate.py:61-91]() implements the core collection logic:

- Creates batch environment using `define_batch_env()`
- Instantiates `MPCAgent` for action selection
- Uses `tf.scan()` to iterate over time steps
- Returns collected episodes, images, actions, rewards

The `simulate_step()` function [planet/control/simulate.py:113-245]() handles individual simulation steps:

- Manages episode beginnings and endings
- Coordinates between batch environment and agent
- Tracks scores and episode lengths
- Generates summaries

Sources: [planet/control/simulate.py:33-58](), [planet/control/simulate.py:61-91](), [planet/control/simulate.py:113-245]()

## Batch Environment Processing

The system supports batch processing of multiple environments with different isolation strategies. The `define_batch_env()` function [planet/control/simulate.py:94-110]() creates batch environments based on the `isolate_envs` parameter.

### Isolation Strategies

| Strategy | Implementation | Blocking | Use Case |
|----------|---------------|----------|----------|
| `'none'` | Direct execution | Yes | Single environment, debugging |
| `'thread'` | Thread-based | No | Multiple environments, shared memory |
| `'process'` | Process-based | No | Multiple environments, isolated memory |

### Batch Environment Classes

The batch processing system uses two main classes:

1. **`BatchEnv`** [planet/control/batch_env.py]() - Manages multiple environment instances
2. **`InGraphBatchEnv`** [planet/control/in_graph_batch_env.py]() - Provides TensorFlow graph integration

```mermaid
graph LR
    subgraph "Environment Creation"
        A["env_ctor"] --> B["factory()"]
        B --> C["Async/Direct"]
        C --> D["Individual Envs"]
    end
    
    subgraph "Batch Processing"
        E["BatchEnv"] --> F["Parallel Execution"]
        F --> G["Result Aggregation"]
    end
    
    subgraph "Graph Integration"
        H["InGraphBatchEnv"] --> I["TensorFlow Ops"]
        I --> J["Graph Execution"]
    end
    
    D --> E
    G --> H
    J --> K["Training System"]
    
    style B fill:#f9f9f9
    style E fill:#f9f9f9
    style H fill:#f9f9f9
```

**Title:** Batch Environment Processing Pipeline

Sources: [planet/control/simulate.py:94-110]()

## Integration with Model Training

The control and environment system integrates closely with PlaNet's model training through several mechanisms:

### Data Collection Pipeline

1. **Episode Generation**: `CollectGymDataset` wrapper saves episodes as compressed NumPy files
2. **Batch Processing**: Multiple environments run in parallel for efficient data collection  
3. **Summary Generation**: Performance metrics and visualizations for monitoring
4. **Model Integration**: Collected data feeds into the training pipeline

### Key Integration Points

- **Environment Constructor**: Used by training system to create standardized environments
- **Observation Processing**: Wrappers ensure observations match model input requirements
- **Action Processing**: Normalization ensures actions work with planning algorithms
- **Episode Management**: Duration control and data collection support training workflows

```mermaid
graph TD
    subgraph "Training Integration"
        A["Training System"] --> B["Environment Constructor"]
        B --> C["Wrapper Pipeline"]
        C --> D["Batch Environment"]
        D --> E["Simulation Engine"]
    end
    
    subgraph "Data Flow"
        F["Episode Collection"] --> G["Dataset Storage"]
        G --> H["Training Data"]
        H --> I["Model Updates"]
    end
    
    subgraph "Control Loop"
        J["Model Predictions"] --> K["MPC Planning"]
        K --> L["Action Selection"]
        L --> M["Environment Step"]
    end
    
    E --> F
    I --> J
    M --> N["Next Observation"]
    
    style B fill:#f9f9f9
    style E fill:#f9f9f9
    style K fill:#f9f9f9
```

**Title:** Control System Integration with Training

The control and environment system provides the foundation for PlaNet's model-based reinforcement learning by standardizing diverse environments, enabling efficient batch processing, and orchestrating the interaction between planning algorithms and environment dynamics.

Sources: [planet/control/wrappers.py:429-523](), [planet/control/simulate.py:33-91]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo chris-chris/pysc2-examples · page 7 Evaluation and Testing · fetched 2026-11-13 -->

# Evaluation and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [baselines_legacy.py](baselines_legacy.py)
- [defeat_zerglings/demo_agent.py](defeat_zerglings/demo_agent.py)
- [enjoy_mineral_shards.py](enjoy_mineral_shards.py)

</details>



This document covers the evaluation and testing infrastructure for trained reinforcement learning agents in the pysc2-examples framework. It explains how to load and evaluate trained models, run demonstration agents, and assess agent performance in StarCraft II environments.

The evaluation system provides tools for visual demonstration of agent behavior, performance measurement, and testing of both learned and scripted agents. For information about the training process itself, see [Core Training Pipeline](#3). For details about the underlying RL algorithms being evaluated, see [RL Algorithms](#4).

## Purpose and Scope

The evaluation system serves several key functions:

- **Model Deployment**: Loading and running trained neural network models in live StarCraft II environments
- **Performance Assessment**: Measuring agent performance through episode rewards and success metrics
- **Visual Demonstration**: Providing real-time visualization of agent decision-making and behavior
- **Testing Framework**: Validating agent implementations and environment integration
- **Comparative Analysis**: Comparing learned behaviors against scripted baselines

## Evaluation Architecture

The evaluation system consists of several interconnected components that handle model loading, environment setup, and performance measurement.

### Evaluation Flow

```mermaid
flowchart TD
    A["main()"] --> B["SC2Env Setup"]
    B --> C["Model Loading"]
    C --> D["cnn_to_mlp Network"]
    D --> E["deepq_mineral_shards.load()"]
    E --> F["Episode Loop"]
    
    F --> G["env.reset()"]
    G --> H["SELECT_ARMY Action"]
    H --> I["Observation Processing"]
    
    I --> J["player_relative Feature"]
    J --> K["Player Position Detection"]
    K --> L["Screen Shifting Logic"]
    L --> M["act() Model Inference"]
    
    M --> N["Action Translation"]
    N --> O["Coordinate Calculation"]
    O --> P["MOVE_SCREEN Command"]
    P --> Q["env.step()"]
    
    Q --> R["Reward Collection"]
    R --> S["Done Check"]
    S --> T{Episode Complete?}
    
    T -->|No| I
    T -->|Yes| U["Episode Reward Print"]
    U --> F
```

Sources: [enjoy_mineral_shards.py:33-145]()

### Component Relationships

```mermaid
graph TB
    subgraph "Evaluation Entry Points"
        ENJOY["enjoy_mineral_shards.py"]
        DEMO["defeat_zerglings/demo_agent.py"]
    end
    
    subgraph "Model Infrastructure"
        CNN["cnn_to_mlp"]
        BATCH["BatchInput"]
        DEEPQ["deepq_mineral_shards.load"]
    end
    
    subgraph "Environment Layer"
        SC2ENV["sc2_env.SC2Env"]
        AGENTWRAP["sc2_env.Agent"]
        INTERFACE["AgentInterfaceFormat"]
    end
    
    subgraph "Action Processing"
        ACTIONS["sc2_actions.FunctionCall"]
        FEATURES["features.SCREEN_FEATURES"]
        COMMON["common utilities"]
    end
    
    ENJOY --> CNN
    ENJOY --> BATCH
    ENJOY --> DEEPQ
    ENJOY --> SC2ENV
    ENJOY --> ACTIONS
    ENJOY --> FEATURES
    
    DEMO --> COMMON
    DEMO --> SC2ENV
    DEMO --> ACTIONS
    DEMO --> FEATURES
    
    CNN --> BATCH
    DEEPQ --> CNN
    
    SC2ENV --> AGENTWRAP
    SC2ENV --> INTERFACE
    
    style ENJOY fill:#e1f5fe
    style DEMO fill:#e8f5e8
    style CNN fill:#fff3e0
    style SC2ENV fill:#f3e5f5
```

Sources: [enjoy_mineral_shards.py:1-15](), [defeat_zerglings/demo_agent.py:9-17](), [baselines_legacy.py:80-138]()

## Model Loading and Inference

The evaluation system loads trained models and performs inference to generate actions in real-time.

### Model Architecture Setup

The evaluation script recreates the same neural network architecture used during training:

| Component | Configuration | Purpose |
|-----------|---------------|---------|
| **Convolutional Layers** | `[(16, 8, 4), (32, 4, 2)]` | Feature extraction from screen observations |
| **Hidden Layers** | `[256]` | Action value computation |
| **Dueling Architecture** | `True` | Separate state and action value streams |
| **Input Dimensions** | `(1, 16, 16)` | Screen feature resolution |
| **Output Actions** | `16` | Discrete action space size |

Sources: [enjoy_mineral_shards.py:51-63]()

### Model Loading Process

```mermaid
sequenceDiagram
    participant Script as "enjoy_mineral_shards.py"
    participant Model as "cnn_to_mlp"
    participant Batch as "BatchInput"
    participant Loader as "deepq_mineral_shards.load"
    participant File as "mineral_shards.pkl"
    
    Script->>Model: "Create architecture"
    Model-->>Script: "Network function"
    
    Script->>Batch: "make_obs_ph((1,16,16))"
    Batch-->>Script: "Observation placeholder"
    
    Script->>Loader: "Load with act_params"
    Note over Loader: "scope: deepq_x"
    Note over Loader: "num_actions: 16"
    
    Loader->>File: "Load saved weights"
    File-->>Loader: "Model parameters"
    Loader-->>Script: "act() function"
    
    Note over Script: "Ready for inference"
```

Sources: [enjoy_mineral_shards.py:51-68](), [baselines_legacy.py:117-138]()

## Environment Configuration

The evaluation system configures the StarCraft II environment for visual demonstration and performance measurement.

### Environment Setup Parameters

```python
AGENT_INTERFACE_FORMAT = sc2_env.AgentInterfaceFormat(
    feature_dimensions=sc2_env.Dimensions(screen=16, minimap=16)
)
```

| Parameter | Value | Purpose |
|-----------|-------|---------|
| **Map** | `"CollectMineralShards"` | Evaluation scenario |
| **Players** | `[sc2_env.Agent(sc2_env.Race.terran)]` | Single Terran agent |
| **Step Multiplier** | `16` | Game speed control |
| **Visualization** | `True` | Real-time visual display |
| **Screen Resolution** | `16x16` | Feature observation size |
| **Minimap Resolution** | `16x16` | Strategic view size |

Sources: [enjoy_mineral_shards.py:35-41]()

## Observation Processing and Action Translation

The evaluation system processes observations and translates model outputs into StarCraft II actions.

### Observation Processing Pipeline

```mermaid
flowchart TD
    A["step_result[0].observation"] --> B["feature_screen[PLAYER_RELATIVE]"]
    B --> C["Player Position Detection"]
    C --> D["nonzero() Coordinates"]
    D --> E["Mean Position Calculation"]
    E --> F["Screen Shifting Logic"]
    
    F --> G{"Player X > 32?"}
    G -->|Yes| H["shift(LEFT, player[0]-32, obs)"]
    G -->|No| I{"Player X < 32?"}
    I -->|Yes| J["shift(RIGHT, 32-player[0], obs)"]
    I -->|No| K["Check Y Coordinate"]
    
    H --> K
    J --> K
    
    K --> L{"Player Y > 32?"}
    L -->|Yes| M["shift(UP, player[1]-32, obs)"]
    L -->|No| N{"Player Y < 32?"}
    N -->|Yes| O["shift(DOWN, 32-player[1], obs)"]
    N -->|No| P["Processed Observation"]
    
    M --> P
    O --> P
    
    P --> Q["np.expand_dims(obs[None], axis=0)"]
    Q --> R["act() Model Inference"]
```

Sources: [enjoy_mineral_shards.py:83-102]()

### Action Translation Logic

The model outputs discrete actions that are translated into movement commands:

| Action ID | Direction | Coordinate Calculation |
|-----------|-----------|----------------------|
| `0` | UP | `[player[0], max(0, player[1]-16)]` |
| `1` | DOWN | `[player[0], min(63, player[1]+16)]` |
| `2` | LEFT | `[max(0, player[0]-16), player[1]]` |
| `3` | RIGHT | `[min(63, player[0]+16), player[1]]` |

Sources: [enjoy_mineral_shards.py:105-132]()

### Screen Shifting Implementation

The evaluation system includes sophisticated screen shifting logic to handle coordinate transformations:

```python
def shift(direction, number, matrix):
    if direction in (UP):
        matrix = np.roll(matrix, -number, axis=0)
        matrix[number:, :] = -2
    elif direction in (DOWN):
        matrix = np.roll(matrix, number, axis=0)
        matrix[:number, :] = -2
    # ... additional directions
```

Sources: [enjoy_mineral_shards.py:150-172]()

## Demo Agents and Testing

The framework includes demo agents that demonstrate scripted behavior and serve as testing baselines.

### Demo Agent Architecture

```mermaid
classDiagram
    class MarineAgent {
        +env: SC2Environment
        +demo_replay: List
        +__init__(env)
        +step(obs): Action
    }
    
    class common {
        +select_marine(env, obs)
        +marine_action(env, obs, player, action_type)
    }
    
    class base_agent {
        <<abstract>>
        +step(obs): Action
    }
    
    MarineAgent --|> base_agent
    MarineAgent --> common
    
    note for MarineAgent "Implements tactical behavior:\n- Select marine units\n- Avoid nearby enemies\n- Maintain unit spacing\n- Attack when safe"
```

Sources: [defeat_zerglings/demo_agent.py:44-97]()

### Demo Agent Behavior Logic

The `MarineAgent` implements tactical decision-making through scripted rules:

| Condition | Distance Threshold | Action |
|-----------|-------------------|--------|
| **Enemy Nearby** | `<= 7` units | Run away (`marine_action(obs, player, 2)`) |
| **Friendly Too Close** | `<= 3` units | Random sparse/attack (`marine_action(obs, player, 0/1)`) |
| **Default** | N/A | Attack (`marine_action(obs, player, 1)`) |

Sources: [defeat_zerglings/demo_agent.py:60-95]()

## Performance Measurement

The evaluation system tracks agent performance through episode rewards and success metrics.

### Performance Metrics

```mermaid
flowchart LR
    A["Episode Start"] --> B["episode_rew = 0"]
    B --> C["Action Execution"]
    C --> D["step_result[0].reward"]
    D --> E["episode_rew += rew"]
    E --> F{"Episode Done?"}
    F -->|No| C
    F -->|Yes| G["print('Episode reward', episode_rew)"]
    G --> H["Reset for Next Episode"]
    H --> A
```

Sources: [enjoy_mineral_shards.py:70-145]()

### Evaluation Loop Structure

The evaluation system runs continuous episodes to assess agent performance:

```python
while True:
    obs = env.reset()
    episode_rew = 0
    done = False
    
    # Episode execution loop
    while not done:
        # Observation processing
        # Model inference
        # Action execution
        # Reward accumulation
        episode_rew += rew
    
    print("Episode reward", episode_rew)
```

Sources: [enjoy_mineral_shards.py:70-144]()

## Neural Network Utilities

The evaluation system relies on neural network utilities for model loading and inference.

### Network Architecture Components

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| **PlaceholderTfInput** | Input placeholder wrapper | Handles batch processing |
| **BatchInput** | Batch tensor creation | `[None] + list(shape)` |
| **cnn_to_mlp** | CNN-to-MLP architecture | Convolutional + fully connected layers |
| **Dueling Network** | Separate value streams | State value + action advantages |

Sources: [baselines_legacy.py:25-49](), [baselines_legacy.py:80-114]()

### Model Loading Interface

The evaluation system uses a standardized interface for loading trained models:

```python
act_params = {
    'make_obs_ph': make_obs_ph,
    'q_func': model,
    'num_actions': 16,
    'scope': "deepq_x"
}

act = deepq_mineral_shards.load("mineral_shards.pkl", act_params=act_params)
```

Sources: [enjoy_mineral_shards.py:58-68]()

---


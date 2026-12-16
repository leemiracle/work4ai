<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/DI-star · page 5 Configuration System · fetched 2026-12-07 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [distar/bin/user_config.yaml](distar/bin/user_config.yaml)

</details>



The Configuration System in DI-star provides a centralized mechanism for customizing the behavior of various components throughout the platform. Through configuration files, users can control agent behavior, training parameters, environment settings, and execution modes without modifying code.

For information on applying these configurations in training pipelines, see [Training Pipeline](#3). For details on how individual components use these configurations, see [Core Components](#4).

## Configuration File Overview

DI-star primarily uses YAML configuration files to define system behavior. The main configuration file is `user_config.yaml` in the `distar/bin/` directory, which contains settings organized into logical sections.

### Configuration File Structure

```mermaid
graph TD
    A["user_config.yaml"]
    
    A --> B["common section"]
    A --> C["agent section"]
    A --> D["feature section"]
    A --> E["actor section"]
    A --> F["env section"]
    
    B --> B1["Operation type (play/sl/rl)"]
    
    C --> C1["Z statistics settings"]
    C --> C2["Unit selection behavior"]
    
    D --> D1["Feature processing parameters"]
    
    E --> E1["Job type (train/eval)"]
    E --> E2["Hardware utilization"]
    E --> E3["Model paths and agents"]
    
    F --> F1["Map settings"]
    F --> F2["Player and race settings"]
    F --> F3["Game parameters"]
```

Sources: [distar/bin/user_config.yaml:1-44]()

The configuration file uses YAML anchors (e.g., `&model_path`) and references (e.g., `*model_path`) to maintain consistency and avoid duplication across settings:

```yaml
var1: &model_path 'default'  # Define anchor
# Later in the file:
model_paths:
  model1: *model_path  # Reference the anchor
```

## System Integration

The configuration system determines how DI-star components operate and interact with each other:

```mermaid
flowchart TD
    subgraph "ConfigSystem"
        A["user_config.yaml"]
    end
    
    subgraph "TrainingComponents"
        B["SupervisedLearningSystem"]
        C["ReinforcementLearningSystem"]
        D["LeagueSystem"]
    end
    
    subgraph "ExecutionComponents"
        E["ActorSystem"]
        F["AgentSystem"]
        G["StarCraftIIEnvironment"]
    end
    
    A -->|"common.type='sl'"| B
    A -->|"common.type='rl'"| C
    A -->|"actor settings"| E
    A -->|"agent settings"| F
    A -->|"env settings"| G
    A -->|"player_ids"| D
    
    B --> F
    C --> F
    E --> G
    D --> C
    F --> E
```

Sources: [distar/bin/user_config.yaml:2-4](), [distar/bin/user_config.yaml:13-33]()

## Key Configuration Sections

### Common Configuration

The `common` section defines the high-level operation mode:

```yaml
common:
  type: 'play'  # one of ["play", "sl", "rl"]
```

This setting determines whether DI-star operates in:
- `play` mode: For evaluation or playing against bots/humans
- `sl` mode: For supervised learning from replay data
- `rl` mode: For reinforcement learning through self-play or against bots

Sources: [distar/bin/user_config.yaml:2-3]()

### Agent Configuration

The `agent` section controls the AI agent's behavior:

```yaml
agent:
  z_path: '7map_filter_spine.json'  # statistics Z file
  show_Z: True  # whether print statistics Z
  zero_z_exceed_loop: True  # set Z to 0 if game passes the game loop in Z
  extra_units: True  # select extra units if selected units exceed 64
  fake_reward_prob: 0.8  # probability which set Z to 0
```

Key parameters:
- `z_path`: Path to the JSON file containing strategic statistics ("Z data")
- `show_Z`: Controls display of Z statistics during execution
- `zero_z_exceed_loop`: Sets Z behavior when game exceeds expected length
- `extra_units`: Controls unit selection behavior when count exceeds limits
- `fake_reward_prob`: Sets probability for exploration via Z randomization

Sources: [distar/bin/user_config.yaml:4-9]()

### Feature Configuration

The `feature` section defines parameters for processing game state features:

```yaml
feature:
  zero_z_value: 1.  # value used for 0Z
  zergling_num: 8  # how many zerglings are allowed in Z
```

These settings affect how game state is represented and processed.

Sources: [distar/bin/user_config.yaml:10-12]()

### Actor Configuration

The `actor` section controls the execution environment for agents:

```yaml
actor:
  job_type: 'eval_test'  # job type: train, eval, train_test, eval_test
  gpu_batch_inference: False  # whether to use gpu for batch inference
  env_num: 1  # environment number
  episode_num: 1  # episode number
  print_freq: 1000  # log frequency in actor log
  traj_len: 2  # trajectory length
  use_cuda: False  # whether to use gpu in 'train_test' or 'eval_test'
  fake_model: False # if True, skip model loading 
  player_ids: ['model1', 'model2']  # player ids used in RL
  agents: 
    model1: 'default'  # key is one of player_ids, value is agent name
    model2: 'default'  
  model_paths:
    model1: *model_path  # key is one of player_ids, value is model checkpoint path
    model2: *model_path
```

Key parameters:
- `job_type`: Determines operational mode (training, evaluation, with/without multiprocessing)
- `gpu_batch_inference`: Enables GPU for batch processing
- `env_num`: Number of parallel environments to run
- `episode_num`: Number of episodes to run
- `traj_len`: Length of trajectories for training
- `player_ids`, `agents`, `model_paths`: Configuration for players and their models

Sources: [distar/bin/user_config.yaml:13-32]()

### Environment Configuration

The `env` section configures the StarCraft II game environment:

```yaml
env:
  map_name: 'random'  # one of ['KairosJunction', 'KingsCove', 'NewRepugnancy'], random mean a random map from these three
  player_ids: ['agent1', 'bot10']  # player ids shown in game and replay, bot0 - bot10 means built-in bots
  races: ['zerg', 'zerg']  # player races
  map_size_resolutions: [True, True] # if True, ignore minimap_resolutions
  minimap_resolutions: [[160, 152], [160, 152]]  # minimap feature resulution
  realtime: False  # whether to use realtime in game, set True when play with human
  replay_dir: '.'  # where to save replay
  game_steps_per_episode: 100000  # maximum length in one game
  update_both_obs: False  # request opponent's observation in own observation
  version: '4.10.0'  # SC2 game version
```

Key parameters:
- `map_name`: StarCraft II map selection ('random' chooses from a predefined set)
- `player_ids`: Identifiers for players (note: 'bot0' through 'bot10' represent built-in AI)
- `races`: Race selection for each player
- `realtime`: Controls real-time execution (required for human play)
- `replay_dir`: Directory for saving game replays
- `game_steps_per_episode`: Maximum game length

Sources: [distar/bin/user_config.yaml:33-43]()

## Configuration Workflow

The following diagram illustrates how configuration affects DI-star's execution flow:

```mermaid
flowchart TD
    A["Load user_config.yaml"]
    A --> B{"Check common.type"}
    
    B -->|"type = 'play'"| C["Play Mode"]
    B -->|"type = 'sl'"| D["Supervised Learning"]
    B -->|"type = 'rl'"| E["Reinforcement Learning"]
    
    C --> F["Configure Actor with job_type='eval'"]
    D --> G["Configure Actor with job_type='train'"]
    E --> H["Configure Actor with job_type='train'"]
    
    F --> I["Load model from model_paths"]
    G --> J["Set up SL training pipeline"]
    H --> K["Set up RL training pipeline"]
    
    I --> L["Configure SC2 Environment"]
    J --> M["Process replay data"]
    K --> N["Initialize League System"]
    
    L --> O["Execute gameplay"]
    M --> P["Train model on replay data"]
    N --> Q["Execute self-play training"]
```

Sources: [distar/bin/user_config.yaml:2-3](), [distar/bin/user_config.yaml:13-14]()

## Configuration Examples

### Playing Against Built-in Bots

Configuration for playing against a StarCraft II built-in bot:

```yaml
common:
  type: 'play'
agent:
  z_path: '7map_filter_spine.json'
  show_Z: True
actor:
  job_type: 'eval_test'
  env_num: 1
  model_paths:
    model1: 'path/to/your/model.pth.tar'
env:
  map_name: 'KairosJunction'
  player_ids: ['agent1', 'bot7']  # Level 7 built-in bot
  races: ['zerg', 'zerg']
  replay_dir: './replays'
```

### Supervised Learning Training

Configuration for training from replay data:

```yaml
common:
  type: 'sl'
agent:
  z_path: '7map_filter_spine.json'
actor:
  job_type: 'train'
  gpu_batch_inference: True
  env_num: 16
  use_cuda: True
  traj_len: 64
```

### Reinforcement Learning Training

Configuration for reinforcement learning through self-play:

```yaml
common:
  type: 'rl'
agent:
  z_path: '7map_filter_spine.json'
  fake_reward_prob: 0.2
actor:
  job_type: 'train'
  gpu_batch_inference: True
  env_num: 32
  episode_num: 1000
  traj_len: 128
  use_cuda: True
  player_ids: ['model1', 'model2']
env:
  map_name: 'random'
  game_steps_per_episode: 100000
```

Sources: [distar/bin/user_config.yaml:1-43]()

## Configuration Parameters Reference

This table provides a quick reference for important configuration parameters:

| Section | Parameter | Description | Impact |
|---------|-----------|-------------|--------|
| common | type | Operation mode | Determines main execution path |
| agent | z_path | Path to Z statistics | Controls strategic information |
| agent | show_Z | Display Z statistics | Affects logging/debugging |
| agent | fake_reward_prob | Probability to zero Z | Controls exploration |
| feature | zero_z_value | Value when Z is zeroed | Affects model input |
| feature | zergling_num | Zergling limit in Z | Restricts unit composition |
| actor | job_type | Actor operation mode | Controls execution mode |
| actor | gpu_batch_inference | GPU usage for batch | Affects performance |
| actor | env_num | Parallel environments | Controls parallelism |
| actor | traj_len | Trajectory length | Affects learning stability |
| actor | model_paths | Model checkpoints | Determines agent behavior |
| env | map_name | SC2 map selection | Changes game environment |
| env | player_ids | Player identifiers | Sets up opponents |
| env | races | Player races | Determines available units/tech |
| env | realtime | Real-time execution | Required for human play |
| env | game_steps_per_episode | Maximum game length | Prevents endless games |

Sources: [distar/bin/user_config.yaml:1-43]()

## Best Practices

For effective use of the DI-star configuration system:

1. **Start with templates**: Begin with example configurations for your use case
2. **Understand parameter interactions**: Some settings influence others (e.g., `job_type` affects `use_cuda`)
3. **Resource optimization**: Adjust `env_num`, `gpu_batch_inference`, and `traj_len` based on your hardware
4. **Checkpoint management**: Maintain clear organization of model checkpoints referenced in `model_paths`
5. **Progressive complexity**: When training agents, start with simpler environments before scaling up
6. **Consistent Z statistics**: Ensure the Z statistics file matches your training scenario
7. **Version control**: Track successful configurations for different scenarios

For more information on how these configurations affect training, see [Supervised Learning (SL)](#3.1) and [Reinforcement Learning (RL)](#3.2).

---


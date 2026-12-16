<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/LightZero · page 4 Environments · fetched 2026-12-07 -->

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/tutorials/algos/customize_algos.md](docs/source/tutorials/algos/customize_algos.md)
- [docs/source/tutorials/algos/customize_algos_zh.md](docs/source/tutorials/algos/customize_algos_zh.md)
- [docs/source/tutorials/envs/customize_envs.md](docs/source/tutorials/envs/customize_envs.md)
- [docs/source/tutorials/envs/customize_envs_zh.md](docs/source/tutorials/envs/customize_envs_zh.md)
- [lzero/agent/config/gumbel_muzero/gomoku_play_with_bot.py](lzero/agent/config/gumbel_muzero/gomoku_play_with_bot.py)
- [lzero/agent/config/muzero/gomoku_play_with_bot.py](lzero/agent/config/muzero/gomoku_play_with_bot.py)
- [lzero/envs/tests/test_ding_env_wrapper.py](lzero/envs/tests/test_ding_env_wrapper.py)
- [zoo/board_games/chess/envs/chess_env.py](zoo/board_games/chess/envs/chess_env.py)
- [zoo/board_games/go/envs/go_env.py](zoo/board_games/go/envs/go_env.py)

</details>



## Overview

The Environments system in LightZero provides a standardized interface for integrating diverse reinforcement learning environments with MCTS-based algorithms. LightZero supports a broad range of environments spanning board games, classic control, Atari, continuous control, text-based games, and specialized domains.

The environment system bridges external environment libraries (Gymnasium, BSuite, MiniGrid, Jericho) with LightZero's algorithms through:
- **ENV_REGISTRY**: Centralized registration system for environment lookup and instantiation [docs/source/tutorials/envs/customize_envs.md:148-156]().
- **Standardized Interface**: Common methods (`reset()`, `step()`, etc.) and observation format across all environments [docs/source/tutorials/envs/customize_envs.md:43-77]().
- **Action Space Handling**: Support for native discrete/continuous actions and discretization strategies [docs/source/tutorials/envs/customize_envs.md:14-18]().
- **Environment Wrappers**: Adapters for observation formatting, action scaling, and frame stacking [docs/source/tutorials/envs/customize_envs.md:204-210]().

This page provides an overview of the environment architecture and registry system. Detailed documentation for specific environment categories is available in the sub-pages:
- [Board Games](#4.1) — TicTacToe, Gomoku, Connect4, Chess, Go, 2048.
- [Atari Games](#4.2) — 57 Atari games with image observations.
- [Classic Control and Box2D](#4.3) — CartPole, Pendulum, LunarLander, BipedalWalker.
- [Text-Based Games (Jericho)](#4.4) — Jericho interactive fiction environments.
- [Other Environments](#4.5) — MuJoCo, DeepMind Control, MiniGrid, BSuite, MetaDrive, Memory, and Pooltool.

Sources: [docs/source/tutorials/envs/customize_envs.md:1-21](), [docs/source/tutorials/algos/customize_algos.md:13-21]()

## Environment Registry System

### ENV_REGISTRY and Registration

LightZero uses `ENV_REGISTRY` from DI-engine to manage environment registration and lookup. Each environment class registers itself using the `@ENV_REGISTRY.register()` decorator [docs/source/tutorials/envs/customize_envs.md:148-156]():

```python
from ding.utils import ENV_REGISTRY

@ENV_REGISTRY.register('my_custom_env')
class MyCustomEnv(BaseEnv):
    # Implementation
    pass
```

During training initialization, the configuration's `env.type` field is used to look up and instantiate the registered environment [docs/source/tutorials/envs/customize_envs.md:158-171]().

**Environment Registration Examples:**
- `'Chess'` → `ChessEnv` ([zoo/board_games/chess/envs/chess_env.py:20-21]())
- `'Go'` → `GoEnv` ([zoo/board_games/go/envs/go_env.py:28-29]())
- `'gomoku'` → `GomokuEnv` ([lzero/agent/config/muzero/gomoku_play_with_bot.py:77-80]())

Sources: [docs/source/tutorials/envs/customize_envs.md:148-171](), [zoo/board_games/chess/envs/chess_env.py:20-21](), [zoo/board_games/go/envs/go_env.py:28-29]()

### Environment Architecture

The following diagram bridges the high-level configuration to the concrete environment classes instantiated in the training pipeline.

```mermaid
flowchart TB
    subgraph "Environment Definition Space"
        EnvClass["Environment Class\n(e.g., ChessEnv)"]
        Decorator["@ENV_REGISTRY.register\n('Chess')"]
    end
    
    subgraph "Registry Space"
        Registry["ENV_REGISTRY\n(ding.utils.ENV_REGISTRY)"]
        Mapping["Type String → Class Mapping"]
    end
    
    subgraph "Configuration Space"
        CreateCfg["create_config\n{env: {type: 'Chess'}}"]
        ImportNames["import_names\n['zoo.board_games.chess.envs.chess_env']"]
    end
    
    subgraph "Runtime Space"
        Entry["entry/train_muzero.py"]
        CollectorEnvs["Collector Environments\n(Parallel instances)"]
        EvaluatorEnvs["Evaluator Environments\n(Parallel instances)"]
    end
    
    Decorator --> EnvClass
    EnvClass --> Registry
    Registry --> Mapping
    
    CreateCfg --> Entry
    ImportNames --> Entry
    Entry -- "ENV_REGISTRY.build()" --> Mapping
    Mapping -- "Instantiate" --> CollectorEnvs
    Mapping -- "Instantiate" --> EvaluatorEnvs
```

Sources: [docs/source/tutorials/envs/customize_envs.md:148-171](), [docs/source/tutorials/algos/customize_algos.md:17-21]()

### BaseEnv Interface

All LightZero environments inherit from `BaseEnv` and implement a standardized interface to ensure compatibility with MCTS collectors [docs/source/tutorials/envs/customize_envs.md:26-35]().

```mermaid
classDiagram
    class BaseEnv {
        <<abstract>>
        +reset() dict
        +step(action) BaseEnvTimestep
        +render(mode) void
        +observation_space property
        +action_space property
        +legal_actions property
    }
    
    class ChessEnv {
        +board Board
        +reset() dict
        +step(action) BaseEnvTimestep
        +observe(agent) dict
    }
    
    class GoEnv {
        +_go Position
        +reset() dict
        +step(action) BaseEnvTimestep
        +observe(agent) dict
    }
    
    BaseEnv <|-- ChessEnv
    BaseEnv <|-- GoEnv
```

Sources: [docs/source/tutorials/envs/customize_envs.md:26-103](), [zoo/board_games/chess/envs/chess_env.py:21](), [zoo/board_games/go/envs/go_env.py:29]()

## Standardized Observation Format

In LightZero, the observation `obs` is a dictionary rather than a simple array. This allows for the inclusion of metadata required for MCTS, such as action masks and player turns [docs/source/tutorials/envs/customize_envs.md:7-13]().

### Observation Dictionary Structure

```python
lightzero_obs_dict = {
    'observation': obs,           # The raw state/image data
    'action_mask': action_mask,   # Binary mask of legal actions (1=legal, 0=illegal)
    'to_play': player_id,         # Current player (-1 for single-player, N for multi-player)
    'board': board_info,          # (Optional) Specific board state for games
}
```

- **Non-board games**: `to_play` is set to `-1`. If discrete, `action_mask` is an array of ones. If continuous, `action_mask` is `None` [docs/source/tutorials/envs/customize_envs.md:14-18]().
- **Board games**: `to_play` indicates the current player index. `action_mask` changes dynamically based on the game state [docs/source/tutorials/envs/customize_envs.md:19]().

Sources: [docs/source/tutorials/envs/customize_envs.md:7-21](), [zoo/board_games/chess/envs/chess_env.py:149-152](), [zoo/board_games/go/envs/go_env.py:150-154]()

## Board Game Specializations

Board games in LightZero implement additional logic to handle adversarial play:
1. **Modes**: Envs support `self_play_mode`, `play_with_bot_mode`, and `eval_mode` [docs/source/tutorials/envs/customize_envs.md:177-180]().
2. **Legal Actions**: A `legal_actions` method must be implemented to generate child nodes in the MCTS tree [docs/source/tutorials/envs/customize_envs.md:183-188]().
3. **Bots**: Environments often include `bot_action` (e.g., rule-based or MCTS-based) for evaluation against a baseline [docs/source/tutorials/envs/customize_envs.md:193-201]().

For details, see [Board Games](#4.1).

Sources: [docs/source/tutorials/envs/customize_envs.md:175-202]()

## Action Space Handling

LightZero supports diverse action types:
- **Discrete**: Handled via standard integer indices and action masks [docs/source/tutorials/envs/customize_envs.md:17]().
- **Continuous**: Indicated by `action_mask = None`. Algorithms like Sampled MuZero handle these by sampling candidate actions [docs/source/tutorials/envs/customize_envs.md:18]().
- **Varied Action Space**: Specifically for games like Chess or Go where the number of legal moves changes every step [lzero/agent/config/muzero/gomoku_play_with_bot.py:52]().

For details on specific games, see [Atari Games](#4.2) or [Classic Control and Box2D](#4.3).

Sources: [docs/source/tutorials/envs/customize_envs.md:14-18](), [lzero/agent/config/muzero/gomoku_play_with_bot.py:52]()

## Environment Configuration

Environments are configured within the `main_config` and `create_config` blocks of an experiment [lzero/agent/config/muzero/gomoku_play_with_bot.py:22-87]().

| Parameter | Type | Purpose |
| :--- | :--- | :--- |
| `env_id` | `str` | The ID of the environment instance [lzero/agent/config/muzero/gomoku_play_with_bot.py:27](). |
| `battle_mode` | `str` | Mode for board games (e.g., `play_with_bot_mode`) [lzero/agent/config/muzero/gomoku_play_with_bot.py:28](). |
| `render_mode` | `str` | Rendering mode (e.g., `image_savefile_mode`) [lzero/agent/config/muzero/gomoku_play_with_bot.py:29](). |
| `collector_env_num` | `int` | Number of parallel environments for data collection [lzero/agent/config/muzero/gomoku_play_with_bot.py:35](). |
| `evaluator_env_num` | `int` | Number of parallel environments for evaluation [lzero/agent/config/muzero/gomoku_play_with_bot.py:36](). |

Sources: [lzero/agent/config/muzero/gomoku_play_with_bot.py:22-40](), [docs/source/tutorials/envs/customize_envs.md:101-125]()

## Environment Wrappers

LightZero utilizes wrappers to standardize external environments to the `BaseEnv` requirements. 
- **DingEnvWrapper**: Adapts standard Gymnasium environments to the DI-engine/LightZero interface [lzero/envs/tests/test_ding_env_wrapper.py:6-15]().
- **LightZeroEnvWrapper**: Specifically handles the dictionary-based observation format and MCTS-specific metadata [docs/source/tutorials/envs/customize_envs.md:204-210]().

Sources: [lzero/envs/tests/test_ding_env_wrapper.py:6-15](), [docs/source/tutorials/envs/customize_envs.md:204-210]()

---


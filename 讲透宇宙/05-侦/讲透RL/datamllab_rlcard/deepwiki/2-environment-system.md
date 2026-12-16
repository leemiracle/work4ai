<!-- source: DeepWiki mcp.deepwiki.com · repo datamllab/rlcard · page 2 Environment System · fetched 2026-11-13 -->

# Environment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docs/games.md](docs/games.md)
- [docs/toy-examples.md](docs/toy-examples.md)
- [rlcard/envs/__init__.py](rlcard/envs/__init__.py)
- [rlcard/games/gin_rummy/utils/settings.py](rlcard/games/gin_rummy/utils/settings.py)

</details>



The Environment System in RLCard provides a standardized interface for reinforcement learning agents to interact with various card games. It abstracts game-specific details and presents a common API that allows researchers to experiment with different games and algorithms while using the same code structure.

## Core Architecture

The Environment System serves as the central component that connects agents to the underlying game logic. It handles state representation, action encoding, and game flow management.

### Environment Hierarchy

```mermaid
graph TD
    Make["rlcard.make()"] --> Registry["Environment Registry"]
    Registry --> EnvClass["Environment Class\n(e.g., BlackjackEnv)"]
    EnvClass --> BaseEnv["Base Env Class"]
    EnvClass --> Game["Game Instance"]
    BaseEnv --> State["State Management"]
    BaseEnv --> AgentInterface["Agent Interface"]
    BaseEnv --> Running["Game Running"]
    Game --> GameEngine["Game Engine\n(Rules, Logic)"]
```

Sources: [rlcard/envs/__init__.py:1-49](), [README.md:242-275]()

In this architecture:
- `rlcard.make()` is the entry point function used to create environments
- The Environment Registry maintains mappings from environment IDs to environment classes
- Each game-specific environment class (e.g., BlackjackEnv) inherits from the base `Env` class and wraps a game
- The base `Env` class provides common functionality across all environments
- Game instances contain the actual card game logic and rules

### Interaction Flow

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Make as "rlcard.make()"
    participant Env as "Environment"
    participant Game as "Game Engine"
    participant Agent as "Agent"

    Client->>Make: make(env_id, config)
    Make->>Env: Create environment
    Env->>Game: Create game instance
    
    Client->>Env: set_agents([agents])
    
    Client->>Env: reset()
    Env->>Game: init_game()
    Game-->>Env: Initial state
    Env-->>Client: Initial state, player_id
    
    loop Game Loop
        Client->>Env: step(action)
        Env->>Game: step(action)
        Game-->>Env: Next state
        Env-->>Client: Next state, player_id
        
        alt Agent Decision
            Client->>Agent: step(state)
            Agent-->>Client: action
        end
    end
    
    Client->>Env: get_payoffs()
    Env->>Game: get_payoffs()
    Game-->>Env: payoffs
    Env-->>Client: payoffs
```

Sources: [docs/toy-examples.md:98-168](), [README.md:261-274]()

## Environment Creation and Registration

RLCard uses a registration mechanism to associate environment IDs with their implementation classes. This design pattern enables users to create environments by specifying a string ID rather than importing specific class implementations.

### Registration System

```mermaid
graph LR
    Register["register()"] --> Registry["Environment Registry"]
    Registry --> EnvMap["ID to Class Mapping"]
    Make["make()"] --> Registry
    Registry --> EnvClass["Environment Class"]
    EnvClass --> EnvInstance["Environment Instance"]
```

Sources: [rlcard/envs/__init__.py:1-49]()

Environments are registered in the initialization code using the `register` function. Each registration associates an environment ID with an entry point that specifies the class path:

```python
register(
    env_id='blackjack',
    entry_point='rlcard.envs.blackjack:BlackjackEnv',
)
```

Users create environments using the `make` function, which looks up the appropriate class in the registry:

```python
env = rlcard.make('blackjack')
```

## Base Environment Class

The base `Env` class defines the interface that all environment implementations must follow. It provides common functionality and a standard API for agent interactions.

### Environment Class Structure

```mermaid
classDiagram
    class Env {
        +game
        +num_actions
        +num_players
        +state_shape
        +action_shape
        +reset() tuple
        +step(action) tuple
        +step_back() tuple
        +set_agents(agents) None
        +run(is_training) tuple
        +get_player_id() int
        +get_state(player_id) dict
        +get_payoffs() list
        +get_perfect_information() dict
        -_extract_state(state) dict
        -_decode_action(action_id) Any
        -_get_legal_actions() dict
    }
```

Sources: [README.md:242-275](), [docs/toy-examples.md:139-150]()

The key attributes and methods of the base `Env` class include:
- **num_actions**: The size of the action space
- **num_players**: The number of players in the game
- **state_shape**: The dimensions of the state representations
- **action_shape**: The dimensions of the action representations (for games with complex actions)
- **reset()**: Initialize a new game and return the initial state
- **step(action)**: Take an action and return the next state
- **step_back()**: Revert to the previous state (when allowed)
- **set_agents()**: Associate agents with the environment
- **run()**: Execute a complete game with the assigned agents

### State and Action Flow

```mermaid
graph LR
    subgraph "Environment"
        Game["Raw Game State"] --> Extract["_extract_state()"]
        Extract --> Observation["Observation Vector"]
        Game --> GetLegal["_get_legal_actions()"]
        GetLegal --> LegalActions["Legal Actions"]
        ActionID["Action ID"] --> Decode["_decode_action()"]
        Decode --> GameAction["Game Action"]
    end

    subgraph "Agent"
        Observation --> AgentStep["agent.step()"]
        LegalActions --> AgentStep
        AgentStep --> ActionID
    end

    GameAction --> GameStep["game.step()"]
    GameStep --> NewGame["New Game State"]
    NewGame --> Game
```

Sources: [README.md:256-258](), [docs/toy-examples.md:164-168]()

This diagram illustrates how the environment:
1. Processes raw game states into observation vectors
2. Determines legal actions at each state
3. Receives action IDs from agents
4. Decodes these IDs into game-specific actions
5. Updates the game state based on these actions

## Environment Configuration

When creating an environment, users can provide a configuration dictionary to customize its behavior:

| Configuration | Type | Default | Description |
|--------------|------|---------|-------------|
| seed | int | None | Random seed for reproducibility |
| allow_step_back | bool | False | Whether to allow step_back for traversing the game tree |
| game_* | various | game-specific | Game-specific configurations (e.g., game_num_players) |

Sources: [README.md:242-249](), [rlcard/games/gin_rummy/utils/settings.py:78-169]()

For example, the Gin Rummy game has extensive configuration options that can be set through the `game_` prefix in the configuration:

```python
env = rlcard.make('gin-rummy', config={
    'seed': 42,
    'allow_step_back': True,
    'game_going_out_deadwood_count': 8  # Customize game rules
})
```

## State Representation

In RLCard, the state returned by the environment is a Python dictionary with a standard structure:

| Key | Description |
|-----|-------------|
| obs | The vectorized observation for RL agents |
| legal_actions | A dictionary of legal actions that can be taken |
| raw_obs | The raw (non-vectorized) observation of the current state |
| raw_legal_actions | The raw representation of legal actions |

Sources: [README.md:256-258](), [docs/games.md:31-40]()

The `obs` field contains a vector representation suitable for ML models, while `raw_obs` provides a human-readable representation. For example, in Leduc Hold'em, the observation vector encodes information about the player's hand, public cards, and chips.

## Environment-Agent Interaction

The Environment System provides two main interfaces for agent interaction:

### High-Level Interface

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Env as "Environment"
    participant Agent as "Agents"
    
    Client->>Env: set_agents([agents])
    Client->>Env: run(is_training=True)
    
    loop Until Game Over
        Env->>Agent: step(state) or eval_step(state)
        Agent-->>Env: action
        Env->>Env: step(action)
    end
    
    Env-->>Client: trajectories, payoffs
```

Sources: [README.md:259-263](), [docs/toy-examples.md:98-168]()

The high-level interface is designed for training and evaluation scenarios where:
1. Agents are set with `set_agents()`
2. A complete game is executed with `run()`
3. The function returns trajectories (state-action history) and final payoffs

### Low-Level Interface

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Env as "Environment"
    
    Client->>Env: reset()
    Env-->>Client: state, player_id
    
    loop Until Game Over
        Client->>Env: get_state(player_id)
        Env-->>Client: state
        Client->>Client: Determine action
        Client->>Env: step(action)
        Env-->>Client: next_state, next_player_id
    end
    
    Client->>Env: get_payoffs()
    Env-->>Client: payoffs
```

Sources: [README.md:264-274](), [docs/toy-examples.md:305-349]()

The low-level interface provides finer control for algorithms that need to navigate the game tree, such as:
1. Initialize with `reset()`
2. Manually control the simulation with `step()`
3. Access states with `get_state()`
4. Get final rewards with `get_payoffs()`
5. Optionally traverse backward with `step_back()` (if enabled)

## Available Environments

RLCard provides environments for a variety of card games, each registered with a unique ID:

| Game | Environment ID | Players | Information Type |
|------|---------------|---------|------------------|
| Blackjack | 'blackjack' | 1-N | Imperfect |
| Leduc Hold'em | 'leduc-holdem' | 2 | Imperfect |
| Limit Texas Hold'em | 'limit-holdem' | 2 | Imperfect |
| No-Limit Texas Hold'em | 'no-limit-holdem' | 2 | Imperfect |
| Dou Dizhu | 'doudizhu' | 3 | Imperfect |
| Mahjong | 'mahjong' | 4 | Imperfect |
| UNO | 'uno' | 2 | Imperfect |
| Gin Rummy | 'gin-rummy' | 2 | Imperfect |
| Bridge | 'bridge' | 4 | Imperfect |

Sources: [rlcard/envs/__init__.py:6-49](), [README.md:207-220]()

## Conclusion

The Environment System in RLCard provides a flexible and standardized interface for reinforcement learning research in card games. Through its registration mechanism and common API, it allows researchers to focus on developing algorithms rather than dealing with game-specific implementations.

For creating specific environments with the `rlcard.make` function, see [Creating Environments with rlcard.make](#2.1).

For detailed documentation on specific game implementations, see [Game Implementations](#3).

---


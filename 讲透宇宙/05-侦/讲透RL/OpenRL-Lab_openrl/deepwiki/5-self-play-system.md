<!-- source: DeepWiki mcp.deepwiki.com · repo OpenRL-Lab/openrl · page 5 Self-Play System · fetched 2026-11-13 -->

# Self-Play System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/selfplay/opponent_templates/tictactoe_opponent/info.json](examples/selfplay/opponent_templates/tictactoe_opponent/info.json)
- [examples/selfplay/selfplay.yaml](examples/selfplay/selfplay.yaml)
- [examples/selfplay/test_env.py](examples/selfplay/test_env.py)
- [examples/selfplay/train_selfplay.py](examples/selfplay/train_selfplay.py)
- [openrl/configs/utils.py](openrl/configs/utils.py)
- [openrl/selfplay/callbacks/selfplay_api.py](openrl/selfplay/callbacks/selfplay_api.py)
- [openrl/selfplay/opponents/base_opponent.py](openrl/selfplay/opponents/base_opponent.py)
- [openrl/selfplay/sample_strategy/base_sample_strategy.py](openrl/selfplay/sample_strategy/base_sample_strategy.py)
- [openrl/selfplay/sample_strategy/last_opponent.py](openrl/selfplay/sample_strategy/last_opponent.py)
- [openrl/selfplay/sample_strategy/random_opponent.py](openrl/selfplay/sample_strategy/random_opponent.py)
- [openrl/selfplay/selfplay_api/base_api.py](openrl/selfplay/selfplay_api/base_api.py)
- [openrl/selfplay/selfplay_api/opponent_model.py](openrl/selfplay/selfplay_api/opponent_model.py)
- [openrl/selfplay/selfplay_api/selfplay_api.py](openrl/selfplay/selfplay_api/selfplay_api.py)
- [openrl/selfplay/selfplay_api/selfplay_client.py](openrl/selfplay/selfplay_api/selfplay_client.py)
- [setup.py](setup.py)
- [tests/test_selfplay/test_train_selfplay.py](tests/test_selfplay/test_train_selfplay.py)

</details>



The Self-Play System in OpenRL provides a framework for training agents by having them compete against previous versions of themselves or other agents. This approach is particularly valuable for developing strong policies in competitive environments, where the quality of opponents directly impacts learning outcomes. The system manages opponent selection, tracks performance metrics, and integrates seamlessly with the overall training process.

For information about training multiple agents in cooperative or competitive settings in general, see [Multi-Agent Training](#7.3).

## Architecture Overview

The Self-Play System uses a client-server architecture built on Ray Serve to manage the opponent pool and battle results. The system consists of several key components working together to provide self-play capabilities.

### Self-Play System Architecture Diagram

```mermaid
flowchart TD
    subgraph "Self-Play System"
        API["SelfplayAPIServer"]
        Client["SelfPlayClient"]
        OppPool["Opponent Pool"]
        SampleStrat["Sample Strategies"]
        Callbacks["SelfplayCallback"]
        Wrappers["Environment Wrappers"]
        
        API <--> OppPool
        API <--> SampleStrat
        Client <--> API
        Callbacks --> Client
        Wrappers --> Client
    end
    
    subgraph "Training System"
        Agent["Agent"]
        Env["Environment"]
        
        Agent --> Callbacks
        Agent --> Env
        Env --> Wrappers
    end
    
    subgraph "Sample Strategies"
        Random["RandomOpponent"]
        Last["LastOpponent"]
        Skill["TrueSkill-based (future)"]
        
        SampleStrat --> Random
        SampleStrat --> Last
        SampleStrat --> Skill
    end
```

Sources: [openrl/selfplay/selfplay_api/selfplay_api.py:1-129](), [openrl/selfplay/selfplay_api/selfplay_client.py:1-94](), [openrl/selfplay/sample_strategy/random_opponent.py:1-29](), [openrl/selfplay/sample_strategy/last_opponent.py:1-28](), [openrl/selfplay/callbacks/selfplay_api.py:1-81]()

### Component Interaction Flow

```mermaid
sequenceDiagram
    participant Agent as "Agent"
    participant Env as "Environment"
    participant Wrapper as "OpponentPoolWrapper"
    participant Client as "SelfPlayClient"
    participant API as "SelfplayAPIServer"
    participant Pool as "Opponent Pool"
    
    Note over Agent,API: Training Setup Phase
    Agent->>API: Initialize Self-Play API (via callback)
    API->>API: Start Ray Serve server
    API->>API: Set sampling strategy
    
    Note over Agent,API: Training Loop
    Agent->>Env: Step in environment
    Env->>Wrapper: Process step
    Wrapper->>Client: Request opponent
    Client->>API: get_opponent()
    API->>Pool: Sample opponent using strategy
    Pool-->>API: Return selected opponent
    API-->>Client: Return opponent data
    Client-->>Wrapper: Provide opponent
    Wrapper-->>Env: Use opponent for interaction
    Env-->>Agent: Return observation, reward, etc.
    
    Note over Agent,API: After Episode
    Wrapper->>Client: Report battle results
    Client->>API: add_battle_result()
    API->>Pool: Update opponent TrueSkill ratings
    
    Note over Agent,API: Periodic Saving
    Agent->>Client: Save current model as opponent
    Client->>API: add_opponent()
    API->>Pool: Add to opponent pool
```

Sources: [openrl/selfplay/selfplay_api/selfplay_api.py:38-128](), [openrl/selfplay/selfplay_api/selfplay_client.py:23-93](), [openrl/selfplay/callbacks/selfplay_api.py:27-80]()

## Core Components

### SelfplayAPIServer

The `SelfplayAPIServer` is a Ray Serve application that manages the opponent pool and provides endpoints for:

1. Setting the sample strategy
2. Adding opponents to the pool
3. Retrieving opponents based on the current strategy
4. Tracking battle results

The server maintains a database of opponents and their performance metrics, including TrueSkill ratings that are updated after each battle.

Sources: [openrl/selfplay/selfplay_api/selfplay_api.py:36-129](), [openrl/selfplay/selfplay_api/base_api.py:52-59]()

### SelfPlayClient

The `SelfPlayClient` provides a convenient interface for interacting with the API server. It includes methods for:

```python
add_opponent(opponent_id, opponent_info)   # Add an opponent to the pool
get_opponent(opponent_players)             # Get opponent(s) for specified player(s)
set_sample_strategy(sample_strategy)       # Set the sampling strategy
add_battle_result(battle_info)             # Record battle results
```

Sources: [openrl/selfplay/selfplay_api/selfplay_client.py:23-93]()

### Opponent Model

The `OpponentModel` represents an opponent in the pool and tracks:

- Opponent ID and path
- Opponent type and information
- Battle history (wins, losses, draws)
- TrueSkill rating

```mermaid
classDiagram
    class OpponentModel {
        +string opponent_id
        +string opponent_path
        +Dict opponent_info
        +BattleHistory batch_history
        +TrueSkill rating
        +add_battle_result(result)
        +opponent_type()
    }
    
    class BattleHistory {
        +int num_games
        +int num_wins
        +int num_losses
        +int num_draws
        +List battle_results
        +update(result)
        +get_battle_info()
    }
    
    OpponentModel --> BattleHistory
```

Sources: [openrl/selfplay/selfplay_api/opponent_model.py:24-76]()

### Sample Strategies

The Self-Play System supports different strategies for selecting opponents from the pool:

1. **RandomOpponent**: Selects an opponent randomly from the pool
2. **LastOpponent**: Always selects the most recently added opponent
3. Additional strategies can be implemented by extending the `BaseSampleStrategy` class

Sources: [openrl/selfplay/sample_strategy/random_opponent.py:25-28](), [openrl/selfplay/sample_strategy/last_opponent.py:24-27](), [openrl/selfplay/sample_strategy/base_sample_strategy.py:26-32]()

## Setup and Installation

To use the Self-Play System, you need to install the necessary dependencies:

```bash
pip install "openrl[selfplay]"
```

This will install the required packages:
- Ray (with Ray Serve)
- PettingZoo
- TrueSkill
- Other dependencies

Sources: [setup.py:74-80]()

## Configuration

Self-play is configured via YAML configuration files. Here's an example configuration:

```yaml
globals:
  selfplay_api_host: 127.0.0.1
  selfplay_api_port: 13486

seed: 0
selfplay_api:
  host: 127.0.0.1
  port: 13486
lazy_load_opponent: true

callbacks:
  - id: "SelfplayAPI"
    args: {
        host: 127.0.0.1,
        port: 13486,
        sample_strategy: "RandomOpponent",
    }
  - id: "SelfplayCallback"
    args: {
        "save_freq": 100,
        "opponent_pool_path": "./opponent_pool/",
        "name_prefix": "opponent",
        "api_address": "http://127.0.0.1:13486/selfplay/",
        "opponent_template": "./opponent_templates/tictactoe_opponent",
        "clear_past_opponents": true,
        "copy_script_file": false,
        "verbose": 2,
    }
```

Key configuration options:
- `selfplay_api.host` and `selfplay_api.port`: Server address
- `lazy_load_opponent`: Optimization for loading opponents
- `callbacks`: Configuration for the SelfplayAPI and SelfplayCallback
- `sample_strategy`: Strategy for selecting opponents (e.g., "RandomOpponent", "LastOpponent")
- `save_freq`: How often to save the agent as an opponent
- `opponent_pool_path`: Directory to store opponent models
- `opponent_template`: Template for creating opponents

Sources: [examples/selfplay/selfplay.yaml:1-28]()

## Usage

### Basic Usage

To use self-play in your training process:

1. Create a configuration file with self-play settings
2. Use environment wrappers to enable self-play
3. Train your agent using the standard OpenRL training loop

Here's an example:

```python
# Load configuration
cfg_parser = create_config_parser()
cfg = cfg_parser.parse_args(["--config", "selfplay.yaml"])

# Create environment with self-play wrappers
env = make(
    "tictactoe_v3",
    env_num=10,
    asynchronous=True,
    opponent_wrappers=[RecordWinner, OpponentPoolWrapper],
    env_wrappers=[FlattenObservation],
    cfg=cfg,
)

# Create neural network and agent
net = Net(env, cfg=cfg, device="cuda" if torch.cuda.is_available() else "cpu")
agent = Agent(net)

# Train with self-play
agent.train(total_time_steps=20000)
```

Sources: [examples/selfplay/train_selfplay.py:14-39]()

### Environment Wrappers

Two key environment wrappers are used for self-play:

1. **OpponentPoolWrapper**: Selects opponents from the pool during training
2. **RecordWinner**: Tracks and reports match outcomes to update opponent ratings

These wrappers are applied to the environment when it's created using the `make` function.

Sources: [tests/test_selfplay/test_train_selfplay.py:63-71](), [examples/selfplay/train_selfplay.py:21-28]()

## Evaluation

After training with self-play, you can evaluate your agent against random opponents or other baselines:

```python
env = make(
    "tictactoe_v3",
    env_num=1,
    asynchronous=True,
    opponent_wrappers=[RandomOpponentWrapper],
    env_wrappers=[FlattenObservation],
    auto_reset=False,
)

# Load your trained agent
agent = Agent(net)
agent.load("./selfplay_agent/")
agent.set_env(env)

# Run evaluation episodes
total_reward = 0.0
ep_num = 5
for ep_now in range(ep_num):
    obs, info = env.reset()
    done = False
    
    while not np.any(done):
        action, _ = agent.act(obs, info, deterministic=True)
        obs, r, done, info = env.step(action)
        
        if np.any(done):
            total_reward += np.mean(r) > 0
            
print(f"win rate: {total_reward/ep_num}")
```

Sources: [examples/selfplay/train_selfplay.py:42-84]()

## Advanced Features

### TrueSkill Ratings

The Self-Play System uses Microsoft's TrueSkill algorithm to rate opponents based on their performance. These ratings are updated after each battle and can be used to select appropriate challengers.

```python
# From SelfplayAPIServer.add_battle_result
the_winner.rating, the_loser.rating = trueskill.rate_1vs1(
    the_winner.rating, the_loser.rating, drawn=drawn
)
```

Sources: [openrl/selfplay/selfplay_api/selfplay_api.py:124-126]()

### Battle History Tracking

The system maintains detailed battle statistics for each opponent:

- Total games played
- Number of wins, losses, and draws
- Win rate, loss rate, and draw rate

This information can be used to analyze agent performance over time.

Sources: [openrl/selfplay/selfplay_api/opponent_model.py:30-54]()

## Implementation Considerations

### Ray Serve Backend

The self-play system uses Ray Serve as its backend, providing:
- Scalable opponent management
- HTTP API for component communication
- Asynchronous operation

The server is automatically started and stopped as part of the training process through callbacks.

Sources: [openrl/selfplay/callbacks/selfplay_api.py:42-53](), [openrl/selfplay/callbacks/selfplay_api.py:72-80]()

### Opponent Templates

Opponent templates provide a structure for creating new opponents. They include:
- Type information
- Description
- Any necessary code or configuration

```json
{
  "opponent_type": "tictactoe_opponent",
  "description": "used for tictactoe game, need to load a neural network"
}
```

Sources: [examples/selfplay/opponent_templates/tictactoe_opponent/info.json:1-4]()

## Conclusion

The Self-Play System in OpenRL provides a robust framework for training agents through competition with themselves. By maintaining a pool of opponents at various skill levels and with different strategies, agents can continually improve against increasingly challenging opposition, leading to more robust and effective policies.

---


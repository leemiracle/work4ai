<!-- source: DeepWiki mcp.deepwiki.com · repo datamllab/rlcard · page 1 Introduction to RLCard · fetched 2026-11-13 -->

# Introduction to RLCard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docs/algorithms.md](docs/algorithms.md)
- [docs/games.md](docs/games.md)
- [docs/high-level-design.md](docs/high-level-design.md)
- [docs/toy-examples.md](docs/toy-examples.md)
- [rlcard/__init__.py](rlcard/__init__.py)
- [rlcard/agents/human_agents/__init__.py](rlcard/agents/human_agents/__init__.py)
- [rlcard/games/gin_rummy/utils/settings.py](rlcard/games/gin_rummy/utils/settings.py)
- [setup.py](setup.py)
- [tests/utils/test_logger.py](tests/utils/test_logger.py)

</details>



RLCard is a toolkit for reinforcement learning in card games, designed to bridge the gap between reinforcement learning algorithms and imperfect information games. It provides a unified interface for various card game environments and implementations of popular reinforcement learning algorithms, making it easier for researchers and practitioners to develop and test RL techniques on card games.

For more detailed information about installation and setup, see [Installation and Setup](#1.1).

## Overview and Purpose

RLCard supports multiple card game environments with easy-to-use interfaces for implementing various reinforcement learning and search algorithms. The toolkit serves as a comprehensive platform that allows researchers to:

- Experiment with different reinforcement learning algorithms on card games
- Develop and test new algorithms in imperfect information environments
- Benchmark performance against existing methods
- Create intelligent agents for popular card games

Sources: [README.md:13-13](), [README.md:99-168]()

## Core Architecture

RLCard follows a modular architecture with several key components designed to work together seamlessly.

```mermaid
graph TD
    subgraph "Core Components"
        Make["rlcard.make()"] --> Env["Environment"]
        Env --> Game["Game Logic"]
        Game --> Dealer["Dealer"]
        Game --> Judger["Judger"]
        Game --> Player["Players"]
        Game --> Round["Round"]
        Env --> Agent["Agents"]
    end
    
    subgraph "Agents"
        Agent --> DQN["DQN Agent"]
        Agent --> NFSP["NFSP Agent"]
        Agent --> CFR["CFR Agent"]
        Agent --> Random["Random Agent"]
        Agent --> Rule["Rule-based Agents"]
    end
    
    subgraph "Game Environments"
        Env --> Blackjack["Blackjack"]
        Env --> Holdem["Limit/No-Limit Holdem"]
        Env --> Leduc["Leduc Holdem"]
        Env --> Doudizhu["Dou Dizhu"]
        Env --> GinRummy["Gin Rummy"]
        Env --> Uno["UNO"]
        Env --> Mahjong["Mahjong"]
        Env --> Bridge["Bridge"]
    end
```

Sources: [README.md:275-281](), [docs/high-level-design.md:1-29]()

## Component Interaction Flow

The interaction between the main components follows a clear flow that enables training and evaluation of agents:

```mermaid
sequenceDiagram
    participant Client as "Training Code"
    participant Env as "Environment"
    participant Game as "Game Logic"
    participant Agent as "Agent"
    
    Client->>Env: rlcard.make(game_name)
    Client->>Env: env.set_agents([agents])
    Client->>Env: env.reset()
    Env->>Game: init_game()
    Game-->>Env: initial_state, first_player_id
    
    loop Until game is over
        Env->>Agent: agent.step(state)
        Agent-->>Env: action
        Env->>Game: step(action)
        Game-->>Env: next_state, next_player_id
    end
    
    Client->>Env: env.get_payoffs()
    Env->>Game: get_payoffs()
    Game-->>Env: payoffs
    Env-->>Client: payoffs
```

Sources: [README.md:242-274](), [docs/high-level-design.md:5-15]()

## Key Components

### Environments

Environments wrap game logic and provide standardized interfaces for agents to interact with. They handle state representation, action encoding, and reward calculation. Each environment implements the base `Env` class which defines common interfaces.

```mermaid
classDiagram
    class Env {
        +game
        +state_shape
        +action_shape
        +reset()
        +step(action)
        +step_back()
        +set_agents(agents)
        +run(is_training)
        +get_payoffs()
        +_extract_state(state)*
        +_decode_action(action_id)*
        +_get_legal_actions()*
    }
    
    class Game {
        +init_game()
        +step(action)
        +step_back()
        +get_state(player_id)
        +get_legal_actions()
        +get_payoffs()
        +is_over()
    }
    
    Env --> Game : contains
```

Sources: [README.md:245-253](), [docs/high-level-design.md:4-15]()

### Games

Card games in RLCard follow a common structure with the following components:

- **Game**: Manages the game flow and rules
- **Dealer**: Shuffles and deals cards
- **Judger**: Determines winners and calculates payoffs
- **Player**: Represents a player in the game
- **Round**: Manages the rounds within a game

Sources: [docs/high-level-design.md:16-25]()

### Agents

Agents are decision-makers that interact with environments. RLCard provides implementations of several reinforcement learning algorithms:

```mermaid
classDiagram
    class Agent {
        +step(state)
        +eval_step(state)
        +feed(ts)
    }
    
    class DQNAgent {
        -q_estimator
        -target_estimator
        -memory
        +update_target_network()
        +train()
    }
    
    class NFSPAgent {
        -rl_agent
        -sl_agent
        -reservoir_buffer
        +train_sl()
    }
    
    class CFRAgent {
        -regrets
        -average_policy
        +train()
    }
    
    Agent <|-- DQNAgent
    Agent <|-- NFSPAgent
    Agent <|-- CFRAgent
```

Sources: [README.md:221-240](), [docs/high-level-design.md:27-29](), [docs/algorithms.md:8-22]()

### State and Action Flow

RLCard uses a standardized approach to handle state and action representations across different games:

```mermaid
flowchart LR
    subgraph "Environment"
        rawState["Raw Game State"] --> extractState["_extract_state"]
        extractState --> observation["Observation Vector"]
        extractState --> legalActions["Legal Actions"]
        action["Action ID"] --> decodeAction["_decode_action"]
        decodeAction --> gameAction["Game Action"]
    end
    
    subgraph "Agent"
        observation --> agentStep["agent.step"]
        legalActions --> agentStep
        agentStep --> action
    end
    
    subgraph "Game"
        gameAction --> gameStep["game.step"]
        gameStep --> newRawState["New Raw State"]
        newRawState --> rawState
    end
```

Sources: [README.md:256-258]()

## Supported Games

RLCard includes implementations of various card games with different levels of complexity:

| Game | InfoSet Number | InfoSet Size | Action Size | Environment Name |
| ---- | -------------- | ------------ | ----------- | ---------------- |
| Blackjack | 10^3 | 10^1 | 10^0 | `blackjack` |
| Leduc Hold'em | 10^2 | 10^2 | 10^0 | `leduc-holdem` |
| Limit Texas Hold'em | 10^14 | 10^3 | 10^0 | `limit-holdem` |
| Dou Dizhu | 10^53 ~ 10^83 | 10^23 | 10^4 | `doudizhu` |
| Mahjong | 10^121 | 10^48 | 10^2 | `mahjong` |
| No-limit Texas Hold'em | 10^162 | 10^3 | 10^4 | `no-limit-holdem` |
| UNO | 10^163 | 10^10 | 10^1 | `uno` |
| Gin Rummy | 10^52 | - | - | `gin-rummy` |
| Bridge | - | - | - | `bridge` |

Sources: [README.md:206-220](), [docs/games.md:1-12]()

## Supported Algorithms

The toolkit provides implementations of several reinforcement learning algorithms:

| Algorithm | Description | Reference |
| --------- | ----------- | --------- |
| Deep Monte-Carlo (DMC) | Effective for complex games like Dou Dizhu | [docs/algorithms.md:8-9]() |
| Deep Q-Learning (DQN) | Value-based reinforcement learning | [docs/algorithms.md:11-17]() |
| Neural Fictitious Self-Play (NFSP) | Combines RL and supervised learning | [docs/algorithms.md:18-19]() |
| Counterfactual Regret Minimization (CFR) | For solving imperfect information games | [docs/algorithms.md:21-22]() |

Sources: [README.md:221-228](), [docs/algorithms.md:1-22]()

## Basic Usage

Here's a simple example demonstrating how to use RLCard with random agents:

```python
import rlcard
from rlcard.agents import RandomAgent

# Create the environment
env = rlcard.make('blackjack')

# Create and set random agents
agent = RandomAgent(num_actions=env.num_actions)
env.set_agents([agent for _ in range(env.num_players)])

# Print environment information
print(f"Number of actions: {env.num_actions}")  # 2
print(f"Number of players: {env.num_players}")  # 1
print(f"State shape: {env.state_shape}")        # [[2]]
print(f"Action shape: {env.action_shape}")      # [None]

# Run a complete game
trajectories, payoffs = env.run()
```

Sources: [README.md:137-152]()

## Installation

RLCard requires Python 3.6+ and can be installed using pip:

```bash
# Basic installation (card environments only)
pip install rlcard

# Installation with PyTorch implementations
pip install rlcard[torch]
```

For development, you can clone the repository and install it in development mode:

```bash
git clone https://github.com/datamllab/rlcard.git
cd rlcard
pip install -e .
pip install -e .[torch]
```

Sources: [README.md:99-133](), [setup.py:1-55]()

## Conclusion

RLCard provides a comprehensive toolkit for conducting reinforcement learning research in card games. Its modular design, standardized interfaces, and support for multiple games and algorithms make it a valuable resource for researchers and practitioners in the field of reinforcement learning for imperfect information games.

For further exploration, you can refer to the other sections of this wiki, check out the examples provided in the repository, or visit the official website at [https://www.rlcard.org](https://www.rlcard.org).

Sources: [README.md:13-13](), [README.md:284-290]()

---


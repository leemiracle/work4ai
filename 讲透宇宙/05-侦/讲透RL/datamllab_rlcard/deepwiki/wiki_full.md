# Page: Introduction to RLCard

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docs/games.md](docs/games.md)
- [docs/toy-examples.md](docs/toy-examples.md)
- [rlcard/__init__.py](rlcard/__init__.py)
- [rlcard/agents/human_agents/__init__.py](rlcard/agents/human_agents/__init__.py)
- [rlcard/games/gin_rummy/utils/settings.py](rlcard/games/gin_rummy/utils/settings.py)
- [setup.py](setup.py)
- [tests/utils/test_logger.py](tests/utils/test_logger.py)

</details>



This document provides detailed instructions for installing the RLCard framework and setting up your first environment. RLCard is a toolkit for reinforcement learning research in card games, supporting various game environments and algorithms. For information about the core concepts of RLCard, see [Key Concepts](#1.2).

## System Requirements

Before installing RLCard, ensure your system meets the following requirements:

- **Python**: 3.7 or higher
- **pip**: Recent version of pip package manager
- **Operating System**: Platform-independent (Windows, macOS, Linux)

Sources: [setup.py:45-51](), [README.md:99-100]()

## Installation Methods

RLCard can be installed using several methods depending on your needs. The simplest approach is to use pip, but alternatives are available for specific requirements.

### Standard Installation

The default installation includes only the card game environments without the learning algorithms:

```bash
pip3 install rlcard
```

Sources: [README.md:102-104]()

### Installation with PyTorch Support

To use the PyTorch implementation of training algorithms, install RLCard with additional dependencies:

```bash
pip3 install rlcard[torch]
```

Sources: [README.md:105-108](), [setup.py:6-8]()

### Installation from Source

To get the latest development version, clone the repository from GitHub:

```bash
git clone https://github.com/datamllab/rlcard.git
```

For faster cloning (single branch):

```bash
git clone -b master --single-branch --depth=1 https://github.com/datamllab/rlcard.git
```

Then install from the local source:

```bash
cd rlcard
pip3 install -e .
pip3 install -e .[torch]  # With PyTorch support
```

Sources: [README.md:113-126]()

### Installation via Conda

RLCard is also available via conda:

```bash
conda install -c toubun rlcard
```

Note that conda installation only provides the card environments. You'll need to manually install PyTorch if required.

Sources: [README.md:128-134]()

## Installation Flow

The diagram below illustrates the RLCard installation process and dependencies:

```mermaid
flowchart TD
    subgraph "Prerequisites"
        Python["Python 3.7+"]
        Pip["pip package manager"]
    end

    subgraph "Installation Methods"
        StandardPip["pip install rlcard"]
        TorchPip["pip install rlcard[torch]"]
        SourceInstall["Install from source"]
        CondaInstall["conda install -c toubun rlcard"]
    end

    subgraph "Core Dependencies"
        Numpy["numpy >= 1.16.3"]
        Termcolor["termcolor"]
    end

    subgraph "Optional Dependencies"
        Torch["PyTorch"]
        GitPython["GitPython"]
        Gitdb2["gitdb2"]
        Matplotlib["matplotlib"]
    end

    Python --> StandardPip
    Pip --> StandardPip
    StandardPip --> Numpy
    StandardPip --> Termcolor

    Python --> TorchPip
    Pip --> TorchPip
    TorchPip --> Numpy
    TorchPip --> Termcolor
    TorchPip --> Torch
    TorchPip --> GitPython
    TorchPip --> Gitdb2
    TorchPip --> Matplotlib

    Python --> SourceInstall
    Pip --> SourceInstall
    SourceInstall --> Numpy
    SourceInstall --> Termcolor

    Python --> CondaInstall
    CondaInstall --> Numpy
    CondaInstall --> Termcolor
```

Sources: [setup.py:40-44](), [setup.py:6-8](), [README.md:99-134]()

## Initial Setup and Basic Usage

After installing RLCard, you can quickly set up your first environment and run a game. The following sections explain the basic steps.

### Importing RLCard

First, import the necessary modules:

```python
import rlcard
from rlcard.agents import RandomAgent
```

### Creating an Environment

Use the `rlcard.make()` function to create a game environment:

```python
env = rlcard.make('blackjack')
```

The `make` function accepts an environment ID (e.g., 'blackjack', 'leduc-holdem', 'doudizhu') and an optional configuration dictionary.

### Setting Up Agents

Create agents and assign them to the environment:

```python
agent = RandomAgent(num_actions=env.num_actions)
env.set_agents([agent for _ in range(env.num_players)])
```

### Running a Game

Run a complete game and get the results:

```python
trajectories, payoffs = env.run()
```

Sources: [README.md:138-152](), [README.md:243-255]()

## Environment Creation System

The following diagram shows how the environment creation works in RLCard:

```mermaid
graph TD
    subgraph "Environment Creation Flow"
        make["rlcard.make(env_id, config)"]
        envRegistry["Environment Registry"]
        config["Configuration Options:
        - seed
        - allow_step_back
        - game specific configs"]
        
        make --> envRegistry
        config --> make
        
        envRegistry --> Environment["Environment Instance"]
        Environment --> Game["Game Logic"]
        Environment --> |"Exposes"| Properties["Properties:
        - num_actions
        - num_players
        - state_shape
        - action_shape"]
    end
    
    subgraph "Agent Setup"
        Agent["Agent Object"] --> |"set_agents()"| Environment
    end
    
    subgraph "Game Execution"
        Environment --> |"run()"| Trajectories["Trajectories"]
        Environment --> |"run()"| Payoffs["Payoffs"]
    end
```

Sources: [README.md:243-255](), [README.md:226-236]()

## Configuration Options

When creating an environment with `rlcard.make()`, you can provide a configuration dictionary with the following options:

| Option | Default | Description |
|--------|---------|-------------|
| `seed` | `None` | Set a local random seed for reproducibility |
| `allow_step_back` | `False` | Enable the `step_back` function for tree traversal |
| Game-specific options | Varies | Options starting with `game_`, e.g., `game_num_players` for Blackjack |

Example of creating an environment with configuration:

```python
env = rlcard.make('blackjack', config={'seed': 42, 'allow_step_back': True})
```

Sources: [README.md:243-248]()

## Available Environments

RLCard supports multiple card game environments. Below is a table of the available environments:

| Environment ID | Game | Players | Description |
|----------------|------|---------|-------------|
| `blackjack` | Blackjack | 1+ | Player tries to get as close to 21 as possible without exceeding it |
| `leduc-holdem` | Leduc Hold'em | 2 | Simplified poker variant with 6 cards |
| `limit-holdem` | Limit Texas Hold'em | 2 | Fixed limit version of Texas Hold'em poker |
| `doudizhu` | Dou Dizhu | 3 | Popular Chinese card game (landlord vs. peasants) |
| `mahjong` | Mahjong | 4 | Tile-based game commonly played in Asia |
| `no-limit-holdem` | No-Limit Texas Hold'em | 2 | Texas Hold'em with unlimited bet sizing |
| `uno` | UNO | 2+ | Card game where players match cards by color or number |
| `gin-rummy` | Gin Rummy | 2 | Card-matching game focusing on building melds |
| `bridge` | Bridge | 4 | Partnership trick-taking card game |

Sources: [README.md:206-220](), [docs/games.md:1-12]()

## Verification

You can verify your installation by running a simple example:

```python
import rlcard
from rlcard.agents import RandomAgent

env = rlcard.make('blackjack')
env.set_agents([RandomAgent(num_actions=env.num_actions)])

print(f"Number of actions: {env.num_actions}")  # Should print 2
print(f"Number of players: {env.num_players}")  # Should print 1
print(f"State shape: {env.state_shape}")        # Should print [[2]]
print(f"Action shape: {env.action_shape}")      # Should print [None]

trajectories, payoffs = env.run()
print(f"Payoffs: {payoffs}")
```

Sources: [README.md:138-152]()

## Basic System Architecture

This diagram illustrates how the components in RLCard interact during the setup and execution phases:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Make as "rlcard.make()"
    participant Env as "Environment"
    participant Game as "Game Logic"
    participant Agent as "Agent"
    
    User->>Make: rlcard.make(game_name, config)
    Make->>Env: Create environment
    Env->>Game: Initialize game
    
    User->>Agent: Create agent(s)
    User->>Env: env.set_agents([agents])
    
    User->>Env: env.run()
    Env->>Game: init_game()
    Game-->>Env: initial_state
    
    loop Until game is over
        Env->>Agent: agent.step(state)
        Agent-->>Env: action
        Env->>Game: step(action)
        Game-->>Env: next_state
    end
    
    Env->>Game: get_payoffs()
    Game-->>Env: payoffs
    Env-->>User: trajectories, payoffs
```

Sources: [README.md:138-152](), [README.md:257-274]()

## Troubleshooting

If you encounter issues during installation or setup:

1. **Dependency Errors**: Ensure your Python version is 3.7 or higher.
   ```bash
   python --version
   ```

2. **PyTorch Installation Issues**: If `pip3 install rlcard[torch]` fails, try installing PyTorch separately following the official instructions on the PyTorch website.

3. **Version Compatibility**: Check your installed version with:
   ```python
   import rlcard
   print(rlcard.__version__)
   ```
   The expected output should match the current version (e.g., `1.2.0`).

Sources: [rlcard/__init__.py:1-4]()

## Next Steps

After successfully installing and setting up RLCard, you can explore:

- The different game environments available in RLCard (see [Game Implementations](#3))
- Reinforcement learning agents (see [Reinforcement Learning Agents](#4))
- Running examples from the examples directory (see [Examples and Tutorials](#6))

---

# Page: Key Concepts

# Key Concepts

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
- [rlcard/envs/__init__.py](rlcard/envs/__init__.py)
- [rlcard/games/gin_rummy/utils/settings.py](rlcard/games/gin_rummy/utils/settings.py)

</details>



This page introduces the core concepts and terminology used throughout the RLCard framework. Understanding these concepts is essential for effectively using RLCard for reinforcement learning research in card games. For detailed information about specific environments, see [Environment System](#2), and for implementation details of available games, see [Game Implementations](#3).

## Core Architecture

RLCard is structured around several key components that work together to enable reinforcement learning research in card games. The diagram below shows the high-level architecture:

```mermaid
flowchart TD
    subgraph "Framework Entry Point"
        rlcardMake["rlcard.make()"]
    end

    subgraph "Core Components"
        Env["Env Class"]
        Game["Game Class"]
        Agent["Agent Class"]
    end

    subgraph "Game Components"
        Dealer["Dealer"]
        Judger["Judger"]
        Player["Player"]
        Round["Round"]
    end

    rlcardMake --> Env
    Env --> Game
    Game --> Dealer
    Game --> Judger
    Game --> Player
    Game --> Round
    Env --> Agent
```

Sources: [docs/high-level-design.md](), [README.md]()

### Environment Layer

The Environment (`Env`) acts as a wrapper around the underlying game logic, providing standardized interfaces for reinforcement learning algorithms to interact with different card games. Environments are created using the `rlcard.make()` function which returns an instance of the appropriate environment class based on the specified game.

```mermaid
classDiagram
    class Env {
        +game
        +state_shape
        +action_shape
        +num_actions
        +num_players
        +reset()
        +step(action)
        +run(is_training)
        +set_agents(agents)
        +get_state(player_id)
        +get_payoffs()
        +_extract_state(state)*
        +_decode_action(action_id)*
    }

    class BlackjackEnv {
        +_extract_state(state)
        +_decode_action(action_id)
        +_get_legal_actions()
    }

    class LeducholdemEnv {
        +_extract_state(state)
        +_decode_action(action_id)
        +_get_legal_actions()
    }

    Env <|-- BlackjackEnv
    Env <|-- LeducholdemEnv
```

Sources: [rlcard/envs/__init__.py](), [README.md:243-255]()

### Game Architecture

Each card game follows a common architectural pattern consisting of several key components:

- **Game**: Manages the overall game flow and state
- **Round**: Represents a part of a game sequence
- **Dealer**: Responsible for shuffling and distributing cards
- **Judger**: Makes decisions about the game state and determines payoffs
- **Player**: Represents each player in the game

```mermaid
classDiagram
    class Game {
        +init_game()
        +step(action)
        +get_state(player_id)
        +get_legal_actions()
        +get_payoffs()
        +is_over()
    }

    class Round {
        +proceed_round(action)
    }

    class Dealer {
        +shuffle()
        +deal_cards()
    }

    class Judger {
        +judge_winner()
        +judge_payoffs()
    }

    class Player {
        +play_card(action)
    }

    Game --> Round : contains
    Game --> Dealer : contains
    Game --> Judger : contains
    Game --> Player : contains
```

Sources: [docs/high-level-design.md:16-26]()

## State and Action Handling

A crucial concept in RLCard is how game states and actions are represented and processed through the environment and agent systems.

### State Representation

In RLCard, a state is represented as a Python dictionary with the following key components:

| Key | Description |
|-----|-------------|
| `obs` | Vector representation of the observation, processed for machine learning |
| `legal_actions` | Actions that are legal in the current state |
| `raw_obs` | Raw observation data from the game (human-readable) |
| `raw_legal_actions` | Raw representation of legal actions (human-readable) |

The environment transforms the raw game state into observations that can be processed by learning algorithms:

```mermaid
flowchart LR
    subgraph "Environment"
        rawState["Raw Game State"] --> extractState["_extract_state()"]
        extractState --> obs["Observation Vector"]
        extractState --> legalActions["Legal Actions"]
    end

    subgraph "Agent"
        obs --> agentStep["agent.step()"]
        legalActions --> agentStep
        agentStep --> actionID["Action ID"]
    end

    subgraph "Environment"
        actionID --> decodeAction["_decode_action()"]
        decodeAction --> gameAction["Game Action"]
    end

    subgraph "Game"
        gameAction --> gameStep["game.step()"]
        gameStep --> newRawState["New Raw State"]
    end
```

Sources: [README.md:256-258]()

### Game-Specific State Representation

Each game in RLCard has its own specific state representation:

- **Blackjack**: Represented as `[player_score, dealer_score]`
- **Leduc Hold'em**: 36-dimension vector representing cards and chips
- **Limit Texas Hold'em**: 72-dimension vector representing cards and betting history
- **Dou Dizhu**: Complex dictionary structure with observed cards and actions
- **Mahjong**: 6 feature planes of 34×4 dimensions representing different card sets
- **UNO**: Dictionary structure with hand, target, and played cards

Sources: [docs/games.md]()

## Agent System

Agents in RLCard interact with environments to make decisions. The framework supports various types of agents, from simple rule-based agents to complex reinforcement learning agents.

### Agent Interface

All agents in RLCard implement a common interface:

```mermaid
classDiagram
    class Agent {
        +step(state)
        +eval_step(state)
        +feed(ts)
    }

    class RandomAgent {
        +step(state)
        +eval_step(state)
    }

    class DQNAgent {
        -q_estimator
        -target_estimator
        -memory
        +step(state)
        +eval_step(state)
        +feed(ts)
        +train()
    }

    class NFSPAgent {
        -rl_agent
        -sl_agent
        -avg_policy
        +step(state)
        +eval_step(state)
        +feed(ts)
        +train_rl()
        +train_sl()
    }
    
    class CFRAgent {
        -game_tree
        -regrets
        -avg_strategy
        +train()
    }

    Agent <|-- RandomAgent
    Agent <|-- DQNAgent
    Agent <|-- NFSPAgent
    Agent <|-- CFRAgent
```

Sources: [README.md:280-283](), [docs/algorithms.md]()

### Environment-Agent Interaction Flow

The following diagram illustrates how environments and agents interact during training or evaluation:

```mermaid
sequenceDiagram
    participant Client as Training Code
    participant Env as Environment
    participant Game as Game Logic
    participant Agent as RL Agent
    
    Client->>Env: rlcard.make(game_name)
    Client->>Env: env.set_agents([agents])
    Client->>Env: env.run(is_training=True)
    
    loop Until game completes
        Env->>Game: init_game() or step(action)
        Game-->>Env: state, player_id
        Env->>Env: _extract_state(state)
        Env->>Agent: agent.step(state) or eval_step(state)
        Agent-->>Env: action_id
        Env->>Env: _decode_action(action_id)
        Env->>Game: step(action)
    end
    
    Game-->>Env: terminal_state
    Env->>Game: get_payoffs()
    Game-->>Env: payoffs
    Env-->>Client: trajectories, payoffs
    
    Client->>Agent: feed(trajectories)
    Client->>Agent: train()
```

Sources: [docs/toy-examples.md](), [README.md:260-275]()

## Supported Games

RLCard supports multiple card games with varying levels of complexity:

| Game | Info Set Number | Action Space Size | Environment Name |
|------|----------------|-------------------|------------------|
| Blackjack | 10³ | 10⁰ | `blackjack` |
| Leduc Hold'em | 10² | 10⁰ | `leduc-holdem` |
| Limit Texas Hold'em | 10¹⁴ | 10⁰ | `limit-holdem` |
| Dou Dizhu | 10⁵³-10⁸³ | 10⁴ | `doudizhu` |
| Mahjong | 10¹²¹ | 10² | `mahjong` |
| No-limit Texas Hold'em | 10¹⁶² | 10⁴ | `no-limit-holdem` |
| UNO | 10¹⁶³ | 10¹ | `uno` |
| Gin Rummy | 10⁵² | - | `gin-rummy` |
| Bridge | - | - | `bridge` |

Sources: [README.md:206-220]()

## Training and Evaluation

RLCard provides utilities for training reinforcement learning agents and evaluating their performance.

### Training Loop

A typical training loop in RLCard involves:

1. Creating an environment with `rlcard.make()`
2. Initializing agents
3. Setting agents with `env.set_agents()`
4. Running episodes with `env.run(is_training=True)`
5. Feeding trajectories to agents for learning
6. Periodically evaluating performance

```mermaid
flowchart TD
    A["Initialize Environment and Agents"] --> B["Set Agents"]
    B --> C["Run Episodes"]
    C --> D["Collect Trajectories"]
    D --> E["Feed Trajectories to Agents"]
    E --> F["Train Agents"]
    F --> G{"Evaluation\nPeriod?"}
    G -->|No| C
    G -->|Yes| H["Run Evaluation"]
    H --> I["Log Performance"]
    I --> C
```

Sources: [docs/toy-examples.md:98-302]()

### Game Specific Configurations

Some games in RLCard support specific configurations that can be passed when creating the environment:

```python
env = rlcard.make('blackjack', config={'game_num_players': 2})
```

This allows customizing various aspects of the game environment, such as the number of players in Blackjack or the specific rule variations in Gin Rummy.

Sources: [rlcard/games/gin_rummy/utils/settings.py](), [CONTRIBUTING.md:25-32]()

## Algorithms

RLCard supports several reinforcement learning algorithms:

### Deep Monte-Carlo (DMC)
A highly effective algorithm for complex card games like Dou Dizhu that shows human-level performance.

### Deep Q-Learning (DQN)
Basic reinforcement learning algorithm that learns the quality of actions in different states.

### Neural Fictitious Self-Play (NFSP)
An end-to-end approach that combines reinforcement learning with supervised learning through self-play.

### Counterfactual Regret Minimization (CFR)
A regret minimization method specifically designed for imperfect information games.

```mermaid
flowchart LR
    subgraph "Perfect Information"
        direction TB
        DQN["DQN\n(Value Based RL)"]
        DMC["DMC\n(Monte Carlo RL)"]
    end
    
    subgraph "Imperfect Information"
        direction TB
        NFSP["NFSP\n(Self-Play + RL)"]
        CFR["CFR\n(Regret Minimization)"]
    end
```

Sources: [docs/algorithms.md](), [README.md:221-228]()

---

# Page: Environment System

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

# Page: Creating Environments with rlcard.make

# Creating Environments with rlcard.make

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



This document explains how to create and configure game environments in RLCard using the `rlcard.make` function. This function is the primary entry point for creating environments that can be used with reinforcement learning agents. For information about available agents, see section 4 on Reinforcement Learning Agents.

## 1. Overview of rlcard.make

The `rlcard.make` function creates an environment instance for a specified card game. It handles the registration and initialization process, enabling you to quickly set up environments for training or evaluation.

```python
import rlcard
env = rlcard.make('blackjack')
```

This function serves as the bridge between your reinforcement learning code and the underlying game implementations in RLCard.

```mermaid
flowchart TD
    subgraph "Environment Creation Process"
        make["rlcard.make()"] --> registration["Environment Registration"]
        registration --> gameInstance["Game Instance"]
        gameInstance --> envWrapper["Environment Wrapper"]
    end
```

Sources: [rlcard/envs/__init__.py:1-4]()

## 2. Basic Syntax and Parameters

### Basic Usage

The basic syntax for creating an environment is:

```python
env = rlcard.make(env_id, config={})
```

Parameters:
- `env_id`: String identifier for the desired environment
- `config`: Optional dictionary of configuration parameters

### Available Environment IDs

RLCard supports a variety of card games, each with its own environment ID:

| Environment ID | Game | Description |
|----------------|------|-------------|
| `'blackjack'` | Blackjack | A single-player casino card game |
| `'leduc-holdem'` | Leduc Hold'em | A simplified poker variant |
| `'limit-holdem'` | Limit Texas Hold'em | Texas Hold'em with fixed bet sizes |
| `'no-limit-holdem'` | No-Limit Texas Hold'em | Texas Hold'em with variable betting |
| `'doudizhu'` | Dou Dizhu | A popular Chinese climbing card game |
| `'mahjong'` | Mahjong | A tile-based game common in Asia |
| `'uno'` | UNO | A shedding-type card game with colorful cards |
| `'gin-rummy'` | Gin Rummy | A two-player card game of matching sets |
| `'bridge'` | Bridge | A trick-taking card game with four players |

Sources: [rlcard/envs/__init__.py:6-49](), [README.md:209-220]()

## 3. Configuration Options

The `config` parameter allows you to customize the environment's behavior. Here are the standard configuration options:

### Standard Configuration Options

| Option | Default | Description |
|--------|---------|-------------|
| `seed` | `None` | Random seed for reproducibility |
| `allow_step_back` | `False` | Allow traversing backwards in the game tree |

### Game-Specific Configuration Options

Game-specific options are prefixed with `game_`. Currently supported options include:

| Option | Games | Description |
|--------|-------|-------------|
| `game_num_players` | Blackjack | Number of players in the game |

### Configuration Examples

Basic configuration with seed:
```python
env = rlcard.make('blackjack', config={'seed': 42})
```

Configuration for CFR algorithm (which requires step_back capability):
```python
env = rlcard.make('leduc-holdem', config={'allow_step_back': True, 'seed': 0})
```

Sources: [README.md:243-249](), [docs/toy-examples.md:322-336]()

## 4. Environment Creation Process

When you call `rlcard.make`, the following process occurs:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Make as "rlcard.make()"
    participant Registry as "Environment Registry"
    participant EnvClass as "Environment Class"
    participant GameClass as "Game Class"
    
    User->>Make: make(env_id, config)
    Make->>Registry: Look up environment
    Registry-->>Make: Return environment class
    Make->>EnvClass: Instantiate environment
    EnvClass->>GameClass: Create game instance
    GameClass-->>EnvClass: Return game instance
    EnvClass-->>Make: Return environment instance
    Make-->>User: Return ready-to-use environment
```

The environment registry maintains a mapping between environment IDs and their implementing classes, allowing the system to dynamically create the appropriate environment when requested.

Sources: [rlcard/envs/__init__.py:6-49]()

## 5. Environment Properties

After creating an environment, you can access the following properties:

| Property | Description |
|----------|-------------|
| `env.num_actions` | Number of possible actions in the environment |
| `env.num_players` | Number of players in the game |
| `env.state_shape` | Shape of the state observation space |
| `env.action_shape` | Shape of the action features (if applicable) |

Example:
```python
env = rlcard.make('blackjack')
print(env.num_actions)  # 2
print(env.num_players)  # 1
print(env.state_shape)  # [[2]]
print(env.action_shape)  # [None]
```

Sources: [README.md:146-149](), [README.md:251-255]()

## 6. Understanding State Representation

In RLCard, a state is represented as a Python dictionary with the following components:

| State Component | Description |
|-----------------|-------------|
| `state['obs']` | Observation vector for the current player |
| `state['legal_actions']` | Dictionary of legal actions for the current player |
| `state['raw_obs']` | Raw game state information (game-specific) |
| `state['raw_legal_actions']` | Raw legal actions (game-specific) |

The state representation varies across different games. For instance, in Leduc Hold'em, the observation is a 36-dimensional vector, while in Blackjack, it's a 2-dimensional vector representing player and dealer scores.

Sources: [README.md:256-258](), [docs/games.md:15-16](), [docs/games.md:33-41]()

## 7. Example Usage Flow

The typical workflow for using an environment created with `rlcard.make` is:

```mermaid
flowchart TD
    make["env = rlcard.make('game_id')"] --> agents["env.set_agents([agents])"]
    agents --> run["trajectories, payoffs = env.run()"]
    
    subgraph "Alternative Advanced Flow"
        advMake["env = rlcard.make('game_id')"] --> reset["state, player_id = env.reset()"]
        reset --> step["next_state, next_player_id = env.step(action)"]
        step --> isOver{"env.is_over()?"}
        isOver -->|No| step
        isOver -->|Yes| payoffs["payoffs = env.get_payoffs()"]
    end
```

### Basic Flow Example

```python
import rlcard
from rlcard.agents import RandomAgent

# Create environment
env = rlcard.make('blackjack')

# Create agents
agent = RandomAgent(num_actions=env.num_actions)
env.set_agents([agent])

# Run a complete game
trajectories, payoffs = env.run()
```

### Advanced Flow Example

```python
import rlcard

# Create environment
env = rlcard.make('leduc-holdem', config={'allow_step_back': True})

# Initialize a game
state, player_id = env.reset()

# Game loop
while not env.is_over():
    # Agent decides action based on state
    action = my_agent.step(state)
    
    # Environment step
    next_state, next_player_id = env.step(action)
    state = next_state
    player_id = next_player_id

# Get final payoffs
payoffs = env.get_payoffs()
```

Sources: [README.md:137-152](), [README.md:259-274]()

## 8. Environment-Specific Configurations

Some environments offer additional configuration options. For example, Gin Rummy has several game-specific settings:

| Setting | Description | Default Value |
|---------|-------------|---------------|
| `dealer_for_round` | Determines who deals first | `Random` |
| `stockpile_dead_card_count` | Dead cards in stockpile | `2` |
| `going_out_deadwood_count` | Deadwood count to go out | `10` |
| `max_drawn_card_count` | Maximum drawn cards | `52` |
| `max_move_count` | Prevents infinite games | `200` |
| `is_allowed_knock` | Allow knock action | `True` |
| `is_allowed_gin` | Allow gin action | `True` |

These can be configured through game-specific parameters when creating the environment, though the exact mechanism varies by game.

Sources: [rlcard/games/gin_rummy/utils/settings.py:31-44](), [rlcard/games/gin_rummy/utils/settings.py:82-94]()

## 9. Integration with Training Pipeline

The following diagram illustrates how `rlcard.make` fits into a typical reinforcement learning training pipeline:

```mermaid
flowchart TD
    subgraph "Training Pipeline"
        make["rlcard.make()"] --> env["Environment"]
        env --> setAgents["Set Agents"]
        setAgents --> trainingLoop["Training Loop"]
        trainingLoop --> generateData["Generate Data"]
        generateData --> feedAgent["Feed to Agent"]
        feedAgent --> updateModel["Update Model"]
        updateModel --> trainingLoop
    end
    
    subgraph "Agent Components"
        model["RL Model (e.g., DQN)"]
        memory["Replay Memory"]
        policy["Policy (e.g., ε-greedy)"]
    end
    
    feedAgent --> model
    model --> memory
    memory --> updateModel
    model --> policy
    policy --> generateData
```

Sources: [docs/toy-examples.md:99-195]()

## 10. Common Examples and Use Cases

### Training a DQN Agent on Blackjack

```python
import rlcard
from rlcard.agents import DQNAgent

# Create Blackjack environment
env = rlcard.make('blackjack', config={'seed': 42})

# Initialize DQN agent
agent = DQNAgent(
    num_actions=env.num_actions,
    state_shape=env.state_shape[0],
    mlp_layers=[64, 64]
)

# Set the agent for the environment
env.set_agents([agent])

# Training loop (simplified)
for episode in range(1000):
    # Generate data from the environment
    trajectories, _ = env.run(is_training=True)
    
    # Feed transitions to agent memory
    for ts in trajectories[0]:
        agent.feed(ts)
```

### Evaluating a Pretrained Model

```python
import rlcard
from rlcard import models

# Create Leduc Hold'em environment
env = rlcard.make('leduc-holdem')

# Load pretrained model
model = models.load('leduc-holdem-cfr').agents[0]
random_agent = RandomAgent(num_actions=env.num_actions)

# Set the agents
env.set_agents([model, random_agent])

# Evaluate
num_games = 1000
total_wins = 0
for _ in range(num_games):
    _, payoffs = env.run(is_training=False)
    if payoffs[0] > 0:
        total_wins += 1

print(f'Win rate: {total_wins/num_games}')
```

Sources: [docs/toy-examples.md:98-258](), [docs/toy-examples.md:439-486]()

## Summary

The `rlcard.make` function is the primary entry point for creating card game environments in RLCard. It provides a standardized interface for various card games, allowing you to easily switch between different games while maintaining the same reinforcement learning code. By configuring the environment with different parameters, you can customize the behavior to suit your needs, whether for training, evaluation, or experimentation.

---

# Page: Game Implementations

# Game Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlcard/envs/nolimitholdem.py](rlcard/envs/nolimitholdem.py)
- [rlcard/games/doudizhu/dealer.py](rlcard/games/doudizhu/dealer.py)
- [rlcard/games/doudizhu/game.py](rlcard/games/doudizhu/game.py)
- [rlcard/games/doudizhu/judger.py](rlcard/games/doudizhu/judger.py)
- [rlcard/games/doudizhu/player.py](rlcard/games/doudizhu/player.py)
- [rlcard/games/doudizhu/round.py](rlcard/games/doudizhu/round.py)
- [rlcard/games/gin_rummy/dealer.py](rlcard/games/gin_rummy/dealer.py)
- [rlcard/games/gin_rummy/game.py](rlcard/games/gin_rummy/game.py)
- [rlcard/games/gin_rummy/judge.py](rlcard/games/gin_rummy/judge.py)
- [rlcard/games/gin_rummy/player.py](rlcard/games/gin_rummy/player.py)
- [rlcard/games/gin_rummy/round.py](rlcard/games/gin_rummy/round.py)
- [rlcard/games/gin_rummy/utils/action_event.py](rlcard/games/gin_rummy/utils/action_event.py)
- [rlcard/games/gin_rummy/utils/melding.py](rlcard/games/gin_rummy/utils/melding.py)
- [rlcard/games/gin_rummy/utils/move.py](rlcard/games/gin_rummy/utils/move.py)
- [rlcard/games/gin_rummy/utils/scorers.py](rlcard/games/gin_rummy/utils/scorers.py)
- [rlcard/games/gin_rummy/utils/utils.py](rlcard/games/gin_rummy/utils/utils.py)
- [rlcard/games/limitholdem/game.py](rlcard/games/limitholdem/game.py)
- [rlcard/games/limitholdem/round.py](rlcard/games/limitholdem/round.py)
- [rlcard/games/nolimitholdem/game.py](rlcard/games/nolimitholdem/game.py)
- [rlcard/games/nolimitholdem/round.py](rlcard/games/nolimitholdem/round.py)
- [rlcard/models/gin_rummy_rule_models.py](rlcard/models/gin_rummy_rule_models.py)
- [rlcard/utils/utils.py](rlcard/utils/utils.py)
- [tests/games/test_doudizhu_judger.py](tests/games/test_doudizhu_judger.py)
- [tests/games/test_gin_rummy_game.py](tests/games/test_gin_rummy_game.py)
- [tests/games/test_nolimitholdem_game.py](tests/games/test_nolimitholdem_game.py)

</details>



This page documents the various card game implementations in the RLCard framework and their common architecture. It covers how games are structured internally, their core components, and how specific card games are implemented. For information on how environments wrap games and provide interfaces for agents, see [Environment System](#2).

## Game Architecture Overview

In RLCard, each game implementation follows a common architecture that includes several key components:

```mermaid
classDiagram
    class Game {
        +dealer
        +players
        +judger
        +round
        +init_game()
        +step(action)
        +step_back()
        +get_state(player_id)
        +get_legal_actions()
        +is_over()
        +get_payoffs()
        +get_num_players()
        +get_num_actions()
    }
    
    class Dealer {
        +deck
        +shuffle()
        +deal_card()
    }
    
    class Player {
        +player_id
        +hand
        +status
    }
    
    class Judger {
        +judge_game()
        +get_payoffs()
    }
    
    class Round {
        +current_player
        +start_new_round()
        +proceed_round(players, action)
        +get_legal_actions()
        +is_over()
    }
    
    Game --> Dealer : contains
    Game --> "1..*" Player : contains
    Game --> Judger : contains
    Game --> Round : contains
```

**Game Class Diagram**

Sources: [rlcard/games/nolimitholdem/game.py:23-252]()), [rlcard/games/limitholdem/game.py:10-252]()), [rlcard/games/doudizhu/game.py:14-169]()), [rlcard/games/gin_rummy/game.py:17-143]())

### Core Components

1. **Game**: The main class that manages the game logic and integrates all other components.
2. **Dealer**: Responsible for shuffling and dealing cards.
3. **Player**: Represents a player in the game, storing their hand and status.
4. **Judger**: Determines game outcomes and calculates rewards.
5. **Round**: Manages a round of the game, including turn taking and action validation.

### Game Flow

```mermaid
sequenceDiagram
    participant Env as Environment
    participant Game as Game
    participant Dealer as Dealer
    participant Round as Round
    participant Player as Player
    participant Judger as Judger
    
    Env->>Game: init_game()
    Game->>Dealer: shuffle()
    Game->>Dealer: deal_cards()
    Game->>Round: start_new_round()
    Game-->>Env: initial_state, first_player_id
    
    loop Until game is over
        Env->>Game: step(action)
        Game->>Round: proceed_round(players, action)
        Round->>Player: update player state
        
        alt If round is over
            Round-->>Game: round is over
            Game->>Dealer: deal more cards
            Game->>Round: start_new_round()
        end
        
        Game-->>Env: next_state, next_player_id
    end
    
    Env->>Game: is_over()
    Game-->>Env: True/False
    
    alt If game is over
        Env->>Game: get_payoffs()
        Game->>Judger: judge_game()
        Judger-->>Game: payoffs
        Game-->>Env: payoffs
    end
```

**Game Flow Sequence Diagram**

Sources: [rlcard/games/nolimitholdem/game.py:50-105]()), [rlcard/games/nolimitholdem/game.py:116-188]()), [rlcard/games/limitholdem/game.py:46-156]()), [rlcard/games/doudizhu/game.py:23-81]())

## Common Game Interface

All game implementations must provide the following methods:

| Method | Description |
|--------|-------------|
| `init_game()` | Initialize the game state and return the initial state and first player ID |
| `step(action)` | Apply an action and return the next state and player ID |
| `step_back()` | Revert to the previous game state (if supported) |
| `get_state(player_id)` | Get the game state from a specific player's perspective |
| `get_legal_actions()` | Return the list of legal actions for the current player |
| `is_over()` | Check if the game is over |
| `get_payoffs()` | Return the payoffs/rewards for all players |
| `get_num_players()` | Return the number of players in the game |
| `get_num_actions()` | Return the size of the action space |

Sources: [rlcard/games/nolimitholdem/game.py:50-252]()), [rlcard/games/limitholdem/game.py:46-188]()), [rlcard/games/doudizhu/game.py:23-169]()), [rlcard/games/gin_rummy/game.py:32-143]())

## State Representation

Game states are dictionaries that contain all information a player needs for decision making. The exact content varies by game, but typically includes:

```mermaid
flowchart TD
    subgraph "Game State"
        hand["Player's Hand"]
        public["Public Information"]
        legal["Legal Actions"]
        history["Game History"]
        other["Game-Specific Information"]
    end
    
    state["get_state(player_id)"] --> Game State
```

**State Structure Diagram**

Sources: [rlcard/games/nolimitholdem/game.py:190-209]()), [rlcard/games/limitholdem/game.py:199-214]()), [rlcard/games/doudizhu/game.py:110-128]()), [rlcard/games/gin_rummy/game.py:107-131]())

## Specific Game Implementations

### Poker Variants (Texas Hold'em)

RLCard implements both limit and no-limit variants of Texas Hold'em. They share similar structures but differ in betting rules.

#### No-limit Texas Hold'em

```mermaid
classDiagram
    class NolimitholdemGame {
        +small_blind
        +big_blind
        +init_chips
        +dealer_id
        +public_cards
        +stage
        +init_game()
        +step(action)
        +get_legal_actions()
    }
    
    class Stage {
        <<enumeration>>
        PREFLOP
        FLOP
        TURN
        RIVER
        END_HIDDEN
        SHOWDOWN
    }
    
    class Action {
        <<enumeration>>
        FOLD
        CHECK_CALL
        RAISE_HALF_POT
        RAISE_POT
        ALL_IN
    }
    
    NolimitholdemGame --> Stage : uses
    NolimitholdemGame --> Action : uses
```

**No-limit Texas Hold'em Class Diagram**

Sources: [rlcard/games/nolimitholdem/game.py:14-252]()), [rlcard/games/nolimitholdem/round.py:8-16]())

In No-limit Hold'em, players can bet any amount up to their current chips. The game progresses through stages (PREFLOP, FLOP, TURN, RIVER), with community cards being dealt at each stage.

```mermaid
flowchart TD
    Start["Start Game"] --> Blinds["Set Small/Big Blinds"]
    Blinds --> DealHands["Deal 2 Cards to Each Player"]
    DealHands --> PREFLOP["PREFLOP Betting Round"]
    PREFLOP --> FLOP["Deal 3 Community Cards (FLOP)"]
    FLOP --> FLOPBetting["FLOP Betting Round"]
    FLOPBetting --> TURN["Deal 1 Community Card (TURN)"]
    TURN --> TURNBetting["TURN Betting Round"]
    TURNBetting --> RIVER["Deal 1 Community Card (RIVER)"]
    RIVER --> RIVERBetting["RIVER Betting Round"]
    RIVERBetting --> Showdown["Showdown - Determine Winner"]
```

**No-limit Texas Hold'em Game Flow**

Sources: [rlcard/games/nolimitholdem/game.py:50-209]()), [rlcard/tests/games/test_nolimitholdem_game.py:53-70]())

Key actions in No-limit Hold'em:
- FOLD: Give up the hand
- CHECK_CALL: Match current bet or check
- RAISE_HALF_POT: Raise by half the pot amount
- RAISE_POT: Raise by the full pot amount
- ALL_IN: Bet all remaining chips

Sources: [rlcard/games/nolimitholdem/round.py:8-16]()), [rlcard/games/nolimitholdem/round.py:126-162]())

### Doudizhu (Fighting the Landlord)

Doudizhu is a popular Chinese card game for three players. One player becomes the "landlord" and plays against the other two.

```mermaid
classDiagram
    class DoudizhuGame {
        +winner_id
        +played_cards
        +init_game()
        +step(action)
        +get_legal_actions()
    }
    
    class DoudizhuJudger {
        +playable_cards_from_hand()
        +calc_playable_cards()
        +judge_game()
        +judge_payoffs()
    }
    
    class DoudizhuPlayer {
        +player_id
        +role
        +current_hand
        +played_cards
        +available_actions()
        +play(action)
    }
    
    DoudizhuGame --> DoudizhuJudger : uses
    DoudizhuGame --> DoudizhuPlayer : contains
```

**Doudizhu Class Diagram**

Sources: [rlcard/games/doudizhu/game.py:14-169]()), [rlcard/games/doudizhu/judger.py:14-360]()), [rlcard/games/doudizhu/player.py:10-116]())

Doudizhu has a complex action space (27,472 possible actions) due to the variety of card combinations that can be played, including singles, pairs, trios, chains, and more.

Sources: [rlcard/games/doudizhu/game.py:131-137]()), [rlcard/games/doudizhu/judger.py:124-258]())

### Gin Rummy

Gin Rummy is a two-player card game where players form melds (sets or runs) and aim to minimize the deadwood count of unmatched cards.

```mermaid
classDiagram
    class GinRummyGame {
        +judge
        +settings
        +round
        +actions
        +init_game()
        +step(action)
        +is_over()
    }
    
    class GinRummyJudge {
        +scorer
        +get_legal_actions()
    }
    
    class GinRummyRound {
        +dealer
        +players
        +current_player_id
        +move_sheet
        +draw_card()
        +discard()
        +knock()
        +gin()
    }
    
    class ActionEvent {
        <<abstract>>
        +action_id
        +decode_action()
    }
    
    GinRummyGame --> GinRummyJudge : contains
    GinRummyGame --> GinRummyRound : contains
    GinRummyGame --> ActionEvent : uses
```

**Gin Rummy Class Diagram**

Sources: [rlcard/games/gin_rummy/game.py:17-143]()), [rlcard/games/gin_rummy/judge.py:21-155]()), [rlcard/games/gin_rummy/round.py:32-182]()), [rlcard/games/gin_rummy/utils/action_event.py:33-158]())

Gin Rummy involves complex melding logic to identify sets (cards of the same rank) and runs (sequences of cards in the same suit).

```mermaid
flowchart TD
    Start["Start Game"] --> Deal["Deal Cards (11 to North, 10 to South)"]
    Deal --> FirstTurn["First Player's Turn"]
    
    subgraph "Player Turn"
        GetCard["Get Card (Draw or Pick Up Discard)"]
        GetCard --> FormMelds["Form Melds (Sets and Runs)"]
        FormMelds --> DiscardOrKnock["Discard or Knock or Gin"]
    end
    
    FirstTurn --> PlayerTurn["Player Turn"]
    PlayerTurn --> NextTurn["Next Player's Turn"]
    NextTurn --> GameOver{"Game Over?"}
    GameOver -- "No" --> PlayerTurn
    GameOver -- "Yes" --> Score["Score Hands"]
```

**Gin Rummy Game Flow**

Sources: [rlcard/games/gin_rummy/game.py:32-75]()), [rlcard/games/gin_rummy/round.py:72-152]()), [rlcard/games/gin_rummy/utils/melding.py:25-152]())

## Other Game Implementations

In addition to the games detailed above, RLCard includes implementations for:

- UNO: A card shedding game where players match colors or numbers
- Mahjong: A tile-based game common in East Asia
- Blackjack: A comparing card game between dealer and players
- Leduc Hold'em: A simplified poker variant for research
- Bridge: A trick-taking card game played by four players

These games follow the same architectural principles but have game-specific rules and logic.

## Game Utilities

RLCard provides several utilities to support game implementations:

```mermaid
flowchart TD
    subgraph "Game Utilities"
        CardDeck["Card Deck Management"]
        ActionEncoding["Action Encoding/Decoding"]
        StateProcessing["State Processing"]
        RewardCalculation["Reward Calculation"]
    end
    
    CardDeck --> init_standard_deck["init_standard_deck()"]
    CardDeck --> init_54_deck["init_54_deck()"]
    ActionEncoding --> remove_illegal["remove_illegal()"]
    StateProcessing --> card_encoding["card encoding utilities"]
    RewardCalculation --> tournament["tournament()"]
```

**Game Utilities Diagram**

Sources: [rlcard/utils/utils.py:34-57]()), [rlcard/utils/utils.py:181-198]()), [rlcard/utils/utils.py:200-225]())

## Game State Example

Here's an example of a game state from No-limit Texas Hold'em:

```
{
    'hand': [Card of Hearts-A, Card of Spades-K],
    'public_cards': [Card of Diamonds-J, Card of Clubs-5, Card of Spades-2],
    'legal_actions': [CHECK_CALL, RAISE_HALF_POT, RAISE_POT, ALL_IN, FOLD],
    'stakes': [95, 90],
    'current_player': 0,
    'pot': 15,
    'stage': FLOP
}
```

This representation provides all the information a player needs to make a decision, including their cards, the community cards, available actions, and game state.

Sources: [rlcard/games/nolimitholdem/game.py:190-209]())

## Summary

Game implementations in RLCard follow a consistent architecture while accommodating the specific rules and mechanics of each card game. All games provide a standard interface that allows them to be wrapped by environments and used with various reinforcement learning agents.

---

# Page: Blackjack

# Blackjack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlcard/envs/blackjack.py](rlcard/envs/blackjack.py)
- [rlcard/envs/env.py](rlcard/envs/env.py)
- [rlcard/games/blackjack/dealer.py](rlcard/games/blackjack/dealer.py)
- [rlcard/games/blackjack/game.py](rlcard/games/blackjack/game.py)
- [rlcard/games/blackjack/judger.py](rlcard/games/blackjack/judger.py)
- [rlcard/games/blackjack/player.py](rlcard/games/blackjack/player.py)

</details>



## Purpose and Scope

This document provides detailed technical documentation for the Blackjack implementation in the RLCard framework. It covers the environment structure, game rules, state representation, and key components that make up the Blackjack game environment. This implementation serves as an example of a simple single-player game against a dealer where the player must make sequential decisions (hit or stand) based on partial information.

For information about the overall Environment System that this implementation is built upon, see [Environment System](#2).

Sources: [rlcard/envs/blackjack.py:12-25](), [rlcard/games/blackjack/game.py:8-15]()

## Architecture Overview

The Blackjack implementation follows the standard RLCard architecture with separate components for the environment, game logic, dealer, players, and judging rules.

### Component Structure

```mermaid
classDiagram
    class BlackjackEnv {
        +game: BlackjackGame
        +actions: list
        +state_shape: list
        +action_shape: list
        +_get_legal_actions()
        +_extract_state(state)
        +get_payoffs()
        +_decode_action(action_id)
    }
    
    class BlackjackGame {
        +dealer: BlackjackDealer
        +players: list[BlackjackPlayer]
        +judger: BlackjackJudger
        +winner: dict
        +init_game()
        +step(action)
        +step_back()
        +get_state(player_id)
        +is_over()
    }
    
    class BlackjackDealer {
        +deck: list
        +hand: list
        +status: str
        +score: int
        +shuffle()
        +deal_card(player)
    }
    
    class BlackjackPlayer {
        +player_id: int
        +hand: list
        +status: str
        +score: int
        +get_player_id()
    }
    
    class BlackjackJudger {
        +rank2score: dict
        +judge_round(player)
        +judge_game(game, game_pointer)
        +judge_score(cards)
    }
    
    BlackjackEnv --> BlackjackGame : "contains"
    BlackjackGame --> BlackjackDealer : "contains"
    BlackjackGame --> BlackjackPlayer : "contains multiple"
    BlackjackGame --> BlackjackJudger : "contains"
```

Sources: [rlcard/envs/blackjack.py:12-25](), [rlcard/games/blackjack/game.py:8-15](), [rlcard/games/blackjack/dealer.py:4-16](), [rlcard/games/blackjack/player.py:2-14](), [rlcard/games/blackjack/judger.py:2-7]()

### Game Flow

```mermaid
sequenceDiagram
    participant Client as Training Code
    participant Env as BlackjackEnv
    participant Game as BlackjackGame
    participant Dealer as BlackjackDealer
    participant Player as BlackjackPlayer
    participant Judger as BlackjackJudger
    
    Client->>Env: rlcard.make('blackjack')
    Client->>Env: reset()
    Env->>Game: init_game()
    Game->>Dealer: new BlackjackDealer()
    Game->>Player: new BlackjackPlayer()
    Game->>Judger: new BlackjackJudger()
    
    Note over Game,Dealer: Deal initial cards
    Game->>Dealer: deal_card(player)
    Game->>Dealer: deal_card(dealer)
    Game->>Dealer: deal_card(player)
    Game->>Dealer: deal_card(dealer)
    
    Game->>Judger: judge_round(player)
    Game->>Judger: judge_round(dealer)
    Game-->>Env: state, game_pointer
    Env-->>Client: observation, player_id
    
    loop Until game is over
        Client->>Env: step(action)
        Env->>Env: _decode_action(action)
        Env->>Game: step(decoded_action)
        
        alt action is hit
            Game->>Dealer: deal_card(player)
            Game->>Judger: judge_round(player)
            
            alt player busts
                Game->>Judger: judge_game(game, player_id)
                Note over Game: Game ends
            end
        else action is stand
            Game->>Dealer: deal cards until dealer score ≥ 17
            Game->>Judger: judge_round(dealer)
            Game->>Judger: judge_game(game, player_id)
            Note over Game: Game ends
        end
        
        Game-->>Env: next_state, next_player_id
        Env->>Env: _extract_state(next_state)
        Env-->>Client: observation, next_player_id
    end
    
    Client->>Env: get_payoffs()
    Env-->>Client: payoffs
```

Sources: [rlcard/envs/blackjack.py:61-78](), [rlcard/games/blackjack/game.py:56-123]()

## State Representation

In the Blackjack environment, the game state is transformed into a simplified representation suitable for reinforcement learning agents.

### Raw State

The raw state in `BlackjackGame` includes:
- Player's hand: A list of card objects for each player
- Dealer's hand: A list of card objects (only the second card is visible during play)
- Available actions: "hit" and "stand"

### Extracted State for RL

The `_extract_state` method in `BlackjackEnv` transforms this into:
- A 2-element numpy array containing:
  - Player's current score (integer)
  - Dealer's visible card score (integer)
- A dictionary of legal actions (always both "hit" and "stand" until the game ends)

```mermaid
flowchart LR
    subgraph "Raw Game State"
        RawHand["Player's Hand\nList of Card objects"]
        RawDealer["Dealer's Hand\nList of Card objects"]
    end
    
    subgraph "BlackjackEnv._extract_state"
        GetScore["get_score()\nCalculates total for each hand"]
    end
    
    subgraph "RL Observation"
        PlayerScore["Player's Score\nInteger value"]
        DealerScore["Dealer's Visible Score\nInteger value"]
        LegalActions["Legal Actions\n{0: None, 1: None}"]
    end
    
    RawHand --> GetScore
    RawDealer --> GetScore
    GetScore --> PlayerScore
    GetScore --> DealerScore
    PlayerScore --> Observation["Observation Vector\n[player_score, dealer_score]"]
    DealerScore --> Observation
    Observation --> Agent["RL Agent"]
    LegalActions --> Agent
```

Sources: [rlcard/envs/blackjack.py:38-60](), [rlcard/games/blackjack/game.py:162-190]()

## Action Space

The Blackjack environment has a simple action space with only two possible actions:

| Action ID | Action | Description |
|-----------|--------|-------------|
| 0 | hit | Take another card from the dealer |
| 1 | stand | End the player's turn, dealer plays |

The `_decode_action` method in `BlackjackEnv` maps these action IDs back to the string representations used by the underlying game logic.

Sources: [rlcard/envs/blackjack.py:81-90](), [rlcard/envs/blackjack.py:23]()

## Game Rules Implementation

The Blackjack implementation follows standard casino rules:

1. Player and dealer are each dealt two cards initially
2. One of the dealer's cards is hidden during gameplay
3. Player can choose to "hit" (take another card) or "stand" (end turn)
4. Player busts if their hand exceeds 21 points
5. Dealer must hit until their hand value is at least 17
6. Aces are worth 11 points but revert to 1 point if the hand would otherwise bust

The card scoring logic is implemented in `get_score` function and `BlackjackJudger.judge_score`:

```
A: 11 points (or 1 point if it would cause a bust)
2-10: Face value
J, Q, K: 10 points
```

Sources: [rlcard/envs/blackjack.py:92-103](), [rlcard/games/blackjack/judger.py:54-73]()

## Winning and Payoffs

The outcome of a Blackjack game is determined by the `judge_game` method in `BlackjackJudger`. The possible outcomes are:

| Outcome | Winner Code | Payoff |
|---------|-------------|--------|
| Player busts | -1 | -1 |
| Player and dealer tie | 1 | 0 |
| Dealer busts (player alive) | 2 | 1 |
| Player score > Dealer score | 2 | 1 |
| Dealer score > Player score | -1 | -1 |

Note that this implementation doesn't include some standard Blackjack rules like blackjack bonus payouts (3:2 for a natural blackjack), splits, double downs, or insurance.

Sources: [rlcard/envs/blackjack.py:62-78](), [rlcard/games/blackjack/judger.py:25-52]()

## Key Components

### BlackjackEnv

The `BlackjackEnv` class extends the base `Env` class and provides the RL-friendly interface to the Blackjack game. It:
- Translates game states into observations for RL agents
- Maps action IDs to game actions
- Calculates rewards based on game outcomes

### BlackjackGame

The `BlackjackGame` class implements the core game logic including:
- Game initialization and card dealing
- Processing player actions
- Tracking game state and determining when the game is over

### BlackjackJudger

The `BlackjackJudger` class enforces the rules of Blackjack by:
- Calculating hand scores
- Determining if a player is bust
- Deciding the winner of a round

### BlackjackDealer

The `BlackjackDealer` class manages:
- The deck of cards (shuffling and dealing)
- The dealer's hand and actions

### BlackjackPlayer

The `BlackjackPlayer` class represents:
- A player with a hand of cards
- Status (alive or bust) and current score

Sources: [rlcard/envs/blackjack.py:12-90](), [rlcard/games/blackjack/game.py:8-205](), [rlcard/games/blackjack/judger.py:2-73](), [rlcard/games/blackjack/dealer.py:4-38](), [rlcard/games/blackjack/player.py:2-19]()

## Usage Example

To create and use the Blackjack environment:

```python
# Create the environment
env = rlcard.make('blackjack')

# Set up agents
agent = RandomAgent(env.num_actions)
env.set_agents([agent])

# Start a new game
state, player_id = env.reset()

# Play until game ends
while not env.is_over():
    action = agent.step(state)
    state, player_id = env.step(action)

# Get final payoffs
payoffs = env.get_payoffs()
```

Sources: [rlcard/envs/blackjack.py:16-22](), [rlcard/envs/env.py:52-64](), [rlcard/envs/env.py:65-86]()

## Configuration Options

The Blackjack environment supports the following configuration options:

| Option | Default | Description |
|--------|---------|-------------|
| game_num_players | 1 | Number of players (currently only single-player supported) |
| game_num_decks | 1 | Number of decks used in the game |
| allow_step_back | False | Whether to allow stepping back to previous states |

Example configuration:
```python
env = rlcard.make(
    'blackjack',
    config={
        'game_num_decks': 2,
        'allow_step_back': True
    }
)
```

Sources: [rlcard/envs/blackjack.py:7-10](), [rlcard/games/blackjack/game.py:16-20]()

---

# Page: Texas Hold'em

# Texas Hold'em

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlcard/envs/limitholdem.py](rlcard/envs/limitholdem.py)
- [rlcard/envs/nolimitholdem.py](rlcard/envs/nolimitholdem.py)
- [rlcard/envs/registration.py](rlcard/envs/registration.py)
- [rlcard/games/limitholdem/__init__.py](rlcard/games/limitholdem/__init__.py)
- [rlcard/games/limitholdem/dealer.py](rlcard/games/limitholdem/dealer.py)
- [rlcard/games/limitholdem/judger.py](rlcard/games/limitholdem/judger.py)
- [rlcard/games/limitholdem/player.py](rlcard/games/limitholdem/player.py)
- [rlcard/games/limitholdem/utils.py](rlcard/games/limitholdem/utils.py)
- [rlcard/games/nolimitholdem/game.py](rlcard/games/nolimitholdem/game.py)
- [rlcard/games/nolimitholdem/round.py](rlcard/games/nolimitholdem/round.py)
- [tests/envs/test_blackjack_env.py](tests/envs/test_blackjack_env.py)
- [tests/envs/test_doudizhu_env.py](tests/envs/test_doudizhu_env.py)
- [tests/envs/test_gin_rummy_env.py](tests/envs/test_gin_rummy_env.py)
- [tests/envs/test_leducholdem_env.py](tests/envs/test_leducholdem_env.py)
- [tests/envs/test_limitholdem_env.py](tests/envs/test_limitholdem_env.py)
- [tests/envs/test_mahjong.py](tests/envs/test_mahjong.py)
- [tests/envs/test_nolimitholdem_env.py](tests/envs/test_nolimitholdem_env.py)
- [tests/envs/test_registration.py](tests/envs/test_registration.py)
- [tests/envs/test_uno_env.py](tests/envs/test_uno_env.py)
- [tests/games/test_limitholdem_game.py](tests/games/test_limitholdem_game.py)
- [tests/games/test_nolimitholdem_game.py](tests/games/test_nolimitholdem_game.py)
- [tests/games/test_nolimitholdem_judger.py](tests/games/test_nolimitholdem_judger.py)
- [tests/games/test_uno_game.py](tests/games/test_uno_game.py)
- [tests/utils/test_holdem_utils.py](tests/utils/test_holdem_utils.py)

</details>



This page documents the Texas Hold'em implementations in RLCard. The framework provides both Limit and No-Limit versions of Texas Hold'em poker. For information about other poker variants like Leduc Hold'em, see [Leduc Hold'em](#3.3).

## Overview

Texas Hold'em is a popular poker variant where players are dealt two private cards and combine them with five community cards to make the best five-card hand. RLCard provides two implementations:

1. **Limit Texas Hold'em**: Fixed betting amounts
2. **No-Limit Texas Hold'em**: Players can bet any amount up to their total chips

Both implementations share core mechanics but differ in their betting structures and available actions.

Sources: [rlcard/games/nolimitholdem/game.py:14-252](), [rlcard/envs/nolimitholdem.py:1-120](), [rlcard/envs/limitholdem.py:1-111]()

## Game Structure

Texas Hold'em proceeds through several stages, each followed by a betting round:

```mermaid
flowchart TD
    Start[/"Start Game"/] --> DealHoleCards["Deal Hole Cards"]
    DealHoleCards --> Blinds["Collect Blinds"]
    Blinds --> Preflop["PREFLOP (Betting Round)"]
    Preflop --> DealFlop["Deal Flop (3 Community Cards)"]
    DealFlop --> Flop["FLOP (Betting Round)"]
    Flop --> DealTurn["Deal Turn (1 Community Card)"]
    DealTurn --> Turn["TURN (Betting Round)"]
    Turn --> DealRiver["Deal River (1 Community Card)"]
    DealRiver --> River["RIVER (Betting Round)"]
    River --> Showdown["Showdown"]
    Showdown --> Payoffs["Calculate Payoffs"]
    Payoffs --> End[/"End Game"/]
    
    Preflop -- "All but one fold" --> Payoffs
    Flop -- "All but one fold" --> Payoffs
    Turn -- "All but one fold" --> Payoffs
    River -- "All but one fold" --> Payoffs
```

The game stages are defined in the `Stage` enum in the `NolimitholdemGame` class:

```
PREFLOP = 0    # Initial betting round with only hole cards
FLOP = 1       # Betting after first 3 community cards
TURN = 2       # Betting after 4th community card
RIVER = 3      # Betting after 5th community card
END_HIDDEN = 4 # Game ended before showdown
SHOWDOWN = 5   # Final evaluation of hands
```

Sources: [rlcard/games/nolimitholdem/game.py:14-20](), [rlcard/games/nolimitholdem/game.py:50-105]()

## Core Components

### Class Structure

The Texas Hold'em implementation consists of several key classes:

```mermaid
classDiagram
    class Env {
        <<Abstract>>
        +game
        +extract_state()
        +decode_action()
        +step()
    }
    
    class NolimitholdemEnv {
        +game: NolimitholdemGame
        +actions: Action enum
        +_extract_state()
        +_decode_action()
        +get_payoffs()
    }
    
    class LimitholdemEnv {
        +game: LimitholdemGame
        +actions: string[]
        +_extract_state()
        +_decode_action()
        +get_payoffs()
    }
    
    class Game {
        <<Abstract>>
        +init_game()
        +step()
        +get_payoffs()
    }
    
    class NolimitholdemGame {
        +dealer: Dealer
        +players: Player[]
        +judger: Judger
        +public_cards: Card[]
        +stage: Stage
        +round: NolimitholdemRound
        +init_game()
        +step(action)
        +get_payoffs()
    }
    
    class NolimitholdemRound {
        +game_pointer: int
        +raised: int[]
        +not_raise_num: int
        +not_playing_num: int
        +start_new_round()
        +proceed_round()
        +get_nolimit_legal_actions()
        +is_over()
    }
    
    Env <|-- NolimitholdemEnv
    Env <|-- LimitholdemEnv
    NolimitholdemEnv o-- NolimitholdemGame
    LimitholdemEnv o-- "Game"
    NolimitholdemGame --|> "Game"
    NolimitholdemGame o-- NolimitholdemRound
    NolimitholdemGame o-- "Dealer"
    NolimitholdemGame o-- "Player"
    NolimitholdemGame o-- "Judger"
```

Sources: [rlcard/games/nolimitholdem/game.py:23-252](), [rlcard/envs/nolimitholdem.py:17-120](), [rlcard/envs/limitholdem.py:14-111]()

### Key Components and Their Roles

| Component | Role |
|-----------|------|
| `NolimitholdemGame` | Core game logic; manages game state, players, and progression through stages |
| `NolimitholdemRound` | Manages a single betting round; tracks turns, bets, and determines when a round ends |
| `NolimitholdemEnv` | RL environment wrapper; interfaces with agents, converts game states to observations |
| `Dealer` | Manages the card deck and deals cards |
| `Player` | Represents a player with hand, chips, and status |
| `Judger` | Evaluates hands and determines winners |
| `Hand` | Evaluates a poker hand and finds the best five-card combination |

Sources: [rlcard/games/nolimitholdem/game.py:23-252](), [rlcard/games/nolimitholdem/round.py:8-173](), [rlcard/games/limitholdem/utils.py:3-407]()

## Game Initialization and Flow

### Game Initialization

When a new game is created via `init_game()`:

1. A dealer is initialized with a shuffled deck
2. Players are created with initial chips
3. Each player is dealt two cards
4. Small and big blinds are collected
5. The first betting round begins

```python
# Initialize players with chips
self.players = [Player(i, self.init_chips[i], self.np_random) for i in range(self.num_players)]

# Deal two cards to each player
for i in range(2 * self.num_players):
    self.players[i % self.num_players].hand.append(self.dealer.deal_card())
    
# Big blind and small blind
s = (self.dealer_id + 1) % self.num_players
b = (self.dealer_id + 2) % self.num_players
self.players[b].bet(chips=self.big_blind)
self.players[s].bet(chips=self.small_blind)
```

Sources: [rlcard/games/nolimitholdem/game.py:50-105]()

### Game Flow

The game progresses through steps, with each step representing a player action:

```mermaid
flowchart TD
    Init["init_game()"] --> FirstState["Return Initial State"]
    FirstState --> Action["Player Takes Action"]
    Action --> Step["step(action)"]
    Step --> CheckLegal["Check Action Legality"]
    CheckLegal --> UpdateRound["Update Round State"]
    UpdateRound --> CheckRoundOver["Is Round Over?"]
    
    CheckRoundOver -- "No" --> NextPlayer["Move to Next Player"]
    NextPlayer --> ReturnState["Return Next State"]
    ReturnState --> Action
    
    CheckRoundOver -- "Yes" --> NextStage["Advance to Next Stage"]
    NextStage --> DealCards["Deal Community Cards"]
    DealCards --> StartNewRound["Start New Betting Round"]
    StartNewRound --> ReturnState
    
    CheckRoundOver -- "Game End" --> Payoffs["Calculate Payoffs"]
    Payoffs --> End["End Game"]
```

The main flow is handled by the `step()` method, which:

1. Processes the player's action through `round.proceed_round()`
2. Checks if the round is over with `round.is_over()`
3. If the round is over, advances to the next stage and deals community cards
4. Returns the new state and next player ID

Sources: [rlcard/games/nolimitholdem/game.py:116-188]()

## Player Actions

### Available Actions

In No-Limit Hold'em, players have the following actions (defined in the `Action` enum):

| Action | Description |
|--------|-------------|
| `FOLD` | Forfeit the hand |
| `CHECK_CALL` | Match the current bet (call) or make no bet if no one has bet (check) |
| `RAISE_HALF_POT` | Raise by half the amount in the pot |
| `RAISE_POT` | Raise by the full amount in the pot |
| `ALL_IN` | Bet all remaining chips |

In Limit Hold'em, the actions are simpler:

| Action | Description |
|--------|-------------|
| `call` | Match the current bet |
| `raise` | Raise by a fixed amount |
| `fold` | Forfeit the hand |
| `check` | Make no bet (only when no one has bet) |

Sources: [rlcard/games/nolimitholdem/round.py:8-18]()

### Action Processing

When a player takes an action, the `proceed_round()` method:

1. Updates the player's chips based on the action
2. Updates the game state (e.g., marking a player as folded)
3. Moves to the next player
4. Skips players who have folded or are all-in

For example, processing a `RAISE_POT` action:

```python
elif action == Action.RAISE_POT:
    self.raised[self.game_pointer] += self.dealer.pot
    player.bet(chips=self.dealer.pot)
    self.not_raise_num = 1
```

Sources: [rlcard/games/nolimitholdem/round.py:66-125]()

### Legal Actions

The `get_nolimit_legal_actions()` method determines which actions are legal for the current player, considering:

- The current betting situation
- The player's remaining chips
- The pot size (for raise actions)

For example, if a player doesn't have enough chips to raise the pot, `RAISE_POT` is removed from legal actions.

Sources: [rlcard/games/nolimitholdem/round.py:126-162]()

## Hand Evaluation

### Hand Ranking

Poker hands are ranked from highest to lowest:

1. Straight Flush
2. Four of a Kind
3. Full House
4. Flush
5. Straight
6. Three of a Kind
7. Two Pair
8. One Pair
9. High Card

### Evaluation Process

```mermaid
flowchart TD
    Start["Start Evaluation"] --> Combine["Combine Hole Cards and Community Cards"]
    Combine --> Sort["Sort Cards"]
    Sort --> FindBest["Find Best Five-Card Hand"]
    
    FindBest --> CheckStraightFlush["Check for Straight Flush"]
    CheckStraightFlush -- "Yes" --> Category9["Category 9"]
    CheckStraightFlush -- "No" --> CheckFour["Check for Four of a Kind"]
    
    CheckFour -- "Yes" --> Category8["Category 8"]
    CheckFour -- "No" --> CheckFullHouse["Check for Full House"]
    
    CheckFullHouse -- "Yes" --> Category7["Category 7"]
    CheckFullHouse -- "No" --> CheckFlush["Check for Flush"]
    
    CheckFlush -- "Yes" --> Category6["Category 6"]
    CheckFlush -- "No" --> CheckStraight["Check for Straight"]
    
    CheckStraight -- "Yes" --> Category5["Category 5"]
    CheckStraight -- "No" --> CheckThree["Check for Three of a Kind"]
    
    CheckThree -- "Yes" --> Category4["Category 4"]
    CheckThree -- "No" --> CheckTwoPair["Check for Two Pair"]
    
    CheckTwoPair -- "Yes" --> Category3["Category 3"]
    CheckTwoPair -- "No" --> CheckOnePair["Check for One Pair"]
    
    CheckOnePair -- "Yes" --> Category2["Category 2"]
    CheckOnePair -- "No" --> Category1["Category 1 (High Card)"]
```

The `Hand` class in `limitholdem/utils.py` handles this evaluation:

1. It processes all seven cards (2 hole + 5 community)
2. Determines the best five-card combination
3. Assigns a category (1-9) based on the hand type
4. Stores the best five cards for comparison

When comparing hands of the same category, additional tiebreakers are used (e.g., kicker cards).

Sources: [rlcard/games/limitholdem/utils.py:3-407]()

### Determining Winners

The `compare_hands()` function compares hands between players:

1. Finds the player(s) with the highest hand category
2. If multiple players have the same category, uses tiebreakers
3. Outputs an array indicating winners (1) and losers (0)

The `judge_game()` method then calculates payoffs based on these results and distributes the pot.

Sources: [rlcard/games/limitholdem/utils.py:409-615](), [rlcard/games/limitholdem/judger.py:11-108]()

## State Representation

### Game State

The internal game state includes:

- Each player's hole cards
- Community cards
- Current stage
- Pot size
- Each player's chips (in pot and remaining)
- Current player's turn
- Legal actions

### RL Observation

For reinforcement learning, the state is transformed into a numerical observation vector:

```python
# Extract state components
public_cards = state['public_cards']
hand = state['hand']
my_chips = state['my_chips']
all_chips = state['all_chips']

# Create observation vector
cards = public_cards + hand
idx = [self.card2index[card] for card in cards]
obs = np.zeros(54)
obs[idx] = 1
obs[52] = float(my_chips)
obs[53] = float(max(all_chips))
```

The observation vector has 54 elements:
- First 52 elements: one-hot encoding of cards (0-51)
- Element 52: player's chips
- Element 53: maximum chips among all players

Sources: [rlcard/envs/nolimitholdem.py:45-77]()

## Special Features

### Pot Distribution

The `split_pots_among_players()` method handles complex pot distribution scenarios:

- Split pots when multiple players have the same hand
- Side pots when players are all-in with different amounts
- Uneven splits when the pot isn't divisible by the number of winners

Sources: [rlcard/games/limitholdem/judger.py:87-108]()

### Bypassing Players

When a player folds or goes all-in, they are "bypassed" in the betting round:

```python
# Skip the folded players
while players[self.game_pointer].status == PlayerStatus.FOLDED:
    self.game_pointer = (self.game_pointer + 1) % self.num_players
```

Sources: [rlcard/games/nolimitholdem/round.py:121-122]()

### Step Back Functionality

For certain reinforcement learning algorithms, the game supports stepping back to previous states:

```python
def step_back(self):
    """
    Return to the previous state of the game
    """
    if len(self.history) > 0:
        self.round, self.game_pointer, self.round_counter, self.dealer, self.public_cards, self.players = self.history.pop()
        self.stage = Stage(self.round_counter)
        return True
    return False
```

Sources: [rlcard/games/nolimitholdem/game.py:211-222]()

## Usage Example

To create and use a Texas Hold'em environment:

```python
# Import the module
import rlcard

# Create a No-Limit Hold'em environment
env = rlcard.make('no-limit-holdem')

# Create a Limit Hold'em environment
# env = rlcard.make('limit-holdem')

# Reset the environment to get initial state
state, player_id = env.reset()

# Get legal actions
legal_actions = state['legal_actions']

# Take an action (e.g., CHECK_CALL which is encoded as 1)
next_state, next_player_id = env.step(1)

# Get payoffs when game is over
payoffs = env.get_payoffs()
```

Sources: [rlcard/envs/nolimitholdem.py:17-120](), [rlcard/envs/limitholdem.py:14-111](), [rlcard/envs/registration.py:77-89]()

---

# Page: Leduc Hold'em

# Leduc Hold'em

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlcard/envs/gin_rummy.py](rlcard/envs/gin_rummy.py)
- [rlcard/envs/leducholdem.py](rlcard/envs/leducholdem.py)
- [rlcard/envs/mahjong.py](rlcard/envs/mahjong.py)
- [rlcard/envs/uno.py](rlcard/envs/uno.py)

</details>



## Introduction

This document provides a detailed overview of the Leduc Hold'em implementation in RLCard. Leduc Hold'em is a simplified version of Texas Hold'em poker, commonly used in academic research for reinforcement learning and game theory because it maintains key strategic elements while being computationally tractable.

For information about the more complex Texas Hold'em implementations, see [Texas Hold'em](#3.2).

Sources: [rlcard/envs/leducholdem.py:15-28]()

## Game Rules

Leduc Hold'em is played with:
- A deck of 6 cards (2 suits × 3 ranks)
- 2 players
- 2 betting rounds
- 1 community card revealed after the first betting round

Each player:
1. Receives one private card
2. Places antes/blinds
3. Participates in first betting round
4. Observes one community card
5. Participates in second betting round
6. Showdown (if necessary)

The player with the best hand wins. Pairs beat high cards, with higher pairs beating lower pairs. If no pair, the high card wins.

Sources: [rlcard/envs/leducholdem.py:11-13](), [rlcard/envs/leducholdem.py:22-28]()

## Implementation Structure

### Environment Architecture

```mermaid
classDiagram
    class LeducholdemEnv {
        +name: "leduc-holdem"
        +game: Game
        +actions: ["call", "raise", "fold", "check"]
        +state_shape: [[36], [36]]
        +action_shape: [None, None]
        +_get_legal_actions()
        +_extract_state(state)
        +get_payoffs()
        +_decode_action(action_id)
        +get_perfect_information()
    }
    
    class Env {
        +set_agents()
        +reset()
        +step()
        +run()
    }
    
    class Game {
        +init_game()
        +step(action)
        +get_legal_actions()
        +get_payoffs()
    }
    
    Env <|-- LeducholdemEnv
    LeducholdemEnv --> Game
```

The `LeducholdemEnv` class inherits from the base `Env` class in RLCard and wraps the Leduc Hold'em game logic. It translates between the agent-friendly representation and the internal game representation.

Sources: [rlcard/envs/leducholdem.py:15-31]()

### Game Flow

```mermaid
sequenceDiagram
    participant Client as "Training Code"
    participant Env as "LeducholdemEnv"
    participant Game as "Game"
    participant Agent as "Agent"
    
    Client->>Env: create(config)
    Client->>Env: reset()
    Env->>Game: init_game()
    Game-->>Env: initial_state
    
    loop Until game is over
        Env->>Env: _extract_state(state)
        Env->>Agent: step(extracted_state)
        Agent-->>Env: action_id
        Env->>Env: _decode_action(action_id)
        Env->>Game: step(action)
        Game-->>Env: next_state
    end
    
    Client->>Env: get_payoffs()
    Env->>Game: get_payoffs()
    Game-->>Env: payoffs
    Env-->>Client: payoffs
```

This diagram shows how a client interacts with the Leduc Hold'em environment, including how actions are processed and states are extracted during the game.

Sources: [rlcard/envs/leducholdem.py:19-32](), [rlcard/envs/leducholdem.py:33-96]()

## State Representation

The state in Leduc Hold'em is represented as a 36-dimensional vector with the following structure:

```mermaid
graph TD
    subgraph "State Vector [36 dimensions]"
        Hand["Hand Cards [0-2]"]
        PublicCard["Public Card [3-5]"]
        MyChips["My Chips [6-20]"]
        OppChips["Opponent Chips [21-35]"]
    end
    
    StateVector["Observation Vector"] --> Hand
    StateVector --> PublicCard
    StateVector --> MyChips
    StateVector --> OppChips
```

The state extraction process converts the raw game state into this vector representation:

1. The player's hand card is one-hot encoded in positions [0-2]
2. The public card (if revealed) is one-hot encoded in positions [3-5]
3. The player's chips are represented in positions [6-20]
4. The opponent's chips are represented in positions [21-35]

This information is returned as part of the extracted state, along with:
- Legal actions
- Raw observations
- Raw legal actions
- Action record

Sources: [rlcard/envs/leducholdem.py:41-71]()

## Action Space

The Leduc Hold'em environment supports four actions:

| Action | Description |
|--------|-------------|
| call   | Match the current bet |
| raise  | Increase the current bet |
| fold   | Give up the hand |
| check  | Pass without betting |

When an agent selects an action ID, the environment decodes it to the corresponding action string. If the selected action is not legal, the environment defaults to 'check' if available or 'fold' otherwise.

Sources: [rlcard/envs/leducholdem.py:26](), [rlcard/envs/leducholdem.py:81-96]()

## Legal Actions and Action Decoding

The environment determines legal actions by querying the game object:

```mermaid
flowchart LR
    Agent["Agent"] -->|"action_id"| Env["LeducholdemEnv"]
    Env -->|"_decode_action(action_id)"| CheckLegal["Check if legal"]
    CheckLegal -->|"No"| Default["Default to check/fold"]
    CheckLegal -->|"Yes"| ReturnAction["Return action string"]
    ReturnAction --> Game["Game.step(action)"]
    Default --> Game
```

This process ensures that agents always take valid actions, even if they select invalid ones.

Sources: [rlcard/envs/leducholdem.py:33-39](), [rlcard/envs/leducholdem.py:81-96]()

## Perfect Information

The environment provides a method to access perfect information about the current game state, which can be useful for debugging or implementing informed agents:

```python
{
    'chips': [player_1_chips, player_2_chips],
    'public_card': public_card_index,
    'hand_cards': [player_1_card_index, player_2_card_index],
    'current_round': round_counter,
    'current_player': game_pointer,
    'legal_actions': ["call", "raise", "fold", "check"]
}
```

Sources: [rlcard/envs/leducholdem.py:98-111]()

## Card Encoding

The environment uses a card-to-index mapping loaded from a JSON file to convert between card representations and their indices:

```mermaid
graph TD
    Card["Card (e.g., 'S-A')"] -->|"card2index mapping"| Index["Index (e.g., 0)"]
    Index -->|"One-hot encoding"| Vector["State Vector Position"]
```

This mapping is used when extracting state information to create the observation vector.

Sources: [rlcard/envs/leducholdem.py:30-31](), [rlcard/envs/leducholdem.py:57-62]()

## Usage Example

To use the Leduc Hold'em environment:

1. Create the environment using `rlcard.make`:
   ```python
   import rlcard
   env = rlcard.make('leduc-holdem')
   ```

2. Set agents:
   ```python
   from rlcard.agents import RandomAgent
   agent = RandomAgent(num_actions=env.num_actions)
   env.set_agents([agent, agent])
   ```

3. Run episodes:
   ```python
   trajectories, payoffs = env.run(is_training=False)
   ```

The environment will handle the game logic, state extraction, and action processing, providing a standard interface for reinforcement learning algorithms.

Sources: [rlcard/envs/leducholdem.py:15-32]()

---

# Page: Doudizhu

# Doudizhu

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlcard/envs/doudizhu.py](rlcard/envs/doudizhu.py)
- [rlcard/games/doudizhu/dealer.py](rlcard/games/doudizhu/dealer.py)
- [rlcard/games/doudizhu/game.py](rlcard/games/doudizhu/game.py)
- [rlcard/games/doudizhu/judger.py](rlcard/games/doudizhu/judger.py)
- [rlcard/games/doudizhu/player.py](rlcard/games/doudizhu/player.py)
- [rlcard/games/doudizhu/round.py](rlcard/games/doudizhu/round.py)
- [rlcard/games/doudizhu/utils.py](rlcard/games/doudizhu/utils.py)
- [tests/games/test_doudizhu_judger.py](tests/games/test_doudizhu_judger.py)

</details>



This document provides technical documentation for the Doudizhu game implementation in the RLCard framework. Doudizhu ("Fighting the Landlord") is a popular Chinese card game for three players in which one player (the "landlord") plays against the other two (the "peasants").

## Game Overview

Doudizhu is implemented as an environment that follows the standard RLCard environment interface. It provides reinforcement learning agents with a standardized way to interact with the game and receive observations.

```mermaid
graph TD
    subgraph "Doudizhu Environment Components"
        DoudizhuEnv["DoudizhuEnv"]
        DoudizhuGame["DoudizhuGame"]
        DoudizhuPlayer["DoudizhuPlayer"]
        DoudizhuJudger["DoudizhuJudger"]
        DoudizhuRound["DoudizhuRound"]
        DoudizhuDealer["DoudizhuDealer"]
        Utilities["Utils (ACTION_2_ID, ID_2_ACTION, etc.)"]
    end
    
    DoudizhuEnv --> DoudizhuGame
    DoudizhuGame --> DoudizhuPlayer
    DoudizhuGame --> DoudizhuJudger
    DoudizhuGame --> DoudizhuRound
    DoudizhuRound --> DoudizhuDealer
    
    DoudizhuEnv --> Utilities
    DoudizhuJudger --> Utilities
    DoudizhuPlayer --> Utilities
    DoudizhuRound --> Utilities
    DoudizhuDealer --> Utilities
```

Sources: [rlcard/envs/doudizhu.py:7-28](), [rlcard/games/doudizhu/game.py:14-170](), [rlcard/games/doudizhu/judger.py:14-359](), [rlcard/games/doudizhu/player.py:10-115](), [rlcard/games/doudizhu/round.py:13-125](), [rlcard/games/doudizhu/dealer.py:9-76]()

## Rules of Doudizhu

Doudizhu is played with a standard deck of 54 cards (52 cards plus 2 jokers). The game flow is:

1. Cards are dealt to three players (17 cards each)
2. One player is designated as the "landlord" and receives 3 additional cards
3. Players take turns playing various card combinations
4. The goal is to be the first to play all cards in hand
5. The landlord wins against both peasants, or the peasants win collaboratively against the landlord

The implementation in RLCard follows this structure but simplifies the role determination (automatically assigns player 0 as landlord).

Sources: [rlcard/games/doudizhu/dealer.py:28-76](), [rlcard/games/doudizhu/game.py:23-51]()

## Game Components and Data Flow

```mermaid
sequenceDiagram
    participant Env as DoudizhuEnv
    participant Game as DoudizhuGame
    participant Round as DoudizhuRound
    participant Dealer as DoudizhuDealer
    participant Judger as DoudizhuJudger
    participant Player as DoudizhuPlayer
    
    Env->>Game: init_game()
    Game->>Round: initiate(players)
    Round->>Dealer: determine_role(players)
    Dealer->>Dealer: shuffle()
    Dealer->>Dealer: deal_cards(players)
    Dealer-->>Round: landlord_id
    Round-->>Game: initial state
    Game-->>Env: state, first_player_id
    
    loop Until game is over
        Env->>Game: step(action)
        Game->>Round: proceed_round(player, action)
        Round->>Round: update_public(action)
        Round->>Player: play(action, greater_player)
        Player-->>Round: updated greater_player
        Round-->>Game: greater_player
        Game->>Judger: judge_game(players, current_player)
        Judger-->>Game: game_over (boolean)
        Game-->>Env: next_state, next_player_id
    end
    
    Env->>Game: get_payoffs()
    Game->>Judger: judge_payoffs(landlord_id, winner_id)
    Judger-->>Game: payoffs
    Game-->>Env: payoffs
```

Sources: [rlcard/envs/doudizhu.py:26-110](), [rlcard/games/doudizhu/game.py:23-81](), [rlcard/games/doudizhu/round.py:25-79]()

## Environment Implementation

The `DoudizhuEnv` class serves as the bridge between the RL agent and the Doudizhu game. It implements the abstract methods from the base `Env` class:

- `_extract_state`: Converts the raw game state into an observation vector
- `_decode_action`: Converts an action ID to the corresponding game action
- `_get_legal_actions`: Returns all legal actions for the current state
- `get_payoffs`: Returns the rewards for all players

The environment uses numpy arrays to represent the game state and actions. The state shape is `[790], [901], [901]` (different for landlord and peasants), and the action shape is `[54]` for each player.

Sources: [rlcard/envs/doudizhu.py:7-143]()

## State Representation

The state representation in Doudizhu is complex due to the imperfect information nature of the game. Each player observes:

1. Their own hand
2. The combined hand of other players (without knowing which player holds which card)
3. The last action played
4. The last 9 actions in the trace
5. Cards played by each player
6. Number of cards left for each player

The state is encoded into a numpy array using utility functions like `_cards2array` which transforms card strings into binary features.

```mermaid
graph TD
    subgraph "State Representation"
        raw["Raw Game State"]
        extract["_extract_state() Method"]
        observation["Observation Vector"]
        
        subgraph "Components for Landlord"
            current_hand["Current Hand (54 dims)"]
            others_hand["Others Hand (54 dims)"]
            last_action["Last Action (54 dims)"]
            last_9_actions["Last 9 Actions (486 dims)"]
            landlord_up_played["Landlord Up Played Cards (54 dims)"]
            landlord_down_played["Landlord Down Played Cards (54 dims)"]
            landlord_up_num_left["Landlord Up Cards Left (17 dims)"]
            landlord_down_num_left["Landlord Down Cards Left (17 dims)"]
        end
        
        subgraph "Components for Peasants"
            current_hand2["Current Hand (54 dims)"]
            others_hand2["Others Hand (54 dims)"]
            last_action2["Last Action (54 dims)"]
            last_9_actions2["Last 9 Actions (486 dims)"]
            landlord_played["Landlord Played Cards (54 dims)"]
            teammate_played["Teammate Played Cards (54 dims)"]
            last_landlord_action["Last Landlord Action (54 dims)"]
            last_teammate_action["Last Teammate Action (54 dims)"]
            landlord_num_left["Landlord Cards Left (20 dims)"]
            teammate_num_left["Teammate Cards Left (17 dims)"]
        end
    end
    
    raw --> extract
    extract --> observation
    
    observation --> current_hand
    observation --> others_hand
    observation --> last_action
    observation --> last_9_actions
    observation --> landlord_up_played
    observation --> landlord_down_played
    observation --> landlord_up_num_left
    observation --> landlord_down_num_left
    
    observation --> current_hand2
    observation --> others_hand2
    observation --> last_action2
    observation --> last_9_actions2
    observation --> landlord_played
    observation --> teammate_played
    observation --> last_landlord_action
    observation --> last_teammate_action
    observation --> landlord_num_left
    observation --> teammate_num_left
```

Sources: [rlcard/envs/doudizhu.py:26-91](), [rlcard/envs/doudizhu.py:153-167]()

## Action Space and Card Combinations

Doudizhu has a large action space with approximately 27,472 possible actions (as returned by `get_num_actions()`). These actions represent various card combinations including:

- Singles: '3', '4', '5', ..., '2', 'B' (Black Joker), 'R' (Red Joker)
- Pairs: '33', '44', ..., 'AA', '22'
- Trios: '333', '444', ..., 'AAA', '222'
- Trio with single: '3334', '4445', ...
- Trio with pair: '33344', '44455', ...
- Chains (straight): '34567', '456789', ...
- Pair chains: '334455', '445566', ...
- Trio chains: '333444', '444555', ...
- Bombs: '3333', '4444', ..., '2222'
- Rocket: 'BR' (joker pair)

The `DoudizhuJudger` class is responsible for determining which actions are valid in any game state.

Sources: [rlcard/games/doudizhu/game.py:130-137](), [rlcard/games/doudizhu/judger.py:124-258]()

## Card Utility Functions

The Doudizhu implementation contains several utility functions for handling cards:

| Function | Purpose |
|----------|---------|
| `cards2str` | Converts card objects to string representation |
| `cards2str_with_suit` | Converts cards to string with suit information |
| `doudizhu_sort_card` | Compares and sorts cards by rank |
| `contains_cards` | Checks if a hand contains specific cards |
| `get_gt_cards` | Gets cards greater than those played previously |
| `_cards2array` | Converts card strings to numpy arrays |

These functions handle the complex card manipulation required for the game.

Sources: [rlcard/games/doudizhu/utils.py:56-193]()

## Player Actions and Game Logic

```mermaid
graph TD
    subgraph "Action Handling Flow"
        current_state["Current State"]
        get_legal["_get_legal_actions()"]
        legal_actions["Legal Actions"]
        agent_choose["Agent Chooses Action ID"]
        decode["_decode_action(action_id)"]
        game_action["Game Action (e.g., '3', '33', 'BR')"]
        proceed["proceed_round(player, action)"]
        play["player.play(action, greater_player)"]
        update_state["Update Game State"]
        judge["judge_game(players, current_player)"]
        check_over["Check if Game is Over"]
    end
    
    current_state --> get_legal
    get_legal --> legal_actions
    legal_actions --> agent_choose
    agent_choose --> decode
    decode --> game_action
    game_action --> proceed
    proceed --> play
    play --> update_state
    update_state --> judge
    judge --> check_over
```

When a player performs an action:

1. The action string (e.g., '33' for a pair of 3s) is passed to `proceed_round` in `DoudizhuRound`
2. `update_public` updates the public game information
3. `player.play` removes the cards from the player's hand
4. The game checks if the player has won
5. The game advances to the next player

The game ends when a player has no cards left, and payoffs are determined based on the winner's role.

Sources: [rlcard/games/doudizhu/game.py:53-81](), [rlcard/games/doudizhu/round.py:67-79](), [rlcard/games/doudizhu/player.py:78-108]()

## Step Back Functionality

The Doudizhu implementation supports a step-back functionality, which allows reverting to a previous game state. This is useful for certain RL algorithms and game tree search methods:

```python
def step_back(self):
    # Reverse winner_id
    self.winner_id = None
    
    # Reverse round
    player_id, cards = self.round.step_back(self.players)
    
    # Reverse player
    if (cards != 'pass'):
        self.players[player_id].played_cards = self.round.find_last_played_cards_in_trace(player_id)
    self.players[player_id].play_back()
    
    # Reverse judger.played_cards if needed
    if (cards != 'pass'):
        self.judger.restore_playable_cards(player_id)
    
    self.state = self.get_state(self.round.current_player)
    return True
```

Sources: [rlcard/games/doudizhu/game.py:83-108]()

## Integration with RLCard Framework

The Doudizhu environment integrates with the larger RLCard framework through:

1. Registration in the environment registry
2. Implementation of the abstract methods in the base `Env` class
3. Standard interface for agents to interact with
4. Observation and action space specifications

This standardization enables the use of various RL algorithms with the Doudizhu environment.

Sources: [rlcard/envs/doudizhu.py:7-22]()

## Performance Considerations

The implementation includes several optimizations:

1. Caching of candidate cards in the `contains_cards` function to improve performance
2. Pre-computation of playable cards in the `DoudizhuJudger` for faster action validation
3. Efficient card representation using numpy arrays
4. Local threading objects to prevent race conditions in multi-threaded environments

Sources: [rlcard/games/doudizhu/utils.py:153-193](), [rlcard/games/doudizhu/judger.py:260-307]()

In summary, the Doudizhu implementation in RLCard provides a comprehensive, efficient environment for reinforcement learning research on this complex imperfect-information game.

---

# Page: Other Card Games

# Other Card Games

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlcard/games/gin_rummy/dealer.py](rlcard/games/gin_rummy/dealer.py)
- [rlcard/games/gin_rummy/game.py](rlcard/games/gin_rummy/game.py)
- [rlcard/games/gin_rummy/judge.py](rlcard/games/gin_rummy/judge.py)
- [rlcard/games/gin_rummy/player.py](rlcard/games/gin_rummy/player.py)
- [rlcard/games/gin_rummy/round.py](rlcard/games/gin_rummy/round.py)
- [rlcard/games/gin_rummy/utils/action_event.py](rlcard/games/gin_rummy/utils/action_event.py)
- [rlcard/games/gin_rummy/utils/melding.py](rlcard/games/gin_rummy/utils/melding.py)
- [rlcard/games/gin_rummy/utils/move.py](rlcard/games/gin_rummy/utils/move.py)
- [rlcard/games/gin_rummy/utils/scorers.py](rlcard/games/gin_rummy/utils/scorers.py)
- [rlcard/games/gin_rummy/utils/utils.py](rlcard/games/gin_rummy/utils/utils.py)
- [rlcard/models/gin_rummy_rule_models.py](rlcard/models/gin_rummy_rule_models.py)
- [tests/games/test_gin_rummy_game.py](tests/games/test_gin_rummy_game.py)

</details>



## Purpose and Scope

This document provides an overview of the additional card game implementations in RLCard beyond the primary games (Blackjack, Texas Hold'em, Leduc Hold'em, and Doudizhu) which are covered in their own dedicated pages ([3.1](#3.1), [3.2](#3.2), [3.3](#3.3), and [3.4](#3.4) respectively). The document focuses on Gin Rummy, which is fully implemented with detailed game mechanics, along with mentions of other games like UNO and Mahjong that follow similar implementation patterns within the framework.

## Gin Rummy Implementation

Gin Rummy is a two-player card game where players attempt to form melds (sets or runs) and minimize their deadwood (unmatched cards) to score points. The RLCard implementation follows the standard rules of Gin Rummy with configurable settings.

### Game Architecture

The Gin Rummy implementation follows the core RLCard architecture with game-specific components. Below is a diagram showing the main components of the Gin Rummy implementation and their relationships:

```mermaid
classDiagram
    class GinRummyGame {
        +judge: GinRummyJudge
        +settings: Settings
        +round: GinRummyRound
        +actions: List[ActionEvent]
        +init_game()
        +step(action)
        +get_state(player_id)
        +is_over()
    }
    
    class GinRummyJudge {
        +game: GinRummyGame
        +scorer: GinRummyScorer
        +get_legal_actions()
    }
    
    class GinRummyRound {
        +dealer: GinRummyDealer
        +players: List[GinRummyPlayer]
        +move_sheet: List[GinRummyMove]
        +is_over: bool
        +draw_card()
        +discard()
        +knock()
        +gin()
        +pick_up_discard()
    }
    
    class GinRummyPlayer {
        +player_id: int
        +hand: List[Card]
        +known_cards: List[Card]
        +get_meld_clusters()
        +add_card_to_hand()
        +remove_card_from_hand()
    }
    
    class GinRummyDealer {
        +discard_pile: List[Card]
        +stock_pile: List[Card]
        +shuffled_deck: List[Card]
        +deal_cards()
    }
    
    class ActionEvent {
        +action_id: int
        +decode_action()
    }
    
    GinRummyGame --> GinRummyJudge
    GinRummyGame --> GinRummyRound
    GinRummyGame --> ActionEvent
    GinRummyRound --> GinRummyDealer
    GinRummyRound --> GinRummyPlayer
    GinRummyJudge --> "get_going_out_cards()"
```

Sources: [rlcard/games/gin_rummy/game.py](), [rlcard/games/gin_rummy/judge.py](), [rlcard/games/gin_rummy/round.py](), [rlcard/games/gin_rummy/player.py](), [rlcard/games/gin_rummy/dealer.py]()

### Game Flow and State Transitions

The following diagram illustrates the flow of a Gin Rummy game from initialization through the main game loop to completion:

```mermaid
sequenceDiagram
    participant Client
    participant Game as GinRummyGame
    participant Judge as GinRummyJudge
    participant Round as GinRummyRound
    participant Player as GinRummyPlayer
    participant Dealer as GinRummyDealer
    
    Client->>Game: init_game()
    Game->>Round: new GinRummyRound(dealer_id)
    Round->>Dealer: new GinRummyDealer()
    Dealer-->>Round: initialize deck
    Round->>Dealer: deal_cards()
    Round-->>Game: initial state
    Game-->>Client: state, current_player_id
    
    loop Until game is over
        Client->>Game: step(action)
        Game->>Judge: get_legal_actions()
        Judge-->>Game: legal_actions
        
        alt DrawCardAction
            Game->>Round: draw_card(action)
            Round->>Dealer: stock_pile.pop()
            Round->>Player: add_card_to_hand()
        else PickUpDiscardAction
            Game->>Round: pick_up_discard(action)
            Round->>Dealer: discard_pile.pop()
            Round->>Player: add_card_to_hand()
        else DiscardAction
            Game->>Round: discard(action)
            Round->>Player: remove_card_from_hand()
            Round->>Dealer: discard_pile.append()
        else KnockAction or GinAction
            Game->>Round: knock(action) or gin(action)
            Round->>Round: set going_out state
        else ScorePlayerAction
            Game->>Round: score_player_0/1(action)
            Round->>Round: calculate scores
        end
        
        Round-->>Game: updated state
        Game-->>Client: next_state, next_player_id
    end
    
    Game->>Game: is_over()
    Game-->>Client: game result
```

Sources: [rlcard/games/gin_rummy/game.py:32-132](), [rlcard/games/gin_rummy/round.py:32-182]()

### Key Game Concepts

#### Melding Mechanism

Gin Rummy's core mechanic revolves around forming melds. The implementation handles two types of melds:

1. **Set Melds**: Three or four cards of the same rank (e.g., 3♠, 3♥, 3♦)
2. **Run Melds**: Three or more cards of the same suit in sequence (e.g., 4♠, 5♠, 6♠)

```mermaid
flowchart TD
    subgraph "Melding Process"
        A["Player Hand (11 cards)"] --> B["get_meld_clusters()"]
        B --> C1["get_all_set_melds()"]
        B --> C2["get_all_run_melds()"]
        C1 --> D["Combine compatible melds"]
        C2 --> D
        D --> E["Calculate deadwood for each cluster"]
        E --> F["Select best meld cluster"]
        F --> G["Can player knock or gin?"]
        G -->|"Yes"| H["Legal actions include knock/gin"]
        G -->|"No"| I["Only discard actions available"]
    end
```

Sources: [rlcard/games/gin_rummy/utils/melding.py](), [rlcard/games/gin_rummy/judge.py:21-155]()

#### Action System

The Gin Rummy implementation uses a detailed action system with various action types:

| Action Type | Description | Action ID Range |
|-------------|-------------|----------------|
| ScoreNorthPlayerAction | Score North player's hand | 0 |
| ScoreSouthPlayerAction | Score South player's hand | 1 |
| DrawCardAction | Draw card from stock pile | 2 |
| PickUpDiscardAction | Pick up card from discard pile | 3 |
| DeclareDeadHandAction | Declare a dead hand | 4 |
| GinAction | Declare gin (all cards in melds) | 5 |
| DiscardAction | Discard a card | 6-57 |
| KnockAction | Knock with a card (deadwood ≤ threshold) | 58-109 |

Sources: [rlcard/games/gin_rummy/utils/action_event.py:1-159]()

### State Representation

The game state in Gin Rummy is represented as a dictionary containing the following information:

```
{
    'player_id': Current player's ID (0 or 1),
    'hand': List of card indices in the current player's hand,
    'top_discard': List containing the top discard card's index (if any),
    'dead_cards': List of card indices in the discard pile (excluding top),
    'opponent_known_cards': List of card indices known to be in opponent's hand,
    'unknown_cards': List of card indices that could be in stock or opponent's hand
}
```

Sources: [rlcard/games/gin_rummy/game.py:107-131]()

### Scoring System

The Gin Rummy implementation includes a scoring system that calculates payoffs based on game outcomes:

```mermaid
flowchart TD
    A["GinRummyScorer"] --> B{"Player went out?"}
    B -->|"Yes, with Gin"| C["Payoff = 1.0"]
    B -->|"Yes, with Knock"| D["Payoff = 0.2"]
    B -->|"No"| E["Calculate deadwood"]
    E --> F["Payoff = -deadwood_count/100"]
```

Sources: [rlcard/games/gin_rummy/utils/scorers.py:22-83]()

### Novice Rule-Based Agent

The framework includes a rule-based agent for Gin Rummy that follows simple heuristics:

1. Gin if possible
2. Knock if possible
3. Otherwise, discard highest deadwood value card

This agent serves as a baseline for comparing learning agents.

Sources: [rlcard/models/gin_rummy_rule_models.py:29-138]()

## Other Card Game Implementations

In addition to Gin Rummy, the RLCard framework implements other card games such as UNO and Mahjong. These implementations follow the same architectural pattern as the other games in the framework, with game-specific logic for rules, states, and actions.

Each game implementation typically consists of:
- A main game class that handles the overall game flow
- A judge class that determines legal actions
- Player, dealer, and round classes for managing game state
- Utility classes for game-specific concepts

The framework allows for consistent interaction with these games through standard environment interfaces while accommodating the unique mechanics of each game.

## Extending with New Card Games

To implement a new card game, you would follow the architectural patterns established by the existing implementations:

1. Create game-specific classes for the game, judge, player, dealer, and round
2. Define the action space and state representation
3. Implement the core game logic and rules
4. Register the environment in the RLCard framework

For detailed guidance on implementing new games, refer to the extending RLCard documentation ([7.1](#7.1)).

---

# Page: Reinforcement Learning Agents

# Reinforcement Learning Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [rlcard/agents/cfr_agent.py](rlcard/agents/cfr_agent.py)
- [rlcard/agents/dqn_agent.py](rlcard/agents/dqn_agent.py)
- [rlcard/agents/nfsp_agent.py](rlcard/agents/nfsp_agent.py)
- [rlcard/agents/random_agent.py](rlcard/agents/random_agent.py)
- [tests/__init__.py](tests/__init__.py)
- [tests/agents/test_cfr.py](tests/agents/test_cfr.py)
- [tests/agents/test_nfsp.py](tests/agents/test_nfsp.py)

</details>



This document provides a comprehensive overview of the reinforcement learning agents implemented in the RLCard framework. These agents serve as the decision-making components that interact with card game environments and learn optimal policies through various reinforcement learning algorithms.

For information about game implementations, see [Game Implementations](#3). For details on environment systems, see [Environment System](#2).

## Overview of Agent Architecture

RLCard provides several reinforcement learning agents with a common interface for interacting with game environments. Each agent type implements different learning algorithms suited for various types of card games.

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
        -policy_network
        -reservoir_buffer
        +train_sl()
        +sample_episode_policy()
    }
    
    class CFRAgent {
        -policy
        -regrets
        -average_policy
        +train()
        +update_policy()
        +traverse_tree()
    }
    
    class RandomAgent {
        +step(state)
        +eval_step(state)
    }
    
    Agent <|-- DQNAgent
    Agent <|-- NFSPAgent
    Agent <|-- CFRAgent
    Agent <|-- RandomAgent
```

Sources: [rlcard/agents/dqn_agent.py:41-283](). [rlcard/agents/nfsp_agent.py:36-375](). [rlcard/agents/cfr_agent.py:9-221](). [rlcard/agents/random_agent.py:4-47]().

## Common Agent Interface

All agents in RLCard implement a common interface to ensure they can be easily interchanged in different environments:

```mermaid
flowchart LR
    subgraph "Agent Interface"
        step["step(state)"] --> action["Return action"]
        eval_step["eval_step(state)"] --> action_info["Return action & info"]
        feed["feed(transition)"] --> store["Store experience & train"]
    end
    
    subgraph "Agent-Environment Interaction"
        env["Environment"] --> |"state"| agent["Agent"]
        agent --> |"action"| env
        env --> |"transition (state, action, reward, next_state, done)"| agent
    end
```

Sources: [rlcard/agents/dqn_agent.py:142-195](). [rlcard/agents/nfsp_agent.py:167-213](). [rlcard/agents/cfr_agent.py:146-162](). [rlcard/agents/random_agent.py:17-47]().

### Key Interface Methods

1. **step(state)**: Takes the current game state and returns an action to be executed in the environment. Used during training.
   
2. **eval_step(state)**: Similar to `step()` but used during evaluation. Returns both an action and additional information (like action probabilities).
   
3. **feed(ts)**: Processes a transition (state, action, reward, next state, done) to learn and improve the policy.

## DQN Agent

The Deep Q-Network (DQN) agent uses neural networks to approximate the Q-function, which estimates the expected future rewards for different actions in a given state.

### Architecture

```mermaid
flowchart TD
    subgraph "DQNAgent"
        direction TB
        state["Game State"] --> extract["Extract Features"]
        extract --> qnet["Q Network"]
        qnet --> qvals["Q-Values"]
        qvals --> mask["Mask illegal actions"]
        mask --> select["Action Selection"]
        select --> action["Action"]
        
        transition["Transition"] --> memory["Replay Memory"]
        memory --> sample["Sample Batch"]
        sample --> train["Calculate Target"]
        train --> loss["Update Q Network"]
        
        update["update_target_network()"] --> copy["Copy weights to Target"]
    end
```

Sources: [rlcard/agents/dqn_agent.py:41-195](). [rlcard/agents/dqn_agent.py:333-456]().

### Key Components

1. **Q-Network (`EstimatorNetwork`)**: Neural network that approximates Q-values for state-action pairs.
   
2. **Target Network**: A copy of the Q-Network used to stabilize training by providing consistent targets.
   
3. **Replay Memory**: Stores transitions (state, action, reward, next_state, done) for experience replay.
   
4. **Epsilon-greedy Policy**: Balances exploration and exploitation by selecting random actions with probability epsilon.

### Training Process

1. **Experience Collection**: The agent interacts with the environment and stores transitions in replay memory.
   
2. **Batch Learning**: Periodically samples batches from replay memory to update the Q-network.
   
3. **Target Calculation**: Uses the target network to compute target Q-values for stable learning.
   
4. **Network Update**: Updates the Q-network to minimize the difference between predicted and target Q-values.
   
5. **Target Network Update**: Periodically copies the Q-network weights to the target network.

### Implementation Details

The DQN agent is implemented with PyTorch and supports customizable hyperparameters:

```
DQNAgent(
    replay_memory_size=20000,
    replay_memory_init_size=100,
    update_target_estimator_every=1000,
    discount_factor=0.99,
    epsilon_start=1.0,
    epsilon_end=0.1,
    epsilon_decay_steps=20000,
    batch_size=32,
    num_actions=2,
    state_shape=None,
    train_every=1,
    mlp_layers=None,
    learning_rate=0.00005
)
```

Sources: [rlcard/agents/dqn_agent.py:46-89]().

## NFSP Agent

The Neural Fictitious Self-Play (NFSP) agent is designed for approximating Nash equilibria in two-player zero-sum games. It combines reinforcement learning with supervised learning.

### Architecture

```mermaid
flowchart TD
    subgraph "NFSPAgent"
        direction TB
        state["Game State"] --> mode["Mode Selection"]
        mode -->|"Best Response"| rl["RL Agent (DQN)"]
        mode -->|"Average Policy"| sl["Policy Network"]
        
        rl --> action1["Action"]
        sl --> probs["Action Probabilities"]
        probs --> sample["Sample Action"]
        sample --> action2["Action"]
        
        exp["Experience"] --> rlmem["RL Memory"]
        exp --> slmem["Reservoir Buffer"]
        
        rlmem --> rltrain["Train RL Agent"]
        slmem --> sltrain["Train Policy Network"]
    end
```

Sources: [rlcard/agents/nfsp_agent.py:36-301](). [rlcard/agents/nfsp_agent.py:377-452]().

### Key Components

1. **RL Agent**: A DQN agent that learns a best-response policy against the opponent's average policy.
   
2. **Policy Network**: A neural network that approximates the average policy through supervised learning.
   
3. **Reservoir Buffer**: Stores state-action pairs for training the average policy using reservoir sampling.
   
4. **Anticipatory Parameter**: Controls how often the agent plays according to its best response vs. average policy.

### Training Process

1. **Mode Selection**: Before each episode, the agent decides whether to use its best response policy or average policy based on the anticipatory parameter.
   
2. **Experience Collection**: 
   - When using best response: the agent collects experiences for both RL and supervised learning.
   - When using average policy: the agent follows its current average policy.
   
3. **Policy Updates**:
   - The RL component is updated using DQN.
   - The average policy is updated through supervised learning on the reservoir buffer.

### Implementation Details

```
NFSPAgent(
    num_actions=4,
    state_shape=None,
    hidden_layers_sizes=None,
    reservoir_buffer_capacity=20000,
    anticipatory_param=0.1,
    batch_size=256,
    train_every=1,
    rl_learning_rate=0.1,
    sl_learning_rate=0.005,
    min_buffer_size_to_learn=100,
    q_replay_memory_size=20000,
    q_replay_memory_init_size=100,
    q_update_target_estimator_every=1000,
    q_discount_factor=0.99,
    q_epsilon_start=0.06,
    q_epsilon_end=0,
    q_epsilon_decay_steps=int(1e6),
    q_batch_size=32,
    q_train_every=1,
    q_mlp_layers=None,
    evaluate_with='average_policy'
)
```

Sources: [rlcard/agents/nfsp_agent.py:44-68]().

## CFR Agent

The Counterfactual Regret Minimization (CFR) agent is a self-play algorithm for computing approximate Nash equilibria in imperfect information games, especially effective for poker variants.

### Architecture

```mermaid
flowchart TD
    subgraph "CFRAgent"
        direction TB
        init["Initialize"] --> regrets["Regrets Dictionary"]
        init --> policy["Policy Dictionary"]
        init --> avgpolicy["Average Policy Dictionary"]
        
        train["train()"] --> traverse["traverse_tree()"]
        traverse --> update["update_policy()"]
        
        traverse --> cfreq["Calculate Counterfactual Regret"]
        cfreq --> updateregret["Update Regrets"]
        updateregret --> regrets
        
        update --> matching["Regret Matching"]
        matching --> policy
        
        eval["eval_step()"] --> getprobs["Get Action Probabilities"]
        getprobs --> act["Select Action"]
    end
```

Sources: [rlcard/agents/cfr_agent.py:9-221]().

### Key Components

1. **Regrets Dictionary**: Maps game states to action regrets (how much the agent regrets not taking alternative actions).
   
2. **Policy Dictionary**: Maps game states to action probabilities.
   
3. **Average Policy Dictionary**: Maps game states to averaged action probabilities across iterations.

### Training Process

1. **Tree Traversal**: For each player, the agent traverses the game tree using chance sampling.
   
2. **Regret Calculation**: Computes counterfactual regrets for each decision point.
   
3. **Policy Update**: Updates the current policy using regret matching.
   
4. **Average Policy**: Maintains a running average of policies for convergence to Nash equilibrium.

### Implementation Details

The CFR agent uses dictionaries to store regrets and policies, with game states represented as strings for efficient lookup:

```python
self.policy = collections.defaultdict(list)  # Current policy
self.average_policy = collections.defaultdict(np.array)  # Average policy
self.regrets = collections.defaultdict(np.array)  # Accumulated regrets
```

Sources: [rlcard/agents/cfr_agent.py:23-28]().

## Random Agent

The Random Agent provides a simple baseline by selecting actions uniformly at random from the available legal actions.

### Implementation

```mermaid
flowchart LR
    subgraph "RandomAgent"
        state["Game State"] --> legal["Extract Legal Actions"]
        legal --> random["Random Selection"]
        random --> action["Action"]
    end
```

Sources: [rlcard/agents/random_agent.py:4-47]().

### Key Features

1. **Simplicity**: The random agent requires minimal setup and serves as a baseline for evaluating other agents.
   
2. **Legal Actions**: Only selects from legal actions in the current state.
   
3. **Uniform Distribution**: All legal actions have equal probability of being selected.

```python
def step(state):
    return np.random.choice(list(state['legal_actions'].keys()))
```

Sources: [rlcard/agents/random_agent.py:17-27]().

## Agent Comparison

The following table summarizes the key characteristics of the different agent types:

| Agent Type | Algorithm | Learning Type | Suitable Games | Key Features |
|------------|-----------|---------------|----------------|--------------|
| DQN        | Deep Q-Network | Value-based RL | Games with limited action spaces | Function approximation, experience replay |
| NFSP       | Neural Fictitious Self-Play | Combined RL and SL | Two-player zero-sum games | Approximates Nash equilibrium |
| CFR        | Counterfactual Regret Minimization | Self-play | Imperfect information games | No function approximation, provable convergence |
| Random     | Random Selection | N/A | Any game (baseline) | Simple, uniform action selection |

## Agent-Environment Interaction Flow

This diagram illustrates how agents interact with game environments in the RLCard framework:

```mermaid
sequenceDiagram
    participant Client as Training Loop
    participant Env as RLCard Environment
    participant Agent as RL Agent
    
    Client->>Agent: Create agent(s)
    Client->>Env: env.set_agents([agents])
    Client->>Env: env.reset()
    
    loop Training Episodes
        Env->>Agent: agent.step(state)
        Agent-->>Env: action
        Env->>Env: env.step(action)
        Env->>Agent: agent.feed(transition)
        Agent->>Agent: Update policy
    end
    
    loop Evaluation Episodes
        Env->>Agent: agent.eval_step(state)
        Agent-->>Env: action, info
        Env->>Env: env.step(action)
    end
```

Sources: [rlcard/agents/dqn_agent.py:127-141](). [rlcard/agents/nfsp_agent.py:155-166](). [rlcard/agents/cfr_agent.py:32-45]().

## Conclusion

RLCard provides a collection of reinforcement learning agents that can be used to train and evaluate policies for various card games. The common interface allows for easy experimentation and comparison between different algorithms. Each agent type has strengths and weaknesses that make it suitable for different types of card games and research questions.

For more details on specific agent implementations, see the dedicated pages: [DQN Agent](#4.1), [NFSP Agent](#4.2), [CFR Agent](#4.3), [Rule-based Agents](#4.4), and [Random Agent](#4.5).

---

# Page: DQN Agent

# DQN Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/evaluate.py](examples/evaluate.py)
- [examples/run_cfr.py](examples/run_cfr.py)
- [examples/run_random.py](examples/run_random.py)
- [examples/run_rl.py](examples/run_rl.py)
- [rlcard/agents/dqn_agent.py](rlcard/agents/dqn_agent.py)
- [rlcard/agents/nfsp_agent.py](rlcard/agents/nfsp_agent.py)
- [tests/agents/test_nfsp.py](tests/agents/test_nfsp.py)

</details>



This document describes the Deep Q-Network (DQN) agent implementation in RLCard. The DQN agent is a reinforcement learning algorithm that uses neural networks to approximate action-value functions. This page covers the implementation details, architecture, and usage of the DQN agent in the RLCard framework. For information about other reinforcement learning agents, see [Reinforcement Learning Agents](#4) or specific implementations like [NFSP Agent](#4.2) and [CFR Agent](#4.3).

## Overview

The DQN agent in RLCard is a PyTorch-based implementation that follows the original DQN algorithm introduced by DeepMind. The agent uses function approximation to estimate Q-values for state-action pairs and employs several key techniques including experience replay, fixed target networks, and epsilon-greedy exploration to achieve stable learning.

```mermaid
graph TD
    subgraph "DQN Agent Architecture"
        DQNAgent["DQNAgent Class"] --> QEstimator["Q-Estimator Network"]
        DQNAgent --> TargetEstimator["Target Estimator Network"]
        DQNAgent --> ReplayMemory["Replay Memory"]
        
        QEstimator --> NeuralNetwork["Neural Network<br>(EstimatorNetwork)"]
        TargetEstimator -.-> CopyParams["Copy Parameters<br>Every N Steps"]
        QEstimator --> CopyParams
        CopyParams --> TargetEstimator
        
        ReplayMemory --> ExperienceSampling["Experience<br>Sampling"]
        ExperienceSampling --> Training["Training Loop"]
        Training --> QEstimator
    end
```

Sources: [rlcard/agents/dqn_agent.py:41-331]()

## Key Components

The DQN agent implementation consists of four main components:

1. **DQNAgent**: The main class that implements the DQN algorithm
2. **Estimator**: Encapsulates the Q-network and target network
3. **EstimatorNetwork**: The neural network architecture for Q-value approximation
4. **Memory**: Implements replay memory for experience replay

### Class Structure

```mermaid
classDiagram
    class DQNAgent {
        +q_estimator: Estimator
        +target_estimator: Estimator
        +memory: Memory
        +step(state)
        +eval_step(state)
        +feed(ts)
        +train()
        +predict(state)
        +update_target_network()
        +save_checkpoint()
    }
    
    class Estimator {
        +qnet: EstimatorNetwork
        +predict_nograd(s)
        +update(s, a, y)
    }
    
    class EstimatorNetwork {
        +fc_layers: nn.Sequential
        +forward(s)
    }
    
    class Memory {
        +memory: list
        +save(state, action, reward, next_state, legal_actions, done)
        +sample()
    }
    
    DQNAgent --> Estimator: contains
    DQNAgent --> Memory: contains
    Estimator --> EstimatorNetwork: contains
```

Sources: 
- [rlcard/agents/dqn_agent.py:41-331]()
- [rlcard/agents/dqn_agent.py:333-456]()
- [rlcard/agents/dqn_agent.py:459-494]()
- [rlcard/agents/dqn_agent.py:496-563]()

## Agent Initialization and Parameters

The DQN agent can be initialized with various parameters to control its behavior. Here are the key parameters:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `replay_memory_size` | Size of the replay memory buffer | 20000 |
| `replay_memory_init_size` | Initial size of replay memory before learning starts | 100 |
| `update_target_estimator_every` | Frequency of target network updates | 1000 |
| `discount_factor` | Gamma discount factor for future rewards | 0.99 |
| `epsilon_start` | Initial exploration rate | 1.0 |
| `epsilon_end` | Final exploration rate | 0.1 |
| `epsilon_decay_steps` | Number of steps to decay epsilon | 20000 |
| `batch_size` | Batch size for training | 32 |
| `num_actions` | Number of possible actions | 2 |
| `state_shape` | Shape of the state space | None |
| `train_every` | Train frequency (in steps) | 1 |
| `mlp_layers` | Sizes of MLP hidden layers | None |
| `learning_rate` | Learning rate for the optimizer | 0.00005 |

Sources: [rlcard/agents/dqn_agent.py:46-62]()

## Training Process

The DQN agent implements a standard DQN training process:

```mermaid
flowchart TD
    subgraph "DQN Training Process"
        Start["Start Training"] --> InitMemory["Initialize Replay Memory"]
        InitMemory --> TrainingLoop["Training Loop"]
        
        TrainingLoop --> Interaction["Agent-Environment Interaction"]
        Interaction --> FeedTransition["Feed Transition to Memory"]
        FeedTransition --> CheckTraining{"Time to Train?"}
        
        CheckTraining -- "Yes" --> SampleBatch["Sample Mini-batch from Memory"]
        SampleBatch --> ComputeTargets["Compute Q-Value Targets<br>(Double DQN)"]
        ComputeTargets --> UpdateQNetwork["Update Q-Network"]
        
        CheckTraining -- "No" --> Interaction
        UpdateQNetwork --> CheckTargetUpdate{"Update Target<br>Network?"}
        
        CheckTargetUpdate -- "Yes" --> UpdateTarget["Copy Q-Network to<br>Target Network"]
        UpdateTarget --> Interaction
        
        CheckTargetUpdate -- "No" --> Interaction
        
        Interaction --> CheckDone{"Training<br>Done?"}
        CheckDone -- "Yes" --> End["End Training"]
        CheckDone -- "No" --> Interaction
    end
```

Sources: 
- [rlcard/agents/dqn_agent.py:127-141]()
- [rlcard/agents/dqn_agent.py:197-239]()

### Key Training Methods

1. **feed**: Stores transitions in replay memory and triggers training
   ```python
   def feed(self, ts):
       (state, action, reward, next_state, done) = tuple(ts)
       self.feed_memory(state['obs'], action, reward, next_state['obs'], list(next_state['legal_actions'].keys()), done)
       self.total_t += 1
       tmp = self.total_t - self.replay_memory_init_size
       if tmp>=0 and tmp%self.train_every == 0:
           self.train()
   ```

2. **train**: Performs a single training step
   ```python
   def train(self):
       # Sample batch from memory
       state_batch, action_batch, reward_batch, next_state_batch, done_batch, legal_actions_batch = self.memory.sample()
       
       # Double DQN: use Q-network to select actions, target network to evaluate them
       q_values_next = self.q_estimator.predict_nograd(next_state_batch)
       # [logic to mask illegal actions]
       best_actions = np.argmax(masked_q_values, axis=1)
       
       # Compute target Q-values
       q_values_next_target = self.target_estimator.predict_nograd(next_state_batch)
       target_batch = reward_batch + np.invert(done_batch).astype(np.float32) * \
           self.discount_factor * q_values_next_target[np.arange(self.batch_size), best_actions]
       
       # Update Q-network
       loss = self.q_estimator.update(state_batch, action_batch, target_batch)
       
       # Update target network periodically
       if self.train_t % self.update_target_estimator_every == 0:
           self.target_estimator = deepcopy(self.q_estimator)
   ```

Sources: 
- [rlcard/agents/dqn_agent.py:127-141]()
- [rlcard/agents/dqn_agent.py:197-239]()

## Action Selection

The DQN agent uses different methods for action selection during training and evaluation:

1. **step**: Used during training, implements epsilon-greedy exploration
   ```python
   def step(self, state):
       q_values = self.predict(state)
       epsilon = self.epsilons[min(self.total_t, self.epsilon_decay_steps-1)]
       legal_actions = list(state['legal_actions'].keys())
       # Epsilon-greedy selection
       probs = np.ones(len(legal_actions), dtype=float) * epsilon / len(legal_actions)
       best_action_idx = legal_actions.index(np.argmax(q_values))
       probs[best_action_idx] += (1.0 - epsilon)
       action_idx = np.random.choice(np.arange(len(probs)), p=probs)
       return legal_actions[action_idx]
   ```

2. **eval_step**: Used during evaluation, selects the best action
   ```python
   def eval_step(self, state):
       q_values = self.predict(state)
       best_action = np.argmax(q_values)
       # [collect info for debugging]
       return best_action, info
   ```

Sources: 
- [rlcard/agents/dqn_agent.py:142-160]()
- [rlcard/agents/dqn_agent.py:162-178]()

## Neural Network Architecture

The Q-network is implemented using a multi-layer perceptron (MLP) with customizable layer sizes:

```mermaid
flowchart LR
    subgraph "EstimatorNetwork Architecture"
        Input["Input State"] --> Flatten["Flatten Layer"]
        Flatten --> BatchNorm["Batch Normalization"]
        BatchNorm --> HiddenLayers["Hidden Layers<br>(with Tanh Activation)"]
        HiddenLayers --> OutputLayer["Output Layer<br>(Q-Values for Actions)"]
    end
```

Sources: [rlcard/agents/dqn_agent.py:459-494]()

The network is initialized using Xavier initialization to ensure stable training. The implementation uses a sequence of fully connected layers with Tanh activation functions for hidden layers.

## Replay Memory

The `Memory` class implements a replay buffer that stores transitions of the form `(state, action, reward, next_state, legal_actions, done)`. Key methods include:

1. **save**: Adds a transition to memory
2. **sample**: Samples a random batch of transitions for training

Sources: [rlcard/agents/dqn_agent.py:496-563]()

## Checkpointing and Restoration

The DQN agent supports checkpointing and restoration of training state:

1. **save_checkpoint**: Saves the agent's state to a file
2. **from_checkpoint**: Class method to restore an agent from a checkpoint

This allows for interrupting and resuming training sessions, which is particularly useful for long training runs.

Sources: 
- [rlcard/agents/dqn_agent.py:258-330]()
- [rlcard/agents/dqn_agent.py:429-456]()
- [rlcard/agents/dqn_agent.py:539-563]()

## Usage Example

Below is a simplified example of how to create and use a DQN agent in RLCard:

```python
# Import the necessary modules
import rlcard
from rlcard.agents import DQNAgent

# Create the environment
env = rlcard.make('leduc-holdem')

# Initialize the DQN agent
agent = DQNAgent(
    num_actions=env.num_actions,
    state_shape=env.state_shape[0],
    mlp_layers=[64, 64],  # Two hidden layers with 64 units each
    replay_memory_size=20000,
    replay_memory_init_size=100,
    update_target_estimator_every=1000,
    discount_factor=0.99,
    epsilon_start=1.0,
    epsilon_end=0.1,
    epsilon_decay_steps=20000,
    batch_size=32,
    train_every=1
)

# Set the agent in the environment
env.set_agents([agent, RandomAgent(num_actions=env.num_actions)])

# Training loop
for episode in range(num_episodes):
    # Generate data from the environment
    trajectories, payoffs = env.run(is_training=True)
    
    # Reorganize the data
    trajectories = reorganize(trajectories, payoffs)
    
    # Feed transitions into agent memory and train
    for ts in trajectories[0]:
        agent.feed(ts)
```

Sources: [examples/run_rl.py:19-107]()

## Integration with Other Components

The DQN agent works with various environments in RLCard through a standardized interface. It receives states from the environment, selects actions, and receives rewards for its actions.

```mermaid
sequenceDiagram
    participant Environment
    participant DQNAgent
    participant Memory
    participant QNetwork
    participant TargetNetwork
    
    Environment->>DQNAgent: state
    DQNAgent->>QNetwork: predict(state)
    QNetwork-->>DQNAgent: q_values
    DQNAgent->>Environment: action
    Environment->>DQNAgent: next_state, reward, done
    DQNAgent->>Memory: save(state, action, reward, next_state, legal_actions, done)
    
    loop Training
        DQNAgent->>Memory: sample()
        Memory-->>DQNAgent: batch
        DQNAgent->>QNetwork: get_q_values(next_states)
        QNetwork-->>DQNAgent: q_values_next
        DQNAgent->>TargetNetwork: get_q_values(next_states)
        TargetNetwork-->>DQNAgent: q_values_next_target
        DQNAgent->>QNetwork: update(states, actions, targets)
        
        alt Update Target Network
            DQNAgent->>TargetNetwork: copy parameters from QNetwork
        end
    end
```

Sources: 
- [rlcard/agents/dqn_agent.py:127-141]()
- [rlcard/agents/dqn_agent.py:197-239]()
- [examples/run_rl.py:19-107]()

## Key Differences from Original DQN

The RLCard DQN implementation includes several features of modern DQN variants:

1. **Double DQN**: Uses two networks to decouple action selection and evaluation, reducing value overestimation
2. **Xavier Initialization**: Initializes network weights using Xavier initialization for better convergence
3. **Checkpointing**: Supports saving and loading the agent's state for resuming training

Sources: [rlcard/agents/dqn_agent.py:198-218]()

## Summary

The DQN agent in RLCard is a complete implementation of the Deep Q-Network algorithm, with modern improvements like Double DQN. It provides a flexible architecture that can be customized with different neural network configurations and hyperparameters. The agent can be used with any environment in the RLCard framework, making it a powerful tool for reinforcement learning research in card games.

---

# Page: NFSP Agent

# NFSP Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/evaluate.py](examples/evaluate.py)
- [examples/run_cfr.py](examples/run_cfr.py)
- [examples/run_random.py](examples/run_random.py)
- [examples/run_rl.py](examples/run_rl.py)
- [rlcard/agents/dqn_agent.py](rlcard/agents/dqn_agent.py)
- [rlcard/agents/nfsp_agent.py](rlcard/agents/nfsp_agent.py)
- [tests/agents/test_nfsp.py](tests/agents/test_nfsp.py)

</details>



## Overview

The Neural Fictitious Self-Play (NFSP) agent is an implementation of the algorithm proposed by Heinrich and Silver in their 2016 paper "Deep Reinforcement Learning from Self-Play in Imperfect-Information Games". NFSP combines reinforcement learning with fictitious self-play to learn approximate Nash equilibria in imperfect-information games. This document describes the implementation of the NFSP agent in the RLCard framework, its architecture, and usage.

For information about other reinforcement learning agents such as DQN, please see [DQN Agent](#4.1) or [CFR Agent](#4.3).

Sources: [rlcard/agents/nfsp_agent.py:16-20]()

## How NFSP Works

NFSP uses a combination of reinforcement learning (RL) and supervised learning (SL) to learn effective policies. It maintains two networks:

1. **RL Network**: A DQN agent that learns a best response to the current mixture of historical strategies
2. **SL Network**: An average policy network trained via supervised learning on actions taken by the RL policy

The agent operates in two modes, switching between them according to an anticipatory parameter:
- **Best Response**: Uses the RL policy to maximize rewards against opponents
- **Average Policy**: Uses the supervised policy that approximates the average of all past best responses

This dual approach allows NFSP to converge to approximate Nash equilibria in two-player zero-sum games.

```mermaid
flowchart TB
    subgraph "NFSP Agent"
        AM["Anticipatory Mixing"] --> BSP["Best Response\n(RL Policy/DQN)"]
        AM --> AP["Average Policy\n(SL Network)"]
        BSP --> RB["Reservoir Buffer"]
        RB --> AP
    end

    State["Game State"] --> "NFSP Agent"
    "NFSP Agent" --> Action["Selected Action"]
    
    class State,Action,AM,BSP,AP,RB entity
```

Sources: [rlcard/agents/nfsp_agent.py:32-42](), [rlcard/agents/nfsp_agent.py:167-190]()

## Architecture

The NFSP agent consists of three main components:

1. **RL Agent**: A DQN agent that learns the best response policy
2. **AveragePolicyNetwork**: A neural network that learns to predict the average policy
3. **ReservoirBuffer**: A special buffer that allows uniform sampling from a stream of data

The architecture is organized as follows:

```mermaid
classDiagram
    class NFSPAgent {
        -DQNAgent _rl_agent
        -AveragePolicyNetwork policy_network
        -ReservoirBuffer _reservoir_buffer
        -str _mode
        -float _anticipatory_param
        +step(state)
        +eval_step(state)
        +feed(ts)
        +train_sl()
        +sample_episode_policy()
    }
    
    class DQNAgent {
        -QNetwork q_estimator
        -QNetwork target_estimator
        -Memory memory
        +step(state)
        +eval_step(state)
        +feed(ts)
        +train()
    }
    
    class AveragePolicyNetwork {
        -Sequential mlp
        +forward(s)
    }
    
    class ReservoirBuffer {
        -list _data
        -int _add_calls
        -int _reservoir_buffer_capacity
        +add(element)
        +sample(num_samples)
        +clear()
    }
    
    NFSPAgent --> DQNAgent : contains
    NFSPAgent --> AveragePolicyNetwork : contains
    NFSPAgent --> ReservoirBuffer : contains
```

Sources: [rlcard/agents/nfsp_agent.py:36-136](), [rlcard/agents/nfsp_agent.py:377-409](), [rlcard/agents/nfsp_agent.py:454-526]()

## Key Components in Detail

### NFSPAgent

The main class that implements the NFSP algorithm. It orchestrates the interaction between the RL agent (DQN) and the supervised learning component (AveragePolicyNetwork).

Key attributes:
- `_rl_agent`: The DQN agent for reinforcement learning
- `policy_network`: The neural network for supervised learning
- `_reservoir_buffer`: Buffer for storing state-action pairs for SL training
- `_mode`: Current mode (best_response or average_policy)
- `_anticipatory_param`: Probability of using best_response vs average_policy

Key methods:
- `step(state)`: Selects action during training based on current mode
- `eval_step(state)`: Selects action during evaluation
- `feed(ts)`: Feeds transition to RL agent and trains SL component
- `train_sl()`: Trains the average policy network
- `sample_episode_policy()`: Samples which policy to use for the current episode

Sources: [rlcard/agents/nfsp_agent.py:36-136](), [rlcard/agents/nfsp_agent.py:156-190]()

### AveragePolicyNetwork

A neural network that predicts action probabilities representing the average policy.

Key attributes:
- `mlp`: Multi-layer perceptron neural network
- `num_actions`: Number of possible actions
- `state_shape`: Shape of the input state

Key methods:
- `forward(s)`: Predicts log action probabilities for a given state

Sources: [rlcard/agents/nfsp_agent.py:377-452]()

### ReservoirBuffer

A specialized buffer that maintains a uniform random sample of a stream of data. This is used to store state-action pairs for training the average policy.

Key attributes:
- `_data`: List of stored elements
- `_add_calls`: Number of times add was called
- `_reservoir_buffer_capacity`: Maximum capacity of the buffer

Key methods:
- `add(element)`: Adds an element to the buffer using reservoir sampling
- `sample(num_samples)`: Samples elements uniformly from the buffer
- `clear()`: Clears the buffer

Sources: [rlcard/agents/nfsp_agent.py:454-526]()

## Training Process

The NFSP training process involves alternating between reinforcement learning (via DQN) and supervised learning. Here's the flow of data during training:

```mermaid
sequenceDiagram
    participant Env as Environment
    participant NFSP as NFSPAgent
    participant DQN as DQN Agent
    participant SL as Average Policy Network
    participant RB as Reservoir Buffer
    
    Note over NFSP: Start of episode
    NFSP->>NFSP: sample_episode_policy()
    Note over NFSP: Selects mode (best_response or average_policy)
    
    loop For each step in episode
        Env->>NFSP: state
        
        alt mode = best_response
            NFSP->>DQN: step(state)
            DQN-->>NFSP: action
            NFSP->>RB: add(state, action_probs)
            Note over RB: Stores state-action pair for SL training
        else mode = average_policy
            NFSP->>SL: _act(state)
            SL-->>NFSP: action_probs
            Note over NFSP: Selects action based on probabilities
        end
        
        NFSP-->>Env: action
        Env->>NFSP: next_state, reward, done
        NFSP->>DQN: feed(transition)
        Note over DQN: Trains DQN periodically
        
        Note over NFSP: Every train_every steps
        NFSP->>SL: train_sl()
        SL->>RB: sample(batch_size)
        RB-->>SL: state-action pairs
        Note over SL: Updates average policy network
    end
```

Sources: [rlcard/agents/nfsp_agent.py:155-165](), [rlcard/agents/nfsp_agent.py:167-190](), [rlcard/agents/nfsp_agent.py:256-300]()

## Key Parameters

The NFSP agent has numerous parameters that control its behavior:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `anticipatory_param` | Probability of using best_response policy | 0.1 |
| `hidden_layers_sizes` | Hidden layer sizes for average policy network | - |
| `reservoir_buffer_capacity` | Capacity of the reservoir buffer | 20000 |
| `batch_size` | Batch size for SL training | 256 |
| `min_buffer_size_to_learn` | Minimum buffer size before SL training starts | 100 |
| `train_every` | Train SL component every X steps | 1 |
| `sl_learning_rate` | Learning rate for SL component | 0.005 |
| `evaluate_with` | Policy to use during evaluation (average_policy or best_response) | average_policy |

Additionally, there are multiple parameters for the internal DQN agent, prefixed with `q_` (such as `q_replay_memory_size`, `q_epsilon_start`, etc.).

Sources: [rlcard/agents/nfsp_agent.py:44-68]()

## Mode Comparison

The NFSP agent operates in two different modes, which are selected probabilistically for each episode:

| Mode | Probability | Policy Used | Purpose |
|------|------------|-------------|---------|
| `best_response` | `anticipatory_param` | RL (DQN) | Learns best response to current mixture of opponent strategies |
| `average_policy` | 1 - `anticipatory_param` | SL (AveragePolicyNetwork) | Approximates the average of historical best responses |

During evaluation, the mode can be fixed to either best_response or average_policy using the `evaluate_with` parameter.

Sources: [rlcard/agents/nfsp_agent.py:191-222](), [rlcard/agents/nfsp_agent.py:215-212]()

## Usage Example

Here's how to create and use an NFSP agent in RLCard:

```python
# Create NFSP agent
agent = NFSPAgent(
    num_actions=env.num_actions,
    state_shape=env.state_shape[0],
    hidden_layers_sizes=[64,64],  # For average policy network
    q_mlp_layers=[64,64],         # For DQN network
    device=device
)

# Set the agent in the environment
env.set_agents([agent, RandomAgent(num_actions=env.num_actions)])

# Training loop
for episode in range(num_episodes):
    # Sample which policy to use for this episode
    agent.sample_episode_policy()
    
    # Run one episode
    trajectories, payoffs = env.run(is_training=True)
    
    # Reorganize the data
    trajectories = reorganize(trajectories, payoffs)
    
    # Feed transitions to the agent
    for ts in trajectories[0]:
        agent.feed(ts)
```

Sources: [examples/run_rl.py:50-86]()

## Implementation Notes

1. The RLCard implementation differs slightly from the original NFSP paper in that it minimizes cross-entropy with respect to stored action probabilities rather than realized actions.
2. The average policy network outputs log probabilities, which are then converted to actual probabilities when needed.
3. The reservoir buffer ensures that we maintain a uniform sample of the agent's experiences, which is essential for the supervised learning component to learn the average policy correctly.

Sources: [rlcard/agents/nfsp_agent.py:36-42](), [rlcard/agents/nfsp_agent.py:410-421](), [rlcard/agents/nfsp_agent.py:460-461]()

## Checkpoint Management

The NFSP agent supports saving and loading checkpoints, which allows for interrupting and resuming training. This functionality is implemented through:

- `checkpoint_attributes()`: Returns a dictionary of all attributes needed to restore the agent
- `from_checkpoint(checkpoint)`: Class method to restore an agent from a checkpoint
- `save_checkpoint(path, filename)`: Saves the agent's state to a file

Sources: [rlcard/agents/nfsp_agent.py:306-374]()

---

# Page: CFR Agent

# CFR Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [rlcard/agents/cfr_agent.py](rlcard/agents/cfr_agent.py)
- [tests/__init__.py](tests/__init__.py)
- [tests/agents/test_cfr.py](tests/agents/test_cfr.py)

</details>



## Purpose and Scope

This document details the Counterfactual Regret Minimization (CFR) Agent implementation in the RLCard framework. The CFR algorithm is specifically designed for solving imperfect information games by minimizing regret through iterative self-play. This page covers the agent's architecture, algorithm details, and usage. For information about other reinforcement learning agents in RLCard, see [Reinforcement Learning Agents](#4) or specific implementations like [DQN Agent](#4.1) and [NFSP Agent](#4.2).

## Overview

The CFR Agent implements the Counterfactual Regret Minimization algorithm with chance sampling. CFR is a popular self-play algorithm for approximating Nash equilibrium in imperfect information games such as poker. Unlike deep reinforcement learning methods that use neural networks, CFR is a tabular method that directly computes strategies based on regret minimization.

Sources: [rlcard/agents/cfr_agent.py:9-11]()

## Algorithm Fundamentals

Counterfactual Regret Minimization works by:

1. Iteratively exploring the game tree through self-play
2. Computing counterfactual regrets at each decision point
3. Updating policy based on accumulated regrets
4. Tracking average policy across iterations, which converges to Nash equilibrium

The "counterfactual" aspect refers to calculating how much better a player could have done by choosing a different action at a given state, weighted by the probability of reaching that state.

### CFR Key Concepts

```mermaid
flowchart TD
    subgraph "CFR Algorithm"
        A["Initialize Regrets & Policies"] --> B["Self-Play Training"]
        B --> C["Traverse Game Tree"]
        C --> D["Compute Counterfactual Values"]
        D --> E["Update Regrets"]
        E --> F["Update Policy via Regret Matching"]
        F --> G["Update Average Policy"]
        G --> B
    end
```

Sources: [rlcard/agents/cfr_agent.py:32-44](), [rlcard/agents/cfr_agent.py:46-98](), [rlcard/agents/cfr_agent.py:100-104]()

## Agent Architecture

The CFR Agent maintains three primary data structures:

1. **Current Policy**: Strategy used during tree traversal
2. **Average Policy**: Strategy that converges to Nash equilibrium, used for actual play
3. **Regrets**: Accumulated regret values for each state-action pair

```mermaid
classDiagram
    class CFRAgent {
        +policy: defaultdict
        +average_policy: defaultdict
        +regrets: defaultdict
        +iteration: int
        +train()
        +traverse_tree(probs, player_id)
        +update_policy()
        +regret_matching(obs)
        +action_probs(obs, legal_actions, policy)
        +eval_step(state)
        +get_state(player_id)
        +save()
        +load()
    }
```

Sources: [rlcard/agents/cfr_agent.py:9-29]()

## Implementation Details

### Data Structures

The CFR Agent uses the following key data structures:

| Structure | Type | Purpose |
|-----------|------|---------|
| `policy` | defaultdict(list) | Current strategy profile (maps observations to action probabilities) |
| `average_policy` | defaultdict(np.array) | Average strategy across iterations (converges to equilibrium) |
| `regrets` | defaultdict(np.array) | Accumulated regrets for each state-action pair |

Sources: [rlcard/agents/cfr_agent.py:23-28]()

### Training Process

The training process consists of:

```mermaid
sequenceDiagram
    participant Agent as "CFRAgent"
    participant Env as "Environment"
    participant TreeTraversal as "Tree Traversal"
    participant Policy as "Policy Update"
    
    Agent->>Agent: train()
    loop For each player
        Agent->>Env: reset()
        Agent->>TreeTraversal: traverse_tree()
        loop Until game over
            TreeTraversal->>Env: step(action)
            Env-->>TreeTraversal: next_state
            TreeTraversal->>TreeTraversal: compute regrets
        end
    end
    Agent->>Policy: update_policy()
    Policy->>Agent: updated strategy
```

Sources: [rlcard/agents/cfr_agent.py:32-44]()

### Tree Traversal

The core of the CFR algorithm is the tree traversal method, which:

1. Recursively explores the game tree
2. Computes utilities for each action
3. Calculates counterfactual regrets
4. Updates the average policy

The traversal uses reach probabilities to properly weight the contribution of each state to the overall strategy.

Sources: [rlcard/agents/cfr_agent.py:46-98]()

### Regret Matching

Regret matching converts accumulated regrets into a probability distribution over actions:

```mermaid
flowchart LR
    A["Accumulated Regrets"] --> B["Keep Only Positive Regrets"]
    B --> C["Normalize to Create Probability Distribution"]
    C --> D["Use Uniform Distribution if All Regrets ≤ 0"]
```

Sources: [rlcard/agents/cfr_agent.py:106-122]()

## Code Implementation

### Initialization

The `CFRAgent` constructor initializes the policy, average policy, and regrets as empty collections:

```python
def __init__(self, env, model_path='./cfr_model'):
    self.use_raw = False
    self.env = env
    self.model_path = model_path
    
    # A policy is a dict state_str -> action probabilities
    self.policy = collections.defaultdict(list)
    self.average_policy = collections.defaultdict(np.array)
    
    # Regret is a dict state_str -> action regrets
    self.regrets = collections.defaultdict(np.array)
    
    self.iteration = 0
```

Sources: [rlcard/agents/cfr_agent.py:13-30]()

### Training Method

The training method performs one iteration of CFR by computing regrets for each player and updating the policy:

```python
def train(self):
    self.iteration += 1
    # Compute counterfactual regret for each player
    for player_id in range(self.env.num_players):
        self.env.reset()
        probs = np.ones(self.env.num_players)
        self.traverse_tree(probs, player_id)
    
    # Update policy based on regrets
    self.update_policy()
```

Sources: [rlcard/agents/cfr_agent.py:32-44]()

### Decision Making

During actual play, the CFR Agent uses the average policy to make decisions:

```python
def eval_step(self, state):
    probs = self.action_probs(
        state['obs'].tostring(), 
        list(state['legal_actions'].keys()), 
        self.average_policy
    )
    action = np.random.choice(len(probs), p=probs)
    
    # Additional info for analysis
    info = {}
    info['probs'] = {
        state['raw_legal_actions'][i]: 
        float(probs[list(state['legal_actions'].keys())[i]]) 
        for i in range(len(state['legal_actions']))
    }
    
    return action, info
```

Sources: [rlcard/agents/cfr_agent.py:146-162]()

## Usage Example

To use the CFR Agent in RLCard:

1. Create an environment with `allow_step_back=True` (required for tree traversal)
2. Initialize the CFR Agent with the environment
3. Train the agent for a number of iterations
4. Use the agent for evaluation

```python
# Create environment
env = rlcard.make('leduc-holdem', config={'allow_step_back': True})

# Initialize agent
agent = CFRAgent(env, model_path='path/to/save/model')

# Train
for _ in range(10000):
    agent.train()

# Save the trained agent
agent.save()

# Use for evaluation
env.set_agents([agent])
trajectories, payoffs = env.run(is_training=False)
```

Sources: [tests/agents/test_cfr.py:11-19]()

## Saving and Loading

The CFR Agent can save and load its policy, average policy, regrets, and iteration count:

```mermaid
flowchart TD
    subgraph "save()"
        S1["Create Model Directory"] --> S2["Save Policy"]
        S2 --> S3["Save Average Policy"]
        S3 --> S4["Save Regrets"]
        S4 --> S5["Save Iteration"]
    end
    
    subgraph "load()"
        L1["Check Model Exists"] --> L2["Load Policy"]
        L2 --> L3["Load Average Policy"] 
        L3 --> L4["Load Regrets"]
        L4 --> L5["Load Iteration"]
    end
```

Sources: [rlcard/agents/cfr_agent.py:178-220]()

## Advantages and Limitations

### Advantages
- Guaranteed to converge to Nash equilibrium in two-player zero-sum games
- No hyperparameters to tune (unlike deep RL methods)
- Memory efficient for small to medium-sized games
- Works well with perfect recall games

### Limitations
- Memory usage grows with the size of the game tree
- Not practical for games with large state spaces
- Can be computationally expensive for complex games
- Limited to tabular representations (not using function approximation)

## Relationship to Other Components

The CFR Agent interfaces with RLCard's environment system and follows the standard agent interface:

```mermaid
flowchart TD
    subgraph "RLCard Framework"
        Env["Environment"]
        CFR["CFRAgent"]
        Game["Game Logic"]
        
        Env <--"state observations"--> CFR
        CFR --"actions"--> Env
        Env <--"state transitions"--> Game
    end
    
    subgraph "CFR Internals"
        Policy["Current Policy"]
        AvgPolicy["Average Policy"]
        Regrets["Accumulated Regrets"]
        
        Policy <-- "updates" --> Regrets
        Regrets -- "regret matching" --> Policy
        Policy -- "averaging" --> AvgPolicy
    end
    
    CFR --- CFR_Internals
```

Sources: [rlcard/agents/cfr_agent.py]()

## Conclusion

The CFR Agent provides a classic algorithm for solving imperfect information games in RLCard. While it has limitations with large state spaces, it offers a theoretically sound approach to finding Nash equilibrium strategies, particularly for smaller games like Leduc Hold'em.

---

# Page: Rule-based Agents

# Rule-based Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlcard/agents/__init__.py](rlcard/agents/__init__.py)
- [rlcard/models/__init__.py](rlcard/models/__init__.py)
- [rlcard/models/leducholdem_rule_models.py](rlcard/models/leducholdem_rule_models.py)
- [rlcard/models/limitholdem_rule_models.py](rlcard/models/limitholdem_rule_models.py)
- [rlcard/models/pretrained/leduc_holdem_cfr/average_policy.pkl](rlcard/models/pretrained/leduc_holdem_cfr/average_policy.pkl)
- [rlcard/models/pretrained/leduc_holdem_cfr/iteration.pkl](rlcard/models/pretrained/leduc_holdem_cfr/iteration.pkl)
- [rlcard/models/pretrained/leduc_holdem_cfr/policy.pkl](rlcard/models/pretrained/leduc_holdem_cfr/policy.pkl)
- [rlcard/models/pretrained/leduc_holdem_cfr/regrets.pkl](rlcard/models/pretrained/leduc_holdem_cfr/regrets.pkl)
- [rlcard/models/pretrained_models.py](rlcard/models/pretrained_models.py)
- [rlcard/utils/seeding.py](rlcard/utils/seeding.py)
- [tests/models/test_models.py](tests/models/test_models.py)

</details>



## Purpose and Overview

This document details the rule-based agents available within the RLCard framework. Rule-based agents implement predefined, heuristic game strategies rather than using learning-based approaches. Unlike learning agents covered in other sections (such as [DQN Agent](#4.1), [NFSP Agent](#4.2), and [CFR Agent](#4.3)), rule-based agents follow fixed decision patterns based on domain knowledge of specific card games.

## Architecture of Rule-based Agents

Rule-based agents in RLCard follow a common architectural pattern that integrates with the framework's environment system.

```mermaid
classDiagram
    class Model {
        +agents
        +use_raw
    }
    class RuleModel {
        -rule_agents: List
        +agents(): List
        +use_raw(): Boolean
    }
    class RuleAgent {
        +use_raw: Boolean
        +step(state): action
        +eval_step(state): action, probs
    }
    class Environment {
        +game
        +run()
        +step()
    }

    Model <|-- RuleModel
    RuleModel *-- RuleAgent : contains
    Environment --> RuleModel : uses
    note for RuleAgent "Implements game-specific\nrule-based strategy logic"
```

Sources: [rlcard/models/limitholdem_rule_models.py](). [rlcard/models/leducholdem_rule_models.py](). [rlcard/models/__init__.py]().

### Key Components

1. **Rule Agent**: Implements the logic for making decisions based on fixed rules
   - Uses raw game states (`use_raw = True`)
   - Implements `step(state)` method that returns an action based on game-specific heuristics
   - Provides `eval_step(state)` method for evaluation

2. **Rule Model**: Wraps one or more rule agents
   - Inherits from the base `Model` class
   - Creates and manages rule agents
   - Provides agents through the `agents` property

## Rule-based Agent Decision Flow

The following diagram illustrates how a rule-based agent processes game state information to select actions:

```mermaid
flowchart TD
    A["Game State"] --> B["Rule Agent step() Method"]
    B --> C["Extract Raw Information"]
    C --> D["Apply Game-Specific Rules"]
    D --> E{Decision Logic}
    E -->|Condition 1| F["Action 1 (e.g., raise)"]
    E -->|Condition 2| G["Action 2 (e.g., call)"]
    E -->|Condition 3| H["Action 3 (e.g., fold)"]
    E -->|Default| I["Default Action"]
    F --> J["Check if Legal"]
    G --> J
    H --> J
    I --> J
    J -->|Legal| K["Return Action"]
    J -->|Not Legal| L["Return Fallback Action"]
```

Sources: [rlcard/models/limitholdem_rule_models.py:14-106](). [rlcard/models/leducholdem_rule_models.py:13-88]().

## Available Rule-based Agents

The following table summarizes the rule-based agents available in RLCard:

| Game | Model ID | Agent Class | Description |
|------|----------|-------------|-------------|
| Leduc Hold'em | leduc-holdem-rule-v1 | LeducHoldemRuleAgentV1 | Simple agent that prioritizes raising and calling |
| Leduc Hold'em | leduc-holdem-rule-v2 | LeducHoldemRuleAgentV2 | More sophisticated agent that considers hand value |
| Limit Hold'em | limit-holdem-rule-v1 | LimitholdemRuleAgentV1 | Agent that follows basic poker strategy heuristics |
| Doudizhu | doudizhu-rule-v1 | DouDizhuRuleAgentV1 | Agent for the Chinese card game Doudizhu |
| Gin Rummy | gin-rummy-novice-rule | GinRummyNoviceRuleModel | Novice-level rule-based agent for Gin Rummy |
| UNO | uno-rule-v1 | UNORuleModelV1 | Rule-based agent for UNO card game |

Sources: [rlcard/models/__init__.py:5-31](). [tests/models/test_models.py:17-114]().

## Implementation Details

### Agent Structure

Rule-based agents follow a common structure with these key components:

1. **Initialization**: Setting `use_raw = True` to work with human-readable states
2. **Step Method**: The core decision-making logic that processes the game state
3. **Evaluation Method**: Usually identical to the step method for rule-based agents

Example implementation pattern for a rule-based agent:

```mermaid
classDiagram
    class GameRuleAgent {
        +use_raw: Boolean
        +step(state): action
        +eval_step(state): action, probs
    }
    
    class GameRuleModel {
        -rule_agents: List[GameRuleAgent]
        +agents(): List
    }
    
    GameRuleModel *-- GameRuleAgent : contains
```

Sources: [rlcard/models/leducholdem_rule_models.py:6-93](). [rlcard/models/limitholdem_rule_models.py:6-111]().

### Example: Leduc Hold'em Rule Agents

The framework provides two versions of rule-based agents for Leduc Hold'em:

#### LeducHoldemRuleAgentV1

A simple rule-based agent that follows an aggressive strategy:
- Prioritizes raising when possible
- Calls when raising is not available
- Checks when possible
- Folds only as a last resort

```mermaid
flowchart TD
    A["Game State"] --> B["Extract Legal Actions"]
    B --> C{Decision Making}
    C -->|"'raise' in legal_actions"| D["Return 'raise'"]
    C -->|"'call' in legal_actions"| E["Return 'call'"]
    C -->|"'check' in legal_actions"| F["Return 'check'"]
    C -->|"otherwise"| G["Return 'fold'"]
```

Sources: [rlcard/models/leducholdem_rule_models.py:6-35]().

#### LeducHoldemRuleAgentV2

A more sophisticated agent that considers the card values:
- Raises with high cards (K)
- Checks with medium cards (Q)
- Folds with low cards (J)
- Raises when the public card matches hand card
- Includes fallback logic when preferred action is not legal

Sources: [rlcard/models/leducholdem_rule_models.py:37-93]().

### Example: Limit Hold'em Rule Agent

The `LimitholdemRuleAgentV1` implements a basic poker strategy with the following heuristics:

1. **Pre-flop decisions**:
   - Raise with pairs
   - Raise with strong high cards (A-K, A-Q, etc.)
   - Raise with suited aces (A9s, A8s, etc.)
   - Raise with connected high cards (KQ, KJ, QJ, JT)
   - Fold otherwise

2. **Post-flop decisions**:
   - Raise when holding a pair that matches a card on the board
   - Raise with strong high cards that connect with the board
   - Raise with potential flush draws
   - Call or check in marginal situations
   - Fold with weak hands

Sources: [rlcard/models/limitholdem_rule_models.py:6-106]().

## Usage of Rule-based Agents

### Loading and Using Rule-based Models

Rule-based models can be loaded using the `rlcard.models.load` function:

```python
import rlcard
from rlcard.models import load

# Create the environment
env = rlcard.make('leduc-holdem')

# Load the rule-based model
model = load('leduc-holdem-rule-v1')

# Set the agents
env.set_agents([model.agents[0], model.agents[1]])

# Start a game
trajectories, payoffs = env.run(is_training=False)
```

Sources: [rlcard/models/__init__.py:3-31]().

### Registration System

Rule-based models are registered in the RLCard model registry, making them available through the `load` function:

```mermaid
flowchart TD
    A["rlcard.models.load('model_id')"] --> B["Model Registry"]
    B --> C{"Registered Models"}
    C -->|"leduc-holdem-rule-v1"| D["LeducHoldemRuleModelV1"]
    C -->|"leduc-holdem-rule-v2"| E["LeducHoldemRuleModelV2"]
    C -->|"limit-holdem-rule-v1"| F["LimitholdemRuleModelV1"]
    C -->|"doudizhu-rule-v1"| G["DouDizhuRuleModelV1"]
    C -->|"gin-rummy-novice-rule"| H["GinRummyNoviceRuleModel"]
    C -->|"uno-rule-v1"| I["UNORuleModelV1"]
```

Sources: [rlcard/models/__init__.py:5-31]().

## Advantages and Limitations

### Advantages of Rule-based Agents

1. **No Training Required**: Can be used immediately without training
2. **Deterministic Behavior**: Consistent, predictable performance
3. **Domain Knowledge**: Incorporates expert knowledge of game strategies
4. **Baseline Performance**: Useful as baselines for evaluating learning-based agents

### Limitations

1. **Fixed Strategy**: Cannot adapt to opponents or novel situations
2. **Game-Specific**: Each agent is custom-designed for a particular game
3. **Strategy Ceiling**: Performance is limited by the quality of the predefined rules
4. **Development Effort**: Requires manual implementation of game strategies

## Summary

Rule-based agents provide ready-to-use baseline opponents in the RLCard framework. They implement fixed strategies based on domain knowledge of specific card games and serve as useful tools for testing and evaluation. While they lack the adaptability of learning-based agents, they offer consistent performance without requiring training.

---

# Page: Random Agent

# Random Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlcard/agents/random_agent.py](rlcard/agents/random_agent.py)

</details>



## Purpose and Scope

This document details the Random Agent implementation in the RLCard framework. The Random Agent is a baseline agent that selects actions uniformly at random from available legal actions. It is primarily used for:

- Benchmarking other agent algorithms
- Setting up baseline performances
- Running quick examples and tests
- Providing exploration in some multi-agent scenarios

For more sophisticated reinforcement learning agents, see [DQN Agent](#4.1), [NFSP Agent](#4.2), or [CFR Agent](#4.3). For gameplay strategies that follow specific rules, see [Rule-based Agents](#4.4).

## Implementation Overview

The Random Agent is implemented as a simple class that provides random action selection without any learning capabilities.

```mermaid
classDiagram
    class RandomAgent {
        +bool use_raw
        +int num_actions
        +__init__(num_actions)
        +static step(state)
        +eval_step(state)
    }
```

**Key characteristics:**
- Simplest agent implementation in RLCard
- Makes decisions by uniformly sampling from legal actions
- Requires no training or optimization
- Can be used with any environment

Sources: [rlcard/agents/random_agent.py:4-47]()

## Random Agent in the Agent Ecosystem

```mermaid
graph TD
    subgraph "RLCard Agent Ecosystem"
        Agent["Agent Interface"] --> LearningAgents["Learning Agents"]
        Agent --> NonLearningAgents["Non-Learning Agents"]
        
        LearningAgents --> DQN["DQN Agent"]
        LearningAgents --> NFSP["NFSP Agent"]
        LearningAgents --> CFR["CFR Agent"]
        
        NonLearningAgents --> Random["Random Agent"]
        NonLearningAgents --> RuleBased["Rule-based Agents"]
    end
    
    subgraph "Random Agent Details"
        Random --> RandomInit["Initialize with action space size"]
        Random --> RandomStep["step(): Select random action"]
        Random --> RandomEval["eval_step(): Action with probabilities"]
    end
```

Sources: [rlcard/agents/random_agent.py:4-47]()

## Implementation Details

### Class Definition

The `RandomAgent` class is defined in `rlcard/agents/random_agent.py`:

```python
class RandomAgent(object):
    ''' A random agent. Random agents is for running toy examples on the card games
    '''
```

Sources: [rlcard/agents/random_agent.py:4-6]()

### Initialization

The Random Agent is initialized with the size of the action space:

```python
def __init__(self, num_actions):
    ''' Initilize the random agent

    Args:
        num_actions (int): The size of the ouput action space
    '''
    self.use_raw = False
    self.num_actions = num_actions
```

Key initialization parameters:
- `num_actions`: The total number of possible actions in the action space
- `use_raw`: Set to `False`, indicating the agent works with encoded actions rather than raw game actions

Sources: [rlcard/agents/random_agent.py:8-15]()

### Action Selection

The Random Agent provides two methods for action selection:

#### Step Method

Used during training or regular gameplay:

```python
@staticmethod
def step(state):
    ''' Predict the action given the curent state in gerenerating training data.

    Args:
        state (dict): An dictionary that represents the current state

    Returns:
        action (int): The action predicted (randomly chosen) by the random agent
    '''
    return np.random.choice(list(state['legal_actions'].keys()))
```

This method:
- Takes the current game state as input
- Randomly selects one action from the legal actions
- Returns the selected action

Sources: [rlcard/agents/random_agent.py:17-27]()

#### Evaluation Step Method

Used during evaluation:

```python
def eval_step(self, state):
    ''' Predict the action given the current state for evaluation.
        Since the random agents are not trained. This function is equivalent to step function

    Args:
        state (dict): An dictionary that represents the current state

    Returns:
        action (int): The action predicted (randomly chosen) by the random agent
        probs (list): The list of action probabilities
    '''
    probs = [0 for _ in range(self.num_actions)]
    for i in state['legal_actions']:
        probs[i] = 1/len(state['legal_actions'])

    info = {}
    info['probs'] = {state['raw_legal_actions'][i]: probs[list(state['legal_actions'].keys())[i]] for i in range(len(state['legal_actions']))}

    return self.step(state), info
```

This method:
- Takes the current game state as input
- Creates a probability distribution with equal probabilities for all legal actions
- Calls the `step` method to select a random action
- Returns both the selected action and the probability information

Sources: [rlcard/agents/random_agent.py:29-47]()

## Decision Process Flow

```mermaid
flowchart TD
    Start["Agent receives state"] --> CheckLegal["Identify legal actions\nfrom state['legal_actions']"]
    
    subgraph "Random Agent Decision Process"
        CheckLegal --> UniformDistribution["Create uniform probability\ndistribution over legal actions"]
        UniformDistribution --> SampleAction["Sample one action\nusing np.random.choice()"]
        
        subgraph "eval_step only"
            UniformDistribution --> RecordProbs["Record probabilities\nfor each legal action"]
            RecordProbs --> ReturnInfo["Package probabilities\ninto info dictionary"]
        end
    end
    
    SampleAction --> ReturnAction["Return selected action"]
    ReturnInfo --> ReturnBoth["Return action and info"]
    
    ReturnAction --> NextStep["Environment processes action"]
    ReturnBoth --> NextStep
```

Sources: [rlcard/agents/random_agent.py:17-47]()

## Usage Example

Here's a simple example of how to create and use a Random Agent with an RLCard environment:

```python
# Import the necessary modules
import rlcard
from rlcard.agents.random_agent import RandomAgent

# Create a Blackjack environment
env = rlcard.make('blackjack')

# Initialize a Random Agent
random_agent = RandomAgent(num_actions=env.num_actions)

# Set the agent for the environment
env.set_agents([random_agent])

# Start a new episode
state, _ = env.reset()

# Agent takes actions until the game is over
while not env.is_over():
    action, _ = random_agent.eval_step(state)
    state, _, _ = env.step(action)

# Get payoffs
payoffs = env.get_payoffs()
```

## State and Action Interface

The Random Agent interacts with environments through a standardized state dictionary:

| State Dictionary Key | Description |
|----------------------|-------------|
| `'legal_actions'`    | Dictionary mapping legal action IDs to their indices |
| `'raw_legal_actions'`| List of raw action representations (e.g., card objects) |

The agent outputs:
- From `step()`: An action ID
- From `eval_step()`: An action ID and an info dictionary containing action probabilities

## Performance Characteristics

The Random Agent has these characteristics:

- **Time complexity**: O(1) for action selection
- **Space complexity**: O(A) where A is the number of actions (for storing probabilities)
- **Expected performance**: Baseline level - typically worse than any learned policy
- **Use case**: Benchmarking, testing, and providing randomized opposition

## Limitations

- Does not learn or improve over time
- Makes no use of the state information beyond legal actions
- Cannot exploit opponent weaknesses
- Provides no strategic gameplay

Sources: [rlcard/agents/random_agent.py:4-47]()

---

# Page: Utilities and Tools

# Utilities and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlcard/games/limitholdem/game.py](rlcard/games/limitholdem/game.py)
- [rlcard/games/limitholdem/round.py](rlcard/games/limitholdem/round.py)
- [rlcard/games/mahjong/round.py](rlcard/games/mahjong/round.py)
- [rlcard/utils/__init__.py](rlcard/utils/__init__.py)
- [rlcard/utils/logger.py](rlcard/utils/logger.py)
- [rlcard/utils/utils.py](rlcard/utils/utils.py)
- [tests/games/test_doudizhu_game.py](tests/games/test_doudizhu_game.py)
- [tests/utils/test_utils.py](tests/utils/test_utils.py)

</details>



The RLCard framework provides a collection of utility functions and tools designed to facilitate card game reinforcement learning research. This page documents the core utilities in the framework, including card handling, random number generation, logging, evaluation, and visualization tools.

## Overview of Utilities

RLCard's utility modules provide essential functions that support the main components of the framework. These utilities handle common operations like card manipulation, trajectory processing, and experiment tracking.

```mermaid
graph TD
    subgraph "RLCard Utilities"
        direction TB
        utils["utils.py"]
        logger["logger.py"]
        seeding["seeding.py"]
        pettingzoo["pettingzoo_utils.py"]
    end

    subgraph "Card Utilities"
        direction TB
        deck["init_standard_deck()"]
        deck54["init_54_deck()"]
        rank["rank2int()"]
        elegant["elegent_form()"]
        printCard["print_card()"]
    end

    subgraph "RL Utilities"
        direction TB
        reorganize["reorganize()"]
        remove["remove_illegal()"]
        tournament["tournament()"]
        plot["plot_curve()"]
        setSeed["set_seed()"]
        getDevice["get_device()"]
    end

    subgraph "Logger Functions"
        direction TB
        logInit["__init__()"]
        log["log()"]
        logPerf["log_performance()"]
    end

    utils --> deck
    utils --> deck54
    utils --> rank
    utils --> elegant
    utils --> printCard
    utils --> reorganize
    utils --> remove
    utils --> tournament
    utils --> plot
    utils --> setSeed
    utils --> getDevice
    
    logger --> logInit
    logger --> log
    logger --> logPerf
```

Sources: [rlcard/utils/utils.py](), [rlcard/utils/logger.py](), [rlcard/utils/__init__.py]()

## Card Utilities

RLCard provides several functions for handling cards, which are fundamental to card game environments.

### Deck Initialization

Two functions are available for creating standard card decks:

- `init_standard_deck()`: Creates a standard 52-card deck
- `init_54_deck()`: Creates a 54-card deck (standard deck plus two jokers)

Both functions return a list of `Card` objects with appropriate suit and rank values.

```mermaid
flowchart LR
    subgraph "Deck Initialization"
        init["init_standard_deck()/init_54_deck()"] --> cards["List of Card objects"]
    end
    
    subgraph "Card Components"
        card["Card"] --> suit["suit (S, H, D, C, BJ, RJ)"]
        card --> rank["rank (A, 2-10, J, Q, K)"]
    end
    
    cards --> card
```

Sources: [rlcard/utils/utils.py:34-56]()

### Card Representation and Display

RLCard provides functions to convert and display cards in more readable formats:

- `rank2int(rank)`: Converts card ranks to integers (e.g., 'A' → 14, 'K' → 13)
- `elegent_form(card)`: Converts card strings to unicode representations (e.g., 'S10' → '♠10')
- `print_card(cards)`: Prints cards with ASCII art representation

Example output of `print_card()`:

```
┌─────────┐   ┌─────────┐
│A        │   │K        │
│         │   │         │
│         │   │         │
│    ♠    │   │    ♥    │
│         │   │         │
│         │   │         │
│        A│   │        K│
└─────────┘   └─────────┘
```

Sources: [rlcard/utils/utils.py:58-151]()

## Reinforcement Learning Utilities

### Trajectory Processing

The `reorganize()` function restructures trajectories to make them compatible with reinforcement learning algorithms:

```mermaid
flowchart LR
    subgraph "Trajectory Reorganization"
        raw["Raw Trajectories"] --> reorganize["reorganize()"] --> processed["RL-compatible Trajectories"]
    end
    
    subgraph "Processed Structure"
        state1["state_t"] --> action["action_t"]
        action --> reward["reward_t"]
        reward --> state2["state_t+1"]
        state2 --> done["done"]
    end
```

Sources: [rlcard/utils/utils.py:153-179]()

### Action Handling

The `remove_illegal()` function ensures that agent policy outputs respect the valid actions in a given state:

- Zeroes out probabilities for illegal actions
- Normalizes the remaining probabilities
- If all actions would be zeroed, assigns uniform probabilities to legal actions

Sources: [rlcard/utils/utils.py:181-198]()

### Agent Evaluation

The `tournament()` function provides a simple way to evaluate agent performance:

- Runs multiple games between agents in an environment
- Calculates average payoffs for each player
- Useful for comparing different agent strategies

```mermaid
flowchart TD
    subgraph "Agent Evaluation Process"
        init["Initialize tournament"] --> loop["Run multiple games"]
        loop --> collect["Collect payoffs"]
        collect --> average["Calculate average payoffs"]
        average --> result["Return results"]
    end
```

Sources: [rlcard/utils/utils.py:200-225]()

## Seed Setting and Reproducibility

The `set_seed()` function ensures reproducibility in experiments by setting random seeds for:

- NumPy's random number generator
- Python's built-in random module
- PyTorch's random generators (if PyTorch is installed)

This is crucial for scientific experiments where results need to be reproducible.

Sources: [rlcard/utils/utils.py:5-18]()

## Device Selection for PyTorch

For deep reinforcement learning agents, the `get_device()` function automatically selects the appropriate computing device:

- Checks for Apple MPS acceleration (for M1/M2 Macs)
- Checks for CUDA availability (for NVIDIA GPUs)
- Falls back to CPU if no accelerators are available

This simplifies code that needs to run on different hardware configurations.

Sources: [rlcard/utils/utils.py:20-32]()

## Logging Utilities

RLCard includes a `Logger` class that helps track and visualize training progress.

### Logger Architecture

```mermaid
classDiagram
    class Logger {
        +log_dir: string
        +txt_path: string
        +csv_path: string
        +fig_path: string
        +txt_file: File
        +csv_file: File
        +writer: CSVDictWriter
        +__init__(log_dir)
        +__enter__()
        +log(text)
        +log_performance(episode, reward)
        +__exit__(type, value, traceback)
    }
```

The Logger is designed as a context manager, making it easy to use with Python's `with` statement:

```python
with Logger('experiments/experiment_dqn') as logger:
    # Training loop
    for episode in range(num_episodes):
        # Run training
        # ...
        # Log performance periodically
        if episode % log_interval == 0:
            logger.log_performance(episode, reward)
```

Sources: [rlcard/utils/logger.py]()

### Performance Tracking and Visualization

The `log_performance()` method records performance metrics to a CSV file, which can then be visualized using the `plot_curve()` utility:

```mermaid
flowchart LR
    subgraph "Performance Tracking Flow"
        train["Training Loop"] --> logPerf["logger.log_performance()"]
        logPerf --> csv["performance.csv"]
        csv --> plot["plot_curve()"]
        plot --> figure["Performance Graph"]
    end
```

The resulting CSV file contains columns for episode numbers and rewards, which can be visualized as learning curves.

Sources: [rlcard/utils/utils.py:227-250](), [rlcard/utils/logger.py:41-52]()

## Utility Integration with Games

RLCard's utility functions are integrated throughout the game implementations. For example, the card utilities are used in game classes to handle card operations, while the tournament function is used to evaluate agent performance.

```mermaid
flowchart TD
    subgraph "Game Components"
        game["Game Class"] --> dealer["Dealer"]
        game --> judger["Judger"]
        game --> player["Player"]
        game --> round["Round"]
    end
    
    subgraph "Utility Integration"
        deck["init_standard_deck()"] --> dealer
        cardPrint["print_card()"] --> player
        rank2int["rank2int()"] --> judger
        set_seed["set_seed()"] --> game
    end
    
    subgraph "Evaluation"
        agents["Agents"] --> tournament["tournament()"]
        game --> tournament
        tournament --> performance["Performance Metrics"]
    end
```

Sources: [rlcard/games/limitholdem/game.py](), [rlcard/games/limitholdem/round.py](), [rlcard/games/mahjong/round.py]()

## Summary

The utilities and tools in RLCard provide essential functionality for:

1. Card handling and representation
2. Trajectory processing for reinforcement learning
3. Performance logging and visualization
4. Agent evaluation through tournaments
5. Ensuring reproducibility with seed setting
6. Hardware optimization for deep learning

These utilities form the foundation that enables the rest of the framework to operate efficiently and consistently across different card games and reinforcement learning algorithms.

---

# Page: Logger

# Logger

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlcard/games/mahjong/round.py](rlcard/games/mahjong/round.py)
- [rlcard/utils/__init__.py](rlcard/utils/__init__.py)
- [rlcard/utils/logger.py](rlcard/utils/logger.py)
- [tests/games/test_doudizhu_game.py](tests/games/test_doudizhu_game.py)
- [tests/utils/test_utils.py](tests/utils/test_utils.py)

</details>



The Logger utility in RLCard is a specialized tool for tracking and recording training progress during reinforcement learning experiments. It handles the creation and management of log files for both text logging and performance metrics, making it easier to monitor training results and analyze agent performance over time.

Sources: [rlcard/utils/logger.py:4-59](). [rlcard/utils/__init__.py:1-5]()

## Overview

The Logger class serves as a centralized logging system that:
- Creates and manages log files in a specified directory
- Records textual information during training
- Tracks performance metrics such as episode and reward values
- Provides a clean context management interface through Python's `with` statement

This utility is primarily designed for monitoring the training process of reinforcement learning agents in card game environments.

## Logger Class Structure

```mermaid
classDiagram
    class Logger {
        +str log_dir
        +str txt_path
        +str csv_path
        +str fig_path
        +file txt_file
        +file csv_file
        +csv.DictWriter writer
        +__init__(log_dir)
        +__enter__()
        +log(text)
        +log_performance(episode, reward)
        +__exit__(type, value, traceback)
    }
```

Sources: [rlcard/utils/logger.py:4-59]()

## File Structure

The Logger creates and manages three files in the specified log directory:

| File | Path | Purpose |
|------|------|---------|
| Text log | `log.txt` | Records general log messages and formatted performance outputs |
| CSV log | `performance.csv` | Stores episode and reward data in CSV format for easy plotting |
| Figure path | `fig.png` | Reserved for potential plot generation (not implemented in the core Logger) |

Sources: [rlcard/utils/logger.py:16-28]()

## Usage Flow

```mermaid
sequenceDiagram
    participant "Training Script" as TrainingScript
    participant "Logger" as Logger
    participant "File System" as FileSystem
    
    TrainingScript->>Logger: "Initialize with log_dir"
    Logger->>FileSystem: "Create log directory if needed"
    TrainingScript->>Logger: "Enter context (with statement)"
    Logger->>FileSystem: "Create log.txt and performance.csv"
    loop "Training Loop"
        TrainingScript->>Logger: "log(text)"
        Logger->>FileSystem: "Write to log.txt"
        TrainingScript->>Logger: "log_performance(episode, reward)"
        Logger->>FileSystem: "Write to performance.csv"
    end
    TrainingScript->>Logger: "Exit context"
    Logger->>FileSystem: "Close files"
```

Sources: [rlcard/utils/logger.py:16-59]()

## Methods

### Initialization

The Logger is initialized with a directory path where log files will be stored:

```python
logger = Logger(log_dir='experiments/experiment_1')
```

Sources: [rlcard/utils/logger.py:8-14]()

### Context Management

The Logger class implements `__enter__` and `__exit__` methods to support use with Python's `with` statement, ensuring proper resource management:

```python
with Logger(log_dir='experiments/experiment_1') as logger:
    # Use logger here
    # Files are automatically closed when exiting the block
```

This design automatically:
- Creates the log directory if it doesn't exist
- Opens and initializes log files
- Closes files when done, regardless of normal execution or exceptions

Sources: [rlcard/utils/logger.py:16-30](), [rlcard/utils/logger.py:54-59]()

### Logging Text

The `log()` method writes text to the log file and also prints it to the console:

```python
logger.log('Starting training with DQN agent')
```

Sources: [rlcard/utils/logger.py:32-39]()

### Logging Performance

The `log_performance()` method records training performance metrics at specific episodes:

```python
logger.log_performance(episode=100, reward=0.85)
```

This records the data in both:
- The CSV file for later analysis or plotting
- The text log with a formatted output showing episode and reward

```
----------------------------------------
  episode      |  100
  reward       |  0.85
----------------------------------------
```

Sources: [rlcard/utils/logger.py:41-52]()

## Integration with Training

```mermaid
graph TD
    subgraph "RLCard Training Environment"
        Env["Environment"]
        Agent["RL Agent"]
        Logger["Logger"]
        
        Agent -->|"Takes actions"| Env
        Env -->|"Provides states & rewards"| Agent
        Agent -->|"log_performance(episode, reward)"| Logger
        Env -->|"log(game info)"| Logger
    end
    
    subgraph "Log Directory"
        LogTxt["log.txt"]
        PerfCSV["performance.csv"]
    end
    
    Logger -->|"Writes"| LogTxt
    Logger -->|"Writes"| PerfCSV
```

During a typical training loop, the Logger can be used to:
1. Record general information about the training process
2. Track performance metrics across training episodes
3. Store results for later analysis or visualization

Sources: [rlcard/utils/logger.py:4-59]()

## Example Usage

Here's a basic example of how the Logger is typically used in a training script:

```python
import rlcard
from rlcard.utils import Logger

# Create environment
env = rlcard.make('blackjack')

# Create agent
agent = SomeAgent(...)

# Create logger
with Logger(log_dir='experiments/blackjack_training') as logger:
    # Training loop
    for episode in range(1000):
        # Run some training episodes
        reward = run_episodes(env, agent)
        
        # Log general information
        logger.log(f'Completed episode {episode}')
        
        # Log performance metrics
        if episode % 100 == 0:  # every 100 episodes
            logger.log_performance(episode, reward)
```

This creates a structured log directory with both human-readable text logs and machine-readable CSV data for tracking and analyzing the training process.

Sources: [rlcard/utils/logger.py:4-59]()

---

# Page: Card and Game Utilities

# Card and Game Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlcard/games/limitholdem/__init__.py](rlcard/games/limitholdem/__init__.py)
- [rlcard/games/limitholdem/dealer.py](rlcard/games/limitholdem/dealer.py)
- [rlcard/games/limitholdem/game.py](rlcard/games/limitholdem/game.py)
- [rlcard/games/limitholdem/judger.py](rlcard/games/limitholdem/judger.py)
- [rlcard/games/limitholdem/player.py](rlcard/games/limitholdem/player.py)
- [rlcard/games/limitholdem/round.py](rlcard/games/limitholdem/round.py)
- [rlcard/games/limitholdem/utils.py](rlcard/games/limitholdem/utils.py)
- [rlcard/utils/utils.py](rlcard/utils/utils.py)
- [tests/games/test_limitholdem_game.py](tests/games/test_limitholdem_game.py)
- [tests/games/test_nolimitholdem_judger.py](tests/games/test_nolimitholdem_judger.py)
- [tests/utils/test_holdem_utils.py](tests/utils/test_holdem_utils.py)

</details>



This page documents the utility functions and classes in the RLCard framework that facilitate card game representation, evaluation, and manipulation. These utilities provide essential functionality for implementing card games and supporting reinforcement learning algorithms.

## 1. Overview

The RLCard framework provides two main categories of utilities:

1. **General Card Utilities**: Functions for creating card decks, manipulating cards, and visualizing cards
2. **Game-Specific Utilities**: Specialized functions for specific card games (e.g., poker hand evaluation)

```mermaid
flowchart TD
    subgraph "Card and Game Utilities"
        CardUtils["Card Utilities"]
        GameUtils["Game Evaluation Utilities"]
        PokerUtils["Poker Hand Evaluation"]
    end
    
    CardUtils --> |"Creates"| Deck["Card Decks"]
    CardUtils --> |"Manipulates"| Cards["Card Objects"]
    CardUtils --> |"Displays"| Visual["Visual Representation"]
    
    GameUtils --> |"Evaluates"| Tournament["Tournament Results"]
    GameUtils --> |"Filters"| Actions["Legal Actions"]
    GameUtils --> |"Reorganizes"| Trajectories["RL Trajectories"]
    
    PokerUtils --> |"Evaluates"| Hands["Poker Hands"]
    PokerUtils --> |"Compares"| Winners["Hand Winners"]
```

Sources: [rlcard/utils/utils.py:1-251](), [rlcard/games/limitholdem/utils.py:1-614]()

## 2. Card Representation and Manipulation

### 2.1 Card Class

The base `Card` class is used to represent playing cards throughout the framework. A card has two main attributes:
- `suit`: The suit of the card (e.g., 'S' for Spades, 'H' for Hearts)
- `rank`: The rank of the card (e.g., 'A' for Ace, 'K' for King)

### 2.2 Deck Initialization

RLCard provides utility functions to create standard decks of cards:

```mermaid
classDiagram
    class init_standard_deck {
        +Creates standard 52-card deck
        +Returns list of Card objects
    }
    
    class init_54_deck {
        +Creates 54-card deck (52 + 2 jokers)
        +Returns list of Card objects
    }
    
    class Card {
        +suit: String
        +rank: String
        +get_index()
    }
    
    init_standard_deck --> Card : creates
    init_54_deck --> Card : creates
```

- `init_standard_deck()`: Creates a standard 52-card deck (4 suits × 13 ranks)
- `init_54_deck()`: Creates a 54-card deck (standard 52 cards + 2 jokers)

Example usage:
```python
from rlcard.utils.utils import init_standard_deck

# Create a standard deck
deck = init_standard_deck()
```

Sources: [rlcard/utils/utils.py:34-56](), [rlcard/games/limitholdem/dealer.py:1-22]()

### 2.3 Card Conversion Utilities

The framework provides utilities for converting between different card representations:

- `rank2int(rank)`: Converts a card rank to an integer for comparison purposes
  - Ace = 14, King = 13, Queen = 12, Jack = 11, etc.
  - Returns -1 for empty strings and None for invalid ranks

Sources: [rlcard/utils/utils.py:58-88]()

## 3. Visual Card Utilities

### 3.1 Elegant Card Representation

The `elegent_form(card)` function converts cards to a more readable format using Unicode suit symbols:

| Suit Code | Unicode Symbol |
|-----------|---------------|
| 'S' or 's'| ♠ (Spades)    |
| 'H' or 'h'| ♥ (Hearts)    |
| 'D' or 'd'| ♦ (Diamonds)  |
| 'C' or 'c'| ♣ (Clubs)     |

### 3.2 Card Printing

The `print_card(cards)` function provides a visual representation of cards in the console:

```
┌─────────┐   ┌─────────┐
│A        │   │K        │
│         │   │         │
│         │   │         │
│    ♠    │   │    ♥    │
│         │   │         │
│         │   │         │
│        A│   │        K│
└─────────┘   └─────────┘
```

Sources: [rlcard/utils/utils.py:90-151]()

## 4. Game Flow Utilities

### 4.1 Trajectory Reorganization

The `reorganize(trajectories, payoffs)` function restructures game trajectories into a format suitable for reinforcement learning algorithms. It transforms the raw state-action sequences into state, action, reward, next_state, done tuples.

### 4.2 Legal Action Filtering

The `remove_illegal(action_probs, legal_actions)` function filters out illegal actions from probability vectors:

```python
def remove_illegal(action_probs, legal_actions):
    probs = np.zeros(action_probs.shape[0])
    probs[legal_actions] = action_probs[legal_actions]
    if np.sum(probs) == 0:
        probs[legal_actions] = 1 / len(legal_actions)
    else:
        probs /= sum(probs)
    return probs
```

This is particularly important for reinforcement learning algorithms to ensure they only select legal actions.

### 4.3 Random Seed Setting

The `set_seed(seed)` function ensures reproducibility by setting consistent random seeds for numpy, torch, and Python's random module.

Sources: [rlcard/utils/utils.py:5-32](), [rlcard/utils/utils.py:153-198]()

## 5. Evaluation Utilities

### 5.1 Tournament Evaluation

The `tournament(env, num)` function evaluates agent performance by playing multiple games and calculating average payoffs:

```mermaid
flowchart TD
    Start["Start Tournament"] --> Initialize["Initialize payoffs"]
    Initialize --> Loop["Play game loop"]
    Loop --> RunGame["env.run(is_training=False)"]
    RunGame --> CollectPayoffs["Collect payoffs"]
    CollectPayoffs --> CheckCounter["Check if enough games"]
    CheckCounter -->|"No"| Loop
    CheckCounter -->|"Yes"| CalculateAverage["Calculate average payoffs"]
    CalculateAverage --> Return["Return average payoffs"]
```

### 5.2 Performance Plotting

The `plot_curve(csv_path, save_path, algorithm)` function creates visualizations of agent performance over training episodes:

- Reads data from CSV files containing episode numbers and rewards
- Plots the learning curve
- Saves the visualization to a specified path

Sources: [rlcard/utils/utils.py:200-251]()

## 6. Poker Hand Evaluation

Poker games in RLCard use specialized utilities for evaluating and comparing hands.

### 6.1 Hand Class

The `Hand` class in `rlcard/games/limitholdem/utils.py` evaluates poker hands based on the standard poker hand rankings:

```mermaid
classDiagram
    class Hand {
        +all_cards: list
        +category: int
        +best_five: list
        +flush_cards: list
        +cards_by_rank: list
        +product: int
        +evaluateHand()
        +get_hand_five_cards()
    }
    
    class HandCategories {
        9: "Straight Flush"
        8: "Four of a Kind"
        7: "Full House"
        6: "Flush"
        5: "Straight"
        4: "Three of a Kind"
        3: "Two Pair"
        2: "One Pair"
        1: "High Card"
    }
    
    Hand --> HandCategories : uses
```

The `Hand` class performs the following:
1. Evaluates a set of seven cards (two hole cards + five community cards)
2. Determines the best five-card hand
3. Assigns a category based on poker hand rankings (9 = straight flush, 1 = high card)

### 6.2 Hand Comparison Functions

Several utility functions are provided for comparing poker hands:

- `compare_hands(hands)`: Compares multiple hands to determine the winner(s)
- `compare_ranks(position, hands, winner)`: Compares cards in the same position across multiple hands
- `determine_winner(key_index, hands, all_players, potential_winner_index)`: Determines winners for specific hand categories
- `determine_winner_straight(hands, all_players, potential_winner_index)`: Special comparison for straights
- `determine_winner_four_of_a_kind(hands, all_players, potential_winner_index)`: Special comparison for four of a kind

The result of these functions is a list indicating which players have won (1) or lost (0).

Sources: [rlcard/games/limitholdem/utils.py:3-615](), [rlcard/games/limitholdem/judger.py:1-109]()

## 7. Integration with Game Classes

The utilities are integrated with game classes to support core game functionality:

```mermaid
flowchart TD
    subgraph "Card and Game Utilities"
        direction LR
        CardUtils["Card Utilities"]
        HandEval["Hand Evaluation"]
    end
    
    subgraph "Game Components"
        direction LR
        Dealer["Dealer"]
        Judger["Judger"]
        Game["Game Logic"]
    end
    
    CardUtils -->|"init_standard_deck()"| Dealer
    HandEval -->|"compare_hands()"| Judger
    Dealer -->|"deal_card()"| Game
    Judger -->|"judge_game()"| Game
```

### 7.1 Dealer Integration

The `Dealer` class uses `init_standard_deck()` to create a shuffled deck of cards:

```python
def __init__(self, np_random):
    self.np_random = np_random
    self.deck = init_standard_deck()
    self.shuffle()
    self.pot = 0
```

### 7.2 Judger Integration

The `Judger` class uses `compare_hands()` to determine the winner of a poker game:

```python
def judge_game(self, players, hands):
    # Convert the hands into card indexes
    hands = [[card.get_index() for card in hand] if hand is not None else None for hand in hands]
    
    # Use compare_hands to determine winners and distribute chips
    # ...
```

Sources: [rlcard/games/limitholdem/dealer.py:1-22](), [rlcard/games/limitholdem/judger.py:1-109](), [rlcard/games/limitholdem/game.py:1-253]()

## 8. Summary

The Card and Game Utilities in RLCard provide a comprehensive set of tools for:
- Representing and manipulating cards
- Visualizing cards in the console
- Supporting game flow and reinforcement learning integration
- Evaluating agent performance
- Comparing poker hands and determining winners

These utilities form the foundation of game implementations in the RLCard framework and provide essential functionality for researchers and developers working with card games in reinforcement learning.

---

# Page: Examples and Tutorials

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [examples/evaluate.py](examples/evaluate.py)
- [examples/pettingzoo/README.md](examples/pettingzoo/README.md)
- [examples/pettingzoo/run_dmc.py](examples/pettingzoo/run_dmc.py)
- [examples/pettingzoo/run_rl.py](examples/pettingzoo/run_rl.py)
- [examples/run_cfr.py](examples/run_cfr.py)
- [examples/run_random.py](examples/run_random.py)
- [examples/run_rl.py](examples/run_rl.py)
- [rlcard/agents/dmc_agent/pettingzoo_model.py](rlcard/agents/dmc_agent/pettingzoo_model.py)
- [rlcard/agents/dmc_agent/pettingzoo_utils.py](rlcard/agents/dmc_agent/pettingzoo_utils.py)
- [rlcard/agents/dmc_agent/trainer.py](rlcard/agents/dmc_agent/trainer.py)
- [rlcard/agents/pettingzoo_agents.py](rlcard/agents/pettingzoo_agents.py)
- [rlcard/utils/pettingzoo_utils.py](rlcard/utils/pettingzoo_utils.py)

</details>



This page provides an overview of example scripts and tutorials for using RLCard, focusing on how to train, evaluate, and deploy reinforcement learning agents for card games. For information about specific agent implementations, refer to [Reinforcement Learning Agents](#4), and for extending RLCard with new environments, see [Extending RLCard](#7).

## Overview of Example Scripts

RLCard provides several example scripts to help users get started with training and evaluating agents:

```mermaid
graph TD
    subgraph "Examples Structure"
        runRL["run_rl.py - Train DQN/NFSP"] --> eval["evaluate.py"]
        runCFR["run_cfr.py - Train CFR"] --> eval
        runRandom["run_random.py - Random Play"] --> traj["View Trajectories"]
        
        subgraph "PettingZoo Integration"
            pzRL["pettingzoo/run_rl.py"]
            pzDMC["pettingzoo/run_dmc.py"]
        end
    end
```

Sources: [examples/run_rl.py](), [examples/run_cfr.py](), [examples/run_random.py](), [examples/evaluate.py](), [examples/pettingzoo/run_rl.py](), [examples/pettingzoo/run_dmc.py]()

## Basic Training Examples

### DQN/NFSP Training

The `run_rl.py` script demonstrates how to train Deep Q-Network (DQN) and Neural Fictitious Self-Play (NFSP) agents on any RLCard environment:

```mermaid
sequenceDiagram
    participant Main as "run_rl.py"
    participant Env as "Environment"
    participant Agent as "DQN/NFSP Agent"
    participant Logger as "Logger"
    
    Main->>Env: "rlcard.make(args.env)"
    Main->>Agent: "Initialize agent (DQN/NFSP)"
    Main->>Env: "env.set_agents([agent, RandomAgent, ...])"
    
    loop "for episode in range(args.num_episodes)"
        alt "NFSP agent"
            Main->>Agent: "agents[0].sample_episode_policy()"
        end
        
        Main->>Env: "trajectories, payoffs = env.run(is_training=True)"
        Main->>Main: "trajectories = reorganize(trajectories, payoffs)"
        
        loop "for transition in trajectories[0]"
            Main->>Agent: "agent.feed(transition)"
        end
        
        alt "episode % args.evaluate_every == 0"
            Main->>Main: "tournament(env, args.num_eval_games)"
            Main->>Logger: "logger.log_performance(episode, result)"
        end
    end
    
    Main->>Logger: "plot_curve(csv_path, fig_path, args.algorithm)"
    Main->>Main: "torch.save(agent, save_path)"
```

Example command:
```
python examples/run_rl.py --env leduc-holdem --algorithm dqn --num_episodes 5000
```

The main workflow includes:
1. Creating an environment using `rlcard.make()`
2. Initializing agent (DQN or NFSP)
3. Training loop with periodic evaluation
4. Saving the trained model and plotting the learning curve

Key parameters:
- `--env`: Environment name (leduc-holdem, limit-holdem, doudizhu, etc.)
- `--algorithm`: Agent type (dqn or nfsp)
- `--num_episodes`: Number of training episodes
- `--num_eval_games`: Number of games for evaluation
- `--evaluate_every`: Evaluation frequency
- `--log_dir`: Directory to save logs and model

Sources: [examples/run_rl.py:19-107]()

### CFR Training Example

The `run_cfr.py` script demonstrates how to use Counterfactual Regret Minimization (CFR) to solve Leduc Hold'em:

```mermaid
graph TD
    A["Create leduc-holdem environment<br>with allow_step_back=True"] --> B["Initialize CFR Agent"]
    B --> C["Create evaluation environment"]
    C --> D["Set up evaluation (CFR vs Random)"]
    D --> E["Training Loop"]
    E --> F["agent.train()"]
    F --> G["Periodically evaluate<br>and save model"]
    G --> E
    G --> H["Plot learning curve"]
```

Example command:
```
python examples/run_cfr.py --num_episodes 5000
```

CFR is specifically designed for games with imperfect information. Note that in RLCard, CFR currently only supports Leduc Hold'em.

Sources: [examples/run_cfr.py:18-72]()

### Playing Randomly

The `run_random.py` script shows how to use random agents to play and observe game trajectories:

```
python examples/run_random.py --env leduc-holdem
```

This example is useful for understanding:
- The format of trajectories returned by the environment
- The structure of observations and legal actions
- The overall flow of a game

Sources: [examples/run_random.py:10-35]()

## Evaluating Trained Agents

The `evaluate.py` script allows you to evaluate trained agents against each other:

```mermaid
graph TD
    A["Load models from various sources"] --> B["Set up environment"]
    B --> C["Run tournament"]
    C --> D["Print results"]
    
    subgraph "Model Sources"
        E["Torch saved models (.pth)"]
        F["CFR saved models (directory)"]
        G["Random agents ('random')"]
        H["Model zoo models"]
    end
    
    E --> A
    F --> A
    G --> A
    H --> A
```

Example command:
```
python examples/evaluate.py --env leduc-holdem --models experiments/leduc_holdem_dqn_result/model.pth random
```

This script supports loading models from:
- Saved Torch models (.pth files)
- Saved CFR models (directories)
- Random agents (by specifying 'random')
- Pre-trained models from the RLCard model zoo

Sources: [examples/evaluate.py:17-101]()

## PettingZoo Integration

RLCard environments are also wrapped by [PettingZoo](https://www.pettingzoo.ml/) which implements the Agent Environment Cycle (AEC) games model for multi-agent reinforcement learning.

### Setting Up PettingZoo

```
pip install pettingzoo[classic]
```

If you already have RLCard installed, you may need to reinstall it after installing PettingZoo.

Sources: [examples/pettingzoo/README.md:10-18]()

### Training DQN/NFSP with PettingZoo

The `examples/pettingzoo/run_rl.py` script shows how to train DQN and NFSP agents using PettingZoo environments:

```mermaid
graph TD
    A["env = env_func.env()"] --> B["Initialize agent<br>(DQNAgentPettingZoo/NFSPAgentPettingZoo)"]
    B --> C["Set up random opponents"]
    C --> D["Training Loop"]
    D --> E["run_game_pettingzoo(env, agents)"]
    E --> F["reorganize_pettingzoo(trajectories)"]
    F --> G["agent.feed(transitions)"]
    G --> H["Periodically evaluate<br>with tournament_pettingzoo()"]
    H --> D
    H --> I["Save model and plot curve"]
```

The main differences from the standard RLCard example are:
1. Using PettingZoo environment constructors instead of `rlcard.make()`
2. Using PettingZoo-specific agent wrappers (e.g., `DQNAgentPettingZoo`)
3. Using PettingZoo-specific utility functions for running games and reorganizing data

Sources: [examples/pettingzoo/run_rl.py:34-162](), [rlcard/utils/pettingzoo_utils.py:5-72](), [rlcard/agents/pettingzoo_agents.py:7-42]()

### Training DMC Agents with PettingZoo

Deep Monte-Carlo (DMC) is another algorithm that can be used for card games:

```
python examples/pettingzoo/run_dmc.py --env leduc-holdem
```

This example uses the `DMCTrainer` class to train DMC agents in PettingZoo environments. DMC uses distributed training with multiple actors to generate experience and a central learner to update the model.

Sources: [examples/pettingzoo/run_dmc.py:31-125](), [rlcard/agents/dmc_agent/trainer.py:83-381](), [rlcard/agents/dmc_agent/pettingzoo_utils.py:9-107](), [rlcard/agents/dmc_agent/pettingzoo_model.py:7-56]()

## Core Training Workflow Comparison

Here's a comparison of the training workflow between standard RLCard and PettingZoo integration:

```mermaid
graph LR
    subgraph "Standard RLCard API"
        A1["rlcard.make()"] --> B1["env.set_agents()"]
        B1 --> C1["env.run()"]
        C1 --> D1["reorganize()"]
        D1 --> E1["agent.feed()"]
    end
    
    subgraph "PettingZoo API"
        A2["env_func.env()"] --> B2["run_game_pettingzoo()"]
        B2 --> C2["reorganize_pettingzoo()"]
        C2 --> D2["agent.feed()"]
    end
```

Sources: [examples/run_rl.py:19-107](), [examples/pettingzoo/run_rl.py:34-162](), [rlcard/utils/pettingzoo_utils.py:20-72]()

## Common Patterns Across Examples

All examples follow a similar pattern:

1. **Environment Setup**: Create an environment using either `rlcard.make()` or a PettingZoo environment constructor.
2. **Agent Initialization**: Initialize agents with the appropriate number of actions and state shape.
3. **Training Loop**:
   - Generate experiences (trajectories) from the environment
   - Reorganize the data into a suitable format for training
   - Feed transitions to the agent for learning
   - Periodically evaluate the agent's performance
4. **Model Saving and Visualization**: Save the trained model and plot learning curves.

The key files to customize when implementing your own training scripts are:
- Agent initialization and configuration
- Environment selection and configuration
- Training hyperparameters (number of episodes, evaluation frequency, etc.)

---

# Page: Basic Training Examples

# Basic Training Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/evaluate.py](examples/evaluate.py)
- [examples/run_cfr.py](examples/run_cfr.py)
- [examples/run_random.py](examples/run_random.py)
- [examples/run_rl.py](examples/run_rl.py)

</details>



This page provides detailed documentation on the basic training examples included in the RLCard framework. These examples demonstrate how to train and evaluate reinforcement learning agents on various card game environments. For information on integrating with PettingZoo for multi-agent reinforcement learning, see [PettingZoo Integration](#6.2).

## Overview of Training Examples

RLCard provides several example scripts to help users get started with training reinforcement learning agents on card games:

1. **Random Agent Example** - Demonstrates basic environment interaction with random agents
2. **Reinforcement Learning Example** - Shows how to train DQN and NFSP agents
3. **Counterfactual Regret Minimization Example** - Illustrates CFR training for Leduc Hold'em
4. **Model Evaluation Example** - Explains how to evaluate trained models through tournaments

The following diagram shows the relationship between these examples and the core components of RLCard:

```mermaid
flowchart TD
    subgraph "Training Examples"
        runRandom["run_random.py"] --> RandomAgent
        runRL["run_rl.py"] --> DQNAgent
        runRL --> NFSPAgent
        runCFR["run_cfr.py"] --> CFRAgent
        evaluate["evaluate.py"] --> Tournament["tournament()"]
    end
    
    subgraph "RLCard Core"
        RandomAgent["RandomAgent"] --> make
        DQNAgent["DQNAgent"] --> make
        NFSPAgent["NFSPAgent"] --> make
        CFRAgent["CFRAgent"] --> make
        make["rlcard.make()"] --> Env["Environment"]
        Env --> run["env.run()"]
        Tournament --> Env
    end
```

Sources: [examples/run_random.py](), [examples/run_rl.py](), [examples/run_cfr.py](), [examples/evaluate.py]()

## Random Agent Example

The simplest way to get started with RLCard is to run an environment with random agents. This helps you understand the basic structure of environments, observations, and actions.

### Using run_random.py

The `run_random.py` script demonstrates how to:
1. Create an environment using `rlcard.make()`
2. Set up random agents
3. Run the environment to generate trajectories
4. Inspect the observation and action spaces

```mermaid
sequenceDiagram
    participant Script as "run_random.py"
    participant Env as "Environment"
    participant Agent as "RandomAgent"
    
    Script->>Env: rlcard.make(game_name)
    Script->>Agent: RandomAgent(num_actions)
    Script->>Env: env.set_agents([agent, ...])
    Script->>Env: env.run(is_training=False)
    Env->>Agent: agent.step(state)
    Agent-->>Env: random action
    Env-->>Script: trajectories, player_wins
    Script->>Script: Print trajectories and observations
```

Sources: [examples/run_random.py:10-34]()

### Example Execution

To run the random agent example for Leduc Hold'em:

```
python examples/run_random.py --env leduc-holdem
```

The script will output:
- Complete trajectories of the game
- Sample raw observations
- Sample legal actions

This example helps you understand the structure of observations and legal actions for a specific environment.

Sources: [examples/run_random.py:37-57]()

## Reinforcement Learning Example

The `run_rl.py` script demonstrates how to train deep reinforcement learning agents (DQN and NFSP) on RLCard environments.

### Training Flow

```mermaid
flowchart TD
    subgraph "Training Process"
        init["Initialize Environment & Agent"] --> training["Training Loop"]
        training --> episode["Run Episode"]
        episode --> transitions["Collect Transitions"]
        transitions --> feed["Feed to Agent Memory"]
        feed --> update["Update Agent"]
        update --> evaluate["Periodic Evaluation"]
        evaluate --> log["Log Performance"]
        log --> plot["Plot Learning Curve"]
        plot --> save["Save Model"]
    end
```

Sources: [examples/run_rl.py:19-107]()

### Key Components

1. **Environment Setup**: The script creates an environment using `rlcard.make()` with a specified game.
2. **Agent Initialization**: It initializes either a DQN or NFSP agent based on the specified algorithm.
3. **Training Loop**: For each episode, the environment runs with agents, collects transitions, and feeds them to the agent for training.
4. **Evaluation**: Periodically, the agent is evaluated against random agents through tournaments.
5. **Logging**: Training performance is logged and plotted.
6. **Model Saving**: The trained agent is saved to disk.

### Command Line Arguments

The script supports several command line arguments:

| Argument | Description | Default |
|----------|-------------|---------|
| `--env` | Game environment | leduc-holdem |
| `--algorithm` | RL algorithm (dqn or nfsp) | dqn |
| `--cuda` | GPU device ID | "" (CPU) |
| `--seed` | Random seed | 42 |
| `--num_episodes` | Number of training episodes | 5000 |
| `--num_eval_games` | Number of evaluation games | 2000 |
| `--evaluate_every` | Evaluation frequency | 100 |
| `--log_dir` | Directory for logs and model | experiments/leduc_holdem_dqn_result/ |
| `--load_checkpoint_path` | Path to load a checkpoint | "" |
| `--save_every` | Checkpoint saving frequency | -1 (disabled) |

Sources: [examples/run_rl.py:109-181]()

### Example Execution

To train a DQN agent on Leduc Hold'em:

```
python examples/run_rl.py --env leduc-holdem --algorithm dqn
```

To train an NFSP agent on No-Limit Hold'em:

```
python examples/run_rl.py --env no-limit-holdem --algorithm nfsp --num_episodes 10000
```

Sources: [examples/run_rl.py:35-63]()

## Counterfactual Regret Minimization Example

The `run_cfr.py` script demonstrates how to use Counterfactual Regret Minimization (CFR) to solve Leduc Hold'em. CFR is a powerful algorithm for approximating Nash equilibria in imperfect information games.

### Training Process

```mermaid
sequenceDiagram
    participant Script as "run_cfr.py"
    participant Env as "Environment"
    participant CFR as "CFRAgent"
    participant Random as "RandomAgent"
    participant Logger as "Logger"
    
    Script->>Env: rlcard.make('leduc-holdem')
    Script->>CFR: CFRAgent(env, model_path)
    Script->>Env: set_agents([cfr_agent, random_agent])
    
    loop For each episode
        Script->>CFR: agent.train()
        alt Every evaluate_every episodes
            Script->>CFR: agent.save()
            Script->>Env: tournament(eval_env, num_eval_games)
            Env-->>Script: performance
            Script->>Logger: log_performance(episode, performance)
        end
    end
    
    Script->>Script: plot_curve(csv_path, fig_path)
```

Sources: [examples/run_cfr.py:18-72]()

### Key Components

1. **Environment Setup**: The script creates a Leduc Hold'em environment with `allow_step_back=True` (required for CFR).
2. **CFR Agent**: It initializes a CFR agent with a model path for saving/loading.
3. **Training Loop**: In each episode, the CFR agent performs training iterations.
4. **Evaluation**: Periodically, the CFR agent is evaluated against a random agent.
5. **Model Saving**: The CFR agent's strategy is saved to disk.

### Command Line Arguments

| Argument | Description | Default |
|----------|-------------|---------|
| `--seed` | Random seed | 42 |
| `--num_episodes` | Number of training episodes | 5000 |
| `--num_eval_games` | Number of evaluation games | 2000 |
| `--evaluate_every` | Evaluation frequency | 100 |
| `--log_dir` | Directory for logs and model | experiments/leduc_holdem_cfr_result/ |

Sources: [examples/run_cfr.py:74-104]()

### Example Execution

```
python examples/run_cfr.py --num_episodes 10000
```

Note: CFR is currently only implemented for Leduc Hold'em in RLCard.

Sources: [examples/run_cfr.py:19-20]()

## Model Evaluation Example

The `evaluate.py` script demonstrates how to evaluate trained models through tournaments.

### Evaluation Process

```mermaid
flowchart TD
    subgraph "Evaluation Process"
        init["Initialize Environment"] --> load["Load Models"]
        load --> tournament["Run Tournament"]
        tournament --> results["Print Results"]
    end
    
    subgraph "Model Loading Options"
        torchModel["Torch Model (.pth)"] --> load
        cfrModel["CFR Model (directory)"] --> load
        randomAgent["Random Agent"] --> load
        modelZoo["Model Zoo"] --> load
    end
```

Sources: [examples/evaluate.py:17-55]()

### Key Components

1. **Environment Setup**: The script creates an environment with a specified game.
2. **Model Loading**: It loads models from various sources (torch files, CFR directories, random agents, or model zoo).
3. **Tournament**: It runs a tournament between the loaded agents.
4. **Results**: It prints the rewards for each agent in the tournament.

### Command Line Arguments

| Argument | Description | Default |
|----------|-------------|---------|
| `--env` | Game environment | leduc-holdem |
| `--models` | List of model paths or identifiers | ['experiments/leduc_holdem_dqn_result/model.pth', 'random'] |
| `--cuda` | GPU device ID | "" (CPU) |
| `--seed` | Random seed | 42 |
| `--num_games` | Number of tournament games | 10000 |

Sources: [examples/evaluate.py:57-101]()

### Example Execution

To evaluate a trained DQN model against a random agent in Leduc Hold'em:

```
python examples/evaluate.py --env leduc-holdem --models experiments/leduc_holdem_dqn_result/model.pth random
```

To compare multiple models:

```
python examples/evaluate.py --env blackjack --models model1.pth model2.pth model3.pth
```

Sources: [examples/evaluate.py:53-55]()

## Common Training Patterns

Across the various training examples, we can identify common patterns:

1. **Environment Creation**: Use `rlcard.make()` to create an environment
2. **Agent Setup**: Initialize agents and set them in the environment
3. **Training Loop**: Run episodes, collect data, and update agents
4. **Periodic Evaluation**: Evaluate agent performance using tournaments
5. **Logging and Visualization**: Log performance and plot learning curves
6. **Model Persistence**: Save and load models for later use

This general structure can be adapted for implementing custom training algorithms and extending the RLCard framework.

Sources: [examples/run_rl.py](), [examples/run_cfr.py]()

---

# Page: PettingZoo Integration

# PettingZoo Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [examples/pettingzoo/README.md](examples/pettingzoo/README.md)
- [examples/pettingzoo/run_dmc.py](examples/pettingzoo/run_dmc.py)
- [examples/pettingzoo/run_rl.py](examples/pettingzoo/run_rl.py)
- [rlcard/agents/dmc_agent/pettingzoo_model.py](rlcard/agents/dmc_agent/pettingzoo_model.py)
- [rlcard/agents/dmc_agent/pettingzoo_utils.py](rlcard/agents/dmc_agent/pettingzoo_utils.py)
- [rlcard/agents/dmc_agent/trainer.py](rlcard/agents/dmc_agent/trainer.py)
- [rlcard/agents/pettingzoo_agents.py](rlcard/agents/pettingzoo_agents.py)
- [rlcard/utils/pettingzoo_utils.py](rlcard/utils/pettingzoo_utils.py)

</details>



This document describes the integration between RLCard and PettingZoo, explaining how to use PettingZoo environments that wrap RLCard games with RLCard agents. For information about basic training examples without PettingZoo, see [Basic Training Examples](#6.1).

## 1. Introduction to PettingZoo Integration

[PettingZoo](https://www.pettingzoo.ml/) is a library that implements the Agent Environment Cycle (AEC) games model for multi-agent reinforcement learning. It provides a standardized API for diverse sets of multi-agent environments, including several card games.

RLCard environments are wrapped by PettingZoo, allowing researchers to leverage PettingZoo's API and tools while using RLCard's card game implementations. This integration enables:

- Using the AEC model for turn-based card games
- Access to PettingZoo's utilities and evaluation tools
- Compatibility with other multi-agent reinforcement learning frameworks

Sources: [examples/pettingzoo/README.md:1-8]()

## 2. Architecture Overview

The integration between RLCard and PettingZoo follows a wrapper pattern where PettingZoo provides environment wrappers for RLCard games, and RLCard provides agent wrappers for compatibility with PettingZoo states and actions.

```mermaid
graph TD
    subgraph "PettingZoo Environments"
        LeducHoldem["leduc_holdem_v4"]
        LimitHoldem["texas_holdem_v4"]
        NoLimitHoldem["texas_holdem_no_limit_v6"]
        GinRummy["gin_rummy_v4"]
        Doudizhu["dou_dizhu_v4"]
        Mahjong["mahjong_v4"]
        Uno["uno_v4"]
    end

    subgraph "RLCard Agents"
        DQNAgent["DQNAgentPettingZoo"]
        NFSPAgent["NFSPAgentPettingZoo"]
        RandomAgent["RandomAgentPettingZoo"]
        DMCAgent["DMCAgentPettingZoo"]
    end

    subgraph "Utility Functions"
        WrapState["wrap_state()"]
        RunGame["run_game_pettingzoo()"]
        Reorganize["reorganize_pettingzoo()"]
        Tournament["tournament_pettingzoo()"]
    end

    PettingZooEnv["PettingZoo Environment"] --> WrapState
    WrapState --> AgentInput["Agent Input State"]
    AgentInput --> RLCardAgents["RLCard Agents"]
    RLCardAgents --> AgentOutput["Agent Output Action"]
    AgentOutput --> PettingZooEnv
    
    RunGame --> PettingZooEnv
    RunGame --> Trajectories["Game Trajectories"]
    Trajectories --> Reorganize
    Reorganize --> TrainingData["RL-friendly Training Data"]
    
    PettingZooEnv --> Tournament
    Tournament --> Evaluation["Agent Performance Metrics"]
```

Sources: [examples/pettingzoo/run_rl.py:7-14](), [examples/pettingzoo/run_dmc.py:7-15](), [rlcard/utils/pettingzoo_utils.py:1-72]()

## 3. Agent Wrappers

RLCard provides agent wrappers that are compatible with PettingZoo environments. These wrappers adapt RLCard agents to work with PettingZoo's state and action format by using the `wrap_state` function.

### 3.1 Agent Wrapper Classes

```mermaid
classDiagram
    class BaseAgent {
        +step(state)
        +eval_step(state)
        +feed(ts)
    }
    
    class DQNAgent {
        +step(state)
        +eval_step(state)
        +feed(ts)
    }
    
    class NFSPAgent {
        +step(state)
        +eval_step(state)
        +feed(ts)
    }
    
    class RandomAgent {
        +step(state)
        +eval_step(state)
    }
    
    class DQNAgentPettingZoo {
        +step(state)
        +eval_step(state)
        +feed(ts)
    }
    
    class NFSPAgentPettingZoo {
        +step(state)
        +eval_step(state)
        +feed(ts)
    }
    
    class RandomAgentPettingZoo {
        +step(state)
        +eval_step(state)
    }
    
    class DMCAgentPettingZoo {
        +step(state)
        +eval_step(state)
        +feed(ts)
    }
    
    BaseAgent <|-- DQNAgent
    BaseAgent <|-- NFSPAgent
    BaseAgent <|-- RandomAgent
    
    DQNAgent <|-- DQNAgentPettingZoo
    NFSPAgent <|-- NFSPAgentPettingZoo
    RandomAgent <|-- RandomAgentPettingZoo
    BaseAgent <|-- DMCAgentPettingZoo
```

Sources: [rlcard/agents/pettingzoo_agents.py:1-43](), [rlcard/agents/dmc_agent/pettingzoo_model.py:1-20]()

### 3.2 State Wrapping

The key functionality in these wrappers is the `wrap_state` function, which transforms PettingZoo observations into a format that RLCard agents can understand:

```
def wrap_state(state):
    # check if obs is already wrapped
    if "obs" in state and "legal_actions" in state and "raw_legal_actions" in state:
        return state

    wrapped_state = {}
    wrapped_state["obs"] = state["observation"]
    legal_actions = np.flatnonzero(state["action_mask"])
    # the values of legal_actions isn't available so setting them to None
    wrapped_state["legal_actions"] = {l: None for l in legal_actions}
    # raw_legal_actions isn't available so setting it to legal actions
    wrapped_state["raw_legal_actions"] = list(wrapped_state["legal_actions"].keys())
    return wrapped_state
```

This function:
1. Takes the PettingZoo observation dictionary
2. Extracts the observation array as `obs`
3. Extracts legal actions from the action mask
4. Creates a format compatible with RLCard agents

Sources: [rlcard/utils/pettingzoo_utils.py:5-17]()

## 4. DMC Agent for PettingZoo

The Deep Monte-Carlo (DMC) agent has special support for PettingZoo environments through the following components:

1. **DMCAgentPettingZoo**: Wraps the base DMC agent to handle PettingZoo states
2. **DMCModelPettingZoo**: Creates and manages DMC agents for all players in a PettingZoo environment
3. **PettingZoo-specific utilities**: Helper functions for running DMC with PettingZoo environments

```mermaid
graph TD
    subgraph "DMC for PettingZoo"
        DMCModel["DMCModelPettingZoo"] --> Agents["Multiple DMCAgentPettingZoo instances"]
        DMCTrainer["DMCTrainer(is_pettingzoo_env=True)"] --> DMCModel
        PZUtils["pettingzoo_utils.py"] --> CreateBuffer["create_buffers_pettingzoo()"]
        PZUtils --> ActPZ["act_pettingzoo()"]
    end
    
    subgraph "Training Process"
        DMCTrainer --> Start["trainer.start()"]
        Start --> CreateActors["Create actor processes"]
        CreateActors --> RunGames["Run games with act_pettingzoo()"]
        RunGames --> CollectExperiences["Collect experiences"]
        CollectExperiences --> LearnFromBatch["Learn from batch"]
        LearnFromBatch --> UpdateModels["Update models"]
    end
```

Sources: [rlcard/agents/dmc_agent/pettingzoo_model.py:1-57](), [rlcard/agents/dmc_agent/pettingzoo_utils.py:1-107](), [rlcard/agents/dmc_agent/trainer.py:162-184]()

## 5. Utility Functions

### 5.1 Running Games and Collecting Data

RLCard provides utility functions for running games, collecting trajectories, and evaluating agents in PettingZoo environments:

| Function | Description |
|----------|-------------|
| `run_game_pettingzoo(env, agents, is_training=False)` | Runs a complete game using PettingZoo environment and returns trajectories |
| `reorganize_pettingzoo(trajectories)` | Converts trajectories into a format suitable for training RL agents |
| `tournament_pettingzoo(env, agents, num_episodes)` | Runs multiple episodes and returns average rewards for each agent |

Example of running a game:

```python
# Generate data from the environment
trajectories = run_game_pettingzoo(env, agents, is_training=True)
trajectories = reorganize_pettingzoo(trajectories)
```

Sources: [rlcard/utils/pettingzoo_utils.py:20-72](), [examples/pettingzoo/run_rl.py:80-81]()

## 6. Training Examples

### 6.1 Training DQN/NFSP Agents

The `run_rl.py` script demonstrates how to train DQN and NFSP agents on PettingZoo environments:

```python
# Make the environment with seed
env_func = env_name_to_env_func[args.env]
env = env_func.env()
env.reset(seed=args.seed)

# Initialize the agent
learning_agent_name = env.agents[0]
if args.algorithm == 'dqn':
    agent = DQNAgentPettingZoo(
        num_actions=env.action_space(learning_agent_name).n,
        state_shape=env.observation_space(learning_agent_name)["observation"].shape,
        mlp_layers=[64,64],
        device=device
    )
elif args.algorithm == 'nfsp':
    agent = NFSPAgentPettingZoo(
        num_actions=env.action_space(learning_agent_name).n,
        state_shape=env.observation_space(learning_agent_name)["observation"].shape,
        hidden_layers_sizes=[64,64],
        q_mlp_layers=[64,64],
        device=device
    )
```

The training loop then collects trajectories, feeds them to the agent, and periodically evaluates performance.

Sources: [examples/pettingzoo/run_rl.py:34-101]()

### 6.2 Training DMC Agents

The `run_dmc.py` script demonstrates how to train Deep Monte-Carlo agents on PettingZoo environments:

```python
# Make the environment
env_func = env_name_to_env_func[args.env]
env = env_func.env()
env.reset()

# Initialize the DMC trainer
trainer = DMCTrainer(
    env,
    is_pettingzoo_env=True,
    load_model=args.load_model,
    xpid=args.xpid,
    savedir=args.savedir,
    save_interval=args.save_interval,
    num_actor_devices=args.num_actor_devices,
    num_actors=args.num_actors,
    training_device=args.training_device,
    total_frames=args.total_frames,
)

# Train DMC Agents
trainer.start()
```

The `DMCTrainer` class handles the details of training DMC agents in a distributed manner.

Sources: [examples/pettingzoo/run_dmc.py:31-52]()

## 7. Supported PettingZoo Environments

RLCard supports the following PettingZoo environments:

| RLCard Game | PettingZoo Environment Function |
|-------------|--------------------------------|
| Leduc Hold'em | `leduc_holdem_v4` |
| Limit Texas Hold'em | `texas_holdem_v4` |
| No-Limit Texas Hold'em | `texas_holdem_no_limit_v6` |
| Doudizhu | `dou_dizhu_v4` |
| Mahjong | `mahjong_v4` |
| UNO | `uno_v4` |
| Gin Rummy | `gin_rummy_v4` |

Sources: [examples/pettingzoo/run_rl.py:9-14](), [examples/pettingzoo/run_rl.py:26-31](), [examples/pettingzoo/run_dmc.py:7-15](), [examples/pettingzoo/run_dmc.py:20-28]()

---

# Page: Extending RLCard

# Extending RLCard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/adding-new-environments.md](docs/adding-new-environments.md)
- [docs/algorithms.md](docs/algorithms.md)
- [docs/developping-algorithms.md](docs/developping-algorithms.md)
- [docs/high-level-design.md](docs/high-level-design.md)

</details>



This document provides an overview of how to extend the RLCard framework with custom implementations of game environments and learning agents. It explains the extension points, the general processes for implementing new components, and how they integrate with the existing system.

For detailed guidance on implementing specific components, see:
- [Adding New Environments](#7.1)
- [Implementing New Agents](#7.2)
- [Contributing Guidelines](#7.3)

## Extension Points in RLCard

RLCard is designed to be extensible, allowing researchers and developers to add new card games or implement new reinforcement learning algorithms. The main extension points are:

1. **Game Environments**: You can implement new card games by creating game logic and wrapping it with an environment that follows the RLCard environment interface.

2. **Learning Agents**: You can implement new reinforcement learning algorithms or other decision-making agents that interact with the environments.

### Architecture and Extension Points

```mermaid
graph TD
    subgraph "RLCard Framework"
        Make["rlcard.make()"]
        Env["Env (Base Class)"]
        Game["Game (Base Class)"]
        Agent["Agent (Base Class)"]
        
        Make --> Env
        Env --> Game
    end
    
    subgraph "Extension Points"
        CustomEnv["Custom Environment"]
        CustomGame["Custom Game Logic"]
        CustomAgent["Custom Agent"]
        
        CustomEnv -.-> Env
        CustomGame -.-> Game
        CustomAgent -.-> Agent
    end
    
    subgraph "Integration"
        Register["Register in __init__.py"]
        Use["Use in experiments"]
        
        CustomEnv --> Register
        CustomAgent --> Use
    end
```

Sources: [docs/high-level-design.md](docs/high-level-design.md), [docs/adding-new-environments.md](docs/adding-new-environments.md)

## Adding New Environments

Adding a new card game environment to RLCard involves three main steps:

1. **Implementing the game logic**: Create the core game mechanics using the standard components (Game, Round, Dealer, Judger, Player).
2. **Creating an environment wrapper**: Wrap the game with an environment class that provides standardized interfaces for agents.
3. **Registering the environment**: Add the environment to RLCard's registry so it can be created with `rlcard.make()`.

### Environment Implementation Process

```mermaid
flowchart TD
    subgraph "1. Implement Game Logic"
        GameClass["Game Class"]
        RoundClass["Round Class"]
        DealerClass["Dealer Class"]
        JudgerClass["Judger Class"]
        PlayerClass["Player Class"]
        
        GameClass --> RoundClass
        GameClass --> DealerClass
        GameClass --> JudgerClass
        GameClass --> PlayerClass
    end
    
    subgraph "2. Create Environment Wrapper"
        EnvClass["Custom Environment Class"]
        ExtractState["_extract_state()"]
        DecodeAction["_decode_action()"]
        GetPayoffs["get_payoffs()"]
        
        EnvClass --> ExtractState
        EnvClass --> DecodeAction
        EnvClass --> GetPayoffs
    end
    
    subgraph "3. Register Environment"
        InitFile["Edit rlcard/envs/__init__.py"]
        RegisterGame["Add entry point"]
    end
    
    GameClass --> EnvClass
    EnvClass --> InitFile
    InitFile --> RegisterGame
    
    Use["Use with rlcard.make()"]
    RegisterGame --> Use
```

Sources: [docs/adding-new-environments.md](docs/adding-new-environments.md), [docs/high-level-design.md](docs/high-level-design.md)

### Required Components and Methods

The key components needed when implementing a new game:

```mermaid
classDiagram
    class Game {
        +init_game()
        +step(action)
        +step_back()
        +get_state(player_id)
        +get_payoffs()
        +is_over()
    }
    
    class Round {
        +proceed_round(player, action)
    }
    
    class Dealer {
        +shuffle()
        +deal_cards()
    }
    
    class Judger {
        +judge_winner()
        +judge_payoffs()
    }
    
    class Player {
        +get_player_id()
        +get_hand()
    }
    
    class Env {
        +game
        +state_shape
        +action_shape
        +reset()
        +step(action)
        +_extract_state(state)
        +_decode_action(action_id)
        +get_payoffs()
    }
    
    Game --> Round
    Game --> Dealer
    Game --> Judger
    Game --> Player
    Env --> Game
```

Sources: [docs/high-level-design.md](docs/high-level-design.md), [docs/adding-new-environments.md](docs/adding-new-environments.md)

## Implementing New Agents

To implement a new agent for RLCard, you need to create a class that adheres to the agent interface. The key components are:

1. **Agent class**: Implement the core agent with the required methods and attributes.
2. **Decision-making logic**: Create the algorithm that determines actions based on states.
3. **Integration with environments**: Ensure the agent can properly interact with the environment.

### Agent Implementation Process

```mermaid
flowchart TD
    subgraph "1. Implement Agent"
        AgentClass["Custom Agent Class"]
        StepMethod["step() method"]
        EvalStepMethod["eval_step() method"]
        UseRawAttr["use_raw attribute"]
        
        AgentClass --> StepMethod
        AgentClass --> EvalStepMethod
        AgentClass --> UseRawAttr
    end
    
    subgraph "2. Agent Components (Optional)"
        Memory["Memory/Buffer"]
        Network["Neural Network"]
        
        AgentClass --> Memory
        AgentClass --> Network
    end
    
    subgraph "3. Integration"
        SetAgent["env.set_agents([custom_agent])"]
        RunEnv["env.run()"]
        
        SetAgent --> RunEnv
    end
    
    AgentClass --> SetAgent
```

Sources: [docs/developping-algorithms.md](docs/developping-algorithms.md), [docs/algorithms.md](docs/algorithms.md)

### Agent Types and Components

Here are the different types of agents you might implement:

| Agent Type | Description | Key Components | Examples in RLCard |
|------------|-------------|----------------|-------------------|
| Rule-based | Uses predefined rules to make decisions | Decision rules, pattern recognition | Rule-based agents for specific games |
| Random | Takes random actions | Random selection from legal actions | RandomAgent |
| Reinforcement Learning | Learns from interaction | Neural network, replay memory, exploration policy | DQNAgent |
| Self-play | Learns from playing against itself | Both RL and supervised learning components | NFSPAgent |
| Counterfactual Regret | Minimizes regret over actions not taken | Regret calculations, strategy computation | CFRAgent |

Sources: [docs/algorithms.md](docs/algorithms.md), [docs/developping-algorithms.md](docs/developping-algorithms.md)

## Configuring Game Environments

RLCard supports configuring game environments with specific parameters without implementing an entirely new environment.

### Environment Configuration Process

```mermaid
flowchart TD
    subgraph "1. Define Configuration"
        DefaultConfig["DEFAULT_GAME_CONFIG"]
        GameFields["game_* fields"]
        
        DefaultConfig --> GameFields
    end
    
    subgraph "2. Pass Configuration"
        MakeFunc["rlcard.make()"]
        ConfigParam["config parameter"]
        
        ConfigParam --> MakeFunc
    end
    
    subgraph "3. Use Configuration"
        InitEnv["__init__ method"]
        UseConfig["Use configuration values"]
        
        InitEnv --> UseConfig
    end
    
    GameFields --> ConfigParam
```

Sources: [CONTRIBUTING.md](CONTRIBUTING.md)

## Contributing to RLCard

When extending RLCard, you may want to contribute your implementations back to the project. The contribution process involves:

1. **Forking the repository**: Create your own copy of the RLCard repository.
2. **Making changes**: Implement your extensions or improvements.
3. **Testing your code**: Ensure your implementation works correctly.
4. **Submitting a pull request**: Share your changes with the RLCard team.

### Contribution Workflow

```mermaid
flowchart TD
    Fork["Fork Repository"]
    Clone["Clone to Local"]
    Branch["Create Branch"]
    Develop["Implement Changes"]
    Test["Write and Run Tests"]
    Commit["Commit Changes"]
    Push["Push to Fork"]
    PR["Create Pull Request"]
    
    Fork --> Clone
    Clone --> Branch
    Branch --> Develop
    Develop --> Test
    Test --> Commit
    Commit --> Push
    Push --> PR
```

Sources: [CONTRIBUTING.md](CONTRIBUTING.md)

## Example: Simple Card Game Extension

Here's a simplified example demonstrating how to extend RLCard with a new card game called "HighCard" where the player with the highest card wins.

### Game Implementation

```mermaid
classDiagram
    class HighCardGame {
        +dealer
        +judger
        +players
        +init_game()
        +step(action)
        +get_state(player_id)
        +get_payoffs()
        +is_over()
    }
    
    class HighCardRound {
        +current_player
        +proceed_round(player, action)
    }
    
    class HighCardDealer {
        +shuffle()
        +deal_cards()
    }
    
    class HighCardJudger {
        +judge_winner()
    }
    
    HighCardGame --> HighCardRound
    HighCardGame --> HighCardDealer
    HighCardGame --> HighCardJudger
```

### Environment Wrapper

```mermaid
classDiagram
    class HighCardEnv {
        +game
        +state_shape
        +action_shape
        +reset()
        +step(action)
        +_extract_state(state)
        +_decode_action(action_id)
        +get_payoffs()
    }
    
    HighCardEnv --> HighCardGame
```

### Agent Implementation

```mermaid
classDiagram
    class HighCardAgent {
        +use_raw: bool
        +step(state)
        +eval_step(state)
    }
```

Sources: [docs/high-level-design.md](docs/high-level-design.md), [docs/adding-new-environments.md](docs/adding-new-environments.md), [docs/developping-algorithms.md](docs/developping-algorithms.md)

## Summary

Extending RLCard allows you to explore new card games and reinforcement learning algorithms within a standardized framework. By following the guidelines in this document and the more detailed guides in the subsections, you can implement custom environments and agents that integrate seamlessly with the existing components.

The key steps for extension are:
1. Understand the base classes and interfaces
2. Implement your custom environment or agent following the required structure
3. Register your environment or integrate your agent with the framework
4. Test your implementation thoroughly

For more detailed guidance on each aspect of extension, refer to the specific subsection pages.

Sources: [docs/high-level-design.md](docs/high-level-design.md), [docs/adding-new-environments.md](docs/adding-new-environments.md), [docs/developping-algorithms.md](docs/developping-algorithms.md), [CONTRIBUTING.md](CONTRIBUTING.md)

---

# Page: Adding New Environments

# Adding New Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/adding-new-environments.md](docs/adding-new-environments.md)
- [docs/developping-algorithms.md](docs/developping-algorithms.md)
- [rlcard/envs/__init__.py](rlcard/envs/__init__.py)

</details>



## Purpose and Scope

This document provides a comprehensive guide on extending the RLCard framework by implementing new card game environments. It covers the process of implementing game logic, creating an environment wrapper, and registering the new environment in the framework. For information about implementing new agents, see [Implementing New Agents](#7.2).

## Overview of the Environment System

In RLCard, environments provide a standardized interface between games and agents. When adding a new environment, you need to understand how these components interact.

```mermaid
graph TD
    subgraph "Environment System Architecture"
        make["rlcard.make()"] --> envReg["Environment Registry"]
        envReg --> env["Environment Class"]
        env --> game["Game Class"]
        
        env --> extractState["_extract_state()"]
        env --> decodeAction["_decode_action()"]
        env --> getLegal["_get_legal_actions()"]
        env --> getPayoffs["get_payoffs()"]
    end
    
    subgraph "Game Implementation"
        game --> initGame["init_game()"]
        game --> gameStep["step(action)"]
        game --> getState["get_state(player_id)"]
        game --> legalActions["get_legal_actions()"]
        game --> isOver["is_over()"]
        game --> gamePayoffs["get_payoffs()"]
    end
```

Sources: [rlcard/envs/__init__.py](), [docs/adding-new-environments.md]()

## Step 1: Implementing a Game

The first step is to implement the core game logic. Card games in RLCard typically follow a structure with these components:

```mermaid
classDiagram
    class Game {
        +init_game()
        +step(action)
        +step_back()
        +get_state(player_id)
        +get_legal_actions()
        +get_payoffs()
        +is_over()
    }
    
    class Round {
        +proceed_round(player, action)
    }
    
    class Dealer {
        +shuffle()
        +deal_cards()
    }
    
    class Judger {
        +judge_winner()
    }
    
    class Player {
        +player_id
        +hand
        +play_card(action)
    }
    
    Game --> Round : contains
    Game --> Dealer : contains
    Game --> Judger : contains
    Game --> Player : contains
```

Sources: [docs/adding-new-environments.md:3-3]()

### Key Game Methods to Implement

- `init_game()`: Initialize the game state, deal cards, set the first player
- `step(action)`: Process an action and update the game state
- `step_back()`: Revert to the previous game state (for algorithms that need this)
- `get_state(player_id)`: Return the current state from a specific player's perspective
- `get_legal_actions()`: Return all legal actions in the current state
- `get_payoffs()`: Calculate rewards for all players
- `is_over()`: Determine if the game has ended

The easiest approach is to inherit from the base classes in `rlcard/games/base.py`.

Sources: [docs/adding-new-environments.md:3-3]()

## Step 2: Wrapping the Game with an Environment

After implementing the game logic, you need to create an environment wrapper that bridges the gap between the game and agents. Your environment should inherit from the `Env` class in `rlcard/envs/env.py`.

```mermaid
classDiagram
    class Env {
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
    
    class NewGameEnv {
        +state_shape
        +action_shape
        +_extract_state(state)
        +_decode_action(action_id)
        +_get_legal_actions()
    }
    
    Env <|-- NewGameEnv
    NewGameEnv --> NewGame: wraps
```

Sources: [docs/adding-new-environments.md:4-4]()

### Key Environment Methods to Implement

- `_extract_state(state)`: Convert the game's internal state representation into a format suitable for agents. This typically includes:
  - A numerical observation vector
  - A mask for legal actions
  - Raw state information if needed

- `_decode_action(action_id)`: Convert an agent's numerical action ID into the corresponding game action

- `get_payoffs()`: Calculate the final rewards for all players

Additionally, you'll need to define:
- `state_shape`: The shape of the observation vector
- `action_shape`: The shape of the action space

Sources: [docs/adding-new-environments.md:4-4]()

## Step 3: Registering the Environment

The final step is to register your environment in the RLCard framework. This makes it available through the `rlcard.make()` function.

Add a registration entry to `rlcard/envs/__init__.py`:

```python
register(
    env_id='your-game-name',
    entry_point='rlcard.envs.your_game:YourGameEnv',
)
```

Where:
- `env_id`: The identifier used to create the environment (e.g., 'blackjack', 'uno')
- `entry_point`: The import path to your environment class

Sources: [rlcard/envs/__init__.py:6-49](), [docs/adding-new-environments.md:5-5]()

### Example Registration Entries

Here are examples of existing environment registrations:

| Environment ID | Entry Point |
|----------------|-------------|
| blackjack | rlcard.envs.blackjack:BlackjackEnv |
| doudizhu | rlcard.envs.doudizhu:DoudizhuEnv |
| limit-holdem | rlcard.envs.limitholdem:LimitholdemEnv |
| uno | rlcard.envs.uno:UnoEnv |
| gin-rummy | rlcard.envs.gin_rummy:GinRummyEnv |

Sources: [rlcard/envs/__init__.py:6-49]()

## Environment Interaction Flow

Understanding the flow of information between agents, environments, and games is essential for implementing a new environment:

```mermaid
sequenceDiagram
    participant Agent
    participant Environment
    participant Game
    
    Note over Environment: Environment creation
    Environment->>Game: Create game instance
    
    Note over Environment: Reset
    Environment->>Game: init_game()
    Game-->>Environment: initial_state, first_player_id
    Environment->>Environment: _extract_state(state)
    Environment-->>Agent: observation, legal_actions
    
    Note over Environment: Game loop
    Agent->>Environment: step(action_id)
    Environment->>Environment: _decode_action(action_id)
    Environment->>Game: step(action)
    Game-->>Environment: next_state, next_player_id
    Environment->>Environment: _extract_state(next_state)
    Environment-->>Agent: observation, legal_actions
    
    Note over Environment: Game end
    Environment->>Game: is_over()
    Game-->>Environment: True
    Environment->>Game: get_payoffs()
    Game-->>Environment: payoffs
    Environment-->>Agent: final_payoffs
```

Sources: [docs/adding-new-environments.md:3-5]()

## Testing Your New Environment

To verify that your environment is properly implemented and registered:

```python
import rlcard
env = rlcard.make('your-environment-id')  # Should create your environment
```

For more thorough testing, try running a complete game using a random agent:

```python
import rlcard
from rlcard.agents import RandomAgent

env = rlcard.make('your-environment-id')
agent = RandomAgent(num_actions=env.num_actions)
env.set_agents([agent for _ in range(env.num_players)])

state, player_id = env.reset()
while not env.is_over():
    action = agent.step(state)
    state, player_id = env.step(action)
```

Sources: [docs/adding-new-environments.md:7-11]()

## Best Practices

When implementing new environments, consider the following:

1. **State Representation**: Design your state representation to include all information needed for decision-making while maintaining a reasonable dimensionality.

2. **Action Space**: Define a consistent mapping between action IDs and game actions.

3. **Documentation**: Document your state and action representations for other users.

4. **Consistency**: Follow the existing patterns in RLCard for compatibility with the framework.

5. **Test with Multiple Agents**: Verify your environment works with different agent types.

6. **Performance**: Consider optimizing computationally intensive operations, particularly in the state extraction process.

Sources: [docs/adding-new-environments.md]()

## Complete Implementation Flow

This diagram summarizes the entire process of adding a new environment:

```mermaid
graph TD
    subgraph "Development Process"
        step1["1. Implement Game Logic"] --> step2["2. Create Environment Wrapper"]
        step2 --> step3["3. Register Environment"]
        step3 --> step4["4. Test Environment"]
    end
    
    subgraph "Game Implementation"
        step1 --> gameClass["Game Class"]
        gameClass --> gameComponents["Round, Dealer, Judger, Player"]
        gameClass --> gameMethods["init_game(), step(), get_state(), etc."]
    end
    
    subgraph "Environment Implementation"
        step2 --> envClass["Environment Class"]
        envClass --> envMethods["_extract_state(), _decode_action(), etc."]
        envClass --> stateShape["Define state_shape and action_shape"]
    end
    
    subgraph "Registration"
        step3 --> registerCall["register(env_id, entry_point)"]
        registerCall --> initPy["Add to rlcard/envs/__init__.py"]
    end
    
    subgraph "Testing"
        step4 --> makeCall["rlcard.make(env_id)"]
        step4 --> runGame["Run complete game with agents"]
    end
```

Sources: [docs/adding-new-environments.md](), [rlcard/envs/__init__.py]()

By following this guide, you can successfully implement and integrate a new card game environment into the RLCard framework, making it available for reinforcement learning research.

---

# Page: Implementing New Agents

# Implementing New Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/algorithms.md](docs/algorithms.md)
- [docs/high-level-design.md](docs/high-level-design.md)
- [rlcard/agents/dqn_agent.py](rlcard/agents/dqn_agent.py)
- [rlcard/agents/nfsp_agent.py](rlcard/agents/nfsp_agent.py)
- [rlcard/agents/random_agent.py](rlcard/agents/random_agent.py)
- [tests/agents/test_nfsp.py](tests/agents/test_nfsp.py)

</details>



This guide provides a detailed walkthrough for implementing new reinforcement learning agents in the RLCard framework. It covers the standard agent interface, required components, and best practices for creating both basic and sophisticated agents. For information about using existing agents, see [Reinforcement Learning Agents](#4) and for details on extending environments, see [Adding New Environments](#7.1).

## Agent Interface

All agents in RLCard follow a common interface to ensure they can interact properly with environments. When implementing a new agent, you must adhere to this interface.

```mermaid
classDiagram
    class Agent {
        +use_raw: boolean
        +step(state): action
        +eval_step(state): action, info
        +feed(transition_tuple)
    }

    class RandomAgent {
        +use_raw: boolean
        +step(state): action
        +eval_step(state): action, info
    }

    class DQNAgent {
        +use_raw: boolean
        +q_estimator: Estimator
        +target_estimator: Estimator
        +memory: Memory
        +step(state): action
        +eval_step(state): action, info
        +feed(transition_tuple)
        +predict(state): q_values
        +train(): loss
        +save_checkpoint(path)
    }

    class NFSPAgent {
        +use_raw: boolean
        +policy_network: AveragePolicyNetwork
        +_rl_agent: DQNAgent
        +_reservoir_buffer: ReservoirBuffer
        +step(state): action
        +eval_step(state): action, info
        +feed(transition_tuple)
        +train_sl(): loss
        +save_checkpoint(path)
    }

    Agent <|-- RandomAgent
    Agent <|-- DQNAgent
    Agent <|-- NFSPAgent
```

### Core Interface Methods

At minimum, every agent must implement:

1. **`step(state)`**: Takes the current game state and returns an action to execute during training. The state is a dictionary containing:
   - `obs`: Numerical representation of the state
   - `legal_actions`: Dictionary of valid actions

2. **`eval_step(state)`**: Similar to `step()` but used during evaluation. Returns both an action and additional information (like action probabilities).

3. **`feed(ts)`** (for learning agents): Accepts a transition tuple to store experience and update the agent. The transition typically contains:
   - Current state
   - Action taken
   - Reward received
   - Next state
   - Whether the episode is done

4. **`use_raw`**: A boolean property indicating whether the agent expects raw game states or processed observations.

Sources: [rlcard/agents/random_agent.py:4-47](), [rlcard/agents/dqn_agent.py:41-63](), [rlcard/agents/nfsp_agent.py:36-69]()

## Agent Types and Structures

The RLCard framework supports various agent types, from simple rule-based agents to complex learning-based agents.

```mermaid
graph TD
    subgraph "Agent Types"
        agent["Agent Interface"]
        simple["Simple Agents"]
        learning["Learning Agents"]
        selfplay["Self-play Agents"]
    end

    agent --> simple
    agent --> learning
    agent --> selfplay
    
    subgraph "Simple Implementations"
        random["RandomAgent"]
        rule["Rule-based Agents"]
    end
    
    subgraph "Learning Implementations"
        dqn["DQNAgent"]
        dmc["DMC"]
    end
    
    subgraph "Self-play Implementations"
        nfsp["NFSPAgent"]
        cfr["CFR Agents"]
    end
    
    simple --> random
    simple --> rule
    learning --> dqn
    learning --> dmc
    selfplay --> nfsp
    selfplay --> cfr
```

### Simple Agents

Simple agents like the `RandomAgent` require minimal implementation:

```mermaid
classDiagram
    class RandomAgent {
        +use_raw: boolean
        +num_actions: int
        +step(state): action
        +eval_step(state): action, info
    }
```

These agents don't maintain state or learn from experiences, making them straightforward to implement.

Sources: [rlcard/agents/random_agent.py:4-47]()

### Learning Agents

Learning agents like `DQNAgent` have more complex structures with multiple components:

```mermaid
classDiagram
    class DQNAgent {
        +use_raw: boolean
        +q_estimator: Estimator
        +target_estimator: Estimator
        +memory: Memory
        +total_t: int
        +train_t: int
        +epsilons: array
        +step(state): action
        +eval_step(state): action, info
        +feed(transition_tuple)
        +predict(state): q_values
        +train(): loss
        +update_target_network()
        +save_checkpoint(path)
    }

    class Estimator {
        +qnet: EstimatorNetwork
        +optimizer: Adam
        +predict_nograd(state): q_values
        +update(state, action, target): loss
    }

    class EstimatorNetwork {
        +fc_layers: Sequential
        +forward(state): q_values  
    }

    class Memory {
        +memory: list
        +save(state, action, reward, next_state, legal_actions, done)
        +sample(): batch
    }

    DQNAgent --> Estimator: contains
    DQNAgent --> Memory: contains
    Estimator --> EstimatorNetwork: contains
```

Learning agents require:
- Neural networks for function approximation
- Memory buffers for experience replay
- Training mechanisms to learn from experiences

Sources: [rlcard/agents/dqn_agent.py:41-564]()

## Implementing a Basic Agent

Let's walk through implementing a minimal agent that adheres to the RLCard interface.

### Example: Random Agent Implementation

The `RandomAgent` provides a good template for understanding the minimal requirements:

1. **Initialize the agent**:
   - Set `use_raw` to `False` to use processed state observations
   - Store any required parameters

2. **Implement the `step` method**:
   - Take a state dictionary as input
   - Return a valid action from the legal actions

3. **Implement the `eval_step` method**:
   - Similar to `step`, but also return information (e.g., action probabilities)

Sources: [rlcard/agents/random_agent.py:4-47]()

## Implementing a Learning Agent

Learning agents like DQN require more components and a more complex implementation.

### Core Components for Learning Agents

1. **Neural Network Models**:
   - Define network architecture in a class (like `EstimatorNetwork`)
   - Implement forward pass to compute predictions

2. **Memory/Replay Buffer**:
   - Create a buffer to store transitions
   - Implement sampling mechanism for batch updates

3. **Training Mechanism**:
   - Implement experience collection (in `step` and `feed` methods)
   - Create training loop for updating networks

### DQN Agent Structure

The DQN agent demonstrates a typical learning agent structure:

```mermaid
sequenceDiagram
    participant Environment
    participant DQNAgent
    participant Memory
    participant QNetwork
    participant TargetNetwork
    
    Environment->>DQNAgent: state
    DQNAgent->>QNetwork: predict(state)
    QNetwork-->>DQNAgent: Q-values
    DQNAgent->>DQNAgent: select action (epsilon-greedy)
    DQNAgent-->>Environment: action
    Environment->>DQNAgent: feed(transition)
    DQNAgent->>Memory: save(transition)
    
    alt training step
        DQNAgent->>Memory: sample batch
        Memory-->>DQNAgent: transitions
        DQNAgent->>QNetwork: update(states, actions, targets)
        DQNAgent->>TargetNetwork: update periodically
    end
```

Key components and methods:

1. **State Processing**: Convert game state to neural network input
2. **Action Selection**: Choose actions based on Q-values and exploration policy
3. **Memory Management**: Store and sample transitions
4. **Network Updates**: Train networks using sampled batches
5. **Target Network**: Stabilize training with periodic target updates

Sources: [rlcard/agents/dqn_agent.py:126-240](), [rlcard/agents/dqn_agent.py:333-457](), [rlcard/agents/dqn_agent.py:496-538]()

## Advanced Agent Implementation

More sophisticated agents like NFSP combine multiple neural networks and training mechanisms.

### NFSP Agent Structure

```mermaid
classDiagram
    class NFSPAgent {
        +use_raw: boolean
        +policy_network: AveragePolicyNetwork
        +_rl_agent: DQNAgent
        +_reservoir_buffer: ReservoirBuffer
        +total_t: int
        +train_t: int
        +_mode: string
        +step(state): action
        +eval_step(state): action, info
        +feed(transition_tuple)
        +train_sl(): loss
        +sample_episode_policy()
        +save_checkpoint(path)
    }

    class AveragePolicyNetwork {
        +mlp: Sequential
        +forward(state): log_probs
    }

    class DQNAgent {
        +q_estimator: Estimator
        +memory: Memory
        +step(state): action
        +train(): loss
    }

    class ReservoirBuffer {
        +_data: list
        +add(element)
        +sample(num_samples): batch
    }

    NFSPAgent --> AveragePolicyNetwork: contains
    NFSPAgent --> DQNAgent: contains
    NFSPAgent --> ReservoirBuffer: contains
```

NFSP combines:
- A DQN agent for best-response policy
- An average-policy network trained with supervised learning
- A reservoir buffer for storing state-action pairs
- Mode switching between exploration and exploitation

Sources: [rlcard/agents/nfsp_agent.py:36-375]()

## Checkpointing and Loading

For practical usage, agents should support saving and loading trained models:

1. **Implement `checkpoint_attributes`**:
   - Return a dictionary containing all state needed to recreate the agent
   - Include model weights, optimizer states, hyperparameters, etc.

2. **Implement `save_checkpoint`**:
   - Save the checkpoint attributes to a file

3. **Implement `from_checkpoint`**:
   - Class method to reconstruct an agent from saved attributes

```mermaid
sequenceDiagram
    participant Client as Training Code
    participant Agent
    participant FileSystem
    
    Client->>Agent: save_checkpoint(path)
    Agent->>Agent: checkpoint_attributes()
    Agent->>FileSystem: torch.save(attributes)
    
    Client->>Agent: from_checkpoint(checkpoint)
    Agent->>Agent: construct new agent
    Agent->>Agent: restore state
    Agent-->>Client: restored agent
```

Sources: [rlcard/agents/dqn_agent.py:258-331](), [rlcard/agents/nfsp_agent.py:306-374]()

## Best Practices

When implementing new agents, consider these best practices:

1. **Follow the Interface**:
   - Ensure your agent implements all required methods
   - Maintain consistent behavior with other agents

2. **Modular Design**:
   - Separate neural networks, memory, and agent logic
   - Use helper classes for complex components

3. **Clear Documentation**:
   - Document hyperparameters and their effects
   - Explain training procedures and expected performance

4. **Comprehensive Testing**:
   - Write unit tests to verify agent behavior
   - Include integration tests with environments

5. **Performance Considerations**:
   - Optimize memory usage for large replay buffers
   - Consider GPU acceleration for neural networks
   - Implement efficient state/action processing

Sources: [CONTRIBUTING.md:1-32](), [docs/high-level-design.md:27-29](), [tests/agents/test_nfsp.py:1-48]()

## Example Agent Implementation Workflow

When creating a new agent, follow this general workflow:

1. Define the agent class that implements the core interface
2. Create necessary helper classes (networks, buffers, etc.)
3. Implement training and evaluation logic
4. Add checkpointing and loading functionality
5. Test with various environments
6. Document usage and performance

For complex algorithms, consider starting with a simplified version and incrementally adding features until the full algorithm is implemented.

Sources: [docs/algorithms.md:1-23](), [CONTRIBUTING.md:11-20]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/algorithms.md](docs/algorithms.md)
- [docs/high-level-design.md](docs/high-level-design.md)
- [rlcard/agents/cfr_agent.py](rlcard/agents/cfr_agent.py)
- [tests/__init__.py](tests/__init__.py)
- [tests/agents/test_cfr.py](tests/agents/test_cfr.py)

</details>



This document outlines the process and best practices for contributing to the RLCard project. It provides guidelines for developers who want to add new features, fix bugs, or improve the codebase. For specific information on adding new environments or implementing new agents, please refer to [Adding New Environments](#7.1) and [Implementing New Agents](#7.2).

## 1. Contribution Overview

RLCard welcomes contributions in several areas, including bug fixes, new features, and improvements to existing components. Before making significant contributions, we recommend contacting the maintainers at daochen.zha@tamu.edu or khlai@tamu.edu to discuss your ideas.

### 1.1 Current Roadmap Priorities

According to the project roadmap, the following areas are currently prioritized for contribution:

- **Game-Specific Configurations**: Extending support for game-specific parameters beyond the current implementation in Blackjack
- **Rule-based Agents and Pre-trained Models**: Developing benchmark agents and models
- **New Games and Algorithms**: Implementing additional card games and reinforcement learning algorithms
- **Hyperparameter Search**: Finding optimal hyperparameters for each environment

Sources: [CONTRIBUTING.md:5-9]()

## 2. Contribution Process

The following diagram illustrates the typical workflow for contributing to RLCard:

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone to Local"]
    B --> C["Create Branch"]
    C --> D["Make Changes"]
    D --> E["Write Tests"]
    E --> F["Run Tests"]
    F -- "Tests Pass" --> G["Commit Changes"]
    F -- "Tests Fail" --> D
    G --> H["Push to Fork"]
    H --> I["Create Pull Request"]
    I --> J["Code Review"]
    J -- "Changes Requested" --> D
    J -- "Approved" --> K["Merge to Main"]
```

### 2.1 Creating a Pull Request

1. **Fork** the RLCard repository to your GitHub account
2. **Clone** the forked repository to your local machine
3. **Make changes** in your local environment
4. **Commit and push** changes to your fork
5. **Create a pull request** to merge your changes into the main RLCard repository

Sources: [CONTRIBUTING.md:11-19]()

## 3. Testing Requirements

RLCard uses the `unittest` framework for testing. Contributors should write tests for any new features or bug fixes before submitting a pull request.

### 3.1 Test Structure

```mermaid
classDiagram
    class TestCase {
        +setUp()
        +tearDown()
        +test_method1()
        +test_method2()
    }
    
    class unittest.TestCase {
        +assertEqual()
        +assertTrue()
        +assertIn()
        +assertRaises()
    }
    
    TestCase --|> unittest.TestCase
```

### 3.2 Example Test Implementation

Tests should be organized in the `tests/` directory, following the structure of the main codebase. For example, tests for agents should be placed in `tests/agents/`, tests for environments in `tests/envs/`, and so on.

The CFR agent test example demonstrates proper test structure:

```python
def test_train(self):
    env = rlcard.make('leduc-holdem', config={'allow_step_back':True})
    agent = CFRAgent(env, model_path='experiments/cfr_model')

    for _ in range(100):
        agent.train()

    state = {'obs': np.array([1., 1., 0., 0., 0., 0.]), 
             'legal_actions': {0: None, 2: None}, 
             'raw_legal_actions': ['call', 'fold']}
    action, _ = agent.eval_step(state)

    self.assertIn(action, [0, 2])
```

Sources: [tests/agents/test_cfr.py:9-20](), [CONTRIBUTING.md:21-23]()

## 4. Adding Configurable Game Environments

When adding new game environments or extending existing ones with configuration options, follow these guidelines:

### 4.1 Configuration Integration Flow

```mermaid
flowchart TD
    A["Define DEFAULT_GAME_CONFIG"] --> B["Update Environment Class"]
    B --> C["Modify Game Implementation"]
    C --> D["Add to supported_envs"]
    D --> E["Example Usage"]
    
    subgraph "Example Implementation"
        F["config = {'game_player_num': 2}"]
        G["env = rlcard.make('blackjack', config=config)"]
    end
```

### 4.2 Implementation Steps

1. **Define default configuration**: Add a `DEFAULT_GAME_CONFIG` dictionary in your environment file with keys prefixed with `game_`
2. **Update environment class**: Modify the environment to use configuration parameters
3. **Modify game implementation**: Update game logic to handle configurable parameters
4. **Register environment**: Add your game to the `supported_envs` list in the `Env` class
5. **Document usage**: Provide examples of how to use the configuration options

Sources: [CONTRIBUTING.md:25-31]()

## 5. Code Structure and Integration

When adding new components to RLCard, it's important to understand how the different parts of the system interact.

### 5.1 Component Relationship Diagram

```mermaid
flowchart TD
    A["Environment"] --> B["Game"]
    B --> C["Dealer"]
    B --> D["Judger"]
    B --> E["Player"]
    B --> F["Round"]
    
    G["Agent"] --> H["DQNAgent"]
    G --> I["NFSPAgent"]
    G --> J["CFRAgent"]
    G --> K["RandomAgent"]
    G --> L["RuleBasedAgent"]
    
    M["Client Code"] --> A
    M --> G
    A <--> G
```

### 5.2 New Component Integration

When developing new components (agents, environments, etc.), ensure they follow the established interfaces:

```mermaid
classDiagram
    class Env {
        +game
        +reset()
        +step(action)
        +step_back()
        +set_agents(agents)
        +run(is_training)
        +get_payoffs()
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
    
    class Agent {
        +step(state)
        +eval_step(state)
        +feed(ts)
    }
    
    Env "1" --> "1" Game : contains
    Env "1" --> "n" Agent : uses
```

Sources: [docs/high-level-design.md:4-28]()

## 6. Best Practices for Code Style

### 6.1 Code Organization

- Keep your code modular and focused on single responsibilities
- Follow the existing patterns in the codebase
- Use meaningful variable and function names
- Include docstrings for all classes and methods
- Add type hints where appropriate

### 6.2 Example Class Structure

```mermaid
classDiagram
    class CFRAgent {
        -policy: defaultdict
        -average_policy: defaultdict
        -regrets: defaultdict
        -iteration: int
        +train()
        +traverse_tree(probs, player_id)
        +update_policy()
        +regret_matching(obs)
        +action_probs(obs, legal_actions, policy)
        +eval_step(state)
        +get_state(player_id)
        +save()
        +load()
    }
```

Sources: [rlcard/agents/cfr_agent.py:9-221]()

## 7. Frequently Asked Questions

**Q: How do I get started with contributing?**
A: Start by forking the repository, finding an issue to work on (or creating one), and discussing your approach with maintainers.

**Q: Do I need to write tests for my contribution?**
A: Yes, all new features and bug fixes should include associated tests.

**Q: What should I do if I'm unsure about my implementation?**
A: Create a draft pull request and ask for early feedback from maintainers.

**Q: How can I contribute if I'm not familiar with reinforcement learning?**
A: Documentation improvements, bug fixes, and test coverage are valuable contributions that don't require deep RL knowledge.

Sources: [CONTRIBUTING.md:1-2]()
# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PokerRL/game/InteractiveGame.py](PokerRL/game/InteractiveGame.py)
- [PokerRL/game/_/rl_env/game_rules.py](PokerRL/game/_/rl_env/game_rules.py)
- [PokerRL/game/games.py](PokerRL/game/games.py)
- [PokerRL/rl/base_cls/EvalAgentBase.py](PokerRL/rl/base_cls/EvalAgentBase.py)

</details>



PokerRL is a framework for developing and evaluating reinforcement learning agents for poker games. This document introduces the core components and architecture of the framework, providing a foundation for understanding how the various parts interact.

## Purpose and Scope

The PokerRL framework enables:
- Implementation of various poker game variants (Leduc, Holdem, etc.)
- Development of reinforcement learning agents for poker
- Evaluation and comparison of different agents
- Interactive gameplay between humans and AI agents

For detailed information about specific system components, refer to [System Architecture](#1.1), [Poker Game Environment](#2), and [Agent Evaluation Framework](#3).

## High-Level Architecture

The framework is organized into three main layers:

```mermaid
graph TD
    subgraph "Game Environment Layer"
        PokerEnv["PokerEnv Base Class"]
        GameRules["Game Rules"]
        Games["Game Variants"]
    end
    
    subgraph "Agent Layer"
        EvalAgent["EvalAgentBase"]
        ConcreteAgents["Concrete Agent Implementations"]
    end
    
    subgraph "Interaction Layer"
        InteractiveGame["Interactive Game Interface"]
    end
    
    GameRules --> PokerEnv
    PokerEnv --> Games
    Games --> EvalAgent
    EvalAgent --> ConcreteAgents
    Games --> InteractiveGame
    ConcreteAgents --> InteractiveGame
```

**System Layers Overview Diagram**

Sources: [PokerRL/game/games.py](), [PokerRL/rl/base_cls/EvalAgentBase.py](), [PokerRL/game/InteractiveGame.py]()

## Key Components

### Game Environment

The game environment defines the rules and mechanics of different poker variants. It consists of:

```mermaid
classDiagram
    class PokerEnv {
        <<abstract>>
    }
    
    class GameRules {
        <<interface>>
        +get_hand_rank()
        +get_lut_holder()
    }
    
    class BettingStructure {
        <<interface>>
    }
    
    class LeducRules {
        +N_HOLE_CARDS = 1
        +N_RANKS = 3
        +N_SUITS = 2
    }
    
    class HoldemRules {
        +N_HOLE_CARDS = 2
        +N_RANKS = 13
        +N_SUITS = 4
    }
    
    class LimitPokerEnv {
        +Fixed bet sizes
    }
    
    class NoLimitPokerEnv {
        +Variable bet sizes
    }
    
    PokerEnv <|-- GameRules
    PokerEnv <|-- BettingStructure
    
    GameRules <|-- LeducRules
    GameRules <|-- HoldemRules
    
    BettingStructure <|-- LimitPokerEnv
    BettingStructure <|-- NoLimitPokerEnv
```

**Game Environment Class Hierarchy Diagram**

Sources: [PokerRL/game/games.py:18-269](), [PokerRL/game/_/rl_env/game_rules.py:15-312]()

### Game Variants

The framework implements several poker game variants through multiple inheritance, combining game rules and betting structures:

| Game Variant | Rules | Betting Structure |
|--------------|-------|-------------------|
| StandardLeduc | LeducRules | LimitPokerEnv |
| BigLeduc | BigLeducRules | LimitPokerEnv |
| NoLimitLeduc | LeducRules | NoLimitPokerEnv |
| DiscretizedNLLeduc | LeducRules | DiscretizedPokerEnv |
| LimitHoldem | HoldemRules | LimitPokerEnv |
| NoLimitHoldem | HoldemRules | NoLimitPokerEnv |
| DiscretizedNLHoldem | HoldemRules | DiscretizedPokerEnv |
| Flop5Holdem | FlopHoldemRules | LimitPokerEnv |

Sources: [PokerRL/game/games.py:18-252]()

### Agent Evaluation Framework

The agent evaluation system provides a standardized interface for evaluating different reinforcement learning agents:

```mermaid
classDiagram
    class EvalAgentBase {
        +_internal_env_wrapper
        +get_action()
        +get_a_probs()
        +state_dict()
        +load_state_dict()
        +update_weights()
    }
    
    class ConcreteAgent {
        -neural_net
        +_state_dict()
        +_load_state_dict()
        +get_action()
    }
    
    class PokerEnv {
        +step()
        +reset()
        +render()
    }
    
    EvalAgentBase <|-- ConcreteAgent
    EvalAgentBase --> PokerEnv : contains
```

**Agent Evaluation System Diagram**

Sources: [PokerRL/rl/base_cls/EvalAgentBase.py:9-170]()

The `EvalAgentBase` class serves as the foundation for implementing evaluation agents:
- Maintains an internal environment wrapper
- Provides methods for querying agent actions and probabilities
- Handles state management (saving/loading agent states)
- Standardizes the interface for different agent implementations

## Interactive Gameplay

The framework allows humans to play against AI agents through the `InteractiveGame` class:

```mermaid
sequenceDiagram
    participant Human
    participant InteractiveGame
    participant PokerEnv
    participant EvalAgent
    
    Human->>InteractiveGame: start_to_play()
    loop Game rounds
        InteractiveGame->>PokerEnv: reset()
        InteractiveGame->>EvalAgent: reset(deck_state_dict)
        
        loop Until episode done
            InteractiveGame->>PokerEnv: Get current_player
            
            alt Human player's turn
                InteractiveGame->>Human: Ask for action
                Human->>InteractiveGame: Provide action
                InteractiveGame->>PokerEnv: step(action)
                InteractiveGame->>EvalAgent: notify_of_action()
            else AI player's turn
                InteractiveGame->>EvalAgent: get_action()
                EvalAgent->>InteractiveGame: Return action
                InteractiveGame->>PokerEnv: step(action)
            end
            
            InteractiveGame->>PokerEnv: render()
            InteractiveGame->>Human: Display current state
        end
        
        InteractiveGame->>Human: Display results
    end
```

**Interactive Gameplay Sequence Diagram**

Sources: [PokerRL/game/InteractiveGame.py:7-126]()

## System Data Flow

The following diagram illustrates the data flow within the PokerRL system:

```mermaid
flowchart LR
    subgraph Environment
        GameState["Game State"]
        Rules["Game Rules"]
        PlayerState["Player State"]
    end
    
    subgraph Agent
        Policy["Policy"]
        ActionSelection["Action Selection"]
        StateRepresentation["State Representation"]
    end
    
    subgraph Interface
        HumanInput["Human Input"]
        DisplayState["Display State"]
    end
    
    GameState -->|"Observation"| StateRepresentation
    StateRepresentation -->|"State Features"| Policy
    Policy -->|"Action Probabilities"| ActionSelection
    ActionSelection -->|"Selected Action"| GameState
    
    GameState -->|"Render"| DisplayState
    HumanInput -->|"Action"| GameState
    
    Rules -->|"Hand Evaluation"| GameState
    GameState -->|"Rewards"| PlayerState
```

**System Data Flow Diagram**

Sources: [PokerRL/rl/base_cls/EvalAgentBase.py](), [PokerRL/game/games.py](), [PokerRL/game/InteractiveGame.py]()

## Environment Registration

The framework provides a registry of available poker environments through the `ALL_ENVS` list:

```mermaid
flowchart TD
    ALL_ENVS["ALL_ENVS Registry"] --> SL["StandardLeduc"]
    ALL_ENVS --> BL["BigLeduc"]
    ALL_ENVS --> NLL["NoLimitLeduc"]
    ALL_ENVS --> DNLL["DiscretizedNLLeduc"]
    ALL_ENVS --> LH["LimitHoldem"]
    ALL_ENVS --> NLH["NoLimitHoldem"]
    ALL_ENVS --> DNLH["DiscretizedNLHoldem"]
    ALL_ENVS --> F5H["Flop5Holdem"]
    
    subgraph Instantiation
        EnvClass["env_cls"] --> InstantiateEnv["Instantiate Environment"]
        EnvArgs["env_args"] --> InstantiateEnv
        InstantiateEnv --> GetLUT["Get LUT Holder"]
        GetLUT --> InitEnv["Initialize Environment"]
    end
```

**Environment Registration and Instantiation Diagram**

Sources: [PokerRL/game/games.py:260-269]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PokerRL/game/InteractiveGame.py](PokerRL/game/InteractiveGame.py)
- [PokerRL/game/games.py](PokerRL/game/games.py)
- [PokerRL/rl/base_cls/EvalAgentBase.py](PokerRL/rl/base_cls/EvalAgentBase.py)

</details>



## Purpose & Scope

This document describes the high-level architecture of the PokerRL framework, detailing how the different components interact to provide a system for developing and evaluating reinforcement learning agents for poker games. For information about specific game rule implementations, see [Game Rules](#2.1); for details on agent evaluation, see [Agent Evaluation Framework](#3).

## High-Level Architecture Overview

PokerRL is organized into three primary architectural layers that work together to create a flexible framework for poker reinforcement learning.

```mermaid
graph TD
    subgraph "Game Environment Layer"
        PokerEnv["PokerEnv Base Class"]
        GameRules["Game Rules"]
        Games["Game Variants"]
    end
    
    subgraph "Agent Layer"
        EvalAgent["EvalAgentBase"]
        ConcreteAgents["Concrete Agent Implementations"]
    end
    
    subgraph "Interaction Layer"
        InteractiveGame["InteractiveGame"]
    end
    
    GameRules --> PokerEnv
    PokerEnv --> Games
    Games --> EvalAgent
    EvalAgent --> ConcreteAgents
    Games --> InteractiveGame
    ConcreteAgents --> InteractiveGame
```

**Layer Responsibilities:**
1. **Game Environment Layer**: Defines poker game rules, mechanics, and variants
2. **Agent Layer**: Provides a framework for implementing and evaluating RL agents
3. **Interaction Layer**: Enables human-AI gameplay and visualization

Sources: [PokerRL/game/games.py:1-270](), [PokerRL/rl/base_cls/EvalAgentBase.py:1-171](), [PokerRL/game/InteractiveGame.py:1-127]()

## Game Environment Structure

The game environment in PokerRL uses multiple inheritance to combine poker variants with betting structures.

```mermaid
classDiagram
    class "PokerEnv" {
        <<abstract>>
        +step()
        +reset()
        +render()
    }
    
    class "GameRules" {
        <<interface>>
        +get_hand_rank()
        +get_lut_holder()
    }
    
    class "BettingStructure" {
        <<interface>>
        +_adjust_raise()
    }
    
    class "LeducRules" {
        +N_HOLE_CARDS = 1
        +N_RANKS = 3
        +N_SUITS = 2
    }
    
    class "HoldemRules" {
        +N_HOLE_CARDS = 2
        +N_RANKS = 13
        +N_SUITS = 4
    }
    
    class "LimitPokerEnv" {
        +Fixed bet sizes
        +MAX_N_RAISES_PER_ROUND
    }
    
    class "NoLimitPokerEnv" {
        +Variable bet sizes
    }
    
    class "StandardLeduc" {
        +SMALL_BLIND = 0
        +BIG_BLIND = 0
        +ANTE = 1
    }
    
    class "NoLimitHoldem" {
        +SMALL_BLIND = 50
        +BIG_BLIND = 100
        +ANTE = 0
    }
    
    GameRules <|-- LeducRules
    GameRules <|-- HoldemRules
    
    BettingStructure <|-- LimitPokerEnv
    BettingStructure <|-- NoLimitPokerEnv
    
    LeducRules <|-- StandardLeduc
    LimitPokerEnv <|-- StandardLeduc
    
    HoldemRules <|-- NoLimitHoldem
    NoLimitPokerEnv <|-- NoLimitHoldem
```

The game environment uses a registry pattern with the `ALL_ENVS` list to maintain all available game variants. When a game is instantiated, it combines a specific set of rules (e.g., LeducRules, HoldemRules) with a betting structure (e.g., LimitPokerEnv, NoLimitPokerEnv).

Sources: [PokerRL/game/games.py:15-269]()

## Agent Evaluation Framework

The agent evaluation framework is centered around the `EvalAgentBase` class, which provides a standardized interface for interacting with reinforcement learning agents.

```mermaid
classDiagram
    class "EvalAgentBase" {
        +_internal_env_wrapper
        +get_action()
        +get_a_probs()
        +state_dict()
        +load_state_dict()
        +update_weights()
        +notify_of_action()
        +reset()
    }
    
    class "ConcreteAgent" {
        -neural_net
        +_state_dict()
        +_load_state_dict()
        +get_action()
    }
    
    class "EnvWrapper" {
        +env
        +step()
        +reset()
        +state_dict()
        +load_state_dict()
    }
    
    EvalAgentBase <|-- ConcreteAgent : "extends"
    EvalAgentBase *-- EnvWrapper : "has-a"
```

The `EvalAgentBase` class wraps an agent with its own internal environment, providing a standard API for querying the agent's behavior. Key features include:

1. **Action Selection**: Methods for getting actions and action probabilities
2. **State Management**: Methods for saving and loading agent state
3. **Environment Interaction**: Methods for notifying the agent of actions and resetting the environment
4. **Weight Updates**: Methods for updating the agent's weights with new data

Each concrete agent implementation subclasses `EvalAgentBase` and implements specific learning algorithms.

Sources: [PokerRL/rl/base_cls/EvalAgentBase.py:9-170]()

## Interactive Gameplay System

The `InteractiveGame` class facilitates play between human players and AI agents or between multiple human players.

```mermaid
sequenceDiagram
    participant "Human" as Human
    participant "InteractiveGame" as InteractiveGame
    participant "Environment" as PokerEnv
    participant "EvalAgent" as EvalAgent
    
    Human->>InteractiveGame: start_to_play()
    InteractiveGame->>PokerEnv: reset()
    InteractiveGame->>EvalAgent: reset(deck_state_dict)
    InteractiveGame->>PokerEnv: render()
    
    loop Until game is done
        InteractiveGame->>PokerEnv: Get current_player
        
        alt Human player's turn
            InteractiveGame->>Human: human_api_ask_action()
            Human->>InteractiveGame: Provide action
            InteractiveGame->>EvalAgent: notify_of_processed_tuple_action()
        else AI player's turn
            InteractiveGame->>EvalAgent: get_action_frac_tuple()
            EvalAgent->>InteractiveGame: Return action
        end
        
        InteractiveGame->>PokerEnv: _step(processed_action)
        InteractiveGame->>PokerEnv: render()
        
        alt Game is done
            InteractiveGame->>InteractiveGame: Update winnings_per_seat
            InteractiveGame->>Human: Display results
        end
    end
```

The interactive gameplay system manages the following components:

1. **Environment Setup**: Creates and resets the poker environment
2. **Turn Management**: Determines whose turn it is and processes actions
3. **Agent Interaction**: Queries the agent for actions when it's the AI's turn
4. **User Interface**: Renders the game state and processes human input
5. **Game Tracking**: Keeps track of winnings and game progression

Sources: [PokerRL/game/InteractiveGame.py:7-127]()

## System Data Flow

The following diagram illustrates how data flows between the different components during a typical interaction:

```mermaid
flowchart TD
    subgraph "Game State"
        GameEnv["PokerEnv Instance"]
        Deck["Card Deck"]
        PlayerInfo["Player Information"]
        BettingInfo["Betting Information"]
    end
    
    subgraph "Agent Processing"
        EvalAgentBase["EvalAgentBase"]
        InternalEnv["_internal_env_wrapper"]
        Policy["Agent Policy"]
    end
    
    subgraph "User Interface"
        InteractiveGame["InteractiveGame"]
        Rendering["Game Rendering"]
        UserInput["User Input Processing"]
    end
    
    GameEnv ---|"state_dict()"| InternalEnv
    GameEnv ---|"render()"| Rendering
    InternalEnv ---|"observations"| Policy
    Policy ---|"get_action()"| EvalAgentBase
    EvalAgentBase ---|"action"| InteractiveGame
    UserInput ---|"human_api_ask_action()"| InteractiveGame
    InteractiveGame ---|"step(action)"| GameEnv
    InteractiveGame ---|"notify_of_action()"| EvalAgentBase
```

Key data flows include:

1. **Environment State**: The poker environment maintains the game state and provides observations to agents
2. **Agent Decision-Making**: Agents receive observations and compute actions using their policies
3. **Action Processing**: The InteractiveGame processes actions from both human players and AI agents
4. **State Synchronization**: The InteractiveGame ensures that the EvalAgent's internal environment stays synchronized with the main environment

Sources: [PokerRL/rl/base_cls/EvalAgentBase.py:113-152](), [PokerRL/game/InteractiveGame.py:78-126]()

## Environment Instantiation

Game environments in PokerRL are instantiated through a registry pattern using the `ALL_ENVS` list.

```mermaid
flowchart TD
    ALL_ENVS["ALL_ENVS Registry"] --> |"Select environment class"| EnvClass["Environment Class"]
    EnvArgs["Environment Arguments"] --> Instantiation["Environment Instantiation"]
    EnvClass --> Instantiation
    Instantiation --> |"is_evaluating=True"| EvalEnv["Evaluation Environment"]
    Instantiation --> |"is_evaluating=False"| TrainEnv["Training Environment"]
    LUTHolder["LUT Holder"] --> Instantiation
```

The environment instantiation process involves:

1. **Environment Selection**: Choosing an environment class from the registry
2. **Parameter Configuration**: Setting up environment arguments (e.g., number of players, stack sizes)
3. **LUT Initialization**: Creating lookup tables for efficient poker calculations
4. **Mode Selection**: Configuring the environment for either training or evaluation

Sources: [PokerRL/game/games.py:257-269]()

## Conclusion

The PokerRL architecture provides a flexible framework for developing and evaluating reinforcement learning agents for poker. Its three-layer design separates game mechanics, agent implementation, and user interaction, allowing for modular development and testing.

Key design patterns used in the architecture include:
- **Multiple inheritance** for combining game rules and betting structures
- **Registry pattern** for managing game variants
- **Strategy pattern** for implementing different agent algorithms
- **Wrapper pattern** for standardizing agent interaction

This design enables researchers to focus on algorithm development without having to reimplement poker game mechanics or evaluation frameworks.

---

# Page: Poker Game Environment

# Poker Game Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PokerRL/game/_/rl_env/game_rules.py](PokerRL/game/_/rl_env/game_rules.py)
- [PokerRL/game/games.py](PokerRL/game/games.py)

</details>



## Purpose and Scope

The Poker Game Environment is a core component of the PokerRL framework that provides implementations of various poker games for reinforcement learning experiments. This document describes the architecture and components of the poker environment system, including the available game variants, rule implementations, and how environments are instantiated.

For information about the agent evaluation framework that uses these environments, see [Agent Evaluation Framework](#3).

## Core Architecture

The poker environment architecture is built using multiple inheritance to combine game rules (which define card mechanics) with betting structures (which define wagering mechanics).

### Poker Environment Class Hierarchy

```mermaid
classDiagram
    class PokerEnv {
        <<abstract>>
        +step()
        +reset()
        +render()
    }
    
    class GameRules {
        <<interface>>
        +get_hand_rank()
        +get_lut_holder()
    }
    
    class BettingStructure {
        <<interface>>
    }
    
    class LeducRules {
        +N_HOLE_CARDS = 1
        +N_RANKS = 3
        +N_SUITS = 2
    }
    
    class HoldemRules {
        +N_HOLE_CARDS = 2
        +N_RANKS = 13
        +N_SUITS = 4
    }
    
    class LimitPokerEnv {
        +SMALL_BET
        +BIG_BET
    }
    
    class NoLimitPokerEnv {
        +Variable bet sizes
    }
    
    class DiscretizedPokerEnv {
        +Predefined bet sizes
    }
    
    class StandardLeduc {
        +is_evaluating
        +lut_holder
        +env_args
    }
    
    class NoLimitHoldem {
        +is_evaluating
        +lut_holder
        +env_args
    }
    
    PokerEnv <|-- GameRules
    PokerEnv <|-- BettingStructure
    
    GameRules <|-- LeducRules
    GameRules <|-- HoldemRules
    
    BettingStructure <|-- LimitPokerEnv
    BettingStructure <|-- NoLimitPokerEnv
    BettingStructure <|-- DiscretizedPokerEnv
    
    LeducRules <|-- StandardLeduc
    LimitPokerEnv <|-- StandardLeduc
    
    HoldemRules <|-- NoLimitHoldem
    NoLimitPokerEnv <|-- NoLimitHoldem
```

Sources: [PokerRL/game/games.py:1-270](), [PokerRL/game/_/rl_env/game_rules.py:1-313]()

## Game Rules

The `game_rules.py` file implements several poker rule variants that define the card mechanics for different poker games:

1. **LeducRules**: 
   - Simple poker variant with 1 hole card
   - 3 ranks and 2 suits (6 cards total)
   - One community card (flop)
   - Primarily used for fast experimentation

2. **BigLeducRules**:
   - Extended version of Leduc with 12 ranks and 2 suits (24 cards total)
   - Otherwise follows the same structure as Leduc

3. **HoldemRules**:
   - Texas Hold'em implementation with 2 hole cards
   - Standard 52-card deck (13 ranks, 4 suits)
   - Five community cards (3 flop, 1 turn, 1 river)

4. **FlopHoldemRules**:
   - Variant with 2 hole cards and 5 community cards all revealed at once
   - Uses standard 52-card deck but only has preflop and flop betting rounds

Each rule class implements methods for hand evaluation and provides a look-up table (LUT) holder for efficient calculations.

Sources: [PokerRL/game/_/rl_env/game_rules.py:15-312]()

## Betting Structures

The poker environment combines game rules with one of the following betting structures:

1. **LimitPokerEnv**:
   - Fixed bet sizes (small bet and big bet)
   - Limited number of raises per round

2. **NoLimitPokerEnv**:
   - Variable bet sizes
   - Players can bet any amount up to their stack

3. **DiscretizedPokerEnv**:
   - A simplified version of no-limit betting
   - Players can only select from predefined bet sizes
   - Useful for reducing the action space for RL agents

Sources: [PokerRL/game/games.py:10-12]()

## Available Game Environments

The following table summarizes the available game environments and their key parameters:

| Environment | Rules | Betting Structure | Stack Size | Blinds/Ante | Key Characteristics |
|-------------|-------|-------------------|------------|-------------|---------------------|
| StandardLeduc | Leduc | Limit | 13 | ANTE=1 | 6 cards, 1 hole card, 1 community card |
| BigLeduc | BigLeduc | Limit | 100 | ANTE=1 | 24 cards, 1 hole card, 1 community card |
| NoLimitLeduc | Leduc | No-Limit | 20000 | SB=50, BB=100 | No-limit version of Leduc |
| DiscretizedNLLeduc | Leduc | Discretized | 20000 | SB=50, BB=100 | Leduc with discrete bet sizes |
| LimitHoldem | Holdem | Limit | 48 | SB=1, BB=2 | Classic limit hold'em |
| NoLimitHoldem | Holdem | No-Limit | 20000 | SB=50, BB=100 | Classic no-limit hold'em |
| DiscretizedNLHoldem | Holdem | Discretized | 20000 | SB=50, BB=100 | Hold'em with discrete bet sizes |
| Flop5Holdem | FlopHoldem | Limit | 20000 | SB=50, BB=100 | All 5 community cards at once |

All game environments are registered in the `ALL_ENVS` registry in `games.py`.

Sources: [PokerRL/game/games.py:15-269]()

## Environment Instantiation Flow

The following diagram illustrates how a poker environment is instantiated:

```mermaid
flowchart TD
    subgraph "Environment Selection"
        ALL_ENVS["ALL_ENVS Registry"] --> |"Environment Class"| EnvClass["Environment Class (e.g. NoLimitHoldem)"]
    end
    
    subgraph "Instantiation"
        EnvClass --> Constructor["Constructor(__init__)"]
        EnvArgs["env_args"] --> Constructor
        IsEval["is_evaluating (bool)"] --> Constructor
        
        Constructor --> Rules["Initialize Rules (e.g. HoldemRules)"]
        Constructor --> GetLUT["get_lut_holder()"]
        GetLUT --> LUTHolder["LUT Holder (e.g. LutHolderHoldem)"]
        
        Rules --> BettingStructure["Initialize Betting Structure (e.g. NoLimitPokerEnv)"]
        LUTHolder --> BettingStructure
        EnvArgs --> BettingStructure
        IsEval --> BettingStructure
    end
    
    BettingStructure --> Environment["Fully Instantiated Environment"]
```

Each environment is instantiated with:
- `env_args`: Configuration parameters for the environment
- `lut_holder`: A look-up table holder for efficient poker calculations
- `is_evaluating`: Boolean flag indicating whether the environment is being used for evaluation

The constructor first initializes the game rules component, then the betting structure component with the appropriate parameters.

Sources: [PokerRL/game/games.py:44-49](), [PokerRL/game/games.py:99-103](), [PokerRL/game/games.py:189-194]()

## Game Environment Interaction

The following sequence diagram shows how agents interact with the poker environment:

```mermaid
sequenceDiagram
    participant Agent
    participant Environment as "Poker Environment"
    participant Rules as "Game Rules"
    
    Agent->>Environment: reset()
    Environment->>Environment: Initialize game state
    Environment->>Agent: Initial observation
    
    loop Until game ends
        Agent->>Environment: step(action)
        Environment->>Environment: Process action
        Environment->>Environment: Update betting round if needed
        
        alt If showdown occurs
            Environment->>Rules: get_hand_rank()
            Rules->>Environment: Hand rankings
            Environment->>Environment: Distribute pot
        end
        
        Environment->>Agent: Observation, reward, done, info
    end
```

The environment handles all poker game mechanics, including:
- Tracking the game state
- Processing player actions
- Managing betting rounds
- Evaluating hands at showdown
- Distributing rewards

Sources: [PokerRL/game/games.py:1-270]()

## Usage Example

To use a poker environment, you would typically:

1. Select an environment class from `ALL_ENVS`
2. Configure the environment arguments
3. Instantiate the environment with appropriate parameters
4. Use the environment for training or evaluation

The environment follows the standard reinforcement learning interface with `reset()` and `step()` methods, making it compatible with most RL frameworks.

Sources: [PokerRL/game/games.py:257-269]()

---

# Page: Game Rules

# Game Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PokerRL/game/_/rl_env/game_rules.py](PokerRL/game/_/rl_env/game_rules.py)

</details>



## Purpose and Scope

This page documents the poker game rule implementations in the PokerRL framework. Game rules define the fundamental structures and mechanics of different poker variants, including card configurations, betting rounds, and hand evaluation logic. These rules form the foundation upon which the poker environments are built.

For information about specific game variants and their betting structures, see [Game Variants](#2.2). For details on the look-up table system used for efficient poker calculations, see [Look-Up Tables (LUTs)](#2.3).

## Overview

The PokerRL framework implements rules for several poker variants through specialized classes. Each rule set defines constants and methods that configure how poker games operate, including:

- Card configurations (number of hole cards, ranks, and suits)
- Round structures (preflop, flop, turn, river)
- Card representation and visualization
- Hand evaluation logic

```mermaid
classDiagram
    class "Poker Environment" {
        Uses rules to operate
    }
    class "Game Rules" {
        Card configuration
        Round structure
        Hand evaluation
    }
    class "LUT Holder" {
        Provides efficient calculations
    }
    
    "Poker Environment" --> "Game Rules" : configured by
    "Game Rules" --> "LUT Holder" : provides
```

Sources: [PokerRL/game/_/rl_env/game_rules.py:9-12]()

## Rule Variants

The following poker rule variants are implemented in the PokerRL framework:

| Rule Variant | Hole Cards | Ranks | Suits | Board Cards | Rounds |
|--------------|------------|-------|-------|------------|--------|
| Leduc        | 1          | 3     | 2     | 1          | Preflop, Flop |
| Big Leduc    | 1          | 12    | 2     | 1          | Preflop, Flop |
| Holdem       | 2          | 13    | 4     | 5 (3+1+1)  | Preflop, Flop, Turn, River |
| Flop Holdem  | 2          | 13    | 4     | 5 (all at once) | Preflop, Flop |

Sources: [PokerRL/game/_/rl_env/game_rules.py:15-312]()

### Rule Class Hierarchy

```mermaid
classDiagram
    class "PokerEnv" {
        Base environment
    }
    class "LeducRules" {
        N_HOLE_CARDS = 1
        N_RANKS = 3
        N_SUITS = 2
        N_FLOP_CARDS = 1
        get_hand_rank()
        get_lut_holder()
    }
    class "BigLeducRules" {
        N_HOLE_CARDS = 1
        N_RANKS = 12
        N_SUITS = 2
        N_FLOP_CARDS = 1
        get_hand_rank()
        get_lut_holder()
    }
    class "HoldemRules" {
        N_HOLE_CARDS = 2
        N_RANKS = 13
        N_SUITS = 4
        N_FLOP_CARDS = 3
        N_TURN_CARDS = 1
        N_RIVER_CARDS = 1
        get_hand_rank()
        get_lut_holder()
    }
    class "FlopHoldemRules" {
        N_HOLE_CARDS = 2
        N_RANKS = 13
        N_SUITS = 4
        N_FLOP_CARDS = 5
        get_hand_rank()
        get_lut_holder()
    }
    
    "PokerEnv" <|-- "LeducRules"
    "PokerEnv" <|-- "BigLeducRules"
    "PokerEnv" <|-- "HoldemRules"
    "PokerEnv" <|-- "FlopHoldemRules"
```

Sources: [PokerRL/game/_/rl_env/game_rules.py:15-312]()

## Leduc Rules

Leduc Hold'em is a simplified poker variant that is commonly used in poker AI research due to its smaller game tree size.

### Key Characteristics

- 1 private hole card per player
- 3 ranks (often represented as Jack, Queen, King)
- 2 suits (total of 6 unique cards in the deck)
- 1 community card revealed after the first betting round
- 2 betting rounds (preflop and flop)
- Pairs are the highest hand (one hole card matching the community card)

### Implementation Details

The `LeducRules` class defines:

```python
N_HOLE_CARDS = 1
N_RANKS = 3
N_SUITS = 2
N_CARDS_IN_DECK = N_RANKS * N_SUITS
RANGE_SIZE = PokerRange.get_range_size(n_hole_cards=N_HOLE_CARDS, n_cards_in_deck=N_CARDS_IN_DECK)

N_FLOP_CARDS = 1
N_TURN_CARDS = 0
N_RIVER_CARDS = 0
```

Hand ranking in Leduc is simple:
- If the player's hole card matches the community card (forming a pair), the hand value is 100 + card rank
- Otherwise, the hand value is just the rank of the hole card

Sources: [PokerRL/game/_/rl_env/game_rules.py:15-81]()

## Big Leduc Rules

Big Leduc is an extension of Leduc Hold'em with a larger deck.

### Key Characteristics

- 1 private hole card per player
- 12 ranks (2 through King)
- 2 suits (total of 24 unique cards in the deck)
- 1 community card revealed after the first betting round
- 2 betting rounds (preflop and flop)

### Implementation Details

The `BigLeducRules` class extends the standard Leduc rules with:

```python
N_HOLE_CARDS = 1
N_RANKS = 12
N_SUITS = 2
N_CARDS_IN_DECK = N_RANKS * N_SUITS
```

Hand ranking follows the same principle as in standard Leduc but with a larger scale:
- If the player's hole card matches the community card (forming a pair), the hand value is 10000 + card rank
- Otherwise, the hand value is just the rank of the hole card

Sources: [PokerRL/game/_/rl_env/game_rules.py:84-146]()

## Holdem Rules

Texas Hold'em is the most popular poker variant worldwide, with more complex game dynamics and larger state space.

### Key Characteristics

- 2 private hole cards per player
- 13 ranks (2 through Ace)
- 4 suits (hearts, diamonds, spades, clubs)
- 5 community cards revealed in three stages (flop: 3 cards, turn: 1 card, river: 1 card)
- 4 betting rounds (preflop, flop, turn, river)
- Standard poker hand rankings (high card, pair, two pair, three of a kind, straight, flush, full house, four of a kind, straight flush, royal flush)

### Implementation Details

The `HoldemRules` class defines:

```python
N_HOLE_CARDS = 2
N_RANKS = 13
N_SUITS = 4
N_CARDS_IN_DECK = N_RANKS * N_SUITS

N_FLOP_CARDS = 3
N_TURN_CARDS = 1
N_RIVER_CARDS = 1
N_TOTAL_BOARD_CARDS = N_FLOP_CARDS + N_TURN_CARDS + N_RIVER_CARDS

SUITS_MATTER = True  # Unlike Leduc, suits are meaningful in Hold'em
```

Hand ranking in Hold'em is complex and is implemented through a C++ library for efficiency:

```python
def get_hand_rank(self, hand_2d, board_2d):
    return self._clib.get_hand_rank_52_holdem(hand_2d=hand_2d, board_2d=board_2d)
```

Sources: [PokerRL/game/_/rl_env/game_rules.py:149-229]()

## Flop Holdem Rules

Flop Hold'em is a variant of Texas Hold'em where all five community cards are revealed at once, reducing the number of betting rounds.

### Key Characteristics

- 2 private hole cards per player
- 13 ranks (2 through Ace)
- 4 suits (hearts, diamonds, spades, clubs)
- 5 community cards all revealed at once in the flop
- 2 betting rounds (preflop and flop)
- Standard poker hand rankings

### Implementation Details

The `FlopHoldemRules` class differs from standard Holdem primarily in the round structure:

```python
N_FLOP_CARDS = 5
N_TURN_CARDS = 0
N_RIVER_CARDS = 0
N_TOTAL_BOARD_CARDS = N_FLOP_CARDS

ALL_ROUNDS_LIST = [Poker.PREFLOP, Poker.FLOP]
```

Sources: [PokerRL/game/_/rl_env/game_rules.py:232-312]()

## Hand Ranking System

Each rule variant implements methods for evaluating poker hands:

1. `get_hand_rank(hand_2d, board_2d)` - Evaluates a single hand against a board
2. `get_hand_rank_all_hands_on_given_boards(boards_1d, lut_holder)` - Batch evaluates all possible hands against given board(s)

```mermaid
sequenceDiagram
    participant "PokerEnv" as env
    participant "GameRules" as rules
    participant "LutHolder" as lut
    participant "CppHandeval" as cpp
    
    env->>rules: get_hand_rank(hand, board)
    alt Leduc/BigLeduc
        rules->>rules: Compare cards directly
    else Holdem/FlopHoldem
        rules->>cpp: get_hand_rank_52_holdem(hand, board)
        cpp->>rules: Return hand rank
    end
    rules->>env: Return hand rank
    
    env->>rules: get_hand_rank_all_hands_on_given_boards(boards, lut_holder)
    rules->>lut: Get 2D representations
    alt Leduc/BigLeduc
        rules->>rules: Evaluate each hand-board combo
    else Holdem/FlopHoldem
        rules->>cpp: get_hand_rank_all_hands_on_given_boards_52_holdem()
        cpp->>rules: Return all hand ranks
    end
    rules->>env: Return hand rank array
```

Sources: [PokerRL/game/_/rl_env/game_rules.py:55-66](), [PokerRL/game/_/rl_env/game_rules.py:68-75](), [PokerRL/game/_/rl_env/game_rules.py:213-223]()

## Game Round Structure

Each rule variant defines a round structure that dictates the progression of the game:

```mermaid
graph LR
    subgraph "LeducRules/BigLeducRules"
        L_PREFLOP["PREFLOP"] --> L_FLOP["FLOP"] --> L_END["END"]
    end
    
    subgraph "HoldemRules"
        H_PREFLOP["PREFLOP"] --> H_FLOP["FLOP"] --> H_TURN["TURN"] --> H_RIVER["RIVER"] --> H_END["END"]
    end
    
    subgraph "FlopHoldemRules"
        F_PREFLOP["PREFLOP"] --> F_FLOP["FLOP (All 5 cards)"] --> F_END["END"]
    end
```

The round structure is defined through constants:

```python
# For Leduc/BigLeduc
ALL_ROUNDS_LIST = [Poker.PREFLOP, Poker.FLOP]

# For Holdem
ALL_ROUNDS_LIST = [Poker.PREFLOP, Poker.FLOP, Poker.TURN, Poker.RIVER]

# For FlopHoldem
ALL_ROUNDS_LIST = [Poker.PREFLOP, Poker.FLOP]
```

Each rule class also defines dictionaries `ROUND_BEFORE` and `ROUND_AFTER` that specify the previous and next rounds in the sequence.

Sources: [PokerRL/game/_/rl_env/game_rules.py:32-43](), [PokerRL/game/_/rl_env/game_rules.py:165-180](), [PokerRL/game/_/rl_env/game_rules.py:248-263]()

## Integration with Look-Up Tables

Each rule class provides a method to get the appropriate Look-Up Table (LUT) holder for that poker variant:

```python
@classmethod
def get_lut_holder(cls):
    from PokerRL.game._.look_up_table import LutHolderLeduc  # or LutHolderHoldem
    return LutHolderLeduc(cls)  # or LutHolderHoldem(cls)
```

This method creates the appropriate LUT holder instance which provides efficient data structures for poker calculations specific to that variant.

```mermaid
graph TD
    subgraph "Game Rules"
        LR["LeducRules"]
        BLR["BigLeducRules"]
        HR["HoldemRules"]
        FHR["FlopHoldemRules"]
    end
    
    subgraph "LUT Holders"
        LHL["LutHolderLeduc"]
        LHH["LutHolderHoldem"]
    end
    
    LR -->|"get_lut_holder()"| LHL
    BLR -->|"get_lut_holder()"| LHL
    HR -->|"get_lut_holder()"| LHH
    FHR -->|"get_lut_holder()"| LHH
```

Sources: [PokerRL/game/_/rl_env/game_rules.py:77-81](), [PokerRL/game/_/rl_env/game_rules.py:142-146](), [PokerRL/game/_/rl_env/game_rules.py:225-229](), [PokerRL/game/_/rl_env/game_rules.py:307-311]()

---

# Page: Game Variants

# Game Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PokerRL/game/games.py](PokerRL/game/games.py)

</details>



This page provides a detailed explanation of the different poker game variants available in the PokerRL framework. It covers the characteristics, parameters, and betting structures of each implemented game variant. For information about the fundamental game rules that define these variants, see [Game Rules](#2.1).

## Overview

The PokerRL framework implements multiple poker game variants across two primary poker families: Leduc and Hold'em. Each variant is implemented as a class that inherits from both a rule set (defining card mechanics) and a betting structure (defining betting mechanics).

```mermaid
classDiagram
    class Poker {
        <<abstract>>
        +PREFLOP
        +FLOP
        +TURN
        +RIVER
        +MeasureBB
        +MeasureAnte
    }
    
    class GameRules {
        <<abstract>>
    }
    
    class BettingStructure {
        <<abstract>>
    }
    
    class LeducRules {
        +N_RANKS: 3
        +N_SUITS: 2
        +N_CARDS_IN_DECK: 6
        +N_HOLE_CARDS: 1
    }
    
    class BigLeducRules {
        +N_RANKS: 13
        +N_SUITS: 2
        +N_CARDS_IN_DECK: 26
        +N_HOLE_CARDS: 1
    }
    
    class HoldemRules {
        +N_RANKS: 13
        +N_SUITS: 4
        +N_CARDS_IN_DECK: 52
        +N_HOLE_CARDS: 2
    }
    
    class FlopHoldemRules {
        +N_RANKS: 13
        +N_SUITS: 4
        +N_CARDS_IN_DECK: 52
        +N_HOLE_CARDS: 2
    }
    
    class LimitPokerEnv {
        +SMALL_BET
        +BIG_BET
        +MAX_N_RAISES_PER_ROUND
    }
    
    class NoLimitPokerEnv {
        +unlimited raises
        +variable bet sizes
    }
    
    class DiscretizedPokerEnv {
        +predefined bet sizes
    }
    
    GameRules --|> Poker
    BettingStructure --|> Poker
    
    LeducRules --|> GameRules
    BigLeducRules --|> GameRules
    HoldemRules --|> GameRules
    FlopHoldemRules --|> GameRules
    
    LimitPokerEnv --|> BettingStructure
    NoLimitPokerEnv --|> BettingStructure
    DiscretizedPokerEnv --|> BettingStructure
    
    StandardLeduc --|> LeducRules
    StandardLeduc --|> LimitPokerEnv
    
    BigLeduc --|> BigLeducRules
    BigLeduc --|> LimitPokerEnv
    
    NoLimitLeduc --|> LeducRules
    NoLimitLeduc --|> NoLimitPokerEnv
    
    DiscretizedNLLeduc --|> LeducRules
    DiscretizedNLLeduc --|> DiscretizedPokerEnv
    
    LimitHoldem --|> HoldemRules
    LimitHoldem --|> LimitPokerEnv
    
    NoLimitHoldem --|> HoldemRules
    NoLimitHoldem --|> NoLimitPokerEnv
    
    DiscretizedNLHoldem --|> HoldemRules
    DiscretizedNLHoldem --|> DiscretizedPokerEnv
    
    Flop5Holdem --|> FlopHoldemRules
    Flop5Holdem --|> LimitPokerEnv
```

**Game Variant Inheritance Structure**

Sources: [PokerRL/game/games.py:1-270]()

## Game Variant Registry

All implemented game variants are registered in the `ALL_ENVS` list, which serves as a registry for the framework to reference available environments:

```mermaid
graph TD
    ALL_ENVS[ALL_ENVS Registry] --> SL["StandardLeduc"]
    ALL_ENVS --> BL["BigLeduc"]
    ALL_ENVS --> NLL["NoLimitLeduc"]
    ALL_ENVS --> DNLL["DiscretizedNLLeduc"]
    ALL_ENVS --> LH["LimitHoldem"]
    ALL_ENVS --> NLH["NoLimitHoldem"]
    ALL_ENVS --> DNLH["DiscretizedNLHoldem"]
    ALL_ENVS --> F5H["Flop5Holdem"]
```

**Game Variant Registry**

Sources: [PokerRL/game/games.py:257-269]()

## Leduc Family Variants

The Leduc family of poker games is designed for fast experimentation, featuring simplified game mechanics with fewer cards and betting rounds than Hold'em variants.

### StandardLeduc

StandardLeduc is a small poker game played with:
- 3 ranks and 2 suits (6 cards total)
- 1 hole card per player
- 1 community card
- Fixed limit betting structure
- Ante: 1 chip
- Small bet: 2 chips (preflop)
- Big bet: 4 chips (flop)
- Maximum 2 raises per round

This game is particularly useful for rapid algorithm testing due to its small game tree.

Sources: [PokerRL/game/games.py:15-50]()

### BigLeduc

BigLeduc expands on StandardLeduc by using:
- 13 ranks and 2 suits (26 cards total)
- 1 hole card per player
- 1 community card
- Fixed limit betting structure
- Ante: 1 chip
- Small bet: 2 chips (preflop)
- Big bet: 4 chips (flop)
- Maximum 6 raises per round
- Larger default stack size: 100 chips

This variant creates a significantly larger game tree while maintaining the fundamental Leduc structure.

Sources: [PokerRL/game/games.py:52-78]()

### NoLimitLeduc

NoLimitLeduc adapts Leduc poker to a no-limit betting format:
- 3 ranks and 2 suits (6 cards total)
- 1 hole card per player
- 1 community card
- No-limit betting structure (unlimited raises, variable bet sizes)
- Small blind: 50 chips
- Big blind: 100 chips
- No ante
- Default stack size: 20,000 chips

This variant uses blinds instead of antes and allows players to bet any amount up to their stack size.

Sources: [PokerRL/game/games.py:81-103]()

### DiscretizedNLLeduc

DiscretizedNLLeduc is a version of NoLimitLeduc where betting options are restricted to a predefined set of bet sizes:
- 3 ranks and 2 suits (6 cards total)
- 1 hole card per player
- 1 community card
- Discretized no-limit betting structure
- Small blind: 50 chips
- Big blind: 100 chips
- No ante
- Default stack size: 20,000 chips

This variant provides a middle ground between fixed limit and full no-limit betting, making it useful for algorithms that benefit from a reduced action space.

Sources: [PokerRL/game/games.py:106-128]()

### Leduc Variants Comparison

| Parameter | StandardLeduc | BigLeduc | NoLimitLeduc | DiscretizedNLLeduc |
|-----------|---------------|----------|--------------|-------------------|
| Cards | 6 cards (3 ranks, 2 suits) | 26 cards (13 ranks, 2 suits) | 6 cards (3 ranks, 2 suits) | 6 cards (3 ranks, 2 suits) |
| Hole Cards | 1 per player | 1 per player | 1 per player | 1 per player |
| Betting Structure | Fixed Limit | Fixed Limit | No Limit | Discretized No Limit |
| Small Blind | 0 | 0 | 50 | 50 |
| Big Blind | 0 | 0 | 100 | 100 |
| Ante | 1 | 1 | 0 | 0 |
| Small Bet | 2 | 2 | N/A | N/A |
| Big Bet | 4 | 4 | N/A | N/A |
| Max Raises Per Round | 2 | 6 | Unlimited | Unlimited |
| Default Stack | 13 | 100 | 20,000 | 20,000 |

Sources: [PokerRL/game/games.py:15-128]()

## Hold'em Family Variants

The Hold'em family represents more complex poker games with larger game trees, including variants of the popular Texas Hold'em game.

### LimitHoldem

LimitHoldem implements Fixed-Limit Texas Hold'em:
- 52 cards (13 ranks, 4 suits)
- 2 hole cards per player
- 5 community cards (flop, turn, river)
- Fixed limit betting structure
- Small blind: 1 chip
- Big blind: 2 chips
- No ante
- Small bet: 2 chips (preflop and flop)
- Big bet: 4 chips (turn and river)
- Maximum 4 raises per round
- Default stack size: 48 chips

This is a benchmark game that has been essentially solved by Bowling et al. using CFR+.

Sources: [PokerRL/game/games.py:134-167]()

### NoLimitHoldem

NoLimitHoldem implements No-Limit Texas Hold'em:
- 52 cards (13 ranks, 4 suits)
- 2 hole cards per player
- 5 community cards (flop, turn, river)
- No-limit betting structure
- Small blind: 50 chips
- Big blind: 100 chips
- No ante
- Default stack size: 20,000 chips

This is the variant used in major AI breakthroughs like DeepStack and Libratus.

Sources: [PokerRL/game/games.py:170-194]()

### DiscretizedNLHoldem

DiscretizedNLHoldem is a version of NoLimitHoldem with a restricted set of betting options:
- 52 cards (13 ranks, 4 suits)
- 2 hole cards per player
- 5 community cards (flop, turn, river)
- Discretized no-limit betting structure
- Small blind: 50 chips
- Big blind: 100 chips
- No ante
- Default stack size: 20,000 chips

This variant simplifies the action space while maintaining most of the strategic complexity of No-Limit Hold'em.

Sources: [PokerRL/game/games.py:197-220]()

### Flop5Holdem

Flop5Holdem is a simplified Hold'em variant with fewer betting rounds:
- 52 cards (13 ranks, 4 suits)
- 2 hole cards per player
- Only plays until the flop (3 community cards)
- Pot-limit-like betting structure (bets are always pot-sized)
- Small blind: 50 chips
- Big blind: 100 chips
- No ante
- Default stack size: 20,000 chips
- Maximum 2 raises per round
- First action doesn't require calling

This variant is designed to reduce the complexity of full Hold'em while maintaining significant strategic elements.

Sources: [PokerRL/game/games.py:222-255]()

### Hold'em Variants Comparison

| Parameter | LimitHoldem | NoLimitHoldem | DiscretizedNLHoldem | Flop5Holdem |
|-----------|-------------|---------------|---------------------|-------------|
| Cards | 52 cards | 52 cards | 52 cards | 52 cards |
| Hole Cards | 2 per player | 2 per player | 2 per player | 2 per player |
| Community Cards | 5 (flop, turn, river) | 5 (flop, turn, river) | 5 (flop, turn, river) | 3 (flop only) |
| Betting Structure | Fixed Limit | No Limit | Discretized No Limit | Pot-sized bets |
| Small Blind | 1 | 50 | 50 | 50 |
| Big Blind | 2 | 100 | 100 | 100 |
| Ante | 0 | 0 | 0 | 0 |
| Small Bet | 2 | N/A | N/A | N/A |
| Big Bet | 4 | N/A | N/A | N/A |
| Max Raises Per Round | 4 | Unlimited | Unlimited | 2 |
| Default Stack | 48 | 20,000 | 20,000 | 20,000 |

Sources: [PokerRL/game/games.py:134-255]()

## Betting Structures

The PokerRL framework implements three primary betting structures, each with distinct characteristics:

```mermaid
classDiagram
    class BettingStructure {
        <<abstract>>
    }
    
    class LimitPokerEnv {
        +IS_FIXED_LIMIT_GAME = true
        +SMALL_BET
        +BIG_BET
        +MAX_N_RAISES_PER_ROUND
        +ROUND_WHERE_BIG_BET_STARTS
    }
    
    class NoLimitPokerEnv {
        +IS_FIXED_LIMIT_GAME = false
        +IS_POT_LIMIT_GAME = false
        +unlimited bet range
        +unlimited raises
    }
    
    class DiscretizedPokerEnv {
        +IS_FIXED_LIMIT_GAME = false
        +predefined set of bet sizes
    }
    
    BettingStructure <|-- LimitPokerEnv
    BettingStructure <|-- NoLimitPokerEnv
    BettingStructure <|-- DiscretizedPokerEnv
```

**Betting Structure Inheritance**

Sources: [PokerRL/game/games.py:8-12]()

### Fixed Limit

In Fixed Limit poker:
- Bet sizes are predetermined and fixed
- Small bet is used in early betting rounds
- Big bet is used in later betting rounds
- Maximum number of raises per round is enforced
- Players can only fold, call, or raise by the fixed amount

This structure significantly constrains the action space, making it more suitable for certain algorithms.

### No Limit

In No Limit poker:
- Players can bet any amount up to their stack size
- No maximum number of raises per round
- Creates a much larger action space
- Bet sizing becomes a crucial strategic element

This structure represents the most complex betting paradigm and is what's used in most competitive poker.

### Discretized No Limit

In Discretized No Limit poker:
- Players can only choose from a predefined set of bet sizes
- Otherwise follows no-limit rules (no cap on number of raises)
- Provides a middle ground between fixed limit and full no-limit
- Reduces the action space while maintaining some bet sizing strategy

This structure is particularly useful for reinforcement learning algorithms that benefit from a reduced action space but still need to learn bet sizing strategy.

## Game Variant Instantiation

Game variants are instantiated through a common pattern:

```python
def __init__(self, env_args, lut_holder, is_evaluating):
    RuleClass.__init__(self)
    BettingStructureClass.__init__(self,
                                  env_args=env_args,
                                  lut_holder=lut_holder,
                                  is_evaluating=is_evaluating)
```

The instantiation process requires:
1. Game rule parameters (`env_args`)
2. A look-up table holder (`lut_holder`) - See [Look-Up Tables (LUTs)](#2.3) for details
3. An evaluation flag (`is_evaluating`)

To add a new game variant, you need to:
1. Create a new class that inherits from a rule set and a betting structure
2. Define appropriate parameters (blinds, antes, stack sizes, etc.)
3. Implement the `__init__` method following the pattern above
4. Add the new class to the `ALL_ENVS` registry

Sources: [PokerRL/game/games.py:44-49](), [PokerRL/game/games.py:257-269]()

## Conclusion

The PokerRL framework provides a diverse range of poker game variants, from simple Leduc games to complex Hold'em variants. Each variant is defined by its card mechanics (determined by the rule set) and betting mechanics (determined by the betting structure). This modular design allows for easy extension with new variants.

The available variants span from small games ideal for fast experimentation (like StandardLeduc) to large, complex games that represent significant AI challenges (like NoLimitHoldem). By selecting appropriate game variants, researchers can test algorithms across a spectrum of complexity.

---

# Page: Look-Up Tables (LUTs)

# Look-Up Tables (LUTs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PokerRL/game/_/rl_env/game_rules.py](PokerRL/game/_/rl_env/game_rules.py)
- [PokerRL/game/games.py](PokerRL/game/games.py)

</details>



Look-Up Tables (LUTs) in PokerRL provide efficient data structures for poker calculations, including hand evaluation, card representation, and range indexing. They are critical components that optimize performance in computationally intensive poker operations.

## Purpose and Role in the System

LUTs serve as pre-computed data structures that allow the poker environment to quickly access commonly needed information rather than recalculating it repeatedly. Each poker variant has its own specialized LUT holder that contains the appropriate reference tables for that game's specific rules.

```mermaid
graph TD
    subgraph "PokerRL System"
        GameRules["Game Rules Classes"]
        LUTHolder["LUT Holder Classes"]
        PokerEnv["Poker Environment"]
        HandEval["Hand Evaluation"]
    end
    
    GameRules -->|"get_lut_holder()"| LUTHolder
    LUTHolder -->|"provides to"| PokerEnv
    LUTHolder -->|"used by"| HandEval
```

Sources: [PokerRL/game/_/rl_env/game_rules.py:78-81](), [PokerRL/game/_/rl_env/game_rules.py:143-146](), [PokerRL/game/_/rl_env/game_rules.py:226-229](), [PokerRL/game/_/rl_env/game_rules.py:309-312]()

## LUT Holder Architecture

Each game rule set (Leduc, Big Leduc, Holdem, etc.) has a corresponding LUT holder implementation. The LUT holder is created during environment initialization and passed to the poker environment constructor.

```mermaid
classDiagram
    class GameRules {
        <<interface>>
        +get_lut_holder() LUTHolder
    }
    
    class LeducRules {
        +get_lut_holder() LutHolderLeduc
    }
    
    class BigLeducRules {
        +get_lut_holder() LutHolderLeduc
    }
    
    class HoldemRules {
        +get_lut_holder() LutHolderHoldem
    }
    
    class FlopHoldemRules {
        +get_lut_holder() LutHolderHoldem
    }
    
    class LUTHolder {
        <<interface>>
    }
    
    class LutHolderLeduc {
        +get_2d_hole_cards_from_range_idx()
        +get_2d_cards()
    }
    
    class LutHolderHoldem {
        +get_2d_hole_cards_from_range_idx()
        +get_2d_cards()
    }
    
    GameRules <|-- LeducRules
    GameRules <|-- BigLeducRules
    GameRules <|-- HoldemRules
    GameRules <|-- FlopHoldemRules
    
    LUTHolder <|-- LutHolderLeduc
    LUTHolder <|-- LutHolderHoldem
    
    LeducRules ..> LutHolderLeduc : creates
    BigLeducRules ..> LutHolderLeduc : creates
    HoldemRules ..> LutHolderHoldem : creates
    FlopHoldemRules ..> LutHolderHoldem : creates
```

Sources: [PokerRL/game/_/rl_env/game_rules.py:78-81](), [PokerRL/game/_/rl_env/game_rules.py:143-146](), [PokerRL/game/_/rl_env/game_rules.py:226-229](), [PokerRL/game/_/rl_env/game_rules.py:309-312]()

## LUT Types and Variant-Specific Implementations

PokerRL implements two main types of LUT holders:

1. **LutHolderLeduc**: Used for Leduc and Big Leduc poker variants
2. **LutHolderHoldem**: Used for Holdem and Flop Holdem variants

These LUT holders encapsulate the specific data structures needed for their respective game variants.

| LUT Holder Type | Used By | Purpose |
|-----------------|---------|---------|
| LutHolderLeduc | LeducRules, BigLeducRules | Provides efficient lookups for the simpler Leduc-type games with 1 hole card |
| LutHolderHoldem | HoldemRules, FlopHoldemRules | Provides lookups for more complex Holdem-type games with 2 hole cards |

Sources: [PokerRL/game/_/rl_env/game_rules.py:78-81](), [PokerRL/game/_/rl_env/game_rules.py:143-146](), [PokerRL/game/_/rl_env/game_rules.py:226-229](), [PokerRL/game/_/rl_env/game_rules.py:309-312]()

## LUT Usage in Hand Evaluation

A primary use of LUTs is in hand evaluation. The game rules' `get_hand_rank` and `get_hand_rank_all_hands_on_given_boards` methods utilize the LUT holder to efficiently compute hand rankings.

```mermaid
sequenceDiagram
    participant PokerEnv as "Poker Environment"
    participant GameRules as "Game Rules"
    participant LUTHolder as "LUT Holder"
    
    PokerEnv->>GameRules: get_hand_rank(hand_2d, board_2d)
    
    alt Leduc or Big Leduc
        GameRules->>GameRules: Compare ranks
    else Holdem
        GameRules->>LUTHolder: get_2d_cards(cards_1d)
        LUTHolder-->>GameRules: 2D card representation
        GameRules->>GameRules: Evaluate hand with CppHandeval
    end
    
    GameRules-->>PokerEnv: Hand rank
```

For more complex batch operations:

```mermaid
sequenceDiagram
    participant PokerEnv as "Poker Environment"
    participant GameRules as "Game Rules"
    participant LUTHolder as "LUT Holder"
    
    PokerEnv->>GameRules: get_hand_rank_all_hands_on_given_boards(boards_1d, lut_holder)
    
    loop For each board
        loop For each hand in range
            GameRules->>LUTHolder: get_2d_hole_cards_from_range_idx(range_idx)
            LUTHolder-->>GameRules: 2D hole cards
            GameRules->>LUTHolder: get_2d_cards(cards_1d)
            LUTHolder-->>GameRules: 2D board cards
            GameRules->>GameRules: Calculate hand rank
        end
    end
    
    GameRules-->>PokerEnv: Array of hand ranks
```

Sources: [PokerRL/game/_/rl_env/game_rules.py:55-66](), [PokerRL/game/_/rl_env/game_rules.py:68-75](), [PokerRL/game/_/rl_env/game_rules.py:120-131](), [PokerRL/game/_/rl_env/game_rules.py:133-140](), [PokerRL/game/_/rl_env/game_rules.py:213-217](), [PokerRL/game/_/rl_env/game_rules.py:219-223]()

## LUT Integration in Game Environment

LUT holders are integrated into the game environment instantiation process. The environment creation flow follows this pattern:

```mermaid
flowchart TD
    GameClass["Game Class (e.g., StandardLeduc)"] -->|"inherits from"| RulesClass["Rules Class (e.g., LeducRules)"]
    RulesClass -->|"get_lut_holder()"| LUTHolder["LUT Holder"]
    LUTHolder -->|"passed to"| EnvConstructor["Environment Constructor"]
    EnvConstructor -->|"initializes"| PokerEnv["Poker Environment"]
```

When a new game environment is instantiated:

1. The appropriate game class (e.g., `StandardLeduc`, `NoLimitHoldem`) is selected
2. The game rules' `get_lut_holder()` method creates the appropriate LUT holder
3. The LUT holder is passed to the environment constructor
4. The environment uses the LUT holder for efficient operations

Sources: [PokerRL/game/games.py:44-49](), [PokerRL/game/games.py:73-78](), [PokerRL/game/games.py:98-103](), [PokerRL/game/games.py:123-128](), [PokerRL/game/games.py:162-167](), [PokerRL/game/games.py:189-194](), [PokerRL/game/games.py:214-219](), [PokerRL/game/games.py:247-255]()

## Performance Benefits

LUTs provide several performance advantages:

1. **Reduced computation time**: Pre-computed values eliminate the need for repeated calculations
2. **Memory efficiency**: Structured storage of common data patterns
3. **Optimized hand evaluation**: Fast lookup of hand ranks and comparisons
4. **Consistent card representation**: Standardized mapping between 1D and 2D card representations

For poker AI development, where millions of hands may need to be evaluated, these optimizations are critical to training efficiency.

## Usage Example

In concrete environments like `StandardLeduc`, the initialization follows this pattern:

```python
def __init__(self, env_args, lut_holder, is_evaluating):
    LeducRules.__init__(self)  # Initialize rules
    LimitPokerEnv.__init__(self,
                          env_args=env_args,
                          lut_holder=lut_holder,  # LUT holder passed here
                          is_evaluating=is_evaluating)
```

The LUT holder provides card conversion and hand evaluation utilities throughout the environment's operation.

Sources: [PokerRL/game/games.py:44-49]()

In summary, Look-Up Tables (LUTs) in PokerRL provide an efficient mechanism for card representation, hand evaluation, and range calculations, which are essential for the performance of poker AI training and evaluation.

---

# Page: Agent Evaluation Framework

# Agent Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PokerRL/rl/base_cls/EvalAgentBase.py](PokerRL/rl/base_cls/EvalAgentBase.py)

</details>



## Purpose and Overview

The Agent Evaluation Framework provides a standardized system for testing, comparing, and evaluating different reinforcement learning agents in poker games. This framework bridges the gap between the poker environment implementation and the agent algorithms, offering a consistent API for evaluation regardless of the specific agent implementation details. 

This page covers the evaluation framework itself rather than specific agent implementations. For details on the base agent interface, see [EvalAgentBase](#3.1).

## Core Components and Architecture

The Agent Evaluation Framework revolves around the `EvalAgentBase` class, which serves as an abstract base class that all evaluatable agents must extend. Each evaluation agent wraps its own internal environment and provides a standardized interface for interacting with it.

```mermaid
classDiagram
    class EvalAgentBase {
        <<abstract>>
        +t_prof
        +ray: MaybeRay
        +env_bldr
        +_internal_env_wrapper
        +_mode
        +device
        +get_action()
        +get_a_probs()
        +state_dict()
        +load_state_dict()
        +update_weights()
        +notify_of_action()
        +reset()
    }
    
    class ConcreteAgent {
        -neural_net or other model
        +_state_dict()
        +_load_state_dict()
        +get_action()
        +get_a_probs()
        +update_weights()
    }
    
    class EnvWrapper {
        +env: PokerEnv
        +step()
        +reset()
        +state_dict()
        +load_state_dict()
    }
    
    EvalAgentBase <|-- ConcreteAgent : extends
    EvalAgentBase o-- EnvWrapper : contains
```

**Diagram: Agent Evaluation Architecture**

Sources: [PokerRL/rl/base_cls/EvalAgentBase.py:9-36]()

## Evaluation Process

The evaluation process follows a specific pattern where agents interact with their internal environment, make decisions, and have their performance measured. The framework standardizes this process regardless of the underlying agent implementation.

```mermaid
sequenceDiagram
    participant Evaluator
    participant EvalAgent as "EvalAgentBase subclass"
    participant EnvWrapper as "Internal Environment Wrapper"
    participant Environment as "Poker Environment"
    
    Evaluator->>EvalAgent: initialize(t_prof, mode, device)
    EvalAgent->>EnvWrapper: get_new_wrapper(is_evaluating=True)
    
    Note over Evaluator, Environment: Evaluation Episode
    
    Evaluator->>EvalAgent: reset(deck_state_dict)
    EvalAgent->>EnvWrapper: reset(deck_state_dict)
    EnvWrapper->>Environment: reset()
    
    loop Until episode ends
        alt Agent's turn to act
            Evaluator->>EvalAgent: get_action()
            EvalAgent->>EnvWrapper: get current observation
            EvalAgent->>EvalAgent: compute action
            EvalAgent->>EnvWrapper: step(action)
            EnvWrapper->>Environment: step(action)
            EvalAgent-->>Evaluator: action
        else External agent's turn
            Evaluator->>EvalAgent: notify_of_action(player_id, action)
            EvalAgent->>EnvWrapper: step(action)
            EnvWrapper->>Environment: step(action)
        end
    end
    
    Evaluator->>EvalAgent: state_dict()
    EvalAgent-->>Evaluator: agent and environment state
```

**Diagram: Agent Evaluation Process Flow**

Sources: [PokerRL/rl/base_cls/EvalAgentBase.py:53-64](), [PokerRL/rl/base_cls/EvalAgentBase.py:133-152]()

## Agent Modes and Configurations

The evaluation framework supports different agent modes that can affect how the agent behaves during evaluation. Modes allow for evaluating the same agent under different configurations or decision-making strategies.

```mermaid
flowchart LR
    subgraph "Agent Configuration"
        t_prof["Training Profile"]
        device["Compute Device"]
        mode["Evaluation Mode"]
    end
    
    subgraph "EvalAgentBase"
        internal_state["Internal State"]
        algo_specific["Algorithm-Specific Components"]
    end
    
    subgraph "Environment"
        env_wrapper["Environment Wrapper"]
        poker_env["Poker Environment"]
    end
    
    t_prof -->|configures| EvalAgentBase
    device -->|determines| internal_state
    mode -->|influences| algo_specific
    
    EvalAgentBase -->|contains| env_wrapper
    env_wrapper -->|wraps| poker_env
    
    algo_specific -->|queries| env_wrapper
    algo_specific -->|makes decisions| internal_state
```

**Diagram: Agent Configuration and Mode System**

Sources: [PokerRL/rl/base_cls/EvalAgentBase.py:15-36](), [PokerRL/rl/base_cls/EvalAgentBase.py:116-122]()

## Agent State Management

The framework provides comprehensive state management capabilities for saving, loading, and transferring agent states. This is crucial for evaluating agents at different training points or sharing agents between processes.

```mermaid
classDiagram
    class StateDict {
        +t_prof
        +mode
        +env: EnvironmentState
        +agent: AgentSpecificState
    }
    
    class EvalAgentBase {
        +state_dict()
        +load_state_dict(state)
        +_state_dict()
        +_load_state_dict(state)
        +store_to_disk(path, file_name)
        +load_from_disk(path_to_eval_agent)
    }
    
    class FileStorage {
        +do_pickle()
        +load_pickle()
    }
    
    EvalAgentBase -- StateDict : produces/consumes
    StateDict -- FileStorage : serialized by
```

**Diagram: Agent State Management**

Sources: [PokerRL/rl/base_cls/EvalAgentBase.py:75-88](), [PokerRL/rl/base_cls/EvalAgentBase.py:154-170]()

## Key Functions and Capabilities

The evaluation framework provides several key functions for interacting with agents and examining their behavior:

| Function                   | Purpose                                                  | Notes                                   |
|----------------------------|----------------------------------------------------------|------------------------------------------|
| `get_action()`             | Retrieves the agent's chosen action                      | Optionally steps the internal environment |
| `get_a_probs()`            | Gets the action probabilities for current state          | For current hand                         |
| `get_a_probs_for_each_hand()` | Gets the action probabilities for every possible hand | For analyzing strategy                  |
| `update_weights()`         | Updates the agent's internal weights                     | Used to update NN parameters, etc.       |
| `notify_of_action()`       | Informs agent of another player's action                 | Updates internal environment             |
| `reset()`                  | Resets the agent for a new episode                       | Optionally with specific deck state      |
| `state_dict()`             | Gets serializable state representation                   | For saving/loading                       |
| `set_mode()`               | Changes the agent's evaluation mode                      | For different evaluation strategies      |

Sources: [PokerRL/rl/base_cls/EvalAgentBase.py:38-111](), [PokerRL/rl/base_cls/EvalAgentBase.py:133-170]()

## Implementing Custom Evaluation Agents

To create a custom evaluation agent, you need to extend the `EvalAgentBase` class and implement several required methods:

```mermaid
classDiagram
    class EvalAgentBase {
        <<abstract>>
        +ALL_MODES
        +get_a_probs_for_each_hand()
        +get_a_probs()
        +get_action()
        +_state_dict()
        +_load_state_dict()
        +update_weights()
        +can_compute_mode()
    }
    
    class CustomAgent {
        +ALL_MODES: list
        -neural_network
        -strategy_elements
        +get_a_probs_for_each_hand()
        +get_a_probs()
        +get_action()
        +_state_dict()
        +_load_state_dict()
        +update_weights()
        +can_compute_mode()
    }
    
    EvalAgentBase <|-- CustomAgent
```

**Diagram: Custom Agent Implementation**

Sources: [PokerRL/rl/base_cls/EvalAgentBase.py:39-111]()

### Required Implementations

When implementing a custom evaluation agent, you must override these methods:

1. **Action Selection Methods**
   - `get_action()` - Returns the agent's selected action for the current state
   - `get_a_probs()` - Returns the action probabilities for the current state and hand
   - `get_a_probs_for_each_hand()` - Returns action probabilities for all possible hands

2. **State Management Methods**
   - `_state_dict()` - Returns algorithm-specific state (internal to the agent)
   - `_load_state_dict()` - Loads algorithm-specific state

3. **Mode and Weight Management**
   - `update_weights()` - Updates the agent with new neural network parameters or other data
   - `can_compute_mode()` - Determines if the agent can be evaluated in the current mode

Sources: [PokerRL/rl/base_cls/EvalAgentBase.py:39-111]()

## Integrating with Evaluators

The Agent Evaluation Framework works in conjunction with various evaluators that use the standardized interface to assess agent performance. These evaluators can compare agents against each other, measure performance metrics, and generate insights about agent strategies.

```mermaid
flowchart TD
    subgraph "Evaluation Framework"
        EvalAgentBase["EvalAgentBase"]
        AgentA["Agent Implementation A"]
        AgentB["Agent Implementation B"]
    end
    
    subgraph "Evaluators"
        HeadToHead["Head-to-Head Evaluator"]
        BRCalculator["Best Response Calculator"]
        LocalEvaluator["Local Evaluator"]
        DistributedEvaluator["Distributed Evaluator"]
    end
    
    EvalAgentBase -->|"defines interface"| AgentA
    EvalAgentBase -->|"defines interface"| AgentB
    
    AgentA -->|"evaluated by"| HeadToHead
    AgentB -->|"evaluated by"| HeadToHead
    AgentA -->|"evaluated by"| BRCalculator
    AgentA -->|"evaluated by"| LocalEvaluator
    AgentA -->|"evaluated by"| DistributedEvaluator
```

**Diagram: Integration with Evaluators**

Sources: [PokerRL/rl/base_cls/EvalAgentBase.py:9-15]()

## Conclusion

The Agent Evaluation Framework provides a powerful, standardized interface for evaluating reinforcement learning agents in poker games. By implementing the `EvalAgentBase` abstract class, algorithm developers can ensure their agents can be properly evaluated, compared, and analyzed across different poker variants and betting structures.

---

# Page: EvalAgentBase

# EvalAgentBase

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PokerRL/rl/base_cls/EvalAgentBase.py](PokerRL/rl/base_cls/EvalAgentBase.py)

</details>



## Purpose and Scope

The `EvalAgentBase` serves as the foundational abstract class for all evaluation agents in the PokerRL framework. It provides a standardized interface for wrapping reinforcement learning agents with their own internal environment, enabling consistent evaluation across different agent implementations. This class defines the contract that all agent implementations must follow to be compatible with the evaluation system.

For information about the overall agent evaluation framework, see [Agent Evaluation Framework](#3). For details on agent state management, see [Agent State Management](#3.2).

## Class Overview

`EvalAgentBase` is an abstract base class that defines methods to query agents for actions, manage agent state, and handle environment interactions. It maintains its own internal environment wrapper to simulate poker games and evaluate agent decisions independently.

```mermaid
classDiagram
    class EvalAgentBase {
        +t_prof: TrainingProfile
        +ray: MaybeRay
        +env_bldr: EnvBuilder
        +_internal_env_wrapper: EnvWrapper
        +_mode: Any
        +device: torch.device
        
        +get_a_probs_for_each_hand()*
        +get_a_probs()*
        +get_action()*
        +get_action_frac_tuple()*
        +state_dict()
        +load_state_dict(state)
        +_state_dict()*
        +_load_state_dict(state)*
        +update_weights(weights_for_eval_agent)*
        +can_compute_mode()*
        +set_stack_size(stack_size)
        +get_mode()
        +set_mode(mode)
        +set_env_wrapper(env_wrapper)
        +get_env_wrapper()
        +set_to_public_tree_node_state(node)
        +notify_of_action(p_id_acted, action_he_did)
        +notify_of_processed_tuple_action(p_id_acted, action_he_did)
        +notify_of_raise_frac_action(p_id_acted, frac)
        +notify_of_reset()
        +reset(deck_state_dict)
        +env_state_dict()
        +load_env_state_dict(state_dict)
        +store_to_disk(path, file_name)
        +load_from_disk(path_to_eval_agent)
    }

    class ConcreteAgent {
        -neural_net
        +_state_dict()
        +_load_state_dict(state)
        +get_action()
        +get_a_probs()
        +update_weights(weights)
    }

    class EnvWrapper {
        +env: PokerEnv
        +step(action)
        +reset()
        +state_dict()
        +load_state_dict(state)
    }

    EvalAgentBase <|-- ConcreteAgent : implements
    EvalAgentBase "1" --> "1" EnvWrapper : contains
```

Sources: [PokerRL/rl/base_cls/EvalAgentBase.py:9-171]()

## Initialization and Configuration

The `EvalAgentBase` constructor sets up the core components needed for agent evaluation:

```mermaid
flowchart LR
    subgraph "EvalAgentBase Constructor"
        direction TB
        Init["__init__(t_prof, mode, device)"] --> StoreParams["Store parameters"]
        StoreParams --> InitRay["Initialize Ray for distributed computing"]
        InitRay --> CreateEnvBuilder["Create environment builder"]
        CreateEnvBuilder --> CreateEnvWrapper["Create internal environment wrapper"]
        CreateEnvWrapper --> SetDevice["Set computation device"]
    end
```

Sources: [PokerRL/rl/base_cls/EvalAgentBase.py:17-36]()

### Constructor Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `t_prof` | `TrainingProfile` | Contains training configuration parameters |
| `mode` | Any | Specifies the evaluation mode for the agent (must be one of `ALL_MODES`) |
| `device` | `torch.device` | The device on which the agent operates (default: `t_prof.device_inference`) |

Sources: [PokerRL/rl/base_cls/EvalAgentBase.py:17-36]()

## Core Functionality

The `EvalAgentBase` provides three main categories of functionality:

1. **Agent Querying**: Methods to get action probabilities and decisions from the agent
2. **State Management**: Methods to save, load, and update agent state
3. **Environment Interaction**: Methods to notify the agent of game state changes

### Agent Querying Methods

These abstract methods must be implemented by concrete agent classes:

| Method | Purpose | Return Value |
|--------|---------|--------------|
| `get_a_probs_for_each_hand()` | Get action probabilities for every possible hand | Array of shape (RANGE_SIZE, N_ACTIONS) |
| `get_a_probs()` | Get action probabilities for current hand | Array of shape (N_ACTIONS) |
| `get_action(step_env, need_probs)` | Get the agent's selected action | (action, action_probs) |
| `get_action_frac_tuple(step_env)` | Get action as (action_type, raise_fraction) | (action_type, fraction) |

Sources: [PokerRL/rl/base_cls/EvalAgentBase.py:39-73]()

### State Management Methods

```mermaid
flowchart TB
    subgraph "State Management Flow"
        direction TB
        StateDict["state_dict()"] --> BaseStateDict["Base state dict:\nt_prof, mode, env, agent"]
        BaseStateDict --> CustomStateDict["_state_dict()\n(implemented by subclass)"]
        
        LoadState["load_state_dict(state)"] --> LoadEnv["Load environment state"]
        LoadEnv --> SetMode["Set mode"]
        SetMode --> CustomLoadState["_load_state_dict(state)\n(implemented by subclass)"]
        
        UpdateWeights["update_weights()\n(abstract)"] --> UpdateAgentParams["Update agent parameters\n(implemented by subclass)"]
    end
```

The state management functionality allows for:
- Saving agent state to disk
- Loading agent state from disk
- Updating agent weights/parameters during evaluation

Sources: [PokerRL/rl/base_cls/EvalAgentBase.py:75-111](), [PokerRL/rl/base_cls/EvalAgentBase.py:154-170]()

### Environment Interaction Methods

These methods facilitate interaction between the agent and its internal environment:

```mermaid
sequenceDiagram
    participant Evaluator
    participant EvalAgent as "EvalAgentBase"
    participant EnvWrapper
    participant Env as "PokerEnv"
    
    Evaluator->>EvalAgent: reset(deck_state_dict)
    EvalAgent->>EnvWrapper: reset(deck_state_dict)
    EnvWrapper->>Env: reset()
    
    Evaluator->>EvalAgent: get_action()
    EvalAgent->>EvalAgent: Internal agent logic
    EvalAgent-->>Evaluator: action
    
    Evaluator->>EvalAgent: notify_of_action(p_id, action)
    EvalAgent->>EnvWrapper: step(action)
    EnvWrapper->>Env: step(action)
    Env-->>EnvWrapper: observation, reward, done, info
    EnvWrapper-->>EvalAgent: updated environment state
```

Sources: [PokerRL/rl/base_cls/EvalAgentBase.py:113-152]()

## Implementation Guide

To implement a concrete agent class extending `EvalAgentBase`, you must override the following abstract methods:

| Required Method | Description |
|-----------------|-------------|
| `get_a_probs_for_each_hand()` | Return action probabilities for each possible hand |
| `get_a_probs()` | Return action probabilities for the current hand |
| `get_action()` | Return the agent's selected action |
| `get_action_frac_tuple()` | Return action as (action_type, raise_fraction) tuple |
| `_state_dict()` | Return agent-specific state for serialization |
| `_load_state_dict(state)` | Load agent-specific state from serialized data |
| `update_weights(weights_for_eval_agent)` | Update agent weights/parameters |
| `can_compute_mode()` | Check if the agent can be evaluated in current mode |

Additionally, subclasses must define:
- `ALL_MODES` class variable: List of all valid evaluation modes

```mermaid
flowchart TD
    subgraph "Extending EvalAgentBase"
        direction TB
        EvalAgentBase["EvalAgentBase"] --> |extend| ConcreteAgent["ConcreteAgent"]
        
        ConcreteAgent --> DefineALLMODES["Define ALL_MODES class variable"]
        ConcreteAgent --> ImplementActionMethods["Implement action methods:\n- get_action()\n- get_a_probs()\n- get_a_probs_for_each_hand()\n- get_action_frac_tuple()"]
        ConcreteAgent --> ImplementStateMethods["Implement state methods:\n- _state_dict()\n- _load_state_dict()\n- update_weights()\n- can_compute_mode()"]
    end
```

Sources: [PokerRL/rl/base_cls/EvalAgentBase.py:9-111]()

## Integration with Evaluation System

The `EvalAgentBase` is a critical component in the evaluation system, serving as the interface between evaluation logic and specific agent implementations:

```mermaid
flowchart LR
    subgraph "Evaluation System Integration"
        direction LR
        Evaluator["Evaluator"] --> |"creates/configures"| EvalAgentBase
        Evaluator --> |"queries"| EvalAgentBase
        
        EvalAgentBase --> |"manages"| EnvWrapper["Internal EnvWrapper"]
        EvalAgentBase --> |"delegates to"| ConcreteAgent["Concrete Agent Implementation"]
        
        EnvWrapper --> |"simulates"| PokerEnv["PokerEnv"]
        
        Evaluator --> |"collects metrics from"| EvalAgentBase
    end
```

Key integration points:
1. Evaluators create and configure `EvalAgentBase` instances
2. `EvalAgentBase` maintains its own internal environment
3. Evaluators query the agent through standardized methods
4. Agent decisions are evaluated against the internal environment
5. Performance metrics are collected by evaluators

Sources: [PokerRL/rl/base_cls/EvalAgentBase.py:9-171]()

## Serialization and Persistence

The `EvalAgentBase` provides methods for serializing and deserializing agent state:

```mermaid
flowchart TB
    subgraph "Serialization and Persistence"
        direction TB
        StoreToDisk["store_to_disk(path, file_name)"] --> StateDict["state_dict()"]
        StateDict --> Pickle["do_pickle(obj, path, file_name)"]
        
        LoadFromDisk["load_from_disk(path_to_eval_agent)"] --> LoadPickle["load_pickle(path)"]
        LoadPickle --> CreateAgent["Create agent with t_prof"]
        CreateAgent --> LoadState["load_state_dict(state)"]
    end
```

This capability enables:
- Saving trained agents for later evaluation
- Loading pre-trained agents for comparison
- Distributing agents across different environments

Sources: [PokerRL/rl/base_cls/EvalAgentBase.py:154-170]()

---

# Page: Agent State Management

# Agent State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PokerRL/rl/base_cls/EvalAgentBase.py](PokerRL/rl/base_cls/EvalAgentBase.py)

</details>



## Purpose and Scope

This document explains how agent state is managed, stored, and loaded within the PokerRL evaluation framework. It covers the mechanisms for persisting agent states, handling environment states, and the standard interfaces for state management that all evaluation agents must implement. For information about the EvalAgentBase class itself and its core functionality, see [EvalAgentBase](#3.1).

## State Management Overview

The PokerRL framework provides a standardized approach to agent state management through the `EvalAgentBase` class. This ensures that all agents, regardless of their specific implementation, can be saved, loaded, and transferred consistently.

```mermaid
flowchart TD
    subgraph "Agent State Components"
        AgentState["Agent State"]
        EnvState["Environment State"]
        Mode["Mode Setting"]
        TrainingProfile["Training Profile"]
    end

    AgentState --> FullState["Complete State"]
    EnvState --> FullState
    Mode --> FullState
    TrainingProfile --> FullState

    FullState --> |"store_to_disk()"| DiskStorage["Disk Storage"]
    DiskStorage --> |"load_from_disk()"| RecreatedAgent["Recreated Agent"]
```

**Diagram: Agent State Components and Persistence Flow**

Sources: [PokerRL/rl/base_cls/EvalAgentBase.py:75-87](), [PokerRL/rl/base_cls/EvalAgentBase.py:160-170]()

## Core State Components

An agent's state consists of several key components:

| Component | Description | Management Method |
|-----------|-------------|-------------------|
| Training Profile | Configuration parameters for the agent | Stored directly in state dictionary |
| Mode | Current evaluation mode of the agent | Stored in state dictionary |
| Environment State | State of the internal poker environment | Managed via the environment wrapper |
| Agent-specific State | Agent implementation details (neural network weights, etc.) | Managed via `_state_dict()` and `_load_state_dict()` |

Sources: [PokerRL/rl/base_cls/EvalAgentBase.py:75-87]()

## State Management Interface

The `EvalAgentBase` class defines a standardized interface for state management through the following key methods:

```mermaid
classDiagram
    class EvalAgentBase {
        +state_dict()
        +load_state_dict(state)
        +_state_dict()
        +_load_state_dict(state)
        +env_state_dict()
        +load_env_state_dict(state_dict)
        +store_to_disk(path, file_name)
        +load_from_disk(path_to_eval_agent)
    }

    class ConcreteAgent {
        +_state_dict()
        +_load_state_dict(state)
    }

    EvalAgentBase <|-- ConcreteAgent : extends
```

**Diagram: State Management Method Hierarchy**

Sources: [PokerRL/rl/base_cls/EvalAgentBase.py:75-95](), [PokerRL/rl/base_cls/EvalAgentBase.py:154-170]()

### Standard State Dictionary Structure

The standard state dictionary returned by `state_dict()` includes:

```python
{
    "t_prof": self.t_prof,         # Training profile
    "mode": self._mode,            # Current evaluation mode
    "env": self._internal_env_wrapper.state_dict(), # Environment state
    "agent": self._state_dict(),   # Agent-specific state
}
```

This structure provides a consistent format for storing all necessary components to fully recreate an agent's state.

Sources: [PokerRL/rl/base_cls/EvalAgentBase.py:75-82]()

## Agent-Specific State Management

Concrete agent implementations must provide two key methods:

1. `_state_dict()`: Returns a dictionary containing all agent-specific state information
2. `_load_state_dict(state)`: Loads agent-specific state from a previously saved dictionary

These methods are called by the standard `state_dict()` and `load_state_dict()` methods, allowing the generic state management framework to handle agent-specific implementation details.

Sources: [PokerRL/rl/base_cls/EvalAgentBase.py:89-95]()

## State Persistence Workflow

The following diagram illustrates the complete workflow for saving and loading agent state:

```mermaid
sequenceDiagram
    participant EA as "EvalAgent"
    participant Env as "InternalEnvWrapper"
    participant File as "File System"

    %% Saving state to disk
    EA->>EA: state_dict()
    EA->>Env: state_dict()
    Env-->>EA: environment state
    EA->>EA: _state_dict()
    EA->>EA: store_to_disk(path, file_name)
    EA->>File: do_pickle(obj, path, file_name)

    %% Loading state from disk
    EA->>File: load_pickle(path)
    File-->>EA: state
    EA->>EA: load_state_dict(state)
    EA->>Env: load_state_dict(state["env"])
    EA->>EA: _load_state_dict(state["agent"])
```

**Diagram: Agent State Save/Load Sequence**

Sources: [PokerRL/rl/base_cls/EvalAgentBase.py:160-170](), [PokerRL/rl/base_cls/EvalAgentBase.py:84-87]()

## Environment State Management

The internal environment wrapper is a key component of an agent's state. The `EvalAgentBase` provides specific methods for managing environment state:

1. `env_state_dict()`: Gets the current state of the internal environment
2. `load_env_state_dict(state_dict)`: Loads a specific environment state
3. `reset(deck_state_dict=None)`: Resets the internal environment, optionally with a specific deck state
4. `notify_of_reset()`: Notifies the agent that the environment has been reset

These methods allow for precise control over the environment's state during evaluation, enabling reproducible testing and comparison of agents.

Sources: [PokerRL/rl/base_cls/EvalAgentBase.py:146-158]()

## Agent Mode Management

Agents in PokerRL can operate in different evaluation modes. The mode management is handled through:

```mermaid
flowchart LR
    subgraph "Mode Management"
        SetMode["set_mode(mode)"] --> ValidateMode["Validate against ALL_MODES"]
        ValidateMode --> StoreMode["Store new mode"]
        GetMode["get_mode()"] --> ReturnMode["Return current mode"]
        CanCompute["can_compute_mode()"] --> CheckConditions["Check if current mode can be computed"]
    end
```

**Diagram: Agent Mode Management Flow**

Sources: [PokerRL/rl/base_cls/EvalAgentBase.py:116-122](), [PokerRL/rl/base_cls/EvalAgentBase.py:104-110]()

## Updating Agent Weights

The framework provides a standard method for updating agent weights without reconstructing the entire agent:

```python
def update_weights(self, weights_for_eval_agent):
    # To be implemented by concrete agents
    pass
```

This allows for incremental updates to agent parameters during training and evaluation.

Sources: [PokerRL/rl/base_cls/EvalAgentBase.py:97-102]()

## Complete State Management Example

The following diagram shows a complete example of the state management lifecycle:

```mermaid
flowchart TD
    subgraph "Agent Creation and Training"
        Create["Create Agent"] --> Train["Train Agent"]
        Train --> UpdateWeights["Update Weights"]
    end

    subgraph "State Management"
        UpdateWeights --> SaveState["state_dict()"]
        SaveState --> StoreToDisk["store_to_disk()"]
        StoreToDisk --> DiskStorage["Serialized State on Disk"]
        DiskStorage --> LoadFromDisk["load_from_disk()"]
        LoadFromDisk --> RecreatedAgent["Recreated Agent"]
        RecreatedAgent --> LoadState["load_state_dict()"]
        LoadState --> Evaluate["Evaluate Agent"]
    end

    subgraph "Environment Control"
        RecreatedAgent --> ResetEnv["reset()"]
        ResetEnv --> SetState["set_to_public_tree_node_state()"]
        SetState --> ModifyEnv["Modify Environment"]
        ModifyEnv --> EnvState["env_state_dict()"]
        EnvState --> SaveEnvState["Save Environment State"]
        SaveEnvState --> LoadEnvState["load_env_state_dict()"]
        LoadEnvState --> Evaluate
    end
```

**Diagram: Complete Agent State Management Lifecycle**

Sources: [PokerRL/rl/base_cls/EvalAgentBase.py:75-170]()

## Implementation Requirements for Concrete Agents

When implementing a concrete agent that extends `EvalAgentBase`, developers must:

1. Implement `_state_dict()` to return all agent-specific state
2. Implement `_load_state_dict(state)` to load agent-specific state
3. Define `ALL_MODES` class variable with all supported evaluation modes
4. Implement `can_compute_mode()` to check if the current mode can be evaluated
5. Implement `update_weights()` for incremental parameter updates

Sources: [PokerRL/rl/base_cls/EvalAgentBase.py:89-110]()

## Integration with Evaluation Framework

The state management system is designed to work seamlessly with the PokerRL evaluation framework, allowing agents to be:

1. Saved during training
2. Loaded for evaluation
3. Compared against other agents
4. Shared between different environments
5. Used in human-AI interactions

The standardized interface ensures that any agent implementation can be properly managed regardless of its internal complexity.

Sources: [PokerRL/rl/base_cls/EvalAgentBase.py:9-14]()

---

# Page: Interactive Play

# Interactive Play

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PokerRL/game/InteractiveGame.py](PokerRL/game/InteractiveGame.py)

</details>



The Interactive Play system in PokerRL allows humans to play poker against AI agents, observe AI agents playing against each other, or play against themselves in various poker game variants. This page documents how the `InteractiveGame` class operates to facilitate these interactions.

For information about the underlying agent evaluation framework that powers the AI players, see [Agent Evaluation Framework](#3).

## System Architecture

The interactive gameplay system connects human players with the poker environment and AI agents in a turn-based loop, managing game state, player actions, and visual feedback.

```mermaid
graph TD
    subgraph "Interactive Gameplay Components"
        InteractiveGame["InteractiveGame Class"]
        PokerEnv["Poker Environment"]
        EvalAgent["Evaluation Agent"]
        Human["Human Player"]
    end
    
    InteractiveGame -->|"initializes"| PokerEnv
    InteractiveGame -->|"coordinates with"| EvalAgent
    InteractiveGame -->|"receives input from"| Human
    InteractiveGame -->|"renders state to"| Human
    PokerEnv -->|"provides state to"| EvalAgent
    PokerEnv -->|"processes actions from"| Human
    PokerEnv -->|"processes actions from"| EvalAgent
```

Sources: [PokerRL/game/InteractiveGame.py:7-11]()

## InteractiveGame Class

The `InteractiveGame` class serves as the orchestrator for interactive poker play. It creates and manages the environment, handles turn control, processes actions from both human and AI players, and tracks game progress.

### Initialization Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `env_cls` | PokerEnv subclass | The poker environment class that defines the game rules |
| `env_args` | Environment arguments | Configuration for the poker environment |
| `seats_human_plays_list` | List of integers | Seat IDs controlled by human players |
| `eval_agent` | EvalAgentBase | Optional AI agent that controls non-human seats |

Sources: [PokerRL/game/InteractiveGame.py:12-33]()

### Core Properties

- `seats_human_plays_list`: List of seat IDs controlled by the human player
- `winnings_per_seat`: Running tally of chips won/lost by each player

Sources: [PokerRL/game/InteractiveGame.py:42-48]()

## Gameplay Flow

The interactive gameplay follows a specific sequence of operations that repeat for each poker hand.

```mermaid
sequenceDiagram
    participant Human as "Human Player"
    participant IG as "InteractiveGame"
    participant Env as "Poker Environment"
    participant Agent as "Eval Agent"
    
    Human->>IG: start_to_play()
    IG->>Human: Display tutorial
    
    loop For each poker hand
        IG->>Env: reset()
        IG->>Agent: reset(deck_state_dict)
        IG->>Env: render()
        
        loop Until hand complete
            IG->>Env: Get current_player
            
            alt Current player is human
                IG->>Human: human_api_ask_action()
                Human->>IG: Return action_tuple
                IG->>Agent: notify_of_processed_tuple_action()
            else Current player is AI
                IG->>Agent: get_action_frac_tuple()
                Agent->>IG: Return action and sizing
                IG->>IG: Convert to action_tuple
            end
            
            IG->>Env: _step(action_tuple)
            IG->>Env: render()
            
            alt Game is done
                IG->>IG: Update winnings_per_seat
                IG->>Human: Display winnings
                Human->>IG: Press Enter for next round
            end
        end
    end
```

Sources: [PokerRL/game/InteractiveGame.py:50-126]()

### Game Initialization

When starting an interactive play session:

1. The poker environment is created with `is_evaluating=True`
2. The environment is reset to begin a fresh game
3. The evaluation agent (if provided) is initialized 
4. Winnings are tracked for all seats

Sources: [PokerRL/game/InteractiveGame.py:33-40]()

### Turn-Based Action Processing

During gameplay, the system alternates between human and AI turns:

1. For human players:
   - The system calls `human_api_ask_action()` to get the player's action
   - The action is processed and the environment is updated
   - If an AI agent is present, it's notified of the human action

2. For AI players:
   - The system requests an action from the agent with `get_action_frac_tuple()`
   - The returned action index and fraction are converted to the environment's action format
   - The action is processed by the environment

Sources: [PokerRL/game/InteractiveGame.py:98-115]()

### Game State Synchronization

To ensure the AI agent makes decisions based on the correct game state (without seeing hidden information it shouldn't have access to):

1. At the start of each hand, the agent's internal environment is synchronized with the main environment using the deck state
2. After each human action, the agent is notified to keep its internal state in sync
3. The system performs validation checks to ensure critical game elements remain synchronized

Sources: [PokerRL/game/InteractiveGame.py:79-95]()

## Using the Interactive Game System

The interactive game system can be utilized in three main configurations:

### Human vs. AI Configuration

```python
# Create an interactive game where human plays seat 0 against AI in seat 1
interactive_game = InteractiveGame(
    env_cls=NoLimitHoldem,  # The poker variant to play
    env_args=NoLimitHoldemArgs(n_seats=2),  # Environment configuration
    seats_human_plays_list=[0],  # Human plays seat 0
    eval_agent=trained_agent  # AI agent plays other seats
)
```

### Human vs. Human Configuration

```python
# Create an interactive game where human plays all seats
interactive_game = InteractiveGame(
    env_cls=NoLimitHoldem,
    env_args=NoLimitHoldemArgs(n_seats=2),
    seats_human_plays_list=[0, 1],  # Human plays all seats
    eval_agent=None  # No AI agent needed
)
```

### AI vs. AI Observation

```python
# Create an interactive game where human observes AI playing against itself
interactive_game = InteractiveGame(
    env_cls=NoLimitHoldem,
    env_args=NoLimitHoldemArgs(n_seats=2),
    seats_human_plays_list=[],  # Human plays no seats
    eval_agent=trained_agent  # AI agent plays all seats
)
```

To start the interactive play session in any configuration:

```python
interactive_game.start_to_play()
```

Sources: [PokerRL/game/InteractiveGame.py:50-67]()

## Rendering Options

The game state can be rendered in different formats by specifying the `render_mode` parameter in `start_to_play()`:

```python
# Start interactive play with text-based rendering
interactive_game.start_to_play(render_mode="TEXT")
```

The default rendering mode displays:
- The poker table with current pot size
- Player stacks and positions
- Community cards
- Player hole cards (only those the current player should see)
- Available actions and bet sizes

Sources: [PokerRL/game/InteractiveGame.py:50-53](), [PokerRL/game/InteractiveGame.py:86-116]()

## Tracking Game Progress

The system maintains a running tally of chips won or lost by each player across multiple hands:

1. After each hand completes, rewards are converted to chips and added to each player's running total
2. The current winnings are displayed after each hand
3. The player is prompted to continue to the next hand

Sources: [PokerRL/game/InteractiveGame.py:121-126]()

The interactive play system provides a complete framework for human-AI poker gameplay, allowing for testing of trained agents against human opponents and educational demonstrations of poker strategies.

---

# Page: Human-AI Interaction

# Human-AI Interaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PokerRL/game/InteractiveGame.py](PokerRL/game/InteractiveGame.py)
- [PokerRL/rl/base_cls/EvalAgentBase.py](PokerRL/rl/base_cls/EvalAgentBase.py)

</details>



This page details how human players can interact with AI agents in the PokerRL framework. It focuses on the mechanism that enables humans to play poker against trained reinforcement learning agents through a command-line interface.

For information about the agent evaluation framework that underlies the AI behaviors, see [Agent Evaluation Framework](#3).

## Overview

The PokerRL framework provides a system for human-AI interaction through the `InteractiveGame` class. This class creates a controlled environment where human players can compete against AI agents (or play against themselves) in various poker variants.

```mermaid
flowchart TD
    subgraph "InteractiveGame"
        direction TB
        GameEnv["PokerEnv Instance"]
        HumanInterface["Command Line Interface"]
        TurnManager["Turn Management"]
        StateDisplay["Game State Renderer"]
    end
    
    EvalAgent["EvalAgentBase Implementation"] <--> InteractiveGame
    Human["Human Player"] <--> HumanInterface
    
    TurnManager --> |"Determines current player"| CurrentPlayer
    CurrentPlayer --> |"Human turn"| HumanInterface
    CurrentPlayer --> |"AI turn"| EvalAgent
    
    HumanInterface --> |"Action"| GameEnv
    EvalAgent --> |"Action"| GameEnv
    GameEnv --> StateDisplay
    StateDisplay --> Human
```

Sources: [PokerRL/game/InteractiveGame.py:1-50]()

## Interactive Game System

The `InteractiveGame` class serves as the central coordinator for human-AI interaction. It manages:

1. A poker environment instance
2. References to the AI agent(s)
3. Tracking which seats are played by humans
4. Game state rendering
5. Turn management between human and AI players
6. Score tracking across multiple rounds

```mermaid
classDiagram
    class InteractiveGame {
        -_env: PokerEnv
        -_eval_agent: EvalAgentBase
        -_seats_human_plays_list: list
        -_winnings_per_seat: list
        +start_to_play()
        +seats_human_plays_list
        +winnings_per_seat
    }
    
    class PokerEnv {
        +reset()
        +_step()
        +render()
        +human_api_ask_action()
        +print_tutorial()
    }
    
    class EvalAgentBase {
        +reset()
        +get_action_frac_tuple()
        +notify_of_processed_tuple_action()
    }
    
    InteractiveGame --> "1" PokerEnv: contains
    InteractiveGame --> "0..1" EvalAgentBase: references
```

Sources: [PokerRL/game/InteractiveGame.py:7-49]()

## Game Initialization

To enable human-AI interaction, you must initialize an `InteractiveGame` instance with:

1. The poker environment class
2. Environment arguments
3. A list of seat indices that human players will occupy
4. An `EvalAgentBase` implementation (if any seats will be played by the AI)

```python
# Example initialization
interactive_game = InteractiveGame(
    env_cls=NoLimitHoldem,              # The poker variant
    env_args=NoLimitHoldemArgs(n_seats=2),  # Environment configuration
    seats_human_plays_list=[0],         # Human plays seat 0, AI plays seat 1
    eval_agent=my_trained_agent          # Trained RL agent
)

# Start playing
interactive_game.start_to_play()
```

Sources: [PokerRL/game/InteractiveGame.py:12-40]()

## Game Flow and Turn Sequence

The interactive gameplay follows a structured sequence where the system alternates between human and AI turns based on the current player determined by the poker environment.

```mermaid
sequenceDiagram
    participant Human
    participant InteractiveGame as "InteractiveGame"
    participant PokerEnv as "PokerEnv"
    participant EvalAgent as "EvalAgentBase"
    
    Human->>InteractiveGame: start_to_play()
    InteractiveGame->>PokerEnv: reset()
    InteractiveGame->>EvalAgent: reset(deck_state_dict)
    InteractiveGame->>PokerEnv: render()
    InteractiveGame->>Human: Display game state
    
    loop Until game is done
        InteractiveGame->>PokerEnv: Get current_player
        
        alt Current player is human
            InteractiveGame->>Human: Ask for action
            Human->>InteractiveGame: Provide action
            InteractiveGame->>PokerEnv: _step(action_tuple)
            InteractiveGame->>EvalAgent: notify_of_processed_tuple_action()
        else Current player is AI
            InteractiveGame->>EvalAgent: get_action_frac_tuple()
            EvalAgent->>InteractiveGame: Return action
            InteractiveGame->>PokerEnv: _step(action_tuple)
        end
        
        InteractiveGame->>PokerEnv: render()
        InteractiveGame->>Human: Display updated game state
        
        InteractiveGame->>PokerEnv: Check if done
    end
    
    InteractiveGame->>InteractiveGame: Update winnings
    InteractiveGame->>Human: Display results
```

Sources: [PokerRL/game/InteractiveGame.py:50-126]()

## Human Interface

The human interface in PokerRL is text-based, with players interacting through the command line. The system:

1. Displays the current game state, including:
   - Cards
   - Pot size
   - Player stacks
   - Current player and available actions

2. Accepts human actions through standardized input:
   - For fold/check/call actions
   - For raise actions with custom bet sizing

When it's a human player's turn, the `human_api_ask_action()` method from the poker environment is used to request and process the human's action.

The interface also displays a tutorial at the beginning of the game to explain the available commands and game rules.

Sources: [PokerRL/game/InteractiveGame.py:52-66](), [PokerRL/game/InteractiveGame.py:98-101]()

## AI Agent Integration

The AI agent participates in the game through the `EvalAgentBase` interface. The `InteractiveGame` system communicates with the agent in several key ways:

1. At game start:
   - The agent's environment is synchronized with the main game environment using `reset(deck_state_dict)`

2. When a human player acts:
   - The agent is notified of the action using `notify_of_processed_tuple_action()`
   - This keeps the agent's internal state aligned with the actual game state

3. When it's the agent's turn:
   - The system calls `get_action_frac_tuple()` to get the agent's chosen action and bet sizing
   - The action is then processed and executed in the main environment

```mermaid
flowchart LR
    subgraph "InteractiveGame System"
        direction TB
        GameState["Game State in PokerEnv"]
        GameInterface["Interactive Interface"]
    end
    
    subgraph "EvalAgent System"
        direction TB
        InternalEnv["_internal_env_wrapper"]
        ActionSelection["Action Selection Logic"]
    end
    
    GameState -->|"Initialization with\ndeck_state_dict"| InternalEnv
    GameState -->|"Human actions via\nnotify_of_processed_tuple_action()"| InternalEnv
    ActionSelection -->|"get_action_frac_tuple()"| GameInterface
    InternalEnv -->|"Current state"| ActionSelection
```

Sources: [PokerRL/game/InteractiveGame.py:80-85](), [PokerRL/game/InteractiveGame.py:102-114](), [PokerRL/rl/base_cls/EvalAgentBase.py:133-151]()

## State Synchronization

A critical aspect of the human-AI interaction is maintaining synchronization between:
1. The main game environment in `InteractiveGame`
2. The agent's internal environment in `EvalAgentBase`

The system performs several checks to ensure the environments remain synchronized:
- Board cards match
- Side pots are equal
- Current player is the same
- Game round is the same

This synchronization ensures the AI agent has an accurate view of the game state when making decisions.

```mermaid
flowchart TD
    subgraph "Main Game Environment"
        MainEnv["PokerEnv in InteractiveGame"]
        MainCards["Cards & Board"]
        MainPots["Side Pots"]
        MainPlayer["Current Player"]
        MainRound["Current Round"]
    end
    
    subgraph "Agent's Internal Environment"
        AgentEnv["_internal_env_wrapper.env"]
        AgentCards["Cards & Board"]
        AgentPots["Side Pots"]
        AgentPlayer["Current Player"]
        AgentRound["Current Round"]
    end
    
    Reset["reset(deck_state_dict)"] --> |"Synchronize at start"| MainEnv
    Reset --> |"Synchronize at start"| AgentEnv
    
    NotifyAction["notify_of_processed_tuple_action()"] --> |"Update after human action"| AgentEnv
    
    MainCards -.-> |"Verify equal"| AgentCards
    MainPots -.-> |"Verify equal"| AgentPots
    MainPlayer -.-> |"Verify equal"| AgentPlayer
    MainRound -.-> |"Verify equal"| AgentRound
```

Sources: [PokerRL/game/InteractiveGame.py:90-96](), [PokerRL/rl/base_cls/EvalAgentBase.py:133-151]()

## Game Loop Structure

The `start_to_play()` method implements the main game loop that facilitates human-AI interaction. It consists of:

1. An outer loop that continues indefinitely (until manually stopped)
   - Each iteration represents a complete poker hand/episode
   - At the end of each hand, winnings are updated and displayed

2. An inner loop that manages a single poker hand
   - Continues until the hand is complete (`done` flag is True)
   - Handles the turn-by-turn actions of players
   - Renders the game state after each action

This structure allows for continuous play across multiple hands, with score tracking between hands.

Sources: [PokerRL/game/InteractiveGame.py:50-126]()

## Action Processing

Actions in the interactive system are handled differently depending on whether they come from human players or AI agents:

| Player Type | Action Source | Processing |
|-------------|---------------|------------|
| Human | `human_api_ask_action()` | Returns an action tuple that is passed directly to `_step()` |
| AI | `get_action_frac_tuple()` | Returns action index and raise fraction that are converted to an action tuple |

For AI raise actions, the system converts the fractional raise size (e.g., 0.5 for half-pot) to an actual raise amount using `get_fraction_of_pot_raise()`.

Sources: [PokerRL/game/InteractiveGame.py:98-115]()

## Example Usage

Here's how you would typically use the interactive game system to play against a trained agent:

1. Load a trained agent:
```python
from PokerRL.rl.agent_modules import DQNAgent
agent = DQNAgent.load_from_disk("path/to/saved_agent")
```

2. Create and start an interactive game:
```python
from PokerRL.game.InteractiveGame import InteractiveGame
from PokerRL.game.games import NoLimitHoldem, NoLimitHoldemArgs

# Create the interactive game with human as player 0
game = InteractiveGame(
    env_cls=NoLimitHoldem,
    env_args=NoLimitHoldemArgs(n_seats=2),
    seats_human_plays_list=[0],  # Human plays seat 0
    eval_agent=agent  # AI plays seat 1
)

# Start the game
game.start_to_play()
```

3. Follow the on-screen prompts to play poker against the AI agent.

Sources: [PokerRL/game/InteractiveGame.py:50-126]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PokerRL/game/_/rl_env/game_rules.py](PokerRL/game/_/rl_env/game_rules.py)
- [PokerRL/game/games.py](PokerRL/game/games.py)
- [PokerRL/rl/base_cls/EvalAgentBase.py](PokerRL/rl/base_cls/EvalAgentBase.py)

</details>



## Purpose and Scope

This guide provides instructions for developers who want to extend the PokerRL framework with new poker game variants or agent implementations. The framework's modular architecture makes it simple to add your own poker variants, betting structures, and reinforcement learning agents. 

For information about existing implementations, see [System Architecture](#1.1).

## System Extension Architecture

The PokerRL framework uses a composition approach for defining poker games and a standardized interface for evaluation agents.

```mermaid
classDiagram
    class GameRules {
        <<interface>>
        +N_HOLE_CARDS
        +N_RANKS
        +N_SUITS
        +ALL_ROUNDS_LIST
        +get_hand_rank()
        +get_lut_holder()
    }
    
    class BettingStructure {
        <<interface>>
        +IS_FIXED_LIMIT_GAME
        +IS_POT_LIMIT_GAME
        +SMALL_BLIND
        +BIG_BLIND
        +ANTE
    }
    
    class ConcreteGameVariant {
        +init()
        +step()
        +reset()
    }
    
    class EvalAgentBase {
        <<abstract>>
        +get_action()
        +get_a_probs()
        +state_dict()
        +load_state_dict()
        +update_weights()
        +_state_dict()
        +_load_state_dict()
    }
    
    class ConcreteAgent {
        +get_action()
        +get_a_probs()
        +_state_dict()
        +_load_state_dict()
        +update_weights()
    }
    
    GameRules <|-- ConcreteGameVariant : inherits
    BettingStructure <|-- ConcreteGameVariant : inherits
    EvalAgentBase <|-- ConcreteAgent : extends
    
    ConcreteGameVariant <-- ConcreteAgent : uses
```

Sources: [PokerRL/game/games.py](), [PokerRL/rl/base_cls/EvalAgentBase.py]()

## Creating New Poker Game Variants

### Understanding Game Rule Classes

Game rule classes define the specific rules of a poker variant, including:

- Number of hole cards (`N_HOLE_CARDS`)
- Number of ranks (`N_RANKS`) and suits (`N_SUITS`) in the deck
- Number of community cards for each round
- Rounds in the game
- Hand evaluation logic

The repository includes implementations for several rule sets:

| Game Rule Class | Description | Hole Cards | Community Cards |
|----------------|-------------|------------|-----------------|
| `LeducRules`   | Leduc Hold'em | 1 | 1 (flop only) |
| `BigLeducRules` | Larger version of Leduc | 1 | 1 (flop only) |
| `HoldemRules`  | Standard Texas Hold'em | 2 | 5 (flop, turn, river) |
| `FlopHoldemRules` | Holdem variant with only flop | 2 | 5 (all at once) |

Sources: [PokerRL/game/_/rl_env/game_rules.py]()

### Understanding Betting Structure Classes

Betting structure classes define how betting works in a poker game. PokerRL has the following implementations:

| Betting Structure | Description |
|------------------|-------------|
| `LimitPokerEnv`  | Fixed bet sizes (e.g., $2/$4 limit) |
| `NoLimitPokerEnv` | Variable bet sizes with no upper limit |
| `DiscretizedPokerEnv` | Discretized version of no-limit (predefined bet sizes) |

### Implementation Steps for a New Game Variant

To create a new poker game variant:

1. Choose or create a game rule class
2. Choose a betting structure class
3. Create a new class that inherits from both
4. Define game constants like blinds, stack sizes, etc.
5. Register the new game in `ALL_ENVS`

Here's a diagram illustrating the process:

```mermaid
flowchart TD
    A["1. Choose/Create Game Rules"] --> B["2. Choose Betting Structure"]
    B --> C["3. Create New Class with Multiple Inheritance"]
    C --> D["4. Define Game Constants"]
    D --> E["5. Register in ALL_ENVS"]
    E --> F["Game Ready to Use"]
```

### Example Implementation

Here's how a game variant is structured:

```python
class StandardLeduc(LeducRules, LimitPokerEnv):
    RULES = LeducRules
    IS_FIXED_LIMIT_GAME = True
    IS_POT_LIMIT_GAME = False
    MAX_N_RAISES_PER_ROUND = {
        Poker.PREFLOP: 2,
        Poker.FLOP: 2,
    }
    
    SMALL_BLIND = 0
    BIG_BLIND = 0
    ANTE = 1
    SMALL_BET = 2
    BIG_BET = 4
    DEFAULT_STACK_SIZE = 13
    
    # Initialize with both parent classes
    def __init__(self, env_args, lut_holder, is_evaluating):
        LeducRules.__init__(self)
        LimitPokerEnv.__init__(self,
                             env_args=env_args,
                             lut_holder=lut_holder,
                             is_evaluating=is_evaluating)
```

Sources: [PokerRL/game/games.py:15-50]()

### Registering a New Game Variant

After creating your game variant class, register it in the `ALL_ENVS` list:

```python
ALL_ENVS = [
    StandardLeduc,
    BigLeduc,
    NoLimitLeduc,
    # ... other existing games ...
    MyNewGameVariant,  # Add your new game here
]
```

Sources: [PokerRL/game/games.py:260-269]()

## Implementing New Evaluation Agents

### The EvalAgentBase Class

The `EvalAgentBase` class provides a standardized interface for all evaluation agents. It wraps agents with their own internal environment and defines methods for querying the agent for actions, probabilities, and state information.

```mermaid
classDiagram
    class EvalAgentBase {
        <<abstract>>
        +t_prof
        +_internal_env_wrapper
        +_mode
        +get_a_probs_for_each_hand()*
        +get_a_probs()*
        +get_action()*
        +state_dict()
        +load_state_dict()
        +update_weights()*
        +_state_dict()*
        +_load_state_dict()*
        +can_compute_mode()*
    }
    
    class CustomAgent {
        -_neural_network
        -_current_policy
        +get_a_probs_for_each_hand()
        +get_a_probs()
        +get_action()
        +_state_dict()
        +_load_state_dict()
        +update_weights()
        +can_compute_mode()
    }
    
    EvalAgentBase <|-- CustomAgent : implements
```

Sources: [PokerRL/rl/base_cls/EvalAgentBase.py:9-42]()

### Required Methods to Implement

When creating a new evaluation agent, you must implement several methods:

| Method | Purpose | Return Value |
|--------|---------|--------------|
| `get_a_probs_for_each_hand` | Get action probabilities for all hands | `np.ndarray(RANGE_SIZE, N_ACTIONS)` |
| `get_a_probs` | Get action probabilities for current hand | `np.ndarray(N_ACTIONS)` |
| `get_action` | Get the action to take | `action, probs_or_None` |
| `_state_dict` | Return agent-specific state | `dict` |
| `_load_state_dict` | Load agent-specific state | None |
| `update_weights` | Update the agent's weights | None |
| `can_compute_mode` | Check if agent can be evaluated in current mode | `bool` |

Sources: [PokerRL/rl/base_cls/EvalAgentBase.py:38-110]()

### State Management in Agents

The `EvalAgentBase` class handles state management through the `state_dict` and `load_state_dict` methods, which call the agent-specific `_state_dict` and `_load_state_dict` methods. Your implementation should:

1. Store all necessary parameters in `_state_dict`
2. Restore all parameters in `_load_state_dict`
3. Include agent-specific data like neural network weights

```python
def _state_dict(self):
    """Implement your agent's state_dict"""
    return {
        "policy_weights": self._policy.state_dict(),
        "algorithm_params": self._algorithm_params,
        # ... other agent-specific state
    }

def _load_state_dict(self, state):
    """Implement your agent's load_state_dict"""
    self._policy.load_state_dict(state["policy_weights"])
    self._algorithm_params = state["algorithm_params"]
    # ... load other agent-specific state
```

Sources: [PokerRL/rl/base_cls/EvalAgentBase.py:75-95]()

### Agent Implementation Workflow

```mermaid
flowchart TD
    A["1. Create class extending EvalAgentBase"] --> B["2. Implement required methods"]
    B --> C["3. Implement state management"]
    C --> D["4. Implement action selection logic"]
    D --> E["5. Test agent with different environments"]
```

## Best Practices

### For Game Variants

1. **Consistency**: Follow the same patterns as existing game variants.
2. **Clarity**: Clearly document the rules of your game variant.
3. **Testing**: Test your game variant with different scenarios.
4. **Performance**: Optimize hand evaluation logic for efficiency.

### For Agent Implementations

1. **Interface Compliance**: Implement all required methods of `EvalAgentBase`.
2. **State Management**: Ensure proper serialization and deserialization.
3. **Error Handling**: Handle edge cases and invalid states gracefully.
4. **Documentation**: Document your agent's algorithm and behavior.

### Testing Your Extensions

1. Test game variants with:
   - Different player configurations
   - Edge case scenarios (all-ins, ties, etc.)
   - Compatibility with existing agents

2. Test agents with:
   - Different game variants
   - Self-play
   - Against baseline agents

## Example Implementation Checklist

For a new game variant:
- [ ] Game rules class with hand evaluation logic
- [ ] Game class that inherits from rules and betting structure
- [ ] Game constants (blinds, antes, stack sizes)
- [ ] Registration in `ALL_ENVS`

For a new agent:
- [ ] Class extending `EvalAgentBase`
- [ ] Action selection logic
- [ ] State management methods
- [ ] Weight update method
- [ ] Mode computation check

Sources: [PokerRL/rl/base_cls/EvalAgentBase.py](), [PokerRL/game/games.py]()

## Conclusion

The PokerRL framework provides a flexible foundation for poker research. By following this guide, you can extend the framework with new game variants and agent implementations to support your specific research needs.

For more information on the existing system components, refer to the other pages in this wiki.
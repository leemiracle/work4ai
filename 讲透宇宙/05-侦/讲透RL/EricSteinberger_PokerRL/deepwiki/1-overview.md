<!-- source: DeepWiki mcp.deepwiki.com · repo EricSteinberger/PokerRL · page 1 Overview · fetched 2026-11-13 -->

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


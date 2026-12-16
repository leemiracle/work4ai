<!-- source: DeepWiki mcp.deepwiki.com · repo EricSteinberger/PokerRL · page 2 Poker Game Environment · fetched 2026-11-13 -->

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


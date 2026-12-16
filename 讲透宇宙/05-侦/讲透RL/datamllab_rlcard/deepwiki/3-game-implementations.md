<!-- source: DeepWiki mcp.deepwiki.com · repo datamllab/rlcard · page 3 Game Implementations · fetched 2026-11-13 -->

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


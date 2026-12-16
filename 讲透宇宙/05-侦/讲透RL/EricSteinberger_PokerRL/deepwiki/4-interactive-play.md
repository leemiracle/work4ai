<!-- source: DeepWiki mcp.deepwiki.com · repo EricSteinberger/PokerRL · page 4 Interactive Play · fetched 2026-11-13 -->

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


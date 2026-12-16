<!-- source: DeepWiki mcp.deepwiki.com · repo EricSteinberger/PokerRL · page 5 Development Guide · fetched 2026-11-13 -->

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
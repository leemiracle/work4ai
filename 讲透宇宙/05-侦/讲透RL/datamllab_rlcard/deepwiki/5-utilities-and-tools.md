<!-- source: DeepWiki mcp.deepwiki.com · repo datamllab/rlcard · page 5 Utilities and Tools · fetched 2026-11-13 -->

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


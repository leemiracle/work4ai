<!-- source: DeepWiki mcp.deepwiki.com · repo datamllab/rlcard · page 7 Extending RLCard · fetched 2026-11-13 -->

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


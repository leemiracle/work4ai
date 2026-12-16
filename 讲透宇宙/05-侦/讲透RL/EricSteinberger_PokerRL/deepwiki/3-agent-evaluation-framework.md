<!-- source: DeepWiki mcp.deepwiki.com · repo EricSteinberger/PokerRL · page 3 Agent Evaluation Framework · fetched 2026-11-13 -->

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


<!-- source: DeepWiki mcp.deepwiki.com · repo carla-rl-gym/carla-rl · page 4 Reinforcement Learning Agents · fetched 2026-12-07 -->

# Reinforcement Learning Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/agents/__init__.py](client/agents/__init__.py)
- [client/agents/forward_agent.py](client/agents/forward_agent.py)

</details>



This document provides an overview of the reinforcement learning agent framework in the CARLA RL repository. It covers the common agent interface, the available agent implementations, and how agents integrate with the broader system architecture.

For detailed implementation specifics of individual agents, see [A2C Agent](#4.1), [PPO Agent](#4.2), and [Forward Agent](#4.3). For information about how agent actions are converted to CARLA controls, see [Action Processing](#4.4).

## Agent Framework Overview

The agent framework provides a unified interface for different reinforcement learning algorithms to interact with the CARLA simulator. All agents implement a common interface that enables the training system to work with any agent type through polymorphism.

## Agent Architecture

The following diagram shows the relationship between the agent classes and their core components:

```mermaid
classDiagram
    class Agent {
        <<CARLA Base>>
        "Base interface from CARLA"
        +run_step()
    }
    
    class ForwardCarla {
        "Simple baseline agent"
        +act()
        +get_value()
        +update()
        +action_type: str
    }
    
    class A2CCarla {
        "Advantage Actor-Critic"
        +model: Policy
        +optimizer: RMSprop|KFAC
        +update()
        +act()
        +get_value()
    }
    
    class PPOCarla {
        "Proximal Policy Optimization"
        +model: Policy
        +optimizer: Adam
        +update()
        +act()
        +get_value()
    }
    
    class Policy {
        "Neural Network Policy"
        +act()
        +evaluate_actions()
        +get_value()
    }
    
    Agent <|-- ForwardCarla
    Agent <|-- A2CCarla
    Agent <|-- PPOCarla
    
    A2CCarla --> Policy
    PPOCarla --> Policy
```

**Sources:** [client/agents/__init__.py:1-4](), [client/agents/forward_agent.py:7-31]()

## Common Agent Interface

All reinforcement learning agents in the framework implement three core methods that enable interaction with the training loop:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `act()` | Generate actions from observations | `value, action, log_prob, hidden_states` |
| `get_value()` | Estimate state value for critic | `torch.Tensor` |
| `update()` | Update agent parameters from rollouts | `value_loss, action_loss, dist_entropy` |

### Method Signatures

The agents implement these methods with the following signatures:

- **`act(obs, hidden_states, masks)`** - Takes current observations, hidden states, and attention masks, returns action selection results
- **`get_value(obs, hidden_state, mask)`** - Evaluates the current state value for the critic component
- **`update(rollouts)`** - Performs parameter updates using collected experience rollouts

**Sources:** [client/agents/forward_agent.py:17-30]()

## Agent Integration Flow

The following diagram illustrates how agents integrate with the training system and CARLA communication:

```mermaid
sequenceDiagram
    participant TrainingLoop as "train.py"
    participant Agent as "RL Agent"
    participant ActionConverter as "action_utils"
    participant CarlaClient as "CarlaClient"
    participant CarlaServer as "CARLA Server"
    
    TrainingLoop->>Agent: "act(observations)"
    Agent->>Agent: "Neural network forward pass"
    Agent->>TrainingLoop: "value, action, log_prob"
    TrainingLoop->>ActionConverter: "action_to_control(action)"
    ActionConverter->>CarlaClient: "VehicleControl object"
    CarlaClient->>CarlaServer: "Send control commands"
    
    CarlaServer->>CarlaClient: "New measurements & sensors"
    CarlaClient->>TrainingLoop: "Next observations"
    
    opt Learning Phase
        TrainingLoop->>Agent: "update(rollouts)"
        Agent->>Agent: "Backpropagation & optimization"
        Agent->>TrainingLoop: "loss values"
    end
```

**Sources:** [client/agents/forward_agent.py:20-26](), [client/agents/__init__.py:1-3]()

## Available Agent Types

The framework currently provides three agent implementations:

### ForwardCarla
A simple baseline agent that drives straight forward without learning. This agent serves as a reference implementation and testing baseline.

- **Purpose**: Simple baseline for comparison
- **Action Strategy**: Fixed throttle (0.9), no steering or braking
- **Learning**: No parameter updates (`update()` returns zeros)

### A2CCarla  
Implementation of the Advantage Actor-Critic algorithm with optional KFAC optimization.

- **Algorithm**: Advantage Actor-Critic (A2C)
- **Optimizer Options**: RMSprop or KFAC (Kronecker-Factored Approximate Curvature)
- **Features**: Actor-critic architecture with value function estimation

### PPOCarla
Implementation of Proximal Policy Optimization, a policy gradient method.

- **Algorithm**: Proximal Policy Optimization (PPO)
- **Optimizer**: Adam
- **Features**: Clipped surrogate objective for stable policy updates

**Sources:** [client/agents/__init__.py:1-3](), [client/agents/forward_agent.py:7-11]()

## Agent Configuration

Agents are configured through YAML configuration files and command-line arguments. The agent type is specified during training initialization, and each agent type has its own set of hyperparameters.

The agent registry in [`client/agents/__init__.py`]() imports all available agents, making them accessible to the training system through a unified interface.

**Sources:** [client/agents/__init__.py:1-4]()

---


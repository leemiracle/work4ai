<!-- source: DeepWiki mcp.deepwiki.com · repo FilippoAiraldi/mpc-reinforcement-learning · page 3 Agents · fetched 2026-12-07 -->

# Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mpcrl/agents/lstd_dpg.py](src/mpcrl/agents/lstd_dpg.py)
- [src/mpcrl/agents/lstd_q_learning.py](src/mpcrl/agents/lstd_q_learning.py)
- [tests/data_test_examples_linux.mat](tests/data_test_examples_linux.mat)
- [tests/data_test_examples_win32.mat](tests/data_test_examples_win32.mat)
- [tests/test_agent.py](tests/test_agent.py)
- [tests/test_examples.py](tests/test_examples.py)

</details>



This document covers the reinforcement learning agents available in the mpcrl library. These agents implement Model Predictive Control-based Reinforcement Learning algorithms, where MPC controllers serve as both policy providers and function approximators. The agents learn to optimize MPC parameters through various RL approaches including Q-learning, deterministic policy gradients, and gradient-free optimization.

For information about base agent classes and their common functionality, see [Base Agent Classes](#3.1). For detailed coverage of specific optimization algorithms used by agents, see [Optimization](#5).

## Agent Class Hierarchy

The mpcrl library implements a structured hierarchy of agent classes that provides increasingly specialized functionality for reinforcement learning with MPC.

```mermaid
classDiagram
    class Agent {
        +Mpc V
        +Mpc Q  
        +state_value()
        +action_value()
        +evaluate()
    }
    
    class LearningAgent {
        +LearnableParametersDict learnable_parameters
        +ExperienceReplay experience
        +ExplorationStrategy exploration
        +store_experience()
        +update()*
        +train_one_episode()*
    }
    
    class RlLearningAgent {
        +float discount_factor
        +GradientBasedOptimizer optimizer
        +UpdateStrategy update_strategy
        +WarmStartStrategy warmstart
        +train()
        +train_offpolicy()
    }
    
    class LstdQLearningAgent {
        +str hessian_type
        +list td_errors
        +train_one_episode()
        +train_one_rollout()
        +update()
    }
    
    class LstdDpgAgent {
        +int rollout_length
        +list policy_performances
        +list policy_gradients
        +train_one_episode()
        +update()
    }
    
    class GlobOptLearningAgent {
        +train_one_episode()
        +update()
    }
    
    Agent <|-- LearningAgent
    LearningAgent <|-- RlLearningAgent
    RlLearningAgent <|-- LstdQLearningAgent
    RlLearningAgent <|-- LstdDpgAgent
    RlLearningAgent <|-- GlobOptLearningAgent
```

**Sources:** [src/mpcrl/agents/lstd_q_learning.py:33-35](), [src/mpcrl/agents/lstd_dpg.py:36](), [tests/test_agent.py:91-97](), [tests/test_agent.py:444-470]()

## Main Agent Types

The library provides three primary reinforcement learning agents, each implementing different approaches to learning optimal MPC parameters.

| Agent | Algorithm | Learning Approach | Primary Use Case |
|-------|-----------|-------------------|------------------|
| `LstdQLearningAgent` | Q-Learning with LSTD | Value-based, TD learning | On-policy and off-policy learning |
| `LstdDpgAgent` | Deterministic Policy Gradient | Policy gradient with LSTD | On-policy learning with exploration |
| `GlobOptLearningAgent` | Gradient-free optimization | Ask-tell interface | Bayesian optimization, derivative-free |

### LstdQLearningAgent

The `LstdQLearningAgent` implements second-order Least-Squares Temporal Difference Q-learning. It learns action-value functions through temporal difference errors and supports both first-order and second-order optimization.

**Key Features:**
- Supports three hessian computation modes: `"none"`, `"approx"`, `"full"` [src/mpcrl/agents/lstd_q_learning.py:97-103]()
- Records temporal difference errors when `record_td_errors=True` [src/mpcrl/agents/lstd_q_learning.py:104-106]()
- Handles both on-policy episodes and off-policy rollouts [src/mpcrl/agents/lstd_q_learning.py:176-237]()
- Uses NLP sensitivity analysis for gradient computation [src/mpcrl/agents/lstd_q_learning.py:239-357]()

### LstdDpgAgent

The `LstdDpgAgent` implements Deterministic Policy Gradient learning with LSTD. It requires exploration and learns through rollout-based training with policy gradient estimation.

**Key Features:**
- Mandatory exploration requirement [src/mpcrl/agents/lstd_dpg.py:183-184]()
- Configurable rollout length for trajectory collection [src/mpcrl/agents/lstd_dpg.py:106-113]()
- Natural policy gradient support via Fisher information matrix [src/mpcrl/agents/lstd_dpg.py:99-105]()
- State feature functions for value approximation [src/mpcrl/agents/lstd_dpg.py:122-131]()

### GlobOptLearningAgent

The `GlobOptLearningAgent` supports gradient-free optimization methods through an ask-tell interface, enabling integration with Bayesian optimization and other derivative-free methods.

**Key Features:**
- Compatible with external optimization libraries like BoTorch [tests/test_examples.py:228-233]()
- No gradient computation required
- Suitable for noisy or non-differentiable objectives

## Agent Component Integration

The following diagram shows how agents integrate with core mpcrl components to implement the complete RL training loop.

```mermaid
graph TB
    subgraph "Agent Core"
        Agent["Agent<br/>(Base Class)"]
        V["V: Mpc<br/>(State Value)"]
        Q["Q: Mpc<br/>(Action Value)"]
    end
    
    subgraph "Learning Components"
        LP["LearnableParametersDict<br/>(θ parameters)"]
        ER["ExperienceReplay<br/>(Memory buffer)"]
        ES["ExplorationStrategy<br/>(ε-greedy, OU, etc)"]
        US["UpdateStrategy<br/>(Update frequency)"]
    end
    
    subgraph "Optimization"
        OPT["GradientBasedOptimizer<br/>(Adam, Newton, etc)"]
        SENS["NlpSensitivity<br/>(Gradient computation)"]
    end
    
    subgraph "MPC Integration"
        WS["WarmStartStrategy<br/>(Solver initialization)"]
        PARS["Fixed Parameters<br/>(Non-learnable)"]
    end
    
    Agent --> V
    Agent --> Q
    Agent --> LP
    Agent --> ER
    Agent --> ES
    Agent --> US
    Agent --> OPT
    Agent --> WS
    Agent --> PARS
    
    V --> SENS
    Q --> SENS
    OPT --> LP
```

**Sources:** [src/mpcrl/agents/lstd_q_learning.py:126-160](), [src/mpcrl/agents/lstd_dpg.py:158-200](), [tests/test_examples.py:66-98]()

## Training Methods

Agents provide multiple training interfaces to accommodate different learning scenarios and data availability.

### Episode-Based Training

All agents support `train()` for standard episodic RL training where the agent interacts with an environment:

```python
# Standard training loop
returns = agent.train(env=environment, episodes=100, seed=42)
```

### Off-Policy Training

The `LstdQLearningAgent` supports `train_offpolicy()` for learning from pre-collected data:

```python
# Off-policy training from rollouts
agent.train_offpolicy(episode_rollouts=rollout_generator, seed=42)
```

**Sources:** [src/mpcrl/agents/lstd_q_learning.py:219-237](), [tests/test_examples.py:295-297]()

### Rollout-Based Training

The `LstdDpgAgent` operates on rollouts within episodes, collecting trajectory data before parameter updates:

- Configurable `rollout_length` parameter [src/mpcrl/agents/lstd_dpg.py:174]()  
- Automatic rollout consolidation [src/mpcrl/agents/lstd_dpg.py:350-366]()
- Policy performance tracking [src/mpcrl/agents/lstd_dpg.py:219-224]()

## Parameter Updates and Optimization

Agents use sophisticated parameter update mechanisms that combine temporal difference learning with second-order optimization methods.

### Update Strategies

All learning agents use `UpdateStrategy` objects to control when parameter updates occur:

- Timestep-based updates: `UpdateStrategy(n, "on_timestep_end")`
- Episode-based updates: `UpdateStrategy(n, "on_episode_end")`

### Hessian Computation Types

The Q-learning agent supports multiple hessian computation approaches for second-order optimization:

| Type | Description | Performance | Accuracy |
|------|-------------|-------------|----------|
| `"none"` | First-order only | Fast | Lower |
| `"approx"` | Approximate hessian via NLP sensitivity | Medium | Good |
| `"full"` | Full hessian with KKT conditions | Slow | Highest |

**Sources:** [src/mpcrl/agents/lstd_q_learning.py:239-357](), [src/mpcrl/agents/lstd_dpg.py:299-348]()

---


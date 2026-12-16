<!-- source: DeepWiki mcp.deepwiki.com · repo ugr-sail/sinergym · page 7 Control Strategies · fetched 2026-12-07 -->

# Control Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/index.html](docs/index.html)
- [docs/source/pages/deep-reinforcement-learning.rst](docs/source/pages/deep-reinforcement-learning.rst)
- [docs/source/pages/gcloudAPI.rst](docs/source/pages/gcloudAPI.rst)
- [docs/source/pages/github-actions.rst](docs/source/pages/github-actions.rst)
- [scripts/try_env.py](scripts/try_env.py)
- [sinergym/utils/controllers.py](sinergym/utils/controllers.py)
- [tests/test_controller.py](tests/test_controller.py)
- [try_env.py](try_env.py)

</details>



This document provides an overview of the different control strategies available in Sinergym for managing building energy systems. Control strategies determine how HVAC systems respond to environmental conditions and occupancy demands to optimize energy efficiency, comfort, and operational costs.

This page covers the high-level architecture and types of control approaches. For detailed information about specific implementations, see [Rule-Based Controllers](#7.1), [Deep Reinforcement Learning](#7.2), and [Training and Evaluation Scripts](#7.3). For information about reward design that guides intelligent controllers, see [Reward Functions](#6).

## Control Strategy Architecture

Sinergym supports multiple control paradigms that can be categorized into rule-based and learning-based approaches. All controllers implement a common interface pattern that integrates seamlessly with the Gymnasium environment framework.

### Controller Architecture Overview

```mermaid
graph TB
    subgraph "Environment Interface"
        A[Environment] --> B["action_space"]
        A --> C["observation_space"]
        A --> D["env.step(action)"]
        A --> E["env.reset()"]
    end

    subgraph "Controller Types"
        F[RandomController] --> G["act()"]
        H[RBC5Zone] --> I["act(observation)"]
        J[RBCDatacenter] --> K["act()"]
        L[RBCIncrementalDatacenter] --> M["act(observation)"]
        N["RL Agents (SB3)"] --> O["predict(observation)"]
    end

    subgraph "Rule-Based Logic"
        P["Static Rules"]
        Q["Seasonal Rules"]
        R["Feedback Control"]
        S["ASHRAE Standards"]
    end

    subgraph "Learning Components"
        T["Neural Networks"]
        U["Policy Optimization"]
        V["Value Functions"]
        W["Experience Replay"]
    end

    G --> D
    I --> D
    K --> D
    M --> D
    O --> D

    H --> P
    H --> Q
    J --> S
    L --> R
    L --> S

    N --> T
    N --> U
    N --> V
    N --> W
```

Sources: [sinergym/utils/controllers.py:1-154](), [docs/source/pages/deep-reinforcement-learning.rst:1-170]()

## Available Control Approaches

### Random Control

The simplest control strategy randomly samples actions from the environment's action space. This approach serves as a baseline for performance comparison and system testing.

| Controller | Purpose | Interface |
|------------|---------|-----------|
| `RandomController` | Baseline testing and comparison | `act()` returns random action |

### Rule-Based Control (RBC)

Rule-based controllers implement predefined logic based on domain knowledge, standards, and heuristics. These controllers do not require training and provide interpretable, deterministic behavior.

| Controller | Building Type | Control Logic |
|------------|---------------|---------------|
| `RBC5Zone` | Office buildings | Seasonal setpoint scheduling based on ASHRAE 55-2004 |
| `RBCDatacenter` | Data centers | Static temperature ranges per ASHRAE TC9.9 (2016) |
| `RBCIncrementalDatacenter` | Data centers | Feedback control with incremental adjustments |

### Deep Reinforcement Learning (DRL)

Machine learning-based controllers that learn optimal control policies through interaction with the environment. These approaches can adapt to complex, dynamic conditions and discover non-obvious control strategies.

| Framework | Integration | Key Features |
|-----------|-------------|--------------|
| Stable Baselines 3 | Native support | PPO, A2C, SAC, TD3 algorithms |
| Custom RL | Gymnasium interface | Any framework supporting Gym API |

## Controller Interface Design

All controllers in Sinergym follow a consistent interface pattern that enables seamless integration with environments and evaluation scripts.

### Controller Interface Pattern

```mermaid
graph LR
    subgraph "Controller Interface"
        A[Controller.__init__] --> B["env: Env"]
        C[Controller.act] --> D["observation?: List[Any]"]
        C --> E["returns: Sequence[Any]"]
    end

    subgraph "Environment Integration"
        F["observation_variables"] --> G["env.get_wrapper_attr()"]
        H["action_variables"] --> G
        I["action_space"] --> J["env.action_space"]
        K["observation_space"] --> L["env.observation_space"]
    end

    subgraph "Implementation Examples"
        M["RandomController.act()"] --> N["env.action_space.sample()"]
        O["RBC5Zone.act(obs)"] --> P["seasonal_logic(obs_dict)"]
        Q["RBCIncrementalDatacenter.act(obs)"] --> R["feedback_control(temperature)"]
    end

    B --> G
    D --> P
    D --> R
    E --> J
```

Sources: [sinergym/utils/controllers.py:11-29](), [sinergym/utils/controllers.py:31-76](), [sinergym/utils/controllers.py:105-154]()

## Integration with Simulation Environment

Controllers interact with Sinergym environments through the standard Gymnasium interface. The environment provides observations containing current building state, weather conditions, and temporal information, while controllers return actions representing setpoint adjustments or equipment control signals.

### Execution Flow

1. **Environment Reset**: Initialize building simulation and controller state
2. **Observation Processing**: Controllers receive current system state
3. **Action Generation**: Controllers compute control actions using their respective strategies
4. **Environment Step**: Actions are applied to the building simulation
5. **Feedback Loop**: Process continues until episode termination

The modular design allows controllers to be easily swapped or combined with environment wrappers for normalization, logging, and evaluation without code modifications.

## Performance Characteristics

| Control Type | Training Required | Interpretability | Adaptability | Performance Ceiling |
|--------------|------------------|------------------|--------------|-------------------|
| Random | No | High | None | Low |
| Rule-Based | No | High | Limited | Medium |
| Deep RL | Yes | Low | High | High |

Rule-based controllers provide immediate deployment capability and transparent decision-making, while reinforcement learning approaches offer superior performance potential at the cost of training complexity and reduced interpretability.

Sources: [sinergym/utils/controllers.py:1-154](), [try_env.py:22-57](), [tests/test_controller.py:1-51](), [docs/source/pages/deep-reinforcement-learning.rst:35-170]()

---


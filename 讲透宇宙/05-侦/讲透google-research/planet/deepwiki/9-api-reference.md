<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/planet · page 9 API Reference · fetched 2026-11-24 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [planet/control/__init__.py](planet/control/__init__.py)
- [planet/control/dummy_env.py](planet/control/dummy_env.py)
- [planet/control/temporal_difference.py](planet/control/temporal_difference.py)
- [planet/models/__init__.py](planet/models/__init__.py)

</details>



This document provides detailed API documentation for the key classes, functions, and interfaces exposed by the PlaNet codebase. This reference covers the core model architectures, control system components, environment abstractions, and utility functions that form the public API of the system.

For conceptual information about how these APIs work together, see [Models](#3) and [Control and Environment System](#5). For configuration examples that use these APIs, see [Configuration System](#2).

## Core Model APIs

The model APIs provide the foundational state-space model architectures used in PlaNet. All models inherit from a common `Base` class and implement consistent interfaces for state prediction and observation decoding.

### Model Architecture Overview

```mermaid
graph TD
    Base["Base (Abstract)"] --> DRNN["DRNN"]
    Base --> RSSM["RSSM"]
    Base --> SSM["SSM"]
    
    Base --> |"implements"| prior["prior()"]
    Base --> |"implements"| posterior["posterior()"]
    Base --> |"implements"| observe["observe()"]
    
    DRNN --> |"state type"| DrnnState["Deterministic Hidden State"]
    RSSM --> |"state type"| RssmState["Stochastic + Deterministic State"]
    SSM --> |"state type"| SsmState["Stochastic State Only"]
```

**Sources:** [planet/models/__init__.py:19-22]()

### Base Model Class

The `Base` class defines the abstract interface that all PlaNet models must implement:

| Method | Purpose | Returns |
|--------|---------|---------|
| `prior(prev_state, prev_action)` | Predict next state without observation | Prior state distribution |
| `posterior(prev_state, prev_action, obs)` | Update state with observation | Posterior state distribution |
| `observe(state, prev_action)` | Generate observation from state | Observation distribution |

**Sources:** [planet/models/__init__.py:19]()

### DRNN Model

The `DRNN` (Doubly Recurrent Neural Network) model implements a deterministic recurrent architecture with separate encoding and transition dynamics.

```mermaid
graph LR
    PrevState["prev_state"] --> Transition["DRNN Transition"]
    PrevAction["prev_action"] --> Transition
    Transition --> PriorState["prior_state"]
    
    Observation["observation"] --> Encoder["Encoder Network"]
    Encoder --> Feature["encoded_feature"]
    Feature --> Update["State Update"]
    PriorState --> Update
    Update --> PosteriorState["posterior_state"]
```

**Sources:** [planet/models/__init__.py:20]()

### RSSM Model

The `RSSM` (Recurrent State-Space Model) combines stochastic and deterministic state components for robust state representation.

**Sources:** [planet/models/__init__.py:21]()

### SSM Model

The `SSM` (State-Space Model) provides a purely stochastic state representation without deterministic components.

**Sources:** [planet/models/__init__.py:22]()

## Control System APIs

The control system provides environment interaction, planning, and simulation capabilities through a set of coordinated components.

### Control System Architecture

```mermaid
graph TD
    BatchEnvironment["BatchEnv"] --> InGraph["InGraphBatchEnv"]
    DummyEnvironment["DummyEnv"] --> BatchEnvironment
    
    BatchEnvironment --> Agent["MPCAgent"]
    Agent --> Planning["planning module"]
    Planning --> CEM["Cross-Entropy Method"]
    
    Agent --> Simulation["simulate()"]
    Simulation --> Episodes["random_episodes()"]
    
    Agent --> Returns["Temporal Difference"]
    Returns --> Discounted["discounted_return()"]
    Returns --> Lambda["lambda_return()"]
    Returns --> FixedStep["fixed_step_return()"]
```

**Sources:** [planet/control/__init__.py:19-28]()

### Environment APIs

#### BatchEnv

The `BatchEnv` class provides batch processing capabilities for multiple environment instances:

**Sources:** [planet/control/__init__.py:20]()

#### DummyEnv

The `DummyEnv` class implements a simple test environment for development and debugging:

| Property/Method | Type | Description |
|----------------|------|-------------|
| `observation_space` | `gym.spaces.Dict` | 64x64x3 image observations |
| `action_space` | `gym.spaces.Box` | 5-dimensional continuous actions |
| `reset()` | Method | Initialize episode and return observation |
| `step(action)` | Method | Execute action and return (obs, reward, done, info) |

```mermaid
graph LR
    Reset["reset()"] --> SampleObs["Sample Observation"]
    SampleObs --> InitStep["_step = 0"]
    
    Step["step(action)"] --> NewObs["Sample New Observation"]
    NewObs --> RandomReward["Random Reward [0,1]"]
    RandomReward --> CheckDone["_step >= 1000?"]
    CheckDone --> IncrStep["_step += 1"]
```

**Sources:** [planet/control/__init__.py:21](), [planet/control/dummy_env.py:23-53]()

#### InGraphBatchEnv

The `InGraphBatchEnv` class enables TensorFlow graph-based environment execution for improved performance.

**Sources:** [planet/control/__init__.py:22]()

### Agent APIs

#### MPCAgent

The `MPCAgent` class implements Model Predictive Control using learned world models for action selection.

**Sources:** [planet/control/__init__.py:23]()

### Simulation APIs

#### simulate Function

The `simulate` function orchestrates episode collection using agents and environments:

**Sources:** [planet/control/__init__.py:25]()

#### random_episodes Function

The `random_episodes` function generates episodes using random action selection for data collection:

**Sources:** [planet/control/__init__.py:24]()

### Planning APIs

The `planning` module provides action optimization algorithms for model predictive control:

**Sources:** [planet/control/__init__.py:19]()

## Utility Functions

### Temporal Difference Functions

PlaNet provides several functions for computing returns and value estimates used in planning and training:

#### discounted_return

Computes discounted Monte Carlo returns for reward sequences:

```python
discounted_return(reward, discount, bootstrap, axis, stop_gradient=True)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `reward` | `tf.Tensor` | Reward sequence tensor |
| `discount` | `float` | Discount factor |
| `bootstrap` | `tf.Tensor` | Bootstrap value for incomplete sequences |
| `axis` | `int` | Time dimension axis |
| `stop_gradient` | `bool` | Whether to stop gradients |

**Sources:** [planet/control/__init__.py:26](), [planet/control/temporal_difference.py:23-44]()

#### lambda_return

Computes λ-returns that blend multi-step returns of different lengths:

```python
lambda_return(reward, value, bootstrap, discount, lambda_, axis, stop_gradient=True)
```

**Sources:** [planet/control/__init__.py:28](), [planet/control/temporal_difference.py:47-73]()

#### fixed_step_return

Computes discounted N-step returns for fixed-length sequences:

```python
fixed_step_return(reward, value, discount, steps, axis, stop_gradient=True)
```

**Sources:** [planet/control/__init__.py:27](), [planet/control/temporal_difference.py:76-94]()

### Return Computation Flow

```mermaid
graph TD
    Rewards["reward sequence"] --> Choice{Return Type}
    
    Choice --> Monte["discounted_return()"]
    Choice --> Lambda["lambda_return()"]
    Choice --> FixedN["fixed_step_return()"]
    
    Monte --> |"λ=1"| MonteCarlo["Pure Monte Carlo"]
    Lambda --> |"λ=0"| OneStep["1-step TD"]
    Lambda --> |"0<λ<1"| Blended["Blended Returns"]
    FixedN --> |"steps=N"| NStep["N-step Returns"]
    
    MonteCarlo --> Values["Return Values"]
    OneStep --> Values
    Blended --> Values
    NStep --> Values
```

**Sources:** [planet/control/temporal_difference.py:23-94]()

## API Integration Patterns

### Model-Environment Integration

```mermaid
graph LR
    Environment["BatchEnv/DummyEnv"] --> |"observations"| Model["DRNN/RSSM/SSM"]
    Model --> |"state predictions"| Agent["MPCAgent"]
    Agent --> |"planned actions"| Environment
    
    Model --> |"rollouts"| Planning["planning module"]
    Planning --> |"optimized actions"| Agent
    
    Returns["temporal_difference.*"] --> |"value estimates"| Planning
```

**Sources:** [planet/control/__init__.py:19-28](), [planet/models/__init__.py:19-22]()

This API reference provides the foundation for understanding how to interact with PlaNet's core components. Each API is designed to work together as part of the complete model-based reinforcement learning system.
<!-- source: DeepWiki mcp.deepwiki.com · repo oxwhirl/pymarl · page 7 Extending PyMARL · fetched 2026-11-13 -->

# Extending PyMARL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config/default.yaml](src/config/default.yaml)
- [src/learners/__init__.py](src/learners/__init__.py)
- [src/modules/mixers/qmix.py](src/modules/mixers/qmix.py)

</details>



This document provides guidelines for extending the PyMARL framework with new algorithms, environments, and components. It explains the extension points available in the codebase and the steps required to integrate custom implementations. For information about running existing experiments, see [Running Experiments](#5), and for installation instructions, see [Installation](#1.1).

## Table of Contents

## 1. Extension Points Overview

PyMARL is designed with modularity in mind, offering several key extension points that allow researchers to implement and test new multi-agent reinforcement learning methods.

```mermaid
flowchart TD
    subgraph "PyMARL Extension Points"
        A["Algorithms"] --- A1["New MARL algorithm"]
        B["Learners"] --- B1["Custom learning method"]
        C["Mixers"] --- C1["Value function factorization"]
        D["Agents"] --- D1["Agent architecture"]
        E["Environments"] --- E1["New multi-agent tasks"]
        F["Runners"] --- F1["Custom episode execution"]
    end

    subgraph "Registration System"
        R["REGISTRY dictionaries"] --- R1["Component discovery"]
    end

    subgraph "Configuration"
        C2["YAML files"] --- C3["Parameter configuration"]
    end

    A --> R
    B --> R
    C --> R
    D --> R
    E --> R
    F --> R
    
    R --> C2
```

Sources: src/learners/__init__.py, src/config/default.yaml

## 2. Adding New Algorithms

PyMARL implements various MARL algorithms (QMIX, VDN, COMA, IQL, QTRAN) that can serve as templates for new algorithms. To add a new algorithm, you'll need to:

1. Create new algorithm components (learner, mixer if needed)
2. Register them in the appropriate registries
3. Create a configuration file

```mermaid
graph TD
    subgraph "Algorithm Implementation"
        A1["Create algorithm module"] --> A2["Implement learner class"]
        A2 --> A3["Implement mixer (if needed)"]
        A3 --> A4["Register components"]
    end
    
    subgraph "Configuration"
        B1["Create algorithm YAML"] --> B2["Set default parameters"]
    end
    
    A4 --> B1
    B2 --> C["Test algorithm"]
```

### 2.1 Component Registry System

PyMARL uses registry dictionaries to manage different algorithm components. When adding a new algorithm, you'll need to register your components in the appropriate registries:

```mermaid
graph LR
    subgraph "Registry System"
        L["Learners Registry"]
        M["Mixers Registry"]
        A["Agents Registry"]
        S["Schemes Registry"]
    end
    
    NewAlgorithm --> L
    NewAlgorithm --> M
    NewAlgorithm --> A
    NewAlgorithm --> S
```

For example, to register a new learner:

1. Create your learner class in a file under `src/learners/`
2. Add an import and registry entry in `src/learners/__init__.py` similar to existing entries

Sources: src/learners/__init__.py

## 3. Creating Custom Learners

Learners handle the training process for agents. Create a new learner by:

1. Creating a new class in the `src/learners/` directory
2. Implementing the required methods (initialization, training, saving/loading)
3. Registering it in `src/learners/__init__.py`

### 3.1 Learner Interface

A learner class should implement these key methods:

- `__init__(self, mac, scheme, logger, args)`: Initialize the learner with agents, data scheme, logger, and arguments
- `train(self, batch, t_env, episode_num)`: Update network parameters based on a batch of experiences
- `save_models(self, path)`: Save model parameters
- `load_models(self, path)`: Load model parameters

Example of registering a new learner:

```
# In src/learners/__init__.py
from .q_learner import QLearner
from .coma_learner import COMALearner
from .qtran_learner import QLearner as QTranLearner
from .my_new_learner import MyNewLearner  # Import your new learner

REGISTRY = {}

REGISTRY["q_learner"] = QLearner
REGISTRY["coma_learner"] = COMALearner
REGISTRY["qtran_learner"] = QTranLearner
REGISTRY["my_new_learner"] = MyNewLearner  # Register your new learner
```

Sources: src/learners/__init__.py

## 4. Implementing Custom Mixers

Mixers combine individual agent values into a team value. The QMIX and VDN algorithms use mixers to factorize the joint action-value function.

### 4.1 Mixer Interface

A mixer should implement:

- `__init__(self, args)`: Initialize the mixer with arguments
- `forward(self, agent_qs, states)`: Combine individual agent values based on the global state

```mermaid
graph TD
    subgraph "Mixer Structure"
        A["__init__(args)"] --> B["Setup network layers"]
        C["forward(agent_qs, states)"] --> D["Combine values"]
    end
    
    subgraph "Example: QMIX Mixer"
        Q1["Hypernetworks generate weights"]
        Q2["Monotonic constraints"]
        Q3["State-dependent mixing"]
    end
    
    D --> Q1
    D --> Q2
    D --> Q3
```

Example from QMIX mixer implementation:

The QMixer class in [src/modules/mixers/qmix.py:7-60]() demonstrates how to implement a mixer with state-dependent weights generated by hypernetworks.

Sources: src/modules/mixers/qmix.py

## 5. Creating Custom Agents

Agents define the policy or value network architecture. The default agent in PyMARL is an RNN-based agent.

### 5.1 Agent Interface

A custom agent should implement:

- `__init__(self, input_shape, args)`: Initialize the agent with input dimensions and arguments
- `forward(self, inputs, hidden_state)`: Process inputs to produce actions or values
- `init_hidden(self, batch_size)`: Initialize the hidden state

### 5.2 Agent Registration

Register your agent in the agent registry similar to learners and mixers.

## 6. Adding New Environments

PyMARL primarily works with the StarCraft II environment but can be extended to support other environments.

### 6.1 Environment Wrapper Requirements

To add a new environment:

1. Create a wrapper class in `src/envs/` that implements the required interface
2. Register it in the environment registry
3. Create a configuration file in `src/config/envs/`

### 6.2 Environment Interface

An environment wrapper should implement:

- `__init__(self, **kwargs)`: Initialize the environment
- `reset(self)`: Reset the environment and return the initial state
- `step(self, actions)`: Execute actions and return next state, rewards, done flags
- `get_obs(self)`: Return current observations
- `get_state(self)`: Return global state if available
- `get_avail_actions(self)`: Return available actions for each agent
- `get_stats(self)`: Return environment statistics

## 7. Configuration for Extensions

Each new component requires proper configuration. Configuration files are YAML-based and stored in the `src/config/` directory.

### 7.1 Algorithm Configuration

Create a YAML file for your algorithm in `src/config/algs/` that specifies:

- Learning parameters
- Network architecture
- Component selections

Example structure based on default.yaml:

```yaml
# For a new algorithm named "my_algo"
# src/config/algs/my_algo.yaml
name: "my_algo"

# Algorithm-specific parameters
learner: "my_new_learner"
mixer: "my_mixer"  # If applicable
agent: "rnn"  # Or your custom agent

# Learning hyperparameters
lr: 0.001
optimizer: "adam"
epsilon_start: 1.0
epsilon_finish: 0.05
epsilon_anneal_time: 50000

# Architecture parameters
hidden_dim: 64
mixing_embed_dim: 32
```

Sources: src/config/default.yaml

### 7.2 Environment Configuration

Similarly, create a YAML file for your environment in `src/config/envs/` specifying environment-specific parameters.

## 8. Best Practices for Extensions

1. **Follow existing patterns**: Use existing implementations as templates
2. **Test incrementally**: Implement and test one component at a time
3. **Maintain compatibility**: Ensure new components work with existing framework
4. **Document thoroughly**: Include comments and documentation for your extensions
5. **Version control**: Create branches for new features

```mermaid
graph TD
    subgraph "Extension Development Process"
        A["Study existing code"] --> B["Design extension"]
        B --> C["Implement components"]
        C --> D["Create configurations"]
        D --> E["Test with simple scenarios"]
        E --> F["Integrate with framework"]
        F --> G["Document & contribute"]
    end
```

## 9. Debugging Extensions

When implementing extensions, common issues include:

1. **Registration errors**: Ensure components are properly registered in the appropriate registry
2. **Configuration errors**: Verify that all required parameters are specified in configuration files
3. **Interface mismatches**: Make sure your components implement all required methods with the correct signatures
4. **Tensor dimension errors**: Check tensor shapes carefully, especially between agents and mixers

Use PyTorch's debugging tools and PyMARL's logging system to diagnose issues.

## 10. Example: Adding a New Algorithm

Here's a simplified workflow for adding a new algorithm:

```mermaid
graph TD
    A["Create learner class"] --> B["Implement algorithm logic"]
    B --> C["Create mixer (if needed)"]
    C --> D["Register components in registries"]
    D --> E["Create configuration file"]
    E --> F["Test algorithm"]
    
    subgraph "Implementation Details"
        B1["Define forward pass"]
        B2["Implement loss function"]
        B3["Define update rule"]
    end
    
    B --> B1
    B --> B2
    B --> B3
```

Start by studying similar algorithms as reference. For example, if your algorithm is Q-learning based, start with the QLearner implementation.

## Conclusion

PyMARL's modular architecture makes it flexible for implementing and testing new MARL algorithms. By following the patterns established in the codebase, you can extend various components to implement your custom algorithms, environments, or agent architectures.
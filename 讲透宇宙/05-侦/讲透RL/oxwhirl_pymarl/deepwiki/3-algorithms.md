<!-- source: DeepWiki mcp.deepwiki.com · repo oxwhirl/pymarl · page 3 Algorithms · fetched 2026-11-13 -->

# Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [src/learners/__init__.py](src/learners/__init__.py)

</details>



## Purpose and Scope

This document provides a technical overview of the multi-agent reinforcement learning (MARL) algorithms implemented in the PyMARL framework. It covers the fundamental approaches, architectures, and implementation details of each algorithm, as well as their relationships with other components of the framework. For detailed configuration information on specific algorithms, see [Algorithm Configuration](#2.2).

## Algorithm Overview

PyMARL implements several state-of-the-art cooperative multi-agent reinforcement learning algorithms, each with distinct approaches to training decentralized policies. The framework is designed to facilitate research and experimentation in MARL, with a focus on algorithms that enable decentralized execution while potentially leveraging centralized training.

```mermaid
graph TD
    subgraph "PyMARL Algorithm Classification"
        A["Multi-Agent Reinforcement<br>Learning Algorithms"]
        
        A --> B["Value-Based Methods"]
        A --> C["Policy Gradient Methods"]
        
        B --> D["Independent Learning<br>(IQL)"]
        B --> E["Value Factorization"]
        
        E --> F["Simple Summation<br>(VDN)"]
        E --> G["Monotonic Factorization<br>(QMIX)"]
        E --> H["Transformation-Based<br>(QTRAN)"]
        
        C --> I["Counterfactual Baselines<br>(COMA)"]
    end
```

Sources: [README.md:9-14]()

## Key Characteristics and Implementation

Each algorithm in PyMARL has distinct characteristics regarding how agent policies are trained and how value functions are decomposed or combined:

| Algorithm | Learning Approach | Training | Execution | Key Feature | Learner |
|-----------|-------------------|----------|-----------|-------------|---------|
| QMIX | Value-based | Centralized | Decentralized | Monotonic value function mixing | QLearner |
| VDN | Value-based | Centralized | Decentralized | Simple summation of agent values | QLearner |
| COMA | Policy gradient | Centralized | Decentralized | Counterfactual advantage functions | COMALearner |
| IQL | Value-based | Decentralized | Decentralized | Independent agent learning | QLearner |
| QTRAN | Value-based | Centralized | Decentralized | Transformation-based factorization | QTranLearner |

Sources: [src/learners/__init__.py:1-9](), [README.md:9-14]()

## Algorithm Architecture and Implementation Structure

The algorithms in PyMARL are implemented through a modular architecture that separates core algorithm logic, learning mechanisms, and agent execution.

```mermaid
graph TD
    subgraph "Code Structure"
        CONFIG["config/algs/*.yaml"] --> AGENT["Agent Classes"]
        CONFIG --> LEARNER["Learner Classes"]
        CONFIG --> MIXER["Mixer Classes"]
        
        AGENT --> CONTROLLER["Multi-Agent Controller<br>(MAC)"]
        LEARNER --> CONTROLLER
        MIXER --> LEARNER
        
        CONTROLLER --> RUNNER["Runner"]
    end
    
    subgraph "Implementation Components"
        REGISTRY["Algorithm Registry<br>src/components/registry.py"] --> ALG["Algorithm Selection"]
        QLEARNER["QLearner<br>src/learners/q_learner.py"] --> ALG
        COMALEARNER["COMALearner<br>src/learners/coma_learner.py"] --> ALG
        QTRANLEARNER["QTranLearner<br>src/learners/qtran_learner.py"] --> ALG
    end
```

Sources: [src/learners/__init__.py:1-9]()

### Learner Registration System

Algorithms are dynamically loaded through the registry pattern, allowing for flexible configuration and extension:

```mermaid
graph LR
    subgraph "Learner Registration"
        INIT["__init__.py"] --> REGISTRY["REGISTRY Dictionary"]
        REGISTRY --> Q["q_learner"]
        REGISTRY --> COMA["coma_learner"]
        REGISTRY --> QTRAN["qtran_learner"]
        
        Q --> QCLASS["QLearner Class"]
        COMA --> COMACLASS["COMALearner Class"]
        QTRAN --> QTRANCLASS["QTranLearner Class"]
    end
```

Sources: [src/learners/__init__.py:1-9]()

## Detailed Algorithm Descriptions

### QMIX

QMIX is a value-based method that uses a mixing network with monotonicity constraints to combine individual agent Q-values into a system-level Q-value, allowing for more complex value functions than simple summation.

Key characteristics:
- Implements centralized training with decentralized execution
- Uses a mixing network that enforces monotonicity constraints
- Maintains Individual agent Q-networks
- Allows for representation of complex joint action-values

QMIX ensures that the maximization of the joint action-value corresponds to each agent maximizing its individual action-value, enabling decentralized execution.

### VDN (Value Decomposition Networks)

VDN is a simpler value factorization approach that assumes the joint action-value function can be decomposed into a sum of individual agent value functions.

Key characteristics:
- Simpler architecture compared to QMIX
- Linear summation of individual agent values
- Shares the QLearner implementation with QMIX, but uses a different mixer

VDN serves as a baseline value factorization method and often performs well in environments with simpler coordination requirements.

### COMA (Counterfactual Multi-Agent Policy Gradients)

COMA is a policy gradient method that uses a centralized critic to train decentralized actors. It implements a counterfactual baseline to address the multi-agent credit assignment problem.

Key characteristics:
- Policy gradient approach rather than value-based
- Uses a counterfactual baseline to address credit assignment
- Requires a centralized critic during training
- Implemented with its dedicated COMALearner class

COMA directly optimizes policies rather than deriving them from value functions, making it suitable for large or continuous action spaces.

### IQL (Independent Q-Learning)

IQL treats each agent as an independent learner with its own Q-function, ignoring the non-stationarity of the environment from each agent's perspective.

Key characteristics:
- Fully decentralized training and execution
- No parameter sharing or explicit coordination mechanism
- Simplest approach to multi-agent learning
- Uses the same QLearner implementation as QMIX and VDN, but without a mixer

IQL serves as a baseline to demonstrate the benefits of more sophisticated coordination mechanisms in other algorithms.

### QTRAN (Q-Learning with Transformation)

QTRAN addresses the limitations of QMIX's monotonicity constraint by using a different factorization approach involving transformation of the joint action-value function.

Key characteristics:
- Allows for more general factorizations than QMIX
- Uses a transformation to bridge individual and joint Q-values
- More complex optimization problem
- Uses a specialized QTranLearner implementation

QTRAN can theoretically represent a broader class of value functions than QMIX, at the cost of additional complexity.

## Algorithm Selection and Integration

Algorithms in PyMARL are selected through the configuration system and integrated with the runner and environment components:

```mermaid
flowchart TD
    subgraph "Algorithm Selection Flow"
        CONFIG["Command-line Arguments<br>--config=ALGORITHM"] --> MAIN["main.py"]
        MAIN --> SACRED["Sacred Experiment"]
        SACRED --> RUNNER["Runner Instance"]
        RUNNER --> MAC["Multi-Agent Controller"]
        MAC --> ALGORITHM["Algorithm Components<br>(Learner, Mixer, Agents)"]
        
        ALGORITHM --> TRAIN["Training Loop"]
        TRAIN --> UPDATE["Parameter Updates"]
    end
```

Sources: [README.md:35-45]()

## Implementation Commonalities and Differences

While the algorithms differ in their approach to multi-agent learning, they share common implementation patterns in PyMARL:

1. All algorithms use a centralized runner to collect experiences
2. The Multi-Agent Controller (MAC) manages agent policy execution
3. Learners handle parameter updates based on algorithm-specific logic
4. QMIX, VDN, and IQL share the same QLearner implementation but differ in their mixing networks or lack thereof
5. COMA and QTRAN use specialized learner implementations for their unique approaches

This modular design facilitates comparison between algorithms and extension of the framework with new techniques.

Sources: [src/learners/__init__.py:1-9](), [README.md:9-14]()

---


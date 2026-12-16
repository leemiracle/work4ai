<!-- source: DeepWiki mcp.deepwiki.com · repo vojtamolda/reinforcement-learning-an-introduction · page 4 Function Approximation Methods (Part II) · fetched 2026-12-07 -->

# Function Approximation Methods (Part II)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter09/chapter09.note](chapter09/chapter09.note)
- [chapter09/chapter09.pdf](chapter09/chapter09.pdf)
- [chapter11/baird.py](chapter11/baird.py)
- [chapter11/chapter11.note](chapter11/chapter11.note)
- [chapter11/chapter11.pdf](chapter11/chapter11.pdf)
- [chapter11/exercise11-03.ipynb](chapter11/exercise11-03.ipynb)

</details>



## Purpose and Scope

This document covers the advanced reinforcement learning methods implemented in Part II of the textbook solutions, focusing on function approximation techniques, neural networks, and continuous spaces. This section builds upon the tabular methods from Part I and addresses the challenges of learning in large or continuous state spaces where traditional tabular approaches become impractical.

For information about tabular solution methods and foundational RL algorithms, see [Tabular Solution Methods (Part I)](#3).

## System Architecture Overview

The Function Approximation Methods implementation follows a layered architecture supporting both theoretical demonstrations and practical applications:

```mermaid
graph TB
    subgraph "Part II: Function Approximation Methods"
        CH09["Chapter 09<br/>On-Policy Prediction<br/>Memory Management"]
        CH10["Chapter 10<br/>On-Policy Control<br/>Methods"]
        CH11["Chapter 11<br/>Off-Policy Methods<br/>Divergence Examples"]
    end
    
    subgraph "Core Components"
        ENVS["Custom Environments<br/>BairdsCounterexample"]
        ALGOS["FA Algorithms<br/>Semi-gradient Methods"]
        DEMOS["Jupyter Notebooks<br/>Empirical Studies"]
    end
    
    subgraph "Technical Infrastructure"
        TORCH["PyTorch Integration"]
        GYM["OpenAI Gym Framework"]
        NUMPY["NumPy Arrays"]
        MATPLOTLIB["Visualization"]
    end
    
    CH09 --> ENVS
    CH11 --> ENVS
    ENVS --> ALGOS
    ALGOS --> DEMOS
    
    DEMOS --> TORCH
    DEMOS --> GYM
    DEMOS --> NUMPY
    DEMOS --> MATPLOTLIB
```

*Sources: Repository structure analysis, chapter11/exercise11-03.ipynb, chapter11/baird.py*

## Chapter 9: On-Policy Prediction with Function Approximation

Chapter 9 introduces function approximation for value function estimation in reinforcement learning, addressing the limitations of tabular methods when dealing with large state spaces. The implementation focuses on gradient-based methods and linear function approximation.

### Memory Management Concepts

The chapter implements virtual memory concepts and paging systems that parallel the mathematical foundations of function approximation. These concepts provide the infrastructure for handling continuous state representations and efficient parameter updates.

```mermaid
graph LR
    subgraph "Function Approximation Pipeline"
        STATE["State s"] --> FEATURES["Feature Vector φ(s)"]
        FEATURES --> PARAMS["Parameters θ"]
        PARAMS --> VALUE["Value v̂(s,θ)"]
        VALUE --> UPDATE["Gradient Update"]
        UPDATE --> PARAMS
    end
```

*Sources: chapter09/chapter09.pdf, repository architecture overview*

## Chapter 11: Off-Policy Methods and Divergence

Chapter 11 demonstrates critical issues with off-policy learning in function approximation settings, particularly the divergence problems that can occur with semi-gradient methods.

### Baird's Counterexample Implementation

The core implementation provides a concrete demonstration of divergence in off-policy learning through Baird's counterexample MDP:

```mermaid
graph TB
    subgraph "BairdsCounterexample Environment"
        INIT["BairdsCounterexample.__init__()"]
        STEP["step(action)"]
        RESET["reset()"]
        SEED["seed()"]
    end
    
    subgraph "State Space"
        UPPER["Upper States 0-5"]
        LOWER["Lower State 6"]
    end
    
    subgraph "Action Space" 
        DASHED["Dashed Action (0)<br/>→ Random Upper State"]
        SOLID["Solid Action (1)<br/>→ Lower State 6"]
    end
    
    STEP --> UPPER
    STEP --> LOWER
    DASHED --> UPPER
    SOLID --> LOWER
```

*Sources: chapter11/baird.py:5-42*

The `BairdsCounterexample` class implements the MDP from Figure 11.1 with specific characteristics:

- **Action Space**: `gym.spaces.Discrete(2)` representing dashed (0) and solid (1) actions
- **Observation Space**: `gym.spaces.Discrete(7)` for states 0-6
- **Reward Range**: `(0, 0)` indicating no rewards in this MDP
- **Transition Dynamics**: Implemented in `step()` method [chapter11/baird.py:18-27]()

### Semi-Gradient Q-Learning Divergence Demonstration

The Jupyter notebook implementation demonstrates the empirical divergence of weights in semi-gradient Q-learning:

```mermaid
flowchart TD
    SETUP["Environment Setup<br/>BairdsCounterexample-v0"]
    IMPORTS["Import Dependencies<br/>torch, numpy, matplotlib"]
    ALGO["Semi-Gradient Q-Learning<br/>Implementation"]
    EXPERIMENT["Empirical Weight<br/>Divergence Study"]
    RESULTS["Weight Divergence<br/>Visualization"]
    
    SETUP --> IMPORTS
    IMPORTS --> ALGO
    ALGO --> EXPERIMENT
    EXPERIMENT --> RESULTS
```

*Sources: chapter11/exercise11-03.ipynb:1-44*

### Environment Registration and Integration

The Baird environment integrates with the OpenAI Gym framework through automatic registration:

```python
gym.envs.registration.register(
    id='BairdsCounterexample-v0',
    entry_point=lambda: BairdsCounterexample(),
    nondeterministic=True,
)
```

*Sources: chapter11/baird.py:38-42*

## Technical Implementation Architecture

The function approximation methods leverage several key technical components:

### Dependencies and Framework Integration

```mermaid
graph TB
    subgraph "Core Libraries"
        TORCH["PyTorch<br/>Neural Network Support"]
        GYM["OpenAI Gym<br/>Environment Framework"] 
        NUMPY["NumPy<br/>Numerical Computing"]
        MATPLOTLIB["Matplotlib<br/>Visualization"]
    end
    
    subgraph "Custom Components"
        BAIRD["baird.py<br/>Custom Environment"]
        NOTEBOOK["exercise11-03.ipynb<br/>Experiment Implementation"]
    end
    
    TORCH --> NOTEBOOK
    GYM --> BAIRD
    NUMPY --> NOTEBOOK
    MATPLOTLIB --> NOTEBOOK
    BAIRD --> NOTEBOOK
```

*Sources: chapter11/exercise11-03.ipynb:20, chapter11/exercise11-03.ipynb:47-54*

### State Transition Mechanics

The Baird environment implements specific transition dynamics that create the conditions necessary for demonstrating divergence:

- **Dashed Action (0)**: Transitions to any upper state (0-5) with equal probability
- **Solid Action (1)**: Deterministically transitions to lower state (6)
- **Reset**: Randomly initializes to any of the 7 states
- **Rewards**: All transitions yield zero reward

*Sources: chapter11/baird.py:18-31*

### Experimental Framework

The implementation provides a complete experimental framework for studying function approximation divergence, including:

- Environment instantiation and seeding
- Algorithm implementation with PyTorch
- Weight tracking and visualization
- Empirical validation of theoretical predictions

*Sources: chapter11/exercise11-03.ipynb*

This architecture enables researchers and students to observe firsthand the divergence phenomena that can occur in off-policy learning with function approximation, providing crucial insights into the stability challenges of advanced reinforcement learning methods.

---


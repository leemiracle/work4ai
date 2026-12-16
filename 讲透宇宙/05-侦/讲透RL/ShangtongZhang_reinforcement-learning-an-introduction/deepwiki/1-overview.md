<!-- source: DeepWiki mcp.deepwiki.com · repo ShangtongZhang/reinforcement-learning-an-introduction · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides an introduction to the "Reinforcement Learning: An Introduction" GitHub repository, which contains Python implementations of algorithms and examples from the 2nd edition of Richard Sutton and Andrew Barto's textbook. This repository serves as a practical companion to the theoretical concepts presented in the book, allowing users to experiment with and visualize reinforcement learning algorithms in action.

For detailed information about setting up and running the implementations, see [Setup and Execution](#1.2).

## Purpose and Scope

The repository implements a comprehensive range of reinforcement learning algorithms that parallel the chapters in Sutton & Barto's book, from fundamental concepts like multi-armed bandits to advanced techniques such as policy gradient methods. Each implementation:

- Reproduces figures and examples from the textbook
- Demonstrates key algorithms with working code
- Provides visualization of algorithm performance
- Runs as a standalone Python script

The code follows the progression of the textbook, with implementations becoming more sophisticated as concepts build upon one another.

Sources: [README.md:1-5](), [README.md:9-86]()

## Repository Structure

The repository is organized by chapters, mirroring the structure of the textbook. Each chapter folder contains implementations of the algorithms and examples described in that specific chapter.

```mermaid
graph TD
    subgraph "Repository Organization"
        Root["Repository Root"]
        Root --> README["README.md"]
        Root --> Env["Environment Files"]
        Root --> Ch1["chapter01/"]
        Root --> Ch2["chapter02/"]
        Root --> Ch3["chapter03/"]
        Root --> Ch4["chapter04/"]
        Root --> Ch5["chapter05/"]
        Root --> Ch6["chapter06/"]
        Root --> Ch7["chapter07/"]
        Root --> Ch8["chapter08/"]
        Root --> Ch9["chapter09/"]
        Root --> Ch10["chapter10/"]
        Root --> Ch11["chapter11/"]
        Root --> Ch12["chapter12/"]
        Root --> Ch13["chapter13/"]
        
        Ch1 --> TicTacToe["TicTacToe Implementation"]
        Ch2 --> Bandits["Multi-armed Bandit Algorithms"]
        Ch3 --> TabularMethods["Dynamic Programming & GridWorld"]
        Ch4 --> PolicyIteration["Policy Iteration & Value Iteration"]
        Ch5 --> MonteCarlo["Monte Carlo Methods"]
        Ch6 --> TD["Temporal Difference Learning"]
        Ch7 --> NStep["n-step Methods"]
        Ch8 --> Planning["Dyna-Q & Planning Methods"]
        Ch9 --> FunctionApprox["Function Approximation"]
        Ch10 --> Control["Semi-gradient Control"]
        Ch11 --> OffPolicy["Off-policy Methods"]
        Ch12 --> EligibilityTraces["Eligibility Traces"]
        Ch13 --> PolicyGradient["Policy Gradient Methods"]
    end
```

Sources: [README.md:9-86]()

## Algorithm Coverage

The repository implements a wide spectrum of reinforcement learning algorithms across multiple categories, from basic tabular methods to sophisticated function approximation techniques.

```mermaid
graph LR
    subgraph "Reinforcement Learning Categories"
        RL["Reinforcement Learning Algorithms"]
        
        RL --> Bandit["Multi-armed Bandits"]
        RL --> DP["Dynamic Programming"]
        RL --> MC["Monte Carlo Methods"]
        RL --> TD["Temporal Difference Learning"]
        RL --> Plan["Planning Methods"]
        RL --> FA["Function Approximation"]
        RL --> PG["Policy Gradient Methods"]
        
        Bandit --> EpsGreedy["ε-Greedy"]
        Bandit --> UCB["Upper Confidence Bound"]
        Bandit --> GradBandit["Gradient Bandit"]
        
        DP --> PolicyEval["Policy Evaluation"]
        DP --> PolicyIter["Policy Iteration"]
        DP --> ValueIter["Value Iteration"]
        
        MC --> MCPrediction["MC Prediction"]
        MC --> MCES["MC Exploring Starts"]
        MC --> MCOffPolicy["Off-policy MC"]
        
        TD --> TDPrediction["TD(0) Prediction"]
        TD --> Sarsa["Sarsa"]
        TD --> QLearning["Q-Learning"]
        TD --> DoubleQ["Double Q-Learning"]
        
        Plan --> DynaQ["Dyna-Q"]
        Plan --> DynaQPlus["Dyna-Q+"]
        Plan --> PriorSweep["Prioritized Sweeping"]
        
        FA --> LinearFA["Linear Approximation"]
        FA --> TileCoding["Tile Coding"]
        FA --> FourierBasis["Fourier Basis"]
        
        PG --> REINFORCE["REINFORCE"]
        PG --> REINFORCEBaseline["REINFORCE with Baseline"]
    end
```

Sources: [README.md:11-86]()

## Environment Implementations

The repository includes multiple reinforcement learning environments that are used to demonstrate the algorithms. Each environment is designed to highlight specific aspects of reinforcement learning problems.

| Environment | Description | Used in Algorithms | Chapter |
|-------------|-------------|-------------------|---------|
| Multi-armed Bandit | Stateless environment with multiple actions | ε-greedy, UCB, Gradient Bandit | 2 |
| GridWorld | Simple grid-based state space | Dynamic Programming, Policy Iteration | 3, 4 |
| Blackjack | Card game environment | Monte Carlo methods | 5 |
| Random Walk | Linear chain of states | TD Learning, n-step TD | 6, 7 |
| Windy GridWorld | Grid with wind effect | Sarsa | 6 |
| Cliff Walking | Grid with terminal cliff states | Sarsa, Q-Learning | 6 |
| Maze | Dynamic obstacles | Dyna-Q, Prioritized Sweeping | 8 |
| 1000-state Random Walk | Large state space | Function Approximation | 9 |
| Mountain Car | Continuous state space | Semi-gradient Sarsa, Tile Coding | 10 |
| Short Corridor | Simple environment with misleading rewards | REINFORCE | 13 |

Sources: [README.md:11-86]()

## Implementation Patterns

Despite the diversity of algorithms, the implementations follow consistent patterns that make the codebase approachable.

```mermaid
graph TD
    subgraph "Common Implementation Pattern"
        Main["Main Function/Script"]
        Env["Environment Class/Functions"]
        Agent["Agent/Algorithm Implementation"]
        VF["Value Function Representation"]
        Policy["Policy Implementation"]
        Viz["Visualization Functions"]
        
        Main --> Env
        Main --> Agent
        Main --> VF
        Main --> Policy
        Main --> Viz
        
        Agent --> Env
        Agent --> VF
        Agent --> Policy
        Env --> Agent
        VF --> Agent
        Policy --> Agent
        Agent --> Viz
    end
```

Each implementation typically follows this structure:
1. Environment setup and configuration
2. Algorithm/agent implementation
3. Value function representation (tabular or approximation)
4. Policy implementation
5. Training loop
6. Visualization of results

Sources: [README.md:96-99]()

## Execution Flow

The following diagram shows the typical execution flow of an algorithm implementation in this repository:

```mermaid
sequenceDiagram
    participant Main as Main Script
    participant Env as Environment
    participant Agent as RL Algorithm
    participant VF as Value Function
    participant Policy as Policy
    participant Viz as Visualization
    
    Main->>Agent: Initialize parameters
    Main->>Env: Initialize environment
    Main->>VF: Initialize value function
    
    loop For each episode
        Env->>Agent: Initial state
        
        loop Until terminal state
            Agent->>Policy: Get action for current state
            Agent->>Env: Take action
            Env->>Agent: Return next state, reward
            Agent->>VF: Update value function
        end
        
        Main->>Viz: Collect performance metrics
    end
    
    Main->>Viz: Generate figures
```

This pattern is consistent across most implementations, with variations based on the specific algorithm requirements.

Sources: [README.md:96-99]()

## Technical Requirements

The repository has relatively minimal dependencies, making it easy to set up and run:

- Python 3.6 or later
- NumPy for numerical operations
- Matplotlib for basic plotting
- Seaborn for enhanced visualizations
- tqdm for progress bars

All files are designed to be self-contained, allowing for simple execution with:
```
python any_file_you_want.py
```

Sources: [README.md:88-99]()

## Relationship to the Textbook

Each implementation directly corresponds to concepts, figures, and algorithms from specific chapters in Sutton & Barto's textbook. The README lists the figures that are reproduced by the implementations, organized by chapter.

For a breakdown of specific algorithms by chapter, see [Repository Organization](#1.1).

Sources: [README.md:5](), [README.md:9-86]()

---


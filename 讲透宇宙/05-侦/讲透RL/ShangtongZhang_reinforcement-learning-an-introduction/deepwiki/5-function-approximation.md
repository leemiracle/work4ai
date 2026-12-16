<!-- source: DeepWiki mcp.deepwiki.com · repo ShangtongZhang/reinforcement-learning-an-introduction · page 5 Function Approximation · fetched 2026-11-13 -->

# Function Approximation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter09/random_walk.py](chapter09/random_walk.py)
- [chapter10/access_control.py](chapter10/access_control.py)
- [images/figure_10_4.png](images/figure_10_4.png)
- [images/figure_10_5.png](images/figure_10_5.png)
- [images/figure_9_1.png](images/figure_9_1.png)
- [images/figure_9_10.png](images/figure_9_10.png)
- [images/figure_9_2.png](images/figure_9_2.png)

</details>



This document provides an overview of function approximation methods implemented in the codebase for solving reinforcement learning problems. Function approximation is a critical technique that addresses the challenge of large state spaces by generalizing value functions across similar states, enabling reinforcement learning to scale to realistic problems.

For information about planning and learning techniques, see page on Planning and Learning. For policy gradient methods, which are another approach to handling large state spaces, see the Policy Gradient Methods section.

## Introduction to Function Approximation

Function approximation replaces the tabular representation of value functions with parameterized functional forms. Instead of maintaining a separate value for each state or state-action pair, function approximation represents the value function as a parameterized function, significantly reducing memory requirements and enabling generalization.

The codebase implements several function approximation methods, demonstrating their application to reinforcement learning problems through examples from Sutton and Barto's "Reinforcement Learning: An Introduction" textbook.

```mermaid
flowchart TD
    subgraph "Function Approximation Methods"
        direction TB
        FA["Function Approximation"]
        FA --> Aggregation["State Aggregation"]
        FA --> Linear["Linear Methods"]
        FA --> TileCoding["Tile Coding"]
        
        Linear --> PolyBasis["Polynomial Basis"]
        Linear --> FourierBasis["Fourier Basis"]
    end
```

Sources: [chapter09/random_walk.py:81-183]()

## State Aggregation

State aggregation is the simplest form of function approximation implemented in the codebase. It groups states together and assigns them the same value, effectively reducing the state space size.

### Implementation Details

The `ValueFunction` class implements state aggregation by grouping adjacent states:

```mermaid
classDiagram
    class ValueFunction {
        +int num_of_groups
        +int group_size
        +float[] params
        +value(state)
        +update(delta, state)
    }
    note for ValueFunction "State aggregation\ngroups states and assigns\nsame value to each group"
```

State aggregation maps each state to a group index and maintains a parameter vector with one value per group. When queried for a state's value, it returns the parameter value for the corresponding group.

Sources: [chapter09/random_walk.py:81-103]()

## Linear Function Approximation

Linear function approximation represents the value function as a linear combination of features. The codebase implements two types of basis functions for linear approximation:

1. **Polynomial Basis**: Represents states using powers of the state value
2. **Fourier Basis**: Represents states using cosine functions of different frequencies

### Implementation

The `BasesValueFunction` class implements both polynomial and Fourier basis functions:

```mermaid
classDiagram
    class BasesValueFunction {
        +int order
        +float[] weights
        +function[] bases
        +value(state)
        +update(delta, state)
    }
    note for BasesValueFunction "Linear value function\nwith polynomial or\nFourier basis functions"
```

The class initializes a set of basis functions depending on the specified type (polynomial or Fourier), then computes the value as a weighted sum of these basis functions.

Sources: [chapter09/random_walk.py:151-183]()

## Tile Coding

Tile coding is a sophisticated function approximation method that divides the state space into overlapping tilings. Each tiling partitions the state space into tiles, and the representation of a state is the collection of tiles that contain it.

### Implementation Architecture

```mermaid
flowchart TD
    subgraph "Tile Coding Architecture"
        direction TB
        TC["Tile Coding"]
        IHT["IHT\n(Index Hash Table)"]
        HashFunction["hash_coords()"]
        TileFunction["tiles()"]
        
        TC --> IHT
        TC --> HashFunction
        TC --> TileFunction
        
        IHT --> |"manages\ncollisions"| HashIndices["Hash Indices"]
        HashFunction --> |"generates\nhash value"| HashIndices
        TileFunction --> |"creates\nactive tiles"| ActiveTiles["Active Tiles"]
    end
```

The tile coding implementation consists of:

1. **IHT (Index Hash Table)**: Manages collisions in the hash function
2. **hash_coords()**: Generates hash values for tile coordinates
3. **tiles()**: Creates active tiles for a given input

In the codebase, there are two implementations of tile coding:

1. `TilingsValueFunction` in the random walk example
2. `ValueFunction` in the access control example

Sources: [chapter09/random_walk.py:105-149](), [chapter10/access_control.py:25-76](), [chapter10/access_control.py:104-149]()

## Learning Algorithms with Function Approximation

The codebase implements several learning algorithms that work with function approximation:

```mermaid
flowchart LR
    subgraph "Learning Algorithms"
        direction TB
        FuncApprox["Function Approximation"]
        GradMC["Gradient Monte Carlo"]
        SemiTD["Semi-gradient TD"]
        SemiSarsa["Semi-gradient Sarsa"]
        
        FuncApprox --> GradMC
        FuncApprox --> SemiTD
        FuncApprox --> SemiSarsa
    end
    
    subgraph "Applications"
        RandomWalk["Random Walk"]
        AccessControl["Access Control"]
    end
    
    GradMC --> RandomWalk
    SemiTD --> RandomWalk
    SemiSarsa --> AccessControl
```

### Gradient Monte Carlo

The gradient Monte Carlo algorithm updates the value function parameters in the direction that reduces the squared error between the predicted value and the actual return. It is an on-policy learning algorithm.

Implementation in the codebase:

```python
def gradient_monte_carlo(value_function, alpha, distribution=None):
    # Generate trajectory
    # Update value function parameters for each state in trajectory
```

Sources: [chapter09/random_walk.py:185-207]()

### Semi-gradient Temporal Difference

The semi-gradient TD algorithm updates the value function parameters based on the TD error. It doesn't follow the true gradient of the error function (hence "semi-gradient") but still performs well in practice.

Implementation in the codebase:

```python
def semi_gradient_temporal_difference(value_function, n, alpha):
    # Initialize state
    # For each time step
    #   Take action, observe reward and next state
    #   Update value function parameters
```

Sources: [chapter09/random_walk.py:208-259]()

## Example: Random Walk

The random walk example demonstrates different function approximation methods on a 1000-state random walk problem.

```mermaid
flowchart LR
    subgraph "Random Walk Experiment"
        RandomWalk["1000-state\nRandom Walk"]
        ValueFunction["Value Function\nRepresentations"]
        LearningAlgorithms["Learning\nAlgorithms"]
        Results["Experimental\nResults"]
        
        RandomWalk --> ValueFunction
        ValueFunction --> LearningAlgorithms
        LearningAlgorithms --> Results
        
        subgraph "Value Functions"
            Aggregation["State Aggregation"]
            TileCoding["Tile Coding"]
            PolyBasis["Polynomial Basis"]
            FourierBasis["Fourier Basis"]
        end
        
        subgraph "Algorithms"
            GradMC["Gradient Monte Carlo"]
            SemiTD["Semi-gradient TD"]
        end
        
        ValueFunction --- Aggregation
        ValueFunction --- TileCoding
        ValueFunction --- PolyBasis
        ValueFunction --- FourierBasis
        
        LearningAlgorithms --- GradMC
        LearningAlgorithms --- SemiTD
    end
```

The code reproduces several figures from the textbook:
- Figure 9.1: Gradient Monte Carlo with state aggregation
- Figure 9.2: Semi-gradient TD on random walk
- Figure 9.5: Comparing Fourier and polynomial bases
- Figure 9.10: Comparing tile coding and state aggregation

Sources: [chapter09/random_walk.py:260-451]()

## Example: Access Control

The access control example demonstrates tile coding with semi-gradient Sarsa for a resource allocation problem. This example is more complex and demonstrates function approximation in a control setting.

```mermaid
flowchart TD
    subgraph "Access Control Example"
        Problem["Access Control\nProblem"]
        TileCoding["Tile Coding\nValue Function"]
        SarsaLearning["Differential\nSemi-gradient Sarsa"]
        Policy["ε-greedy Policy"]
        
        Problem --> TileCoding
        TileCoding --> SarsaLearning
        SarsaLearning --> Policy
        Policy --> |"selects\nactions"| Problem
    end
```

The access control problem involves managing servers with different priorities of customer requests. The implementation uses:

- Tile coding for state-action value function approximation
- Differential semi-gradient Sarsa algorithm for learning
- ε-greedy policy for action selection

Sources: [chapter10/access_control.py:78-149]()

## Performance Comparison

The codebase includes experiments that compare different function approximation methods. Here are some key findings:

| Method | Advantages | Disadvantages | Best Use Cases |
|--------|------------|---------------|---------------|
| State Aggregation | Simple, easy to implement | Limited generalization capability | Small, structured state spaces |
| Polynomial Basis | Simple, interpretable | Can be unstable with high orders | Low-dimensional continuous spaces |
| Fourier Basis | Better generalization | More complex implementation | Periodic or cyclic state variables |
| Tile Coding | Excellent generalization, scales well | Higher memory requirements | High-dimensional continuous spaces |

The `random_walk.py` file contains experiments that demonstrate these performance characteristics, showing how different methods converge to the true value function at different rates.

Sources: [chapter09/random_walk.py:354-451]()

## Function Approximation Integration

Function approximation methods are integrated with the broader reinforcement learning architecture in the codebase:

```mermaid
flowchart TB
    subgraph "System Integration"
        Environment["Environment"]
        StateRepresentation["State Representation"]
        FunctionApproximation["Function Approximation"]
        LearningAlgorithm["Learning Algorithm"]
        Policy["Policy"]
        
        Environment --> |"state, reward"| StateRepresentation
        StateRepresentation --> |"features"| FunctionApproximation
        FunctionApproximation --> |"value estimates"| LearningAlgorithm
        LearningAlgorithm --> |"parameter updates"| FunctionApproximation
        FunctionApproximation --> |"action values"| Policy
        Policy --> |"actions"| Environment
    end
```

This integration follows a common pattern across the codebase:

1. Environment provides states and rewards
2. States are converted to features through function approximation
3. Learning algorithms update function parameters
4. Policies use approximated values to select actions

Sources: [chapter09/random_walk.py:185-259](), [chapter10/access_control.py:104-149]()

## Summary

Function approximation is a fundamental technique in reinforcement learning that enables scaling to large state spaces. The codebase implements several function approximation methods, including state aggregation, linear methods with different basis functions, and tile coding.

These methods are demonstrated in various examples that showcase their application to different problems, from simple random walks to more complex resource allocation problems. Each method has its strengths and weaknesses, and the choice of method depends on the specific problem characteristics.

---


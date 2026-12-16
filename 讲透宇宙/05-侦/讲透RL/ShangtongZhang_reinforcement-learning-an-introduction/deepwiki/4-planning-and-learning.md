<!-- source: DeepWiki mcp.deepwiki.com · repo ShangtongZhang/reinforcement-learning-an-introduction · page 4 Planning and Learning · fetched 2026-11-13 -->

# Planning and Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter07/random_walk.py](chapter07/random_walk.py)
- [chapter08/maze.py](chapter08/maze.py)
- [images/example_8_4.png](images/example_8_4.png)
- [images/figure_7_2.png](images/figure_7_2.png)
- [images/figure_8_2.png](images/figure_8_2.png)
- [images/figure_8_4.png](images/figure_8_4.png)
- [images/figure_8_5.png](images/figure_8_5.png)

</details>



This document covers the implementation of reinforcement learning algorithms that combine planning and learning approaches, as implemented in Chapter 8 of the codebase. These algorithms use models of the environment to simulate experience, which is then used alongside real experience to improve learning efficiency.

For information on purely model-free learning approaches like Temporal Difference Learning, see [Temporal Difference Learning](#3.3).

## Overview of Planning and Learning

Planning and learning are two fundamental approaches to solving reinforcement learning problems. In this implementation, we focus on methods that integrate both approaches:

- **Planning**: Using a model of the environment to simulate experience and improve value functions or policies without actual environment interaction.
- **Learning**: Updating value functions or policies based on real experience from environment interaction.
- **Integrated Approach**: Combining both to speed up learning by leveraging a model learned from real experience.

The implementation includes three key algorithms:
1. **Dyna-Q**: Basic integration of planning and learning
2. **Dyna-Q+**: An extension that accounts for changing environments
3. **Prioritized Sweeping**: A more efficient planning approach that prioritizes state-action pairs

Sources: [chapter08/maze.py:1-658]()

## Core Components and Architecture

The implementation follows a modular architecture that separates the environment, models, and algorithms.

```mermaid
flowchart TD
    subgraph "Planning and Learning Architecture"
        Env["Maze Environment"]
        Params["DynaParams"]
        
        subgraph "Models"
            TModel["TrivialModel"]
            TModel_plus["TimeModel (Dyna-Q+)"]
            PModel["PriorityModel (PS)"]
        end
        
        subgraph "Algorithms"
            DynaQ["dyna_q()"]
            PS["prioritized_sweeping()"]
        end
        
        subgraph "Experiments"
            Fig82["figure_8_2()"]
            Fig84["figure_8_4()"]
            Fig85["figure_8_5()"]
            Ex84["example_8_4()"]
        end
        
        Env --> DynaQ
        Env --> PS
        Params --> DynaQ
        Params --> PS
        TModel --> DynaQ
        TModel_plus --> DynaQ
        PModel --> PS
        
        DynaQ --> Fig82
        DynaQ --> Fig84
        DynaQ --> Fig85
        DynaQ --> Ex84
        PS --> Ex84
    end
```

Sources: [chapter08/maze.py:47-162](), [chapter08/maze.py:174-290]()

### Maze Environment

The `Maze` class provides the environment for testing planning and learning algorithms. It represents a grid world where the agent must navigate from a start state to a goal state while avoiding obstacles.

Key features:
- Configurable grid dimensions (default: 9×6)
- Four actions (up, down, left, right)
- Obstacles that can be modified during execution (for testing changing environments)
- Capability to extend to higher resolution mazes

```mermaid
classDiagram
    class Maze {
        +WORLD_WIDTH: int
        +WORLD_HEIGHT: int
        +ACTION_UP: int
        +ACTION_DOWN: int
        +ACTION_LEFT: int
        +ACTION_RIGHT: int
        +START_STATE: list
        +GOAL_STATES: list
        +obstacles: list
        +old_obstacles: list
        +new_obstacles: list
        +obstacle_switch_time: int
        +q_size: tuple
        +max_steps: int
        +resolution: int
        +extend_state(state, factor)
        +extend_maze(factor)
        +step(state, action)
    }
```

The maze models navigation problems where state is represented by a 2D position, and actions move the agent in four directions. Obstacles block movement, and the goal is to reach specific target states.

Sources: [chapter08/maze.py:47-136]()

### Parameters

The `DynaParams` class encapsulates the parameters for the planning and learning algorithms:

```mermaid
classDiagram
    class DynaParams {
        +gamma: float
        +epsilon: float
        +alpha: float
        +time_weight: float
        +planning_steps: int
        +runs: int
        +methods: list
        +theta: float
    }
```

Key parameters:
- `gamma`: Discount factor (default: 0.95)
- `epsilon`: Exploration probability (default: 0.1)
- `alpha`: Step size/learning rate (default: 0.1)
- `time_weight`: Weight for elapsed time in Dyna-Q+ (default: 0)
- `planning_steps`: Number of planning steps per real step (default: 5)
- `theta`: Threshold for priority queue in Prioritized Sweeping (default: 0)

Sources: [chapter08/maze.py:138-163]()

## Models for Planning

Three model implementations are provided for different planning approaches:

### Trivial Model (Dyna-Q)

The `TrivialModel` stores and samples from previous experience:

```mermaid
classDiagram
    class TrivialModel {
        +model: dict
        +rand: RandomState
        +feed(state, action, next_state, reward)
        +sample()
    }
```

- Implements a simple tabular model storing state transitions and rewards
- Used by the Dyna-Q algorithm for basic planning
- Samples random previous experiences for planning updates

Sources: [chapter08/maze.py:174-198]()

### Time Model (Dyna-Q+)

The `TimeModel` extends the trivial model by accounting for elapsed time since last visiting a state-action pair:

```mermaid
classDiagram
    class TimeModel {
        +model: dict
        +time: int
        +time_weight: float
        +maze: Maze
        +feed(state, action, next_state, reward)
        +sample()
    }
```

- Tracks the "age" of each state-action experience
- Adjusts rewards based on time since last visit (exploration bonus)
- Critical for handling changing environments (like BlockingMaze and ShortcutMaze)

Sources: [chapter08/maze.py:200-246]()

### Priority Model (Prioritized Sweeping)

The `PriorityModel` extends the trivial model with a priority queue for efficient planning:

```mermaid
classDiagram
    class PriorityModel {
        +model: dict
        +priority_queue: PriorityQueue
        +predecessors: dict
        +insert(priority, state, action)
        +empty()
        +sample()
        +feed(state, action, next_state, reward)
        +predecessor(state)
    }
```

- Maintains a priority queue of state-action pairs based on their expected value change
- Tracks predecessors of states for backward planning updates
- Enables efficient planning by focusing on high-impact state-action pairs

Sources: [chapter08/maze.py:248-290]()

## Algorithm Implementations

The repository implements two key planning algorithms:

### Dyna-Q Algorithm

The `dyna_q` function implements the Dyna-Q algorithm, which integrates direct RL and planning:

```mermaid
flowchart TD
    Start["Start Episode"] --> InitState["Initialize state = START_STATE"]
    InitState --> Loop["While not in GOAL_STATE"]
    Loop --> ChooseAction["Choose action (ε-greedy)"]
    ChooseAction --> TakeAction["Take action, observe next_state, reward"]
    TakeAction --> QUpdate["Update Q-value from real experience"]
    QUpdate --> ModelFeed["Feed experience to model"]
    ModelFeed --> Planning["For n planning steps:"]
    Planning --> SampleModel["Sample from model (state, action, next_state, reward)"]
    SampleModel --> PlanningUpdate["Update Q-value from simulated experience"]
    PlanningUpdate --> CheckLoop["Continue planning or exit?"]
    CheckLoop --> |"Continue planning"| SampleModel
    CheckLoop --> |"Exit planning"| UpdateState["Update state = next_state"]
    UpdateState --> CheckGoal["Check if goal reached"]
    CheckGoal --> |"Goal not reached"| Loop
    CheckGoal --> |"Goal reached"| EndEpisode["End Episode"]
```

Key aspects:
- Takes one step of real experience, then performs n planning steps
- Uses the same Q-learning update for both real and simulated experience
- Simple but effective integration of learning and planning

Sources: [chapter08/maze.py:292-332]()

### Prioritized Sweeping Algorithm

The `prioritized_sweeping` function implements a more efficient planning approach:

```mermaid
flowchart TD
    Start["Start Episode"] --> InitState["Initialize state = START_STATE"]
    InitState --> Loop["While not in GOAL_STATE"]
    Loop --> ChooseAction["Choose action (ε-greedy)"]
    ChooseAction --> TakeAction["Take action, observe next_state, reward"]
    TakeAction --> ModelFeed["Feed experience to model"]
    ModelFeed --> ComputePriority["Compute priority for state-action pair"]
    ComputePriority --> CheckPriority["priority > theta?"]
    CheckPriority --> |"Yes"| AddToPQ["Add to priority queue"]
    CheckPriority --> |"No"| Planning["Start planning phase"]
    AddToPQ --> Planning
    Planning --> CheckPQ["Is priority queue empty?"]
    CheckPQ --> |"No"| PopPQ["Pop highest priority state-action pair"]
    CheckPQ --> |"Yes"| UpdateState["Update state = next_state"]
    PopPQ --> UpdateValue["Update value of popped state-action"]
    UpdateValue --> ProcessPred["Process predecessors"]
    ProcessPred --> ComputePredPriority["Compute priority for predecessor"]
    ComputePredPriority --> CheckPredPriority["priority > theta?"]
    CheckPredPriority --> |"Yes"| AddPredToPQ["Add predecessor to priority queue"]
    CheckPredPriority --> |"No"| CheckPlanSteps["Check planning steps"]
    AddPredToPQ --> CheckPlanSteps
    CheckPlanSteps --> |"More steps"| CheckPQ
    CheckPlanSteps --> |"Steps done"| UpdateState
    UpdateState --> CheckGoal["Check if goal reached"]
    CheckGoal --> |"Goal not reached"| Loop
    CheckGoal --> |"Goal reached"| EndEpisode["End Episode"]
```

Key aspects:
- Prioritizes state-action pairs with large expected value changes
- Processes predecessors through backward planning
- More computationally efficient by focusing planning efforts where most useful

Sources: [chapter08/maze.py:334-395]()

## Experiments and Results

The implementation includes four experiments to evaluate the planning algorithms:

### DynaMaze Experiment (Figure 8.2)

Compares Dyna-Q with different numbers of planning steps (0, 5, 50) in a standard maze.

```mermaid
flowchart TD
    subgraph "DynaMaze Experiment"
        Init["Initialize: runs=10, episodes=50"]
        Init --> ForRuns["For each run (10 runs)"]
        ForRuns --> ForPlanSteps["For each planning_steps (0, 5, 50)"]
        ForPlanSteps --> ForEpisodes["For each episode (50 episodes)"]
        ForEpisodes --> RunDynaQ["Run Dyna-Q, count steps"]
        RunDynaQ --> Track["Track steps per episode"]
        Track --> NextEpisode["Next episode?"]
        NextEpisode --> |"Yes"| ForEpisodes
        NextEpisode --> |"No"| NextPlanStep["Next planning_steps?"]
        NextPlanStep --> |"Yes"| ForPlanSteps
        NextPlanStep --> |"No"| NextRun["Next run?"]
        NextRun --> |"Yes"| ForRuns
        NextRun --> |"No"| Average["Average results across runs"]
        Average --> Plot["Plot results"]
    end
```

Results show that increasing planning steps significantly reduces the number of steps per episode, demonstrating the value of planning.

Sources: [chapter08/maze.py:397-429]()

### Changing Maze Experiments (Figure 8.4 and 8.5)

Two experiments evaluate how Dyna-Q and Dyna-Q+ handle changing environments:

1. **BlockingMaze (Figure 8.4)**: Obstacles are added to block the original optimal path
2. **ShortcutMaze (Figure 8.5)**: Obstacles are removed to create a new, shorter path

```mermaid
flowchart TD
    subgraph "Changing Maze Experiment"
        Init["Initialize maze with old_obstacles"]
        Init --> ForRuns["For each run"]
        ForRuns --> SetupModels["Setup models (TrivialModel and TimeModel)"]
        SetupModels --> ForMethods["For each method (Dyna-Q, Dyna-Q+)"]
        ForMethods --> WhileSteps["While steps < max_steps"]
        WhileSteps --> RunDynaQ["Run Dyna-Q episode"]
        RunDynaQ --> UpdateRewards["Update cumulative rewards"]
        UpdateRewards --> CheckChange["steps > obstacle_switch_time?"]
        CheckChange --> |"Yes"| ChangeObstacles["Change obstacles to new_obstacles"]
        CheckChange --> |"No"| Continue["Continue"]
        ChangeObstacles --> Continue
        Continue --> CheckSteps["Check steps < max_steps"]
        CheckSteps --> |"Yes"| WhileSteps
        CheckSteps --> |"No"| NextMethod["Next method?"]
        NextMethod --> |"Yes"| ForMethods
        NextMethod --> |"No"| NextRun["Next run?"]
        NextRun --> |"Yes"| ForRuns
        NextRun --> |"No"| Average["Average results across runs"]
        Average --> Plot["Plot results"]
    end
```

Results show that Dyna-Q+ adapts faster to environment changes due to its exploration bonus for states not visited recently.

Sources: [chapter08/maze.py:431-473](), [chapter08/maze.py:475-514](), [chapter08/maze.py:516-555]()

### Mazes with Different Resolutions (Example 8.4)

Compares Dyna-Q and Prioritized Sweeping in mazes with increasing resolution:

```mermaid
flowchart TD
    subgraph "Resolution Scaling Experiment"
        InitMazes["Initialize mazes with different resolutions"]
        InitMazes --> ForRuns["For each run"]
        ForRuns --> ForMethods["For each method (PS, Dyna-Q)"]
        ForMethods --> ForMazes["For each maze resolution"]
        ForMazes --> InitQ["Initialize Q-values"]
        InitQ --> WhileNotOpt["While optimal path not found"]
        WhileNotOpt --> RunMethod["Run method (PS or Dyna-Q)"]
        RunMethod --> TrackBackups["Track backups/steps"]
        TrackBackups --> CheckPath["Check if optimal path found"]
        CheckPath --> |"Yes"| NextMaze["Next maze?"]
        CheckPath --> |"No"| WhileNotOpt
        NextMaze --> |"Yes"| ForMazes
        NextMaze --> |"No"| NextMethod["Next method?"]
        NextMethod --> |"Yes"| ForMethods
        NextMethod --> |"No"| NextRun["Next run?"]
        NextRun --> |"Yes"| ForRuns
        NextRun --> |"No"| Average["Average results across runs"]
        Average --> AdjustDynaQ["Adjust Dyna-Q backups × (planning_steps + 1)"]
        AdjustDynaQ --> Plot["Plot results"]
    end
```

Results show that Prioritized Sweeping scales better with maze resolution, requiring fewer backups to find the optimal solution.

Sources: [chapter08/maze.py:557-651]()

## Integration with the Rest of the System

The planning and learning methods build upon the fundamental reinforcement learning concepts and integrate with other components in the codebase:

```mermaid
flowchart TD
    subgraph "System Integration"
        MAB["Multi-armed Bandits (Ch.2)"]
        DP["Dynamic Programming (Ch.3)"]
        MC["Monte Carlo Methods (Ch.3)"]
        TD["Temporal Difference (Ch.4)"]
        Planning["Planning and Learning (Ch.8)"]
        FA["Function Approximation (Ch.9)"]
        PG["Policy Gradient (Ch.13)"]
        
        MAB --> TD
        DP --> TD
        MC --> TD
        TD --> Planning
        Planning --> FA
        FA --> PG
        
        Planning --> |"Uses"| DynaQ["Dyna-Q"]
        Planning --> |"Uses"| DynaQPlus["Dyna-Q+"]
        Planning --> |"Uses"| PS["Prioritized Sweeping"]
        
        DynaQ --> |"Requires"| Model["Environment Model"]
        DynaQPlus --> |"Requires"| Model
        PS --> |"Requires"| Model
        TD --> |"Provides base for"| DynaQ
    end
```

Sources: [chapter08/maze.py:1-658](), [chapter07/random_walk.py:1-139]()

## Performance Considerations

When implementing planning and learning algorithms, several performance considerations are important:

1. **Model Size**: The model can grow large for complex environments, requiring efficient storage
2. **Planning Efficiency**: 
   - Dyna-Q's random sampling is simple but potentially inefficient
   - Prioritized Sweeping focuses computation where it's most useful
3. **Exploration-Exploitation Balance**: 
   - Dyna-Q+ adds exploration bonuses for states not visited recently
   - This is crucial for adapting to changing environments

### Computational Complexity Comparison

| Algorithm | Time per Step | Memory Requirement | Adaptability to Changes |
|-----------|---------------|--------------------|-----------------------|
| Dyna-Q | O(k) where k is planning steps | O(|S|×|A|) | Moderate |
| Dyna-Q+ | O(k) with slight overhead for time tracking | O(|S|×|A|) | Good |
| Prioritized Sweeping | O(k log(n)) where n is queue size | O(|S|×|A|) | Good |

Sources: [chapter08/maze.py:292-395]()

## Dyna-Q vs. Prioritized Sweeping

The implementation provides a direct comparison between these two planning approaches:

### Key Differences

1. **Selection of Experience**:
   - Dyna-Q: Random sampling from the model
   - Prioritized Sweeping: Prioritized by expected value changes

2. **Computational Focus**:
   - Dyna-Q: Uniform distribution of planning effort
   - Prioritized Sweeping: Focus on high-impact state-action pairs

3. **Backward Updates**:
   - Dyna-Q: Only updates the sampled state-action pair
   - Prioritized Sweeping: Updates predecessor state-action pairs as well

The example_8_4 experiment demonstrates that Prioritized Sweeping scales significantly better with increased environment complexity, requiring fewer computational steps to find optimal solutions.

Sources: [chapter08/maze.py:292-395](), [chapter08/maze.py:557-651]()

## Conclusion

The planning and learning implementations provide efficient ways to combine model-based planning with direct reinforcement learning:

1. **Dyna-Q** offers a simple and effective integration of planning and learning
2. **Dyna-Q+** extends this approach to handle changing environments 
3. **Prioritized Sweeping** provides a more computationally efficient planning mechanism

These implementations demonstrate the advantages of integrating planning with learning, particularly in terms of learning speed and adaptability to environment changes. The experiments show that planning can significantly reduce the number of real environment interactions needed to learn optimal policies.

---


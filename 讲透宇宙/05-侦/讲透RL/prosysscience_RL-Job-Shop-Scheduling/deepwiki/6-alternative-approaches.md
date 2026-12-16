<!-- source: DeepWiki mcp.deepwiki.com · repo prosysscience/RL-Job-Shop-Scheduling · page 6 Alternative Approaches · fetched 2026-12-07 -->

# Alternative Approaches

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ta01.gif](ta01.gif)

</details>



This document outlines the alternative approaches to Job Shop Scheduling (JSS) problems implemented in this repository alongside the main Reinforcement Learning solution. We cover Constraint Programming (CP) using OR-Tools and traditional dispatching rules (FIFO and MWTR), explaining how they work, their implementation details, and their comparative strengths and weaknesses. For information about the main RL approach, see [Training System](#2).

## Overview of Alternative Approaches

The repository implements multiple approaches to solving the JSS problem to provide a comprehensive comparison between traditional methods and the reinforcement learning approach.

```mermaid
flowchart TD
    subgraph "JSS Problem Solving Approaches"
        JSS["Job Shop Scheduling Problem"]
        JSS --> RL["Reinforcement Learning (Main Approach)"]
        JSS --> CP["Constraint Programming (OR-Tools)"]
        JSS --> DR["Dispatching Rules"]
        
        DR --> FIFO["FIFO Rule"]
        DR --> MWTR["MWTR Rule"]
    end
```

Sources: [README.md:52-56]()

## Constraint Programming Approach

Constraint Programming (CP) is a traditional optimization method that expresses the JSS problem as a set of variables and constraints. This repository uses Google's OR-Tools library to implement a CP solution.

### Implementation Details

The CP approach is implemented in the `CP.py` file. It builds a model of the JSS problem with constraints that:
1. Ensure operations follow job precedence requirements
2. Prevent machine overlaps
3. Define the makespan objective to minimize

```mermaid
flowchart TB
    subgraph "Constraint Programming Solution Flow"
        Input["Input: JSS Instance"] --> Model["Create CP Model"]
        Model --> Variables["Define Variables:\n- Start times for each operation\n- End times\n- Makespan"]
        Variables --> Constraints["Add Constraints:\n- Operation precedence\n- No machine overlap\n- Makespan definition"]
        Constraints --> Solver["Configure CP-SAT Solver"]
        Solver --> Solution["Solve and Extract Solution"]
        Solution --> Output["Output: Optimal Schedule"]
    end
```

Sources: [JSS/CP.py]()

### Usage

The CP solver serves as a benchmark for the RL approach, providing optimal or near-optimal solutions for comparison. Unlike the RL approach, CP guarantees optimality for problems it can solve completely, but may struggle with larger instances due to computational complexity.

## Dispatching Rules

Dispatching rules are simple heuristic methods that make scheduling decisions based on predefined priority rules. They are widely used in practice due to their simplicity and low computational requirements.

### FIFO (First In, First Out)

The FIFO rule schedules operations in the order they become available, without considering other attributes like processing time or job priority.

### MWTR (Most Work Time Remaining)

The MWTR rule prioritizes jobs with the most remaining processing time, helping to reduce the overall makespan by addressing potential bottleneck jobs first.

```mermaid
flowchart TD
    subgraph "Dispatching Rules Implementation"
        Input["Input: JSS Instance"] --> Rules["Apply Dispatching Rule"]
        Rules --> FIFO_Rule["FIFO Rule:\nPrioritize by arrival time"]
        Rules --> MWTR_Rule["MWTR Rule:\nPrioritize by remaining work time"]
        FIFO_Rule --> Schedule["Generate Schedule"]
        MWTR_Rule --> Schedule
        Schedule --> Output["Output: Heuristic Solution"]
    end
```

Sources: [JSS/dispatching_rules/]()

### Implementation Architecture

The dispatching rules are implemented in separate modules within the `dispatching_rules` directory:

```mermaid
classDiagram
    class FIFO_Rule {
        +select_operation(available_operations)
        -_sort_by_arrival_time(operations)
    }
    
    class MWTR_Rule {
        +select_operation(available_operations)
        -_calculate_remaining_time(job)
        -_sort_by_remaining_time(operations)
    }
    
    class Dispatcher {
        +environment
        +rule
        +run_until_complete()
        -_apply_action(action)
    }
    
    Dispatcher --> FIFO_Rule : uses
    Dispatcher --> MWTR_Rule : uses
```

Sources: [JSS/dispatching_rules/]()

## Comparison Between Approaches

Each approach has distinctive characteristics that make it suitable for different scenarios:

| Approach | Optimality | Computational Complexity | Adaptability | Solution Time |
|----------|------------|--------------------------|--------------|--------------|
| Reinforcement Learning | Near-optimal | High during training, low during inference | High | Fast after training |
| Constraint Programming | Optimal (if completed) | Exponential with problem size | Low | Slow for large instances |
| FIFO Rule | Sub-optimal | Very low | None | Very fast |
| MWTR Rule | Sub-optimal (better than FIFO) | Very low | None | Very fast |

### Performance Analysis Framework

The repository provides a framework to compare these different approaches:

```mermaid
flowchart TD
    subgraph "Performance Comparison Framework"
        Input["Input: JSS Instance Set"] --> RL_Approach["RL Approach"]
        Input --> CP_Approach["CP Approach"]
        Input --> DR_Approach["Dispatching Rules"]
        
        RL_Approach --> Results["Collect Results"]
        CP_Approach --> Results
        DR_Approach --> Results
        
        Results --> Metrics["Calculate Metrics:\n- Makespan\n- Runtime\n- Optimality Gap"]
        Metrics --> Analysis["Generate Analysis"]
    end
```

Sources: [JSS/default_config.py](), [JSS/CustomCallbacks.py]()

### When to Use Each Approach

1. **Reinforcement Learning**:
   - For recurring JSS problems where training investment pays off
   - When adaptation to changing conditions is required
   - For large problems where CP becomes computationally intractable

2. **Constraint Programming**:
   - For smaller instances where optimality is guaranteed
   - When solving the problem once (no training needed)
   - As a benchmark to evaluate other approaches

3. **Dispatching Rules**:
   - When computational resources are limited
   - For dynamic environments requiring immediate decisions
   - As a baseline comparison for more sophisticated approaches

## Code Integration

The alternative approaches are designed to work with the same JSS environment used by the RL solution, allowing for direct comparison:

```mermaid
flowchart TB
    subgraph "Code Integration of Alternative Approaches"
        JSS_Env["JSSEnv Class"] --> RL["RL Solution\n(main.py)"]
        JSS_Env --> CP["CP Solution\n(CP.py)"]
        JSS_Env --> DR["Dispatching Rules\n(dispatching_rules/)"]
        
        RL --> Metrics["Performance Metrics\n- Makespan\n- Tardiness"]
        CP --> Metrics
        DR --> Metrics
        
        Metrics --> Comparison["Comparative Analysis"]
    end
```

Sources: [JSS/main.py](), [JSS/CP.py](), [JSS/dispatching_rules/]()

## Experimental Results

The repository facilitates running experiments with all approaches and comparing their performance. Results are generally tracked using Weights & Biases (WandB) or can be logged through other mechanisms.

For details on running experiments and analyzing results, see [Experimental Results](#7).

Sources: [README.md:31-36]()

---


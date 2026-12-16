<!-- source: DeepWiki mcp.deepwiki.com · repo chauncygu/Safe-Reinforcement-Learning-Baselines · page 3 AlwaysSafe Framework · fetched 2026-12-07 -->

# AlwaysSafe Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Safe-RL/AlwaysSafe/Pipfile](Safe-RL/AlwaysSafe/Pipfile)
- [Safe-RL/AlwaysSafe/README.md](Safe-RL/AlwaysSafe/README.md)

</details>



## Purpose and Scope

The AlwaysSafe Framework is a research implementation system for safe reinforcement learning that guarantees no safety constraint violations during training. This document covers the framework's architecture, core components, and usage patterns for conducting safe RL experiments. The system implements algorithms from the AAMAS 2021 paper "AlwaysSafe: Reinforcement Learning Without Safety Constraint Violations During Training".

For information about the broader safe RL research catalog and literature survey, see [Safe RL Knowledge Base](#2). For automotive-specific safe RL implementations, see [AutomotiveSafeRL](#4).

## System Overview

AlwaysSafe is a modular framework built around constrained Markov Decision Processes (CMDPs) that uses linear programming-based planners to ensure safety constraints are never violated during training. The system supports both standard and abstract state space representations for hierarchical safety reasoning.

### Framework Architecture

```mermaid
graph TD
    subgraph "scripts"
        simple["simple.py"]
        factored["factored.py"] 
        cliff_walking["cliff_walking.py"]
    end
    
    subgraph "agents"
        OptCMDPAgent["OptCMDPAgent"]
        AbsOptCMDPAgent["AbsOptCMDPAgent"]
    end
    
    subgraph "planners"
        LinearProgrammingPlanner["LinearProgrammingPlanner"]
        OptimisticLinearProgrammingPlanner["OptimisticLinearProgrammingPlanner"]
        AbsOptimisticLinearProgrammingPlanner["AbsOptimisticLinearProgrammingPlanner"]
    end
    
    subgraph "util"
        training_utils["training_utils"]
        mdp_utils["mdp_utils"]
        gurobi_utils["gurobi_utils"]
    end
    
    subgraph "External Dependencies"
        gym_factored["gym-factored"]
        cvxpy["cvxpy"]
        gurobipy["gurobipy"]
    end
    
    simple --> OptCMDPAgent
    factored --> OptCMDPAgent
    factored --> AbsOptCMDPAgent
    cliff_walking --> OptCMDPAgent
    cliff_walking --> AbsOptCMDPAgent
    
    OptCMDPAgent --> OptimisticLinearProgrammingPlanner
    AbsOptCMDPAgent --> AbsOptimisticLinearProgrammingPlanner
    
    LinearProgrammingPlanner --> cvxpy
    LinearProgrammingPlanner --> gurobipy
    OptimisticLinearProgrammingPlanner --> cvxpy
    OptimisticLinearProgrammingPlanner --> gurobipy
    AbsOptimisticLinearProgrammingPlanner --> cvxpy
    AbsOptimisticLinearProgrammingPlanner --> gurobipy
    
    OptCMDPAgent --> gym_factored
    AbsOptCMDPAgent --> gym_factored
    
    simple --> training_utils
    factored --> training_utils
    cliff_walking --> training_utils
    training_utils --> mdp_utils
    gurobi_utils --> gurobipy
```

The architecture follows a clear separation of concerns where experiment scripts orchestrate agents, agents delegate planning to specialized linear programming planners, and utility modules provide common functionality for training and MDP operations.

**Sources:** [Safe-RL/AlwaysSafe/README.md:14-21]()

### Core Research Methodology

```mermaid
sequenceDiagram
    participant Script as "Experiment Script"
    participant Agent as "OptCMDPAgent/AbsOptCMDPAgent"
    participant Planner as "OptimisticLinearProgrammingPlanner"
    participant Solver as "cvxpy/gurobipy"
    participant Env as "gym-factored Environment"
    
    Script->>Agent: "initialize with environment"
    Agent->>Planner: "instantiate with CMDP model"
    Agent->>Env: "reset()"
    Env->>Agent: "initial_state"
    
    loop "Training Episodes"
        Agent->>Planner: "plan_policy(confidence_intervals)"
        Planner->>Solver: "formulate LP with safety constraints"
        Solver->>Planner: "optimal_policy"
        Planner->>Agent: "safe_policy"
        
        loop "Episode Steps"
            Agent->>Agent: "select_action(state, safe_policy)"
            Agent->>Env: "step(action)"
            Env->>Agent: "next_state, reward, cost, done"
            Agent->>Agent: "collect_sample(transition)"
        end
        
        Agent->>Agent: "aggregate_new_samples()"
        Agent->>Agent: "update_confidence_intervals()"
    end
```

The framework implements an optimistic approach where agents maintain uncertainty estimates over environment dynamics and use linear programming to compute policies that remain safe under all plausible environment models within confidence intervals.

**Sources:** [Safe-RL/AlwaysSafe/README.md:1-11]()

## Module Structure

The framework is organized into five primary modules as documented in the project README:

| Module | Purpose | Key Components |
|--------|---------|----------------|
| `agents` | Model-based RL agents that interact with environments | `OptCMDPAgent`, `AbsOptCMDPAgent` |
| `planners` | Linear programming-based policy computation | `LinearProgrammingPlanner`, `OptimisticLinearProgrammingPlanner`, `AbsOptimisticLinearProgrammingPlanner` |
| `scripts` | Experiment implementations from the research paper | `simple.py`, `factored.py`, `cliff_walking.py` |
| `tests` | Unit testing framework | Test suites for agents, planners, utilities |
| `util` | Common training and evaluation utilities | `training_utils`, `mdp_utils`, `gurobi_utils` |

**Sources:** [Safe-RL/AlwaysSafe/README.md:14-21]()

## Linear Programming Solver Integration

The framework supports dual solver backends with automatic fallback capability:

```mermaid
graph LR
    subgraph "Solver Selection Logic"
        start["Initialize Planner"]
        check_gurobi{"gurobipy available?"}
        use_gurobi["Use Gurobi Solver"]
        use_cvxpy["Use CVXPY Solver"]
        
        start --> check_gurobi
        check_gurobi -->|"Yes"| use_gurobi
        check_gurobi -->|"No"| use_cvxpy
    end
    
    subgraph "Solver Interface"
        gurobi_utils["gurobi_utils.py"]
        cvxpy_interface["CVXPY Interface"]
    end
    
    use_gurobi --> gurobi_utils
    use_cvxpy --> cvxpy_interface
```

The system prioritizes Gurobi for performance when available but gracefully degrades to CVXPY for broader compatibility. Both solvers handle the same constrained optimization problems formulated by the planners.

**Sources:** [Safe-RL/AlwaysSafe/README.md:23-26]()

## Dependencies and Environment Setup

### Core Dependencies

The framework requires several key dependencies managed through Pipenv:

| Package | Purpose | Version Constraint |
|---------|---------|-------------------|
| `matplotlib` | Visualization and plotting | Latest |
| `pandas` | Data manipulation and analysis | Latest |
| `tqdm` | Progress bars for training loops | Latest |
| `gym` | Reinforcement learning environment interface | Latest |
| `cvxpy` | Convex optimization solver | Latest |
| `gym-factored` | Factored state space environments | Git dependency |

**Sources:** [Safe-RL/AlwaysSafe/Pipfile:6-16]()

### Installation and Usage

The framework follows standard Python development practices:

1. **Dependency Installation**: `pipenv install`
2. **Test Execution**: `pipenv run python -m unittest`
3. **Experiment Execution**:
   - `pipenv run python -m scripts.simple`
   - `pipenv run python -m scripts.factored`
   - `pipenv run python -m scripts.cliff_walking`

**Sources:** [Safe-RL/AlwaysSafe/README.md:28-44]()

### External Environment Integration

The framework integrates with `gym-factored`, a specialized environment package for factored state representations. This dependency is installed directly from the GitHub repository at `git://github.com/tdsimao/gym-factored.git` in editable mode to support development and customization.

**Sources:** [Safe-RL/AlwaysSafe/Pipfile:13-16]()

## Research Context

AlwaysSafe implements the algorithms described in "AlwaysSafe: Reinforcement Learning Without Safety Constraint Violations During Training" by Simão, Jansen, and Spaan, published at AAMAS 2021. The framework serves as the reference implementation for reproducing the paper's experimental results and extending the research.

The system addresses the fundamental challenge of maintaining safety during RL training by using optimistic planning with confidence intervals to ensure that all executed policies satisfy safety constraints under environment uncertainty.

**Sources:** [Safe-RL/AlwaysSafe/README.md:3-11](), [Safe-RL/AlwaysSafe/README.md:46-57]()

---


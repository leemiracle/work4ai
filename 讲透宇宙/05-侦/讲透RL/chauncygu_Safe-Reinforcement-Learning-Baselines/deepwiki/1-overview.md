<!-- source: DeepWiki mcp.deepwiki.com · repo chauncygu/Safe-Reinforcement-Learning-Baselines · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [Safe-RL/AlwaysSafe/README.md](Safe-RL/AlwaysSafe/README.md)

</details>



This document provides a high-level introduction to the Safe-RL repository, which serves as both a comprehensive research knowledge base for safe reinforcement learning and an implementation framework for conducting safe RL experiments. The repository combines academic cataloging with practical research tools to advance the field of safe reinforcement learning.

For detailed information about the knowledge base components, see [Safe RL Knowledge Base](#2). For implementation details of the experimental framework, see [AlwaysSafe Framework](#3). For the automotive-specific domain application, see [AutomotiveSafeRL](#4).

## Repository Architecture

The Safe-RL repository operates as a dual-purpose research platform with two primary components: a comprehensive knowledge repository and executable research frameworks.

### High-Level System Structure

```mermaid
graph TB
    subgraph "Safe-RL Repository"
        KB[README.md<br/>"Knowledge Base"]
        
        subgraph "Implementation Frameworks"
            AS["AlwaysSafe<br/>Safe-RL/AlwaysSafe/"]
            AUTO["AutomotiveSafeRL<br/>Safe-RL/AutomotiveSafeRL/"]
        end
    end
    
    KB -->|"References implementations"| AS
    KB -->|"References automotive work"| AUTO
    
    AS --> AGENTS["agents/<br/>OptCMDPAgent<br/>AbsOptCMDPAgent"]
    AS --> PLANNERS["planners/<br/>LinearProgrammingPlanner<br/>OptimisticLinearProgrammingPlanner"]
    AS --> SCRIPTS["scripts/<br/>simple.py<br/>factored.py<br/>cliff_walking.py"]
    
    AUTO --> JULIA["Julia Modules<br/>POMDPs.jl<br/>Driving Models"]
```

**Sources:** [README.md:1-292](), [Safe-RL/AlwaysSafe/README.md:1-58]()

## Knowledge Base Component

The repository's knowledge base function is implemented through a comprehensive README that catalogs the safe reinforcement learning research landscape. This includes systematic organization of papers, environments, and baseline implementations.

### Research Catalog Structure

| Category | Count | Examples |
|----------|--------|----------|
| Single Agent RL Baselines | 200+ | CPO, PCPO, FOCOPS, SafeMBPO |
| Multi-Agent RL Baselines | 8 | MACPO, MAPPO-Lagrangian |
| Environments | 6 | Safety-Gym, AI Safety Gridworlds |
| Surveys | 5 | Comprehensive reviews and state-of-art |
| Academic Resources | 15+ | Theses, books, tutorials |

The knowledge base spans from foundational work in 1994 to recent 2024 publications, providing both historical context and cutting-edge developments in safe RL.

**Sources:** [README.md:38-292]()

## AlwaysSafe Research Framework

The primary executable research component is the AlwaysSafe framework, which implements the methodology from "AlwaysSafe: Reinforcement Learning Without Safety Constraint Violations During Training" (AAMAS 2021).

### AlwaysSafe System Architecture

```mermaid
graph TD
    subgraph "Experiment Layer"
        SIMPLE["scripts/simple.py"]
        FACTORED["scripts/factored.py"] 
        CLIFF["scripts/cliff_walking.py"]
    end
    
    subgraph "Agent Layer"
        OPTCMDP["agents/OptCMDPAgent"]
        ABSOPTCMDP["agents/AbsOptCMDPAgent"]
    end
    
    subgraph "Planner Layer"
        LP["planners/LinearProgrammingPlanner"]
        OLP["planners/OptimisticLinearProgrammingPlanner"]
        AOLP["planners/AbsOptimisticLinearProgrammingPlanner"]
    end
    
    subgraph "Utility Layer"
        TRAIN["util/training.py"]
        MDP["util/mdp_utils.py"]
        GUROBI["util/gurobi_utils.py"]
    end
    
    subgraph "Solver Layer"
        CVXPY["CVXPY"]
        GUROBIPY["gurobipy"]
    end
    
    SIMPLE --> OPTCMDP
    FACTORED --> OPTCMDP
    FACTORED --> ABSOPTCMDP
    CLIFF --> OPTCMDP
    CLIFF --> ABSOPTCMDP
    
    OPTCMDP --> OLP
    ABSOPTCMDP --> AOLP
    
    LP --> CVXPY
    LP --> GUROBIPY
    OLP --> CVXPY
    OLP --> GUROBIPY
    AOLP --> CVXPY
    AOLP --> GUROBIPY
    
    SIMPLE --> TRAIN
    FACTORED --> TRAIN
    CLIFF --> TRAIN
```

**Sources:** [Safe-RL/AlwaysSafe/README.md:14-21]()

### Core Framework Components

The AlwaysSafe framework implements safe reinforcement learning through several key abstractions:

- **Agents** (`agents/`): Model-based RL agents including `OptCMDPAgent` and `AbsOptCMDPAgent` for constrained MDPs
- **Planners** (`planners/`): Linear programming-based policy computation using optimistic planning principles
- **Experiments** (`scripts/`): Reproducible experimental configurations for different problem domains
- **Utilities** (`util/`): Training functions, MDP utilities, and solver interfaces

The framework supports dual solver backends, defaulting to Gurobi when available and falling back to CVXPY for broader compatibility.

**Sources:** [Safe-RL/AlwaysSafe/README.md:23-26]()

## Integration Patterns

The repository components work together to provide a complete research workflow from literature review through implementation to experimental validation.

### Research-to-Implementation Flow

```mermaid
sequenceDiagram
    participant R as "README.md<br/>Knowledge Base"
    participant U as "User/Researcher"
    participant A as "AlwaysSafe Framework"
    participant E as "Experimental Results"
    
    R->>U: "Literature survey and baseline identification"
    U->>A: "Select algorithms and configure experiments"
    A->>A: "Execute safe RL training via agents/planners"
    A->>E: "Generate experimental results"
    E->>R: "Contribute findings back to knowledge base"
    
    Note over R,E: "Continuous research cycle"
```

**Sources:** [README.md:1-15](), [Safe-RL/AlwaysSafe/README.md:28-44]()

## Technical Dependencies and Setup

The repository supports multiple deployment scenarios with flexible dependency management:

- **Knowledge Base**: Requires only a markdown reader for accessing the research catalog
- **AlwaysSafe Framework**: Python-based with `pipenv` dependency management
- **Solver Requirements**: Supports both commercial (Gurobi) and open-source (CVXPY) optimization backends

The modular design allows researchers to utilize components independently based on their specific needs, from literature review to full experimental implementation.

**Sources:** [Safe-RL/AlwaysSafe/README.md:23-44]()

---


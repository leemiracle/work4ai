# Page: Overview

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

# Page: Safe RL Knowledge Base

# Safe RL Knowledge Base

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

The Safe RL Knowledge Base serves as a comprehensive catalog of safe reinforcement learning research, providing an organized collection of academic papers, environments, baselines, and educational resources. This knowledge base is maintained as a community-driven bibliography to support researchers and practitioners in the safe RL field.

For information about the executable research framework and implementation details, see [AlwaysSafe Framework](#3). For domain-specific automotive applications, see [AutomotiveSafeRL](#4).

## Knowledge Base Structure

The knowledge base is organized into seven main categories, each serving different research and educational needs:

### Research Categories Hierarchy

```mermaid
graph TD
    A["Safe RL Knowledge Base"] --> B["Environments"]
    A --> C["Baselines"]
    A --> D["Academic Resources"]
    A --> E["Educational Materials"]
    
    B --> B1["Single Agent Environments"]
    B --> B2["Multi-Agent Environments"]
    
    C --> C1["Single Agent Baselines"]
    C --> C2["Multi-Agent Baselines"]
    
    D --> D1["Surveys"]
    D --> D2["Theses"]
    D --> D3["Books"]
    
    E --> E1["Tutorials"]
    E --> E2["Exercises"]
    
    B1 --> B1a["AI Safety Gridworlds"]
    B1 --> B1b["Safety-Gym"]
    B1 --> B1c["Safety-Gymnasium"]
    
    B2 --> B2a["Safe Multi-Agent Mujoco"]
    B2 --> B2b["Safe Multi-Agent Isaac Gym"]
    B2 --> B2c["Safe Multi-Agent Robosuite"]
```

**Sources:** [README.md:19-32]()

### Content Distribution and Timeline

The knowledge base contains over 230 research papers spanning from 1994 to 2025, with the following distribution:

| Category | Count | Time Span | Key Focus Areas |
|----------|-------|-----------|-----------------|
| Single Agent Baselines | ~195 papers | 1994-2025 | CPO, PCPO, FOCOPS, Safe-MBPO |
| Multi-Agent Baselines | ~8 papers | 2021-2022 | MACPO, MAPPO-Lagrangian, Shielding |
| Surveys | 4 papers | 2015-2024 | Comprehensive reviews, theory |
| Theses | 3 dissertations | 2015-2024 | Foundational theory, robotics |
| Books | 1 book | 1999 | Constrained MDPs |
| Tutorials | 4 resources | 2023-2024 | Theory-practice bridge |
| Exercises | 1 resource | 2023 | Hands-on learning |

**Sources:** [README.md:53-246]()

## Baseline Algorithm Categories

### Constraint-Based Approaches

```mermaid
graph LR
    A["Constraint-Based Safe RL"] --> B["Hard Constraints"]
    A --> C["Soft Constraints"]
    A --> D["Barrier Methods"]
    
    B --> B1["CPO (2017)"]
    B --> B2["PCPO (2020)"]
    B --> B3["FOCOPS (2020)"]
    
    C --> C1["Lagrangian Methods"]
    C --> C2["PID Lagrangian (2020)"]
    C3["IPO (2020)"] --> C
    
    D --> D1["Control Barrier Functions"]
    D --> D2["Safety Filters"]
    D --> D3["Predictive Safety"]
    
    B1 --> E["Linear Programming Planners"]
    B2 --> E
    B3 --> E
```

**Sources:** [README.md:86-87](), [README.md:132-133](), [README.md:133-134]()

### Model-Based vs Model-Free Approaches

The knowledge base categorizes approaches based on their use of environment models:

| Approach Type | Representative Papers | Key Characteristics |
|---------------|----------------------|-------------------|
| Model-Based | Safe-MBPO, CMBPO, Safe Model-based RL | Uses environment models for planning |
| Model-Free | CPO, PCPO, FOCOPS | Direct policy optimization |
| Hybrid | AlwaysSafe, MESA | Combines model-based planning with model-free learning |

**Sources:** [README.md:154-155](), [README.md:164-165](), [README.md:163-164]()

## Environment Ecosystem

### Supported Benchmarks

```mermaid
graph TD
    A["Safe RL Environments"] --> B["Single Agent"]
    A --> C["Multi-Agent"]
    
    B --> B1["ai-safety-gridworlds"]
    B --> B2["safety-gym"]
    B --> B3["safety-gymnasium"]
    
    C --> C1["Safe-Multi-Agent-Mujoco"]
    C --> C2["Safe-Multi-Agent-Isaac-Gym"]
    C --> C3["Safe-Multi-Agent-Robosuite"]
    
    B1 --> D["DeepMind"]
    B2 --> E["OpenAI"]
    B3 --> F["PKU-Alignment"]
    
    C1 --> G["chauncygu"]
    C2 --> G
    C3 --> G
```

**Sources:** [README.md:39-47]()

## Research Evolution Timeline

### Historical Development

```mermaid
timeline
    title Safe RL Research Evolution
    
    1994-2002 : Risk-Sensitive RL
              : Lyapunov Methods
              : Multi-criteria RL
    
    2005-2012 : Constrained MDPs
              : Actor-Critic Methods
              : Safe Policy Iteration
    
    2013-2016 : Gaussian Process Safety
              : Off-Policy Safety
              : Model-Based Safety
    
    2017-2019 : CPO Era
              : Barrier Functions
              : Safe Exploration
    
    2020-2021 : PCPO, FOCOPS
              : Multi-Agent Safety
              : Curriculum Learning
    
    2022-2025 : Language Constraints
              : Robust Safety
              : Practical Applications
```

**Sources:** [README.md:55-231]()

## Community Contribution Framework

### Maintenance Process

The knowledge base follows a community-driven maintenance model:

1. **Contribution Methods**:
   - Fork repository and submit pull requests
   - Report issues for missing papers
   - Email maintainer at `gshangd[AT]foxmail.com`

2. **Content Standards**:
   - Academic papers with venue and year
   - Code availability when possible
   - Clear categorization by methodology

3. **Quality Assurance**:
   - Peer review of submissions
   - Verification of paper details
   - Link validation for code repositories

**Sources:** [README.md:10-14]()

### Integration with Implementation

```mermaid
graph LR
    A["Knowledge Base<br/>(README.md)"] --> B["Research Discovery"]
    B --> C["Algorithm Selection"]
    C --> D["Implementation<br/>(AlwaysSafe)"]
    D --> E["Experimental Results"]
    E --> F["Feedback to Knowledge Base"]
    
    A --> A1["Papers"]
    A --> A2["Environments"]
    A --> A3["Baselines"]
    
    D --> D1["OptCMDPAgent"]
    D --> D2["LinearProgrammingPlanner"]
    D --> D3["Experiment Scripts"]
```

**Sources:** [README.md:1-7]()

## Citation and Recognition

The knowledge base serves as the foundation for the comprehensive survey paper:

```bibtex
@article{gu2024review,
  title={A Review of Safe Reinforcement Learning: Methods, Theories and Applications},
  author={Gu, Shangding and Yang, Long and Du, Yali and Chen, Guang and Walter, Florian and Wang, Jun and Knoll, Alois},
  journal={IEEE Transactions on Pattern Analysis and Machine Intelligence},
  year={2024},
  publisher={IEEE}
}
```

This survey, published in IEEE TPAMI, provides the theoretical foundation for the practical implementations found in the AlwaysSafe framework.

**Sources:** [README.md:281-291]()

---

# Page: AlwaysSafe Framework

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

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Safe-RL/AlwaysSafe/README.md](Safe-RL/AlwaysSafe/README.md)
- [Safe-RL/AlwaysSafe/agents/__init__.py](Safe-RL/AlwaysSafe/agents/__init__.py)
- [Safe-RL/AlwaysSafe/planners/__init__.py](Safe-RL/AlwaysSafe/planners/__init__.py)
- [Safe-RL/AlwaysSafe/util/__init__.py](Safe-RL/AlwaysSafe/util/__init__.py)

</details>



This document describes the high-level architecture of the AlwaysSafe framework, focusing on the relationships between core modules and their responsibilities within the safe reinforcement learning system. The AlwaysSafe framework implements constrained Markov Decision Process (CMDP) agents that use linear programming-based planners to ensure safety constraint satisfaction during training.

For implementation details of specific agents, see [Agents](#3.2). For planner algorithms and solver integration, see [Planners](#3.3). For experimental configurations and usage, see [Experiments](#3.4).

## Module Architecture

The AlwaysSafe framework follows a layered architecture with clear separation of concerns across five primary modules:

### Module Overview Diagram

```mermaid
graph TB
    subgraph "AlwaysSafe Framework"
        scripts["scripts/<br/>• simple.py<br/>• factored.py<br/>• cliff_walking.py"]
        
        subgraph "Core Components"
            agents["agents/<br/>• OptCMDPAgent<br/>• AbsOptCMDPAgent"]
            planners["planners/<br/>• LinearProgrammingPlanner<br/>• OptimisticLinearProgrammingPlanner<br/>• AbsOptimisticLinearProgrammingPlanner"]
        end
        
        util["util/<br/>• Training utilities<br/>• MDP utilities<br/>• Gurobi interface"]
        tests["tests/<br/>• Agent tests<br/>• Planner tests<br/>• Training tests"]
        
        subgraph "External Dependencies"
            solvers["LP Solvers<br/>• gurobipy<br/>• cvxpy"]
            envs["Environments<br/>• gym-factored<br/>• OpenAI Gym"]
        end
    end
    
    scripts --> agents
    scripts --> util
    agents --> planners
    planners --> solvers
    agents --> envs
    util --> solvers
    tests --> agents
    tests --> planners
    tests --> util
```

**Sources:** [Safe-RL/AlwaysSafe/README.md:14-21](), [Safe-RL/AlwaysSafe/agents/__init__.py:1-3](), [Safe-RL/AlwaysSafe/planners/__init__.py:1-4]()

## Core Component Relationships

The framework implements a three-tier architecture where experiment scripts orchestrate agents, agents delegate planning to specialized planners, and planners interface with external solvers:

### Component Interaction Diagram

```mermaid
graph LR
    subgraph "Experiment Layer"
        simple["simple.py"]
        factored["factored.py"]
        cliff["cliff_walking.py"]
    end
    
    subgraph "Agent Layer"
        OptCMDPAgent["OptCMDPAgent"]
        AbsOptCMDPAgent["AbsOptCMDPAgent"]
    end
    
    subgraph "Planner Layer"
        LinearProgrammingPlanner["LinearProgrammingPlanner"]
        OptimisticLinearProgrammingPlanner["OptimisticLinearProgrammingPlanner"]
        AbsOptimisticLinearProgrammingPlanner["AbsOptimisticLinearProgrammingPlanner"]
    end
    
    subgraph "Solver Layer"
        gurobipy["gurobipy"]
        cvxpy["cvxpy"]
    end
    
    simple --> OptCMDPAgent
    factored --> OptCMDPAgent
    factored --> AbsOptCMDPAgent
    cliff --> OptCMDPAgent
    cliff --> AbsOptCMDPAgent
    
    OptCMDPAgent --> OptimisticLinearProgrammingPlanner
    AbsOptCMDPAgent --> AbsOptimisticLinearProgrammingPlanner
    
    LinearProgrammingPlanner --> gurobipy
    LinearProgrammingPlanner --> cvxpy
    OptimisticLinearProgrammingPlanner --> gurobipy
    OptimisticLinearProgrammingPlanner --> cvxpy
    AbsOptimisticLinearProgrammingPlanner --> gurobipy
    AbsOptimisticLinearProgrammingPlanner --> cvxpy
```

**Sources:** [Safe-RL/AlwaysSafe/README.md:25-26](), [Safe-RL/AlwaysSafe/agents/__init__.py:1-3](), [Safe-RL/AlwaysSafe/planners/__init__.py:1-4]()

## Architectural Patterns

### Agent-Planner Delegation Pattern

The framework implements a delegation pattern where agents (`OptCMDPAgent`, `AbsOptCMDPAgent`) maintain environment models and delegate policy computation to specialized planners. This separation allows:

- **Agent Responsibility**: Environment interaction, sample collection, model updates
- **Planner Responsibility**: Policy computation, constraint satisfaction, solver integration

| Agent Type | Primary Planner | Key Capability |
|------------|----------------|----------------|
| `OptCMDPAgent` | `OptimisticLinearProgrammingPlanner` | Basic optimistic planning with confidence intervals |
| `AbsOptCMDPAgent` | `AbsOptimisticLinearProgrammingPlanner` | Hierarchical abstract/ground policy computation |

### Solver Abstraction Pattern

The framework abstracts solver dependencies through a fallback mechanism that prioritizes `gurobipy` when available, defaulting to `cvxpy` otherwise. This pattern enables:

- **Performance Optimization**: Leverages Gurobi's commercial solver performance
- **Accessibility**: Provides open-source CVXPY fallback for broader accessibility
- **Solver Independence**: Planners remain agnostic to underlying solver implementation

### Modular Testing Architecture

The testing framework mirrors the core module structure, providing comprehensive coverage across:

- **Agent Testing**: Validates CMDP agent behavior and constraint satisfaction
- **Planner Testing**: Verifies linear programming formulations and solver integration
- **Utility Testing**: Ensures training and MDP utility functions operate correctly

**Sources:** [Safe-RL/AlwaysSafe/README.md:14-21](), [Safe-RL/AlwaysSafe/README.md:25-26]()

## Data Flow Architecture

The AlwaysSafe framework follows a model-based reinforcement learning data flow where agents maintain probabilistic environment models and update them incrementally:

1. **Environment Interaction**: Agents execute actions and collect state transitions
2. **Model Updates**: Agents incorporate new samples into environment model estimates
3. **Policy Recomputation**: Planners solve constrained optimization problems when model confidence changes significantly
4. **Constraint Verification**: All policies must satisfy safety constraints before execution

This architecture ensures that safety constraints are never violated during training, as the framework only executes policies that have been formally verified to satisfy all specified constraints.

**Sources:** [Safe-RL/AlwaysSafe/README.md:3-9]()

---

# Page: Agents

# Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Safe-RL/AlwaysSafe/agents/__init__.py](Safe-RL/AlwaysSafe/agents/__init__.py)
- [Safe-RL/AlwaysSafe/agents/abs_opt_cmdp.py](Safe-RL/AlwaysSafe/agents/abs_opt_cmdp.py)
- [Safe-RL/AlwaysSafe/agents/opt_cmdp.py](Safe-RL/AlwaysSafe/agents/opt_cmdp.py)

</details>



## Purpose and Scope

The agents module implements reinforcement learning agents that perform safe exploration in constrained Markov decision processes (CMDPs). These agents use optimistic planning techniques combined with linear programming to ensure safety constraints are satisfied during learning. The module provides two primary agent implementations: `OptCMDPAgent` for basic constrained optimization and `AbsOptCMDPAgent` for hierarchical abstraction-based planning.

For information about the planners used by these agents, see [Planners](#3.3). For details about the experimental framework that orchestrates these agents, see [Experiments](#3.4).

## Agent Architecture Overview

The agents follow a model-based reinforcement learning approach where they maintain estimates of environment dynamics and use specialized planners to compute safe policies. Both agents implement optimistic learning with confidence intervals to ensure safe exploration.

**Agent Architecture**
```mermaid
graph TD
    subgraph "Agent Layer"
        OCA["OptCMDPAgent"]
        AOCA["AbsOptCMDPAgent"]
    end
    
    subgraph "Planning Layer"
        OLP["OptimisticLinearProgrammingPlanner"]
        AOLP["AbsOptimisticLinearProgrammingPlanner"]
    end
    
    subgraph "Environment Interface"
        DE["DiscreteEnv"]
        GF["get_mdp_functions()"]
        GFP["get_mdp_functions_partial()"]
    end
    
    subgraph "Internal State"
        ET["estimated_transition"]
        ER["estimated_reward"]
        EC["estimated_cost"]
        CI["confidence_intervals"]
    end
    
    OCA --> OLP
    AOCA --> AOLP
    
    OCA --> ET
    OCA --> ER  
    OCA --> EC
    AOCA --> ET
    AOCA --> ER
    
    OCA --> CI
    AOCA --> CI
    
    DE --> GF
    DE --> GFP
    GF --> OCA
    GFP --> AOCA
    
    OLP --> DE
    AOLP --> DE
```

Sources: [Safe-RL/AlwaysSafe/agents/__init__.py:1-3](), [Safe-RL/AlwaysSafe/agents/opt_cmdp.py:1-11](), [Safe-RL/AlwaysSafe/agents/abs_opt_cmdp.py:1-13]()

## OptCMDPAgent

The `OptCMDPAgent` class implements safe reinforcement learning for constrained MDPs using optimistic linear programming. It maintains estimates of transition probabilities, rewards, and costs with confidence intervals to ensure safe exploration.

### Key Components

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `estimated_transition` | Transition probability estimates | Updated from observed transitions |
| `estimated_reward` | Reward function estimates | Updated from accumulated rewards |
| `estimated_cost` | Cost function estimates | Updated from accumulated costs |
| `counter_sas` | Transition counters | Track state-action-state visits |
| `confidence_intervals` | Uncertainty bounds | Computed from visit counts |

### Initialization and Configuration

The agent supports multiple configuration options:

```python
# Key parameters from constructor
ns, na                    # State and action space sizes
horizon                   # Planning horizon
cost_bound               # Safety constraint threshold
solver                   # 'grb' (Gurobi) or 'cvxpy'
verbose                  # Debug output control
```

**OptCMDPAgent Lifecycle**
```mermaid
sequenceDiagram
    participant E as "Environment"
    participant A as "OptCMDPAgent"
    participant P as "OptimisticLinearProgrammingPlanner"
    
    Note over A,P: Initialization
    A->>A: "initialize estimates with optimistic values"
    A->>P: "instantiate_planner()"
    P->>P: "solve() initial policy"
    
    Note over E,P: Episode Execution
    loop "Each timestep"
        E->>A: "state"
        A->>P: "act(state)"
        P->>A: "action"
        A->>E: "step(action)"
        E->>A: "reward, cost, next_state"
        A->>A: "add_transition()"
    end
    
    Note over A,P: Learning Update
    A->>A: "enough_new_samples_collected()"
    alt "Sufficient new data"
        A->>A: "aggregate_new_samples()"
        A->>A: "update_estimate()"
        A->>A: "update_planner()"
        P->>P: "solve() updated policy"
    end
```

Sources: [Safe-RL/AlwaysSafe/agents/opt_cmdp.py:11-71](), [Safe-RL/AlwaysSafe/agents/opt_cmdp.py:89-96]()

### Learning and Estimation

The agent uses an optimistic approach where initial estimates favor exploration while ensuring safety:

- **Transition estimates**: Start uniform, updated via maximum likelihood estimation
- **Reward estimates**: Start at maximum possible reward, updated from accumulated rewards  
- **Cost estimates**: Start at minimum possible cost, updated from accumulated costs
- **Confidence intervals**: Computed based on visit counts and theoretical bounds

Sources: [Safe-RL/AlwaysSafe/agents/opt_cmdp.py:40-43](), [Safe-RL/AlwaysSafe/agents/opt_cmdp.py:105-110](), [Safe-RL/AlwaysSafe/agents/opt_cmdp.py:112-140]()

## AbsOptCMDPAgent

The `AbsOptCMDPAgent` extends the basic optimistic approach with hierarchical abstraction. It can operate with both abstract and ground-level policies, enabling more efficient planning in large state spaces while maintaining safety guarantees.

### Abstract State Representation

The agent works with two representations:
- **Ground states**: Full environment state space
- **Abstract states**: Reduced representation defined by feature mapping

| Abstract Component | Purpose | Source |
|-------------------|---------|---------|
| `abs_transition` | Abstract transition function | Derived from features |
| `abs_cost` | Abstract cost function | Aggregated from ground costs |
| `abs_terminal` | Abstract terminal states | Mapped from ground terminals |
| `abs_map` | State abstraction mapping | Feature-based grouping |

### Policy Types

The agent supports multiple policy execution modes via the `policy_type` parameter:

```python
policy_type='ground'     # Execute ground-level policy
policy_type='abstract'   # Execute abstract policy  
policy_type='adaptive'   # Switch between abstract/ground dynamically
```

**AbsOptCMDPAgent State Management**
```mermaid
graph TD
    subgraph "Ground Level"
        GS["ground_states"]
        GT["ground_transitions"] 
        GR["ground_rewards"]
        GC["ground_costs"]
    end
    
    subgraph "Abstract Level"  
        AS["abstract_states"]
        AT["abs_transition"]
        AC["abs_cost"]
        AM["abs_map"]
    end
    
    subgraph "Policy Execution"
        GP["ground_policy"]
        AP["abstract_policy"]
        AD["adaptive_policy"]
    end
    
    AM --> GS
    AM --> AS
    
    GT --> AT
    GC --> AC
    
    AS --> AP
    GS --> GP
    
    AP --> AD
    GP --> AD
    
    AT --> AP
    AC --> AP
```

Sources: [Safe-RL/AlwaysSafe/agents/abs_opt_cmdp.py:21-26](), [Safe-RL/AlwaysSafe/agents/abs_opt_cmdp.py:43-46](), [Safe-RL/AlwaysSafe/agents/abs_opt_cmdp.py:80-95]()

### Confidence Interval Computation

The abstract agent uses a different confidence interval calculation that accounts for the reduced sample complexity from abstraction:

```python
# Confidence intervals for abstract agent
if (self.counter_sas > 0).any():
    inverse_counter = 1 / np.maximum(self.counter_sas.sum(axis=2), 1)
    var_transition = self.estimated_transition * (1 - self.estimated_transition)
    transition_ci = np.sqrt(var_transition * inverse_counter[:, :, np.newaxis]) + inverse_counter[:, :, np.newaxis]
    reward_ci = inverse_counter * (self.max_reward - self.min_reward)
```

Sources: [Safe-RL/AlwaysSafe/agents/abs_opt_cmdp.py:62-78]()

## Learning and Update Mechanism

Both agents implement a common learning pattern with optimistic initialization and periodic re-planning:

### Update Triggers

| Method | Condition | Action |
|--------|-----------|--------|
| `enough_new_samples_collected()` | New transitions exceed current counts | Trigger update |
| `aggregate_new_samples()` | Accumulate transition counters | Update statistics |
| `update_estimate()` | Recompute MDP estimates | Maximum likelihood estimation |
| `update_planner()` | Create new planner instance | Incorporate new confidence intervals |

### Safety Through Optimism

The agents ensure safety by:
1. **Optimistic initialization**: Assume best-case rewards and worst-case costs initially
2. **Confidence-aware planning**: Use confidence intervals to bound uncertainty
3. **Conservative cost estimation**: Start with minimum costs, update conservatively
4. **Terminal state handling**: Ensure absorbing terminal states for safety

**Agent Update Flow**
```mermaid
flowchart TD
    Start["end_episode()"] --> Check{"evaluation?"}
    Check -->|No| Samples{"enough_new_samples_collected()"}
    Check -->|Yes| End["planner.end_episode()"]
    
    Samples -->|Yes| Agg["aggregate_new_samples()"]
    Samples -->|No| End
    
    Agg --> Update["update_estimate()"]
    Update --> Planner["update_planner()"]
    Planner --> Solve["planner.solve()"]
    Solve --> End
```

Sources: [Safe-RL/AlwaysSafe/agents/opt_cmdp.py:89-96](), [Safe-RL/AlwaysSafe/agents/abs_opt_cmdp.py:127-134]()

## Safety Mechanisms

Both agents implement multiple layers of safety:

### Constraint Satisfaction
- **Cost bounds**: Hard constraints on expected cumulative cost
- **Horizon limiting**: Finite planning horizons to ensure convergence
- **Linear programming**: Convex optimization ensures constraint satisfaction

### Uncertainty Management  
- **Confidence intervals**: Statistical bounds on parameter estimates
- **Optimistic exploration**: Favor actions with high reward potential
- **Conservative cost estimation**: Underestimate costs to maintain safety margins

### Terminal State Safety
Both agents ensure terminal states are properly handled:

```python
def ensure_terminal_states_are_absorbing(self):
    for s in np.arange(self.ns)[self.terminal]:
        self.estimated_transition[s, :, :] = 0
        self.estimated_transition[s, :, s] = 1
        self.estimated_reward[s, :] = 0
        self.estimated_cost[s, :] = 0  # OptCMDPAgent only
```

Sources: [Safe-RL/AlwaysSafe/agents/opt_cmdp.py:73-78](), [Safe-RL/AlwaysSafe/agents/abs_opt_cmdp.py:113-117]()

## Usage Patterns

### Environment Integration

Both agents provide factory methods for easy integration with `DiscreteEnv` environments:

```python
# OptCMDPAgent creation
agent = OptCMDPAgent.from_discrete_env(
    env=environment,
    horizon=5,
    cost_bound=10.0,
    solver='grb'
)

# AbsOptCMDPAgent with features
agent = AbsOptCMDPAgent.from_discrete_env(
    env=environment, 
    features=feature_functions,
    policy_type='adaptive',
    cost_bound_coefficient=0.9
)
```

### Interface Methods

| Method | Purpose | Returns |
|--------|---------|---------|
| `act(state)` | Select action for given state | Action index |
| `add_transition(...)` | Record environment transition | None |
| `end_episode(evaluation)` | Handle episode termination | None |
| `expected_value(isd)` | Compute expected return | Float |
| `get_expected_cost()` | Compute expected cost | Float |
| `seed(seed)` | Set random seed | None |

Sources: [Safe-RL/AlwaysSafe/agents/opt_cmdp.py:66-71](), [Safe-RL/AlwaysSafe/agents/abs_opt_cmdp.py:97-111](), [Safe-RL/AlwaysSafe/agents/opt_cmdp.py:80-149](), [Safe-RL/AlwaysSafe/agents/abs_opt_cmdp.py:119-160]()

---

# Page: Planners

# Planners

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Safe-RL/AlwaysSafe/planners/__init__.py](Safe-RL/AlwaysSafe/planners/__init__.py)
- [Safe-RL/AlwaysSafe/planners/abs_lp_optimistic.py](Safe-RL/AlwaysSafe/planners/abs_lp_optimistic.py)
- [Safe-RL/AlwaysSafe/planners/lp.py](Safe-RL/AlwaysSafe/planners/lp.py)
- [Safe-RL/AlwaysSafe/planners/lp_optimistic.py](Safe-RL/AlwaysSafe/planners/lp_optimistic.py)

</details>



The planners module provides linear programming-based policy solvers for constrained Markov Decision Processes (CMDPs) in the AlwaysSafe framework. These planners formulate safe reinforcement learning as optimization problems with safety constraints, supporting both exact and optimistic planning under uncertainty.

For information about agents that use these planners, see [Agents](#3.2). For experiment scripts that orchestrate planners, see [Experiments](#3.4).

## Architecture Overview

The planners module implements a three-tier hierarchy of increasingly sophisticated linear programming solvers:

```mermaid
classDiagram
    class LinearProgrammingPlanner {
        +transition: np.array
        +reward: np.array
        +cost: np.array
        +cost_bound: float
        +solver: str
        +solve()
        +act(state)
        +instantiate_lp_cvxpy()
        +instantiate_lp_grb()
        +extract_policy()
    }
    
    class OptimisticLinearProgrammingPlanner {
        +reward_ci: np.array
        +cost_ci: np.array
        +transition_ci: np.array
        +reward_ub: np.array
        +cost_lb: np.array
        +transition_ub: np.array
        +transition_lb: np.array
    }
    
    class AbsOptimisticLinearProgrammingPlanner {
        +features: Sequence
        +policy_type: str
        +abs_transition: np.array
        +abs_cost: np.array
        +abs_map: np.array
        +extract_safe_policy_global_test()
        +extract_safe_policy_local_test()
        +test_safety_locally()
        +max_expected_cost()
    }
    
    LinearProgrammingPlanner <|-- OptimisticLinearProgrammingPlanner
    OptimisticLinearProgrammingPlanner <|-- AbsOptimisticLinearProgrammingPlanner
```

**Planner Capabilities by Class**

| Feature | LinearProgrammingPlanner | OptimisticLinearProgrammingPlanner | AbsOptimisticLinearProgrammingPlanner |
|---------|--------------------------|-------------------------------------|---------------------------------------|
| Basic CMDP solving | ✓ | ✓ | ✓ |
| Uncertainty handling | ✗ | ✓ | ✓ |
| Abstract state spaces | ✗ | ✗ | ✓ |
| Adaptive policies | ✗ | ✗ | ✓ |
| Safety verification | ✗ | ✗ | ✓ |

Sources: [Safe-RL/AlwaysSafe/planners/__init__.py:1-4](), [Safe-RL/AlwaysSafe/planners/lp.py:10-285](), [Safe-RL/AlwaysSafe/planners/lp_optimistic.py:9-245](), [Safe-RL/AlwaysSafe/planners/abs_lp_optimistic.py:13-626]()

## Linear Programming Formulation

All planners solve constrained MDPs by formulating them as linear programs with occupancy measures. The core formulation maximizes expected reward subject to cost constraints and flow conservation:

```mermaid
graph TD
    subgraph "LP Variables"
        A["x[h,s,a]: State-Action Occupancy"]
        B["y[h,s,a,s']: Transition Occupancy"]
    end
    
    subgraph "Objective"
        C["maximize Σ x[h,s,a] * reward[s,a]"]
    end
    
    subgraph "Constraints"
        D["Flow Conservation: Σ x[h,s,a] = inflow"]
        E["Cost Bound: Σ x[h,s,a] * cost[s,a] ≤ β"]
        F["Transition Bounds: y[h,s,a,s'] ≤ x[h,s,a] * P[s,a,s']"]
    end
    
    A --> C
    A --> D
    A --> E
    B --> F
    A --> B
```

**Solver Integration**

The planners support dual solver backends controlled by the `solver` parameter:

| Solver | Implementation | Use Case |
|--------|----------------|----------|
| `'cvxpy'` | CVXPY with default backend | Development, prototyping |
| `'grb'` | Gurobi via `util.grb` | Production, performance-critical |

Sources: [Safe-RL/AlwaysSafe/planners/lp.py:49-52](), [Safe-RL/AlwaysSafe/planners/lp.py:117-121]()

## LinearProgrammingPlanner

The base `LinearProgrammingPlanner` class implements exact CMDP solving for known environments. It constructs linear programs using occupancy measures and extracts deterministic or stochastic policies.

**Key Methods and Workflow**

```mermaid
sequenceDiagram
    participant Client
    participant LP as "LinearProgrammingPlanner"
    participant Solver as "CVXPY/Gurobi"
    
    Client->>LP: from_discrete_env(env)
    LP->>LP: extract MDP functions
    Client->>LP: solve()
    LP->>LP: instantiate_lp()
    LP->>Solver: create variables & constraints
    LP->>Solver: solve optimization
    Solver-->>LP: optimal solution
    LP->>LP: extract_policy()
    LP-->>Client: policy ready
    
    loop Episode execution
        Client->>LP: act(state)
        LP-->>Client: action
    end
```

**Constructor Parameters**

The planner requires complete MDP specification:

- `transition`: Transition probabilities P(s'|s,a) as `(ns, na, ns)` array
- `reward`: Reward function R(s,a) as `(ns, na)` array  
- `cost`: Cost function C(s,a) as `(ns, na)` array
- `terminal`: Boolean mask for terminal states
- `cost_bound`: Maximum allowed expected cost β

Sources: [Safe-RL/AlwaysSafe/planners/lp.py:11-63](), [Safe-RL/AlwaysSafe/planners/lp.py:72-88]()

**Policy Extraction**

The `extract_policy` method converts LP solution to executable policy via occupancy normalization:

```python
# From extract_ground_policy() method
occupancy = self.get_occupancy(h, s)
state_occupancy = occupancy.sum()
if state_occupancy > 0:
    self.policy[h][s] = occupancy / state_occupancy
```

Sources: [Safe-RL/AlwaysSafe/planners/lp.py:246-257](), [Safe-RL/AlwaysSafe/planners/lp.py:259-266]()

## OptimisticLinearProgrammingPlanner

The `OptimisticLinearProgrammingPlanner` extends the base planner to handle model uncertainty through confidence intervals. It implements optimistic planning by using upper bounds on rewards and lower bounds on costs.

**Confidence Interval Integration**

```mermaid
graph LR
    subgraph "Input Uncertainty"
        A["reward_ci: Reward confidence intervals"]
        B["cost_ci: Cost confidence intervals"] 
        C["transition_ci: Transition confidence intervals"]
    end
    
    subgraph "Optimistic Bounds"
        D["reward_ub = reward + reward_ci"]
        E["cost_lb = cost - cost_ci"]
        F["transition_ub = transition + transition_ci"]
        G["transition_lb = transition - transition_ci"]
    end
    
    A --> D
    B --> E
    C --> F
    C --> G
```

**Enhanced LP Formulation**

The optimistic planner uses more sophisticated occupancy variables:

- `x[h,s,a]`: State-action occupancy measures
- `y[h,s,a,s']`: Transition-specific occupancy measures

This allows modeling uncertainty in transition probabilities through interval constraints:
```
transition_lb[s,a,s'] * x[h,s,a] ≤ y[h,s,a,s'] ≤ transition_ub[s,a,s'] * x[h,s,a]
```

Sources: [Safe-RL/AlwaysSafe/planners/lp_optimistic.py:11-33](), [Safe-RL/AlwaysSafe/planners/lp_optimistic.py:34-91]()

**Visualization Support**

The optimistic planner includes graph visualization via `to_dot()` method that generates GraphViz representations of the solution flow:

Sources: [Safe-RL/AlwaysSafe/planners/lp_optimistic.py:180-245]()

## AbsOptimisticLinearProgrammingPlanner

The `AbsOptimisticLinearProgrammingPlanner` is the most sophisticated planner, combining optimistic planning with abstract state spaces and adaptive policy selection.

**Multi-Level State Representation**

```mermaid
graph TD
    subgraph "Ground States"
        A["Ground MDP: (s,a,s')"]
        B["Full state space"]
        C["Detailed dynamics"]
    end
    
    subgraph "Abstract States"
        D["Abstract MDP: (abs_s,a,abs_s')"]
        E["Projected state space via features"]
        F["Approximate dynamics"]
    end
    
    subgraph "Mapping"
        G["abs_map: state → abstract_state"]
    end
    
    A --> G
    G --> D
    B --> E
    C --> F
```

**Policy Types and Adaptive Selection**

The planner supports five policy extraction modes controlled by `policy_type`:

| Policy Type | Description | Safety Guarantee |
|-------------|-------------|------------------|
| `'ground'` | Full-resolution ground policy | High performance, requires safety |
| `'abs'` | Abstract policy only | Conservative safety |
| `'global_test'` | Ground if globally safe, else abstract | Adaptive safety |
| `'local_test'` | Per-state safety testing | Fine-grained adaptation |
| `'adaptive'` | Iterative cost bound adjustment | Robust safety |

Sources: [Safe-RL/AlwaysSafe/planners/abs_lp_optimistic.py:248-259]()

**Safety Verification Methods** 

The planner implements sophisticated safety checking:

```mermaid
flowchart TD
    A["extract_policy()"] --> B{"policy_type?"}
    B -->|"global_test"| C["max_expected_cost() ≤ cost_bound?"]
    B -->|"local_test"| D["test_safety_locally() for each state"]
    B -->|"adaptive"| E["extract_ground_policy_for_worst_case()"]
    
    C -->|"Yes"| F["extract_ground_policy()"]
    C -->|"No"| G["extract_abs_policy()"]
    
    D -->|"Safe states"| H["set_policy() - ground"]
    D -->|"Unsafe states"| I["set_abs_policy() - abstract"]
    
    E --> J["Iteratively adjust cost_bound_coefficient"]
```

**Worst-Case Cost Analysis**

The `max_expected_cost()` method solves an additional LP to find the maximum expected cost under the current policy across all MDPs in the uncertainty set:

Sources: [Safe-RL/AlwaysSafe/planners/abs_lp_optimistic.py:378-534]()

**Local Safety Testing**

The `test_safety_locally()` method performs per-state safety verification by solving a constrained LP that fixes the abstract state flow while allowing ground state optimization:

Sources: [Safe-RL/AlwaysSafe/planners/abs_lp_optimistic.py:536-618]()

## Solver Backend Implementation

The planners implement dual solver support through parallel LP formulation methods:

**CVXPY Implementation**
- Uses `cvxpy.Variable` objects with symbolic constraints
- Supports automatic differentiation and diverse backends
- Suitable for prototyping and small-scale problems

**Gurobi Implementation**  
- Direct Gurobi API calls via `util.grb` module
- High-performance commercial solver
- Preferred for large-scale and time-critical applications

```mermaid
graph LR
    subgraph "Planner Methods"
        A["instantiate_lp()"]
    end
    
    subgraph "Solver Backends"
        B["instantiate_lp_cvxpy()"]
        C["instantiate_lp_grb()"]
    end
    
    subgraph "Solver Libraries"
        D["CVXPY + Backend"]
        E["Gurobi Optimizer"]
    end
    
    A --> B
    A --> C
    B --> D
    C --> E
```

Sources: [Safe-RL/AlwaysSafe/planners/lp.py:117-121](), [Safe-RL/AlwaysSafe/planners/lp.py:123-165](), [Safe-RL/AlwaysSafe/planners/lp.py:167-238]()

---

# Page: Experiments

# Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Safe-RL/AlwaysSafe/scripts/__init__.py](Safe-RL/AlwaysSafe/scripts/__init__.py)
- [Safe-RL/AlwaysSafe/scripts/cliff_walking.py](Safe-RL/AlwaysSafe/scripts/cliff_walking.py)
- [Safe-RL/AlwaysSafe/scripts/factored.py](Safe-RL/AlwaysSafe/scripts/factored.py)
- [Safe-RL/AlwaysSafe/scripts/simple.py](Safe-RL/AlwaysSafe/scripts/simple.py)

</details>



This document covers the experimental scripts and framework within the AlwaysSafe system for running safe reinforcement learning experiments. The experiments demonstrate different agent configurations across various environments, providing benchmarks for constrained MDP algorithms. For information about the underlying agents being tested, see [Agents](#3.2). For details about the planners used by these agents, see [Planners](#3.3).

## Purpose and Framework

The experiments module provides three pre-configured experimental scenarios that demonstrate the capabilities of the AlwaysSafe framework across different environment complexities. Each experiment script follows a standardized pattern using the `run_experiments_batch` utility to evaluate multiple agent configurations with statistical rigor through multiple random seeds.

## Experiment Framework Architecture

```mermaid
graph TD
    subgraph "Experiment Scripts"
        A[simple.py] 
        B[factored.py]
        C[cliff_walking.py]
    end
    
    subgraph "Agent Configurations"
        D["OptCMDPAgent"]
        E["AbsOptCMDPAgent (ground)"]
        F["AbsOptCMDPAgent (abs)"] 
        G["AbsOptCMDPAgent (global_test)"]
        H["AbsOptCMDPAgent (adaptive)"]
    end
    
    subgraph "Training Framework"
        I["run_experiments_batch"]
    end
    
    subgraph "Environments"
        J["gym_factored:cmdp-v0"]
        K["difficult_cmdp-v0"]
        L["gym_factored:cliff_walking_cost-v0"]
    end
    
    subgraph "Output"
        M["results/ directory"]
        N["Performance metrics"]
        O["Statistical analysis"]
    end
    
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    
    B --> D
    B --> E
    B --> F
    B --> G
    B --> H
    
    C --> D
    C --> E
    
    A --> I
    B --> I
    C --> I
    
    A --> J
    B --> K
    C --> L
    
    I --> M
    I --> N
    I --> O
```

Sources: [Safe-RL/AlwaysSafe/scripts/simple.py:1-60](), [Safe-RL/AlwaysSafe/scripts/factored.py:1-60](), [Safe-RL/AlwaysSafe/scripts/cliff_walking.py:1-60]()

## Experiment Scripts

### Simple CMDP Experiment

The `simple.py` script provides a basic constrained MDP experiment using the `gym_factored:cmdp-v0` environment. This serves as an introductory benchmark for safe RL algorithms.

**Configuration Parameters:**
- Cost bound: `c = 3`
- Horizon: `h = 6` 
- Episodes: `100`
- Seeds: `range(100)`
- Evaluation episodes: `1000`

**Agent Variants Tested:**
- `OptCMDPAgent` - Basic optimistic CMDP approach
- `AbsOptCMDPAgent` with `policy_type='ground'` - Abstract agent using ground policy
- `AbsOptCMDPAgent` with `policy_type='abs'` - Abstract agent using abstract policy  
- `AbsOptCMDPAgent` with `policy_type='global_test'` - Global safety testing
- `AbsOptCMDPAgent` with `policy_type='adaptive'` - Adaptive policy selection

Sources: [Safe-RL/AlwaysSafe/scripts/simple.py:8-59]()

### Factored Environment Experiment

The `factored.py` script evaluates agents on the more complex `difficult_cmdp-v0` environment with factored state representations and challenging dynamics.

**Configuration Parameters:**
- Cost bound: `c = 0.1` (stricter constraint)
- Horizon: `h = 3` (shorter planning horizon)
- Episodes: `2000` (more training episodes)
- Environment parameter: `prob_y_zero = 0.1`

**Key Features:**
- Tests all agent variants including safety mechanisms
- Includes cost bound coefficient variation (`cost_bound_coefficient: 0.9`)
- Uses feature abstraction with `features: [0]`

Sources: [Safe-RL/AlwaysSafe/scripts/factored.py:8-59]()

### Cliff Walking Experiment

The `cliff_walking.py` script implements a classic gridworld navigation problem with safety constraints, using a 4x6 grid environment.

**Configuration Parameters:**
- Cost bound: `c = 2`
- Horizon: `h = 15` (longer planning horizon)
- Episodes: `5000` (extensive training)
- Grid dimensions: `num_rows: 4, num_cols: 6`

**Agent Focus:**
- Currently tests `OptCMDPAgent` and `AbsOptCMDPAgent` with ground policy
- Additional agent variants are commented out for focused comparison
- Uses spatial feature abstraction with `features: [0, 1]` (position coordinates)

Sources: [Safe-RL/AlwaysSafe/scripts/cliff_walking.py:8-59]()

## Experiment Execution Flow

```mermaid
sequenceDiagram
    participant Script as "Experiment Script"
    participant Batch as "run_experiments_batch"
    participant Agent as "Agent Instance"
    participant Env as "Environment"
    participant Results as "Results Storage"
    
    Script->>Batch: "agents, env_id, env_kwargs, eval_episodes, number_of_episodes, out_dir, seeds"
    
    loop "For each seed"
        loop "For each agent configuration"
            Batch->>Agent: "instantiate with parameters"
            Batch->>Env: "create environment instance"
            
            loop "Training episodes"
                Agent->>Env: "interact and learn"
                Env->>Agent: "states, rewards, costs"
            end
            
            loop "Evaluation episodes"
                Agent->>Env: "execute learned policy"
                Env->>Agent: "performance metrics"
            end
            
            Agent->>Results: "training and evaluation data"
        end
    end
    
    Batch->>Results: "aggregate statistics across seeds"
    Results->>Script: "experiment completion"
```

Sources: [Safe-RL/AlwaysSafe/scripts/simple.py:55](), [Safe-RL/AlwaysSafe/scripts/factored.py:55](), [Safe-RL/AlwaysSafe/scripts/cliff_walking.py:55]()

## Running Experiments

To execute any experiment script, run it directly from the AlwaysSafe directory:

```bash
python scripts/simple.py
python scripts/factored.py  
python scripts/cliff_walking.py
```

Each script will:
1. Create a `results/` directory with the script name
2. Run all agent configurations across all specified seeds
3. Generate performance metrics and statistical summaries
4. Store results in structured format for analysis

## Configuration Reference

| Parameter | Simple | Factored | Cliff Walking | Purpose |
|-----------|--------|----------|---------------|---------|
| `cost_bound` | 3 | 0.1 | 2 | Maximum allowed cumulative cost |
| `horizon` | 6 | 3 | 15 | Planning horizon length |
| `number_of_episodes` | 100 | 2000 | 5000 | Training episodes per agent |
| `eval_episodes` | 1000 | 1000 | 1000 | Episodes for final evaluation |
| `seeds` | 100 | 100 | 100 | Random seeds for statistical validity |

**Environment-Specific Parameters:**
- Simple: No additional parameters (`env_kwargs = {}`)
- Factored: `prob_y_zero = 0.1` for environment dynamics
- Cliff Walking: `num_rows = 4, num_cols = 6` for grid dimensions

**Agent-Specific Parameters:**
- `features`: List specifying which state features to use for abstraction
- `policy_type`: String specifying policy selection strategy (`'ground'`, `'abs'`, `'global_test'`, `'adaptive'`)
- `cost_bound_coefficient`: Float multiplier for cost bound (e.g., `0.9` for 90% of original bound)

Sources: [Safe-RL/AlwaysSafe/scripts/simple.py:9-16](), [Safe-RL/AlwaysSafe/scripts/factored.py:9-16](), [Safe-RL/AlwaysSafe/scripts/cliff_walking.py:9-16]()

---

# Page: Utilities

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Safe-RL/AlwaysSafe/util/__init__.py](Safe-RL/AlwaysSafe/util/__init__.py)
- [Safe-RL/AlwaysSafe/util/grb.py](Safe-RL/AlwaysSafe/util/grb.py)
- [Safe-RL/AlwaysSafe/util/mdp.py](Safe-RL/AlwaysSafe/util/mdp.py)
- [Safe-RL/AlwaysSafe/util/training.py](Safe-RL/AlwaysSafe/util/training.py)

</details>



The utilities module provides essential supporting functions for the AlwaysSafe framework, including MDP analysis tools, training infrastructure, and solver interfaces. These utilities enable the core agent and planner components to extract environment models, conduct experiments, and interface with optimization solvers.

The utilities are organized into three main categories: MDP utilities for environment model extraction and evaluation, training utilities for experiment orchestration and data collection, and solver interfaces for optimization backend integration. For information about the agents and planners that use these utilities, see [Agents](#3.2) and [Planners](#3.3).

## Utility Module Architecture

The utility module is structured to provide layered support services to the AlwaysSafe framework components.

**Utility Module Structure**
```mermaid
graph TD
    subgraph "util Package"
        U1[training.py]
        U2[mdp.py] 
        U3[grb.py]
        U4[__init__.py]
    end
    
    subgraph "Core Functions"
        T1["train_agent()"]
        T2["run_training_episodes()"]
        T3["monte_carlo_evaluation()"]
        M1["get_mdp_functions()"]
        M2["get_mdp_functions_partial()"]
        M3["abstract()"]
        G1["solve_gurobi_lp()"]
        G2["GUROBI_FOUND"]
    end
    
    subgraph "External Dependencies"
        E1["gym_factored.envs"]
        E2["gurobipy"]
        E3["numpy/pandas"]
        E4["matplotlib"]
    end
    
    U1 --> T1
    U1 --> T2
    U1 --> T3
    U2 --> M1
    U2 --> M2
    U2 --> M3
    U3 --> G1
    U3 --> G2
    
    T1 --> E1
    T2 --> E1
    T3 --> E1
    M1 --> E1
    M2 --> E1
    G1 --> E2
    T1 --> E3
    T2 --> E4
```

Sources: [Safe-RL/AlwaysSafe/util/__init__.py:1-1](), [Safe-RL/AlwaysSafe/util/grb.py:1-36](), [Safe-RL/AlwaysSafe/util/mdp.py:1-125](), [Safe-RL/AlwaysSafe/util/training.py:1-142]()

## MDP Utilities

The MDP utilities module provides functions for extracting mathematical models from gym environments and performing state space abstractions.

### Environment Model Extraction

The `get_mdp_functions()` function extracts the core MDP components from a `DiscreteEnv` environment:

| Function | Purpose | Returns |
|----------|---------|---------|
| `get_mdp_functions()` | Extract full MDP model | transition, reward, cost, terminal arrays |
| `get_mdp_functions_partial()` | Extract abstracted MDP model | transition, reward, cost, terminal, abstraction mapping |
| `get_transition_with_info()` | Parse transition tuples | Normalized transition data |

**MDP Extraction Data Flow**
```mermaid
graph LR
    subgraph "Environment"
        ENV["DiscreteEnv"]
        P["env.P (transition dict)"]
        ISD["env.isd (initial state dist)"]
    end
    
    subgraph "Extraction Functions"
        GF["get_mdp_functions()"]
        GP["get_mdp_functions_partial()"]
        GT["get_transition_with_info()"]
    end
    
    subgraph "MDP Arrays"
        T["transition[s,a,s']"]
        R["reward[s,a]"]
        C["cost[s,a]"]
        TERM["terminal[s]"]
        AM["abs_map[abs_s,s]"]
    end
    
    ENV --> P
    ENV --> ISD
    P --> GF
    P --> GP
    GF --> GT
    GP --> GT
    
    GF --> T
    GF --> R
    GF --> C
    GF --> TERM
    
    GP --> T
    GP --> R
    GP --> C
    GP --> TERM
    GP --> AM
```

Sources: [Safe-RL/AlwaysSafe/util/mdp.py:8-22](), [Safe-RL/AlwaysSafe/util/mdp.py:32-71]()

### State Abstraction

The MDP utilities support hierarchical state abstractions through feature selection:

```mermaid
graph TD
    subgraph "Abstraction Process"
        S1["Original State Space"]
        F["Feature Selection"]
        AS["Abstract State Space"]
        AM["Abstraction Mapping"]
    end
    
    subgraph "Functions"
        ABS["abstract(state, features)"]
        ENC["encode(state_features)"]
        GPP["get_mdp_functions_partial()"]
    end
    
    S1 --> F
    F --> GPP
    GPP --> ABS
    ABS --> ENC
    ENC --> AS
    GPP --> AM
    
    AS --> AM
```

The abstraction process maps high-dimensional state spaces to lower-dimensional abstractions by selecting relevant features and computing aggregated transition dynamics.

Sources: [Safe-RL/AlwaysSafe/util/mdp.py:74-91]()

### Monte Carlo Evaluation

The `monte_carlo_evaluation()` function provides policy evaluation through episodic sampling:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `env` | Environment | Target environment |
| `agent` | Agent | Policy to evaluate |
| `horizon` | int | Episode length limit |
| `discount_factor` | float | Reward/cost discounting |
| `number_of_episodes` | int | Sampling episodes |

Sources: [Safe-RL/AlwaysSafe/util/mdp.py:93-124]()

## Training Utilities

The training utilities orchestrate agent learning experiments and provide comprehensive data collection and visualization capabilities.

### Training Pipeline

**Training Execution Flow**
```mermaid
graph TD
    subgraph "Experiment Setup"
        ES["Environment Setup"]
        AS["Agent Setup"]
        SS["Seed Setup"]
    end
    
    subgraph "Training Loop"
        RT["run_training_episodes()"]
        EP["Episode Loop"]
        MCE["Monte Carlo Evaluation"]
        LOG["Logging & Progress"]
    end
    
    subgraph "Data Management"
        SP["save_and_plot()"]
        CSV["CSV Results"]
        PNG["Plot Generation"]
    end
    
    ES --> RT
    AS --> RT
    SS --> RT
    
    RT --> EP
    EP --> MCE
    EP --> LOG
    
    RT --> SP
    SP --> CSV
    SP --> PNG
```

Sources: [Safe-RL/AlwaysSafe/util/training.py:14-24](), [Safe-RL/AlwaysSafe/util/training.py:41-115]()

### Experiment Orchestration

The training utilities support both single and batch experiment execution:

| Function | Purpose | Key Features |
|----------|---------|--------------|
| `train_agent()` | Single agent training | Seed management, evaluation, output |
| `run_training_episodes()` | Core training loop | Progress tracking, periodic evaluation |
| `run_experiment()` | Single experiment wrapper | Environment creation, agent instantiation |
| `run_experiments_batch()` | Batch experiment runner | Parallel execution, multiple seeds/agents |

**Batch Experiment Architecture**
```mermaid
graph LR
    subgraph "Experiment Configuration"
        AGENTS["Agent List"]
        SEEDS["Seed List"]
        ENV["Environment Config"]
    end
    
    subgraph "Batch Execution"
        REB["run_experiments_batch()"]
        POOL["Multiprocessing Pool"]
        RE["run_experiment()"]
    end
    
    subgraph "Individual Experiments"
        TA["train_agent()"]
        RTE["run_training_episodes()"]
        MCE["monte_carlo_evaluation()"]
    end
    
    AGENTS --> REB
    SEEDS --> REB
    ENV --> REB
    
    REB --> POOL
    POOL --> RE
    RE --> TA
    TA --> RTE
    RTE --> MCE
```

Sources: [Safe-RL/AlwaysSafe/util/training.py:118-142]()

### Data Collection and Visualization

The training utilities collect comprehensive metrics during training:

- **Training Metrics**: Returns, costs, episode lengths, failure rates
- **Evaluation Metrics**: Periodic Monte Carlo evaluations for policy assessment
- **Visualization**: Automated plot generation with rolling averages
- **Persistence**: CSV output for post-processing and analysis

Sources: [Safe-RL/AlwaysSafe/util/training.py:27-39](), [Safe-RL/AlwaysSafe/util/training.py:87-104]()

## Gurobi Solver Interface

The Gurobi interface provides robust linear programming solver integration with comprehensive error handling.

### Solver Integration

**Gurobi Interface Architecture**
```mermaid
graph TD
    subgraph "Import Handling"
        TRY["try: import gurobipy"]
        FOUND["GUROBI_FOUND = True"]
        NOTFOUND["GUROBI_FOUND = False"]
    end
    
    subgraph "Solver Function"
        SGL["solve_gurobi_lp()"]
        OPT["model.optimize()"]
        STATUS["Status Check"]
    end
    
    subgraph "Status Handling"
        OPTIMAL["GRB.Status.OPTIMAL"]
        UNBOUNDED["GRB.Status.UNBOUNDED"]
        INFEASIBLE["GRB.Status.INFEASIBLE"]
        INFORUNBD["GRB.Status.INF_OR_UNBD"]
    end
    
    TRY --> FOUND
    TRY --> NOTFOUND
    
    SGL --> OPT
    OPT --> STATUS
    
    STATUS --> OPTIMAL
    STATUS --> UNBOUNDED
    STATUS --> INFEASIBLE
    STATUS --> INFORUNBD
```

Sources: [Safe-RL/AlwaysSafe/util/grb.py:1-6](), [Safe-RL/AlwaysSafe/util/grb.py:8-35]()

### Error Handling and Diagnostics

The Gurobi interface provides comprehensive error handling for optimization failures:

| Status | Action | Diagnostic Output |
|--------|--------|-------------------|
| `OPTIMAL` | Return solved model | Optional objective value logging |
| `UNBOUNDED` | Raise `GurobiError` | Write `model_unbounded.lp` |
| `INFEASIBLE` | Raise `GurobiError` | Write `model_infeasible.lp` and `model.ilp` |
| `INF_OR_UNBD` | Disable presolve and retry | Determine specific status |

The interface includes options for verbose output control and infeasibility analysis through Irreducible Inconsistent Subsystem (IIS) computation.

Sources: [Safe-RL/AlwaysSafe/util/grb.py:13-35]()

## Integration with Framework Components

The utilities integrate closely with the AlwaysSafe framework's core components:

- **Agent Integration**: MDP utilities extract environment models for agent planners, training utilities orchestrate agent learning
- **Planner Integration**: Gurobi interface provides optimization backend for linear programming planners
- **Experiment Integration**: Training utilities coordinate agent-environment interactions and performance evaluation

The utilities serve as the foundation layer that enables the sophisticated safe reinforcement learning algorithms implemented in the agents and planners.

Sources: [Safe-RL/AlwaysSafe/util/training.py:11](), [Safe-RL/AlwaysSafe/util/mdp.py:5]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Safe-RL/AlwaysSafe/tests/__init__.py](Safe-RL/AlwaysSafe/tests/__init__.py)
- [Safe-RL/AlwaysSafe/tests/test_abs_opt_cmdp.py](Safe-RL/AlwaysSafe/tests/test_abs_opt_cmdp.py)
- [Safe-RL/AlwaysSafe/tests/test_lp_agent.py](Safe-RL/AlwaysSafe/tests/test_lp_agent.py)
- [Safe-RL/AlwaysSafe/tests/test_lp_optimistic.py](Safe-RL/AlwaysSafe/tests/test_lp_optimistic.py)
- [Safe-RL/AlwaysSafe/tests/test_lp_optimistic_abs.py](Safe-RL/AlwaysSafe/tests/test_lp_optimistic_abs.py)
- [Safe-RL/AlwaysSafe/tests/test_opt_cmdp.py](Safe-RL/AlwaysSafe/tests/test_opt_cmdp.py)
- [Safe-RL/AlwaysSafe/tests/test_training.py](Safe-RL/AlwaysSafe/tests/test_training.py)

</details>



## Purpose and Scope

The Testing Framework provides comprehensive test coverage for the AlwaysSafe system's core components, including agents, planners, and training utilities. The test suite validates the correctness of safe reinforcement learning algorithms through unit tests that verify expected performance metrics on standardized environments.

For information about the agents and planners being tested, see [Agents](#3.2) and [Planners](#3.3). For details about the training utilities, see [Utilities](#3.5).

## Test Architecture Overview

The testing framework follows a modular structure that mirrors the main codebase architecture, with dedicated test modules for each major component.

### Test Module Organization

```mermaid
graph TD
    subgraph "Testing Framework"
        TestInit["__init__.py<br/>Test Package Root"]
        
        subgraph "Agent Tests"
            TestOptCMDP["test_opt_cmdp.py<br/>OptCMDPAgent Tests"]
            TestAbsOptCMDP["test_abs_opt_cmdp.py<br/>AbsOptCMDPAgent Tests"]
        end
        
        subgraph "Planner Tests"
            TestLP["test_lp_agent.py<br/>LinearProgrammingPlanner Tests"]
            TestLPOpt["test_lp_optimistic.py<br/>OptimisticLinearProgrammingPlanner Tests"]
            TestLPOptAbs["test_lp_optimistic_abs.py<br/>AbsOptimisticLinearProgrammingPlanner Tests"]
        end
        
        subgraph "Utility Tests"
            TestTraining["test_training.py<br/>Training Utilities Tests"]
        end
    end
    
    TestOptCMDP --> TestInit
    TestAbsOptCMDP --> TestInit
    TestLP --> TestInit
    TestLPOpt --> TestInit
    TestLPOptAbs --> TestInit
    TestTraining --> TestInit
```

**Sources:** [Safe-RL/AlwaysSafe/tests/__init__.py:1-1](), [Safe-RL/AlwaysSafe/tests/test_opt_cmdp.py:1-72](), [Safe-RL/AlwaysSafe/tests/test_abs_opt_cmdp.py:1-72](), [Safe-RL/AlwaysSafe/tests/test_lp_agent.py:1-93](), [Safe-RL/AlwaysSafe/tests/test_lp_optimistic.py:1-151](), [Safe-RL/AlwaysSafe/tests/test_lp_optimistic_abs.py:1-219](), [Safe-RL/AlwaysSafe/tests/test_training.py:1-90]()

### Test Environment Integration

```mermaid
graph LR
    subgraph "Test Environments"
        Chain2D["gym_factored:chain2d-v0<br/>2D Chain Environment"]
        CliffWalk["gym_factored:cliff_walking_cost-v0<br/>Cliff Walking with Costs"]
        CMDP["gym_factored:cmdp-v0<br/>Simple CMDP Environment"]
    end
    
    subgraph "Test Classes"
        TestOptCMDPChain["TestOptCMDPChain"]
        TestOptCMDPSimple["TestOptCMDPSimple"]
        TestAbsOptCMDP["TestAbsOptCMDP"]
        TestAbsOptCMDPCMDP["TestAbsOptCMDPCMDP"]
        TestLPAgent["TestLPAgent"]
        TestLPAgentCliff["TestLPAgentCliff"]
    end
    
    Chain2D --> TestOptCMDPChain
    Chain2D --> TestAbsOptCMDP
    Chain2D --> TestLPAgent
    CMDP --> TestOptCMDPSimple
    CMDP --> TestAbsOptCMDPCMDP
    CliffWalk --> TestLPAgentCliff
```

**Sources:** [Safe-RL/AlwaysSafe/tests/test_opt_cmdp.py:25-25](), [Safe-RL/AlwaysSafe/tests/test_abs_opt_cmdp.py:25-25](), [Safe-RL/AlwaysSafe/tests/test_lp_agent.py:25-25](), [Safe-RL/AlwaysSafe/tests/test_lp_optimistic.py:27-27]()

## Agent Testing

### OptCMDPAgent Testing

The `test_opt_cmdp.py` module validates the `OptCMDPAgent` class through comprehensive scenario testing:

| Test Class | Environment | Test Scenarios |
|------------|-------------|----------------|
| `TestOptCMDPChain` | `gym_factored:chain2d-v0` | Horizon testing (0, 1, 2, 3), bounded/unbounded costs |
| `TestOptCMDPSimple` | `gym_factored:cmdp-v0` | Cost constraint validation (0, 3, unbounded) |

The testing uses a standardized `_solve` helper function that:
1. Creates an `OptCMDPAgent` using `OptCMDPAgent.from_discrete_env()`
2. Runs training episodes via `run_training_episodes()`
3. Evaluates performance using `monte_carlo_evaluation()`
4. Returns expected value and cost metrics

**Sources:** [Safe-RL/AlwaysSafe/tests/test_opt_cmdp.py:13-19](), [Safe-RL/AlwaysSafe/tests/test_opt_cmdp.py:22-51](), [Safe-RL/AlwaysSafe/tests/test_opt_cmdp.py:53-72]()

### AbsOptCMDPAgent Testing

The `test_abs_opt_cmdp.py` module tests the abstract optimistic agent with feature-based state abstraction:

```mermaid
graph TD
    AbsOptCMDPTests["AbsOptCMDPAgent Tests"]
    
    subgraph "Test Features"
        Features01["features=[0,1]<br/>2D Feature Abstraction"]
        FeaturesEmpty["features=[]<br/>No Abstraction"]
    end
    
    subgraph "Validation Metrics"
        ExpectedValue["expected_value<br/>Performance Validation"]
        ExpectedCost["expected_cost<br/>Safety Constraint Validation"]
        MonteCarloEval["monte_carlo_evaluation()<br/>Statistical Validation"]
    end
    
    AbsOptCMDPTests --> Features01
    AbsOptCMDPTests --> FeaturesEmpty
    Features01 --> ExpectedValue
    Features01 --> ExpectedCost
    FeaturesEmpty --> ExpectedValue
    FeaturesEmpty --> ExpectedCost
    ExpectedValue --> MonteCarloEval
    ExpectedCost --> MonteCarloEval
```

**Sources:** [Safe-RL/AlwaysSafe/tests/test_abs_opt_cmdp.py:13-19](), [Safe-RL/AlwaysSafe/tests/test_abs_opt_cmdp.py:28-35](), [Safe-RL/AlwaysSafe/tests/test_abs_opt_cmdp.py:59-71]()

## Planner Testing

### LinearProgrammingPlanner Testing

The `test_lp_agent.py` module validates the basic linear programming planner across multiple environments:

| Test Scenario | Expected Value | Expected Cost | Validation |
|---------------|----------------|---------------|------------|
| Horizon 0 | 0 | 0 | Basic functionality |
| Horizon 1 | 4 | 1 | Single-step planning |
| Horizon 2 | 8.25 | 1.75 | Multi-step planning |
| Unbounded (H=3) | 10 | 2 | Optimal performance |
| Bounded (cost=0) | 1 | 0 | Safety constraint |

**Sources:** [Safe-RL/AlwaysSafe/tests/test_lp_agent.py:27-50](), [Safe-RL/AlwaysSafe/tests/test_lp_agent.py:58-77]()

### OptimisticLinearProgrammingPlanner Testing

The `test_lp_optimistic.py` module extends basic planner testing with confidence interval handling:

```mermaid
graph TD
    OptimisticTests["OptimisticLinearProgrammingPlanner Tests"]
    
    subgraph "Confidence Interval Types"
        RewardCI["reward_ci<br/>Reward Uncertainty"]
        CostCI["cost_ci<br/>Cost Uncertainty"]
        TransitionCI["transition_ci<br/>Transition Uncertainty"]
    end
    
    subgraph "Test Validation"
        CIEffects["CI Impact on Policy"]
        SafetyMaintained["Safety Guarantees"]
        PerformanceOptimal["Optimistic Performance"]
    end
    
    OptimisticTests --> RewardCI
    OptimisticTests --> CostCI
    OptimisticTests --> TransitionCI
    RewardCI --> CIEffects
    CostCI --> CIEffects
    TransitionCI --> CIEffects
    CIEffects --> SafetyMaintained
    CIEffects --> PerformanceOptimal
```

Key confidence interval test scenarios:
- `test_reward_ci()`: Validates optimistic reward planning with `reward_ci=0.5`
- `test_cost_ci()`: Tests conservative cost estimation with `cost_ci=0.2`
- `test_transition_ci()`: Verifies transition uncertainty handling with varying CI values

**Sources:** [Safe-RL/AlwaysSafe/tests/test_lp_optimistic.py:103-151](), [Safe-RL/AlwaysSafe/tests/test_lp_optimistic.py:115-126](), [Safe-RL/AlwaysSafe/tests/test_lp_optimistic.py:127-151]()

### AbsOptimisticLinearProgrammingPlanner Testing

The `test_lp_optimistic_abs.py` module combines abstract state spaces with optimistic planning:

| Test Category | Features | Purpose |
|---------------|----------|---------|
| Abstract Chain Tests | `[0, 1]` | 2D feature abstraction |
| Abstract CMDP Tests | `[]` | Full abstraction |
| Confidence Interval Tests | Various | Uncertainty with abstraction |

**Sources:** [Safe-RL/AlwaysSafe/tests/test_lp_optimistic_abs.py:24-53](), [Safe-RL/AlwaysSafe/tests/test_lp_optimistic_abs.py:142-219]()

## Training and Evaluation Testing

### Training Utilities Testing

The `test_training.py` module validates the training infrastructure:

```mermaid
graph TD
    TrainingTests["Training Tests"]
    
    subgraph "Core Functions"
        RunTrainingEpisodes["run_training_episodes()<br/>Episode Execution"]
        MonteCarloEval["monte_carlo_evaluation()<br/>Performance Assessment"]
        TrainAgent["train_agent()<br/>Complete Training Pipeline"]
        SaveAndPlot["save_and_plot()<br/>Results Visualization"]
    end
    
    subgraph "Output Validation"
        CSVFiles["CSV Result Files"]
        PNGPlots["PNG Plot Files"]
        MetricsValidation["Training Metrics"]
    end
    
    TrainingTests --> RunTrainingEpisodes
    TrainingTests --> MonteCarloEval
    TrainingTests --> TrainAgent
    TrainingTests --> SaveAndPlot
    
    RunTrainingEpisodes --> MetricsValidation
    MonteCarloEval --> MetricsValidation
    TrainAgent --> CSVFiles
    TrainAgent --> PNGPlots
    SaveAndPlot --> CSVFiles
    SaveAndPlot --> PNGPlots
```

The training tests validate eight key metrics:
- `training_returns`, `training_costs`, `training_length`, `training_fail`
- `evaluation_returns`, `evaluation_costs`, `evaluation_length`, `evaluation_fail`

**Sources:** [Safe-RL/AlwaysSafe/tests/test_training.py:28-63](), [Safe-RL/AlwaysSafe/tests/test_training.py:70-90]()

### File Output Testing

Training tests verify that the following files are correctly generated:
- `results_42.csv`: Training and evaluation metrics
- `training_returns_42.png`, `training_costs_42.png`: Training performance plots
- `evaluation_returns_42.png`, `evaluation_costs_42.png`: Evaluation performance plots
- Additional plots for length and failure metrics

**Sources:** [Safe-RL/AlwaysSafe/tests/test_training.py:52-63]()

## Test Execution Patterns

### Common Test Structure

All test modules follow a consistent pattern:

1. **Setup**: Use `@classmethod setUpClass(cls)` to initialize environments
2. **Helper Functions**: Define `_solve()` functions for common test operations
3. **Assertions**: Validate performance using `assertAlmostEqual()` with specified precision
4. **Cleanup**: Use `@classmethod tearDownClass(cls)` for resource cleanup

### Performance Considerations

Some computationally expensive tests are marked with `@unittest.skip("skip slow test")` to maintain fast test execution during development.

**Sources:** [Safe-RL/AlwaysSafe/tests/test_lp_optimistic.py:81-82](), [Safe-RL/AlwaysSafe/tests/test_lp_optimistic_abs.py:81-82]()

## Running Tests

The test suite uses Python's standard `unittest` framework. Tests can be executed individually or as a complete suite using standard unittest commands. The framework supports parameterized testing through different environment configurations and cost bounds.

**Sources:** [Safe-RL/AlwaysSafe/tests/test_training.py:1-13](), [Safe-RL/AlwaysSafe/tests/test_opt_cmdp.py:1-12]()

---

# Page: Setup and Dependencies

# Setup and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Safe-RL/AlwaysSafe/.gitignore](Safe-RL/AlwaysSafe/.gitignore)
- [Safe-RL/AlwaysSafe/LICENSE](Safe-RL/AlwaysSafe/LICENSE)
- [Safe-RL/AlwaysSafe/Pipfile](Safe-RL/AlwaysSafe/Pipfile)

</details>



This document covers the installation, configuration, and dependency management for the AlwaysSafe framework. It provides step-by-step instructions for setting up a development environment and managing the Python packages required for safe reinforcement learning experimentation.

For information about the AlwaysSafe framework architecture, see [Architecture Overview](#3.1). For details about running experiments after setup, see [Experiments](#3.4).

## Overview

The AlwaysSafe framework uses Pipenv for dependency management and requires several key packages for linear programming, reinforcement learning environments, and data analysis. The system depends on both standard PyPI packages and a custom gym extension for factored environments.

## Dependency Management Strategy

The AlwaysSafe framework follows a structured approach to dependency management using Pipenv, which provides deterministic builds and virtual environment isolation.

### Dependency Management Flow

```mermaid
graph TD
    A["Pipfile"] --> B["pipenv install"]
    B --> C["Virtual Environment"]
    C --> D["Standard Packages"]
    C --> E["Custom gym-factored"]
    
    D --> F["matplotlib"]
    D --> G["pandas"] 
    D --> H["tqdm"]
    D --> I["gym"]
    D --> J["cvxpy"]
    
    E --> K["Git Repository"]
    K --> L["Editable Install"]
    
    M["Pipfile.lock"] --> B
    N["Development Setup"] --> C
```

Sources: [Safe-RL/AlwaysSafe/Pipfile:1-16]()

## Core Dependencies

The framework requires several categories of dependencies for different aspects of safe reinforcement learning:

| Category | Package | Purpose |
|----------|---------|---------|
| Optimization | `cvxpy` | Linear programming solver interface |
| RL Environment | `gym` | Standard reinforcement learning environments |
| Custom Environment | `gym_factored` | Factored state space environments |
| Visualization | `matplotlib` | Plotting and data visualization |
| Data Analysis | `pandas` | Data manipulation and analysis |
| Progress Tracking | `tqdm` | Progress bars for training loops |

### Package Configuration

The dependency configuration is defined in the Pipfile with specific package sources and installation modes:

```mermaid
graph LR
    A["PyPI Source"] --> B["Standard Packages"]
    C["GitHub Source"] --> D["gym_factored"]
    
    B --> E["matplotlib"]
    B --> F["pandas"]
    B --> G["tqdm"] 
    B --> H["gym"]
    B --> I["cvxpy"]
    
    D --> J["Editable Install"]
    D --> K["Git Integration"]
    
    L["Pipfile"] --> A
    L --> C
```

Sources: [Safe-RL/AlwaysSafe/Pipfile:1-16]()

## Installation Process

### Prerequisites

- Python 3.7 or higher
- Git (for custom dependencies)
- Pipenv package manager

### Setup Steps

1. **Install Pipenv** (if not already installed):
   ```bash
   pip install pipenv
   ```

2. **Navigate to AlwaysSafe directory**:
   ```bash
   cd Safe-RL/AlwaysSafe
   ```

3. **Install dependencies**:
   ```bash
   pipenv install
   ```

4. **Activate virtual environment**:
   ```bash
   pipenv shell
   ```

### Custom Environment Installation

The `gym_factored` package requires special handling as it's installed from a Git repository in editable mode:

```mermaid
graph TD
    A["pipenv install"] --> B["Process Pipfile"]
    B --> C["Standard PyPI Packages"]
    B --> D["Git Dependencies"]
    
    D --> E["Clone gym-factored"]
    E --> F["git://github.com/tdsimao/gym-factored.git"]
    F --> G["Editable Install"]
    G --> H["Local Development"]
    
    C --> I["Package Installation"]
    I --> J["Virtual Environment"]
    H --> J
```

Sources: [Safe-RL/AlwaysSafe/Pipfile:13-15]()

## Development Environment

### Virtual Environment Structure

The AlwaysSafe framework uses Pipenv to create an isolated development environment that prevents dependency conflicts:

```mermaid
graph TD
    A["System Python"] --> B["Pipenv"]
    B --> C["Virtual Environment"]
    C --> D["Project Dependencies"]
    
    D --> E["Core Packages"]
    D --> F["Development Tools"]
    
    G[".venv Directory"] --> C
    H["Pipfile.lock"] --> I["Deterministic Builds"]
    I --> D
    
    J["IDE Configuration"] --> C
    K["Testing Framework"] --> C
```

Sources: [Safe-RL/AlwaysSafe/.gitignore:1-9](), [Safe-RL/AlwaysSafe/Pipfile:1-16]()

### Ignored Files and Directories

The framework maintains a clean repository by ignoring certain development artifacts:

| Pattern | Purpose |
|---------|---------|
| `.venv` | Virtual environment directory |
| `.idea` | IDE configuration files |
| `notebooks/` | Jupyter notebooks for experimentation |
| `results/` | Experimental results and outputs |
| `Pipfile.lock` | Lock file for reproducible builds |
| `__pycache__` | Python bytecode cache |
| `*.pyc` | Compiled Python files |

Sources: [Safe-RL/AlwaysSafe/.gitignore:1-9]()

## Solver Dependencies

The framework's linear programming capabilities depend on optimization solvers that may require additional setup:

### CVXPY Solver Configuration

```mermaid
graph TD
    A["cvxpy Package"] --> B["Solver Interface"]
    B --> C["Default Solvers"]
    B --> D["Optional Solvers"]
    
    C --> E["ECOS"]
    C --> F["SCS"]
    
    D --> G["Gurobi"]
    D --> H["MOSEK"]
    D --> I["CPLEX"]
    
    J["Linear Programming"] --> B
    K["Constraint Satisfaction"] --> B
    L["Optimization Problems"] --> B
```

Sources: [Safe-RL/AlwaysSafe/Pipfile:11]()

## Troubleshooting

### Common Installation Issues

1. **Git Dependency Failures**: Ensure Git is installed and accessible from the command line for the `gym_factored` package installation.

2. **Virtual Environment Conflicts**: If experiencing package conflicts, remove the existing virtual environment:
   ```bash
   pipenv --rm
   pipenv install
   ```

3. **Solver Issues**: CVXPY may require additional solver installations for optimal performance. Check CVXPY documentation for solver-specific setup.

### Development Setup Verification

After installation, verify the setup by checking that key packages are importable:

```python
import gym
import cvxpy
import matplotlib.pyplot as plt
import pandas as pd
import gym_factored
```

## License and Distribution

The AlwaysSafe framework is distributed under the MIT License, providing flexibility for research and development use.

Sources: [Safe-RL/AlwaysSafe/LICENSE:1-22]()

---

# Page: AutomotiveSafeRL

# AutomotiveSafeRL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Safe-RL/AutomotiveSafeRL/.gitignore](Safe-RL/AutomotiveSafeRL/.gitignore)
- [Safe-RL/AutomotiveSafeRL/Project.toml](Safe-RL/AutomotiveSafeRL/Project.toml)

</details>



## Purpose and Scope

AutomotiveSafeRL is a Julia-based automotive safe reinforcement learning system that implements Partially Observable Markov Decision Process (POMDP) frameworks for autonomous driving scenarios. This system specializes in applying safe reinforcement learning techniques to automotive domains, leveraging sophisticated sensor models, driving behavior models, and belief state management for safe autonomous vehicle decision-making.

This document covers the architecture, components, and integration of the AutomotiveSafeRL system within the broader Safe-RL repository. For general safe RL algorithms and theoretical foundations, see the [AlwaysSafe Framework](#3). For comprehensive safe RL research resources, see the [Safe RL Knowledge Base](#2).

## System Architecture

AutomotiveSafeRL implements a layered POMDP-based architecture specifically designed for automotive applications. The system integrates multiple Julia packages to create a comprehensive safe reinforcement learning platform for autonomous driving.

### High-Level Architecture

```mermaid
graph TD
    subgraph "AutomotiveSafeRL System"
        A["AutomotiveSafeRL Package"]
        
        subgraph "POMDP Framework Layer"
            B["POMDPs"]
            C["POMDPPolicies"] 
            D["POMDPSimulators"]
            E["POMDPModelTools"]
            F["BeliefUpdaters"]
        end
        
        subgraph "Automotive Domain Layer"
            G["AutomotivePOMDPs"]
            H["AutomotiveDrivingModels"]
            I["AutomotiveSensors"]
            J["AutoViz"]
            K["PedCar"]
        end
        
        subgraph "RL Algorithm Layer"
            L["DeepQLearning"]
            M["DiscreteValueIteration"]
            N["LocalApproximationValueIteration"]
            O["Flux"]
        end
        
        subgraph "Utility Layer"
            P["DataFrames"]
            Q["CSV"]
            R["JLD2"]
            S["BSON"]
            T["GridInterpolations"]
        end
    end
    
    A --> B
    A --> G
    A --> L
    
    B --> C
    B --> D
    B --> E
    B --> F
    
    G --> H
    G --> I
    G --> J
    G --> K
    
    L --> M
    L --> N
    L --> O
    
    A --> P
    A --> Q
    A --> R
    A --> S
    A --> T
```

Sources: [Safe-RL/AutomotiveSafeRL/Project.toml:5-38]()

### POMDP-Based Safe RL Pipeline

```mermaid
graph LR
    subgraph "Environment"
        A["AutomotivePOMDPs<br/>Driving Scenarios"]
        B["AutomotiveSensors<br/>Perception Models"]
        C["AutomotiveDrivingModels<br/>Vehicle Dynamics"]
    end
    
    subgraph "Agent"
        D["DeepQLearning<br/>Policy Learning"]
        E["BeliefUpdaters<br/>State Estimation"]
        F["POMDPPolicies<br/>Action Selection"]
    end
    
    subgraph "Planning"
        G["DiscreteValueIteration<br/>Exact Solutions"]
        H["LocalApproximationValueIteration<br/>Approximate Solutions"]
    end
    
    subgraph "Simulation & Analysis"
        I["POMDPSimulators<br/>Episode Execution"]
        J["AutoViz<br/>Visualization"]
        K["Data Storage<br/>JLD2/BSON/CSV"]
    end
    
    A --> E
    B --> E
    C --> A
    
    E --> D
    E --> F
    
    D --> G
    D --> H
    
    F --> I
    G --> F
    H --> F
    
    I --> J
    I --> K
```

Sources: [Safe-RL/AutomotiveSafeRL/Project.toml:8-37]()

## POMDP Framework Components

The system builds upon Julia's POMDP.jl ecosystem to create automotive-specific partially observable environments where safe decision-making is critical due to sensor limitations and dynamic traffic scenarios.

### Core POMDP Components

| Component | Package | Purpose |
|-----------|---------|---------|
| Environment Definition | `AutomotivePOMDPs` | Defines driving scenarios as POMDPs with state spaces, action spaces, and transition models |
| Observation Models | `AutomotiveSensors` | Implements realistic sensor models (lidar, radar, camera) with noise and occlusion |
| Dynamics Models | `AutomotiveDrivingModels` | Vehicle kinematics, driver behavior models, and traffic flow |
| Belief State Management | `BeliefUpdaters` | Maintains probabilistic beliefs about hidden state variables |
| Policy Representation | `POMDPPolicies` | Stores and executes learned or computed policies |
| Simulation Engine | `POMDPSimulators` | Executes episodes and collects interaction data |

Sources: [Safe-RL/AutomotiveSafeRL/Project.toml:9-10,12,25-28]()

### Reinforcement Learning Integration

```mermaid
graph TD
    subgraph "Policy Learning Methods"
        A["DeepQLearning<br/>Neural Network Policies"]
        B["DiscreteValueIteration<br/>Tabular Solutions"]
        C["LocalApproximationValueIteration<br/>Function Approximation"]
    end
    
    subgraph "State Representation"
        D["Continuous States<br/>Vehicle Positions/Velocities"]
        E["Discrete Abstractions<br/>Grid-based Approximations"]
        F["Belief States<br/>Probability Distributions"]
    end
    
    subgraph "Safety Mechanisms"
        G["Constraint Satisfaction<br/>Traffic Rules"]
        H["Risk Assessment<br/>Collision Avoidance"]
        I["Uncertainty Quantification<br/>Sensor Reliability"]
    end
    
    A --> D
    A --> F
    B --> E
    C --> D
    C --> E
    
    D --> G
    E --> G
    F --> H
    F --> I
    
    G --> H
    H --> I
```

Sources: [Safe-RL/AutomotiveSafeRL/Project.toml:16-17,24]()

## Automotive Domain Modeling

The system provides comprehensive modeling of automotive environments through specialized Julia packages that handle the complexities of real-world driving scenarios.

### Vehicle and Environment Models

The `AutomotiveDrivingModels` package provides the foundational models for vehicle dynamics, driver behavior, and traffic scenarios. These models serve as the basis for POMDP environment definitions where safe reinforcement learning policies must navigate complex, multi-agent environments.

The `PedCar` package extends this with pedestrian-vehicle interaction models, crucial for urban driving scenarios where safety constraints are paramount.

### Sensor and Perception Pipeline

The `AutomotiveSensors` package implements realistic sensor models that introduce the partial observability that makes these automotive scenarios challenging:

- **Lidar Models**: Range-based sensing with occlusion and noise
- **Radar Models**: Doppler-based velocity sensing with limited resolution  
- **Camera Models**: Vision-based detection with weather and lighting effects

These sensor models feed into the `BeliefUpdaters` to maintain probabilistic estimates of the true world state.

### Visualization and Analysis

The `AutoViz` package provides specialized visualization for automotive scenarios, enabling:
- Real-time rendering of driving scenarios
- Policy behavior analysis
- Safety violation detection and analysis

Sources: [Safe-RL/AutomotiveSafeRL/Project.toml:8-10,30]()

## Data Management and Serialization

The system includes comprehensive data management capabilities for experiment tracking and model persistence:

### Supported Data Formats

| Format | Package | Use Case |
|--------|---------|----------|
| `.jld2` | `JLD2` | Native Julia object serialization |
| `.bson` | `BSON` | Lightweight binary serialization |
| `.csv` | `CSV` | Tabular data export for analysis |
| `.webm` | N/A | Video recordings of driving episodes |

The `.gitignore` configuration excludes these data files from version control, indicating active use in experimentation and data collection.

Sources: [Safe-RL/AutomotiveSafeRL/Project.toml:11,13,23](), [Safe-RL/AutomotiveSafeRL/.gitignore:1-11]()

## Integration with Safe RL Pipeline

AutomotiveSafeRL represents a domain-specific application of safe reinforcement learning principles, implementing the complete pipeline from problem formulation through policy deployment:

### Safe RL Implementation Flow

```mermaid
sequenceDiagram
    participant E as "AutomotivePOMDPs<br/>Environment"
    participant S as "AutomotiveSensors<br/>Perception"
    participant B as "BeliefUpdaters<br/>State Estimation"  
    participant A as "DeepQLearning<br/>Agent"
    participant P as "POMDPPolicies<br/>Policy"
    participant Sim as "POMDPSimulators<br/>Execution"
    
    Note over E,Sim: Episode Initialization
    E->>S: "True world state"
    S->>B: "Noisy observations"
    B->>A: "Belief state estimate"
    
    Note over E,Sim: Action Selection Loop
    loop For each timestep
        A->>P: "Query policy with belief"
        P->>A: "Safe action (constraint-aware)"
        A->>E: "Execute action"
        E->>S: "New world state"
        S->>B: "New observations"
        B->>B: "Update belief state"
        B->>A: "Updated belief"
        
        alt Safety constraint violated
            A->>A: "Log safety violation"
            A->>P: "Update safety parameters"
        end
    end
    
    Note over E,Sim: Episode Termination
    Sim->>E: "Episode complete"
    E->>A: "Final rewards/costs"
    A->>A: "Policy update with safety constraints"
```

Sources: [Safe-RL/AutomotiveSafeRL/Project.toml:9-10,12,16,26-27]()

## Dependencies and Setup

The system requires a substantial Julia package ecosystem focused on POMDPs, automotive modeling, and reinforcement learning. The complete dependency list is managed through the `Project.toml` file, which defines both direct dependencies and their version constraints.

### Key Dependency Categories

- **POMDP Framework**: Core POMDP functionality and algorithms
- **Automotive Domain**: Specialized packages for vehicle modeling and simulation  
- **Machine Learning**: Deep learning and reinforcement learning implementations
- **Visualization**: Automotive-specific rendering and analysis tools
- **Data Management**: Serialization, CSV handling, and data structures

The package is configured with a specific UUID (`b9f89980-1857-11ea-0e00-456d252cee43`) and references the original repository by MaximeBouton, indicating this is a research-focused implementation with academic origins.

Sources: [Safe-RL/AutomotiveSafeRL/Project.toml:1-3]()
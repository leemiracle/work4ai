<!-- source: DeepWiki mcp.deepwiki.com · repo rosewang2008/gym-cooking · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The `gym-cooking` repository provides a multi-agent reinforcement learning environment inspired by the game Overcooked, designed for studying collaborative behavior between agents. This environment focuses on modeling Theory of Mind capabilities where agents can infer the intentions of other agents through Bayesian inference, enabling sophisticated coordination without explicit communication.

For installation instructions and setup, see [Installation & Setup](#2). For details on specific components like the Bayesian Delegation system, see [Bayesian Delegation System](#3.2).

## System Purpose

`gym-cooking` implements a customizable environment where multiple agents collaborate to complete cooking recipes. The primary contribution is the Bayesian Delegation framework, which enables agents to:
- Infer other agents' intentions through inverse planning
- Coordinate high-level task allocation dynamically  
- Adapt to others' behavior in real-time
- Handle collaboration with unknown agent types (ad-hoc teamwork)

The environment serves as a platform for studying multi-agent collaboration, social learning, and theory of mind in artificial agents.

Sources: [README.md:15-23]()

## Core Architecture

The system architecture centers around the `OvercookedEnvironment` class that manages several specialized components:

```mermaid
graph TD
    A["main.py"] --> B["OvercookedEnvironment"]
    B --> C["Recipe Planning"]
    B --> D["Delegation Planning"]
    B --> E["Navigation Planning"]
    B --> F["World Management"]
    B --> G["Agent Management"]
    B --> H["Game Visualization"]
    
    C --> C1["STRIPSWorld"]
    C --> C2["Recipe Definitions"]
    
    D --> D1["BayesianDelegator"]
    D --> D2["Other Delegation Models"]
    
    F --> F1["World State"]
    F --> F2["Level Layouts"]
    
    G --> G1["SimAgents"]
    
    H --> H1["Game/GameImage"]
    H --> H2["Graphical Assets"]
```

The system operates by:
1. Loading a level configuration and recipe definition
2. Initializing the environment state with world objects and agents
3. Using recipe planning to decompose goals into subtasks
4. Employing delegation planning to assign subtasks to agents
5. Executing navigation planning for agent movements
6. Visualizing the environment state through the pygame interface

Sources: [README.md:15-23](), [README.md:52-56]()

## Available Agent Models

The environment implements several agent modeling approaches, with Bayesian Delegation being the primary focus:

```mermaid
graph LR
    A["OvercookedEnvironment"] --> B["Agent Models"]
    
    B --> C["bd: Bayesian Delegation"]
    B --> D["up: Uniform Priors"]
    B --> E["dc: Divide & Conquer"]
    B --> F["fb: Fixed Beliefs"]
    B --> G["greedy: Greedy"]
    
    C --> H["Theory of Mind"]
    C --> I["Task Inference"]
    
    subgraph "Task Execution"
      J["Recipe Planning"]
      K["Navigation Planning"]
    end
    
    C --> Task_Execution
    D --> Task_Execution
    E --> Task_Execution
    F --> Task_Execution
    G --> Task_Execution
```

The agent models differ in how they approach task allocation:
- **Bayesian Delegation (bd)**: Uses inverse planning to infer other agents' intentions
- **Uniform Priors (up)**: Assigns equal probability to all possible agent intentions
- **Divide & Conquer (dc)**: Statically divides subtasks among agents
- **Fixed Beliefs (fb)**: Uses predetermined beliefs about other agents
- **Greedy**: Selects the nearest available subtask

Sources: [README.md:65-76]()

## Environment Configuration and Workflow

The environment supports various configuration options and can be used in both automated experiments and manual control modes:

```mermaid
flowchart TD
    A["main.py Command Line Arguments"] --> B["Environment Configuration"]
    B --> C["Level Selection"]
    B --> D["Number of Agents (1-4)"]
    B --> E["Agent Model Selection"]
    
    F["Level Files"] --> G["Environment Layout"]
    F --> H["Recipe Definition"]
    F --> I["Agent Starting Positions"]
    
    J["Environment Initialization"] --> K["Game Loop"]
    K --> L["Agent Actions"]
    L --> M["Environment Updates"]
    M --> N["Observations/Rewards"]
    N --> K
    
    O["Visualization"] --> P["Image Observations"]
    O --> Q["Recording (--record flag)"]
    
    R["Manual Control (--play flag)"] --> S["Arrow Key Movement"]
    R --> T["Agent Switching (1,2,3,4 keys)"]
```

The workflow typically involves:
1. Configuring the environment through command line arguments
2. Initializing agents with specified models
3. Running the environment step by step, with agents selecting actions
4. Collecting results and visualization data

The environment can be run in different modes:
- **Experiment mode**: Automated agent interaction (`python main.py --num-agents 2 --level partial-divider_salad --model1 bd --model2 bd`)
- **Manual mode**: Human-controlled agents (`python main.py --num-agents 2 --level open-divider_salad --play`)
- **Recording mode**: Saves observation images (`--record` flag)

Sources: [README.md:63-95]()

## Environment Data Flow

The following diagram illustrates how data flows through the system during operation:

```mermaid
flowchart TD
    A["main.py"] --> B["OvercookedEnvironment"]
    
    B --> C{"Environment State"}
    C --> D["World"]
    C --> E["Agents"]
    C --> F["Recipes"]
    
    G["Agent Actions"] --> B
    B --> H["Process Actions"]
    H --> I["Update World State"]
    I --> J["Generate Observations"]
    
    K["Recipe Planner"] --> L["Subtasks"]
    L --> M["Task Assignment"]
    M --> N["Agent Policies"]
    N --> G
    
    O["Game Visualization"] --> P["Image Observations"]
    P --> Q["info['image_obs']"]
```

Key data entities include:
- Environment state containing world objects, agent positions, and recipe progress
- Agent actions determining movement and interactions with objects
- Subtasks generated by the recipe planner
- Image observations rendered by the visualization system

Sources: [README.md:84]()

## Available Environments and Recipes

The environment includes various layouts and recipe types to test different collaboration scenarios:

| Layout Type | Description | Available Recipes |
|-------------|-------------|-------------------|
| Open divider | Fully open space | Salad, Tomato-Lettuce, Full Salad |
| Partial divider | Space with partial barriers | Salad, Tomato-Lettuce, Full Salad |
| Full divider | Space with significant barriers | Salad, Tomato-Lettuce, Full Salad |

Each recipe requires different sequences of actions:
- **Salad**: Requires lettuce to be chopped
- **Tomato-Lettuce**: Requires both tomato and lettuce to be chopped and combined
- **Full Salad**: Requires tomato, lettuce, and onion to be chopped and combined

These environments create varying levels of task interdependence and collaboration requirements.

Sources: [README.md:12](), [README.md:17-20]()

## Usage and Evaluation

The environment can be used to:
1. Evaluate different agent models in self-play or ad-hoc collaboration scenarios
2. Study emergent division of labor in multi-agent systems
3. Test new coordination algorithms against baseline approaches
4. Generate visualizations and metrics for analysis

Performance is typically measured by:
- Steps to completion
- Task completion rate
- Efficiency of collaboration

For details on running experiments and producing evaluations, see [Running Experiments](#4.2) and [Visualization Tools](#4.3).

Sources: [README.md:98-122]()

---


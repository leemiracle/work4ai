# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [2 - Overview of this book.pdf](2 - Overview of this book.pdf)
- [Book-all-in-one.pdf](Book-all-in-one.pdf)
- [Readme.md](Readme.md)
- [Readme_Images/BookCoverSpringer.png](Readme_Images/BookCoverSpringer.png)
- [Readme_Images/BookMap.png](Readme_Images/BookMap.png)

</details>



The **Mathematical Foundation of Reinforcement Learning** repository serves as a comprehensive resource for understanding the mathematical principles behind reinforcement learning (RL) algorithms. This repository contains the complete text of the book "Mathematical Foundations of Reinforcement Learning" by Shiyu Zhao [Readme.md:51-56](), along with lecture slides and companion code implementations in Python and MATLAB [Readme.md:63-120]().

The primary goal of the repository is to provide a **mathematical but friendly** introduction to RL, ensuring that readers not only know how to implement an algorithm but also understand the theoretical justification for why it works [Readme.md:12-14]().

Sources: [Readme.md:12-14](), [Readme.md:51-56](), [Readme.md:63-120]()

## Purpose and Structure

The repository is structured to support a progressive learning path, starting from basic mathematical foundations and building up to advanced algorithms. The content is divided into ten chapters that are highly correlated, moving from basic tools to complex algorithms [Readme.md:28-30]().

1.  **Theoretical Framework**: A 10-chapter progression from Markov Decision Processes (MDPs) to Actor-Critic methods [Readme.md:68-120]().
2.  **Lecture Materials**: Two sets of slides—`slidesContinuouslyUpdated` for the latest content and `slidesForMyLectureVideos` synchronized with the author's YouTube/Bilibili series [Readme.md:63-66]().
3.  **Code Implementations**: Practical demonstrations of algorithms using a "Grid World" task as a universal benchmark [Readme.md:18-19]().

For more detailed information about the goals and intended audience, see [Purpose and Scope](#1.1).

### Mapping Natural Language Concepts to Code Entities

The following diagram bridges the theoretical concepts discussed in the book with the specific file structures and entry points found in the repository.

```mermaid
graph TD
    subgraph "Natural Language Space (Theory)"
        Theory["Mathematical Foundations"]
        MDP["Markov Decision Processes"]
        ValueMethods["Value-Based Learning"]
        PolicyMethods["Policy-Based Learning"]
    end

    subgraph "Code Entity Space (Implementation)"
        Env["src/grid_world.py"]
        PythonEntry["src/main.py"]
        MatlabEntry["MATLAB/main_example.m"]
        Config["src/arguments.py"]
    end

    Theory -- "Illustrated by" --> Env
    MDP -- "Configured in" --> Config
    ValueMethods -- "Implemented in" --> PythonEntry
    ValueMethods -- "Implemented in" --> MatlabEntry
    PolicyMethods -- "Implemented in" --> PythonEntry

    [src/grid_world.py]:::code
    [src/main.py]:::code
    [MATLAB/main_example.m]:::code
    [src/arguments.py]:::code

    classDef code font-family:monospace, font-weight:bold;
```

Sources: [Readme.md:18-19](), [Readme.md:28-30](), [Book-all-in-one.pdf:39-40]()

## Learning Path Progression

The repository follows a strict logical progression. Each chapter builds upon the preceding one to establish a solid mathematical foundation [Readme.md:22-23]().

| Part | Focus | Chapters | Key Concepts |
| :--- | :--- | :--- | :--- |
| **Part 1: Basic Tools** | Foundations | 1 - 3 | MDP, Bellman Equation, Bellman Optimality [Book-all-in-one.pdf:25-250]() |
| **Part 2: Algorithms** | Solutions | 4 - 10 | Dynamic Programming, Monte Carlo, TD Learning, Policy Gradients [Book-all-in-one.pdf:251-385]() |

```mermaid
graph LR
    subgraph "Mathematical Progression"
        direction LR
        L1["Basic Concepts"] --> L2["Bellman Equation"]
        L2 --> L3["Bellman Optimality"]
        L3 --> L4["Value/Policy Iteration"]
        L4 --> L5["Monte Carlo"]
        L5 --> L7["Temporal Difference"]
        L7 --> L9["Policy Gradient"]
        L9 --> L10["Actor-Critic"]
    end
```

Sources: [Readme.md:22-23](), [Readme.md:28-30](), [Book-all-in-one.pdf:25-385]()

## Repository Structure and Navigation

The repository is organized to facilitate quick access to specific learning materials, whether they are PDFs, slides, or source code.

*   **Book Files**: Full PDF versions and individual chapter summaries [Book-all-in-one.pdf:1-20]().
*   **Lecture Slides**: Located in dedicated directories for both current updates and video-synced versions [Readme.md:1-5]().
*   **Codebase**: 
    *   `src/`: Contains the Python implementation of the Grid World and various RL algorithms.
    *   `MATLAB/`: Contains the MATLAB implementation for users in engineering disciplines.

For a detailed walkthrough of the file system, see [Repository Structure and Navigation](#1.2).

### Implementation Architecture

This diagram maps the internal logic of the Python implementation to the mathematical components defined in the book.

```mermaid
graph TD
    subgraph "src/ (Python Implementation)"
        Main["main.py (Execution)"]
        Grid["grid_world.py (Environment)"]
        Args["arguments.py (Hyperparameters)"]
    end

    subgraph "Mathematical Components"
        State["State Space (S)"]
        Action["Action Space (A)"]
        Reward["Reward Function (R)"]
        Policy["Policy (pi)"]
    end

    Grid -- "defines" --> State
    Grid -- "defines" --> Action
    Grid -- "calculates" --> Reward
    Main -- "optimizes" --> Policy
    Args -- "sets" --> Reward

    [src/grid_world.py]:::code
    [src/main.py]:::code
    [src/arguments.py]:::code
    
    classDef code font-family:monospace, font-weight:bold;
```

Sources: [Readme.md:18-19](), [Book-all-in-one.pdf:39-60]()

## How to Use This Repository

To maximize the learning outcome, it is recommended to combine the materials as follows:

1.  **Read the Book/Slides**: Start with the mathematical derivation in the book chapters or the corresponding lecture slides [Readme.md:12-14]().
2.  **Watch the Videos**: Use the English or Chinese lecture videos for a step-by-step walkthrough of the complex proofs [Readme.md:63-66]().
3.  **Run the Code**: Execute the scripts in the `src/` directory to see how algorithms like Q-learning or Policy Iteration behave in the Grid World [Readme.md:18-19]().
4.  **Consult the Appendix**: Use the mathematical appendix for refresher material on probability theory and linear algebra [Readme.md:39-40]().

Sources: [Readme.md:12-14](), [Readme.md:39-40](), [Readme.md:63-66]()

---

# Page: Purpose and Scope

# Purpose and Scope

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [2 - Overview of this book.pdf](2 - Overview of this book.pdf)
- [2 - Preface.pdf](2 - Preface.pdf)
- [Readme.md](Readme.md)
- [Readme_Images/BookCoverChinese.png](Readme_Images/BookCoverChinese.png)
- [Readme_Images/BookCoverSpringer.png](Readme_Images/BookCoverSpringer.png)
- [Readme_Images/review1.jpg](Readme_Images/review1.jpg)
- [Readme_Images/review2.jpg](Readme_Images/review2.jpg)

</details>



## Introduction

The "Mathematical Foundation of Reinforcement Learning" repository provides a **mathematical but friendly** introduction to the fundamental concepts, basic problems, and classic algorithms in reinforcement learning (RL) [Readme.md:10-12](). It bridges the gap between abstract mathematical theory and concrete code implementation, ensuring that readers not only understand the procedure of an algorithm but also the underlying principles of why it was designed and why it works effectively [Readme.md:14-14]().

## Core Purpose

The repository is designed to support a comprehensive learning experience through several integrated components:

1.  **Theoretical Rigor**: A mathematical point of view where the depth of mathematics is carefully controlled to be adequate for senior undergraduate and graduate students [Readme.md:14-16](), [Readme.md:35-35]().
2.  **Illustrative Examples**: All concepts and algorithms are demonstrated using a standardized **Grid World** task, which serves as a universal benchmark for illustrating concepts like state values and optimal policies [Readme.md:18-18]().
3.  **Coherent Organization**: The content is structured such that each chapter builds upon the preceding one, laying a necessary foundation for subsequent topics [Readme.md:22-23]().
4.  **Multi-Modal Learning**: Integration of a formal textbook (published by Springer 2025), lecture slides, and high-quality video lectures in both English and Chinese [Readme.md:24-64]().

Sources: [Readme.md:10-23](), [Readme.md:35-35](), [Readme.md:58-64]()

## Content Scope and Relationship

The materials are classified into two main parts: **Basic Tools** (Chapters 1-3) and **Algorithms** (Chapters 4-10) [Readme.md:28-30]().

### Mathematical Progression and Code Mapping

The following diagram illustrates how the mathematical progression in the book chapters maps to specific code entities and implementation concepts within the repository.

#### Natural Language to Code Entity Space
```mermaid
graph TD
    subgraph "Book Chapters (Mathematical Space)"
        CH1["Ch 1: Basic Concepts (MDP)"]
        CH2["Ch 2: Bellman Equation"]
        CH3["Ch 3: Bellman Optimality"]
        CH4["Ch 4: Value/Policy Iteration"]
        CH7["Ch 7: TD Learning"]
    end

    subgraph "Code Entity Space (Python/MATLAB)"
        GridWorld["src/grid_world.py: GridWorld Class"]
        StepFn["step() / _get_next_state()"]
        RewardFn["_get_reward()"]
        Policy["stochastic_policy.m"]
        ValueMap["figure_plot.m: Value Visualization"]
    end

    CH1 --> GridWorld
    CH1 --> StepFn
    CH1 --> RewardFn
    CH2 --> ValueMap
    CH3 --> ValueMap
    CH4 --> Policy
    CH7 --> StepFn

    subgraph "System Dynamics"
        S["State Space (S)"]
        A["Action Space (A)"]
        P["Transition Prob (P)"]
        R["Reward (R)"]
    end

    GridWorld --- S
    GridWorld --- A
    StepFn --- P
    RewardFn --- R
```
Sources: [Readme.md:26-30](), [Readme.md:68-75](), [Readme.md:18-18]()

## Implementation Environments

The repository provides parallel implementations in Python and MATLAB to cater to different technical backgrounds while maintaining mathematical consistency.

| Component | Python Entity | MATLAB Entity | Purpose |
| :--- | :--- | :--- | :--- |
| **Environment** | `GridWorld` class in `src/grid_world.py` | `main_example.m` logic | Defines the state space, actions, and dynamics [Readme.md:18-18](). |
| **Visualization** | `matplotlib` based rendering | `figure_plot.m` | Visualizes state values and optimal policies [Readme.md:72-77](). |
| **Execution** | `src/grid_world.py` (main block) | `main_example.m` | Entry point for running simulations. |
| **Configuration** | `arguments.py` | Script variables | Sets grid size, reward values, and gamma [Readme.md:39-40](). |

### Data Flow: Theory to Implementation

The diagram below shows the flow of data from the mathematical definition of an MDP into the functional blocks of the code.

#### System Data Flow Diagram
```mermaid
graph LR
    subgraph "Mathematical Definition"
        Gamma["Gamma (Discount Factor)"]
        MDP["MDP Tuple (S, A, P, R)"]
    end

    subgraph "Code Implementation (Python)"
        Args["arguments.py: get_args()"]
        Init["grid_world.py: GridWorld.__init__()"]
        Step["grid_world.py: GridWorld.step()"]
    end

    Gamma --> Args
    MDP --> Init
    Init --> Step
    Args --> Init

    subgraph "Output Space"
        Plot["figure_plot.m / Matplotlib"]
        Traj["Trajectory / Policy"]
    end

    Step --> Traj
    Traj --> Plot
```
Sources: [Readme.md:18-20](), [Readme.md:28-30](), [Readme.md:74-75]()

## Intended Audience

The materials are designed for a broad technical audience [Readme.md:33-35]():
*   **Senior Undergraduates & Graduate Students**: As a primary textbook or course material for learning RL from scratch [Readme.md:44-46]().
*   **Researchers & Practitioners**: To deepen understanding of the mathematical "why" behind popular algorithms [Readme.md:37-38]().
*   **Instructors**: Leveraging the provided LaTeX/Beamer source code for slides and grid-world examples for classroom teaching [Readme.md:1-3]().

### Prerequisites
*   **Probability Theory**: Essential for understanding stochastic transitions, rewards, and expectations [Readme.md:39-40](), [Readme.md:70-70]().
*   **Linear Algebra**: Required for matrix-vector forms of Bellman equations and their solutions [Readme.md:39-40](), [Readme.md:74-74]().
*   **Programming**: Basic proficiency in Python or MATLAB to execute and modify the examples.

## How to Use These Materials

1.  **Sequential Study**: It is highly recommended to study the chapters in order (1 through 10), as the content is highly correlated and sequential [Readme.md:28-29]().
2.  **Integrated Learning**: Combine reading the book with watching the corresponding [English](https://youtube.com/playlist?list=PLEhdbSEZZbDaFWPX4gehhwB9vJZJ1DNm8) or [Chinese](https://space.bilibili.com/2044042934) lecture videos [Readme.md:61-64]().
3.  **Active Implementation**: Run the `GridWorld` code provided in the repository to visualize the concepts discussed in Chapters 1-4, such as value iteration and policy iteration [Readme.md:80-81]().
4.  **Selective Depth**: Readers can focus on core ideas or dive into the mathematical details presented in gray boxes within the book for a deeper understanding [Readme.md:16-17]().

Sources: [Readme.md:16-17](), [Readme.md:28-29](), [Readme.md:61-64](), [Readme.md:80-81]()

---

# Page: Repository Structure and Navigation

# Repository Structure and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [1 - Table of contents.pdf](1 - Table of contents.pdf)
- [Book-all-in-one.pdf](Book-all-in-one.pdf)
- [Code for grid world/README.md](Code for grid world/README.md)
- [Lecture slides/Readme.md](Lecture slides/Readme.md)
- [Readme.md](Readme.md)

</details>



This page provides a technical overview of the layout and organizational structure of the `Mathematical Foundation of Reinforcement Learning` repository. The repository is designed as a multi-modal educational resource, integrating theoretical text (PDFs), instructional media (slides), and functional implementations (Python and MATLAB) [Readme.md:1-23]().

## High-Level Repository Layout

The repository is organized into three primary categories: academic materials, source code for the Grid World environment, and supplemental references.

### 1. Academic Materials
*   **Book Chapters**: PDF versions of the book content, such as `3 - Chapter 8 Value Function Methods.pdf` [3 - Chapter 8 Value Function Methods.pdf:1-45]() and `4 - Appendix.pdf` [4 - Appendix.pdf:1-42](). The book is divided into two parts: basic tools and algorithms [Readme.md:26-31]().
*   **Lecture Slides**: Located in the `Lecture slides/` directory, these are divided into two distinct sets [Lecture slides/Readme.md:1-5]():
    *   `slidesForMyLectureVideos/`: The static versions used in the recorded video series [Lecture slides/Readme.md:3-4]().
    *   `slidesContinuouslyUpdated/`: The most current versions featuring typo corrections and content adjustments [Lecture slides/Readme.md:5-6]().

### 2. Implementation Workspace
*   **Grid World Environment**: Located in `Code for grid world/`, providing a standardized benchmark for testing RL algorithms [Code for grid world/README.md:1-5]().
    *   **Python Version**: Implementation utilizing `numpy` and `matplotlib` [Code for grid world/README.md:15-19]().
    *   **MATLAB Version**: Implementation for MATLAB R2020a or later [Code for grid world/README.md:145-149]().

### 3. Supplemental Resources
*   **Errata**: `5 - Errata for the Springer version.pdf` contains corrections for the printed Springer Press edition [5 - Errata for the Springer version.pdf:1-20]().
*   **Images**: Supporting graphics for the documentation are stored in `Readme_Images/` [Readme.md:24-30]().

**Sources:** [Readme.md:1-30](), [Lecture slides/Readme.md:1-11](), [Code for grid world/README.md:1-150]().

---

## Data Flow and Execution Logic

The repository provides a structured path from theoretical learning to code execution. The primary entry point for software experimentation is the Python Grid World implementation.

### Python Implementation Architecture
The Python environment is structured to separate configuration from core logic. Users interact with the environment via `example_grid_world.py`, which instantiates the `GridWorld` class [Code for grid world/README.md:87-94]().

**System Entity Relationship (Python)**
The following diagram bridges the conceptual RL components to their specific code entities in the `Code for grid world/` directory.

Title: Python Grid World Data Flow
```mermaid
graph TD
    subgraph "ConfigurationSpace"
        ARGS["arguments.py"]
    end

    subgraph "ExecutionSpace"
        ENTRY["example_grid_world.py"]
    end

    subgraph "CoreLogic"
        GW["class_GridWorld"]
        RENDER["GridWorld.render()"]
        STEP["GridWorld.step()"]
        VAL["GridWorld.add_state_values()"]
    end

    ARGS -- "defines_env-size_target-state" --> ENTRY
    ENTRY -- "instantiates" --> GW
    ENTRY -- "calls" --> STEP
    ENTRY -- "calls" --> VAL
    STEP -- "updates_state_reward" --> GW
    GW -- "visualizes_via_patches.FancyArrow" --> RENDER
```
**Sources:** [Code for grid world/README.md:51-102](), [Code for grid world/README.md:115-120](), [Code for grid world/README.md:129-132]().

### MATLAB Implementation Architecture
The MATLAB version provides a procedural approach to the same environment, focused on visualization and trajectory plotting.

**System Entity Relationship (MATLAB)**
Title: MATLAB Grid World Component Mapping
```mermaid
graph LR
    subgraph "EntryPoint"
        MAIN["main.m"]
    end

    subgraph "VisualizationUtilities"
        PLOT["figure_plot.m"]
        ARROW["drawPolicyArrow()"]
    end

    subgraph "OutputFigures"
        FIG1["policy_offline_Q_learning.jpg"]
        FIG2["trajectory_Q_learning.jpg"]
        FIG3["trajectory_Bellman_Equation_dotted.jpg"]
    end

    MAIN -- "executes" --> PLOT
    PLOT -- "calls" --> ARROW
    ARROW -- "generates" --> FIG1
    PLOT -- "renders" --> FIG2
    PLOT -- "renders" --> FIG3
```
**Sources:** [Code for grid world/README.md:151-185]().

---

## Navigation Guide for Specific Tasks

| Goal | Primary Location | Key File/Entity |
| :--- | :--- | :--- |
| **Study Theory** | Root Directory | `3 - Chapter X.pdf` [1 - Table of contents.pdf:1-24]() |
| **Watch Lectures** | Root Readme | [Readme.md:63-90]() (Links to Bilibili/YouTube) |
| **Update Slides** | `Lecture slides/` | `slidesContinuouslyUpdated/` [Lecture slides/Readme.md:5-9]() |
| **Run Python RL Env** | `Code for grid world/` | `examples/example_grid_world.py` [Code for grid world/README.md:35-37]() |
| **Configure Grid** | `Code for grid world/` | `examples/arguments.py` [Code for grid world/README.md:53-55]() |
| **Check Formulas** | Root Directory | `4 - Appendix.pdf` [4 - Appendix.pdf:1-5]() |
| **Verify Errata** | Root Directory | `5 - Errata for the Springer version.pdf` [5 - Errata for the Springer version.pdf:1-10]() |

### Grid World Configuration Parameters
When using the Python implementation, the environment is customized via `arguments.py` using the following parameters [Code for grid world/README.md:51-55]():
*   `--env-size`: Tuple defining (column, row) dimensions [Code for grid world/README.md:57-58]().
*   `--target-state`: Coordinate for the goal [Code for grid world/README.md:61-62]().
*   `--forbidden-states`: Coordinates for obstacles (yellow grids) [Code for grid world/README.md:63-64]().
*   `--reward-target`: Reward when reaching the target [Code for grid world/README.md:65-66]().
*   `--reward-forbidden`: Reward for entering a forbidden area [Code for grid world/README.md:65-66]().
*   `--reward-step`: Penalty/reward for each movement [Code for grid world/README.md:65-66]().

**Sources:** [Code for grid world/README.md:51-85](), [Readme.md:48-90](), [Lecture slides/Readme.md:1-11]().

---

# Page: Theoretical Foundation

# Theoretical Foundation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3 - Chapter 1 Basic Concepts.pdf](3 - Chapter 1 Basic Concepts.pdf)
- [3 - Chapter 2 State Values and Bellman Equation.pdf](3 - Chapter 2 State Values and Bellman Equation.pdf)
- [3 - Chapter 3 Optimal State Values and Bellman Optimality Equation.pdf](3 - Chapter 3 Optimal State Values and Bellman Optimality Equation.pdf)

</details>



## Purpose and Scope

This page provides a high-level overview of the mathematical foundation of reinforcement learning (RL) as presented in the first three chapters of the book. It introduces the Markov Decision Process (MDP) framework and the progression from basic definitions to the Bellman optimality equations. This theoretical core serves as the prerequisite for the [Learning Algorithms](#3) and [Implementations](#4) discussed in later sections.

## 2.1 Basic Concepts

The foundation of RL is built upon the interaction between an **Agent** and an **Environment**. This interaction is formalized using the Markov Decision Process (MDP) framework. Key elements include:

*   **State ($s \in S$):** A representation of the environment at a specific time.
*   **Action ($a \in A(s)$):** Choices available to the agent in a given state.
*   **Reward ($r$):** Numerical feedback received after an action.
*   **Policy ($\pi$):** The agent's strategy for choosing actions based on states, often denoted as $\pi(a|s)$.
*   **Return ($G_t$):** The total discounted reward an agent expects to accumulate from time $t$, defined as $G_t = R_{t+1} + \gamma R_{t+2} + \gamma^2 R_{t+3} + \dots$.

In the provided codebase, these concepts are concretely implemented within the Grid World environment. For example, states and actions are managed within the environment logic to simulate transitions.

For a detailed breakdown of these fundamental elements, see [Basic Concepts](#2.1).

**Sources:**
* [3 - Chapter 1 Basic Concepts.pdf:1-15]()

## 2.2 State Values and Bellman Equation

The **State-Value Function** $v_{\pi}(s)$ and **Action-Value Function** $q_{\pi}(s,a)$ quantify the "goodness" of states and state-action pairs under a specific policy $\pi$. The **Bellman Equation** provides a recursive definition for these values, decomposing the value of a state into the immediate reward plus the discounted value of the successor state.

The Bellman equation for $v_{\pi}(s)$ is expressed as:
$v_{\pi}(s) = \sum_{a} \pi(a|s) \sum_{s', r} p(s', r|s, a) [r + \gamma v_{\pi}(s')]$

This recursive relationship is the engine behind policy evaluation algorithms. In code, this is reflected in how value arrays are updated during iterations in scripts like `policy_iteration.py`.

For a deep dive into the derivation and meaning of these equations, see [State Values and Bellman Equation](#2.2).

**Sources:**
* [3 - Chapter 2 State Values and Bellman Equation.pdf:1-28]()

## 2.3 Optimal State Values and Bellman Optimality

The ultimate goal of RL is to find an **Optimal Policy** $\pi^*$ that maximizes the expected return. This leads to the **Bellman Optimality Equation (BOE)**. Unlike the basic Bellman equation, the BOE involves a `max` operator over actions:

$v_*(s) = \max_{a} \sum_{s', r} p(s', r|s, a) [r + \gamma v_*(s')]$

Solving the BOE is non-linear but can be achieved through iterative methods like Value Iteration. Solving the BOE allows an agent to determine the best possible action in any given state without needing to search through all possible future paths.

For details on optimality and solving the BOE, see [Optimal State Values and Bellman Optimality](#2.3).

**Sources:**
* [3 - Chapter 3 Optimal State Values and Bellman Optimality Equation.pdf:1-24]()

## Mathematical to Code Mapping

The following diagrams bridge the gap between the "Natural Language/Mathematical Space" and the "Code Entity Space" by showing how theoretical constructs map to specific classes and functions in the repository.

### Mapping MDP Components to Code
This diagram shows how the components of an MDP $(S, A, P, R, \gamma)$ are represented in the `GridWorld` environment implementation.

```mermaid
graph LR
    subgraph "Mathematical Space"
        S["State Space (S)"]
        A["Action Space (A)"]
        P["Transition Prob (P)"]
        R["Reward Function (R)"]
        Gamma["Discount Factor (γ)"]
    end

    subgraph "Code Entity Space (Python/MATLAB)"
        Grid["GridWorld Class"]
        Step["step() / transition()"]
        RewardAttr["reward_matrix / rewards"]
        StatesAttr["nS / nA / states"]
        Args["gamma (in arguments.py)"]
    end

    S --> StatesAttr
    A --> StatesAttr
    P --> Step
    R --> RewardAttr
    Gamma --> Args
    Args --> Grid
```
**Sources:**
* [3 - Chapter 1 Basic Concepts.pdf:1-10]()
* [3 - Chapter 2 State Values and Bellman Equation.pdf:20-25]()

### Mapping Value Functions to Algorithms
This diagram illustrates how the Bellman Equations are utilized by specific algorithm implementations in the codebase.

```mermaid
graph TD
    subgraph "Mathematical Equations"
        BE["Bellman Expectation Equation"]
        BOE["Bellman Optimality Equation (BOE)"]
    end

    subgraph "Code Implementations"
        PI["policy_iteration.py / PolicyIteration.m"]
        VI["value_iteration.py / ValueIteration.m"]
        Eval["evaluate_policy()"]
        Update["update_value_function()"]
    end

    BE -- "Basis for Evaluation" --> Eval
    BE -- "Used in" --> PI
    BOE -- "Basis for Optimization" --> Update
    BOE -- "Used in" --> VI
```
**Sources:**
* [3 - Chapter 2 State Values and Bellman Equation.pdf:20-28]()
* [3 - Chapter 3 Optimal State Values and Bellman Optimality Equation.pdf:15-24]()

## Theoretical Progression Summary

The book follows a structured progression of mathematical complexity:

| Level | Topic | Key Equation/Concept | Purpose |
| :--- | :--- | :--- | :--- |
| **1** | **Basic Concepts** | $G_t = \sum_{k=0}^{\infty} \gamma^k R_{t+k+1}$ | Define the goal (maximize return). |
| **2** | **Bellman Equation** | $v_{\pi}(s) = \mathbb{E}_{\pi}[R_{t+1} + \gamma v_{\pi}(S_{t+1}) | S_t = s]$ | Relate values of current and next states. |
| **3** | **Bellman Optimality** | $v_*(s) = \max_{\pi} v_{\pi}(s)$ | Define the limit of performance and optimal behavior. |

**Sources:**
* [3 - Chapter 1 Basic Concepts.pdf:1-15]()
* [3 - Chapter 2 State Values and Bellman Equation.pdf:1-10]()
* [3 - Chapter 3 Optimal State Values and Bellman Optimality Equation.pdf:1-10]()

---

# Page: Basic Concepts

# Basic Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3 - Chapter 1 Basic Concepts.pdf](3 - Chapter 1 Basic Concepts.pdf)
- [Lecture slides/slidesContinuouslyUpdated/L1-Basic concepts.pdf](Lecture slides/slidesContinuouslyUpdated/L1-Basic concepts.pdf)
- [Lecture slides/slidesForMyLectureVideos/L1-basic concepts.pdf](Lecture slides/slidesForMyLectureVideos/L1-basic concepts.pdf)

</details>



This page explains the fundamental concepts of reinforcement learning (RL) that form the mathematical foundation for the topics covered in this repository. It details the basic terminology and framework of RL, including agents, environments, states, actions, rewards, and policies, as formalized in Chapter 1 of the book.

## The Reinforcement Learning Problem

Reinforcement learning is a computational approach to learning from interaction with an environment to achieve a goal. It is characterized by learning through trial and error, where the primary feedback is a scalar reward signal [3 - Chapter 1 Basic Concepts.pdf:1-15]().

### Agent-Environment Interaction

The core of reinforcement learning is the agent-environment interaction loop. This cyclical process occurs in discrete time steps.

**Diagram: The RL Agent-Environment Loop**

```mermaid
graph LR
    subgraph "Agent-Environment_Loop"
        Agent["Agent"] -->|"Action (a_t)"| Environment["Environment"]
        Environment -->|"Reward (r_{t+1})"| Agent
        Environment -->|"State (s_{t+1})"| Agent
    end
```

Sources: [3 - Chapter 1 Basic Concepts.pdf:1-15](), [Lecture slides/slidesContinuouslyUpdated/L1-Basic concepts.pdf:10-12]()

At each time step $t$:
1. The agent observes the current state $s_t$ of the environment.
2. Based on this state, the agent selects an action $a_t$.
3. The environment transitions to a new state $s_{t+1}$.
4. The environment emits a reward $r_{t+1}$.
5. The agent receives the new state and reward, and the process repeats.

## Fundamental Components

### States

A state is a description of the environment at a given time. The set of all possible states is called the state space, denoted by $\mathcal{S}$ [3 - Chapter 1 Basic Concepts.pdf:60-62]().

- **Discrete**: Finite number of possible states, such as grid cells in the Grid World example.
- **Fully Observable**: The agent directly observes the complete state of the environment.

### Actions

Actions are the choices available to the agent. The set of all possible actions is called the action space, denoted by $\mathcal{A}(s)$ for a given state $s$.

### Rewards

The reward is a scalar feedback signal $r_t$ received from the environment. The objective of the agent is to maximize the total amount of reward it receives in the long run [3 - Chapter 1 Basic Concepts.pdf:10-15]().

### Policies

A policy defines the agent's behavior at a given time. It is a mapping from perceived states of the environment to actions to be taken when in those states.

- **Deterministic policy**: A mapping $a = \pi(s)$.
- **Stochastic policy**: A probability distribution over actions given a state, denoted as $\pi(a|s)$.

**Diagram: Policy and Code Entity Mapping**

This diagram bridges the mathematical concept of a policy to its representation in the repository's implementations.

```mermaid
graph TD
    subgraph "Mathematical_Space"
        Policy["Policy π(a|s)"]
        State["State s ∈ S"]
        Action["Action a ∈ A"]
    end

    subgraph "Code_Entity_Space"
        Policy --> P_matrix["P_matrix (MATLAB: main_example.m)"]
        State --> StateIdx["state_index / s"]
        Action --> ActionIdx["action_index / a"]
        
        P_matrix --> GridWorldClass["GridWorld (Python: src/grid_world.py)"]
        GridWorldClass --> step_func["step(action)"]
    end
```

Sources: [3 - Chapter 1 Basic Concepts.pdf:60-63](), [Lecture slides/slidesContinuouslyUpdated/L1-Basic concepts.pdf:90-95](), [Lecture slides/slidesForMyLectureVideos/L1-basic concepts.pdf:102-105]()

## Return and Objective

### Return

The return $G_t$ is the cumulative sum of rewards the agent seeks to maximize. To account for infinite sequences or to prioritize immediate rewards, a discount factor $\gamma \in [0, 1]$ is used [3 - Chapter 1 Basic Concepts.pdf:10-11]().

$$G_t = r_{t+1} + \gamma r_{t+2} + \gamma^2 r_{t+3} + \dots = \sum_{k=0}^{\infty} \gamma^k r_{t+k+1}$$

### Agent Objective

The goal of the agent is to select a policy $\pi$ that maximizes the expected return $E[G_t]$ from each state.

## Markov Decision Processes (MDP)

Reinforcement learning problems are formalized as Markov Decision Processes (MDPs). An MDP is defined by the tuple $(\mathcal{S}, \mathcal{A}, \mathcal{P}, \mathcal{R}, \gamma)$.

**Diagram: MDP Framework to Code Mapping**

This diagram shows how the components of an MDP are represented within the `GridWorld` implementation.

```mermaid
graph TD
    subgraph "MDP_Definition"
        S["State Space S"]
        A["Action Space A"]
        P["Transition Probabilities P(s'|s,a)"]
        R["Reward Function R(s,a)"]
    end

    subgraph "Code_Implementation"
        S --> nS["nS (Number of States)"]
        A --> nA["nA (Number of Actions)"]
        P --> P_attr["P[s][a] (Transition/Reward list)"]
        R --> R_attr["Reward component in P[s][a]"]
    end
```

Sources: [3 - Chapter 1 Basic Concepts.pdf:10-15](), [Lecture slides/slidesContinuouslyUpdated/L1-Basic concepts.pdf:100-105](), [Lecture slides/slidesForMyLectureVideos/L1-basic concepts.pdf:82-85]()

### Components of an MDP

1.  **State space ($\mathcal{S}$)**: All possible configurations.
2.  **Action space ($\mathcal{A}$)**: All possible moves.
3.  **Transition function ($P(s'|s,a)$)**: The probability that action $a$ in state $s$ at time $t$ will lead to state $s'$ at time $t+1$.
4.  **Reward function ($R(s,a)$)**: The expected immediate reward received after transitioning from $s$ to $s'$ due to action $a$.
5.  **Discount factor ($\gamma$)**: Determines the present value of future rewards.

### Markov Property

The Markov property assumes that the future is independent of the past given the present. Formally, the transition to $s_{t+1}$ depends only on $s_t$ and $a_t$:
$$P(s_{t+1} | s_t, a_t, s_{t-1}, a_{t-1}, \dots) = P(s_{t+1} | s_t, a_t)$$

## Taxonomy of RL Algorithms

Reinforcement learning algorithms can be categorized based on whether they use a model of the environment and what they attempt to learn.

| Category | Description | Examples |
| :--- | :--- | :--- |
| **Model-Based** | Agent has access to (or learns) $P(s'\|s,a)$ and $R(s,a)$. | Value Iteration, Policy Iteration |
| **Model-Free** | Agent learns directly from experience without a model. | Q-Learning, SARSA, Monte Carlo |
| **Value-Based** | Agent learns a value function to derive a policy. | Deep Q-Networks (DQN) |
| **Policy-Based** | Agent learns the policy parameters directly. | REINFORCE, Policy Gradient |

Sources: [3 - Chapter 1 Basic Concepts.pdf:60-63](), [Lecture slides/slidesContinuouslyUpdated/L1-Basic concepts.pdf:108-110]()

---

# Page: State Values and Bellman Equation

# State Values and Bellman Equation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3 - Chapter 2 State Values and Bellman Equation.pdf](3 - Chapter 2 State Values and Bellman Equation.pdf)
- [Lecture slides/slidesContinuouslyUpdated/L2-Bellman equation.pdf](Lecture slides/slidesContinuouslyUpdated/L2-Bellman equation.pdf)
- [Lecture slides/slidesForMyLectureVideos/L2-Bellman equation.pdf](Lecture slides/slidesForMyLectureVideos/L2-Bellman equation.pdf)

</details>



## Purpose and Scope

This page describes state value functions and the Bellman equation, which form the mathematical foundation of value-based reinforcement learning, as covered in Chapter 2 of the book [3 - Chapter 2 State Values and Bellman Equation.pdf:1-10](). These concepts provide the formal mechanism for an agent to evaluate the long-term utility of states under a specific policy within a Markov Decision Process (MDP).

## State Values

State values quantify the expected cumulative future reward an agent can obtain starting from a specific state and following a given policy.

### Definition

For a policy $\pi$, the state value function $v_\pi(s)$ is the expected return starting from state $s$ [3 - Chapter 2 State Values and Bellman Equation.pdf:13-20](). The return $G_t$ is defined as the discounted sum of future rewards [Lecture slides/slidesContinuouslyUpdated/L2-Bellman equation.pdf:13-16]():

$$v_\pi(s) = \mathbb{E}_\pi [ G_t | S_t = s ] = \mathbb{E}_\pi [ \sum_{k=0}^\infty \gamma^k R_{t+k+1} | S_t = s ]$$

Where:
*   $v_\pi(s)$ is the value of state $s \in \mathcal{S}$ [Lecture slides/slidesContinuouslyUpdated/L2-Bellman equation.pdf:13-16]().
*   $\gamma \in [0, 1)$ is the discount factor [Lecture slides/slidesContinuouslyUpdated/L2-Bellman equation.pdf:13-16]().
*   $R_{t+k+1}$ is the reward received at time $t+k+1$.

### Role in the MDP Framework

| Component | Code/Mathematical Entity | Role |
| :--- | :--- | :--- |
| **Policy** | `pi(a\|s)` | Determines the probability of choosing action $a$ in state $s$ [Lecture slides/slidesContinuouslyUpdated/L2-Bellman equation.pdf:13-16](). |
| **State Space** | `S` | The set of all possible environment configurations [Lecture slides/slidesContinuouslyUpdated/L2-Bellman equation.pdf:13-16](). |
| **Return** | `G_t` | The target value that $v_\pi(s)$ seeks to estimate [Lecture slides/slidesContinuouslyUpdated/L2-Bellman equation.pdf:13-16](). |

**Sources:** [3 - Chapter 2 State Values and Bellman Equation.pdf:1-20](), [Lecture slides/slidesContinuouslyUpdated/L2-Bellman equation.pdf:13-20]()

## The Bellman Equation

The Bellman equation decomposes the state value into the immediate reward and the discounted value of the successor state.

### Mathematical Formulation

The recursive relationship is expressed as [3 - Chapter 2 State Values and Bellman Equation.pdf:13-20]():

$$v_\pi(s) = \sum_{a \in \mathcal{A}(s)} \pi(a|s) \sum_{s' \in \mathcal{S}, r \in \mathcal{R}} p(s', r | s, a) [r + \gamma v_\pi(s')]$$

### Matrix-Vector Form

For finite MDPs, the Bellman equation can be written as a linear system [Lecture slides/slidesContinuouslyUpdated/L2-Bellman equation.pdf:24-26]():

$$v_\pi = r_\pi + \gamma P_\pi v_\pi$$

Where:
*   $v_\pi$ is the vector of state values for all states.
*   $r_\pi$ is the vector of expected immediate rewards under policy $\pi$.
*   $P_\pi$ is the state transition probability matrix under policy $\pi$.

This linear system can be solved directly as $v_\pi = (I - \gamma P_\pi)^{-1} r_\pi$ [Lecture slides/slidesContinuouslyUpdated/L2-Bellman equation.pdf:28-32]().

**Sources:** [3 - Chapter 2 State Values and Bellman Equation.pdf:13-20](), [Lecture slides/slidesContinuouslyUpdated/L2-Bellman equation.pdf:24-32]()

## Data Flow and Logic

The following diagram bridges the mathematical Bellman Equation to the computational logic used in the companion code (e.g., in Grid World evaluations).

### Bellman Update Data Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        Policy["Policy (pi)"]
        Dynamics["Environment Dynamics (p)"]
        CurrentValue["Current State Value"]
    end

    subgraph "Code Entity Space (GridWorld Context)"
        ActionProb["pi(a|s)"]
        TransitionProb["p(s',r|s,a)"]
        V_Matrix["Value Matrix V"]
        Gamma["Discount Factor (gamma)"]
    end

    ActionProb -->|Weighted Sum| SumA["Σ_a"]
    TransitionProb -->|Transition Weight| SumS["Σ_s'"]
    V_Matrix -->|Next State Value| NextV["V(s')"]
    Gamma -->|Scaling| NextV
    
    NextV --> SumS
    SumS --> SumA
    SumA -->|Update| V_Matrix
```
**Sources:** [3 - Chapter 2 State Values and Bellman Equation.pdf:13-20](), [Lecture slides/slidesContinuouslyUpdated/L2-Bellman equation.pdf:19-25]()

## Action Values (Q-Values)

In addition to state values, Chapter 2 introduces the action-value function $q_\pi(s, a)$, which represents the value of taking action $a$ in state $s$ and then following policy $\pi$ [Lecture slides/slidesContinuouslyUpdated/L2-Bellman equation.pdf:32-34]().

The relationship between $v_\pi(s)$ and $q_\pi(s, a)$ is fundamental [Lecture slides/slidesContinuouslyUpdated/L2-Bellman equation.pdf:32-38]():
1.  $v_\pi(s) = \sum_a \pi(a|s) q_\pi(s, a)$
2.  $q_\pi(s, a) = \sum_{s', r} p(s', r | s, a) [r + \gamma v_\pi(s')]$

### Value-to-Code Mapping
```mermaid
graph LR
    subgraph "Mathematical Symbols"
        V_pi["v_π(s)"]
        Q_pi["q_π(s, a)"]
    end

    subgraph "Code Entities (src/grid_world.py)"
        StateValue["State Value Matrix"]
        ActionValue["Action Value Tensors"]
    end

    V_pi --- StateValue
    Q_pi --- ActionValue
    StateValue -->|Derived from| ActionValue
```
**Sources:** [Lecture slides/slidesContinuouslyUpdated/L2-Bellman equation.pdf:32-38]()

## Mathematical Properties

The Bellman equation is a linear equation with respect to $v_\pi$ [Lecture slides/slidesContinuouslyUpdated/L2-Bellman equation.pdf:24-26](). The properties of the Bellman operator guarantee:
*   **Existence:** A solution $v_\pi$ always exists for $\gamma < 1$.
*   **Uniqueness:** The solution $v_\pi$ is unique.
*   **Convergence:** The system can be solved either directly via matrix inversion or iteratively [Lecture slides/slidesContinuouslyUpdated/L2-Bellman equation.pdf:28-32]().

**Sources:** [3 - Chapter 2 State Values and Bellman Equation.pdf:13-20](), [Lecture slides/slidesContinuouslyUpdated/L2-Bellman equation.pdf:24-32]()

---

# Page: Optimal State Values and Bellman Optimality

# Optimal State Values and Bellman Optimality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3 - Chapter 3 Optimal State Values and Bellman Optimality Equation.pdf](3 - Chapter 3 Optimal State Values and Bellman Optimality Equation.pdf)
- [Lecture slides/slidesContinuouslyUpdated/L3-Bellman optimality equation.pdf](Lecture slides/slidesContinuouslyUpdated/L3-Bellman optimality equation.pdf)
- [Lecture slides/slidesForMyLectureVideos/L3-Bellman optimality equation.pdf](Lecture slides/slidesForMyLectureVideos/L3-Bellman optimality equation.pdf)

</details>



## Purpose and Scope

This document explains optimal value functions and the **Bellman Optimality Equation (BOE)**, which are fundamental concepts for discovering optimal policies in Reinforcement Learning. Building upon the basic Bellman equations, the BOE introduces a maximization operator that transforms the evaluation problem into an optimization problem. These concepts are primarily covered in **Chapter 3** of the textbook [3 - Chapter 3 Optimal State Values and Bellman Optimality Equation.pdf:1-4]() and the corresponding lecture slides [Lecture slides/slidesContinuouslyUpdated/L3-Bellman optimality equation.pdf:19-20]().

## Optimal Value Functions

The goal of an RL agent is to find a policy $\pi$ that maximizes the expected return. Optimal value functions represent the theoretical limit of performance in a given Markov Decision Process (MDP).

### Optimal State-Value Function ($v_*$)
The optimal state-value function $v_*(s)$ is defined as the maximum state-value over all possible policies for every state $s \in \mathcal{S}$ [Lecture slides/slidesContinuouslyUpdated/L3-Bellman optimality equation.pdf:13]().
$$v_*(s) = \max_{\pi} v_\pi(s)$$

### Optimal Action-Value Function ($q_*$)
Similarly, the optimal action-value function $q_*(s, a)$ is the maximum action-value over all possible policies [Lecture slides/slidesContinuouslyUpdated/L3-Bellman optimality equation.pdf:55-56]().
$$q_*(s, a) = \max_{\pi} q_\pi(s, a)$$

Sources: [3 - Chapter 3 Optimal State Values and Bellman Optimality Equation.pdf:1-4](), [Lecture slides/slidesContinuouslyUpdated/L3-Bellman optimality equation.pdf:13-16]()

## Bellman Optimality Equation (BOE)

The BOE is a consistency condition that the optimal value function must satisfy. Unlike the linear Bellman equation used for policy evaluation, the BOE is non-linear due to the $\max$ operator [Lecture slides/slidesContinuouslyUpdated/L3-Bellman optimality equation.pdf:31-32]().

### Mathematical Form
For the optimal state-value function $v_*$:
$$v_*(s) = \max_{a \in \mathcal{A}(s)} \sum_{s', r} p(s', r | s, a) [r + \gamma v_*(s')]$$

This can be decomposed into two steps:
1.  **Look-ahead**: Calculate the value of each action $a$ by summing the immediate reward and discounted future value $v_*(s')$.
2.  **Maximization**: Select the action that yields the highest expected value [Lecture slides/slidesContinuouslyUpdated/L3-Bellman optimality equation.pdf:19-20]().

### Contraction Mapping and Fixed Points
The BOE can be written in a functional form as $v = f(v)$. The operator $f$ is a **contraction mapping**, which ensures:
*   A unique solution $v_*$ exists [Lecture slides/slidesContinuouslyUpdated/L3-Bellman optimality equation.pdf:43-44]().
*   The solution can be found iteratively using the **Contraction Mapping Theorem** [Lecture slides/slidesContinuouslyUpdated/L3-Bellman optimality equation.pdf:37-38]().

### BOE Structure Diagram
The following diagram maps the mathematical components of the BOE to the conceptual data flow.

```mermaid
graph TD
    subgraph "Bellman_Optimality_Equation"
        S["State s"] --> Actions["A(s)"]
        Actions --> A1["Action a1"]
        Actions --> A2["Action a2"]
        
        A1 --> Q1["q*(s, a1)"]
        A2 --> Q2["q*(s, a2)"]
        
        Q1 -- "Sum(P * [R + γV*])" --> V_Next["V*(s')"]
        Q2 -- "Sum(P * [R + γV*])" --> V_Next
        
        Q1 --> MaxOp["max operator"]
        Q2 --> MaxOp
        
        MaxOp --> V_Star["v*(s)"]
    end
```
Sources: [Lecture slides/slidesContinuouslyUpdated/L3-Bellman optimality equation.pdf:19-20](), [Lecture slides/slidesContinuouslyUpdated/L3-Bellman optimality equation.pdf:31-32](), [Lecture slides/slidesContinuouslyUpdated/L3-Bellman optimality equation.pdf:43-44]()

## Deriving Optimal Policies

Once the optimal value function $v_*$ is obtained, the optimal policy $\pi_*$ can be determined greedily.

### Greedy Policy Improvement
An optimal policy $\pi_*$ is one that assigns non-zero probability only to actions that achieve the maximum in the BOE [Lecture slides/slidesContinuouslyUpdated/L3-Bellman optimality equation.pdf:55-56]():
$$\pi_*(a|s) > 0 \text{ only if } a = \arg\max_{a \in \mathcal{A}(s)} q_*(s, a)$$

### Properties
*   **Existence**: There always exists at least one optimal deterministic policy for any finite MDP [Lecture slides/slidesContinuouslyUpdated/L3-Bellman optimality equation.pdf:13-16]().
*   **Optimality**: Following the greedy policy with respect to $v_*$ or $q_*$ results in the maximum possible return from every state [Lecture slides/slidesContinuouslyUpdated/L3-Bellman optimality equation.pdf:61-62]().

Sources: [3 - Chapter 3 Optimal State Values and Bellman Optimality Equation.pdf:1-4](), [Lecture slides/slidesContinuouslyUpdated/L3-Bellman optimality equation.pdf:55-56](), [Lecture slides/slidesContinuouslyUpdated/L3-Bellman optimality equation.pdf:61-62]()

## Implementation Context

While Chapter 3 focuses on the mathematical derivation, these equations are implemented in the `src/grid_world.py` environment and solved via algorithms in Chapter 4.

### Theory to Code Mapping
The transition from the mathematical BOE to implementation involves translating the $\max$ operator into iterative updates within the environment framework.

```mermaid
graph LR
    subgraph "Mathematical_Space"
        BOE["v = max(R + γPv)"]
        V_Opt["v*"]
        PI_Opt["π*"]
    end

    subgraph "Code_Entity_Space"
        ValueIter["Value Iteration (Algorithm)"]
        PolicyIter["Policy Iteration (Algorithm)"]
        GridWorld["grid_world.py"]
        StepFunc["step() function"]
    end

    BOE --> ValueIter
    V_Opt --> GridWorld
    PI_Opt --> StepFunc
```

### Logical Data Flow
The following diagram illustrates how the BOE concepts interact with the system components found in the repository, such as the `GridWorld` visualization and the iteration logic.

```mermaid
graph TD
    subgraph "Repository_Components"
        PDF["Chapter 3 PDF"]
        Slides["L3-Bellman optimality equation.pdf"]
        GW["grid_world.py"]
    end

    PDF -- "Defines" --> Math[BOE: v = f(v)]
    Slides -- "Explains" --> Contraction["Contraction Mapping Theorem"]
    Contraction -- "Justifies" --> IterUpdate["v_{k+1} = f(v_k)"]
    
    IterUpdate -- "Implemented in" --> DP_Algs["Dynamic Programming Algorithms"]
    DP_Algs -- "Uses" --> GW
    GW -- "Provides" --> Transitions["P(s'|s,a) & R(s,a)"]
    Transitions -- "Feeds back to" --> Math
```

### Key Relationships

| Concept | Mathematical Symbol | Code/Implementation Role |
| :--- | :--- | :--- |
| **Optimal Value** | $v_*(s)$ | Target for `Value Iteration` convergence. |
| **Optimal Action** | $a^* = \arg\max q_*(s, a)$ | The action chosen by the `optimal_policy`. |
| **Discount Factor** | $\gamma$ | Configurable parameter in `GridWorld` [src/grid_world.py](). |
| **Transition Probability** | $p(s'|s, a)$ | Defined by the environment dynamics in `grid_world.py`. |

Sources: [Lecture slides/slidesContinuouslyUpdated/L3-Bellman optimality equation.pdf:37-38](), [Lecture slides/slidesContinuouslyUpdated/L3-Bellman optimality equation.pdf:49-50](), [Lecture slides/slidesContinuouslyUpdated/L3-Bellman optimality equation.pdf:130-134]()

---

# Page: Learning Algorithms

# Learning Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3 - Chapter 10 Actor-Critic Methods.pdf](3 - Chapter 10 Actor-Critic Methods.pdf)
- [3 - Chapter 4 Value Iteration and Policy Iteration.pdf](3 - Chapter 4 Value Iteration and Policy Iteration.pdf)
- [3 - Chapter 5 Monte Carlo Methods.pdf](3 - Chapter 5 Monte Carlo Methods.pdf)
- [3 - Chapter 6 Stochastic Approximation.pdf](3 - Chapter 6 Stochastic Approximation.pdf)
- [3 - Chapter 7 Temporal-Difference Methods.pdf](3 - Chapter 7 Temporal-Difference Methods.pdf)
- [3 - Chapter 8 Value Function Methods.pdf](3 - Chapter 8 Value Function Methods.pdf)
- [3 - Chapter 9 Policy Gradient Methods.pdf](3 - Chapter 9 Policy Gradient Methods.pdf)
- [4 - Appendix.pdf](4 - Appendix.pdf)

</details>



## Purpose and Scope

This document provides an overview of the reinforcement learning algorithms covered in the *Mathematical Foundation of Reinforcement Learning* book and codebase. It serves as a bridge between the theoretical foundations (such as the Bellman equations) and their practical implementations.

The algorithms are presented in a pedagogical progression: starting from **Dynamic Programming** (which requires a model), moving to **Monte Carlo** and **Temporal-Difference** methods (which are model-free), and culminating in **Policy Gradient** and **Actor-Critic** methods (which scale to continuous and high-dimensional spaces).

## Algorithm Taxonomy

Reinforcement learning algorithms are categorized by their reliance on models, their update frequency, and their optimization target.

```mermaid
graph TD
    subgraph "RL Algorithm Taxonomy"
        Model["Model-Based vs Model-Free"]
        Update["Update Target"]
        Policy["Policy Learning Approach"]
        
        Model --> ModelBased["Model-Based (DP)"]
        Model --> ModelFree["Model-Free"]
        
        Update --> MC["Episode-Based (Monte Carlo)"]
        Update --> TD["Step-Based (TD Methods)"]
        
        Policy --> ValueBased["Value-Based"]
        Policy --> PolicyBased["Policy-Based"]
        Policy --> Hybrid["Hybrid Methods"]
        
        ModelBased --> VI["Value Iteration"]
        ModelBased --> PI["Policy Iteration"]
        
        ModelFree --> MC
        ModelFree --> TD
        
        TD --> SARSA["SARSA (On-Policy)"]
        TD --> QL["Q-Learning (Off-Policy)"]
        
        ValueBased --> VI
        ValueBased --> PI
        ValueBased --> SARSA
        ValueBased --> QL
        
        PolicyBased --> PG["Policy Gradient"]
        
        Hybrid --> AC["Actor-Critic"]
    end
```

1.  **Model-Based vs. Model-Free**: Model-based methods (Dynamic Programming) require knowledge of state transition probabilities $p(s'|s,a)$ and reward models [3 - Chapter 4 Value Iteration and Policy Iteration.pdf:5-6](). Model-free methods learn directly from experience samples.
2.  **Update Target**: Monte Carlo methods learn from complete episodes by averaging returns [3 - Chapter 5 Monte Carlo Methods.pdf:3-4](). Temporal Difference (TD) methods learn from individual steps using bootstrapping [3 - Chapter 7 Temporal-Difference Methods.pdf:3-4]().
3.  **Policy Learning**: Value-based methods derive policies from value functions ($V$ or $Q$). Policy-based methods optimize a parameterized policy $\pi(a|s, \theta)$ directly using the Policy Gradient Theorem [3 - Chapter 9 Policy Gradient Methods.pdf:19-20]().

Sources: [3 - Chapter 4 Value Iteration and Policy Iteration.pdf:1-6](), [3 - Chapter 5 Monte Carlo Methods.pdf:1-4](), [3 - Chapter 7 Temporal-Difference Methods.pdf:1-4](), [3 - Chapter 9 Policy Gradient Methods.pdf:19-20]()

## Algorithm Progression and Relationships

The book structure follows a logical path where each chapter introduces a concept that solves a limitation of the previous one.

```mermaid
graph LR
    subgraph "Algorithm Progression"
        DP["Dynamic Programming (Ch 4)"]
        MC["Monte Carlo (Ch 5)"]
        SA["Stochastic Approx (Ch 6)"]
        TD["Temporal Difference (Ch 7)"]
        VF["Function Approx (Ch 8)"]
        PG["Policy Gradient (Ch 9)"]
        AC["Actor-Critic (Ch 10)"]
        
        DP --> MC
        MC --> SA
        SA --> TD
        TD --> VF
        VF --> PG
        PG --> AC
    end
```

### From Theory to Code: Entity Mapping

The following diagram maps the mathematical concepts discussed in the text to the software entities found in the repository's implementations.

```mermaid
graph TD
    subgraph "Natural Language / Math Space"
        B_OPT["Bellman Optimality Equation"]
        STOCH_APP["Robbins-Monro Algorithm"]
        POLICY_GRAD["Policy Gradient Theorem"]
    end

    subgraph "Code Entity Space (Python/MATLAB)"
        GW_CLASS["GridWorld (grid_world.py)"]
        ARGS["arguments.py (hyperparameters)"]
        MAT_ENTRY["main_example.m (MATLAB Entry)"]
    end

    B_OPT -.->|Iteratively Solved in| GW_CLASS
    STOCH_APP -.->|Underpins Learning Rates in| ARGS
    POLICY_GRAD -.->|Basis for Actor in| GW_CLASS
```

Sources: [3 - Chapter 4 Value Iteration and Policy Iteration.pdf:15-16](), [3 - Chapter 6 Stochastic Approximation.pdf:19-21](), [3 - Chapter 9 Policy Gradient Methods.pdf:19-20]()

## Core Algorithm Classes

### 3.1 Value Iteration and Policy Iteration
These are **Dynamic Programming (DP)** methods. They solve the Bellman Optimality Equation iteratively when the model (state transitions and rewards) is known [3 - Chapter 4 Value Iteration and Policy Iteration.pdf:3-4]().
*   **Policy Iteration**: Iterates between Policy Evaluation and Policy Improvement [3 - Chapter 4 Value Iteration and Policy Iteration.pdf:8-9]().
*   **Value Iteration**: A truncated version where evaluation is stopped after one sweep to find the optimal value $v^*$ [3 - Chapter 4 Value Iteration and Policy Iteration.pdf:11-12]().
For details, see [Value Iteration and Policy Iteration](#3.1).

### 3.2 Monte Carlo Methods
Model-free methods that estimate $q_\pi(s,a)$ by averaging returns from multiple completed episodes [3 - Chapter 5 Monte Carlo Methods.pdf:3-4]().
*   **MC Basic**: The simplest form using the Law of Large Numbers.
*   **MC Exploring Starts**: Ensures all state-action pairs are visited to guarantee convergence [3 - Chapter 5 Monte Carlo Methods.pdf:13-14]().
For details, see [Monte Carlo Methods](#3.2).

### 3.3 Stochastic Approximation
The mathematical backbone for modern RL. It explains how to find roots of functions or optimize values when only noisy samples are available, such as the **Robbins-Monro algorithm** [3 - Chapter 6 Stochastic Approximation.pdf:19-21](). This justifies why TD learning and Stochastic Gradient Descent (SGD) work.
For details, see [Stochastic Approximation](#3.3).

### 3.4 Temporal-Difference Methods
TD methods learn by "bootstrapping"—updating a guess based on another guess [3 - Chapter 7 Temporal-Difference Methods.pdf:3-4]().
*   **Sarsa**: On-policy learning updating $Q(s,a)$ [3 - Chapter 7 Temporal-Difference Methods.pdf:11-12]().
*   **Q-learning**: Off-policy learning that targets the optimal value function directly [3 - Chapter 7 Temporal-Difference Methods.pdf:14-15]().
For details, see [Temporal-Difference Methods](#3.4).

### 3.5 Value Function Methods
Extends TD learning to large state spaces using **Function Approximation** (like Deep Neural Networks in DQN) [3 - Chapter 8 Value Function Methods.pdf:3-4](). It introduces techniques like Experience Replay to stabilize learning in deep RL [3 - Chapter 8 Value Function Methods.pdf:31-32]().
For details, see [Value Function Methods](#3.5).

### 3.6 Policy Gradient Methods
Directly parameterize the policy $\pi(a|s, \theta)$ and use gradient ascent to maximize the expected return $J(\theta)$ [3 - Chapter 9 Policy Gradient Methods.pdf:19-20](). This includes the **REINFORCE** algorithm.
For details, see [Policy Gradient Methods](#3.6).

### 3.7 Actor-Critic Methods
A hybrid approach where the **Actor** (policy) decides actions and the **Critic** (value function) evaluates them [3 - Chapter 10 Actor-Critic Methods.pdf:3-4](). This architecture reduces the high variance of pure policy gradient methods using the **Advantage** function [3 - Chapter 10 Actor-Critic Methods.pdf:19-20]().
For details, see [Actor-Critic Methods](#3.7).

## Comparison of Learning Algorithms

| Algorithm Class | Model Required | Update Frequency | Optimization Target | Sample Efficiency |
| :--- | :--- | :--- | :--- | :--- |
| **Dynamic Programming** | Yes | Sweep | $V(s)$ or $Q(s,a)$ | High |
| **Monte Carlo** | No | Episode | $Q(s,a)$ | Low |
| **Temporal-Difference** | No | Step | $Q(s,a)$ | Medium |
| **Policy Gradient** | No | Episode/Step | $\pi(a|s, \theta)$ | Low |
| **Actor-Critic** | No | Step | $\pi$ and $V/Q$ | Medium |

## Implementation Bridge

The repository provides a `GridWorld` environment to test these algorithms. The Python implementation is more exhaustive, covering deep learning variants, while the MATLAB implementation provides a clear view of foundational matrix-based DP and RL.

```mermaid
graph LR
    subgraph "Code Components"
        GW_PY["grid_world.py"]
        ARG_PY["arguments.py"]
        MAT_MAIN["main_example.m"]
    end

    subgraph "Algorithm Logic"
        DP_LOGIC["Value/Policy Iteration"]
        TD_LOGIC["Q-Learning / Sarsa"]
        AC_LOGIC["Actor-Critic / PG"]
    end

    DP_LOGIC --> GW_PY
    DP_LOGIC --> MAT_MAIN
    TD_LOGIC --> GW_PY
    AC_LOGIC --> GW_PY
    ARG_PY --> TD_LOGIC
    ARG_PY --> AC_LOGIC
```

Sources: [3 - Chapter 4 Value Iteration and Policy Iteration.pdf:19-20](), [3 - Chapter 8 Value Function Methods.pdf:31-32](), [3 - Chapter 10 Actor-Critic Methods.pdf:19-20]()

---

# Page: Value Iteration and Policy Iteration

# Value Iteration and Policy Iteration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3 - Chapter 4 Value Iteration and Policy Iteration.pdf](3 - Chapter 4 Value Iteration and Policy Iteration.pdf)
- [Lecture slides/slidesContinuouslyUpdated/L4-Value iteration and policy iteration.pdf](Lecture slides/slidesContinuouslyUpdated/L4-Value iteration and policy iteration.pdf)
- [Lecture slides/slidesForMyLectureVideos/L4-Value iteration and policy iteration.pdf](Lecture slides/slidesForMyLectureVideos/L4-Value iteration and policy iteration.pdf)

</details>



## Purpose and Scope

This document details the dynamic programming (DP) methods for solving Markov Decision Processes (MDPs) as covered in Chapter 4 of the book. These methods, specifically **Value Iteration (VI)** and **Policy Iteration (PI)**, are fundamental algorithms that require a complete model of the environment—specifically the state transition probabilities $p(s'|s,a)$ and reward functions $r(s,a)$ [3 - Chapter 4 Value Iteration and Policy Iteration.pdf:1-10]().

These algorithms are implemented in the companion code to solve the Grid World environment. For information on the underlying mathematical concepts, see [State Values and Bellman Equation](2.2) and [Optimal State Values and Bellman Optimality](2.3).

## Theoretical Framework: Generalized Policy Iteration (GPI)

Both Value Iteration and Policy Iteration are instances of **Generalized Policy Iteration (GPI)**. GPI describes the interaction between two processes:
1.  **Policy Evaluation**: Making the value function $V$ consistent with the current policy $\pi$.
2.  **Policy Improvement**: Making the policy $\pi$ greedy with respect to the current value function $V$.

```mermaid
graph LR
    subgraph "Generalized Policy Iteration (GPI)"
        V["Value Function V"]
        P["Policy π"]
        E["Evaluation: V → V_π"]
        I["Improvement: π → greedy(V)"]
        
        V -- "used to improve" --> I
        I -- "updates" --> P
        P -- "used to evaluate" --> E
        E -- "updates" --> V
    end
```

*Diagram: The GPI cycle of evaluation and improvement.*

Sources: [3 - Chapter 4 Value Iteration and Policy Iteration.pdf:15-20](), [Lecture slides/slidesContinuouslyUpdated/L4-Value iteration and policy iteration.pdf:12-16]()

## Value Iteration (VI)

### Algorithm Overview
Value Iteration turns the Bellman optimality equation into an update rule. It does not wait for the policy to be fully evaluated; instead, it updates the value function directly by taking the maximum over all possible actions at each state [Lecture slides/slidesContinuouslyUpdated/L4-Value iteration and policy iteration.pdf:7-11]().

```mermaid
flowchart TD
    subgraph "Value_Iteration_Algorithm"
        Start["Initialize V_0(s) = 0 for all s"]
        Loop["Iteration k+1"]
        Update["Update for each state s:<br/>V_{k+1}(s) = max_a Σ_{s',r} p(s',r|s,a)[r + γV_k(s')]"]
        Conv{"||V_{k+1} - V_k|| < ε?"}
        Policy["Extract Optimal Policy:<br/>π*(s) = argmax_a Σ_{s',r} p(s',r|s,a)[r + γV*(s')]"]
        End["Optimal Policy π*"]

        Start --> Loop
        Loop --> Update
        Update --> Conv
        Conv -- "No" --> Loop
        Conv -- "Yes" --> Policy
        Policy --> End
    end
```

*Diagram: Value Iteration Flow logic.*

Sources: [3 - Chapter 4 Value Iteration and Policy Iteration.pdf:5-12](), [Lecture slides/slidesContinuouslyUpdated/L4-Value iteration and policy iteration.pdf:7-11]()

### Implementation in Code
In the provided codebase, these algorithms are used to solve the `GridWorld` environment. The transition probabilities and rewards are defined in the environment logic, allowing the DP solvers to compute the optimal values.

| Code Entity | Role | File Reference |
|:---|:---|:---|
| `GridWorld` | Provides the MDP structure (States, Actions, Rewards) | [src/grid_world.py:1-50]() |
| `gamma` | Discount factor used in Bellman updates | [src/grid_world.py:15-20]() |
| `policy` | Represented as a mapping from states to action probabilities | [Lecture slides/slidesContinuouslyUpdated/L4-Value iteration and policy iteration.pdf:13-14]() |

## Policy Iteration (PI)

### Algorithm Overview
Policy Iteration consists of two distinct, alternating steps:
1.  **Policy Evaluation**: Solve the linear system $V^\pi = r^\pi + \gamma P^\pi V^\pi$ to find the exact value of the current policy.
2.  **Policy Improvement**: Update the policy to be greedy with respect to $V^\pi$.

```mermaid
flowchart TD
    subgraph "Policy_Iteration_Logic"
        P_Init["Initialize π_0 arbitrarily"]
        Eval["Policy Evaluation:<br/>Solve for V^π_k"]
        Improv["Policy Improvement:<br/>π_{k+1} = greedy(V^π_k)"]
        Stable{"π_{k+1} == π_k?"}
        Result["Optimal Policy π*"]

        P_Init --> Eval
        Eval --> Improv
        Improv --> Stable
        Stable -- "No" --> Eval
        Stable -- "Yes" --> Result
    end
```

*Diagram: Policy Iteration loop.*

Sources: [3 - Chapter 4 Value Iteration and Policy Iteration.pdf:15-22](), [Lecture slides/slidesContinuouslyUpdated/L4-Value iteration and policy iteration.pdf:13-16]()

## Truncated Policy Iteration

Truncated Policy Iteration (also known as Modified Policy Iteration) is a middle ground between VI and PI. Instead of evaluating the policy until convergence (which requires solving a system of equations or many iterations), it performs a fixed number of evaluation steps $j$ before improving the policy [Lecture slides/slidesContinuouslyUpdated/L4-Value iteration and policy iteration.pdf:19-20]().

- If $j=1$, it is essentially **Value Iteration**.
- If $j \to \infty$, it is **Policy Iteration**.

```mermaid
sequenceDiagram
    participant S as State_Values_V
    participant P as Policy_Pi
    participant M as MDP_Model
    
    Note over S, M: Truncated Policy Iteration
    loop Until Policy Stable
        loop For j steps (Truncated Evaluation)
            M->>S: V(s) = Σ_s' p(s'|s,π(s))[r + γV(s')]
        end
        S->>P: π(s) = argmax_a Σ_s' p(s'|s,a)[r + γV(s')]
    end
```

*Diagram: Data flow for Truncated Policy Iteration.*

Sources: [3 - Chapter 4 Value Iteration and Policy Iteration.pdf:20-23](), [Lecture slides/slidesContinuouslyUpdated/L4-Value iteration and policy iteration.pdf:19-20]()

## Comparison of Algorithms

| Feature | Value Iteration | Policy Iteration | Truncated Policy Iteration |
|:---|:---|:---|:---|
| **Primary Update** | Bellman Optimality Eq | Bellman Expectation Eq | Bellman Expectation (k steps) |
| **Policy Step** | Once at the end | Every iteration | Every iteration |
| **Convergence** | Faster per-iteration | Fewer total iterations | Tunable |
| **Complexity** | $O(\|A\| \cdot \|S\|^2)$ | $O(\|S\|^3)$ for eval | $O(j \cdot \|S\|^2)$ |

Sources: [3 - Chapter 4 Value Iteration and Policy Iteration.pdf:20-25](), [Lecture slides/slidesContinuouslyUpdated/L4-Value iteration and policy iteration.pdf:7-20]()

## Grid World Implementation Mapping

The algorithms described are applied to the `GridWorld` environment found in the repository. The following diagram maps the mathematical symbols to the implementation entities in the Python/MATLAB code.

```mermaid
graph TD
    subgraph "Natural Language / Math"
        State["State (s)"]
        Action["Action (a)"]
        Trans["p(s'|s,a)"]
        Reward["r(s,a)"]
    end

    subgraph "Code Entities (Python/MATLAB)"
        GW_Class["GridWorld Class (grid_world.py)"]
        State_Idx["state index / coordinate"]
        Act_Idx["action index (0-4)"]
        P_Matrix["Transition Matrix (MATLAB)"]
        R_Matrix["Reward Matrix (MATLAB)"]
    end

    State --> State_Idx
    Action --> Act_Idx
    Trans --> P_Matrix
    Reward --> R_Matrix
    GW_Class --> State_Idx
```

*Diagram: Mapping of MDP concepts to code entities.*

Sources: [src/grid_world.py:1-40](), [Lecture slides/slidesContinuouslyUpdated/L4-Value iteration and policy iteration.pdf:88-91]()

---

# Page: Monte Carlo Methods

# Monte Carlo Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3 - Chapter 5 Monte Carlo Methods.pdf](3 - Chapter 5 Monte Carlo Methods.pdf)
- [Lecture slides/slidesContinuouslyUpdated/L5-Monte Carlo methods.pdf](Lecture slides/slidesContinuouslyUpdated/L5-Monte Carlo methods.pdf)
- [Lecture slides/slidesForMyLectureVideos/L5-MC.pdf](Lecture slides/slidesForMyLectureVideos/L5-MC.pdf)

</details>



## Purpose and Scope
Monte Carlo (MC) methods are a class of model-free reinforcement learning algorithms that estimate value functions and optimize policies through complete episode sampling. Unlike Dynamic Programming, which requires a model of environment transitions (probabilities), MC methods learn directly from experience by averaging returns observed after visiting states or state-action pairs. This page details the algorithms covered in Chapter 5: MC Basic, MC Exploring Starts, and $\epsilon$-greedy methods.

## Mathematical Foundation
The core principle of MC methods is the estimation of the state-value function $v_\pi(s)$ or action-value function $q_\pi(s, a)$ by averaging the returns $G_t$ obtained from multiple episodes starting from or passing through those states.

### Return Calculation
The return $G_t$ is the discounted cumulative reward from time step $t$ until the end of the episode at time $T$:
$$G_t = R_{t+1} + \gamma R_{t+2} + \gamma^2 R_{t+3} + \dots + \gamma^{T-t-1} R_T$$
[3 - Chapter 5 Monte Carlo Methods.pdf:1-10]()

### Incremental Updates
To avoid storing all returns, MC methods often use an incremental update rule:
$$V(s) \leftarrow V(s) + \alpha [G_t - V(s)]$$
where $\alpha$ is a step-size parameter. For simple averaging, $\alpha = 1/N(s)$, where $N(s)$ is the visit count for state $s$.
[3 - Chapter 5 Monte Carlo Methods.pdf:10-20]()

## Monte Carlo Algorithms
The repository distinguishes between three primary MC variations based on how they handle exploration and data efficiency.

### 1. MC Basic
MC Basic is the simplest form of MC control. It follows the policy iteration framework but uses MC estimation for the policy evaluation step.
- **Evaluation**: For a fixed policy $\pi$, estimate $q_\pi(s, a)$ by starting episodes from $(s, a)$ and following $\pi$ thereafter.
- **Improvement**: Update the policy greedily: $\pi(s) = \arg\max_a Q(s, a)$.
- **Constraint**: It is computationally expensive because it requires a large number of episodes for every state-action pair to evaluate a single policy.
[Lecture slides/slidesContinuouslyUpdated/L5-Monte Carlo methods.pdf:12-20]() [Lecture slides/slidesForMyLectureVideos/L5-MC.pdf:12-20]()

### 2. MC Exploring Starts (MC ES)
MC ES improves efficiency by updating the policy and value function more frequently (Generalized Policy Iteration).
- **Exploring Starts**: To ensure all state-action pairs are visited, every $(s, a)$ must have a non-zero probability of being the start of an episode.
- **Data Efficiency**: Instead of evaluating a policy to completion, it updates the value and policy after every single episode.
[Lecture slides/slidesContinuouslyUpdated/L5-Monte Carlo methods.pdf:24-31]() [Lecture slides/slidesForMyLectureVideos/L5-MC.pdf:24-31]()

### 3. MC $\epsilon$-greedy
To remove the requirement for "Exploring Starts" (which may be impractical in many environments), $\epsilon$-greedy methods ensure continuous exploration by following a "soft" policy.
- **Behavior**: With probability $1-\epsilon$, the agent chooses the greedy action; with probability $\epsilon$, it chooses an action at random.
- **Convergence**: This ensures that all state-action pairs continue to be sampled without requiring specific starting conditions.
[Lecture slides/slidesContinuouslyUpdated/L5-Monte Carlo methods.pdf:32-44]() [Lecture slides/slidesForMyLectureVideos/L5-MC.pdf:32-44]()

## System Architecture and Code Entities

The following diagram bridges the mathematical concepts to the logical flow of an MC implementation, referencing the typical structure found in the repository's Grid World examples.

### Data Flow: Episode Sampling to Policy Update
```mermaid
graph TD
    subgraph "Natural Language Space"
        Policy["Policy (pi)"]
        Episode["Episode (Experience)"]
        Return["Return (G)"]
        Value["Action Value (Q)"]
    end

    subgraph "Code Entity Space"
        Step["grid_world.step()"]
        Trajectory["List of (s, a, r)"]
        Update["Incremental Update Loop"]
        Epsilon["epsilon_greedy_policy()"]
    end

    Policy -->|"generates"| Step
    Step -->|"collects"| Trajectory
    Trajectory -->|"calculates G"| Return
    Return -->|"updates"| Update
    Update -->|"modifies"| Value
    Value -->|"defines"| Epsilon
    Epsilon --> Policy
```
**Sources:** [Lecture slides/slidesContinuouslyUpdated/L5-Monte Carlo methods.pdf:1-44](), [3 - Chapter 5 Monte Carlo Methods.pdf:1-20]()

### MC Control Logic
This diagram represents the execution flow for a standard Monte Carlo Control algorithm (like MC ES or $\epsilon$-greedy).

```mermaid
sequenceDiagram
    participant Env as GridWorld
    participant Agent as MC_Agent
    participant Buffer as EpisodeBuffer

    Note over Agent: Initialize Q(s,a) and pi
    loop For each Episode
        Agent->>Env: Reset to Start State (or Exploring Start)
        loop Until Terminal State
            Agent->>Agent: Select Action a ~ pi(s)
            Agent->>Env: step(a)
            Env-->>Agent: return (s_next, reward)
            Agent->>Buffer: Store (s, a, reward)
        end
        Buffer-->>Agent: Return full Trajectory
        loop Backward through Trajectory
            Agent->>Agent: Calculate G = r + gamma * G
            Agent->>Agent: Update Q(s, a) incrementally
            Agent->>Agent: Improve pi(s) (Greedy or Epsilon-Greedy)
        end
        Agent->>Buffer: Clear Buffer
    end
```
**Sources:** [Lecture slides/slidesContinuouslyUpdated/L5-Monte Carlo methods.pdf:19-44](), [3 - Chapter 5 Monte Carlo Methods.pdf:10-25]()

## Comparison of MC Methods

| Feature | MC Basic | MC Exploring Starts | MC $\epsilon$-greedy |
| :--- | :--- | :--- | :--- |
| **Update Frequency** | After many episodes | After each episode | After each episode |
| **Exploration** | Exploring Starts | Exploring Starts | $\epsilon$-soft policy |
| **Efficiency** | Low | High | High |
| **Requirement** | Model of $S, A$ | Start at any $(s, a)$ | None (Model-free) |

**Sources:** [Lecture slides/slidesContinuouslyUpdated/L5-Monte Carlo methods.pdf:20, 31, 43](), [Lecture slides/slidesForMyLectureVideos/L5-MC.pdf:20, 31, 43]()

## Key Characteristics
- **No Bootstrapping**: MC methods do not update estimates based on other estimates (unlike TD learning). They rely on actual realized returns.
- **High Variance**: Because returns $G_t$ depend on many random actions and transitions until the end of an episode, the variance can be high.
- **Unbiased**: The expectation of the return is exactly the value function, making MC estimates unbiased.
- **Episodic Only**: MC methods can only be applied to episodic tasks where a terminal state is eventually reached.

**Sources:**
- [3 - Chapter 5 Monte Carlo Methods.pdf:1-27]()
- [Lecture slides/slidesContinuouslyUpdated/L5-Monte Carlo methods.pdf:1-44]()
- [Lecture slides/slidesForMyLectureVideos/L5-MC.pdf:1-44]()

---

# Page: Stochastic Approximation

# Stochastic Approximation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3 - Chapter 6 Stochastic Approximation.pdf](3 - Chapter 6 Stochastic Approximation.pdf)
- [Lecture slides/slidesContinuouslyUpdated/L6-Stochastic approximation.pdf](Lecture slides/slidesContinuouslyUpdated/L6-Stochastic approximation.pdf)
- [Lecture slides/slidesForMyLectureVideos/L6-Stochastic approximation and stochastic gradient descent.pdf](Lecture slides/slidesForMyLectureVideos/L6-Stochastic approximation and stochastic gradient descent.pdf)

</details>



## Purpose and Scope

This document describes stochastic approximation (SA) methods, which provide the mathematical foundation for many reinforcement learning algorithms. Stochastic approximation enables learning from noisy observations, allowing algorithms to iteratively estimate value functions or optimize policies through experience without requiring a model of the environment's dynamics [3 - Chapter 6 Stochastic Approximation.pdf:1-10]().

This page focuses on the core mathematical principles of stochastic approximation, including the Robbins-Monro and Kiefer-Wolfowitz algorithms, and their application in reinforcement learning as covered in Chapter 6 [3 - Chapter 6 Stochastic Approximation.pdf:15-20]().

## Mathematical Foundation

Stochastic approximation encompasses algorithms for finding zeros or extrema of functions that can only be observed with noise. This is the central challenge in RL, where we seek to solve the Bellman equation but only have access to sampled transitions and rewards [Lecture slides/slidesContinuouslyUpdated/L6-Stochastic approximation.pdf:7-13]().

### Robbins-Monro (RM) Algorithm

The Robbins-Monro algorithm is designed to find the root of an unknown function $g(w) = 0$. In the context of RL, this function often represents the Bellman error [Lecture slides/slidesContinuouslyUpdated/L6-Stochastic approximation.pdf:13-16](). The iterative update rule is:

```
w_{k+1} = w_k - α_k [g(w_k) + η_k]
```

Where:
- `w_k`: The estimate at iteration $k$ [Lecture slides/slidesContinuouslyUpdated/L6-Stochastic approximation.pdf:19-20]().
- `α_k`: Step size (learning rate) [Lecture slides/slidesContinuouslyUpdated/L6-Stochastic approximation.pdf:19-20]().
- `g(w_k) + η_k`: The noisy observation of the function at $w_k$, where $η_k$ is noise [Lecture slides/slidesContinuouslyUpdated/L6-Stochastic approximation.pdf:19-20]().

### Convergence Requirements

For the RM algorithm to converge to the true root $w^*$ with probability 1, the step size sequence $\{\alpha_k\}$ must satisfy the following conditions [Lecture slides/slidesContinuouslyUpdated/L6-Stochastic approximation.pdf:28-31]():

1.  **$\sum_{k=1}^{\infty} \alpha_k = \infty$**: The step sizes must be large enough to reach the root from any starting point.
2.  **$\sum_{k=1}^{\infty} \alpha_k^2 < \infty$**: The step sizes must eventually become small enough to suppress the cumulative effect of the noise $\eta_k$.

A common sequence satisfying these is $\alpha_k = 1/k$ [Lecture slides/slidesContinuouslyUpdated/L6-Stochastic approximation.pdf:32-33]().

### Kiefer-Wolfowitz Algorithm

While Robbins-Monro finds roots, the Kiefer-Wolfowitz algorithm is used for function optimization (finding maximums or minimums) when the gradient is not directly observable but must be estimated from noisy function values [3 - Chapter 6 Stochastic Approximation.pdf:20-25]().

## Stochastic Approximation Process

The general procedure of stochastic approximation algorithms in this codebase follows this iterative pattern:

```mermaid
graph TD
    node_init["initialize_w_0()"] --> node_sample["sample_noisy_observation(w_k)"]
    node_sample --> node_update["update_w_k_plus_1(α_k)"]
    node_update --> node_check{"check_convergence()"}
    node_check -- "false" --> node_sample
    node_check -- "true" --> node_result["return_w_star()"]
```
*Title: Stochastic Approximation Iterative Flow*
*Sources: [Lecture slides/slidesContinuouslyUpdated/L6-Stochastic approximation.pdf:19-20](), [3 - Chapter 6 Stochastic Approximation.pdf:15-18]()*

## Applications in Reinforcement Learning

### Mean Estimation as SA

The simplest application of SA is estimating the mean of a random variable $X$. If we want to find $w = E[X]$, this is equivalent to finding the root of $g(w) = w - E[X] = 0$. The RM update becomes the incremental mean formula [Lecture slides/slidesContinuouslyUpdated/L6-Stochastic approximation.pdf:32-37]():

```
w_{k+1} = w_k - α_k (w_k - x_k)
```
This is the mathematical basis for the value updates used throughout the repository.

### Stochastic Gradient Descent (SGD)

SGD is a special case of the Robbins-Monro algorithm applied to minimizing a loss function $J(w) = E[L(w, X)]$. Instead of using the true gradient $\nabla J(w)$, we use a noisy sample gradient $\nabla L(w, x_k)$ [Lecture slides/slidesContinuouslyUpdated/L6-Stochastic approximation.pdf:43-50]().

```mermaid
graph LR
    subgraph "Natural Language Space"
        direction_grad["Steepest Descent"]
        noise_obs["Noisy Sample"]
        step_size["Learning Rate"]
    end

    subgraph "Code Entity Space"
        direction_grad -- "implements" --> func_SGD["stochastic_gradient_descent()"]
        noise_obs -- "modeled as" --> var_eta["η_k (noise_term)"]
        step_size -- "represented by" --> alpha_k["α_k"]
    end
```
*Title: Mapping Gradient Concepts to SA Framework*
*Sources: [Lecture slides/slidesContinuouslyUpdated/L6-Stochastic approximation.pdf:43-50](), [Lecture slides/slidesForMyLectureVideos/L6-Stochastic approximation and stochastic gradient descent.pdf:41-44]()*

### Connection to TD Learning

Temporal Difference (TD) learning is a stochastic approximation method for solving the Bellman equation $V = T(V)$. The TD(0) update:
`V(s) ← V(s) + α[r + γV(s') - V(s)]`
is an SA algorithm where $r + γV(s') - V(s)$ is a noisy observation of the Bellman error [3 - Chapter 6 Stochastic Approximation.pdf:27-28]().

## Comparison of Gradient Methods

The repository distinguishes between different gradient-based SA approaches, focusing on the trade-off between noise and computation [Lecture slides/slidesContinuouslyUpdated/L6-Stochastic approximation.pdf:73-74]():

| Method | Gradient Estimate | Noise Level | Convergence Speed |
| :--- | :--- | :--- | :--- |
| **Batch Gradient Descent (BGD)** | Exact (uses all data) | Zero | Slow per iteration, high memory |
| **Mini-batch GD (MBGD)** | Reduced variance | Low to Medium | Balanced |
| **Stochastic GD (SGD)** | Single sample | High | Fast per iteration, high variance |

## Relationship to Other Learning Paradigms

Stochastic approximation bridges different learning approaches in reinforcement learning by providing a unified convergence framework [Lecture slides/slidesContinuouslyUpdated/L6-Stochastic approximation.pdf:1-5]().

```mermaid
graph LR
    MC["Monte Carlo (Chapter 5)"] -- "Uses RM for Mean Estimation" --> SA["Stochastic Approximation (Chapter 6)"]
    DP["Dynamic Programming (Chapter 4)"] -- "Defines Target Roots (Bellman)" --> SA
    SA -- "Provides Update Rules" --> TD["Temporal Difference (Chapter 7)"]
    SA -- "Provides Gradient Framework" --> PG["Policy Gradient (Chapter 9)"]
```
*Title: Relationship Between Learning Paradigms and SA*
*Sources: [Lecture slides/slidesContinuouslyUpdated/L6-Stochastic approximation.pdf:1-5](), [3 - Chapter 6 Stochastic Approximation.pdf:10-15](), [Lecture slides/slidesForMyLectureVideos/L6-Stochastic approximation and stochastic gradient descent.pdf:12-16]()*

## Summary

Stochastic approximation provides the mathematical framework that explains why reinforcement learning algorithms converge despite learning from noisy, sampled experiences. It allows for the transition from model-based methods (DP) to model-free methods (TD and Policy Gradients) by treating the environment as a source of noisy samples for a root-finding or optimization process [3 - Chapter 6 Stochastic Approximation.pdf:28-29]().

Sources:
- [3 - Chapter 6 Stochastic Approximation.pdf:1-29]()
- [Lecture slides/slidesContinuouslyUpdated/L6-Stochastic approximation.pdf:1-80]()
- [Lecture slides/slidesForMyLectureVideos/L6-Stochastic approximation and stochastic gradient descent.pdf:1-98]()

---

# Page: Temporal-Difference Methods

# Temporal-Difference Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3 - Chapter 7 Temporal-Difference Methods.pdf](3 - Chapter 7 Temporal-Difference Methods.pdf)
- [Lecture slides/slidesContinuouslyUpdated/L7-Temporal-Difference Learning.pdf](Lecture slides/slidesContinuouslyUpdated/L7-Temporal-Difference Learning.pdf)
- [Lecture slides/slidesForMyLectureVideos/L7-Temporal-difference learning.pdf](Lecture slides/slidesForMyLectureVideos/L7-Temporal-difference learning.pdf)

</details>



## Purpose and Scope

This page details Temporal-Difference (TD) learning methods as covered in Chapter 7 of the "Mathematical Foundation of Reinforcement Learning". TD methods represent a central pillar of reinforcement learning, effectively bridging the gap between Dynamic Programming (DP) and Monte Carlo (MC) methods. They combine the sampling approach of MC (learning from raw experience without a model) with the bootstrapping technique of DP (updating estimates based on other learned estimates) [3 - Chapter 7 Temporal-Difference Methods.pdf:1-30]().

The primary algorithms discussed include TD(0) for state-value prediction, and Sarsa, Expected Sarsa, Q-learning, and Double Q-learning for control [Lecture slides/slidesContinuouslyUpdated/L7-Temporal-Difference Learning.pdf:1-44]().

## Fundamentals of TD Learning

TD learning is a model-free approach that updates value estimates at every time step rather than waiting for the end of an episode.

### The TD Error and Update Rule
The core of TD learning is the **TD error** ($\delta_t$), which represents the discrepancy between the current estimate of a state's value and a more accurate "target" estimate derived from the immediate reward and the next state's value [3 - Chapter 7 Temporal-Difference Methods.pdf:1-30]().

For state values $V(s)$:
1.  **TD Target**: $R_{t+1} + \gamma V(S_{t+1})$
2.  **TD Error**: $\delta_t = R_{t+1} + \gamma V(S_{t+1}) - V(S_t)$
3.  **Update Rule**: $V(S_t) \leftarrow V(S_t) + \alpha \delta_t$

### Relationship to DP and MC
TD methods sit on a spectrum of reinforcement learning techniques defined by their use of sampling and bootstrapping.

| Feature | Dynamic Programming (DP) | Monte Carlo (MC) | Temporal Difference (TD) |
| :--- | :--- | :--- | :--- |
| **Model** | Requires Model ($p(s'\|s,a)$) | Model-Free | Model-Free |
| **Sampling** | No (Full Expectation) | Yes (Sample Episodes) | Yes (Sample Steps) |
| **Bootstrapping** | Yes | No | Yes |
| **Update Time** | Offline | End of Episode | Every Step (Online) |

**Sources:** [Lecture slides/slidesContinuouslyUpdated/L7-Temporal-Difference Learning.pdf:36-43](), [3 - Chapter 7 Temporal-Difference Methods.pdf:1-30]()

## TD Prediction and Control Algorithms

### TD(0): State Value Prediction
TD(0) is the simplest form of TD learning, used to estimate the state-value function $V_\pi$ for a fixed policy $\pi$ [Lecture slides/slidesContinuouslyUpdated/L7-Temporal-Difference Learning.pdf:12-16]().

### Sarsa: On-Policy Control
Sarsa (State-Action-Reward-State-Action) learns the action-value function $Q(s,a)$ by following a specific policy (typically $\epsilon$-greedy) and updating the value based on the actual next action taken [Lecture slides/slidesContinuouslyUpdated/L7-Temporal-Difference Learning.pdf:18-20]().

**Update Rule:**
$$Q(S_t, A_t) \leftarrow Q(S_t, A_t) + \alpha [R_{t+1} + \gamma Q(S_{t+1}, A_{t+1}) - Q(S_t, A_t)]$$

### Q-Learning: Off-Policy Control
Q-learning is an off-policy algorithm that learns the optimal action-value function $Q^*$ regardless of the agent's behavior policy. It uses the maximum possible Q-value of the next state for the update target [Lecture slides/slidesContinuouslyUpdated/L7-Temporal-Difference Learning.pdf:28-32]().

**Update Rule:**
$$Q(S_t, A_t) \leftarrow Q(S_t, A_t) + \alpha [R_{t+1} + \gamma \max_{a} Q(S_{t+1}, a) - Q(S_t, A_t)]$$

### Expected Sarsa
Expected Sarsa is a variation of Sarsa that uses the expected value of the next state-action pair under the current policy, rather than a single sample $A_{t+1}$. This reduces variance caused by the selection of the next action [Lecture slides/slidesForMyLectureVideos/L7-Temporal-difference learning.pdf:24-25]().

**Sources:** [Lecture slides/slidesContinuouslyUpdated/L7-Temporal-Difference Learning.pdf:1-44](), [Lecture slides/slidesForMyLectureVideos/L7-Temporal-difference learning.pdf:1-50]()

## Implementation and Data Flow

The following diagrams illustrate how the mathematical concepts of TD learning map to the logical execution flow and code entities within the RL framework.

### TD Algorithm Execution Flow
This diagram shows the transition from Natural Language concepts to the mathematical operations performed in the code logic.

```mermaid
flowchart TD
    subgraph "Natural Language Process"
        Start["Start Episode"]
        Observe["Observe State S"]
        Act["Choose Action A (ε-greedy)"]
        Step["Execute Step in Environment"]
        Learn["Update Value Estimate (TD Update)"]
    end

    subgraph "Code & Math Logic"
        direction TB
        S_init["S = env.reset()"]
        A_select["A = policy.get_action(S)"]
        Env_step["R, S_next = env.step(A)"]
        
        subgraph "Update_Target_Calculation"
            Sarsa_Target["Target = R + gamma * Q(S_next, A_next)"]
            QLearn_Target["Target = R + gamma * max(Q(S_next, :))"]
        end
        
        Q_Update["Q(S,A) = Q(S,A) + alpha * (Target - Q(S,A))"]
    end

    Start --> S_init
    Observe --> A_select
    Act --> Env_step
    Step --> Update_Target_Calculation
    Learn --> Q_Update
```
**Sources:** [Lecture slides/slidesContinuouslyUpdated/L7-Temporal-Difference Learning.pdf:18-32](), [3 - Chapter 7 Temporal-Difference Methods.pdf:1-30]()

### TD Control Spectrum: On-Policy vs Off-Policy
This diagram maps the different update targets used by Sarsa and Q-Learning, illustrating the "Code Entity" differences in how they handle the next state $S_{t+1}$.

```mermaid
graph TD
    subgraph "TD_Control_Algorithms"
        Sarsa["Sarsa (On-Policy)"]
        ExpSarsa["Expected Sarsa"]
        QLearn["Q-Learning (Off-Policy)"]
    end

    subgraph "Update_Logic_Target_Calculation"
        direction TB
        Sarsa_Logic["Uses actual next action: Q(S_next, A_next)"]
        ExpSarsa_Logic["Uses expectation: sum(pi(a|S_next) * Q(S_next, a))"]
        QLearn_Logic["Uses greedy choice: max(Q(S_next, :))"]
    end

    Sarsa --> Sarsa_Logic
    ExpSarsa --> ExpSarsa_Logic
    QLearn --> QLearn_Logic

    subgraph "Code_Hyperparameters"
        Alpha["alpha (learning_rate)"]
        Gamma["gamma (discount_factor)"]
        Epsilon["epsilon (exploration_rate)"]
    end

    Sarsa_Logic -.-> Alpha
    QLearn_Logic -.-> Gamma
```
**Sources:** [Lecture slides/slidesContinuouslyUpdated/L7-Temporal-Difference Learning.pdf:19-32](), [Lecture slides/slidesForMyLectureVideos/L7-Temporal-difference learning.pdf:25-37]()

## Multi-step TD: n-step Sarsa
n-step methods generalize TD(0) and Sarsa by looking ahead $n$ steps before bootstrapping. This provides a bridge between one-step TD and Monte Carlo methods [Lecture slides/slidesContinuouslyUpdated/L7-Temporal-Difference Learning.pdf:24-26]().

- **n=1**: Standard Sarsa/TD(0)
- **n=∞**: Monte Carlo
- **Intermediate n**: Balances bias (from bootstrapping) and variance (from sampling).

## Summary Table of TD Methods

| Algorithm | Type | Target Formula ($G_t$) | Key Characteristic |
| :--- | :--- | :--- | :--- |
| **TD(0)** | Prediction | $R_{t+1} + \gamma V(S_{t+1})$ | Learns state values $V(s)$ |
| **Sarsa** | On-Policy | $R_{t+1} + \gamma Q(S_{t+1}, A_{t+1})$ | Learns $Q$ for current policy |
| **Expected Sarsa** | On-Policy | $R_{t+1} + \gamma \sum_a \pi(a\|S_{t+1}) Q(S_{t+1}, a)$ | Reduces variance vs Sarsa |
| **Q-Learning** | Off-Policy | $R_{t+1} + \gamma \max_a Q(S_{t+1}, a)$ | Learns $Q^*$ directly |
| **Double Q-Learning**| Off-Policy | Uses two Q-tables ($Q_1, Q_2$) | Decouples action selection from evaluation to avoid maximization bias |

**Sources:** [Lecture slides/slidesContinuouslyUpdated/L7-Temporal-Difference Learning.pdf:36-43](), [Lecture slides/slidesForMyLectureVideos/L7-Temporal-difference learning.pdf:32-40]()

---

# Page: Value Function Methods

# Value Function Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3 - Chapter 8 Value Function Methods.pdf](3 - Chapter 8 Value Function Methods.pdf)
- [4 - Appendix.pdf](4 - Appendix.pdf)
- [Lecture slides/slidesContinuouslyUpdated/L8-Value function methods.pdf.pdf](Lecture slides/slidesContinuouslyUpdated/L8-Value function methods.pdf.pdf)
- [Lecture slides/slidesForMyLectureVideos/L8_Value function approximation.pdf](Lecture slides/slidesForMyLectureVideos/L8_Value function approximation.pdf)

</details>



## Purpose and Scope
This document details value function methods as presented in Chapter 8 of the Mathematical Foundation of Reinforcement Learning. It covers the transition from tabular methods to function approximation, the mechanics of Deep Q-Networks (DQN), and the use of experience replay. These methods are essential for scaling RL to large or continuous state spaces where tabular representations are infeasible [3 - Chapter 8 Value Function Methods.pdf:1-13]().

## From Tabular to Function Approximation
In previous chapters, value functions were represented as tables (e.g., in `src/grid_world.py`). However, as the state space $S$ grows, tabular methods suffer from the "curse of dimensionality." Value function methods address this by approximating the value function $v(s, w)$ or $q(s, a, w)$ using a parameterized function, where $w$ represents the learnable weights [Lecture slides/slidesContinuouslyUpdated/L8-Value function methods.pdf.pdf:7-13]().

### Objective Function
To learn the parameters $w$, we define a Mean Squared Error (MSE) objective function that measures the distance between the approximate value and the "true" or target value:
$$J(w) = \mathbb{E}[(v_{\pi}(s) - \hat{v}(s, w))^2]$$
In practice, since $v_{\pi}(s)$ is unknown, it is replaced by a target such as the Monte Carlo return or a TD target [Lecture slides/slidesContinuouslyUpdated/L8-Value function methods.pdf.pdf:19-21]().

### Optimization via Stochastic Gradient Descent (SGD)
The parameters $w$ are updated in the direction that minimizes the objective function:
$$w_{t+1} = w_t + \alpha [Target - \hat{v}(s_t, w_t)] \nabla_w \hat{v}(s_t, w_t)$$
Where $\nabla_w \hat{v}(s_t, w_t)$ is the gradient of the function with respect to its weights [Lecture slides/slidesContinuouslyUpdated/L8-Value function methods.pdf.pdf:24-26]().

## Deep Q-Learning (DQN)
Deep Q-Learning extends Q-learning by using a Deep Neural Network (DNN) as the function approximator for the action-value function $Q(s, a, w)$.

### Key Innovations in DQN
To stabilize the training of deep neural networks in RL, DQN introduces two critical mechanisms:
1.  **Experience Replay**: Breaks the temporal correlation between consecutive samples by storing transitions $(s, a, r, s')$ in a buffer and sampling mini-batches for training [3 - Chapter 8 Value Function Methods.pdf:41-45]().
2.  **Target Network**: Uses a separate set of weights $w^-$ to calculate the TD target, which is updated less frequently than the main network weights $w$. This prevents the "moving target" problem [Lecture slides/slidesContinuouslyUpdated/L8-Value function methods.pdf.pdf:67-72]().

### Data Flow in Value Function Approximation
The following diagram maps the mathematical flow to the conceptual entities involved in function approximation.

**Figure: Value Function Approximation Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Env["Environment State"]
        Target["TD Target Calculation"]
        Loss["Loss Computation (MSE)"]
        Grad["Gradient Descent Update"]
    end

    subgraph "Code Entity Space"
        StateVec["State Feature Vector (phi)"]
        QNet["Neural Network / Linear Model (w)"]
        Buffer["Experience Replay Buffer"]
        Optimizer["SGD / Adam Optimizer"]
    end

    Env --> StateVec
    StateVec --> QNet
    QNet --> Loss
    Target --> Loss
    Loss --> Optimizer
    Optimizer --> Grad
    Grad --> QNet
    Buffer -.->|Sample Batch| Target
```
Sources: [Lecture slides/slidesContinuouslyUpdated/L8-Value function methods.pdf.pdf:24-33](), [3 - Chapter 8 Value Function Methods.pdf:31-38]().

## SARSA and Q-Learning with Function Approximation
The tabular update rules are adapted for function approximation by incorporating gradients.

| Algorithm | Update Target ($Y_t$) | Weight Update Rule |
| :--- | :--- | :--- |
| **SARSA** | $r_{t+1} + \gamma \hat{q}(s_{t+1}, a_{t+1}, w_t)$ | $w \leftarrow w + \alpha [Y_t - \hat{q}(s_t, a_t, w)] \nabla_w \hat{q}(s_t, a_t, w)$ |
| **Q-Learning** | $r_{t+1} + \gamma \max_{a} \hat{q}(s_{t+1}, a, w_t)$ | $w \leftarrow w + \alpha [Y_t - \hat{q}(s_t, a_t, w)] \nabla_w \hat{q}(s_t, a_t, w)$ |

Sources: [Lecture slides/slidesContinuouslyUpdated/L8-Value function methods.pdf.pdf:55-63](), [Lecture slides/slidesForMyLectureVideos/L8_Value function approximation.pdf:55-65]().

## System Architecture: Deep Q-Learning
The interaction between the agent, the replay buffer, and the dual-network architecture is visualized below.

**Figure: DQN System Interaction**
```mermaid
sequenceDiagram
    participant Agent
    participant ReplayBuffer
    participant MainNetwork
    participant TargetNetwork

    Agent->>ReplayBuffer: Store transition (s, a, r, s')
    Note over ReplayBuffer: Accumulate enough samples
    ReplayBuffer->>MainNetwork: Sample Mini-batch
    TargetNetwork->>MainNetwork: Provide Q(s', a', w-) for Target
    MainNetwork->>MainNetwork: Compute Loss & Update weights (w)
    Note over MainNetwork, TargetNetwork: Periodically sync w- = w
```
Sources: [3 - Chapter 8 Value Function Methods.pdf:41-45](), [Lecture slides/slidesContinuouslyUpdated/L8-Value function methods.pdf.pdf:67-70]().

## Implementation Considerations
While the repository provides core logic in PDF format, the mathematical implementation follows these steps:
*   **State Representation**: Converting grid coordinates $(x, y)$ into feature vectors (e.g., one-hot encoding or polynomial features) [Lecture slides/slidesForMyLectureVideos/L8_Value function approximation.pdf:31-35]().
*   **Exploration**: Using $\epsilon$-greedy strategies where $\epsilon$ is often decayed over time to transition from exploration to exploitation [Lecture slides/slidesContinuouslyUpdated/L8-Value function methods.pdf.pdf:83-85]().
*   **Convergence**: Theoretical analysis in Chapter 8 suggests that while linear function approximation with TD(0) converges under certain conditions, non-linear approximation (deep learning) lacks the same guarantees but performs well in practice [3 - Chapter 8 Value Function Methods.pdf:49-51]().

Sources: [3 - Chapter 8 Value Function Methods.pdf:41-51](), [Lecture slides/slidesContinuouslyUpdated/L8-Value function methods.pdf.pdf:12-37]().

---

# Page: Policy Gradient Methods

# Policy Gradient Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3 - Chapter 9 Policy Gradient Methods.pdf](3 - Chapter 9 Policy Gradient Methods.pdf)
- [Lecture slides/slidesContinuouslyUpdated/L9-Policy gradient methods.pdf](Lecture slides/slidesContinuouslyUpdated/L9-Policy gradient methods.pdf)
- [Lecture slides/slidesForMyLectureVideos/L9_Policy gradient.pdf](Lecture slides/slidesForMyLectureVideos/L9_Policy gradient.pdf)

</details>



## Purpose and Scope

This page documents the policy gradient methods as presented in the Mathematical Foundation of Reinforcement Learning repository. Policy gradient methods are a class of reinforcement learning algorithms that directly optimize the policy parameters $\theta$ using gradient ascent on an expected return metric, without necessarily maintaining a value function for action selection. These methods are covered extensively in Chapter 9 of the book and the corresponding lecture slides [3 - Chapter 9 Policy Gradient Methods.pdf:1-32](), [Lecture slides/slidesContinuouslyUpdated/L9-Policy gradient methods.pdf:1-53]().

## Key Concepts and Metrics

Policy gradient methods seek to maximize a performance metric $J(\theta)$ by adjusting the parameters of a stochastic policy $\pi(a|s, \theta)$. The repository defines two primary metrics for optimization:

1.  **Average Value**: The expected state value under the stationary distribution of the policy [Lecture slides/slidesContinuouslyUpdated/L9-Policy gradient methods.pdf:18-20]().
2.  **Average Reward**: The long-term average reward per time step [Lecture slides/slidesContinuouslyUpdated/L9-Policy gradient methods.pdf:24-26]().

The optimization process follows the gradient ascent rule:
$$\theta_{t+1} = \theta_t + \alpha \nabla_\theta J(\theta_t)$$
where $\alpha$ is the learning rate [Lecture slides/slidesContinuouslyUpdated/L9-Policy gradient methods.pdf:43-44]().

### Natural Language to Code Entity Mapping: Metrics
| Concept | Mathematical Symbol | Code Context / Slide Reference |
| :--- | :--- | :--- |
| Policy Parameters | $\theta$ | `theta` in optimization loops |
| Performance Metric | $J(\theta)$ | Objective function for Gradient Ascent |
| Policy Gradient | $\nabla_\theta J(\theta)$ | Estimated via REINFORCE or Theorem |
| Score Function | $\nabla_\theta \ln \pi(a|s, \theta)$ | Gradient of the log-policy |

Sources: [Lecture slides/slidesContinuouslyUpdated/L9-Policy gradient methods.pdf:12-44](), [3 - Chapter 9 Policy Gradient Methods.pdf:1-32]()

## Policy Gradient Theorem

The Policy Gradient Theorem provides a simplified expression for the gradient of the performance metric that does not require the derivative of the state distribution [3 - Chapter 9 Policy Gradient Methods.pdf:15-18](). The gradient is expressed as:
$$\nabla_\theta J(\theta) = \sum_{s \in \mathcal{S}} d^\pi(s) \sum_{a \in \mathcal{A}} \nabla_\theta \pi(a|s, \theta) Q^\pi(s, a)$$
This is equivalent to the expectation form:
$$\nabla_\theta J(\theta) = \mathbb{E}_{\pi} [\nabla_\theta \ln \pi(a|s, \theta) Q^\pi(s, a)]$$

### Data Flow: Gradient Estimation
The following diagram illustrates how the gradient is derived from environment interactions and the parameterized policy.

```mermaid
graph TD
    subgraph "Gradient Calculation Flow"
        direction TB
        S["State s"] --> Pi["Policy π(a|s,θ)"]
        Pi --> A["Action a"]
        A --> Env["Environment (grid_world.py)"]
        Env --> R["Reward r"]
        Env --> NS["Next State s'"]
        
        Pi --> Score["Score Function: ∇ln π(a|s,θ)"]
        R --> Q["Q-Value Estimate (G_t or Critic)"]
        
        Score --> Mult["Multiply"]
        Q --> Mult
        Mult --> Grad["Estimated Gradient ∇J(θ)"]
    end
```
Sources: [Lecture slides/slidesContinuouslyUpdated/L9-Policy gradient methods.pdf:36-38](), [3 - Chapter 9 Policy Gradient Methods.pdf:1-18]()

## REINFORCE Algorithm

REINFORCE is a Monte Carlo policy gradient algorithm that uses the total return $G_t$ as an unbiased estimate of $Q^\pi(s, a)$ [Lecture slides/slidesForMyLectureVideos/L9_Policy gradient.pdf:24-26]().

### Implementation Logic
1.  **Generate Episode**: Sample a sequence $s_0, a_0, r_1, \dots, s_T$ using the current policy $\pi(\cdot|\cdot, \theta)$.
2.  **Calculate Returns**: For each step $t$, compute $G_t = \sum_{k=t}^{T-1} \gamma^{k-t} r_{k+1}$.
3.  **Update Policy**:
    $$\theta \leftarrow \theta + \alpha \gamma^t G_t \nabla_\theta \ln \pi(a_t|s_t, \theta)$$

### REINFORCE Algorithm Flow
```mermaid
graph TD
    subgraph "REINFORCE_Loop"
        Start["Initialize θ"] --> Sample["Sample Episode via π_θ"]
        Sample --> Return["Compute G_t (Cumulative Reward)"]
        Return --> GradUpdate["Update θ: θ + α G_t ∇ln π"]
        GradUpdate --> Convergence{"Converged?"}
        Convergence -- "No" --> Sample
        Convergence -- "Yes" --> End["Final Policy"]
    end
    
    subgraph "Code Entities"
        Sample -- "Uses" --> GW["GridWorld Class"]
        GradUpdate -- "Uses" --> SM["Soft-max Function"]
    end
```
Sources: [Lecture slides/slidesForMyLectureVideos/L9_Policy gradient.pdf:24-26](), [3 - Chapter 9 Policy Gradient Methods.pdf:15-20]()

## Variance Reduction: Baselines

To reduce the high variance inherent in Monte Carlo estimates like REINFORCE, a baseline $b(s)$ is introduced. The baseline does not change the expectation of the gradient but reduces its variance [3 - Chapter 9 Policy Gradient Methods.pdf:25-30](). The update becomes:
$$\nabla_\theta J(\theta) = \mathbb{E}_{\pi} [\nabla_\theta \ln \pi(a|s, \theta) (Q^\pi(s, a) - b(s))]$$
A common choice for the baseline is the state-value function $V^\pi(s)$, which leads to the advantage function $A^\pi(s, a) = Q^\pi(s, a) - V^\pi(s)$.

### Policy Parameterization: Soft-max
For discrete action spaces, the policy is typically parameterized using the soft-max function [3 - Chapter 9 Policy Gradient Methods.pdf:10-12]():
$$\pi(a|s, \theta) = \frac{e^{h(s, a, \theta)}}{\sum_{b} e^{h(s, b, \theta)}}$$
where $h(s, a, \theta)$ are action preferences (logits). The gradient of the log-policy (score function) for soft-max is:
$$\nabla_\theta \ln \pi(a|s, \theta) = \phi(s, a) - \mathbb{E}_{\pi}[\phi(s, \cdot)]$$
where $\phi(s, a)$ is the feature vector for the state-action pair.

## Comparison of Methods

| Feature | REINFORCE | REINFORCE with Baseline | Actor-Critic (Ch. 10) |
| :--- | :--- | :--- | :--- |
| **Variance** | High | Medium | Low |
| **Bias** | Zero (Unbiased) | Zero (Unbiased) | High (due to bootstrapping) |
| **Update Frequency** | Episode-end | Episode-end | Step-by-step |
| **Requirement** | Complete Trajectories | Complete Trajectories | Value Function (Critic) |

Sources: [3 - Chapter 9 Policy Gradient Methods.pdf:1-32](), [Lecture slides/slidesContinuouslyUpdated/L9-Policy gradient methods.pdf:48-50]()

## Implementation Summary

In the context of the repository's Grid World environment, policy gradient methods are implemented by:
1.  Representing the policy $\pi$ as a parameterized function (e.g., action preferences $h(s, a, \theta)$).
2.  Using the `GridWorld` environment to sample trajectories [Lecture slides/slidesContinuouslyUpdated/L9-Policy gradient methods.pdf:142-143]().
3.  Calculating the log-gradient (score function) of the soft-max policy based on features.
4.  Applying the gradient ascent update rule to the policy parameters `theta`.

Sources: [3 - Chapter 9 Policy Gradient Methods.pdf:1-32](), [Lecture slides/slidesContinuouslyUpdated/L9-Policy gradient methods.pdf:1-53]()

---

# Page: Actor-Critic Methods

# Actor-Critic Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3 - Chapter 10 Actor-Critic Methods.pdf](3 - Chapter 10 Actor-Critic Methods.pdf)
- [Lecture slides/slidesContinuouslyUpdated/L10-Actor Critic.pdf](Lecture slides/slidesContinuouslyUpdated/L10-Actor Critic.pdf)
- [Lecture slides/slidesForMyLectureVideos/L10_Actor Critic.pdf](Lecture slides/slidesForMyLectureVideos/L10_Actor Critic.pdf)

</details>



## Purpose and Scope

This document explains Actor-Critic methods, a family of reinforcement learning algorithms that combine policy-based and value-based approaches, as covered in **Chapter 10** of the book. Actor-Critic methods represent an advanced technique that builds upon both Policy Gradient Methods ([3.6]()) and Value Function Methods ([3.5]()). By maintaining separate components for policy improvement (actor) and value estimation (critic), these methods achieve more stable learning and better performance in complex environments [3 - Chapter 10 Actor-Critic Methods.pdf:1-7]().

## Conceptual Overview

Actor-Critic methods maintain two key components:

1.  **Actor**: Maintains and updates a policy $\pi(a|s, \theta)$ that determines which actions to take.
2.  **Critic**: Evaluates the actor's decisions by estimating value functions (state-value $V$ or action-value $Q$).

This dual architecture leverages the complementary strengths of both components: the actor handles the action selection in potentially continuous spaces, while the critic reduces variance by providing a baseline for policy updates [Lecture slides/slidesContinuouslyUpdated/L10-Actor Critic.pdf:6-13]().

### Natural Language to Code Entity Mapping

The following diagram bridges the conceptual components of Actor-Critic methods to the theoretical entities described in the text and slides.

```mermaid
graph TD
    subgraph "Conceptual Space"
        Actor["Actor (Policy Improvement)"]
        Critic["Critic (Policy Evaluation)"]
        Env["Environment (MDP)"]
    end

    subgraph "Code & Formula Entity Space"
        Policy["pi(a|s, theta)"]
        ValueFunc["v(s, w) or q(s, a, w)"]
        TDError["delta_t (TD Error)"]
        GradLog["grad_theta ln pi(a|s, theta)"]
    end

    Actor --- Policy
    Actor --- GradLog
    Critic --- ValueFunc
    Critic --- TDError
    
    Policy -- "Select Action a_t" --> Env
    Env -- "Reward r_t, Next State s_t+1" --> Critic
    TDError -- "Update Signal" --> Actor
```
Sources: [Lecture slides/slidesContinuouslyUpdated/L10-Actor Critic.pdf:6-16](), [3 - Chapter 10 Actor-Critic Methods.pdf:1-7]()

## The Simplest Actor-Critic (QAC)

The basic Actor-Critic algorithm, often called Q-Actor-Critic (QAC), uses the action-value function $Q(s, a, w)$ as the critic.

*   **Critic Update**: The critic approximates $Q_\pi(s, a)$ using SARSA-like updates:
    $w_{t+1} = w_t + \alpha_w [r_{t+1} + \gamma Q(s_{t+1}, a_{t+1}, w_t) - Q(s_t, a_t, w_t)] \nabla_w Q(s_t, a_t, w_t)$
*   **Actor Update**: The actor updates the policy parameters $\theta$ using the Policy Gradient Theorem:
    $\theta_{t+1} = \theta_t + \alpha_\theta Q(s_t, a_t, w_t) \nabla_\theta \ln \pi(a_t|s_t, \theta_t)$

Sources: [Lecture slides/slidesContinuouslyUpdated/L10-Actor Critic.pdf:6-11]()

## Advantage Actor-Critic (A2C)

To reduce the variance of the policy gradient, a baseline is introduced. The most common baseline is the state-value function $V(s, w)$. The difference $A(s, a) = Q(s, a) - V(s)$ is known as the **Advantage Function**.

In practice, the TD error $\delta_t$ serves as an unbiased estimate of the advantage:
$$\delta_t = r_{t+1} + \gamma V(s_{t+1}, w) - V(s_t, w)$$

### A2C Algorithm Flow
The following sequence illustrates the data flow where the Critic provides the Advantage signal to the Actor.

```mermaid
sequenceDiagram
    participant S as State s_t
    participant A as Actor pi(a|s, theta)
    participant E as Environment
    participant C as Critic v(s, w)

    S->>A: Input State
    A->>E: Action a_t
    E->>C: Reward r_t+1, Next State s_t+1
    C->>C: Compute TD Error: delta_t = r + gamma*v(s_next) - v(s)
    C->>A: Provide delta_t (Advantage)
    A->>A: Update theta using delta_t * grad(log_pi)
    C->>C: Update w using delta_t * grad(v)
```
Sources: [Lecture slides/slidesContinuouslyUpdated/L10-Actor Critic.pdf:12-26]()

## Off-Policy Actor-Critic

Off-policy learning allows the agent to learn from a behavior policy $\beta(a|s)$ different from the target policy $\pi(a|s, \theta)$. This is achieved using **Importance Sampling**.

### Importance Sampling (IS)
The importance weight is defined as:
$$\rho_t = \frac{\pi(a_t|s_t, \theta)}{\beta(a_t|s_t)}$$

The policy gradient update becomes:
$$\theta_{t+1} = \theta_t + \alpha_\theta \rho_t \delta_t \nabla_\theta \ln \pi(a_t|s_t, \theta_t)$$

Sources: [Lecture slides/slidesContinuouslyUpdated/L10-Actor Critic.pdf:28-44]()

## Deterministic Actor-Critic (DPG)

For continuous action spaces, a deterministic policy $\mu(s, \theta)$ can be more efficient than a stochastic one. The **Deterministic Policy Gradient (DPG)** theorem provides the update rule:

$$\nabla_\theta J(\theta) = \mathbb{E}_{s \sim \rho^\mu} [\nabla_\theta \mu(s, \theta) \nabla_a Q^\mu(s, a)|_{a=\mu(s, \theta)}]$$

| Feature | Stochastic Actor-Critic | Deterministic Actor-Critic (DPG) |
| :--- | :--- | :--- |
| **Action** | Sampled from $\pi(a\|s, \theta)$ | Computed as $a = \mu(s, \theta)$ |
| **Gradient** | Uses $\nabla \ln \pi$ | Uses $\nabla_a Q \cdot \nabla_\theta \mu$ |
| **Exploration** | Built-in (stochasticity) | Requires noise (e.g., Ornstein-Uhlenbeck) |

Sources: [Lecture slides/slidesContinuouslyUpdated/L10-Actor Critic.pdf:48-56]()

## Implementation Summary

When implementing these methods in the context of the repository's `GridWorld` environment:

1.  **Actor Component**: Encapsulates the policy parameters $\theta$. It includes a forward pass to get action probabilities and an update method implementing the policy gradient theorem.
2.  **Critic Component**: Encapsulates value parameters $w$. It computes the TD error $\delta_t$ used by both itself and the Actor.
3.  **Data Flow**: In each step, the `GridWorld` environment provides the current state, the Actor selects an action, and the environment returns the reward and next state, which are fed into the Critic to generate the learning signal.

```mermaid
graph LR
    subgraph "Algorithm Components"
        AC_Agent["Actor-Critic Agent"]
        Critic_Net["Critic (Value Approx)"]
        Actor_Net["Actor (Policy Approx)"]
    end

    subgraph "GridWorld Environment"
        GW["grid_world.py"]
    end

    AC_Agent -- "get_action(s)" --> Actor_Net
    AC_Agent -- "step(a)" --> GW
    GW -- "r, s_next" --> AC_Agent
    AC_Agent -- "eval(s, r, s_next)" --> Critic_Net
    Critic_Net -- "delta_t" --> Actor_Net
```
Sources: [3 - Chapter 10 Actor-Critic Methods.pdf:1-7](), [Lecture slides/slidesContinuouslyUpdated/L10-Actor Critic.pdf:24-26](), [Lecture slides/slidesForMyLectureVideos/L10_Actor Critic.pdf:54-56]()

---

# Page: Implementations

# Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Code for grid world/README.md](Code for grid world/README.md)
- [Code for grid world/matlab_version/figure_plot.m](Code for grid world/matlab_version/figure_plot.m)
- [Code for grid world/matlab_version/main_example.m](Code for grid world/matlab_version/main_example.m)
- [Code for grid world/python_version/src/grid_world.py](Code for grid world/python_version/src/grid_world.py)

</details>



This page provides an overview of the code implementations included in the Mathematical Foundation of Reinforcement Learning repository. These implementations serve as practical demonstrations of the theoretical concepts covered in the book and provide a platform for experimentation with reinforcement learning algorithms.

The implementations consist of a Grid World environment developed in both Python and MATLAB, which enables users to test various reinforcement learning algorithms in a simple, controlled setting. This page focuses on the high-level structure and common features of these implementations, while detailed information about each specific implementation can be found in their respective pages: [Grid World Environment](#4.1), [Python Implementation](#4.2), and [MATLAB Implementation](#4.3).

## Implementation Overview

The repository provides implementations that demonstrate the theoretical concepts of reinforcement learning in a concrete, executable form. These implementations allow users to understand the practical application of reinforcement learning concepts, test different algorithms, and visualize results.

**Code Entity to System Mapping**
```mermaid
graph TB
    subgraph "Implementation_Structure"
        GridWorldEnv["Grid World Environment"]
        
        subgraph "Python_Implementation"
            PyEnv["GridWorld (src/grid_world.py)"]
            PyExamples["example_grid_world.py"]
            PyArgs["arguments.py"]
        end
        
        subgraph "MATLAB_Implementation"
            MatlabMain["main_example.m"]
            MatlabFunctions["stochastic_policy / next_state_and_reward"]
            MatlabVis["figure_plot.m / drawPolicyArrow"]
        end
        
        GridWorldEnv --- PyEnv
        GridWorldEnv --- MatlabMain
    end
```

Sources: [Code for grid world/README.md:5-7](), [Code for grid world/README.md:92-94](), [Code for grid world/README.md:153-154](), [Code for grid world/README.md:161-164](), [Code for grid world/matlab_version/main_example.m:1-11]()

## Grid World Environment

The Grid World environment serves as the foundation for both implementations. It provides a simple 2D grid-based world where an agent can move in directions defined by the `action_space`. The environment includes:

- A customizable `env-size` [Code for grid world/python_version/src/grid_world.py:12-18]().
- `start-state` and `target-state` definitions [Code for grid world/python_version/src/grid_world.py:19-20]().
- `forbidden-states` (obstacles) [Code for grid world/python_version/src/grid_world.py:21-21]().
- Reward structure defined by `reward_target`, `reward_forbidden`, and `reward_step` [Code for grid world/python_version/src/grid_world.py:25-27]().
- Visualization capabilities including state values and policy arrows [Code for grid world/python_version/src/grid_world.py:140-160]().

For details, see [Grid World Environment](#4.1).

```mermaid
graph TD
    subgraph "Grid_World_Logic"
        State["States (x,y coordinates)"]
        Action["action_space (up, down, left, right, stay)"]
        Reward["reward_target / reward_forbidden / reward_step"]
        Transition["step(action) / next_state_and_reward"]
        Policy["policy_matrix (action probabilities)"]
        
        State --> Transition
        Action --> Transition
        Transition --> Reward
        State --> Policy
        Policy --> Action
    end
```

Sources: [Code for grid world/README.md:40-48](), [Code for grid world/README.md:55-66](), [Code for grid world/README.md:98-100](), [Code for grid world/matlab_version/main_example.m:72-91](), [Code for grid world/python_version/src/grid_world.py:47-62]()

## Implementation Components

Both implementations share similar components that reflect the fundamental elements of reinforcement learning. In the Python version, this is encapsulated in the `GridWorld` class, while the MATLAB version uses functional scripts like `next_state_and_reward`.

```mermaid
graph LR
    subgraph "Code_Interaction_Flow"
        Environment["GridWorld Instance / main_example.m"]
        Agent["Algorithm Logic (User Provided)"]
        Policy["policy_matrix / policy"]
        StateValues["add_state_values() / state_value"]
        Visualization["render() / figure_plot.m"]
        
        Environment --> Agent
        Agent -- "step(action) / next_state_and_reward" --> Environment
        Environment -- "reward / next_state" --> Agent
        Agent --> Policy
        Agent --> StateValues
        Environment --> Visualization
        StateValues --> Visualization
        Policy --> Visualization
    end
```

Sources: [Code for grid world/README.md:89-102](), [Code for grid world/README.md:130-132](), [Code for grid world/README.md:161-177](), [Code for grid world/matlab_version/main_example.m:60-69]()

## Execution Flow

The following sequence illustrates the typical interaction with the environment code, as seen in `example_grid_world.py` and `main_example.m`.

```mermaid
sequenceDiagram
    participant User
    participant Environment
    participant Visualization
    
    User->>Environment: env = GridWorld() / reset() / initialize params
    Environment->>User: return initial state
    loop For each step
        User->>User: action = np.random.choice(env.action_space) / stochastic_policy()
        User->>Environment: env.step(action) / next_state_and_reward()
        Environment->>User: next_state, reward, done
        User->>Visualization: env.render() / figure_plot()
    end
```

Sources: [Code for grid world/README.md:95-100](), [Code for grid world/README.md:140-141](), [Code for grid world/matlab_version/main_example.m:60-69]()

## Python Implementation Features

The Python implementation provides a flexible and object-oriented approach. For details, see [Python Implementation](#4.2).

| Feature | Description |
|---------|-------------|
| `GridWorld` Class | Encapsulates environment logic in `src/grid_world.py` [Code for grid world/python_version/src/grid_world.py:10-10](). |
| `arguments.py` | Centralized configuration for sizes, states, and rewards [Code for grid world/python_version/src/grid_world.py:8-27](). |
| `render()` | Interactive visualization using `matplotlib` and `patches` [Code for grid world/python_version/src/grid_world.py:97-137](). |
| `add_state_values()` | Method to overlay numerical state values on the grid [Code for grid world/python_version/src/grid_world.py:152-160](). |
| Coordinate System | Uses `(0,0)` as the origin following Python conventions [Code for grid world/README.md:75-76](). |

Sources: [Code for grid world/README.md:75-76](), [Code for grid world/README.md:92-94](), [Code for grid world/README.md:115-119](), [Code for grid world/README.md:130-132]()

## MATLAB Implementation Features

The MATLAB implementation offers a procedural approach with robust plotting. For details, see [MATLAB Implementation](#4.3).

| Feature | Description |
|---------|-------------|
| `main_example.m` | The primary entry point for execution [Code for grid world/matlab_version/main_example.m:1-3](). |
| `drawPolicyArrow` | Customizes arrow length proportional to action probability [Code for grid world/matlab_version/figure_plot.m:218-231](). |
| `exportgraphics()` | Used for saving high-quality output figures (requires R2020a+) [Code for grid world/matlab_version/figure_plot.m:57-57](). |
| Trajectory Views | Supports both stochastic and deterministic trajectory plots [Code for grid world/matlab_version/figure_plot.m:108-154](). |

Sources: [Code for grid world/README.md:149-153](), [Code for grid world/README.md:157-164](), [Code for grid world/matlab_version/figure_plot.m:1-231]()

## Common Visualization Elements

Both implementations provide consistent visual cues to represent the MDP:

| Element | Visual Representation |
|---------|-------------|
| **Agent Position** | Blue star (Python) [Code for grid world/python_version/src/grid_world.py:125-125]() or marker (MATLAB) [Code for grid world/matlab_version/figure_plot.m:52-52](). |
| **Policy** | Arrows on each grid indicating direction and probability [Code for grid world/python_version/src/grid_world.py:148-148](). |
| **Obstacles** | Yellow grids (Forbidden states) [Code for grid world/README.md:43-43](). |
| **Target State** | Blue grid [Code for grid world/README.md:44-44](). |
| **State Values** | Numerical values displayed within each grid cell [Code for grid world/python_version/src/grid_world.py:160-160](). |
| **Trajectory** | Tracing historical movement (Green line in Python) [Code for grid world/python_version/src/grid_world.py:36-36](). |

Sources: [Code for grid world/README.md:40-48](), [Code for grid world/README.md:157-159](), [Code for grid world/python_version/src/grid_world.py:33-37]()

## Relationship to Theoretical Concepts

The implementations are designed to bridge theory and practice. The `policy_matrix` directly implements the stochastic policy $\pi(a|s)$ discussed in Chapter 1 [Code for grid world/README.md:111-113](), while the `step` function and `next_state_and_reward` implement the state transition probability $p(s', r | s, a)$ from the MDP framework [Code for grid world/python_version/src/grid_world.py:65-90](), [Code for grid world/matlab_version/main_example.m:72-91]().

Sources: [Code for grid world/README.md:3-7](), [Code for grid world/README.md:111-113](), [Code for grid world/python_version/src/grid_world.py:65-90]()

## Limitations and Considerations

- **Educational Focus**: The code is designed for teaching; some algorithms are intentionally omitted as they are intended for student homework [Code for grid world/README.md:7-9]().
- **Coordinate Conventions**: Both implementations use programming coordinate systems (origin at top-left) which may differ from standard mathematical cartesian plots [Code for grid world/README.md:75-76]().
- **Environment Scope**: The Grid World is the primary benchmark; users must implement their own wrappers for more complex environments [Code for grid world/README.md:5-7]().

Sources: [Code for grid world/README.md:7-9](), [Code for grid world/README.md:75-76]()

---

# Page: Grid World Environment

# Grid World Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Code for grid world/README.md](Code for grid world/README.md)
- [Code for grid world/python_version/plots/sample1.png](Code for grid world/python_version/plots/sample1.png)
- [Code for grid world/python_version/plots/sample2.png](Code for grid world/python_version/plots/sample2.png)
- [Code for grid world/python_version/plots/sample3.png](Code for grid world/python_version/plots/sample3.png)
- [Code for grid world/python_version/plots/sample4.png](Code for grid world/python_version/plots/sample4.png)
- [Readme.md](Readme.md)

</details>



## Purpose and Scope

The Grid World Environment serves as the universal benchmark for all reinforcement learning algorithms presented in the book. It is designed to bridge the gap between abstract mathematical concepts—such as Markov Decision Processes (MDPs), Bellman equations, and value functions—and concrete software implementations [Readme.md:18-19](). The environment is available in both Python and MATLAB to support diverse academic and engineering workflows [Code for grid world/README.md:5-6]().

## Environment Structure

The Grid World is a discrete, two-dimensional environment where an agent moves between cells. It serves as a physical representation of an MDP where states are grid coordinates and actions are directional movements.

### Code-to-System Mapping: Components

```mermaid
graph TD
    subgraph "Logic & State: src/grid_world.py"
        GW_Class["GridWorld Class"]
        GW_Class -->|defines| AS["action_space"]
        GW_Class -->|manages| NS["num_states"]
        GW_Class -->|tracks| CS["current_state"]
    end
    
    subgraph "Configuration: examples/arguments.py"
        ARGS["ArgumentParser"]
        ARGS -->|set| SZ["--env-size"]
        ARGS -->|set| SS["--start-state"]
        ARGS -->|set| TS["--target-state"]
        ARGS -->|set| FS["--forbidden-states"]
    end
    
    subgraph "Rewards: examples/arguments.py"
        RW["Reward Parameters"]
        RW -->|value| RT["--reward-target"]
        RW -->|value| RF["--reward-forbidden"]
        RW -->|value| RS["--reward-step"]
    end

    GW_Class -.->|initialized by| ARGS
    GW_Class -.->|uses| RW
```
Sources: [Code for grid world/README.md:53-65](), [Code for grid world/python_version/src/grid_world.py:92-94]()

### Key Components Data Table

| Component | Code Identifier / Parameter | Description |
|-----------|-----------------------------|-------------|
| **Grid Size** | `--env-size` | A tuple `(cols, rows)` defining the world dimensions [Code for grid world/README.md:57-58](). |
| **Start State** | `--start-state` | The initial coordinate `(0, 0)` origin based for the agent [Code for grid world/README.md:59-60, 75](). |
| **Target State** | `--target-state` | The goal coordinate; reaching this ends the episode [Code for grid world/README.md:61-62](). |
| **Forbidden States**| `--forbidden-states` | Coordinates of obstacles, marked as yellow grids [Code for grid world/README.md:63-64, 43](). |
| **Action Space** | `env.action_space` | Discrete set of movements used for `np.random.choice` [Code for grid world/README.md:98](). |

## Environment Dynamics and Data Flow

The environment follows a standard step-based interaction loop. In the Python implementation, this is encapsulated in the `GridWorld` class methods [Code for grid world/README.md:92-102]().

### Interaction Sequence

```mermaid
sequenceDiagram
    participant Script as example_grid_world.py
    participant Env as src/grid_world.py (GridWorld)
    
    Script->>Env: reset()
    Env-->>Script: return initial_state
    
    loop Interaction Loop
        Script->>Env: step(action)
        Note over Env: next_state, reward, done, info
        Env-->>Script: return transition_data
        Script->>Env: render(animation_interval)
        Note over Env: Update matplotlib.pyplot figure
    end
```
Sources: [Code for grid world/README.md:89-102](), [Code for grid world/README.md:140]()

### State Transition Logic
1. **Valid Move**: The agent transitions to the adjacent cell.
2. **Obstacle/Boundary**: If the action leads to a forbidden state or boundary, the agent receives `reward-forbidden` [Code for grid world/README.md:65-66]().
3. **Goal**: Reaching the target state triggers `reward-target` and sets `done = True` [Code for grid world/README.md:65-66, 100]().
4. **Step Cost**: Every movement typically incurs a `reward-step` [Code for grid world/README.md:65-66]().

## Visualization Features

The environment includes a built-in visualization suite using `matplotlib` (Python) or native plotting (MATLAB) to render the mathematical properties of the agent's policy and value functions.

### Visualization Entities

```mermaid
graph LR
    subgraph "Visual Elements: src/grid_world.py"
        STAR["Blue Star"] --- AGENT["Agent Position"]
        BLUE["Blue Grid"] --- GOAL["Target State"]
        YELLOW["Yellow Grid"] --- OBS["Obstacles"]
        ARROW["patches.FancyArrow"] --- POL["Policy Probability"]
        TEXT["Grid Values"] --- VAL["State Values (V)"]
        LINE["Green Line"] --- TRAJ["Historical Trajectory"]
    end
```
Sources: [Code for grid world/README.md:40-48](), [Code for grid world/README.md:115-120](), [Code for grid world/README.md:157-159]()

*   **Policy Visualization**: In Python, `policy_matrix` (shape `num_states` x `len(action_space)`) renders arrows [Code for grid world/README.md:111-112](). The size of the `FancyArrow` is proportional to the action probability [Code for grid world/README.md:119-120]().
*   **State Value Visualization**: Using `env.add_state_values(values)`, numerical values are overlaid on each grid cell to represent the calculated state values [Code for grid world/README.md:126-132]().
*   **Trajectory Tracking**: The environment traces the agent's historical path with a green line [Code for grid world/README.md:42]().

## Implementation Details

### Python Implementation
The core logic resides in `src/grid_world.py`. It is designed for integration with custom RL algorithms:
*   **Initialization**: `env = GridWorld()` [Code for grid world/README.md:94]().
*   **Policy Representation**: Policies can be deterministic or stochastic. Stochastic versions are normalized across the action axis [Code for grid world/README.md:106-113]().
*   **Rendering**: `env.render(animation_interval=3)` allows pausing the visualization [Code for grid world/README.md:140]().

### MATLAB Implementation
The MATLAB version provides similar visualization and logic:
*   **Entry Point**: `main.m` [Code for grid world/README.md:153]().
*   **Visualization Utility**: `figure_plot_1.m` handles the rendering of policy arrows and trajectories [Code for grid world/README.md:161-164]().
*   **Policy Drawing**: `drawPolicyArrow` uses `annotation('arrow', ...)` to visualize action probabilities [Code for grid world/README.md:164-176]().

## Customization and Configuration

Users can modify the environment's complexity via `examples/arguments.py`. 
*   **Coordinate System**: Uses conventional Python `(0, 0)` origin [Code for grid world/README.md:75]().
*   **Debug Mode**: Setting the `debug` argument to `True` enables figure saving at each step [Code for grid world/README.md:79-82]().

Sources: [Code for grid world/README.md:53-83](), [Code for grid world/README.md:106-113](), [Code for grid world/README.md:161-176]()

---

# Page: Python Implementation

# Python Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Code for grid world/matlab_version/trajectory_Bellman_Equation.jpg](Code for grid world/matlab_version/trajectory_Bellman_Equation.jpg)
- [Code for grid world/matlab_version/trajectory_Bellman_Equation_dotted.jpg](Code for grid world/matlab_version/trajectory_Bellman_Equation_dotted.jpg)
- [Code for grid world/matlab_version/trajectory_Q_learning.jpg](Code for grid world/matlab_version/trajectory_Q_learning.jpg)
- [Code for grid world/python_version/examples/__pycache__/arguments.cpython-311.pyc](Code for grid world/python_version/examples/__pycache__/arguments.cpython-311.pyc)
- [Code for grid world/python_version/examples/arguments.py](Code for grid world/python_version/examples/arguments.py)
- [Code for grid world/python_version/examples/example_grid_world.py](Code for grid world/python_version/examples/example_grid_world.py)
- [Code for grid world/python_version/src/__pycache__/grid_world.cpython-311.pyc](Code for grid world/python_version/src/__pycache__/grid_world.cpython-311.pyc)
- [Code for grid world/python_version/src/grid_world.py](Code for grid world/python_version/src/grid_world.py)

</details>



## Purpose and Scope

This document details the Python implementation of the Grid World environment found in the `src/grid_world.py` file. This implementation provides a discrete Markov Decision Process (MDP) simulation environment used to demonstrate reinforcement learning algorithms such as Value Iteration, Policy Iteration, and Monte Carlo methods. It includes integrated visualization using `matplotlib` to display policies, state values, and agent trajectories.

Sources: [Code for grid world/python_version/src/grid_world.py:1-10](), [Code for grid world/python_version/examples/example_grid_world.py:1-15]()

## System Overview

The Python implementation consists of a core environment class, a configuration module for parameter injection, and example scripts for execution.

### Code-to-System Mapping
The following diagram maps code entities to their functional roles within the reinforcement learning loop.

```mermaid
graph TB
    subgraph "Configuration (arguments.py)"
        Args["args Object"]
    end

    subgraph "Environment (grid_world.py)"
        GW["class GridWorld"]
        Step["GridWorld.step(action)"]
        Reset["GridWorld.reset()"]
        GetNext["_get_next_state_and_reward()"]
        Render["GridWorld.render()"]
    end

    subgraph "Algorithm Integration (example_grid_world.py)"
        Main["__main__ Loop"]
        Policy["policy_matrix (Stochastic)"]
        Values["values (State-Value Function)"]
    end

    Args -->|Injects Params| GW
    Main -->|Calls| Reset
    Main -->|Calls| Step
    Step -->|Internal Logic| GetNext
    Main -->|Calls| Render
    Main -->|Provides| Policy
    Main -->|Provides| Values
    Policy -->|Visualized by| GW
    Values -->|Visualized by| GW
```

Sources: [Code for grid world/python_version/src/grid_world.py:10-15](), [Code for grid world/python_version/examples/arguments.py:9-42](), [Code for grid world/python_version/examples/example_grid_world.py:9-32]()

## Core Components

### The GridWorld Class
The `GridWorld` class encapsulates the MDP dynamics, including the state space, action space, transition rules, and reward function.

| Attribute / Method | Description | Source |
|:---|:---|:---|
| `self.env_size` | Tuple `(rows, cols)` defining the grid dimensions. | [Code for grid world/python_version/src/grid_world.py:17-18]() |
| `self.action_space` | List of coordinate offsets: `(0, 1), (1, 0), (0, -1), (-1, 0), (0, 0)`. | [Code for grid world/python_version/src/grid_world.py:24]() |
| `reset()` | Re-initializes agent to `start_state` and clears trajectory. | [Code for grid world/python_version/src/grid_world.py:41-44]() |
| `step(action)` | Transitions the agent and returns `(next_state, reward, done, info)`. | [Code for grid world/python_version/src/grid_world.py:47-62]() |
| `render()` | Updates the `matplotlib` canvas with agent position and path. | [Code for grid world/python_version/src/grid_world.py:97-137]() |
| `add_policy()` | Overlays arrows on the grid representing action probabilities. | [Code for grid world/python_version/src/grid_world.py:140-151]() |
| `add_state_values()` | Overlays numerical text representing $V(s)$ on each grid cell. | [Code for grid world/python_version/src/grid_world.py:152-160]() |

### MDP Dynamics Logic
The internal method `_get_next_state_and_reward` implements the transition function $P(s'|s,a)$ and reward function $R(s,a,s')$.

- **Boundary Conditions**: If an action leads outside the grid, the agent stays in the current state and receives `reward_forbidden`. [Code for grid world/python_version/src/grid_world.py:68-79]()
- **Forbidden States**: Entering a cell defined in `forbidden_states` results in the agent staying in the previous state with `reward_forbidden`. [Code for grid world/python_version/src/grid_world.py:83-85]()
- **Target State**: Reaching the `target_state` grants `reward_target` and sets the `done` flag. [Code for grid world/python_version/src/grid_world.py:80-82](), [Code for grid world/python_version/src/grid_world.py:93-94]()
- **Step Penalty**: Every other valid move incurs a `reward_step`. [Code for grid world/python_version/src/grid_world.py:86-88]()

Sources: [Code for grid world/python_version/src/grid_world.py:65-94]()

## Configuration and Arguments

The environment is highly configurable via `arguments.py`. Users can define the layout and reward structure without modifying the core class logic. The module also includes a `validate_environment_parameters` function to ensure consistency between grid size and state coordinates.

```mermaid
classDiagram
    class Arguments {
        +env_size: tuple (5,5)
        +start_state: tuple (2,2)
        +target_state: tuple (4,4)
        +forbidden_states: list
        +reward_target: float (10.0)
        +reward_forbidden: float (-5.0)
        +reward_step: float (-1.0)
        +action_space: list
    }
    class GridWorld {
        -agent_state
        -traj
        +step(action)
    }
    Arguments ..> GridWorld : Injects defaults
```

Sources: [Code for grid world/python_version/examples/arguments.py:11-39](), [Code for grid world/python_version/examples/arguments.py:43-55](), [Code for grid world/python_version/src/grid_world.py:12-30]()

## Implementation Flow

The following diagram illustrates the data flow during a single simulation step, from action selection to visualization update.

```mermaid
sequenceDiagram
    participant U as User/Algorithm
    participant E as GridWorld Instance
    participant A as arguments.py
    participant M as Matplotlib

    A->>E: Provide env_size, rewards, states
    U->>E: reset()
    E-->>U: initial_state
    loop Episode
        U->>E: step(action)
        E->>E: _get_next_state_and_reward()
        E->>E: Update self.traj
        E-->>U: next_state, reward, done
        U->>E: render(interval)
        E->>M: Update agent_star & traj_obj
    end
    U->>E: add_policy(matrix)
    E->>M: Draw patches.FancyArrow
    U->>E: add_state_values(values)
    E->>M: Draw ax.text labels
```

Sources: [Code for grid world/python_version/src/grid_world.py:41-62](), [Code for grid world/python_version/src/grid_world.py:97-160](), [Code for grid world/python_version/examples/example_grid_world.py:10-32]()

## API for Algorithm Integration

To integrate a reinforcement learning algorithm (e.g., Q-Learning), the algorithm interacts with the environment through the following interface:

1.  **State Representation**: States are returned as tuples `(x, y)`. To map these to a linear index for a value table, use the formula: `index = y * env_size[0] + x`. [Code for grid world/python_version/src/grid_world.py:142-143]()
2.  **Action Selection**: Actions are selected from `env.action_space`. [Code for grid world/python_version/examples/example_grid_world.py:14]()
3.  **Policy Visualization**: Algorithms should produce a `policy_matrix` of shape `(num_states, num_actions)` where rows sum to 1. [Code for grid world/python_version/examples/example_grid_world.py:21-22]()
4.  **Value Visualization**: State values should be provided as an iterable of length `num_states`. [Code for grid world/python_version/examples/example_grid_world.py:28-29]()

Sources: [Code for grid world/python_version/examples/example_grid_world.py:20-30](), [Code for grid world/python_version/src/grid_world.py:140-160]()

## Visualization Samples

The environment uses `matplotlib.patches` to render the grid world components.

- **Forbidden States**: Rendered as rectangles with color `(0.9290, 0.6940, 0.125)`. [Code for grid world/python_version/src/grid_world.py:33](), [Code for grid world/python_version/src/grid_world.py:121-123]()
- **Target State**: Rendered as a rectangle with color `(0.3010, 0.7450, 0.9330)`. [Code for grid world/python_version/src/grid_world.py:34](), [Code for grid world/python_version/src/grid_world.py:118-119]()
- **Agent**: Represented by a blue star (`*`). [Code for grid world/python_version/src/grid_world.py:37](), [Code for grid world/python_version/src/grid_world.py:125]()
- **Trajectory**: A green line connecting historical states stored in `self.traj`. The `step` function adds jitter (random noise) to the trajectory coordinates for clearer visualization of repeated visits. [Code for grid world/python_version/src/grid_world.py:36](), [Code for grid world/python_version/src/grid_world.py:53-61](), [Code for grid world/python_version/src/grid_world.py:130-131]()

Sources: [Code for grid world/python_version/src/grid_world.py:33-38](), [Code for grid world/python_version/src/grid_world.py:118-131]()

---

# Page: MATLAB Implementation

# MATLAB Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Code for grid world/matlab_version/figure_plot.m](Code for grid world/matlab_version/figure_plot.m)
- [Code for grid world/matlab_version/main_example.m](Code for grid world/matlab_version/main_example.m)
- [Code for grid world/matlab_version/policy_offline_Q_learning.jpg](Code for grid world/matlab_version/policy_offline_Q_learning.jpg)
- [Code for grid world/matlab_version/policy_offline_Q_learning.pdf](Code for grid world/matlab_version/policy_offline_Q_learning.pdf)
- [Code for grid world/matlab_version/trajectory_Bellman_Equation.pdf](Code for grid world/matlab_version/trajectory_Bellman_Equation.pdf)
- [Code for grid world/matlab_version/trajectory_Q_learning.pdf](Code for grid world/matlab_version/trajectory_Q_learning.pdf)

</details>



## Purpose and Scope

This document provides detailed information about the MATLAB implementation of the Grid World environment used in the Mathematical Foundation of Reinforcement Learning book. The implementation allows users to set up a configurable grid world, run simulations with different reinforcement learning algorithms, and visualize the results including state values, policies, and agent trajectories. For the Python implementation of similar functionality, see [Python Implementation]().

Sources: [Code for grid world/matlab_version/main_example.m:1-5]()

## Grid World Environment Overview

The MATLAB implementation creates a customizable grid world environment with the following key features:

- Variable grid dimensions (`x_length` and `y_length`) [Code for grid world/matlab_version/main_example.m:10-11]()
- Agent with configurable starting position (`agent_state`) [Code for grid world/matlab_version/main_example.m:7]()
- Goal state(s) with associated reward (`final_state`, `reward_target`) [Code for grid world/matlab_version/main_example.m:8-17]()
- Obstacle states that cannot be traversed (`obstacle_state`) [Code for grid world/matlab_version/main_example.m:9]()
- Five possible actions: up, right, down, left, and stay [Code for grid world/matlab_version/main_example.m:21]()
- Customizable reward structure for forbidden moves and steps [Code for grid world/matlab_version/main_example.m:16-18]()

The environment follows a standard Markov Decision Process (MDP) formulation where state transitions and rewards are calculated based on the agent's current position and selected action.

### Environment Representation

```mermaid
graph TD
    subgraph "Grid World Representation"
        direction TB
        Grid["Grid Environment"] --> States["State Space"]
        Grid --> Actions["Action Space"]
        Grid --> Rewards["Reward Structure"]
        
        States --> AgentState["agent_state [x,y]"]
        States --> FinalState["final_state [x,y]"]
        States --> ObstacleStates["obstacle_state [x,y]"]
        
        Actions --> Up["Up [0,-1]"]
        Actions --> Right["Right [1,0]"]
        Actions --> Down["Down [0,1]"]
        Actions --> Left["Left [-1,0]"]
        Actions --> Stay["Stay [0,0]"]
        
        Rewards --> RewardForbidden["reward_forbidden"]
        Rewards --> RewardTarget["reward_target"]
        Rewards --> RewardStep["reward_step"]
    end
```

Sources: [Code for grid world/matlab_version/main_example.m:7-22]()

## Core Components and Functions

### Environment Initialization

The environment is initialized in `main_example.m` with parameters defining grid dimensions and special states. States are handled as 2D coordinates for physics/logic and 1D indices for policy mapping.

```mermaid
graph LR
    subgraph "MATLAB Implementation Structure"
        MainScript["main_example.m"] --> EnvSetup["Environment Setup"]
        MainScript --> PolicyDef["Policy Definition"]
        MainScript --> EpisodeExec["Episode Execution"]
        MainScript --> Visualization["figure_plot.m"]
        
        EnvSetup --> StateSpace["state_space = x_length * y_length"]
        EnvSetup --> ActionSpace["action_space"]
        EnvSetup --> RewardSetup["reward_forbidden, reward_target"]
        
        EpisodeExec --> NextStateFunc["next_state_and_reward()"]
        EpisodeExec --> PolicyFunc["stochastic_policy()"]
        
        Visualization --> GridDraw["drawGridStateValuesAndPolicy()"]
        Visualization --> ValueVis["drawGridAndStateValues()"]
        Visualization --> TrajVis["drawStateTransitions()"]
    end
```

Sources: [Code for grid world/matlab_version/main_example.m:7-31](), [Code for grid world/matlab_version/figure_plot.m:3-169]()

### State and Action Representation

States are represented in two ways:
1. **2D coordinates**: `[x, y]` used for spatial logic in `next_state_and_reward` [Code for grid world/matlab_version/main_example.m:72-75]().
2. **1D index**: Calculated as `state_1d = x_length * (state(2)-1) + state(1)` to index into the `policy` matrix [Code for grid world/matlab_version/main_example.m:95-97]().

Actions are defined as 2D vectors:
- Up: `[0, -1]`
- Right: `[1, 0]`
- Down: `[0, 1]`
- Left: `[-1, 0]`
- Stay: `[0, 0]`

Sources: [Code for grid world/matlab_version/main_example.m:21-31]()

### State Transitions and Rewards

The function `next_state_and_reward` calculates the outcome of an action. It performs boundary checking and collision detection:
- **Out of Bounds**: If `new_x` or `new_y` exceed limits, `new_state` reverts to `state` and `reward_forbidden` is returned [Code for grid world/matlab_version/main_example.m:78-80]().
- **Obstacles**: If the new state matches a row in `obstacle_state`, `reward_forbidden` is returned [Code for grid world/matlab_version/main_example.m:81-83]().
- **Target**: Reaching `target_state` returns `reward_target` [Code for grid world/matlab_version/main_example.m:84-86]().

Sources: [Code for grid world/matlab_version/main_example.m:72-91]()

### Policy Implementation

The implementation uses a `policy` matrix where `policy(i, :)` defines the probability distribution over actions for state `i` [Code for grid world/matlab_version/main_example.m:33-41]().

The `stochastic_policy` function uses `randsrc` to sample an action based on these probabilities [Code for grid world/matlab_version/main_example.m:103](). It includes an assertion to ensure probabilities sum to 1 [Code for grid world/matlab_version/main_example.m:100]().

Sources: [Code for grid world/matlab_version/main_example.m:38-46](), [Code for grid world/matlab_version/main_example.m:93-107]()

## Running Simulations

The `main_example.m` script executes a loop for a fixed `episode_length` [Code for grid world/matlab_version/main_example.m:52](). In each step, it selects an action, computes the transition, and stores the history of states and rewards [Code for grid world/matlab_version/main_example.m:60-67]().

### Episode Execution Flow

```mermaid
flowchart TD
    Start["Initialize Environment"] --> DefinePolicy["Define policy matrix"]
    DefinePolicy --> InitializeEpisode["Set state_history(1, :) = agent_state"]
    InitializeEpisode --> RunStep["For step = 1:episode_length"]
    RunStep --> SelectAction["action = stochastic_policy()"]
    SelectAction --> CalcNextState["[new_state, reward] = next_state_and_reward()"]
    CalcNextState --> UpdateHistory["Update state_history and reward_history"]
    UpdateHistory -- "Continue loop" --> RunStep
    UpdateHistory -- "Loop end" --> Visualize["figure_plot()"]
```

Sources: [Code for grid world/matlab_version/main_example.m:52-69]()

## Visualization Capabilities

The `figure_plot.m` utility generates graphical representations of the environment and agent performance. It handles the coordinate transformation between MATLAB's plotting system and the grid world's (1,1) origin [Code for grid world/matlab_version/figure_plot.m:7-25]().

### Visualization Functions

- `drawGridStateValuesAndPolicy`: Iterates through the grid to draw rectangles, state labels, and policy arrows using `drawPolicyArrow` [Code for grid world/matlab_version/figure_plot.m:190-215]().
- `drawPolicyArrow`: Uses `annotation('arrow', ...)` for movement and `plot(..., 'o')` for the "stay" action [Code for grid world/matlab_version/figure_plot.m:218-231]().
- `drawStateTransitions`: Draws lines between consecutive states in the `state_history` to visualize the agent's path [Code for grid world/matlab_version/figure_plot.m:108]().
- `de_normalized_state`: Helper function to convert 1D state indices back to 2D `[x, y]` coordinates for plotting [Code for grid world/matlab_version/figure_plot.m:173-176]().

Sources: [Code for grid world/matlab_version/figure_plot.m:3-276]()

### Output Examples

The script exports several PDF files using `exportgraphics`:
- `policy_offline_Q_learning.pdf`: Visualization of the policy arrows and state values [Code for grid world/matlab_version/figure_plot.m:57]().
- `trajectory_Bellman_Equation.pdf`: Trajectory visualization often associated with Bellman-derived paths [Code for grid world/matlab_version/figure_plot.m:88]().
- `trajectory_Q_learning.pdf`: Path taken during a learning episode [Code for grid world/matlab_version/figure_plot.m:125]().

Sources: [Code for grid world/matlab_version/figure_plot.m:57](), [Code for grid world/matlab_version/figure_plot.m:88](), [Code for grid world/matlab_version/figure_plot.m:125](), [Code for grid world/matlab_version/figure_plot.m:164]()

## Summary

The MATLAB implementation provides a modular framework for Grid World simulation. By separating the environment logic (`next_state_and_reward`), the agent's decision-making (`stochastic_policy`), and the visualization (`figure_plot`), the codebase allows for easy experimentation with different MDP parameters and reinforcement learning algorithms.

Sources: [Code for grid world/matlab_version/main_example.m:1-107](), [Code for grid world/matlab_version/figure_plot.m:1-276]()

---

# Page: Appendix and Reference

# Appendix and Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3 - Chapter 8 Value Function Methods.pdf](3 - Chapter 8 Value Function Methods.pdf)
- [4 - Appendix.pdf](4 - Appendix.pdf)
- [5 - Errata for the Springer version.pdf](5 - Errata for the Springer version.pdf)
- [Lecture slides/Readme.md](Lecture slides/Readme.md)

</details>



This page provides supplementary resources, mathematical background, notation conventions, and documentation for the lecture materials associated with the book. It serves as a high-level hub for the technical appendices and the errata for the published version of the text.

For information about specific algorithm implementations, see [Implementations](#4). For the theoretical foundation, see [Theoretical Foundation](#2).

## Mathematical Appendix and Notation

The mathematical foundation of this repository relies on a consistent set of notations and identities defined in the book's appendix. This includes the formal definitions of state spaces, action sets, and the discount factors that govern long-term reward calculation.

*   **State Space ($S$):** The set of all possible configurations of the environment.
*   **Action Space ($A(s)$):** The set of actions available to the agent in state $s$.
*   **Discount Factor ($\gamma$):** A value in $[Mathematical Appendix and Notation](#5.1).

### Concept to Code Entity Mapping

The following diagram maps high-level mathematical concepts to specific code entities and data structures found in the Python implementation.

Title: Mathematical Concept to Python Implementation Mapping
```mermaid
graph TD
    subgraph "Natural Language / Math Space"
        MDP["Markov Decision Process (S, A, P, R, gamma)"]
        Policy["Policy (pi)"]
        ValueFunc["Value Function (V/Q)"]
        Bellman["Bellman Optimality Equation"]
    end

    subgraph "Code Entity Space (Python)"
        GW["src/grid_world.py: GridWorld"]
        Args["src/arguments.py: get_args()"]
        VTable["V (numpy.ndarray)"]
        QTable["Q (numpy.ndarray)"]
        PiTable["policy (numpy.ndarray)"]
    end

    MDP --> GW
    Policy --> PiTable
    ValueFunc --> VTable
    ValueFunc --> QTable
    Bellman --> Args
```
Sources: [src/grid_world.py:1-10](), [src/arguments.py:1-5](), [4 - Appendix.pdf:1-10]()

## Lecture Slides and Errata

To support both self-study and classroom instruction, the repository provides two distinct sets of lecture slides and a comprehensive errata document for the Springer edition of the book.

### Lecture Resources
The repository contains two folders for slides, organized by their update frequency and usage:
1.  `slidesForMyLectureVideos`: Contains the specific slides used in the recorded video series [Lecture slides/Readme.md:3-3]().
2.  `slidesContinuouslyUpdated`: Contains the most recent versions of the slides, including typo corrections and improved diagrams [Lecture slides/Readme.md:5-5](). 

If you are not following the online videos, it is recommended to use the `slidesContinuouslyUpdated` folder [Lecture slides/Readme.md:9-9]().

### Errata
The document `5 - Errata for the Springer version.pdf` tracks corrections for the print version of the book [5 - Errata for the Springer version.pdf:1-10](). Readers using the physical copy should consult this document for the most accurate mathematical formulas and descriptions.

For details, see [Lecture Slides and Errata](#5.2).

### Resource Organization and File Mapping

Title: Repository Resource Structure
```mermaid
graph LR
    subgraph "Repository Root"
        Root["/"]
    end

    subgraph "Documentation & Slides"
        SlidesVideos["Lecture slides/slidesForMyLectureVideos"]
        SlidesLatest["Lecture slides/slidesContinuouslyUpdated"]
        ErrataPDF["5 - Errata for the Springer version.pdf"]
        AppPDF["4 - Appendix.pdf"]
        Ch8PDF["3 - Chapter 8 Value Function Methods.pdf"]
    end

    Root --> SlidesVideos
    Root --> SlidesLatest
    Root --> ErrataPDF
    Root --> AppPDF
    Root --> Ch8PDF
```
Sources: [Lecture slides/Readme.md:1-11](), [5 - Errata for the Springer version.pdf:1-10](), [4 - Appendix.pdf:1-10](), [3 - Chapter 8 Value Function Methods.pdf:1-10]()

## Reference Summary Table

| Resource | Purpose | Target Audience |
| :--- | :--- | :--- |
| **4 - Appendix.pdf** | Detailed mathematical proofs and notation definitions [4 - Appendix.pdf:1-10](). | Researchers / Students |
| **5 - Errata for the Springer version.pdf** | Corrections for the Springer print version [5 - Errata for the Springer version.pdf:1-10](). | Book Owners |
| **slidesContinuouslyUpdated** | Most up-to-date visual aids for RL concepts [Lecture slides/Readme.md:5-5](). | General Learners |
| **slidesForMyLectureVideos** | Synchronization with online video content [Lecture slides/Readme.md:3-3](). | Video Viewers |

Sources: [Lecture slides/Readme.md:1-11](), [4 - Appendix.pdf:1-10](), [5 - Errata for the Springer version.pdf:1-10]()

---

# Page: Mathematical Appendix and Notation

# Mathematical Appendix and Notation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [2 - Preface.pdf](2 - Preface.pdf)
- [3 - Chapter 8 Value Function Methods.pdf](3 - Chapter 8 Value Function Methods.pdf)
- [4 - Appendix.pdf](4 - Appendix.pdf)

</details>



This page serves as the formal reference for the mathematical framework, notation conventions, and identities utilized throughout the book "Mathematical Foundation of Reinforcement Learning". It bridges the theoretical definitions found in the PDF resources with the variable names and logic structures implemented in the companion code.

## 1. Core MDP Components

The repository defines a Markov Decision Process (MDP) using five primary components. These are consistently used in both the theoretical derivations and the `GridWorld` environment implementation.

| Symbol | Definition | Code Entity | Description |
| :--- | :--- | :--- | :--- |
| $\mathcal{S}$ | State Space | `self.state_space` | The set of all possible states in the environment. |
| $\mathcal{A}(s)$ | Action Space | `self.action_space` | The set of actions available in state $s$. |
| $\mathcal{R}$ | Reward Space | `self.reward_space` | The set of possible scalar rewards. |
| $p(s', r | s, a)$ | Transition Probability | `self.p_step` | The probability of transitioning to state $s'$ with reward $r$ given action $a$ in state $s$. |
| $\gamma$ | Discount Factor | `self.gamma` | A value in $[0, 1)$ that weights future rewards. |

### Data Flow and Interaction
The following diagram illustrates how these mathematical components interact within the `GridWorld` class.

**MDP Component Interaction Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space"
        S["State Space (S)"]
        A["Action Space (A)"]
        R["Reward (R)"]
        P["Transition Dynamics (p)"]
    end

    subgraph "Code Entity Space (grid_world.py)"
        GW_Class["class GridWorld"]
        GW_Step["step(action)"]
        GW_P["get_transition_prob(s, a, s_next)"]
    end

    S --> GW_Class
    A --> GW_Class
    GW_Step --> R
    P --> GW_P
    GW_P -.-> GW_Step
```
Sources: [2 - Preface.pdf:56-64](), [4 - Appendix.pdf:1-20]()

## 2. Return and Value Functions

The fundamental goal of RL is to maximize the **Return** $G_t$, which is defined as the discounted sum of future rewards.

### 2.1. The Return ($G_t$)
The return is the total discounted reward accumulated from time step $t$:
$$G_t = R_{t+1} + \gamma R_{t+2} + \gamma^2 R_{t+3} + \dots = \sum_{k=0}^{\infty} \gamma^k R_{t+k+1}$$

In the codebase, the return is calculated during episode rollouts (Monte Carlo methods) or used to update value estimates in Temporal Difference learning [4 - Appendix.pdf:19-25]().

### 2.2. State-Value Function ($v_\pi(s)$)
The state-value function represents the expected return starting from state $s$ and following policy $\pi$:
$$v_\pi(s) = \mathbb{E}_\pi [G_t | S_t = s]$$

### 2.3. Action-Value Function ($q_\pi(s, a)$)
The action-value function (Q-value) represents the expected return starting from state $s$, taking action $a$, and thereafter following policy $\pi$:
$$q_\pi(s, a) = \mathbb{E}_\pi [G_t | S_t = s, A_t = a]$$

Sources: [4 - Appendix.pdf:19-35](), [3 - Chapter 8 Value Function Methods.pdf:18-25]()

## 3. The Bellman Equations

The book relies heavily on the recursive forms of the value functions. These equations are implemented in the iterative solvers within the repository.

### 3.1. Bellman Expectation Equation
For a fixed policy $\pi$, the value of a state is the weighted average of the values of its successor states plus the immediate reward:
$$v_\pi(s) = \sum_{a \in \mathcal{A}} \pi(a|s) \sum_{s' \in \mathcal{S}, r \in \mathcal{R}} p(s', r | s, a) [r + \gamma v_\pi(s')]$$

### 3.2. Bellman Optimality Equation (BOE)
The optimal state-value function $v^*(s)$ satisfies the maximum possible value over all actions:
$$v^*(s) = \max_{a \in \mathcal{A}} \sum_{s' \in \mathcal{S}, r \in \mathcal{R}} p(s', r | s, a) [r + \gamma v^*(s')]$$

This equation is the foundation for **Value Iteration** and **Q-Learning** implementations [4 - Appendix.pdf:30-41]().

**Value Update Logic Flow**
```mermaid
flowchart LR
    subgraph "Theory (Bellman Equation)"
        V_old["v(s)"]
        Sum["Σ π(a|s)p(s',r|s,a)"]
        Update["r + γv(s')"]
    end

    subgraph "Implementation (Value Iteration)"
        State_Array["V_array[s]"]
        Loop["for s in states:"]
        Calc["np.sum(probs * (rewards + gamma * V_next))"]
    end

    V_old --- State_Array
    Sum --- Loop
    Update --- Calc
```
Sources: [4 - Appendix.pdf:30-41](), [3 - Chapter 8 Value Function Methods.pdf:18-30]()

## 4. Notation Summary Table

The following table summarizes the mathematical notation used in the PDF chapters and their corresponding representations in the Python/MATLAB scripts.

| Mathematical Symbol | LaTeX | Code / Variable Name | Context |
| :--- | :--- | :--- | :--- |
| Policy | $\pi(a\|s)$ | `policy[s, a]` | Probability of taking action $a$ in state $s$. |
| State Value | $v(s)$ | `V[s]` | Estimated value of state $s$. |
| Action Value | $q(s, a)$ | `Q[s, a]` | Estimated value of action $a$ in state $s$. |
| Reward | $r$ | `reward` | Immediate feedback from environment. |
| Next State | $s'$ | `next_state` | State resulting from transition. |
| TD Error | $\delta_t$ | `td_error` | $R_{t+1} + \gamma V(S_{t+1}) - V(S_t)$. |
| Function Approx | $\hat{v}(s, w)$ | `model.predict(s)` | Value function approximation with weights $w$. |

Sources: [2 - Preface.pdf:56-64](), [4 - Appendix.pdf:19-41](), [3 - Chapter 8 Value Function Methods.pdf:31-41]()

---

# Page: Lecture Slides and Errata

# Lecture Slides and Errata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [5 - Errata for the Springer version.pdf](5 - Errata for the Springer version.pdf)
- [Lecture slides/Readme.md](Lecture slides/Readme.md)
- [Lecture slides/slidesContinuouslyUpdated/L1-Basic concepts.pdf](Lecture slides/slidesContinuouslyUpdated/L1-Basic concepts.pdf)
- [Lecture slides/slidesForMyLectureVideos/L1-basic concepts.pdf](Lecture slides/slidesForMyLectureVideos/L1-basic concepts.pdf)
- [Readme_Images/EnglishLectureVideo.png](Readme_Images/EnglishLectureVideo.png)

</details>



This page provides detailed information regarding the two distinct sets of lecture slides provided in this repository and documents the known errata for the Springer edition of the book "Mathematical Foundation of Reinforcement Learning".

## Lecture Slides Sets

The repository contains two parallel sets of lecture slides located within the `Lecture slides/` directory. These sets serve different pedagogical purposes and are maintained at different update frequencies.

### Comparison of Slide Sets

| Slide Set | Directory | Purpose | Update Frequency |
| :--- | :--- | :--- | :--- |
| **Continuously Updated** | `Lecture slides/slidesContinuouslyUpdated/` | General study, latest corrections, and improved content. | High (ongoing improvements). |
| **Lecture Video Slides** | `Lecture slides/slidesForMyLectureVideos/` | Reference for viewers of the online lecture videos. | Static (matches recorded content). |

#### slidesContinuouslyUpdated
This folder contains the most recent versions of the lecture materials. It includes minor typo corrections, content adjustments, and improved visualizations that have been added since the original lecture videos were recorded [Lecture slides/Readme.md:5-9](). Users who are not specifically following the online video series are encouraged to use these files for the most accurate and up-to-date information [Lecture slides/Readme.md:9-9](). These slides often incorporate high-resolution figures such as `fig_bookMap1.pdf` to guide students through the curriculum [Lecture slides/slidesContinuouslyUpdated/L1-Basic concepts.pdf:70-73]().

#### slidesForMyLectureVideos
This folder contains the exact slides used by the author during the recording of the official lecture video series [Lecture slides/Readme.md:3-3](). These are maintained to ensure consistency for students watching the videos, even if newer corrections exist in the parallel folder [Lecture slides/Readme.md:7-7](). These slides reference foundational visual intuition assets like `fig_gridIntuition.pdf` [Lecture slides/slidesForMyLectureVideos/L1-basic concepts.pdf:102-105]().

### Slide Content Structure
The slides are organized by lecture, typically following the chapter structure of the book. For example, Lecture 1 covers basic concepts including the agent-environment interface and MDP foundations [Lecture slides/slidesContinuouslyUpdated/L1-Basic concepts.pdf:1-11]().

**Sources:**
* [Lecture slides/Readme.md:1-11]()
* [Lecture slides/slidesContinuouslyUpdated/L1-Basic concepts.pdf:1-11]()
* [Lecture slides/slidesForMyLectureVideos/L1-basic concepts.pdf:1-12]()

---

## Springer Version Errata

For readers using the physical or digital version published by Springer, an errata document is provided to correct technical inaccuracies or typographical errors identified post-publication.

### Document Location
The errata is maintained in the root or relevant subdirectory as a PDF file: `5 - Errata for the Springer version.pdf` [5 - Errata for the Springer version.pdf:1-6]().

### Scope of Corrections
The errata document typically addresses:
* **Mathematical Notation:** Corrections to indices, summation limits, or variable definitions in Bellman equations.
* **Algorithm Pseudocode:** Clarifications in steps for algorithms like Q-learning or Policy Iteration.
* **Cross-references:** Fixes for incorrect pointers to figures, tables, or equations within the Springer text.

**Sources:**
* [5 - Errata for the Springer version.pdf:1-21]()

---

## Technical Mapping: Resources to Content

The following diagram illustrates how the different slide sets and the errata document relate to the core learning materials and the online video content.

### Resource Flow and Selection Logic
"Logic for choosing between slide versions and checking errata."

```mermaid
graph TD
    User["Student/Developer"] --> Choice{"Watching Videos?"}
    Choice -- "Yes" --> VideoSlides["Lecture slides/slidesForMyLectureVideos/"]
    Choice -- "No" --> UpdatedSlides["Lecture slides/slidesContinuouslyUpdated/"]
    
    UpdatedSlides --> Study["Study Theoretical Foundation"]
    VideoSlides --> Study
    
    Study --> CheckErrata["Consult 5 - Errata for the Springer version.pdf"]
    CheckErrata --> Book["Springer Book Content"]
    
    subgraph "Slide Entities"
        VideoSlides
        UpdatedSlides
    end
```

**Sources:**
* [Lecture slides/Readme.md:1-11]()
* [5 - Errata for the Springer version.pdf:3-21]()

### Code and Figure Integration
Lecture slides often reference figures generated by the `src/grid_world.py` implementation or MATLAB scripts like `main_example.m`.

```mermaid
graph LR
    subgraph "Visual Assets"
        FigGrid["fig_gridIntuition.pdf"]
        FigBookMap["fig_bookMap1.pdf"]
    end

    subgraph "Lecture Slides"
        L1_PDF["L1-Basic concepts.pdf"]
    end

    subgraph "Code Generators"
        PY_GW["src/grid_world.py"]
        MAT_GW["MATLAB/main_example.m"]
    end

    PY_GW -.->|"Generates Logic for"| FigGrid
    MAT_GW -.->|"Generates Logic for"| FigGrid
    FigGrid --> L1_PDF
    FigBookMap --> L1_PDF
```

**Sources:**
* [Lecture slides/slidesContinuouslyUpdated/L1-Basic concepts.pdf:70-73]()
* [Lecture slides/slidesForMyLectureVideos/L1-basic concepts.pdf:102-105]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3 - Chapter 1 Basic Concepts.pdf](3 - Chapter 1 Basic Concepts.pdf)
- [3 - Chapter 10 Actor-Critic Methods.pdf](3 - Chapter 10 Actor-Critic Methods.pdf)
- [3 - Chapter 2 State Values and Bellman Equation.pdf](3 - Chapter 2 State Values and Bellman Equation.pdf)
- [3 - Chapter 3 Optimal State Values and Bellman Optimality Equation.pdf](3 - Chapter 3 Optimal State Values and Bellman Optimality Equation.pdf)
- [3 - Chapter 4 Value Iteration and Policy Iteration.pdf](3 - Chapter 4 Value Iteration and Policy Iteration.pdf)
- [3 - Chapter 5 Monte Carlo Methods.pdf](3 - Chapter 5 Monte Carlo Methods.pdf)
- [3 - Chapter 6 Stochastic Approximation.pdf](3 - Chapter 6 Stochastic Approximation.pdf)
- [3 - Chapter 7 Temporal-Difference Methods.pdf](3 - Chapter 7 Temporal-Difference Methods.pdf)
- [3 - Chapter 8 Value Function Methods.pdf](3 - Chapter 8 Value Function Methods.pdf)
- [3 - Chapter 9 Policy Gradient Methods.pdf](3 - Chapter 9 Policy Gradient Methods.pdf)
- [4 - Appendix.pdf](4 - Appendix.pdf)
- [Code for grid world/python_version/src/grid_world.py](Code for grid world/python_version/src/grid_world.py)
- [Readme.md](Readme.md)

</details>



This glossary defines technical terms, mathematical notation, and implementation-specific jargon used throughout the "Mathematical Foundation of Reinforcement Learning" codebase and textbook.

## Core RL Concepts

### Markov Decision Process (MDP)
The formal mathematical framework used to describe the RL problem. It is defined by the tuple $(S, A, R, P, \gamma)$.
*   **State ($S$):** The set of all possible situations in the environment [3 - Chapter 1 Basic Concepts.pdf:3-4]().
*   **Action ($A(s)$):** The set of possible moves available to the agent in state $s$ [3 - Chapter 1 Basic Concepts.pdf:3-4]().
*   **Reward ($R$):** A scalar value received after transitioning from one state to another [3 - Chapter 1 Basic Concepts.pdf:3-4]().
*   **Transition Probability ($P$):** The probability of moving to state $s'$ from $s$ given action $a$ [3 - Chapter 1 Basic Concepts.pdf:3-4]().
*   **Discount Factor ($\gamma$):** A value in $[0, 1)$ that determines the present value of future rewards [3 - Chapter 1 Basic Concepts.pdf:3-4]().
*   **Chapter Reference:** Chapter 1.
*   **Code Pointer:** `GridWorld` class initialization in `Code for grid world/python_version/src/grid_world.py`.

### Policy ($\pi$)
A mapping from states to probabilities of selecting each possible action.
*   **Deterministic Policy:** Maps a state to a single action [3 - Chapter 1 Basic Concepts.pdf:3-4]().
*   **Stochastic Policy:** Maps a state to a probability distribution over actions [3 - Chapter 1 Basic Concepts.pdf:3-4]().
*   **Code Pointer:** Represented in the Python implementation as a dictionary or matrix where keys are states and values are action distributions.

### Value Functions
*   **State-Value Function ($v_\pi(s)$):** The expected return starting from state $s$ and following policy $\pi$ [3 - Chapter 2 State Values and Bellman Equation.pdf:3-4]().
*   **Action-Value Function ($q_\pi(s, a)$):** The expected return starting from state $s$, taking action $a$, and thereafter following policy $\pi$ [3 - Chapter 2 State Values and Bellman Equation.pdf:75-75]().
*   **Optimal Value Function ($v^*(s)$):** The maximum state-value function over all possible policies [3 - Chapter 3 Optimal State Values and Bellman Optimality Equation.pdf:3-4]().
*   **Chapter Reference:** Chapters 2 and 3.

---

## Codebase Entities and Mappings

The following diagram bridges the gap between the mathematical definitions used in the book and the class/variable names found in the Python implementation.

### Natural Language to Code Entity Mapping
```mermaid
graph TD
    subgraph "Mathematical Space"
        M_S["State (s)"]
        M_A["Action (a)"]
        M_R["Reward (r)"]
        M_P["Transition (p)"]
        M_PI["Policy (π)"]
        M_G["Return (G_t)"]
    end

    subgraph "Code Entity Space (grid_world.py)"
        C_S["self.state (tuple)"]
        C_A["action (int/str)"]
        C_R["reward (float)"]
        C_P["self.transition_matrix"]
        C_PI["self.policy"]
        C_G["cumulative_reward"]
    end

    M_S -.-> C_S
    M_A -.-> C_A
    M_R -.-> C_R
    M_P -.-> C_P
    M_PI -.-> C_PI
    M_G -.-> C_G
```
**Sources:** [3 - Chapter 1 Basic Concepts.pdf:3-4](), [Code for grid world/python_version/src/grid_world.py]()

---

## Algorithm Glossary

### Bellman Equation
A recursive definition for value functions. It expresses the value of a state as the immediate reward plus the discounted value of the next state [3 - Chapter 2 State Values and Bellman Equation.pdf:3-4]().
*   **Matrix-Vector Form:** $v_\pi = r_\pi + \gamma P_\pi v_\pi$, allowing for a direct analytical solution $v_\pi = (I - \gamma P_\pi)^{-1} r_\pi$ [3 - Chapter 2 State Values and Bellman Equation.pdf:74-74]().

### Dynamic Programming (DP)
Methods that require a perfect model of the environment ($P$ and $R$ are known).
*   **Value Iteration:** Repeatedly applying the Bellman optimality backup to find $v^*$ [3 - Chapter 4 Value Iteration and Policy Iteration.pdf:80-80]().
*   **Policy Iteration:** Alternating between Policy Evaluation and Policy Improvement [3 - Chapter 4 Value Iteration and Policy Iteration.pdf:81-81]().
*   **Truncated Policy Iteration:** A variation where policy evaluation is stopped early to save computation [3 - Chapter 4 Value Iteration and Policy Iteration.pdf:82-82]().

### Temporal-Difference (TD) Learning
A model-free approach that learns from incomplete episodes by updating estimates based on other learned estimates (bootstrapping) [3 - Chapter 7 Temporal-Difference Methods.pdf:3-4]().
*   **TD(0):** Updates the state value using the TD error: $v(S_t) \leftarrow v(S_t) + \alpha [R_{t+1} + \gamma v(S_{t+1}) - v(S_t)]$.
*   **Sarsa:** On-policy TD control ($S_t, A_t, R_{t+1}, S_{t+1}, A_{t+1}$).
*   **Q-Learning:** Off-policy TD control using the maximum possible value of the next state [3 - Chapter 7 Temporal-Difference Methods.pdf:3-4]().

### Stochastic Approximation
A family of iterative methods for finding roots of functions or optimizing objectives when only noisy observations are available [3 - Chapter 6 Stochastic Approximation.pdf:3-4]().
*   **Robbins-Monro (RM) Algorithm:** Provides the conditions on step sizes $\alpha_k$ (e.g., $\sum \alpha_k = \infty, \sum \alpha_k^2 < \infty$) for convergence [3 - Chapter 6 Stochastic Approximation.pdf:3-4]().

---

## System Data Flow

This diagram illustrates how data flows through a typical implementation of an RL agent interacting with the `GridWorld` environment.

### Data Flow Diagram
```mermaid
sequenceDiagram
    participant A as RL_Algorithm (src/grid_world.py)
    participant E as GridWorld_Env
    
    Note over A,E: Setup via arguments.py
    A->>E: reset()
    E-->>A: initial_state (self.state)
    
    loop Step Loop
        A->>A: policy_lookup(state)
        A->>E: step(action)
        E->>E: update_internal_state()
        E-->>A: next_state, reward, done
        Note right of A: Update Value/Policy (Chapters 4-10)
        A->>A: compute_td_error()
        A->>A: backprop_or_table_update()
    end
```
**Sources:** [Code for grid world/python_version/src/grid_world.py](), [3 - Chapter 7 Temporal-Difference Methods.pdf:3-4]()

---

## Abbreviations and Jargon

| Term | Full Name | Definition | Chapter |
| :--- | :--- | :--- | :--- |
| **MDP** | Markov Decision Process | The mathematical framework for RL [3 - Chapter 1 Basic Concepts.pdf:3-4](). | 1 |
| **BOE** | Bellman Optimality Equation | The equation $v = \max_a \sum p(s',r\|s,a)[r + \gamma v(s')]$ [3 - Chapter 3 Optimal State Values and Bellman Optimality Equation.pdf:3-4](). | 3 |
| **GPI** | Generalized Policy Iteration | The general concept of interacting policy evaluation and improvement [3 - Chapter 4 Value Iteration and Policy Iteration.pdf:3-4](). | 4 |
| **MC** | Monte Carlo | Methods that learn from raw experience without a model [3 - Chapter 5 Monte Carlo Methods.pdf:3-4](). | 5 |
| **RM** | Robbins-Monro | A stochastic approximation algorithm for root finding [3 - Chapter 6 Stochastic Approximation.pdf:3-4](). | 6 |
| **TD** | Temporal Difference | Learning based on the difference between successive estimates [3 - Chapter 7 Temporal-Difference Methods.pdf:3-4](). | 7 |
| **DQN** | Deep Q-Network | Q-learning using a deep neural network as a function approximator [3 - Chapter 8 Value Function Methods.pdf:3-4](). | 8 |
| **PG** | Policy Gradient | Methods that optimize the policy directly via gradient ascent [3 - Chapter 9 Policy Gradient Methods.pdf:3-4](). | 9 |
| **AC** | Actor-Critic | Methods that use an "Actor" (policy) and a "Critic" (value function) [3 - Chapter 10 Actor-Critic Methods.pdf:3-4](). | 10 |

**Sources:**
*   [3 - Chapter 1 Basic Concepts.pdf:3-4]()
*   [3 - Chapter 2 State Values and Bellman Equation.pdf:3-4]()
*   [3 - Chapter 3 Optimal State Values and Bellman Optimality Equation.pdf:3-4]()
*   [3 - Chapter 4 Value Iteration and Policy Iteration.pdf:3-4]()
*   [3 - Chapter 5 Monte Carlo Methods.pdf:3-4]()
*   [3 - Chapter 6 Stochastic Approximation.pdf:3-4]()
*   [3 - Chapter 7 Temporal-Difference Methods.pdf:3-4]()
*   [3 - Chapter 8 Value Function Methods.pdf:3-4]()
*   [3 - Chapter 9 Policy Gradient Methods.pdf:3-4]()
*   [3 - Chapter 10 Actor-Critic Methods.pdf:3-4]()
*   [Code for grid world/python_version/src/grid_world.py]()
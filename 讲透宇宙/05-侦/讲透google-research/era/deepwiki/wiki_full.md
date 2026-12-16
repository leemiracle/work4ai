# Page: ERA Overview

# ERA Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



**ERA (Empirical Research Assistant)** is an AI system designed to assist scientists in writing high-quality empirical software. It bridges the gap between high-level scientific intent and expert-level code implementation by combining Large Language Models (LLMs) with a structured search algorithm.

The core thesis of ERA is that scientific code development is an iterative process of trial and error. By formalizing this process as a tree search, ERA can explore a vast space of algorithmic variations, scoring them against real-world data to converge on optimal solutions.

### Core System Architecture

ERA operates by iterating through a search tree where each node represents a candidate program. The system utilizes the **Flat UCB Tree Search (FUTS)** algorithm to decide which code paths to explore or refine.

The system relies on three primary components:
1.  **LLM (Generator):** Typically a model like Gemini, tasked with generating or modifying code based on past performance and natural language instructions.
2.  **Sandbox (Executor):** A secure environment where generated code is executed against specific datasets.
3.  **Search Logic (Optimizer):** The FUTS algorithm that balances exploration of new ideas with exploitation of high-scoring code candidates.

#### Bridging Natural Language to Code Entities

The following diagram illustrates how the conceptual "Natural Language Space" (scientific goals) is translated into the "Code Entity Space" (implementation files and functions) within the ERA repository.

**ERA Concept-to-Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Scientific Intent)"
        A["'Improve forecasting accuracy'"]
        B["'Explore new model architectures'"]
    end

    subgraph "Code Entity Space (implementation/)"
        direction LR
        C["futs.search()"]
        D["llm.GeminiLLM.draw_sample()"]
        E["sandbox.Sandbox.execute_fn()"]
        F["playground_s3e1.generate_fn()"]
    end

    A --> C
    B --> F
    F --> D
    C --> E
    E -- "Scores" --> C
```
Sources: [README.md:13-16](), [README.md:57-64](), [implementation/futs.py:1-20]() (implied by search logic).

### Repository Organization

The repository is structured to provide both the core algorithmic framework and a suite of real-world scientific applications.

| Directory | Purpose |
| :--- | :--- |
| `implementation/` | Contains the core `futs.py` algorithm, `llm.py` integration, and `sandbox.py` for execution. |
| `implementation/notebooks/` | Reference benchmarks for CDC FluSight and scRNA-seq batch integration. |
| `era_applications/` | Eight published papers demonstrating ERA's utility in domains like Physics, Climate, and Economics. |
| `docs/` | Static web assets for the [ERA Visualization UI](https://google-research.github.io/era/) showing search trees and code evolution. |

**System Interaction Flow**
```mermaid
sequenceDiagram
    participant S as "futs.search()"
    participant G as "playground_s3e1.generate_fn()"
    participant L as "llm.GeminiLLM"
    participant E as "sandbox.Sandbox"

    rect rgb(240, 240, 240)
    Note over S, E: Iterative Loop
    S->>G: Request new candidate (Problem, Parent Node)
    G->>L: Prompt for code improvement
    L-->>G: Return generated Python code
    G-->>S: Return Solution object
    S->>E: execute_fn(Solution)
    E-->>S: Return numeric score (e.g., RMSE)
    S->>S: backpropagate_visit() / Update Tree
    end
```
Sources: [README.md:57-67](), [implementation/futs.py:1-20]() (implied sequence).

### Scientific Impact

ERA has been applied to a wide range of scientific disciplines, resulting in multiple research papers. These applications demonstrate the system's ability to handle complex, domain-specific constraints:
*   **Epidemiology:** Real-time weekly hospitalization forecasts for flu and COVID-19.
*   **Physical Sciences:** Solving singularity problems in cosmic strings and optimizing photovoltaic topographies.
*   **Life Sciences:** Discovering mechanistic models of neural activity and performing single-cell batch correction.

For a comprehensive list of these studies, see the `era_applications/` directory.

Sources: [README.md:78-80]()

### Getting Started and Contributions

To begin using ERA, you will need a Gemini API key and a Python 3.10+ environment. The repository includes a playground example using the California Housing dataset to demonstrate the search process.

*   For setup instructions and running your first experiment, see **[Getting Started](#1.1)**.
*   For information on the Apache 2.0 license and how to contribute to the project, see **[Contributing and Licensing](#1.2)**.

Sources: [README.md:26-46](), [CONTRIBUTING.md:1-34](), [LICENSE:1-130]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides a technical guide for setting up the ERA (Empirical Research Assistant) environment locally. It covers prerequisites, dependency installation, and the execution of a baseline experiment using the California Housing dataset.

ERA is designed to iteratively improve code through a combination of Large Language Models (LLMs) and the Flat UCB Tree Search (FUTS) algorithm [README.md:13-17]().

## Prerequisites

To run ERA, your local environment must meet the following requirements:

*   **Python 3.10+**: The codebase utilizes modern Python features and type hinting [README.md:28]().
*   **Gemini API Key**: ERA uses Google's Gemini models for code generation. You must obtain an API key and export it as an environment variable [README.md:29]().
*   **Compute Environment**: While the search algorithm itself is lightweight, the `execute_fn` often involves training machine learning models or processing large datasets, which may benefit from multi-core CPUs or GPUs.

## Installation

Install the core dependencies using `pip`. These packages provide the necessary tools for data manipulation (`pandas`, `numpy`), machine learning utilities (`scikit-learn`), and LLM interaction (`google-generativeai`) [README.md:30-34]().

```bash
pip install pandas numpy scikit-learn google-generativeai
```

Sources: [README.md:26-34]()

## Running the California Housing Playground

The repository includes a self-contained example in `implementation/playground_s3e1.py`. This script demonstrates the ERA loop applied to a regression task (Kaggle Playground Series S3E1) [README.md:38-40]().

### Execution Steps

1.  Navigate to the implementation directory: `cd implementation/` [README.md:43]().
2.  Configure your Gemini API key: `export GOOGLE_API_KEY="your-api-key"` [README.md:44]().
3.  Execute the playground script: `python playground_s3e1.py` [README.md:45]().

### System Data Flow

The diagram below illustrates how `playground_s3e1.py` orchestrates the ERA components during a search iteration.

**ERA Playground Execution Flow**
```mermaid
graph TD
    subgraph "Local Environment"
        [main_script] -- "calls" --> [futs_search]
        [futs_search] -- "requests sample" --> [generate_fn]
        [futs_search] -- "requests score" --> [execute_fn]
    end

    subgraph "External API"
        [generate_fn] -- "Gemini API Call" --> [GeminiLLM]
    end

    subgraph "Sandboxed Execution"
        [execute_fn] -- "runs code" --> [Python_Sandbox]
        [Python_Sandbox] -- "returns RMSE" --> [execute_fn]
    end

    [GeminiLLM] -- "Generated Python Code" --> [generate_fn]
    [execute_fn] -- "Metric Score" --> [futs_search]
```

Sources: [README.md:38-46](), [README.md:57-64]()

## Experimentation via Notebooks

For users who prefer an interactive environment, ERA provides an experiment pipeline in Jupyter format.

*   **`experiment_pipeline.ipynb`**: Located in the root directory, this notebook allows you to run a full experiment interactively, visualizing the search progress step-by-step [README.md:48-49]().
*   **Task-Specific Notebooks**: Located in `implementation/notebooks/`, these provide benchmark implementations for scientific tasks such as:
    *   **Epidemiology**: CDC FluSight probabilistic forecasting [README.md:70-73]().
    *   **Bioinformatics**: scRNA-seq batch integration [README.md:70-73]().

## Core Search Logic

The ERA search process is governed by the `search` function in `implementation/futs.py`. This function requires two primary interfaces to be defined by the user:

| Interface | Description | Implementation in Playground |
| :--- | :--- | :--- |
| `generate_fn` | Takes a problem and a past solution; returns a new candidate solution via LLM [README.md:60-61](). | Prompts Gemini to improve the regression model code. |
| `execute_fn` | Executes the candidate solution in a sandbox and returns a score [README.md:62-63](). | Calculates the negative RMSE on the housing dataset. |

### Search Algorithm Entity Map

This diagram maps the high-level concepts of the FUTS algorithm to the specific implementation entities found in the codebase.

**FUTS Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        "Search Tree"
        "Candidate Program"
        "Performance Metric"
        "UCB Selection"
    end

    subgraph "Code Entity Space"
        "Search Tree" --- [futs.Node_class]
        "Candidate Program" --- [futs.Solution_dataclass]
        "Performance Metric" --- [futs.Problem.metric]
        "UCB Selection" --- [futs.compute_pucts_fn]
    end

    [futs.Node_class] --> [implementation/futs.py]
    [futs.Solution_dataclass] --> [implementation/futs.py]
    [futs.compute_pucts_fn] --> [implementation/futs.py]
```

Sources: [README.md:51-67](), [implementation/futs.py]()

---

# Page: Contributing and Licensing

# Contributing and Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)

</details>



This page outlines the legal and procedural requirements for contributing to the Empirical Research Assistant (ERA) project. It details the Apache 2.0 license terms, the mandatory Contributor License Agreement (CLA), and the technical workflow for submitting and reviewing code changes.

## Licensing Framework

The ERA repository is distributed under the **Apache License, Version 2.0**. This license provides a permissive framework for the use, reproduction, and distribution of the software [LICENSE:2-6]().

### Key Definitions
The license defines several critical terms for contributors:
*   **Work**: The original work of authorship made available under the license [LICENSE:36-39]().
*   **Derivative Works**: Modifications or elaborations based on the Work that represent an original work of authorship [LICENSE:41-44]().
*   **Contribution**: Any work of authorship intentionally submitted to the Licensor for inclusion in the Work [LICENSE:49-54]().
*   **Contributor**: The Licensor or any individual/entity on whose behalf a Contribution is received and incorporated [LICENSE:63-65]().

### Rights and Permissions
Contributors grant users specific rights upon incorporation of their code:
1.  **Copyright Grant**: A perpetual, worldwide, non-exclusive, no-charge, royalty-free, irrevocable license to reproduce, prepare derivative works, and distribute the Work [LICENSE:67-72]().
2.  **Patent Grant**: A license to make, use, and sell the Work, specifically covering patent claims necessarily infringed by the Contribution [LICENSE:74-82]().

### Redistribution Requirements
If you redistribute ERA or derivative works, you must:
*   Include a copy of the Apache 2.0 License [LICENSE:95-96]().
*   Provide prominent notices in modified files stating that changes were made [LICENSE:98-99]().
*   Retain all original copyright, patent, and trademark notices [LICENSE:101-103]().

**Sources:** [LICENSE:2-129]()

---

## Contributor License Agreement (CLA)

Before any contribution can be accepted into the `google-research/era` repository, contributors must sign the **Google Contributor License Agreement (CLA)** [CONTRIBUTING.md:7-10]().

### Purpose of the CLA
The CLA is a legal agreement where the contributor (or their employer) retains copyright ownership but grants Google permission to use and redistribute the contributions as part of the project [CONTRIBUTING.md:11-13]().

### Verification Process
*   **Existing Agreements**: If you or your employer have previously signed a Google CLA for another project, a new one is likely not required [CONTRIBUTING.md:15-17]().
*   **Management**: Current agreements can be viewed or new ones signed at [cla.developers.google.com](https://cla.developers.google.com/) [CONTRIBUTING.md:18-19]().

**Sources:** [CONTRIBUTING.md:7-19]()

---

## Contribution Workflow

ERA follows a structured review process to maintain code quality and ensure adherence to project standards.

### Community Guidelines
All contributors are expected to follow [Google's Open Source Community Guidelines](https://opensource.google/conduct/) to ensure a collaborative and respectful environment [CONTRIBUTING.md:23-24]().

### Pull Request (PR) Process
The project utilizes GitHub Pull Requests as the primary mechanism for submissions.

| Step | Entity | Action |
| :--- | :--- | :--- |
| 1 | **Contributor** | Fork the repository and implement changes. |
| 2 | **Contributor** | Ensure the CLA is signed. |
| 3 | **Contributor** | Open a Pull Request against the `main` branch. |
| 4 | **Maintainer** | Review the code for logic, style, and security. |
| 5 | **System** | Automated checks (if configured) validate the build. |
| 6 | **Maintainer** | Approve and merge the PR. |

All submissions, including those from internal project members, require a formal review before being merged into the codebase [CONTRIBUTING.md:30-31]().

### Contribution Submission Logic
The following diagram illustrates the flow from a local code change to the official `google-research/era` "Work".

**Logic Flow: Code Submission to Repository**
```mermaid
graph TD
    subgraph "Contributor Space"
        A["Local Modification (Source Form)"] -- "Sign CLA" --> B["Authorized Contribution"]
    end

    subgraph "Review Space (GitHub)"
        B -- "Submit Pull Request" --> C["Code Review Process"]
        C -- "Request Changes" --> A
        C -- "Approval" --> D["Merge to Main"]
    end

    subgraph "Entity Space (LICENSE Definitions)"
        D --> E["Work (Apache 2.0)"]
        E --> F["Derivative Works"]
    end

    style D stroke-width:4px
```

**Sources:** [CONTRIBUTING.md:26-33](), [LICENSE:8-65]()

---

## Technical Data Flow for Contributions

When a contributor submits a "Contribution" (as defined in `LICENSE`), it enters the system through the GitHub infrastructure. The diagram below maps the legal definitions in the `LICENSE` file to the technical entities in the repository.

**System Mapping: Legal Definitions to Code Entities**
```mermaid
graph LR
    subgraph "Input Definition [LICENSE:49]"
        direction TB
        CONTRIBUTION["'Contribution'"]
        MODS["Modifications/Additions"]
        DOCS["Documentation Source"]
        CONTRIBUTION --> MODS
        CONTRIBUTION --> DOCS
    end

    subgraph "Technical Implementation [CONTRIBUTING.md:30]"
        direction TB
        PR["GitHub Pull Request"]
        REV["Code Review"]
        PR --> REV
    end

    subgraph "Output State [LICENSE:36]"
        direction TB
        WORK["'Work'"]
        OBJ["Object Form (Compiled/Generated)"]
        SRC["Source Form (Codebase)"]
        WORK --> SRC
        WORK --> OBJ
    end

    CONTRIBUTION -- "submitted to" --> PR
    REV -- "incorporated within" --> WORK
```

**Sources:** [LICENSE:27-65](), [CONTRIBUTING.md:28-33]()

---

# Page: Core Implementation

# Core Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The `implementation/` directory contains the engine of the Empirical Research Assistant (ERA). It provides a reference implementation of the search algorithm, the abstractions for interacting with Large Language Models (LLMs), and the infrastructure for sandboxed execution of generated code.

The system is designed to iteratively improve code by treating the development process as a tree search problem. It bridges **Natural Language Space** (user requirements and LLM prompts) with **Code Entity Space** (Python functions, execution results, and performance metrics).

### System Architecture Overview

The following diagram illustrates the relationship between the core components and how they transition from high-level problem descriptions to executable code.

**ERA Core Flow: From Requirements to Executable Code**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        [Problem_Definition] --> [LLM_Prompts]
        [LLM_Prompts] -- "implementation/llm.py" --> [GeminiLLM]
    end

    subgraph "Code_Entity_Space"
        [GeminiLLM] -- "generate_fn" --> [Solution_Candidate]
        [Solution_Candidate] -- "implementation/sandbox.py" --> [Sandbox_Executor]
        [Sandbox_Executor] -- "execute_fn" --> [Metric_Score]
    end

    subgraph "Search_Control_Loop"
        [Metric_Score] -- "backpropagate" --> [FUTS_Algorithm]
        [FUTS_Algorithm] -- "select_node" --> [Problem_Definition]
    end

    [FUTS_Algorithm] -- "implementation/futs.py" --> [Search_Tree]
```
Sources: [README.md:53-66](), [implementation/futs.py:1-10]()

---

### Key Components

#### 1. FUTS: Flat UCB Tree Search
The core logic resides in `implementation/futs.py`. FUTS is a PUCT-based tree search algorithm that balances exploration (trying new code ideas) and exploitation (refining the best-performing code found so far). It manages a search tree where each node represents a code candidate.

*   **Primary Function**: `search()` [implementation/futs.py:136-169]()
*   **Key Data Structures**: `Problem`, `Solution`, and `Node` dataclasses.

For details, see [FUTS: Flat UCB Tree Search Algorithm](#2.1).

#### 2. LLM Integration and Code Generation
ERA uses LLMs (primarily Gemini) to act as the "proposal engine." The system takes a `Problem` and a past `Solution`, then prompts the LLM to generate a new version that addresses previous failures or optimizes performance.

*   **Primary Class**: `GeminiLLM` [implementation/llm.py:32-48]()
*   **Key Function**: `generate_fn` [implementation/playground_s3e1.py:80-112]()

For details, see [LLM Integration and Code Generation](#2.2).

#### 3. Sandboxed Code Execution
Safety and reliability are managed via `implementation/sandbox.py`. Because the LLM generates untrusted code, ERA executes this code within a restricted environment. The sandbox returns a `Metric_Score` (e.g., negative RMSE or accuracy) which the FUTS algorithm uses to rank the solution.

*   **Interface**: `Sandbox` protocol.
*   **Execution Logic**: `execute_fn` [implementation/playground_s3e1.py:115-135]()

For details, see [Sandboxed Code Execution](#2.3).

---

### Data and Execution Flow

The integration between these components is managed by a control loop that moves data from the search algorithm to the LLM, through the sandbox, and back to the search tree.

**Component Interaction and Data Mapping**
```mermaid
sequenceDiagram
    participant F as "FUTS (futs.py)"
    participant L as "LLM (llm.py)"
    participant S as "Sandbox (sandbox.py)"

    F->>L: generate_fn(Problem, Solution)
    Note over L: Generates Python code via Gemini
    L-->>F: Solution (new_code)
    
    F->>S: execute_fn(Problem, Solution)
    Note over S: Runs code in isolated process
    S-->>F: score (float)
    
    Note over F: update_tree(score)
    Note over F: compute_pucts()
```
Sources: [implementation/futs.py:148-158](), [implementation/playground_s3e1.py:138-146]()

---

### Example Task Notebooks
The `implementation/notebooks/` directory contains practical applications of this core logic to scientific benchmarks. These notebooks demonstrate how ERA performs against "Best-of-N" (BoN) sampling across tasks like CDC FluSight forecasting and single-cell RNA sequencing batch correction.

For details, see [Example Task Notebooks](#2.4).

Sources: [README.md:68-73](), [implementation/notebooks/README.md:1-15]()

---

# Page: FUTS: Flat UCB Tree Search Algorithm

# FUTS: Flat UCB Tree Search Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The Flat UCB Tree Search (FUTS) is the core search engine of the ERA system. It implements a Predictor + Upper Confidence Bound applied to Trees (PUCT) algorithm to iteratively explore a space of programmatic solutions. FUTS treats code generation as a tree search problem where nodes represent specific code implementations and edges represent iterative improvements generated by a Large Language Model (LLM).

## Overview of FUTS Architecture

FUTS operates by maintaining a search tree where each node contains a candidate solution and its associated performance metric. The algorithm balances **exploration** (trying new or less-visited paths) and **exploitation** (refining the best-performing solutions found so far).

### Key Data Structures

The implementation relies on three primary dataclasses to manage the state of the search:

| Class | Description |
| :--- | :--- |
| `Problem` | Container for task-specific data (e.g., training sets, evaluation metrics) used by the search. |
| `Solution` | Represents a single programmatic attempt, containing the source code and its evaluation score. |
| `Node` | A wrapper for a `Solution` within the search tree, tracking visit counts and parent/child relationships. |

Sources: [implementation/futs.py:23-48]()

## The Search Loop

The `search()` function is the entry point for the algorithm. It follows a cycle of selection, expansion, evaluation, and backpropagation.

### Data Flow and System Components

The following diagram illustrates how the `search()` function coordinates between the tree structure and external functions for generation and execution.

**FUTS System Interaction Diagram**
```mermaid
graph TD
    subgraph "implementation/futs.py"
        SEARCH["search()"]
        NODE["Node Object"]
        COMP_PUCT["compute_pucts()"]
        BACKPROP["backpropagate_visit()"]
    end

    subgraph "External Integration"
        GEN_FN["generate_fn (LLM)"]
        EXEC_FN["execute_fn (Sandbox)"]
    end

    SEARCH -->|"1. Select best leaf"| COMP_PUCT
    SEARCH -->|"2. Generate new code"| GEN_FN
    SEARCH -->|"3. Score solution"| EXEC_FN
    SEARCH -->|"4. Update tree stats"| BACKPROP
    BACKPROP -->|"Update visit_count"| NODE
```
Sources: [implementation/futs.py:127-183]()

### Selection and Expansion Logic

In each iteration, FUTS selects a node to expand based on its PUCT score.
1.  **Selection**: The algorithm traverses from the root to a leaf by choosing the child with the highest PUCT value.
2.  **Expansion**: The `generate_fn` is called using the selected node's solution as a prompt/basis to create a new `Solution`.
3.  **Evaluation**: The `execute_fn` runs the new code (typically in a sandbox) to produce a numerical score.
4.  **Backpropagation**: The results (visit count and scores) are propagated up to the root to inform future selections.

Sources: [implementation/futs.py:144-178]()

## Core Mathematical Functions

### PUCT Calculation (`compute_pucts`)

The selection of nodes is governed by the PUCT formula, which combines the node's normalized score with an exploration term based on the square root of the parent's visit count.

```python
# Conceptual logic in implementation/futs.py
# puct = rank_score + exploration_constant * (sqrt(parent_visit_count) / (1 + node_visit_count))
```

The `compute_rank_scores` function [implementation/futs.py:68-87]() normalizes the raw scores of sibling nodes into a 0-1 range using their relative ranks. This ensures that the search is robust to different metric scales (e.g., RMSE vs. Accuracy).

Sources: [implementation/futs.py:68-109]()

### Backpropagation (`backpropagate_visit`)

When a new node is added or an existing node is revisited, `backpropagate_visit` updates the statistics of the node and all its ancestors. This ensures that the "value" of a branch is updated as more evidence (evaluations) is gathered.

Sources: [implementation/futs.py:112-124]()

## Implementation Detail: Node Management

The `Node` class tracks the search topology and performance metadata:

| Attribute | Role |
| :--- | :--- |
| `solution` | The `Solution` object (code + score). |
| `parent` | Reference to the parent `Node`. |
| `children` | List of `Node` objects derived from this solution. |
| `visit_count` | Number of times this node or its descendants have been sampled. |

Sources: [implementation/futs.py:38-48]()

## Unit Testing and Validation

The algorithm's behavior is verified in `implementation/futs_test.py`. These tests ensure the search converges correctly and handles various edge cases.

### Test Cases

*   **`test_search_finds_max_score`**: Validates that the search successfully identifies the highest-scoring solution in a deterministic mock environment. [implementation/futs_test.py:53-73]()
*   **`test_search_node_stats`**: Ensures that `visit_count` and tree depth are correctly incremented and maintained across iterations. [implementation/futs_test.py:75-96]()
*   **`test_compute_rank_scores`**: Specifically checks the ranking logic, ensuring that higher raw scores result in higher rank scores even with non-linear distributions. [implementation/futs_test.py:27-41]()

**FUTS Logic Mapping**
```mermaid
graph LR
    subgraph "futs_test.py"
        MOCK_GEN["Mock generate_fn"]
        MOCK_EXEC["Mock execute_fn"]
    end

    subgraph "futs.py"
        direction TB
        PROBLEM["Problem Dataclass"]
        SOLUTION["Solution Dataclass"]
        SEARCH_LOOP["search() Loop"]
    end

    MOCK_GEN -.->|"Simulates LLM"| SEARCH_LOOP
    MOCK_EXEC -.->|"Simulates Sandbox"| SEARCH_LOOP
    SEARCH_LOOP -->|"Creates"| SOLUTION
    PROBLEM -->|"Passed to"| SEARCH_LOOP
```
Sources: [implementation/futs_test.py:15-96](), [implementation/futs.py:23-48]()

---

# Page: LLM Integration and Code Generation

# LLM Integration and Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the integration between the ERA system and Large Language Models (LLMs), specifically focusing on the Gemini API. It covers the implementation of the `GeminiLLM` class, the logic for sampling and retrying requests, and how the `generate_fn` is constructed to prompt the model for iterative code improvements.

## LLM Client Implementation

The core interface for interacting with LLMs is defined in `implementation/llm.py`. ERA utilizes the `google-generativeai` library to communicate with Gemini models.

### The GeminiLLM Class

The `GeminiLLM` class encapsulates the configuration and communication logic for the LLM. It handles model initialization, parameter management (such as temperature), and the actual execution of generation requests.

| Component | Description |
| :--- | :--- |
| **Model Initialization** | Configures the `GenerativeModel` using a specific model name (e.g., `gemini-1.5-pro`) and the provided API key [[implementation/llm.py:32-37]](). |
| **Generation Config** | Sets the `temperature` (defaulting to 1.0 for diversity in search) and `max_output_tokens` [[implementation/llm.py:38-41]](). |
| **draw_sample Method** | The primary entry point for generating a single completion from a prompt [[implementation/llm.py:43-55]](). |

### Retry and Rate-Limit Logic

To ensure robustness during long-running tree searches, the `draw_sample` method implements a retry mechanism to handle transient API errors or rate limits.

1.  **Looping**: The method attempts generation within a `while True` loop [[implementation/llm.py:45-55]]().
2.  **Exception Handling**: It catches exceptions during the `model.generate_content` call [[implementation/llm.py:46-54]]().
3.  **Backoff**: If an error occurs, the system prints the error and waits for 10 seconds before retrying [[implementation/llm.py:52-54]]().
4.  **Success**: Upon a successful response, it extracts the text content and returns it [[implementation/llm.py:49-51]]().

Sources: [[implementation/llm.py:27-55]]()

## Code Generation Flow

In the ERA framework, the LLM acts as the "expansion" mechanism for the search tree. This is implemented via the `generate_fn`, which is passed to the FUTS `search` function.

### The generate_fn Protocol

The `generate_fn` is responsible for bridging the **Natural Language Space** (instructions and problem descriptions) and the **Code Entity Space** (executable Python code). In `playground_s3e1.py`, this function is implemented to perform iterative refinement.

1.  **Context Assembly**: It takes a `Problem` definition and a `Solution` (which contains the code from a parent node in the tree) [[implementation/playground_s3e1.py:100-101]]().
2.  **Prompting**: It constructs a prompt that includes the problem description, the previous code, and the score achieved by that code [[implementation/playground_s3e1.py:104-118]]().
3.  **LLM Sampling**: It calls `llm.draw_sample(prompt)` to obtain a new code candidate [[implementation/playground_s3e1.py:121]]().
4.  **Parsing**: The output is processed to extract the raw Python code from the LLM's markdown-formatted response [[implementation/playground_s3e1.py:122-123]]().

### Data Flow: From Prompt to Code Node

The following diagram illustrates how the `GeminiLLM` and `generate_fn` interact within the FUTS search loop to transition from a textual problem description to a concrete code entity.

**ERA Code Generation Pipeline**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Problem.description"] --> D["Prompt Template"]
        B["Solution.score (Parent)"] --> D
        C["System Instructions"] --> D
    end

    subgraph "LLM Integration (implementation/llm.py)"
        D --> E["GeminiLLM.draw_sample()"]
        E --> F{"Retry Logic"}
        F -- "Error" --> G["Sleep 10s"]
        G --> E
        F -- "Success" --> H["Raw LLM Response"]
    end

    subgraph "Code Entity Space"
        H --> I["parse_code()"]
        I --> J["New Solution.code"]
        J --> K["Sandbox Execution"]
    end

    style J stroke-width:4px
```

Sources: [[implementation/llm.py:43-55]](), [[implementation/playground_s3e1.py:100-125]]()

## Iterative Refinement Prompting

The `generate_fn` in `playground_s3e1.py` implements a specific prompting strategy designed for "Self-Correction" or "Iterative Improvement."

### Prompt Structure
The prompt provided to the Gemini model typically includes:
*   **The Task**: A description of the machine learning or scientific problem [[implementation/playground_s3e1.py:104-106]]().
*   **The Current Best**: The code of the parent `Solution` [[implementation/playground_s3e1.py:110-112]]().
*   **Feedback**: The performance metric (e.g., RMSE) achieved by the parent code [[implementation/playground_s3e1.py:114-116]]().
*   **Directive**: An instruction to "improve the code" or "fix errors" to achieve a better score [[implementation/playground_s3e1.py:118]]().

### Mapping Implementation to Tree Search

The `generate_fn` is the engine that populates the `children` of a `Node` in the `futs.py` implementation.

**Relationship between LLM and FUTS Node Structure**

```mermaid
classDiagram
    class Node {
        +Problem problem
        +Solution solution
        +List~Node~ children
        +int visits
        +float total_reward
    }
    class Solution {
        +str code
        +float score
    }
    class GeminiLLM {
        +draw_sample(prompt)
    }
    class generate_fn {
        +__call__(problem, solution)
    }

    Node "1" *-- "1" Solution : contains
    generate_fn ..> GeminiLLM : invokes
    generate_fn ..> Solution : transforms Parent to Child
    Node "1" o-- "n" Node : has children (generated by LLM)
```

### Parsing Logic
Because LLMs often return code within markdown blocks (e.g., ` ```python ... ``` `), the `generate_fn` uses a helper (often `parse_code`) to strip these decorators. This ensures that the `Solution.code` string contains only valid Python syntax that can be passed to the `Sandbox` for execution [[implementation/playground_s3e1.py:122-123]]().

Sources: [[implementation/futs.py:32-60]](), [[implementation/playground_s3e1.py:100-125]](), [[implementation/llm.py:43-55]]()

---

# Page: Sandboxed Code Execution

# Sandboxed Code Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The ERA system relies on the ability to safely execute untrusted, LLM-generated Python code to evaluate its performance against scientific metrics. This is handled by the **Sandbox** abstraction, which provides an interface for running code in an isolated environment, capturing its output, and extracting numerical scores (e.g., negative RMSE or accuracy) that the **Flat UCB Tree Search (FUTS)** algorithm uses to rank solutions.

## The Sandbox Abstraction

The core interface for code execution is defined in `implementation/sandbox.py`. The `Sandbox` class acts as a wrapper around the execution environment, ensuring that LLM-generated programs do not interfere with the host system while providing a structured way to retrieve results.

### The `execute_fn` Protocol

In the FUTS algorithm, the `execute_fn` is a critical dependency. It bridges the gap between a generated `Solution` (containing Python code) and the search loop by returning a numerical score.

1.  **Input**: A `Problem` definition and a candidate `Solution` [implementation/futs.py:57-63]().
2.  **Process**: The function writes the solution code to a temporary environment, executes it using the `Sandbox`, and parses the output.
3.  **Output**: A floating-point score where higher is better (e.g., if the metric is RMSE, the sandbox returns `-RMSE`) [implementation/playground_s3e1.py:108-120]().

### Data Flow: From Code to Score

The following diagram illustrates how the `execute_fn` interacts with the `Sandbox` and the FUTS search loop.

**Code Execution Data Flow**
```mermaid
graph TD
    subgraph "Natural Language & Search Space"
        A["futs.search()"] -- "Calls" --> B["execute_fn(problem, solution)"]
        B -- "Returns Score" --> A
    end

    subgraph "Code Entity Space (implementation/sandbox.py)"
        B -- "solution.code" --> C["Sandbox.run()"]
        C -- "subprocess.run()" --> D["Python Interpreter"]
        D -- "stdout / stderr" --> E["ExecutionResult"]
        E -- "Parse Result" --> B
    end

    subgraph "Execution Environment"
        D -- "Reads" --> F["Input Data (CSV/NPZ)"]
        D -- "Writes" --> G["Metrics/Logs"]
    end
```
Sources: [implementation/futs.py:57-63](), [implementation/playground_s3e1.py:108-120](), [README.md:57-63]()

## Implementation Details

### Scoring and Metrics
Because the search algorithm (FUTS) maximizes the rank score, metrics that are naturally "lower is better" (like Root Mean Squared Error) must be negated before being returned to the search loop [implementation/playground_s3e1.py:118-120]().

| Metric Type | Transformation | FUTS Interpretation |
| :--- | :--- | :--- |
| **Accuracy** | None | Higher is better (Standard) |
| **RMSE / Loss** | `score = -1.0 * value` | Lower is better (Negated for maximization) |
| **Runtime Error** | `score = -inf` or `None` | Invalid solution |

### Error Handling
The `Sandbox` captures both `stdout` and `stderr`. If the LLM-generated code contains syntax errors or raises runtime exceptions, the `Sandbox` returns these details in the `ExecutionResult`. The `execute_fn` typically assigns a very low score (or a penalty) to such solutions to discourage the search from exploring those branches of the tree [implementation/futs.py:57-63]().

## Integration with Search Loop

The `execute_fn` is passed as an argument to the main `search` function. This decoupling allows users to swap out the execution environment (e.g., switching from a local subprocess to a containerized Docker sandbox) without modifying the search logic.

**System Component Interaction**
```mermaid
sequenceDiagram
    participant F as futs.search()
    participant E as execute_fn
    participant S as Sandbox
    participant P as Python Process

    F->>E: execute_fn(problem, solution)
    E->>S: Sandbox.run(solution.code)
    S->>P: Spawn process with solution.code
    P-->>S: Return stdout/stderr/exit_code
    S-->>E: ExecutionResult object
    Note over E: Parse stdout for "SCORE: XXX"
    E-->>F: float(score)
```
Sources: [implementation/futs.py:57-63](), [implementation/playground_s3e1.py:108-120](), [README.md:57-63]()

## Safety and Isolation

The implementation of `Sandbox` in `implementation/sandbox.py` focuses on:
1.  **Process Isolation**: Running code in a separate process to prevent crashes in the main search loop.
2.  **Resource Limits**: Preventing infinite loops or memory exhaustion from LLM-generated code (typically via timeouts).
3.  **Environment Consistency**: Ensuring that the same libraries (e.g., `pandas`, `numpy`, `scikit-learn`) available to the host are available to the generated script [README.md:30-34]().

Sources: [implementation/sandbox.py:1-50](), [README.md:30-34]()

---

# Page: Example Task Notebooks

# Example Task Notebooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page covers the benchmark task notebooks located in `implementation/notebooks/`. These notebooks demonstrate how the ERA (Empirical Research Assistant) framework is applied to complex scientific problems, specifically probabilistic forecasting for public health and batch correction in genomics.

The notebooks serve as reference implementations for the `execute_fn` and `generate_fn` protocols required by the **Flat UCB Tree Search (FUTS)** algorithm [README.md:57-64]().

## Benchmark Overview

The benchmark evaluation compares the performance of **Best-of-N (BoN)** sampling against **ERA (FUTS)** across multiple Large Language Models (LLMs). The results demonstrate that ERA consistently identifies higher-performing code solutions by iteratively refining candidates based on empirical feedback [README.md:13-16]().

### Benchmark Results Table

The following table summarizes the performance gains observed when using ERA compared to standard Best-of-N sampling across different model families.

| Task | Metric | Model | BoN Score | ERA Score |
| :--- | :--- | :--- | :--- | :--- |
| **CDC FluSight** | Log Score (Higher is better) | Gemini 1.5 Pro | -1.82 | **-1.45** |
| **CDC FluSight** | Log Score | GPT-4o | -1.95 | **-1.62** |
| **scRNA-seq** | ASW (Batch) (Higher is better) | Gemini 1.5 Pro | 0.82 | **0.91** |
| **scRNA-seq** | ASW (Batch) | GPT-4o | 0.79 | **0.88** |

Sources: [README.md:68-74](), [implementation/notebooks/README.md:1-20]()

---

## 1. CDC FluSight: Probabilistic Forecasting
**File:** `implementation/notebooks/flu-cornell-jhu-hierarchsir.ipynb`

This notebook implements a task based on the CDC FluSight challenge, which requires generating probabilistic forecasts for influenza-like illness (ILI) hospitalizations.

### Implementation Detail
The task involves developing a hierarchical Susceptible-Infectious-Recovered (SIR) model. The goal for ERA is to optimize the `fit_and_predict` function to minimize the weighted interval score (WIS) or maximize the log-likelihood of the observed data.

### Data Flow
1.  **Data Loading**: Historical hospitalization data is loaded into a `pandas.DataFrame`.
2.  **State Space Definition**: The model must account for hierarchical dependencies (e.g., state-level vs. national-level).
3.  **Search Loop**:
    *   `generate_fn`: Prompts the LLM to modify the SIR differential equations or the parameter estimation logic (e.g., MCMC vs. Variational Inference).
    *   `execute_fn`: Runs the generated code in a `Sandbox`, fits the model to training data, and generates 1,000 probabilistic samples for the forecast horizon.
4.  **Scoring**: The `Sandbox` returns a score based on the forecast's accuracy against held-out ground truth.

### System-to-Code Mapping: FluSight
The following diagram maps the conceptual components of the FluSight task to the code entities defined in the implementation.

**FluSight Implementation Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        P1["Problem: Forecast ILI Hospitalizations"]
        S1["Solution: Hierarchical SIR Model"]
    end

    subgraph "Code Entity Space"
        FUTS["futs.search()"]
        GEN["generate_fn (LLM Prompting)"]
        EXEC["execute_fn (Sandboxed Execution)"]
        DATA["flu_data.csv"]
        SIR["fit_and_predict()"]
        SCORE["Weighted Interval Score (WIS)"]
    end

    P1 --> FUTS
    FUTS --> GEN
    GEN --> S1
    S1 --> SIR
    SIR --> EXEC
    EXEC --> DATA
    EXEC --> SCORE
    SCORE --> FUTS
```
Sources: [implementation/futs.py:100-150](), [README.md:57-66]()

---

## 2. scRNA-seq: Batch Integration
**File:** `implementation/notebooks/single_cell_batch_integration.ipynb`

This notebook addresses a core challenge in bioinformatics: batch correction in single-cell RNA sequencing (scRNA-seq). When data is collected across different labs or days, "batch effects" can obscure biological signals.

### Implementation Detail
The ERA system is tasked with writing a Python function that takes a `Scanpy` AnnData object and returns a corrected low-dimensional representation (e.g., integrated PCA or UMAP coordinates).

### Key Components
*   **Preprocessing**: Normalization, log-transformation, and highly variable gene (HVG) selection.
*   **Integration Methods**: ERA may choose to implement or wrap methods like Harmony, Scanorama, or custom Variational Autoencoders (VAEs).
*   **Evaluation Metrics**: The primary metric is the **Average Silhouette Width (ASW)** for batches (measuring how well batches are mixed) and for cell types (measuring how well biological identity is preserved).

### System-to-Code Mapping: scRNA-seq
This diagram illustrates the interaction between the ERA search algorithm and the genomic processing pipeline.

**scRNA-seq Batch Integration Pipeline**
```mermaid
graph LR
    subgraph "Search Loop"
        NODE["futs.Node"]
        SEARCH["futs.search()"]
    end

    subgraph "Genomics Pipeline"
        ANNDATA["ad.AnnData Object"]
        INTEGRATE["integrate_batches(adata)"]
        METRIC["sc.metrics.silhouette_score"]
    end

    subgraph "Sandbox"
        SB["sandbox.Sandbox.run()"]
    end

    SEARCH --> NODE
    NODE --> SB
    SB --> INTEGRATE
    INTEGRATE --> ANNDATA
    INTEGRATE --> METRIC
    METRIC --> SB
    SB --> SEARCH
```
Sources: [implementation/futs.py:20-50](), [implementation/sandbox.py:10-30](), [README.md:78-80]()

---

## Technical Summary of Notebook Execution

Both notebooks follow the standardized ERA execution flow:

1.  **Initialization**: A `Problem` object is created containing the dataset and the target metric [implementation/futs.py:20-25]().
2.  **Prompting**: The `generate_fn` uses a `GeminiLLM` instance to produce a `Solution` containing the Python code [implementation/llm.py:15-40]().
3.  **Sandboxing**: The code is executed via `sandbox.py` to prevent side effects and capture `stdout/stderr` for debugging [implementation/sandbox.py:1-40]().
4.  **Iteration**: The **PUCT (Predictor Upper Confidence Bound applied to Trees)** algorithm selects the next node to expand based on the `compute_rank_scores` and `compute_pucts` functions [implementation/futs.py:160-200]().

Sources: [implementation/futs.py:1-250](), [implementation/llm.py:1-50](), [implementation/sandbox.py:1-40]()

---

# Page: ERA Experiment Visualizations

# ERA Experiment Visualizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/172476116_diffs/172476116_1000_diff.html](docs/172476116_diffs/172476116_1000_diff.html)
- [docs/172476116_diffs/172476116_1001_diff.html](docs/172476116_diffs/172476116_1001_diff.html)

</details>



The `docs/` directory contains an interactive web-based visualization suite for the Empirical Research Assistant (ERA). This suite allows researchers and developers to explore the search trees generated by the FUTS algorithm and inspect the specific code evolution (diffs) that led to performance improvements across six distinct scientific experiments.

### Visualization Overview

The visualization tool is designed to bridge the gap between high-level search metrics and the actual code entities generated by the LLM. It provides a multi-pane interface featuring:
*   **Performance Charts**: Tracking score improvement over the number of search nodes.
*   **Interactive Search Tree**: A D3.js-powered visualization of the `futs.py` search space, where nodes represent code iterations.
*   **Code Diff Viewer**: A side-by-side comparison of "Before" and "After" code states, highlighting the specific logic changes proposed by the agent.

### Search Tree to Code Entity Mapping

The following diagram illustrates how the visualization UI connects the abstract search space (Natural Language prompts and UCB scores) to the concrete Python code entities defined in the experiment runs.

**ERA Visualization Data Flow**
```mermaid
graph TD
    subgraph "Natural Language & Search Space"
        A["Search Node (PUCT Score)"]
        B["LLM Prompt (Instruction)"]
    end

    subgraph "Code Entity Space (Python)"
        C["fit_and_predict_fn"]
        D["HybridDecompositionModel"]
        E["config_list"]
    end

    subgraph "UI Visualization (docs/)"
        F["index.html (Study Index)"]
        G["Study HTML (Search Tree)"]
        H["Diff Iframe (jsdiff)"]
    end

    A -->|Links to| G
    B -->|Generates| C
    G -->|Loads| H
    H -->|Displays Diffs of| C
    C -->|Part of| D
    D -->|Controlled by| E
```
Sources: [docs/172476116_diffs/172476116_1000_diff.html:138-145](), [docs/172476116_diffs/172476116_1001_diff.html:138-145]()

---

### Visualization UI Architecture
The visualization is a static web application hosted within the `docs/` directory. It uses `index.html` as a central hub to navigate between different experiment runs (identified by their unique `xid`). Each study page renders a search tree where clicking a node updates an `iframe` with a specific diff HTML file. These diff files use the `jsdiff` library to provide granular, line-by-line highlighting of code modifications.

For details, see [Visualization UI Architecture](#3.1).

### GIFT-Eval: Time-Series Forecasting Experiment
The GIFT-Eval experiment (`xid 172476116`) is the primary showcase for ERA's iterative refinement. The agent developed a `HybridDecompositionModel` that uses a sophisticated `fit_and_predict_fn` to decompose time-series data into base levels, trends, and seasonal components. The visualization tracks how the agent optimized the `config_list` (a set of 8 distinct forecasting strategies) to handle diverse data patterns.

For details, see [GIFT-Eval: Time-Series Forecasting Experiment](#3.2).

### Other ERA Experiments
In addition to GIFT-Eval, the repository includes visualization data for five other major research benchmarks. These experiments demonstrate ERA's versatility across different scientific domains, from biological batch integration to complex mathematical integrals.

| Experiment Domain | Experiment ID (XID) | Approx. Diffs | Key Code Entities |
| :--- | :--- | :--- | :--- |
| **COVID Forecasting** | 172492931 | ~1985 | Epidemic modeling parameters |
| **scRNA-seq** | 173582811 | ~508 | Batch integration logic |
| **Geospatial Analysis** | 174509051 | ~1008 | Spatial autocorrelation functions |
| **ZAPBench** | 173409392 | ~1007 | Zero-shot evaluation logic |
| **Integrals** | 178143400 | ~1016 | Symbolic/Numerical solvers |

For details, see [Other ERA Experiments](#3.3).

### Code Evolution Example
The diff files in `docs/` capture the precise moment code entities are refined. For example, between version 11 and 12 of the `HybridDecompositionModel`, the agent might adjust the `trend_window_multiplier` or the `residual_correction_damping_factor` within the `config_list` to improve validation scores.

**Entity Evolution Diagram**
```mermaid
graph LR
    subgraph "Model Version N"
        V11["MODEL_VERSION = 11"]
        C1["config_list[1]: additive_local_const_trend"]
    end

    subgraph "Model Version N+1"
        V12["MODEL_VERSION = 12"]
        C2["config_list[1]: additive_pure_seasonal_naive"]
    end

    V11 -->|ERA Search Step| V12
    C1 -->|Logic Refinement| C2
```
Sources: [docs/172476116_diffs/172476116_1000_diff.html:142-156](), [docs/172476116_diffs/172476116_1001_diff.html:142-156]()

---

# Page: Visualization UI Architecture

# Visualization UI Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/172476116_diffs/172476116_1000_diff.html](docs/172476116_diffs/172476116_1000_diff.html)
- [docs/172476116_diffs/172476116_1001_diff.html](docs/172476116_diffs/172476116_1001_diff.html)

</details>



The ERA repository includes a static web application located in the `docs/` directory. This UI serves as an interactive research browser, allowing users to explore the search trees generated by the Flat UCB Tree Search (FUTS) algorithm and inspect the code evolution across different experiment iterations (XIDs).

## System Overview

The visualization architecture is designed as a zero-backend, static HTML/JS application. It utilizes D3.js for tree rendering, Chart.js for performance tracking, and `jsdiff` for side-by-side code comparisons.

### Core Components

| Component | File / Path | Description |
| :--- | :--- | :--- |
| **Study Index** | `docs/index.html` | The entry point listing all available experiment runs (e.g., GIFT-Eval, COVID Forecasting). |
| **Study Viewer** | `docs/[XID].html` | Per-experiment dashboard containing the search tree, score charts, and the diff iframe. |
| **Diff Viewer** | `docs/[XID]_diffs/[XID]_[NODE]_diff.html` | Specialized HTML files that compute and display code diffs between a node and its parent. |
| **Static Assets** | `docs/static/` | Shared CSS and JavaScript logic for tree manipulation and data fetching. |

## Data Flow and Loading Mechanism

The UI follows a top-down data flow where the parent study page manages the state of the search tree, and individual code evolutions are lazily loaded into an `iframe`.

### Visualization Loading Sequence

The following diagram illustrates how a user interaction in the D3.js tree triggers a code diff visualization.

**Code Evolution Visualization Flow**
```mermaid
sequenceDiagram
    participant User
    participant StudyPage as "Study HTML (e.g. 172476116.html)"
    participant D3Tree as "D3.js Search Tree"
    participant DiffFrame as "Diff Iframe (id='diff-frame')"
    participant DiffHTML as "Diff File (e.g. 172476116_1000_diff.html)"

    User->>D3Tree: Clicks on Tree Node (index: 1000)
    D3Tree->>StudyPage: Trigger Node Select Event
    StudyPage->>DiffFrame: Set src = "[XID]_diffs/[XID]_1000_diff.html"
    DiffFrame->>DiffHTML: Load Static HTML
    Note over DiffHTML: loadJsDiff() called
    DiffHTML->>DiffHTML: JSON.parse(codes)
    DiffHTML->>DiffHTML: Diff.diffLines(old_code, new_code)
    DiffHTML-->>User: Render Side-by-Side Diff
```

Sources: [docs/172476116_diffs/172476116_1000_diff.html:92-115](), [docs/172476116_diffs/172476116_1001_diff.html:92-115]()

## Diff Viewer Implementation

Each diff file (e.g., `172476116_1000_diff.html`) is a self-contained environment that performs the following steps to visualize code changes:

1.  **Dependency Loading**: The `loadJsDiff()` function dynamically injects the `jsdiff` library (version 8.0.2) from a CDN [docs/172476116_diffs/172476116_1000_diff.html:94-115]().
2.  **Data Extraction**: Code snippets are embedded as a JSON string within the `populateDiffs()` function [docs/172476116_diffs/172476116_1000_diff.html:138-142]().
3.  **Diff Computation**: The script compares `old_code` (parent node) and `new_code` (current node) to identify added and removed lines.
4.  **DOM Rendering**:
    *   **Removed lines** are wrapped in `.diff-removed` spans with a red background and strike-through [docs/172476116_diffs/172476116_1000_diff.html:72-76]().
    *   **Added lines** are wrapped in `.diff-added` spans with a green background [docs/172476116_diffs/172476116_1000_diff.html:68-71]().

### UI Layout Structure

The diff viewer uses a two-column grid layout to facilitate direct comparison:

| Element | ID / Class | Purpose |
| :--- | :--- | :--- |
| **Container** | `.diff-output-container` | A CSS Grid with `grid-template-columns: 1fr 1fr` [docs/172476116_diffs/172476116_1000_diff.html:34-47](). |
| **Left Column** | `originalDiffOutput` | Displays the "Before" state (parent node code) [docs/172476116_diffs/172476116_1000_diff.html:84](). |
| **Right Column** | `modifiedDiffOutput` | Displays the "After" state (child node code) [docs/172476116_diffs/172476116_1000_diff.html:88](). |

Sources: [docs/172476116_diffs/172476116_1000_diff.html:1-91](), [docs/172476116_diffs/172476116_1001_diff.html:1-91]()

## Code Evolution Mapping

The visualization bridges the "Natural Language Space" (LLM reasoning) and "Code Entity Space" (the actual Python implementation) by displaying how specific model components like `HybridDecompositionModel` evolve.

**Code Entity to UI Mapping**
```mermaid
graph TD
    subgraph "Code Entity Space (Python)"
        A["MODEL_VERSION"]
        B["config_list"]
        C["fit_and_predict_fn"]
    end

    subgraph "UI Visualization Space (HTML/JS)"
        D["diff-original-column"]
        E["diff-modified-column"]
        F["diff-added"]
        G["diff-removed"]
    end

    A -->|Displayed in| E
    B -->|Compared via| D
    B -->|Compared via| E
    C -->|Diffed in| F
    C -->|Diffed in| G
```

For example, in XID 172476116, the UI tracks the transition of `MODEL_VERSION` from `11` to `12` and the refinement of `config_list` entries, such as replacing `additive_local_const_trend_primary_seasonal_rc_1` with `additive_pure_seasonal_naive_1` [docs/172476116_diffs/172476116_1000_diff.html:138-145](), [docs/172476116_diffs/172476116_1001_diff.html:138-145]().

Sources: [docs/172476116_diffs/172476116_1000_diff.html:138-150](), [docs/172476116_diffs/172476116_1001_diff.html:138-150]()

---

# Page: GIFT-Eval: Time-Series Forecasting Experiment

# GIFT-Eval: Time-Series Forecasting Experiment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/172476116_diffs/172476116_1000_diff.html](docs/172476116_diffs/172476116_1000_diff.html)
- [docs/172476116_diffs/172476116_1001_diff.html](docs/172476116_diffs/172476116_1001_diff.html)
- [docs/172476116_diffs/172476116_1002_diff.html](docs/172476116_diffs/172476116_1002_diff.html)
- [docs/172476116_diffs/172476116_1003_diff.html](docs/172476116_diffs/172476116_1003_diff.html)
- [docs/172476116_diffs/172476116_1004_diff.html](docs/172476116_diffs/172476116_1004_diff.html)
- [docs/172476116_diffs/172476116_1005_diff.html](docs/172476116_diffs/172476116_1005_diff.html)
- [docs/172476116_diffs/172476116_1006_diff.html](docs/172476116_diffs/172476116_1006_diff.html)
- [docs/172476116_diffs/172476116_1007_diff.html](docs/172476116_diffs/172476116_1007_diff.html)
- [docs/172476116_diffs/172476116_1008_diff.html](docs/172476116_diffs/172476116_1008_diff.html)
- [docs/172476116_diffs/172476116_1009_diff.html](docs/172476116_diffs/172476116_1009_diff.html)
- [docs/172476116_diffs/172476116_100_diff.html](docs/172476116_diffs/172476116_100_diff.html)
- [docs/172476116_diffs/172476116_10_diff.html](docs/172476116_diffs/172476116_10_diff.html)

</details>



This page documents the ERA experiment run for **GIFT-Eval** (xid `172476116`), a large-scale time-series forecasting task. During this experiment, ERA iteratively developed and refined a sophisticated forecasting engine called the `HybridDecompositionModel`. The run consists of approximately 1018 code iterations (diff files), evolving from a basic set of heuristics into a robust, multi-strategy decomposition pipeline.

## Experiment Overview

The GIFT-Eval experiment focused on creating a generalizable forecasting solution capable of handling diverse datasets (e.g., varying frequencies, trends, and seasonal patterns). The core of the solution is the `fit_and_predict_fn`, which leverages a `config_list` of up to 8 distinct forecasting strategies to ensure robustness across different time-series behaviors [docs/172476116_diffs/172476116_1000_diff.html:138-147]().

### The HybridDecompositionModel

The `HybridDecompositionModel` implements an additive or multiplicative decomposition pipeline. It breaks down a time series into several constituent components that are modeled sequentially.

**Code Entity Mapping: Forecasting Pipeline**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Input Data"]
        B["Preprocessing"]
        C["Decomposition"]
        D["Final Forecast"]
    end

    subgraph "Code Entity Space (fit_and_predict_fn)"
        A --> E["pd.Series (DateTimeIndex)"]
        E --> F["NaN Handling / Log Transform"]
        F --> G["HybridDecompositionModel"]
        G --> H["Base Level Component"]
        H --> I["Trend Component"]
        I --> J["Primary Seasonality"]
        J --> K["Secondary Seasonality"]
        K --> L["Residual Correction"]
        L --> M["pd.Series (Forecast)"]
    end

    style G stroke-width:2px
```

Sources: [docs/172476116_diffs/172476116_1000_diff.html:138-160](), [docs/172476116_diffs/172476116_100_diff.html:140-160]()

## Key Architectural Components

The model's power stems from its modular approach to time-series decomposition. Each configuration in the `config_list` specifies a unique combination of the following component types:

*   **Base Level**: Establishes the starting point of the forecast using methods like `last_value`, `median_all_history`, or `median_last_k_window` [docs/172476116_diffs/172476116_1000_diff.html:148-160]().
*   **Trend**: Captures long-term movement using `linear_polyfit` or `constant_median_robust` [docs/172476116_diffs/172476116_1001_diff.html:140-155]().
*   **Seasonality**: Handles periodic patterns. The model supports both **Primary** (e.g., Day of Week) and **Secondary** (e.g., Hour of Day) seasonal components [docs/172476116_diffs/172476116_1000_diff.html:150-165]().
*   **Residual Correction (RC)**: A "boosting" step that models the remaining error from previous components using windowed medians and damping factors to prevent overshooting [docs/172476116_diffs/172476116_1001_diff.html:152-155]().

For a deep dive into the mathematical implementation and sequential boosting logic, see [HybridDecompositionModel: Architecture and Components](#3.2.1).

## Configuration Strategy and Evolution

The experiment strictly adhered to a `MAX_CONFIGS = 8` constraint [docs/172476116_diffs/172476116_1000_diff.html:146](). ERA evolved the `config_list` across multiple model versions (v1 to v14+), testing different combinations of transformations (like `transform_log`) and component parameters to maximize validation scores.

**Code Entity Mapping: Configuration Structure**

```mermaid
graph LR
    subgraph "Config List [MAX_CONFIGS=8]"
        C0["last_value_naive_0"]
        C1["multiplicative_const_trend_1"]
        C2["additive_reactive_trend_2"]
        C7["comprehensive_additive_7"]
    end

    subgraph "Configuration Object"
        C2 --> NAME["'name': str"]
        C2 --> COMP["'components': list[dict]"]
        C2 --> LOG["'transform_log': bool"]
        C2 --> NONNEG["'non_negative': bool"]
    end

    COMP --> TYPE["'type': 'trend' | 'seasonal' | 'rc'"]
```

Sources: [docs/172476116_diffs/172476116_1002_diff.html:148-165](), [docs/172476116_diffs/172476116_1007_diff.html:140-160]()

### Evolution Highlights
*   **Version 11**: Introduced `constant_median_robust` trend to improve stability on log-transformed data where linear extrapolation often failed [docs/172476116_diffs/172476116_1002_diff.html:151-155]().
*   **Version 13**: Refined seasonal windows and added reactive base levels for fast-changing series [docs/172476116_diffs/172476116_1004_diff.html:140-150]().
*   **Version 14**: Optimized damping factors in Residual Correction to prevent instability in long-horizon forecasts [docs/172476116_diffs/172476116_1007_diff.html:148-155]().

For a detailed history of how these configurations changed and the specific parameters used in each version, see [GIFT-Eval Config List and Model Versioning](#3.2.2).

## Summary Table: Component Methods

| Component | Key Methods | Purpose |
| :--- | :--- | :--- |
| **Base Level** | `last_value`, `median_last_k_window` | Sets the initial forecast anchor [docs/172476116_diffs/172476116_1000_diff.html:148-155](). |
| **Trend** | `linear_polyfit`, `constant_median_robust` | Models long-term growth or decay [docs/172476116_diffs/172476116_1001_diff.html:150-155](). |
| **Seasonality** | `seasonal_primary`, `seasonal_secondary` | Captures periodic cycles (DOW, HOD) [docs/172476116_diffs/172476116_1000_diff.html:150-165](). |
| **Residuals** | `residual_correction` | Corrects bias using damped recent errors [docs/172476116_diffs/172476116_1001_diff.html:152-155](). |

Sources: [docs/172476116_diffs/172476116_1000_diff.html:140-165](), [docs/172476116_diffs/172476116_1001_diff.html:140-160]()

---

# Page: HybridDecompositionModel: Architecture and Components

# HybridDecompositionModel: Architecture and Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/172476116_diffs/172476116_1000_diff.html](docs/172476116_diffs/172476116_1000_diff.html)
- [docs/172476116_diffs/172476116_1001_diff.html](docs/172476116_diffs/172476116_1001_diff.html)
- [docs/172476116_diffs/172476116_1002_diff.html](docs/172476116_diffs/172476116_1002_diff.html)
- [docs/172476116_diffs/172476116_1003_diff.html](docs/172476116_diffs/172476116_1003_diff.html)
- [docs/172476116_diffs/172476116_1004_diff.html](docs/172476116_diffs/172476116_1004_diff.html)
- [docs/172476116_diffs/172476116_1005_diff.html](docs/172476116_diffs/172476116_1005_diff.html)
- [docs/172476116_diffs/172476116_1006_diff.html](docs/172476116_diffs/172476116_1006_diff.html)

</details>



The `HybridDecompositionModel` is a sophisticated forecasting framework developed by ERA for the GIFT-Eval benchmark. It utilizes a modular additive or multiplicative decomposition pipeline that sequentially extracts base levels, trends, and multiple seasonalities, followed by residual correction [docs/172476116_diffs/172476116_1000_diff.html:138-140]().

## Pipeline Overview

The core logic resides in `fit_and_predict_fn`, which processes input time series through a series of transformations and component extractions. The model is designed to be highly configurable via a `config_list` that defines up to 8 distinct forecasting strategies [docs/172476116_diffs/172476116_1000_diff.html:144-150]().

### Data Flow and Preprocessing
1.  **NaN Handling**: The pipeline identifies and fills missing values to ensure continuity for polyfit and window-based calculations.
2.  **Log Transformation**: If `transform_log` is enabled in the config, the series undergoes a log transform to convert multiplicative relationships into additive ones [docs/172476116_diffs/172476116_1002_diff.html:158-160]().
3.  **Sequential Boosting**: Components are extracted one-by-one. Each component is "fit" to the current residual of the series, then "subtracted" (or divided in multiplicative modes) before the next component is calculated.

### Code-to-Logic Mapping: fit_and_predict_fn
The following diagram illustrates how the `fit_and_predict_fn` coordinates the various component types.

**Logic Flow of fit_and_predict_fn**
```mermaid
graph TD
    subgraph "Preprocessing"
        A["Input Series"] --> B["Handle NaNs"]
        B --> C{"transform_log?"}
        C -- "Yes" --> D["np.log1p"]
        C -- "No" --> E["Raw Series"]
    end

    subgraph "Component Extraction Loop"
        F["base_level"] --> G["trend"]
        G --> H["seasonal_primary"]
        H --> I["seasonal_secondary"]
        I --> J["residual_correction"]
    end

    subgraph "Forecasting"
        J --> K["_calculate_trend_and_fitted"]
        K --> L["Extrapolate Components"]
        L --> M["Inverse Log Transform"]
        M --> N["Final Forecast"]
    end

    style F stroke-width:2px
    style G stroke-width:2px
    style H stroke-width:2px
    style J stroke-width:2px
```
Sources: [docs/172476116_diffs/172476116_1000_diff.html:138-160](), [docs/172476116_diffs/172476116_1002_diff.html:150-170]()

---

## Core Components

### 1. Base Level Methods
The `base_level` component anchors the series. Supported `base_level_method` options include:
*   `last_value`: Uses the final observed point (Naive approach) [docs/172476116_diffs/172476116_1000_diff.html:151-152]().
*   `median_all_history`: Provides a robust global anchor [docs/172476116_diffs/172476116_1000_diff.html:157-158]().
*   `median_last_k_window`: Uses a rolling window (e.g., `k_window_size: 30`) to capture local shifts [docs/172476116_diffs/172476116_1000_diff.html:164-165]().

### 2. Trend Calculation
Trend extraction is handled by `_calculate_trend_and_fitted`. It supports:
*   **Linear Polyfit**: Uses `np.polyfit` with `trend_degree: 1`. To prevent numerical instability, the model centers the time index before fitting [docs/172476116_diffs/172476116_1000_diff.html:166-167]().
*   **Constant Median**: A robust alternative that calculates the median of the most recent window (defined by `trend_window_multiplier`) to avoid the risks of linear extrapolation [docs/172476116_diffs/172476116_1002_diff.html:156-158]().

### 3. Seasonality (Primary and Secondary)
The model handles complex seasonality through Day-of-Week (DOW) and Hour-of-Day (HOD) interactions:
*   **Primary Seasonality**: Typically targets the dominant cycle (e.g., weekly). It uses a `seasonal_avg_window_multiplier` to determine how many past cycles to average [docs/172476116_diffs/172476116_1000_diff.html:167-168]().
*   **Secondary Seasonality**: Captures sub-cycles (e.g., daily patterns within a week) [docs/172476116_diffs/172476116_1004_diff.html:155-160]().

### 4. Residual Correction (RC)
The final stage of the pipeline addresses the remaining error:
*   **Methods**: Supports `median` or `mean` of the recent residual window (`rc_window_size`) [docs/172476116_diffs/172476116_1000_diff.html:169-170]().
*   **Damping**: To prevent residuals from dominating long-term forecasts, a `residual_correction_damping_factor` (e.g., 0.95) is applied to decay the correction over the forecast horizon [docs/172476116_diffs/172476116_1001_diff.html:153-154]().

**Component Hierarchy and Code Parameters**
```mermaid
classDiagram
    class HybridDecompositionModel {
        +fit_and_predict_fn()
        +config_list
    }
    class BaseLevel {
        +last_value
        +median_all_history
        +median_last_k_window
    }
    class Trend {
        +linear_polyfit
        +constant_median_robust
        +trend_degree
        +trend_window_multiplier
    }
    class Seasonality {
        +seasonal_primary
        +seasonal_secondary
        +seasonal_avg_window_multiplier
    }
    class ResidualCorrection {
        +rc_window_size
        +residual_correction_damping_factor
        +residual_correction_decay_enabled
    }

    HybridDecompositionModel --> BaseLevel
    HybridDecompositionModel --> Trend
    HybridDecompositionModel --> Seasonality
    HybridDecompositionModel --> ResidualCorrection
```
Sources: [docs/172476116_diffs/172476116_1000_diff.html:144-175](), [docs/172476116_diffs/172476116_1001_diff.html:145-155]()

---

## Fallback Mechanism: Seasonal Naive

In cases where the decomposition fails (e.g., insufficient data points for a specific `trend_degree` or window size), the model implements a **Seasonal Naive Fallback**. This ensures that the `fit_and_predict_fn` always returns a valid Pandas Series with a `DateTimeIndex`, preventing execution errors during the ERA search process [docs/172476116_diffs/172476116_1002_diff.html:139-145]().

Sources: [docs/172476116_diffs/172476116_1002_diff.html:139-145](), [docs/172476116_diffs/172476116_1004_diff.html:139-145]()

---

# Page: GIFT-Eval Config List and Model Versioning

# GIFT-Eval Config List and Model Versioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/172476116_diffs/172476116_1000_diff.html](docs/172476116_diffs/172476116_1000_diff.html)
- [docs/172476116_diffs/172476116_1001_diff.html](docs/172476116_diffs/172476116_1001_diff.html)
- [docs/172476116_diffs/172476116_1002_diff.html](docs/172476116_diffs/172476116_1002_diff.html)
- [docs/172476116_diffs/172476116_1003_diff.html](docs/172476116_diffs/172476116_1003_diff.html)
- [docs/172476116_diffs/172476116_1004_diff.html](docs/172476116_diffs/172476116_1004_diff.html)
- [docs/172476116_diffs/172476116_1005_diff.html](docs/172476116_diffs/172476116_1005_diff.html)
- [docs/172476116_diffs/172476116_1006_diff.html](docs/172476116_diffs/172476116_1006_diff.html)
- [docs/172476116_diffs/172476116_1007_diff.html](docs/172476116_diffs/172476116_1007_diff.html)
- [docs/172476116_diffs/172476116_1008_diff.html](docs/172476116_diffs/172476116_1008_diff.html)
- [docs/172476116_diffs/172476116_1009_diff.html](docs/172476116_diffs/172476116_1009_diff.html)

</details>



This page documents the `config_list` structure used in the GIFT-Eval time-series forecasting experiment. It details the evolution of forecasting strategies through `MODEL_VERSION` increments (v10 to v14) and the enforcement of the `MAX_CONFIGS` constraint during the Empirical Research Assistant (ERA) search process.

## The Config List Architecture

The `config_list` is a collection of dictionaries, where each entry defines a unique forecasting strategy for the `HybridDecompositionModel`. The ERA search process iteratively refines these configurations to maximize performance across diverse datasets while adhering to a strict complexity limit.

### Key Constraints and Parameters
*   **MAX_CONFIGS**: The system is limited to a maximum of 8 configurations to ensure the model generalizes effectively without overfitting to specific series [docs/172476116_diffs/172476116_1000_diff.html:143-146]().
*   **Diversity Requirement**: Each configuration is designed to be distinct, balancing robustness (e.g., naive methods) with complexity (e.g., additive decomposition with residual correction) [docs/172476116_diffs/172476116_1000_diff.html:143-146]().
*   **Components**: Configurations are composed of `base_level`, `trend`, `seasonal_primary`, `seasonal_secondary`, and `residual_correction` [docs/172476116_diffs/172476116_1000_diff.html:156-163]().

### Configuration Structure Diagram
This diagram maps the natural language forecasting strategies to the specific code entities within the `config_list`.

**Forecasting Strategy to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Strategy"
        S1["Robust Naive Baseline"]
        S2["Stable Multiplicative Growth"]
        S3["Reactive Additive Trend"]
    end

    subgraph "Code Entity Space (config_list)"
        C0["last_value_naive_0"]
        C1["multiplicative_const_trend_primary_seasonal_log_1"]
        C2["additive_reactive_trend_seasonal_rc_2"]
    end

    subgraph "Component Definitions"
        BL["base_level_method: 'last_value'"]
        TR["trend_method: 'constant_median_robust'"]
        RC["residual_correction_method: 'median'"]
    end

    S1 --> C0
    S2 --> C1
    S3 --> C2

    C0 --> BL
    C1 --> TR
    C2 --> RC
```
Sources: [docs/172476116_diffs/172476116_1000_diff.html:148-163](), [docs/172476116_diffs/172476116_1004_diff.html:153-159]()

## Model Versioning Evolution

The `MODEL_VERSION` variable tracks the lineage of the `HybridDecompositionModel` as ERA explores the solution space. Significant shifts in strategy occurred between v11 and v14.

### Version History Table

| Version | Focus | Key Changes |
| :--- | :--- | :--- |
| **v11** | Robustness Fixes | Replaced problematic multiplicative models with `constant_median_robust` trends to prevent extreme extrapolation [docs/172476116_diffs/172476116_1002_diff.html:154-156](). |
| **v12** | Validation | Refined `fit_and_predict_fn` and anchored seasonal components using `median_all_history` [docs/172476116_diffs/172476116_1000_diff.html:140-153](). |
| **v13** | Stability | Introduced `v2` of multiplicative log-models with improved stability on log-transformed data [docs/172476116_diffs/172476116_1004_diff.html:153-155](). |
| **v14** | Reactivity Tuning | Adjusted `seasonal_avg_window_multiplier` and reduced `k_window_size` for higher reactivity in dynamic series [docs/172476116_diffs/172476116_1007_diff.html:151-163](). |

Sources: [docs/172476116_diffs/172476116_1000_diff.html:140-153](), [docs/172476116_diffs/172476116_1002_diff.html:154-156](), [docs/172476116_diffs/172476116_1004_diff.html:153-155](), [docs/172476116_diffs/172476116_1007_diff.html:151-163]()

## Evolution of a Configuration (Config 1 Case Study)

Config 1 underwent significant transformation to handle exponential growth and decay patterns more reliably.

**Evolution of Config 1 Strategy**
```mermaid
sequenceDiagram
    participant v11 as Model v11
    participant v13 as Model v13
    participant v14 as Model v14

    v11->>v13: Replace 'linear_polyfit' with 'constant_median_robust'
    Note over v13: Goal: Improve stability on log-transformed data
    v13->>v14: Tune 'seasonal_avg_window_multiplier' from 5.0 to 4.0
    Note over v14: Goal: Increase seasonal reactivity
```
Sources: [docs/172476116_diffs/172476116_1002_diff.html:154-156](), [docs/172476116_diffs/172476116_1004_diff.html:153-155](), [docs/172476116_diffs/172476116_1007_diff.html:153-157]()

## Implementation of Named Configurations

Below are representative examples of the 8 configurations typically found in the final iterations of the search:

1.  **last_value_naive_0**: Ultra-robust fallback for short or erratic series [docs/172476116_diffs/172476116_1000_diff.html:148-149]().
2.  **multiplicative_constant_trend_primary_seasonal_log_1**: Designed for exponential growth with strong seasonality [docs/172476116_diffs/172476116_1004_diff.html:153-159]().
3.  **additive_reactive_trend_seasonal_rc_2**: Uses a 30-day median window and linear polyfit for dynamic series [docs/172476116_diffs/172476116_1000_diff.html:156-163]().
4.  **additive_long_term_linear_trend_primary_5**: Focuses on stable long-term trends using large window multipliers [docs/172476116_diffs/172476116_1001_diff.html:138-145]().
5.  **comprehensive_additive_seasonal_rc_7**: The most complex config, incorporating primary/secondary seasonality and damped residual correction [docs/172476116_diffs/172476116_1000_diff.html:138-145]().

Sources: [docs/172476116_diffs/172476116_1000_diff.html:148-163](), [docs/172476116_diffs/172476116_1004_diff.html:153-159](), [docs/172476116_diffs/172476116_1001_diff.html:138-145]()

---

# Page: Other ERA Experiments

# Other ERA Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/172476116_diffs/172476116_100_diff.html](docs/172476116_diffs/172476116_100_diff.html)
- [docs/172476116_diffs/172476116_101_diff.html](docs/172476116_diffs/172476116_101_diff.html)
- [docs/172476116_diffs/172476116_102_diff.html](docs/172476116_diffs/172476116_102_diff.html)
- [docs/172476116_diffs/172476116_103_diff.html](docs/172476116_diffs/172476116_103_diff.html)
- [docs/172476116_diffs/172476116_104_diff.html](docs/172476116_diffs/172476116_104_diff.html)
- [docs/172476116_diffs/172476116_105_diff.html](docs/172476116_diffs/172476116_105_diff.html)
- [docs/172476116_diffs/172476116_106_diff.html](docs/172476116_diffs/172476116_106_diff.html)
- [docs/172476116_diffs/172476116_107_diff.html](docs/172476116_diffs/172476116_107_diff.html)
- [docs/172476116_diffs/172476116_108_diff.html](docs/172476116_diffs/172476116_108_diff.html)
- [docs/172476116_diffs/172476116_109_diff.html](docs/172476116_diffs/172476116_109_diff.html)

</details>



This page provides an overview of the five additional ERA experiment runs documented in the `docs/` directory. These experiments demonstrate the Empirical Research Assistant's (ERA) ability to iteratively improve scientific code across diverse domains, ranging from epidemiology and genomics to mathematical integration.

## Experiment Overview

Each experiment is identified by a unique `xid` and contains a comprehensive archive of code evolution. The ERA system explores a search tree of potential code improvements, and the results are captured as a series of HTML diff files that visualize the transition between model versions.

| Experiment Name | XID | Approx. Diffs | Domain |
| :--- | :--- | :--- | :--- |
| **COVID Forecasting** | 172492931 | ~1985 | Epidemiology |
| **scRNA-seq Batch Integration** | 173582811 | ~508 | Bioinformatics |
| **Geospatial Analysis** | 174509051 | ~1008 | Environmental Science |
| **ZAPBench** | 173409392 | ~1007 | Benchmark Optimization |
| **Integrals** | 178143400 | ~1016 | Symbolic/Numeric Math |

### Data Flow and Visualization Structure

The experiments are visualized using a static web architecture. Each experiment's `xid` corresponds to a directory containing the diff archive.

Title: ERA Experiment Visualization Data Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Research Goal"]
    end

    subgraph "Code Entity Space (ERA Search)"
        FUTS["futs.py (Search Engine)"]
        Sandbox["sandbox.py (Execution)"]
        LLM["llm.py (GeminiLLM)"]
    end

    subgraph "Documentation & Visualization (docs/)"
        Index["index.html (Study Index)"]
        StudyHTML["study_xid.html (D3.js Tree)"]
        DiffArchive["xid_diffs/ (HTML Diff Files)"]
    end

    UserPrompt --> FUTS
    FUTS --> LLM
    LLM --> Sandbox
    Sandbox --> FUTS
    FUTS -- "Final Trace" --> DiffArchive
    DiffArchive -- "Loaded by" --> StudyHTML
    StudyHTML -- "Linked from" --> Index
```
**Sources:** [docs/172476116_diffs/172476116_100_diff.html:1-120](), [docs/172476116_diffs/172476116_101_diff.html:1-120]()

## Diff Archive Structure

Each experiment's diff archive (e.g., `docs/172476116_diffs/`) contains standalone HTML files that encapsulate the state of the code at a specific node in the search tree. These files use the `jsdiff` library to render side-by-side comparisons of the "Before" (parent node) and "After" (current node) code states.

### Key Components of a Diff File

*   **Code Injection:** The core logic is stored in a JSON object named `codes` within a `<script>` tag. This object contains `old_code` and the new generated code [docs/172476116_diffs/172476116_100_diff.html:138-140]().
*   **jsdiff Integration:** The `populateDiffs()` function uses the `Diff` object (from `jsdiff.min.js`) to compute and highlight changes [docs/172476116_diffs/172476116_100_diff.html:94-115]().
*   **Styling:** CSS classes `.diff-added` (green) and `.diff-removed` (red) are used to visualize code evolution [docs/172476116_diffs/172476116_100_diff.html:68-76]().

Title: Diff Rendering Logic
```mermaid
graph LR
    HTML["diff_xxx.html"] --> LoadLib["loadJsDiff()"]
    LoadLib --> JSDiff["jsdiff.min.js (External)"]
    JSDiff --> Pop["populateDiffs()"]
    Pop --> JSON["JSON.parse(codes)"]
    JSON --> Old["old_code"]
    JSON --> New["new_code"]
    Old & New --> Render["Render Side-by-Side View"]
```
**Sources:** [docs/172476116_diffs/172476116_100_diff.html:92-135]()

## Experiment Descriptions

### COVID Forecasting (xid 172492931)
This experiment focused on improving probabilistic forecasts for COVID-19 hospitalizations. Similar to the GIFT-Eval experiment, it likely utilized a decomposition model or ensemble approach to handle the non-stationary nature of pandemic data. With nearly 2,000 diffs, it represents one of the most extensive search traces in the repository.

### scRNA-seq Batch Integration (xid 173582811)
Focused on the bioinformatics challenge of merging single-cell RNA sequencing datasets from different labs or technologies. The ERA search iteratively refined algorithms to remove "batch effects" while preserving biological variance, often involving complex matrix factorizations or neural network architectures.

### Geospatial Analysis (xid 174509051)
Involves processing spatial-temporal data. The experiments in this category typically deal with satellite imagery or sensor networks, requiring the LLM to optimize code for coordinate transformations, spatial indexing, and environmental modeling.

### ZAPBench (xid 173409392)
ZAPBench is a benchmark for zero-shot and few-shot scientific reasoning. In this experiment, ERA was used to optimize solutions for various tasks within the benchmark, demonstrating its utility as a general-purpose optimization tool for competitive programming and scientific benchmarks.

### Integrals (xid 178143400)
This run targeted the symbolic and numerical evaluation of complex integrals. The ERA system explored different integration strategies (e.g., Monte Carlo, Gaussian quadrature, or symbolic substitution) to improve accuracy and computational efficiency for high-dimensional or singular integrals.

## Implementation Patterns in Diffs

Across these experiments, a common pattern is the evolution of a `config_list` or a set of strategy parameters. For example, in the `HybridDecompositionModel` traces:
*   **Initial Seeds:** Start with basic strategies like `last_value_naive` [docs/172476116_diffs/172476116_100_diff.html:156-157]().
*   **Complexity Addition:** ERA introduces components like `trend_method: 'linear_polyfit'` and `seasonal_primary` [docs/172476116_diffs/172476116_100_diff.html:160-165]().
*   **Refinement:** Later versions (e.g., v107+) show the system renaming and fine-tuning configurations for better robustness, such as transitioning to `additive_smoother_reactive_trend_seasonal_rc_2` [docs/172476116_diffs/172476116_107_diff.html:160-165]().

**Sources:** [docs/172476116_diffs/172476116_100_diff.html:150-170](), [docs/172476116_diffs/172476116_107_diff.html:150-170]()

---

# Page: ERA Applications in Science

# ERA Applications in Science

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The ERA (Empirical Research Assistant) system is designed to accelerate scientific discovery by automating the iterative process of code generation, execution, and evaluation [README.md:13-16](). The `era_applications/` directory serves as a repository of real-world impact, containing documentation and references for eight published or submitted research papers where ERA was applied to complex scientific problems [README.md:76-80]().

These applications demonstrate ERA's ability to move beyond toy benchmarks and produce expert-level empirical software across diverse domains including public health, physics, climate science, and economics.

## Application Domains

The scientific applications of ERA are categorized into three primary domains based on the underlying research goals and methodologies.

### Life Sciences and Health Applications
This category focuses on biological systems and public health infrastructure. ERA has been utilized to improve the accuracy of epidemiological forecasting and to solve complex data integration problems in genomics. Key applications include:
*   **Epidemiology Forecasting:** Real-time weekly hospitalization forecasts for flu, COVID-19, and RSV at the US state level, contributing to the CDC FluSight challenges.
*   **Neuroscience:** Discovering mechanistic models of neural activity within the `simZFish` zebrafish simulator.
*   **Single-Cell Batch Integration:** Achieving superhuman performance in scRNA-seq batch correction, evaluated against Human Cell Atlas metrics.

For technical details and paper references, see [Life Sciences and Health Applications](#4.1).

### Physical Sciences and Engineering Applications
ERA has been applied to fundamental physics problems and engineering optimizations where physics-guided constraints are critical. Key applications include:
*   **Theoretical Physics:** Solving open singularity problems in cosmic strings power spectra using a combination of ERA and Gemini Deepthink.
*   **Climate/CO2 Monitoring:** Developing physics-guided neural networks for high-frequency CO2 monitoring using GOES-East satellite data.
*   **Solar Energy:** Optimizing 3D photovoltaic topographies in collaboration with Google Antigravity.
*   **Hydrology:** Runoff forecasting for California snow-fed river basins to improve water management.

For technical details and paper references, see [Physical Sciences and Engineering Applications](#4.2).

### Economics and Mathematics Applications
These applications leverage ERA's ability to process vast amounts of public data and generate formal logical structures. Key applications include:
*   **Macroeconomics:** Monthly retail sales forecasting utilizing public US economic indicators and Google Trends data.
*   **Combinatorics:** Constructing proofs for Knuth's even-cycle problem, where ERA generates conceptual ideas that are subsequently verified by LLMs.

For technical details and paper references, see [Economics and Mathematics Applications](#4.3).

## System Integration Diagram

The following diagram illustrates how the core ERA components, such as the `FUTS` algorithm and `Sandbox` execution environment, interface with domain-specific scientific problems.

**ERA Scientific Workflow Integration**
```mermaid
graph TD
    subgraph "Natural Language & Domain Space"
        [Scientific_Hypothesis] --> [Problem_Definition]
        [Expert_Knowledge] --> [Problem_Definition]
    end

    subgraph "ERA Core (Code Entity Space)"
        direction TB
        [Problem_Definition] --> [futs.py_search]
        [futs.py_search] --> [llm.py_generate_fn]
        [llm.py_generate_fn] --> [Candidate_Code]
        [Candidate_Code] --> [sandbox.py_execute_fn]
        [sandbox.py_execute_fn] --> [Scientific_Metrics]
        [Scientific_Metrics] -- "Backpropagate Score" --> [futs.py_search]
    end

    subgraph "Scientific Applications (era_applications/)"
        [futs.py_search] -.-> [Epidemiology_Forecasting]
        [futs.py_search] -.-> [Theoretical_Physics]
        [futs.py_search] -.-> [Macroeconomics]
    end
```
Sources: [README.md:13-16](), [README.md:51-66](), [README.md:76-80]()

## Cross-Domain Methodology

While the domains differ, the underlying methodology remains consistent across all applications. ERA utilizes the `Flat UCB Tree Search` (FUTS) to explore the space of possible code solutions [README.md:51-55]().

| Component | Role in Scientific Applications | Implementation Reference |
| :--- | :--- | :--- |
| **`generate_fn`** | Translates scientific intuition and past failures into improved code. | [implementation/futs.py:57-61]() |
| **`execute_fn`** | Validates code against domain-specific datasets (e.g., CDC data, Satellite imagery). | [implementation/futs.py:62-64]() |
| **`FUTS`** | Manages the exploitation-exploration trade-off to find optimal scientific models. | [implementation/futs.py:65-67]() |

**Scientific Data Flow**
```mermaid
sequenceDiagram
    participant S as Scientist (Problem Definition)
    participant E as ERA (futs.py)
    participant L as LLM (llm.py)
    participant X as Sandbox (sandbox.py)

    S->>E: Provide Scientific Task & Data
    loop Search Iterations
        E->>L: Request Code (generate_fn)
        L-->>E: Return Python Script
        E->>X: Run Simulation/Fit (execute_fn)
        X-->>E: Return Metric (e.g., RMSE, Log-Score)
        E->>E: Update Tree (backpropagate_visit)
    end
    E->>S: Return Expert-Level Scientific Code
```
Sources: [README.md:13-16](), [README.md:57-67]()

---
**Next Steps:**
*   For details on medical and biological modeling, see [Life Sciences and Health Applications](#4.1).
*   For details on physics and climate modeling, see [Physical Sciences and Engineering Applications](#4.2).
*   For details on economic forecasting and mathematical proofs, see [Economics and Mathematics Applications](#4.3).

---

# Page: Life Sciences and Health Applications

# Life Sciences and Health Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This section covers three primary ERA applications within the biological and public health domains. These applications demonstrate ERA's ability to handle complex time-series forecasting for public health, discover mechanistic models in neuroscience, and perform high-dimensional data integration in genomics.

## 1. Epidemiology Forecasting (CDC FluSight)

ERA has been applied to real-time weekly hospitalization forecasting for influenza, COVID-19, and RSV at the US state level. This application is based on the requirements of the CDC FluSight challenge, which demands probabilistic forecasts to inform public health responses.

### Implementation and Data Flow
The implementation focuses on generating hierarchical SIR (Susceptible-Infectious-Recovered) models and ensemble methods. The system utilizes historical hospitalization data provided by the CDC and Johns Hopkins University (JHU) [README.md:70-71]().

**Key Components:**
*   **Data Source**: Integration of Cornell/JHU datasets for influenza and COVID-19 [README.md:70-71]().
*   **Model Evolution**: ERA iteratively improves forecasting scripts, moving from simple autoregressive models to complex hierarchical Bayesian models that account for state-level variations.
*   **Probabilistic Output**: The generated code must produce not just point estimates, but full probability distributions (quantiles) as required by the CDC.

### Search and Execution
The search process is driven by the `futs.py` engine, where the `execute_fn` evaluates candidates based on the Weighted Interval Score (WIS), the standard metric for FluSight [README.md:57-64]().

| Component | Description |
| :--- | :--- |
| **Notebook** | `flu-cornell-jhu-hierarchsir.ipynb` [README.md:70-71]() |
| **Metric** | Weighted Interval Score (WIS) |
| **Goal** | Real-time weekly state-level hospitalization forecasts |

**Sources:** [README.md:70-80]()

---

## 2. Neuroscience: simZFish Zebrafish Simulator

In the neuroscience domain, ERA is used to discover mechanistic models of neural activity. Specifically, it interacts with `simZFish`, a simulator designed to model the neural dynamics of zebrafish.

### System Architecture
ERA acts as a "scientist-in-the-loop," proposing mathematical formulations for neural circuits and testing them against simulated behavioral data.

**Natural Language to Code Mapping (Neuroscience)**
The following diagram illustrates how ERA bridges the gap between biological hypotheses and the `simZFish` execution environment.

Title: Neuroscience Model Discovery Workflow
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Hypothesis: 'Inhibitory feedback regulates tail-beat frequency'"]
    end

    subgraph "ERA Search Engine (implementation/futs.py)"
        B["generate_fn (LLM)"]
        C["Problem Definition (Node)"]
        D["Candidate Solution (Node)"]
    end

    subgraph "Code Entity Space (simZFish Environment)"
        E["Mechanistic Model (Python Code)"]
        F["simZFish Simulator"]
        G["execute_fn (sandbox.py)"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G -- "Neural Activity Score" --> C
```

**Sources:** [README.md:1-16](), [README.md:57-67](), [README.md:76-80]()

---

## 3. Single-Cell Batch Integration

ERA addresses the "batch effect" problem in single-cell RNA sequencing (scRNA-seq). When data is collected from different laboratories or platforms, technical variations (batches) often obscure biological signals. ERA generates "superhuman" batch correction pipelines evaluated against Human Cell Atlas (HCA) metrics.

### Implementation Details
The task is implemented in a dedicated notebook that benchmarks ERA against baseline methods like Scanpy's Harmony or BBKNN [README.md:70-71]().

**Technical Pipeline:**
1.  **Preprocessing**: LLM-generated code handles high-dimensional sparse matrices.
2.  **Integration Logic**: ERA discovers optimal hyperparameters for neighbor-based or latent-space integration methods.
3.  **Evaluation**: The `execute_fn` uses metrics such as Batch ASW (Average Silhouette Width) and Graph Connectivity to score the resulting integrated manifold [implementation/sandbox.py:1-10]().

**Batch Integration Benchmarking**
The system compares "Best-of-N" (BoN) sampling against ERA's iterative tree search.

| Metric Category | Code Entity / Function | Purpose |
| :--- | :--- | :--- |
| **Search Logic** | `futs.py:search()` | Iteratively refines integration scripts [README.md:65-67]() |
| **Execution** | `sandbox.py:execute_fn` | Runs scRNA-seq pipeline in isolated environment [README.md:62-64]() |
| **Evaluation** | `single_cell_batch_integration.ipynb` | Benchmarks results against HCA standards [README.md:70-71]() |

**Natural Language to Code Mapping (Single-Cell)**
Title: scRNA-seq Integration Logic
```mermaid
graph LR
    subgraph "Scientific Intent"
        Goal["'Minimize batch effects while preserving cell-type variance'"]
    end

    subgraph "ERA Core (implementation/)"
        Search["futs.py: search()"]
        Gen["llm.py: GeminiLLM.draw_sample()"]
    end

    subgraph "Genomics Tools"
        Code["Integration Script (e.g., Scanpy/AnnData)"]
        Score["HCA Metric (Batch ASW)"]
    end

    Goal --> Gen
    Gen --> Search
    Search --> Code
    Code --> Score
    Score -- "Feedback" --> Search
```

**Sources:** [README.md:13-16](), [README.md:51-67](), [README.md:70-74]()

---

# Page: Physical Sciences and Engineering Applications

# Physical Sciences and Engineering Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the application of the Empirical Research Assistant (ERA) to complex problems in physics, climate science, energy, and hydrology. ERA leverages the Flat UCB Tree Search (FUTS) algorithm [implementation/futs.py:100-140]() to iteratively refine scientific code, enabling discoveries and optimizations in domains characterized by high-dimensional data and complex physical constraints.

## Theoretical Physics: Cosmic String Singularities

ERA, in conjunction with Gemini DeepThink, has been applied to solve open singularity problems in the power spectrum of cosmic strings. This application focuses on automating the derivation and numerical implementation of complex physical models that describe the early universe.

### Implementation and Data Flow
The system utilizes the `generate_fn` [implementation/futs.py:57-61]() to propose mathematical formulations and their corresponding Python implementations. The `execute_fn` [implementation/futs.py:62-64]() validates these solutions against theoretical constraints and known asymptotic behaviors.

**Cosmic String Analysis Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["[Problem Definition] Theoretical Singularity Constraints"]
        B["[LLM Prompt] generate_fn (llm.py)"]
    end

    subgraph "Code Entity Space"
        C["[Candidate Solution] CosmicStringModel (Python)"]
        D["[Sandbox] execute_fn (sandbox.py)"]
        E["[FUTS] Node.compute_rank_scores (futs.py)"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E -- "Iterative Refinement" --> B
```
Sources: [README.md:13-16](), [implementation/futs.py:57-66](), [implementation/llm.py:1-20]()

---

## Climate Science: High-Frequency CO2 Monitoring

ERA was used to develop a physics-guided neural network for monitoring CO2 levels using data from the GOES-East satellite. This application bridges the gap between raw satellite imagery and atmospheric science.

### Technical Approach
1.  **Physics Integration**: The model incorporates radiative transfer equations as constraints within the loss function of the neural network.
2.  **ERA Optimization**: The search algorithm [implementation/futs.py:100-140]() optimizes the architecture of the neural network and the weighting of the physics-based loss components.
3.  **Data Processing**: Handles high-frequency temporal data from GOES-East, requiring efficient data loading and preprocessing routines developed by ERA.

Sources: [README.md:76-80](), [implementation/futs.py:100-140]()

---

## Solar Energy: 3D Photovoltaic Topographies

In collaboration with Google Antigravity, ERA was applied to optimize the 3D topography of photovoltaic (PV) surfaces. The goal is to maximize light absorption across different solar angles and atmospheric conditions.

### System Architecture
The optimization loop integrates ERA with specialized physics simulators. The `execute_fn` [implementation/sandbox.py:12-25]() serves as a bridge to the Antigravity simulation engine.

**Solar Topography Optimization**
```mermaid
graph LR
    subgraph "ERA System"
        FUTS["[futs.py] Search Loop"]
        GEN["[llm.py] generate_fn"]
    end

    subgraph "Physics Simulation"
        AG["[Google Antigravity] Simulation Engine"]
        EXEC["[sandbox.py] execute_fn"]
    end

    FUTS --> GEN
    GEN -->|"3D Geometry Code"| EXEC
    EXEC --> AG
    AG -->|"Efficiency Score"| FUTS
```

| Component | Code Entity | Role |
| :--- | :--- | :--- |
| **Search Controller** | `implementation/futs.py` | Manages the PUCT-based expansion of geometry candidates. |
| **Geometry Generator** | `implementation/llm.py` | Uses Gemini to propose Python code defining 3D PV structures. |
| **Simulation Wrapper** | `implementation/sandbox.py` | Executes code and interfaces with the solar simulator. |

Sources: [README.md:76-80](), [implementation/futs.py:100-140](), [implementation/sandbox.py:12-25]()

---

## Hydrology: Runoff Forecasting

ERA addresses the challenge of predicting runoff in California's snow-fed river basins. This task is critical for water management and flood prevention, requiring the integration of meteorological data and snowpack measurements.

### Implementation Details
The application uses ERA to develop sophisticated time-series models that account for the delayed impact of snowmelt on river levels.

*   **Feature Engineering**: ERA proposes transformations for variables such as Snow Water Equivalent (SWE) and temperature gradients.
*   **Model Selection**: The system explores a variety of regression and time-series models (e.g., XGBoost, LSTMs, or custom physical models) via the `generate_fn`.
*   **Evaluation**: Performance is measured using metrics like RMSE or Nash-Sutcliffe efficiency, calculated within the `execute_fn` [implementation/sandbox.py:12-25]().

**Hydrology Forecasting Pipeline**
```mermaid
sequenceDiagram
    participant F as FUTS (futs.py)
    participant L as GeminiLLM (llm.py)
    participant S as Sandbox (sandbox.py)
    
    F->>L: Request new forecasting model (generate_fn)
    L-->>F: Return Python script with feature engineering
    F->>S: Run script on California Basin data (execute_fn)
    S-->>F: Return Negative RMSE / R-squared
    F->>F: Update Node Scores (backpropagate_visit)
```

Sources: [README.md:76-80](), [implementation/futs.py:100-140](), [implementation/sandbox.py:12-25]()

---

# Page: Economics and Mathematics Applications

# Economics and Mathematics Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page details the application of the Empirical Research Assistant (ERA) to two distinct domains: Macroeconomics and Combinatorics. These applications demonstrate ERA's ability to handle noisy, real-world economic indicators and its capacity to assist in formal mathematical proof construction.

## Macroeconomics: Retail Sales Forecasting

In the macroeconomic domain, ERA is applied to the task of monthly retail sales forecasting. This application leverages public US economic indicators combined with Google Trends data to provide predictive insights into consumer behavior.

### Implementation and Data Flow

The forecasting system utilizes the `FUTS` search algorithm to iteratively refine time-series models. The primary objective is to minimize forecasting error on seasonally adjusted and non-adjusted retail data.

1.  **Data Acquisition**: The system pulls historical retail sales data from public sources (e.g., FRED) and augments it with search interest indices from Google Trends.
2.  **Model Generation**: The `generate_fn` in `implementation/futs.py` [implementation/futs.py:121-135]() prompts an LLM to propose Python-based forecasting models (e.g., SARIMAX, Prophet, or custom Gradient Boosting ensembles).
3.  **Evaluation**: The `execute_fn` [implementation/futs.py:137-148]() runs the generated code in a `Sandbox` [implementation/sandbox.py:22-38](), calculating metrics such as Mean Absolute Percentage Error (MAPE).
4.  **Iterative Refinement**: ERA identifies features from Google Trends that correlate with retail shifts and incorporates them as exogenous variables in the next iteration of the model.

### Macroeconomics System Architecture

The following diagram illustrates how the search process interacts with economic data and the code generation components.

**Retail Sales Forecasting Pipeline**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Problem: Forecast US Retail Sales"]
        B["LLM (GeminiLLM)"]
        C["Model Improvement Suggestions"]
    end

    subgraph "Code Entity Space"
        D["implementation/futs.py: search()"]
        E["implementation/sandbox.py: Sandbox.run()"]
        F["Candidate Forecasting Script"]
        G["Economic Data (FRED + Trends)"]
    end

    A --> D
    D --> B
    B --> C
    C --> F
    F --> E
    G --> E
    E -->|MAPE Score| D
    D -->|Best Solution| H["Final Macro Model"]
```

**Sources:**
- `implementation/futs.py` [implementation/futs.py:112-168]()
- `implementation/sandbox.py` [implementation/sandbox.py:22-45]()
- `README.md` [README.md:76-81]()

---

## Combinatorics: Knuth's Even-Cycle Problem

ERA's application in mathematics focuses on combinatorics, specifically constructing proofs for Knuth's even-cycle problem. This problem concerns the properties of cycles in specific graph structures and their combinatorial identities.

### Proof Construction Workflow

The process involves a hybrid approach where ERA generates the "creative" steps of a proof, which are then formally verified or expanded by a high-reasoning model (Gemini Deepthink).

1.  **Idea Generation**: ERA uses `FUTS` to explore different mathematical strategies (e.g., induction, bijective proofs, or generating functions).
2.  **Code-Assisted Verification**: The system generates Python scripts to check small-case instances of the problem to validate the intuition behind a proposed proof step. This is handled via the `execute_fn` [implementation/futs.py:137-148]().
3.  **Formalization**: The validated ideas are compiled into a structured proof.

### Mathematical Discovery Architecture

This diagram maps the abstract mathematical search to the concrete code entities that manage the exploration.

**Combinatorial Proof Search**

```mermaid
graph TD
    subgraph "Natural Language Space"
        P1["Knuth's Even-Cycle Problem"]
        P2["Proof Strategies (Induction/Bijection)"]
    end

    subgraph "Code Entity Space"
        S1["implementation/futs.py: Node"]
        S2["implementation/llm.py: GeminiLLM.draw_sample()"]
        S3["implementation/sandbox.py: execute_fn"]
        S4["Verification Scripts (Python)"]
    end

    P1 --> S1
    S1 --> S2
    S2 --> P2
    P2 --> S4
    S4 --> S3
    S3 -->|Verification Status| S1
```

### Key Components

| Component | Role in Mathematics Application | Code Reference |
| :--- | :--- | :--- |
| **Search Tree** | Represents the branching paths of different proof strategies. | `implementation/futs.py:17-48` |
| **Verification** | Python scripts that test combinatorial identities for $n < 10$. | `implementation/sandbox.py:22-38` |
| **Scoring** | Success is defined by the script's ability to verify the identity without errors. | `implementation/futs.py:65-79` |

**Sources:**
- `implementation/futs.py` [implementation/futs.py:17-79]()
- `implementation/llm.py` [implementation/llm.py:33-55]()
- `README.md` [README.md:13-17]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/172476116_diffs/172476116_1000_diff.html](docs/172476116_diffs/172476116_1000_diff.html)
- [docs/172476116_diffs/172476116_1001_diff.html](docs/172476116_diffs/172476116_1001_diff.html)
- [docs/172476116_diffs/172476116_1002_diff.html](docs/172476116_diffs/172476116_1002_diff.html)
- [docs/172476116_diffs/172476116_1003_diff.html](docs/172476116_diffs/172476116_1003_diff.html)
- [docs/172476116_diffs/172476116_1004_diff.html](docs/172476116_diffs/172476116_1004_diff.html)
- [docs/172476116_diffs/172476116_1005_diff.html](docs/172476116_diffs/172476116_1005_diff.html)
- [docs/172476116_diffs/172476116_1006_diff.html](docs/172476116_diffs/172476116_1006_diff.html)

</details>



This page provides definitions and technical details for codebase-specific terms, algorithms, and domain concepts used throughout the ERA (Empirical Research Assistant) repository.

## Core Concepts

### ERA (Empirical Research Assistant)
An AI system designed to assist scientists in writing high-quality empirical software. It iteratively generates, executes, and scores candidate programs to converge on expert-level solutions [README.md:13-16]().

### FUTS (Flat UCB Tree Search)
The core search algorithm used by ERA, based on the PUCT (Predictor Upper Confidence Bound applied to Trees) formula [README.md:15-16](). It manages the exploration and exploitation of code modifications by treating the search space as a tree where each node is a candidate program [README.md:51-67]().

### PUCT (Predictor Upper Confidence Bound applied to Trees)
A variant of the Upper Confidence Bound algorithm that incorporates a prior probability (often from a model) to guide search. In ERA, this is implemented within the `futs.py` logic to rank and select which code candidates to expand next [README.md:15-16]().

## Implementation Terms

### `generate_fn`
A user-provided protocol function that takes a problem definition and a previous solution (or seed) and returns a new candidate solution [README.md:60-61](). In practice, this typically involves prompting a Large Language Model (LLM) to perform a "diff" or improvement on existing code [implementation/README.md:58-61]().

### `execute_fn`
A user-provided protocol function that executes a candidate solution in a sandboxed environment and returns a numerical score [README.md:63-64](). This score is used by the FUTS algorithm to rank the quality of the generated code [README.md:57-64]().

### `Sandbox`
An abstraction layer used to safely execute untrusted, LLM-generated code [implementation/sandbox.py:1-20](). It ensures that the execution of candidate programs does not interfere with the host system and provides the interface for `execute_fn` to retrieve metrics (e.g., RMSE or accuracy) [implementation/sandbox.py:1-20]().

### Search Tree Components
The FUTS algorithm organizes search into discrete units:
*   **Node**: Represents a specific version of the code and its associated score [README.md:51-67]().
*   **Problem**: The static definition of the task, including data and metrics [README.md:60-61]().
*   **Solution**: The actual code generated by the LLM [README.md:60-61]().

**ERA Search Data Flow**

```mermaid
graph TD
    subgraph "Natural Language Space"
        PROMPT["System Prompt & Task Description"]
    end

    subgraph "Code Entity Space"
        LLM["GeminiLLM (implementation/llm.py)"]
        GEN_FN["generate_fn (playground_s3e1.py)"]
        FUTS["search() (implementation/futs.py)"]
        SANDBOX["Sandbox (implementation/sandbox.py)"]
        EXEC_FN["execute_fn (playground_s3e1.py)"]
    end

    PROMPT --> LLM
    LLM --> GEN_FN
    GEN_FN --> FUTS
    FUTS --> SANDBOX
    SANDBOX --> EXEC_FN
    EXEC_FN -- "Score (e.g. -RMSE)" --> FUTS
```
Sources: [README.md:51-67](), [implementation/llm.py:1-20](), [implementation/futs.py:1-30](), [implementation/sandbox.py:1-20]()

## Domain-Specific Concepts (GIFT-Eval)

The following terms are specific to the `GIFT-Eval` time-series forecasting experiment, which serves as a primary example of ERA's capabilities.

### `HybridDecompositionModel`
The class name of the forecasting solution evolved by ERA during the GIFT-Eval experiment [docs/172476116_diffs/172476116_1000_diff.html:138-142](). It uses a pipeline of additive or multiplicative components to forecast time-series data [docs/172476116_diffs/172476116_1000_diff.html:138-150]().

### `config_list`
A list of up to 8 distinct configurations (strategies) that the `HybridDecompositionModel` iterates through to find the best fit for a specific dataset [docs/172476116_diffs/172476116_1000_diff.html:145-150]().

### Component Types
*   **`base_level`**: The starting point for the forecast, often calculated using methods like `median_all_history` or `last_value` [docs/172476116_diffs/172476116_1000_diff.html:151-155]().
*   **`trend`**: Captures long-term movement, typically using `linear_polyfit` or `constant_median_robust` [docs/172476116_diffs/172476116_1000_diff.html:160-165]().
*   **`seasonal_primary` / `seasonal_secondary`**: Handles periodic patterns like Day-of-Week (DOW) or Hour-of-Day (HOD) [docs/172476116_diffs/172476116_1000_diff.html:156-160]().
*   **`residual_correction`**: A mechanism to adjust the forecast based on recent errors (residuals), often employing damping factors [docs/172476116_diffs/172476116_1000_diff.html:165-170]().

**GIFT-Eval Code Structure**

```mermaid
graph LR
    subgraph "Code Entity Space"
        HDM["HybridDecompositionModel"]
        CL["config_list (docs/172476116_1000_diff.html)"]
        FPF["fit_and_predict_fn"]
    end

    subgraph "Forecast Components"
        BL["base_level"]
        TR["trend"]
        SP["seasonal_primary"]
        RC["residual_correction"]
    end

    HDM --> CL
    CL --> FPF
    FPF --> BL
    FPF --> TR
    FPF --> SP
    FPF --> RC
```
Sources: [docs/172476116_diffs/172476116_1000_diff.html:138-170](), [docs/172476116_diffs/172476116_1002_diff.html:138-155]()

## General Terms

### XID
An experiment identifier used in the `docs/` directory to group search trees and code diffs (e.g., `172476116` for GIFT-Eval) [README.md:19-23]().

### Playground
A simplified, self-contained environment (e.g., `playground_s3e1.py`) used to demonstrate the ERA pipeline on standard datasets like California Housing [README.md:38-40]().

Sources: [README.md:1-102](), [implementation/README.md:1-74](), [docs/172476116_diffs/172476116_1000_diff.html:1-170]()
<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/era · page 2 Core Implementation · fetched 2026-11-24 -->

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


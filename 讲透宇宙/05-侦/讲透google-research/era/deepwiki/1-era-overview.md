<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/era · page 1 ERA Overview · fetched 2026-11-24 -->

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


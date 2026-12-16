<!-- source: DeepWiki mcp.deepwiki.com · repo stanford-iris-lab/meta-harness · page 1 Meta-Harness Overview · fetched 2026-11-13 -->

# Meta-Harness Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [README.md](README.md)
- [assets/repo.png](assets/repo.png)

</details>



Meta-Harness is a framework designed for the automated search and optimization of task-specific **model harnesses**. A harness is defined as the code surrounding a fixed base model that manages state, retrieval, and data presentation while the model performs a task [README.md:1-6]().

The framework automates the discovery of optimal harness configurations—such as memory systems or agent scaffolds—by treating the harness itself as an optimizable entity within an evolution loop.

### Core Optimization Loop

The central concept of Meta-Harness is an iterative evolution cycle. In this loop, a **Proposer Agent** (typically Claude Code) suggests modifications to the harness code, which are then validated and benchmarked to guide subsequent improvements.

#### High-Level Optimization Flow
The diagram below illustrates how the natural language goals of a developer are translated into executable code entities through the Meta-Harness loop.

**Evolution Loop: Concept to Code**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Goal (domain_spec.md)"]
        B["Proposer Feedback (evolution_summary.jsonl)"]
    end

    subgraph "Code Entity Space"
        C["Proposer Agent (claude_wrapper.py)"]
        D["Candidate Harness (e.g., MemorySystem)"]
        E["Evaluation Engine (inner_loop.py / harbor)"]
        F["Frontier Manager (meta_harness.py)"]
    end

    A --> C
    C -- "Proposes" --> D
    D -- "Executed by" --> E
    E -- "Metrics" --> F
    F -- "Update Frontier" --> B
    B -- "Context for next Iteration" --> C
```
Sources: [README.md:36-41](), [reference_examples/text_classification/meta_harness.py:1-50](), [reference_examples/terminal_bench_2/meta_harness.py:1-50]()

### Repository Organization

The repository is structured into a core onboarding flow and two distinct reference experiments that demonstrate the framework's versatility across different domains.

| Directory | Purpose |
| :--- | :--- |
| `reference_examples/text_classification/` | Optimization of **Memory Systems** for sequential text classification tasks [README.md:12](). |
| `reference_examples/terminal_bench_2/` | Evolution of **Agent Scaffolds** for complex terminal-based tasks [README.md:13](). |
| `assets/` | Documentation assets and diagrams [README.md:3](). |
| `ONBOARDING.md` | The entry point for applying the framework to a new domain [README.md:38](). |

#### Domain-Specific Implementations
Each experiment bridges the abstract Meta-Harness concept to specific code implementations.

**Experiment Entity Mapping**
```mermaid
graph LR
    subgraph "Text Classification Domain"
        TC_M["meta_harness.py"] --- TC_C["MemorySystem (ABC)"]
        TC_C --- TC_I["inner_loop.py"]
    end

    subgraph "Terminal-Bench 2 Domain"
        TB_M["meta_harness.py"] --- TB_A["AgentHarness"]
        TB_A --- TB_H["Harbor Execution"]
    end

    subgraph "Shared Infrastructure"
        W["claude_wrapper.py"]
    end

    TC_M -.-> W
    TB_M -.-> W
```
Sources: [README.md:11-14](), [reference_examples/text_classification/README.md:1-20](), [reference_examples/terminal_bench_2/README.md:1-20]()

### Getting Started

To begin using Meta-Harness, you must configure your environment and API keys. The framework uses `uv` for dependency management.

*   **Quick Start**: You can run a single iteration of the text classification experiment using `uv run python meta_harness.py --iterations 1` [README.md:20-24]().
*   **Onboarding**: For new domains, the `ONBOARDING.md` file provides a protocol to generate a `domain_spec.md`, which defines the constraints and goals for the Proposer Agent [README.md:38-39]().

For detailed setup instructions, see **[Getting Started & Configuration](#1.1)**.

### Applying to New Domains

Meta-Harness is designed to be extensible. By providing a `domain_spec.md` and a wrapper for a proposer agent (like `claude_wrapper.py`), users can apply the evolution loop to any task where a "harness" can be programmatically defined and evaluated [README.md:36-42]().

For a guide on implementing a new domain, see **[Applying Meta-Harness to a New Domain](#1.2)**.

### Reference
If you use this framework in your research, please cite the following paper:
> Lee, Y., et al. (2026). Meta-Harness: End-to-End Optimization of Model Harnesses. [CITATION.cff:1-39]()

---


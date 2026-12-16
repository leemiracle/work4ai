<!-- source: DeepWiki mcp.deepwiki.com · repo deusyu/harness-engineering · page 5 Practice: The Ralph Demo · fetched 2026-11-13 -->

# Practice: The Ralph Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [practice/01-ralph-demo/README.md](practice/01-ralph-demo/README.md)
- [practice/AGENTS.md](practice/AGENTS.md)

</details>



This section covers the practical application of Harness Engineering principles through hands-on experiments. It focuses on validating theoretical concepts—such as the **Feedback Flywheel**, **Mechanical Enforcement**, and **Agent Readability**—within real-world development workflows.

The primary case study features the **Ralph Orchestrator**, an open-source implementation of the Harness Engineering methodology, used to automate the end-to-end lifecycle of a software task.

## The practice/ Directory Structure

The `practice/` directory serves as a laboratory for testing agent-centric development patterns. Each experiment is designed to minimize human intervention, shifting the human role from "pilot" (writing code) to "harness designer" (writing constraints and prompts).

| File/Directory | Purpose |
|:---|:---|
| `practice/AGENTS.md` | Navigation map and guidance for agents operating within the practice directory. [practice/AGENTS.md:1-22]() |
| `practice/01-ralph-demo/` | Contains the Ralph Orchestrator experiment, including configuration and generated outputs. [practice/01-ralph-demo/README.md:1-184]() |

Sources: [practice/AGENTS.md:1-22](), [practice/01-ralph-demo/README.md:1-184]()

## Ralph Orchestrator Experiment

The Ralph experiment demonstrates a complete orchestration loop where a human provides only a high-level task description in `PROMPT.md`, and the agent system executes the plan through a multi-stage "Hat" system.

### The "Hat" System Logic
The experiment utilizes four distinct agent roles (Hats) to ensure separation of concerns and mechanical validation:

1.  **Planner**: Decomposes `PROMPT.md` into actionable tasks and writes them to a `scratchpad.md`. [practice/01-ralph-demo/README.md:72-72]()
2.  **Builder**: Implements the logic (e.g., `wc.py`) and the corresponding tests (`test_wc.py`) using a TDD approach. [practice/01-ralph-demo/README.md:73-73]()
3.  **Critic**: Independently re-runs tests and performs manual CLI verification to ensure the Builder's output meets the requirements. [practice/01-ralph-demo/README.md:74-74]()
4.  **Finalizer**: Confirms all objectives are met and emits the `LOOP_COMPLETE` signal to terminate the process. [practice/01-ralph-demo/README.md:75-75]()

### Mapping Code Entities to Harness Concepts

The following diagram illustrates how the files and signals in the Ralph demo bridge the gap between human intent and autonomous execution.

**Diagram: Ralph Orchestration Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Human Input)"
        A["PROMPT.md"] -- "Defines Task" --> B["ralph.yml"]
    end

    subgraph "Code Entity Space (The Harness)"
        B -- "Configures Loop" --> C["Ralph CLI"]
        C -- "Iteration 1: Planner" --> D["scratchpad.md"]
        D -- "Iteration 2: Builder" --> E["wc.py"]
        D -- "Iteration 2: Builder" --> F["test_wc.py"]
        F -- "Backpressure (pytest)" --> G["Critic"]
        G -- "Iteration 4: Finalizer" --> H["LOOP_COMPLETE"]
    end

    subgraph "Harness Engineering Concept"
        A -.-> I["Repo as System of Record"]
        F -.-> J["Mechanical Enforcement"]
        D -.-> K["Persistent Memory"]
        H -.-> L["Humans Steer, Agents Execute"]
    end
```
Sources: [practice/01-ralph-demo/README.md:32-58](), [practice/01-ralph-demo/README.md:154-171](), [practice/01-ralph-demo/README.md:175-184]()

For a detailed breakdown of the installation, configuration, and step-by-step iteration logs, see **[Ralph Orchestrator Experiment: End-to-End Walkthrough](#5.1)**.

## Non-Code Practice: Translation as Harness

Harness Engineering principles are not limited to software development. The repository includes a case study on applying these concepts to a complex translation project involving 11 technical articles.

*   **EXTEND.md as AGENTS.md**: Using directory-level instructions to guide translation agents.
*   **Glossary as Linter**: Implementing a terminology check to ensure consistency across articles, acting as a "sensor" for linguistic quality.
*   **Multi-Agent Coordination**: Using a five-stage pipeline (Chunking → Translation → Review → Polish → Assembly) to manage entropy in long-form content.

For details on the lessons learned regarding cross-model critique and format post-processing, see **[Translation as Harness: A Non-Code Practice Case](#5.2)**.

## Summary of Practice Outcomes

The practice sessions validate that a well-designed harness significantly reduces the cognitive load on the human operator while increasing the reliability of agentic output.

| Concept Validated | Code Entity / Mechanism | Result |
|:---|:---|:---|
| **Backpressure Gating** | `pytest` in `test_wc.py` | Builder was forced to fix a character count bug before the Critic would accept the PR. [practice/01-ralph-demo/README.md:158-161]() |
| **Persistent Memory** | `scratchpad.md` | Enabled the Finalizer to verify requirements without re-reading the entire chat history. [practice/01-ralph-demo/README.md:149-151]() |
| **System of Record** | `PROMPT.md` | Eliminated "hallucinated requirements" by anchoring the agent to a versioned file. [practice/01-ralph-demo/README.md:45-58]() |

Sources: [practice/01-ralph-demo/README.md:149-184]()

---


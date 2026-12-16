<!-- source: DeepWiki mcp.deepwiki.com · repo stanford-iris-lab/meta-harness · page 2 Core Framework Architecture · fetched 2026-11-13 -->

# Core Framework Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ONBOARDING.md](ONBOARDING.md)
- [README.md](README.md)

</details>



The Meta-Harness framework is designed to automate the search for task-specific model harnesses—the code surrounding a fixed base model that manages state, retrieval, and context construction. This page provides a high-level overview of the architectural patterns shared across the reference experiments, focusing on the iterative evolution loop and the proposer agent interface.

## System Overview

The framework operates as an outer-loop optimization system. It uses a "Proposer Agent" (typically Claude) to generate candidate harness implementations, which are then executed against a domain-specific benchmark to provide feedback for the next iteration.

### Component Relationship
The diagram below illustrates how the core components interact to form the evolution cycle.

**Evolution Loop Signal Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Proposer Agent (Claude)"]
        B["Proposer Prior / Skills"]
    end

    subgraph "Code Entity Space"
        C["claude_wrapper.py"]
        D["meta_harness.py (Evolution Loop)"]
        E["Candidate Harness (.py)"]
        F["Benchmark Engine"]
    end

    B -->|Injected Prompt| A
    A <-->|Subprocess / JSON| C
    C -->|New Candidate| D
    D -->|Write to Disk| E
    E -->|Imported by| F
    F -->|Metrics / Logs| D
    D -->|Feedback Loop| C
```
Sources: [reference_examples/text_classification/claude_wrapper.py:1-10](), [reference_examples/terminal_bench_2/meta_harness.py:1-20]()

---

## 2.1 The Evolution Loop
The **Evolution Loop** is the central orchestration logic found in `meta_harness.py` within each experiment directory. It manages the state of the search, including the "Pareto frontier" of the best-performing candidates discovered so far.

The loop follows a strict cycle:
1.  **Propose**: The `claude_wrapper` is invoked to generate a new `MemorySystem` or agent scaffold based on previous results.
2.  **Validate**: The new code is checked for basic syntax and interface compliance.
3.  **Benchmark**: The candidate is run against a validation dataset to produce metrics (e.g., accuracy, context usage).
4.  **Update**: If the candidate improves the frontier, it is saved; its performance and logs are added to the proposer's context for the next iteration.

For details, see [The Evolution Loop](#2.1).

Sources: [reference_examples/text_classification/meta_harness.py:246-320](), [reference_examples/terminal_bench_2/meta_harness.py:317-410]()

---

## 2.2 Claude Wrapper & Proposer Agent Interface
The framework interacts with the proposer agent through `claude_wrapper.py`. This module abstracts the complexities of communicating with the **Claude Code CLI**.

Key responsibilities include:
*   **Subprocess Management**: Invoking the CLI and capturing its JSON-stream output.
*   **Session Tracking**: Using the `SessionResult` and `ToolCall` classes to track token usage and model actions.
*   **Logging**: Saving every interaction to disk to ensure the evolution process can be resumed or audited.

**Proposer Interface Mapping**
```mermaid
graph LR
    subgraph "claude_wrapper.py"
        SR["SessionResult"]
        TC["ToolCall"]
        BC["build_command()"]
        RS["run_session()"]
    end

    subgraph "External Process"
        CLI["Claude Code CLI"]
    end

    BC -->|CLI Flags| CLI
    CLI -->|JSON Stream| RS
    RS --> SR
    SR -->|Contains| TC
```

For details, see [Claude Wrapper & Proposer Agent Interface](#2.2).

Sources: [reference_examples/text_classification/claude_wrapper.py:23-65](), [reference_examples/text_classification/claude_wrapper.py:116-160]()

---

## 2.3 Skills & Proposer Priors
To guide the proposer agent toward effective harness designs, Meta-Harness uses a **Skill/Proposer-Prior** system. This system leverages the Claude Code "skills" convention.

*   **Skills**: Markdown files located in `.claude/skills/` that provide the agent with specific tool-use instructions or domain knowledge.
*   **Proposer Priors**: High-level guidance (often derived from `domain_spec.md`) that informs the agent about the search space, constraints, and successful patterns observed in baseline implementations.

These components ensure that the agent does not start from scratch in every experiment but instead builds upon a foundation of domain-specific expertise.

For details, see [Skills & Proposer Priors](#2.3).

Sources: [ONBOARDING.md:11-15](), [reference_examples/text_classification/claude_wrapper.py:110-115]()

---


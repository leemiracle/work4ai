<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/rrsi · page 3 Domain Adapter Framework · fetched 2026-11-24 -->

# Domain Adapter Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [domains/eng/rrsi.json](domains/eng/rrsi.json)

</details>



The Regularized Recursive Self-Improvement (RRSI) framework is designed to evolve LLM agent harnesses across various domains. This page provides a high-level overview of the `rrsi.domain.Domain` interface, the per-domain `rrsi.json` hyperparameters, and introduces the three concrete domains implemented in the codebase: Coding, Engineering, and Workspace. Each domain is adapted to the RRSI search loop through its specific `Domain` implementation and configuration.

The core idea is to provide a flexible structure that allows the RRSI search algorithm to operate on different types of agent tasks and environments without significant changes to the core search logic. This is achieved through a domain-specific adapter that translates domain-specific operations into a common interface.

## The `rrsi.domain.Domain` Interface

The `rrsi.domain.Domain` interface defines the contract that each specific domain must implement to integrate with the RRSI framework. This interface abstracts away the complexities of domain-specific execution, evaluation, and artifact management, allowing the RRSI search loop to interact with any domain uniformly.

Each domain provides its own `rrsi.json` file, which contains critical hyperparameters and configuration settings specific to that domain. These parameters govern aspects such as the number of evaluation trials (`k`), the noise band for selection (`delta`), and various weights for scoring (`w_s`, `w_c`). They also include domain-specific guards that prevent the selection of candidates that violate certain criteria, such as an unacceptable drop in valid rate or an increase in no-payload submissions [domains/eng/rrsi.json:24-25]().

### Domain-Specific Hyperparameters (`rrsi.json`)

Each domain has a `rrsi.json` file that defines its specific configuration for the RRSI search. These parameters control various aspects of the search, including:

*   **`T`**: Total number of rounds to run.
*   **`k`**: Number of trials per task for evaluation.
*   **`delta`**: The noise-adjusted floor, representing the minimum improvement required for a candidate to be considered better than the incumbent, accounting for evaluation variance. If set to `null`, it can be estimated using `rrsi/calibrate.py` [README.md:53]().
*   **`beta0`, `beta1`**: Parameters for the cost rule, which penalizes candidates that increase inference token usage without sufficient performance gain [README.md:52]().
*   **`w_s`, `w_c`**: Weights for the score and cost components in the combined score calculation.
*   **`max_valid_rate_drop`, `max_no_payload_rise`**: Domain-specific guards that prevent selection if the valid rate drops too much or the no-payload rate rises too much [domains/eng/rrsi.json:24-25]().

These parameters are crucial for tailoring the RRSI search to the unique characteristics and evaluation metrics of each domain.

Sources:
- [README.md:52-54]()
- [domains/eng/rrsi.json:1-28]()

## Concrete Domains

The RRSI framework currently supports three distinct domains, each with its own adapter implementation and specific set of tasks and evaluation protocols. These domains demonstrate the versatility of the `rrsi.domain.Domain` interface.

### Coding Domain (Terminal-Bench 2.1)

The Coding Domain focuses on tasks that involve interacting with a terminal environment, primarily using the Terminal-Bench 2.1 benchmark. This domain leverages `harbor` jobs for execution within Docker containers or `tmux` sessions. The tasks are defined in `data/tb21_tasks.txt`. The domain adapter handles the specifics of setting up the execution environment, running the agent, and collecting results.

For details, see [Coding Domain (Terminal-Bench 2.1)](#3.1).

Sources:
- [README.md:103-106]()

### Engineering Domain (EngDesign)

The Engineering Domain is built around the EngDesign benchmark, which consists of 61 EngDesign-Open tasks. This domain utilizes a specialized `harness_eng` (H_0) and interacts with an MCP gateway for task execution within a `bwrap` jail for security. The `rrsi.json` for this domain includes specific guards related to valid rate and no-submission rate.

For details, see [Engineering Domain (EngDesign)](#3.2).

Sources:
- [README.md:108-109]()
- [domains/eng/rrsi.json:24-25]()

### Workspace Domain

The Workspace Domain is designed for agents that operate in a document-work environment, exemplified by the Harvey LAB benchmark. This domain's adapter, `domains/workspace`, orchestrates the `workspace_driver` and uses an LLM judge for evaluation. It relies on `briefs/PATTERNS/SKILL` documentation and scripts like `render.py` and `produce.sh` for task setup and execution.

For details, see [Workspace Domain](#3.3).

Sources:
- [README.md:108-109]()

## Domain Adapter Framework Overview

The following diagram illustrates the high-level interaction between the RRSI core and the domain adapters.

```mermaid
graph TD
    subgraph "RRSI Core"
        A[rrsi.py CLI] --> B(RRSI Search Loop)
        B --> C(rrsi.domain.Domain Interface)
    end

    subgraph "Domain Adapters"
        C --> D{Coding Domain Adapter}
        C --> E{Engineering Domain Adapter}
        C --> F{Workspace Domain Adapter}
    end

    subgraph "Domain-Specific Resources"
        D --> D1[domains/coding/rrsi.json]
        D --> D2[data/tb21_tasks.txt]
        D --> D3[harbor jobs]
        E --> E1[domains/eng/rrsi.json]
        E --> E2[EngDesign-Open Tasks]
        E --> E3[harness_eng H_0]
        F --> F1[domains/workspace/rrsi.json]
        F --> F2[Harvey LAB]
        F --> F3[LLM Judge]
    end

    D --- D1
    D --- D2
    D --- D3
    E --- E1
    E --- E2
    E --- E3
    F --- F1
    F --- F2
    F --- F3
```
Title: RRSI Domain Adapter Framework
Sources:
- [README.md:34]()
- [domains/eng/rrsi.json:1-28]()

## Bridging Natural Language to Code Entities

The `rrsi.domain.Domain` interface acts as the crucial bridge between the abstract concept of a "domain" and its concrete implementation in code. Each domain adapter translates the generic requirements of the RRSI search loop into specific actions and configurations relevant to its environment.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["'Domain' Concept"]
        NL2["'Coding Tasks'"]
        NL3["'Engineering Tasks'"]
        NL4["'Workspace Tasks'"]
        NL5["'Domain Configuration'"]
    end

    subgraph "Code Entity Space"
        CE1["rrsi.domain.Domain Interface"]
        CE2["domains/coding/DomainAdapter"]
        CE3["domains/eng/DomainAdapter"]
        CE4["domains/workspace/DomainAdapter"]
        CE5["rrsi.json files"]
        CE6["data/tb21_tasks.txt"]
        CE7["EngDesign-Open tasks"]
        CE8["Harvey LAB benchmark"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    NL4 --> CE4
    NL5 --> CE5

    CE2 --> CE6
    CE3 --> CE7
    CE4 --> CE8
```
Title: Natural Language to Code Entity Mapping for Domains
Sources:
- [README.md:34]()
- [domains/eng/rrsi.json:1-28]()

---


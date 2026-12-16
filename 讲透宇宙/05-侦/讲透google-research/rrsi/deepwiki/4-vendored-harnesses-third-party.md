<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/rrsi · page 4 Vendored Harnesses (third_party) · fetched 2026-11-24 -->

# 4. Vendored Harnesses (third_party)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [domains/coding/README.md](domains/coding/README.md)
- [domains/eng/README.md](domains/eng/README.md)

</details>



This page provides an overview of the initial, frozen harnesses, referred to as $H_0$, that are vendored into the `third_party/` directory. These harnesses serve as the starting point for the RRSI search process within each domain. We will explore how different domains load and utilize these $H_0$ implementations.

The `third_party/` directory contains external code that is integrated into the RRSI project. For the purpose of RRSI, these vendored components represent the baseline agent implementations that the system attempts to improve upon. Each domain (e.g., coding, engineering, workspace) is configured to use a specific $H_0$ from this directory.

## 4.1. harbor_terminus2

The `harbor_terminus2` directory [third_party/harbor_terminus2/](.) houses the Terminus-2 agent harness, which serves as the $H_0$ for the coding domain. This harness is responsible for interacting with the Terminal-Bench 2.1 environment.

The `harbor_terminus2` harness includes several key components:
*   `terminus_2.py`: The core agent logic [third_party/harbor_terminus2/terminus_2.py]().
*   `tmux_session.py`: Manages `tmux` sessions for interacting with the terminal environment [third_party/harbor_terminus2/tmux_session.py]().
*   Parsers, mechanisms, and templates: These components facilitate understanding the environment, executing actions, and generating responses.

The coding domain's `rrsi.json` configuration specifies `harbor_terminus2:AgentHarness` as its starting harness [domains/coding/README.md:4](). The `harbor` library is used to pull `terminal-bench/terminal-bench-2-1` for task execution [domains/coding/README.md:11]().

For details on the Terminus-2 agent harness, its internal structure, and how it operates within the coding domain, see [harbor_terminus2](#4.1).

Sources:
- [domains/coding/README.md:4]()
- [domains/coding/README.md:11]()
- [third_party/harbor_terminus2/terminus_2.py]()
- [third_party/harbor_terminus2/tmux_session.py]()

### Diagram: Coding Domain's H_0 Loading

```mermaid
graph TD
    subgraph "RRSI System"
        RRSI_CLI["rrsi.py CLI"] --> DomainAdapter["Coding Domain Adapter (domains/coding)"]
    end

    subgraph "Coding Domain Configuration"
        DomainAdapter --> rrsi_json["rrsi.json (coding)"]
        rrsi_json -- "H_0: harbor_terminus2:AgentHarness" --> H0_Reference["Reference to H_0"]
    end

    subgraph "Vendored Harness (third_party)"
        H0_Reference --> HarborTerminus2Dir["third_party/harbor_terminus2/"]
        HarborTerminus2Dir --> Terminus2Py["terminus_2.py"]
        HarborTerminus2Dir --> TmuxSessionPy["tmux_session.py"]
        HarborTerminus2Dir --> Parsers["Parsers, Mechanisms, Templates"]
    end

    subgraph "Execution Environment"
        Terminus2Py -- "Interacts via" --> TmuxSessionPy
        TmuxSessionPy -- "Controls" --> DockerContainer["Docker Container (Terminal-Bench 2.1)"]
    end

    style RRSI_CLI fill:#ececff,stroke:#9370DB,stroke-width:2px
    style DomainAdapter fill:#f9f,stroke:#333,stroke-width:2px
    style rrsi_json fill:#ccf,stroke:#333,stroke-width:2px
    style H0_Reference fill:#ccf,stroke:#333,stroke-width:2px
    style HarborTerminus2Dir fill:#afa,stroke:#333,stroke-width:2px
    style Terminus2Py fill:#afa,stroke:#333,stroke-width:2px
    style TmuxSessionPy fill:#afa,stroke:#333,stroke-width:2px
    style Parsers fill:#afa,stroke:#333,stroke-width:2px
    style DockerContainer fill:#ffc,stroke:#333,stroke-width:2px
```
Sources:
- [domains/coding/README.md:4]()
- [third_party/harbor_terminus2/terminus_2.py]()
- [third_party/harbor_terminus2/tmux_session.py]()

## 4.2. archipelago runner and harnesses

The `third_party/archipelago/` directory contains the Archipelago runner framework and specific harnesses used as $H_0$ for the engineering and workspace domains. This framework provides a structured way to define agents, models, and utilities for various tasks.

Key components within `third_party/archipelago/` include:
*   `runner/`: Contains the core Archipelago runner logic, including agent orchestration, model interaction, and saving mechanisms [third_party/archipelago/runner/]().
*   `harness_eng/`: This directory holds the $H_0$ for the engineering domain. It implements a `react_toolbelt` agent with a bare system prompt and task wrapper [domains/eng/README.md:4](). The `RRSI_HARNESS_MODULE` environment variable is set to `harness_eng.main` to load this harness [domains/eng/README.md:4]().
*   `harness_workspace/`: This directory contains the $H_0$ for the workspace domain.

For a detailed examination of the Archipelago runner, its agent and model definitions, and the specific implementations of `harness_eng` and `harness_workspace`, see [archipelago runner and harnesses](#4.2).

Sources:
- [domains/eng/README.md:4]()
- [third_party/archipelago/runner/]()
- [third_party/archipelago/harness_eng/]()
- [third_party/archipelago/harness_workspace/]()

### Diagram: Engineering Domain's H_0 Loading

```mermaid
graph TD
    subgraph "RRSI System"
        RRSI_CLI["rrsi.py CLI"] --> DomainAdapter["Engineering Domain Adapter (domains/eng)"]
    end

    subgraph "Engineering Domain Configuration"
        DomainAdapter --> EnvVar["RRSI_HARNESS_MODULE=harness_eng.main"]
        EnvVar --> H0_Reference["Reference to H_0"]
    end

    subgraph "Vendored Harness (third_party)"
        H0_Reference --> ArchipelagoDir["third_party/archipelago/"]
        ArchipelagoDir --> HarnessEngDir["harness_eng/"]
        HarnessEngDir --> MainPy["main.py (react_toolbelt agent)"]
        ArchipelagoDir --> RunnerDir["runner/ (agents, models, save, utils)"]
    end

    subgraph "Execution Environment"
        MainPy -- "Utilizes" --> RunnerDir
        MainPy -- "Interacts with" --> EngDesignBench["EngDesign Benchmark"]
    end

    style RRSI_CLI fill:#ececff,stroke:#9370DB,stroke-width:2px
    style DomainAdapter fill:#f9f,stroke:#333,stroke-width:2px
    style EnvVar fill:#ccf,stroke:#333,stroke-width:2px
    style H0_Reference fill:#ccf,stroke:#333,stroke-width:2px
    style ArchipelagoDir fill:#afa,stroke:#333,stroke-width:2px
    style HarnessEngDir fill:#afa,stroke:#333,stroke-width:2px
    style MainPy fill:#afa,stroke:#333,stroke-width:2px
    style RunnerDir fill:#afa,stroke:#333,stroke-width:2px
    style EngDesignBench fill:#ffc,stroke:#333,stroke-width:2px
```
Sources:
- [domains/eng/README.md:4]()
- [third_party/archipelago/runner/]()
- [third_party/archipelago/harness_eng/]()

---


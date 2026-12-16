<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/envharness · page 1 EnvHarness Overview · fetched 2026-11-24 -->

# EnvHarness Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [envharness/__init__.py](envharness/__init__.py)

</details>



**EnvHarness** is a framework designed to transform static, frozen benchmarks into dynamic learning environments for autonomous LLM agents. Rather than modifying the internal code of a benchmark (e.g., ALFWorld, SWE-bench, or WebArena), EnvHarness wraps the environment in a "harness" layer that intercepts and modifies the interaction between the agent and the world [README.md:16-21]().

The core philosophy is to enable an **LLM Designer Agent** to diagnose an agent's weaknesses from interaction traces and then programmatically mutate the environment to target those specific flaws [README.md:39-44](). This creates a targeted curriculum that co-evolves with the agent's capabilities.

### Key Concepts

EnvHarness operates on the principle that while an environment's internal logic remains "frozen," the layer through which the agent acts can be reshaped. This is achieved through three primary harness components:

| Component | Role | Code Entity |
| :--- | :--- | :--- |
| **Setup** | Reshapes the initial state ($S_0$) by replaying actions within the environment before the agent takes control. | `envharness.harnesses.Setup` [envharness/__init__.py:61]() |
| **Rules** | Reshapes interaction dynamics by filtering **A**ctions, modifying **T**ransitions, or filtering **O**bservations. | `envharness.harnesses.Rules` [envharness/__init__.py:61]() |
| **Link** | Composes tasks from different environments into a single unified session. | `envharness.harnesses.Link` [envharness/__init__.py:61]() |

For a detailed breakdown of the terminology, see [Key Concepts and Terminology](#1.2).

### System Relationship: Natural Language to Code Entities

The following diagram bridges the conceptual "Natural Language Space" of environment mutation to the specific "Code Entity Space" used in the EnvHarness implementation.

**Environment Mutation Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Change how the world works'"]
        B["'Start in a different state'"]
        C["'Combine multiple tasks'"]
    end

    subgraph "Code Entity Space"
        direction LR
        A_Code["Rules subclass"]
        B_Code["Setup(in_env_actions=...)"]
        C_Code["Link(next_env=...)"]
        
        A_Code -.->|implements| RulesHook["Rules.filter_action()"]
        A_Code -.->|implements| RulesHook2["Rules.modify_transition()"]
        A_Code -.->|implements| RulesHook3["Rules.filter_observation()"]
    end

    A --> A_Code
    B --> B_Code
    C --> C_Code
```
**Sources:** [README.md:23-32](), [envharness/__init__.py:51-64](), [envharness/harnesses/__init__.py:1-20]()

### High-Level Architecture

EnvHarness follows a decorator pattern where an `EnvHarness` is itself an `ActionableEnv` that wraps another `ActionableEnv`. This allows for a **Harness Stack** where multiple mutations can be layered on top of a base environment bridge [README.md:61-63]().

**The Harness Stack and Execution Flow**
```mermaid
sequenceDiagram
    participant P as "PolicyAgent"
    participant H as "EnvHarness (Rules/Setup)"
    participant B as "Bridge (e.g., SwebenchEnv)"
    participant E as "External Environment (Docker/Browser)"

    P->>H: step(Action)
    Note over H: Rules.filter_action()
    H->>B: step(Action)
    B->>E: Execute Command
    E-->>B: Raw Result
    B-->>H: EnvResponse
    Note over H: Rules.modify_transition()
    Note over H: Rules.filter_observation()
    H-->>P: EnvResponse (Mutated)
```
**Sources:** [README.md:37-38](), [envharness/__init__.py:33-49]()

### Major Subsystems

1.  **Core Architecture**: Defines the `ActionableEnv` interface and the Pydantic data contracts (e.g., `Action`, `Observation`, `Trace`) that ensure interoperability across different benchmarks.
    *   For details, see [Core Architecture](#2).
2.  **Environment Bridges**: Adapters that map specific benchmarks like **ALFWorld**, **SWE-bench**, and **WebArena** to the standard EnvHarness interface.
    *   For details, see [Environment Bridges](#4).
3.  **Agents & Orchestration**: The `Orchestrator` drives the diagnostic loop where the `HarnessAgent` (Designer) creates `Candidates` (mutations) and the `PolicyAgent` (Executor) attempts to solve them.
    *   For details, see [Agents](#5) and [Orchestration](#6).
4.  **Reasoning Bank**: A system for inducing "skills" or "memory items" from successful trajectories to improve future agent performance.
    *   For details, see [Reasoning Bank and Skill Induction](#8).

### Getting Started
To begin using EnvHarness, you will need to set up the per-benchmark conda environments and configure your LLM provider credentials (OpenAI, Anthropic, or Gemini).
*   For details, see [Getting Started](#1.1).

---
**Sources:**
- [README.md:1-68]()
- [envharness/__init__.py:29-101]()
- [CONTRIBUTING.md:1-29]()

---


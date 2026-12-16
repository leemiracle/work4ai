<!-- source: DeepWiki mcp.deepwiki.com · repo deusyu/harness-engineering · page 6 Prompts Library · fetched 2026-11-13 -->

# Prompts Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompts/AGENTS.md](prompts/AGENTS.md)

</details>



The `prompts/` directory serves as a validated repository of prompt engineering assets within the Harness Engineering ecosystem. Unlike general-purpose prompt collections, this library is a structured accumulation system designed to support the **Agent = Model + Harness** formula by providing the "Guides" (instructions) necessary for agents to operate effectively within specific architectural constraints.

This library treats prompts as first-class engineering artifacts that must be versioned, categorized, and continuously refined based on empirical performance in the development lifecycle.

## Purpose and Scope

The primary purpose of the `prompts/` directory is to move beyond "vibe-based" prompting and toward a predictable, repeatable system of record for agent instructions [prompts/AGENTS.md:1-3](). By maintaining these prompts within the repository, they become part of the **Map Not Manual** philosophy, ensuring that both human engineers and autonomous agents have access to the same validated interaction patterns.

The scope of this library is strictly limited to **personally validated** prompts. To maintain high signal-to-noise ratios, the repository enforces a policy where unverified or theoretical prompts are excluded in favor of those with documented effectiveness [prompts/AGENTS.md:9-9]().

## Validated Prompt Accumulation System

The library functions as a feedback loop for prompt performance. Each entry in the library is expected to follow a standardized structure to ensure maintainability and clarity for the "Harness Designer" (the human role in the loop).

### File and Content Conventions
To ensure the library remains navigable as it grows, the following conventions are applied:
*   **Naming Pattern:** Files are named according to their specific scenario (e.g., `{scenario}.md`) [prompts/AGENTS.md:7-7]().
*   **Metadata Requirements:** Every prompt entry must include its specific purpose, the full prompt body, an effectiveness rating (Good/Fair/Poor), and a log of improvements made over time [prompts/AGENTS.md:8-8]().

### Scenario Categories
The library organizes prompts into five core functional categories that mirror the typical software development lifecycle under a Harness Engineering approach:

| Scenario | Description |
| :--- | :--- |
| **Project Initialization** | Generating repository skeletons, `AGENTS.md` maps, and CI configurations [prompts/AGENTS.md:15-15](). |
| **Code Generation** | Producing business logic while adhering to predefined architectural constraints [prompts/AGENTS.md:16-16](). |
| **Code Review** | Scenarios where one agent critiques the output of another agent to ensure quality [prompts/AGENTS.md:17-17](). |
| **Refactoring/Entropy** | "Garbage collection" tasks and managing technical debt/entropy [prompts/AGENTS.md:18-18](). |
| **Doc Maintenance** | Prompts for "doc-gardening" agents to keep documentation in sync with code [prompts/AGENTS.md:19-19](). |

**Sources:**
* [prompts/AGENTS.md:1-20]()

## From Natural Language to Code Entity Space

The Prompts Library bridges the gap between high-level human intent (Natural Language) and concrete repository structures (Code Entity Space). The following diagrams illustrate how prompts act as the interface between these two domains.

### Prompt-to-Entity Mapping
This diagram shows how specific prompt categories in the `prompts/` directory target specific file types and structural entities within the repository.

```mermaid
graph TD
    subgraph "Natural Language Space (prompts/)"
        P1["project-initialization.md"]
        P2["code-generation.md"]
        P3["refactoring-entropy.md"]
    end

    subgraph "Code Entity Space (Root & Source)"
        E1["AGENTS.md (Navigation Map)"]
        E2["src/ (Business Logic)"]
        E3["tests/ (Mechanical Sensors)"]
        E4[".github/workflows/ (CI/CD)"]
    end

    P1 -->|"Generates"| E1
    P1 -->|"Configures"| E4
    P2 -->|"Implements"| E2
    P3 -->|"Refactors"| E2
    P3 -->|"Validates against"| E3
```

### The Feedback Flywheel for Prompts
This diagram illustrates the "Harness Designer" workflow, where prompt effectiveness is measured by its ability to satisfy mechanical sensors (tests/linters) in the codebase.

```mermaid
graph LR
    subgraph "Harness Design"
        HD["Human Designer"]
        PL["prompts/ Library"]
    end

    subgraph "Execution & Validation"
        M["Model (LLM)"]
        S["Sensors (pytest / ArchUnit)"]
    end

    HD -->|"Refines"| PL
    PL -->|"Guides"| M
    M -->|"Produces Code"| S
    S -->|"Feedback (Effectiveness Rating)"| HD
```

**Sources:**
* [prompts/AGENTS.md:5-9]()
* [prompts/AGENTS.md:13-20]()

## Contribution Guidelines

To maintain the integrity of the `prompts/` directory, contributors must adhere to the validation policy. A prompt is only eligible for inclusion if it has been successfully used to drive a specific outcome in a real-world scenario (such as the **Ralph Demo** or documentation gardening).

For detailed instructions on the required fields and category examples, see **[Prompt Scenarios and Conventions](#6.1)**.

**Sources:**
* [prompts/AGENTS.md:9-9]()

---


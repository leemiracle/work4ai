<!-- source: DeepWiki mcp.deepwiki.com · repo deusyu/harness-engineering · page 1 Overview: Harness Engineering Learning Archive · fetched 2026-11-13 -->

# Overview: Harness Engineering Learning Archive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.en.md](README.en.md)
- [README.md](README.md)

</details>



The **Harness Engineering Learning Archive** is a structured repository documenting the transition from traditional software engineering to an agent-first engineering paradigm. As proposed by OpenAI in 2026, **Harness Engineering** shifts the engineer's primary output from writing manual code to designing "harnesses"—constrained environments where AI agents can reliably execute intent through continuous feedback loops [README.md:13-17]().

This repository serves as both a theoretical knowledge base and a practical laboratory for implementing these concepts. It tracks a five-phase learning journey: conceptual breakdown, independent analysis, hands-on experimentation, feedback iteration, and final publication [README.md:120-127]().

### The Core Philosophy: Humans Steer, Agents Execute
In this paradigm, the relationship between human and machine is redefined:
*   **Traditional Engineering:** Humans write code $\rightarrow$ Machines run code [README.md:26]().
*   **Harness Engineering:** Humans design constraints $\rightarrow$ Agents write code $\rightarrow$ Machines run code [README.md:27-28]().

The engineer becomes a **Harness Designer**, responsible for the `AGENTS.md` entry points, architecture rules, custom linters, and the mechanical enforcement of system invariants [README.md:30]().

### System Architecture: From Concept to Code
The following diagram illustrates how the natural language concepts of Harness Engineering are mapped to specific file entities and directory structures within this repository.

**Harness Engineering Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Concepts"
        C1["Repo as System of Record"]
        C2["Map Not Manual"]
        C3["Mechanical Enforcement"]
        C4["Agent Readability"]
        C5["Throughput Merge"]
        C6["Entropy Management"]
    end

    subgraph "Code Entity Space (Repository Structure)"
        R["Root Directory"]
        A_MD["/AGENTS.md"]
        CON["/concepts/"]
        PRAC["/practice/"]
        THINK["/thinking/"]
        WORKS["/works/"]
        PROM["/prompts/"]
    end

    C1 --> R
    C2 --> A_MD
    C3 --> CON
    C4 --> PRAC
    C5 --> THINK
    C6 --> CON

    A_MD ---| "Defines Navigation" | R
    CON ---| "01-repo-as-source-of-truth.md" | C1
    CON ---| "00-overview.md" | C2
    CON ---| "02-mechanical-enforcement.md" | C3
    PRAC ---| "01-ralph-demo/" | C4
    THINK ---| "evaluation-elephant-in-the-room.md" | C6
```
Sources: [README.md:32-81](), [README.md:94-116](), [AGENTS.md:7-17]()

---

## Repository Structure and Navigation (#1.1)

The repository is organized to reflect the **Progressive Disclosure** principle. Instead of a single, monolithic instruction file, the system uses a hierarchical "Map Not Manual" approach [README.md:42-48]().

*   **Entry Point:** The root `AGENTS.md` serves as the primary navigation map for both humans and agents, defining the repository's purpose and layout [AGENTS.md:1-18]().
*   **Directory-Level Maps:** Each sub-directory (e.g., `concepts/`, `practice/`) contains its own `AGENTS.md` file, which provides localized context and writing conventions for that specific domain [README.md:118-119]().
*   **The Five Phases:** The archive is structured chronologically by learning maturity:
    1.  `concepts/`: Deconstruction of the 6 core OpenAI concepts plus Fowler’s cybernetic extensions [README.md:101-109]().
    2.  `thinking/`: Critical analysis and independent viewpoints on the limitations of current agent architectures [README.md:110]().
    3.  `practice/`: Hands-on validation, including the **Ralph Orchestrator** demo [README.md:111]().
    4.  `feedback/`: Documentation of failures, iterations, and lessons learned during practice [README.md:112]().
    5.  `works/`: High-value outputs, including 11 professional translations of seminal Harness Engineering literature [README.md:113](), [README.md:142-159]().

For details on how to navigate and contribute to this structure, see **[Repository Structure and Navigation](#1.1)**.

Sources: [README.md:94-116](), [README.md:120-127](), [AGENTS.md:19-31]()

---

## Getting Started: Key Concepts at a Glance (#1.2)

Harness Engineering is built upon six foundational pillars that ensure agents can operate with high throughput and reliability. Central to this is the formula: **Agent = Model + Harness** [README.md:108]().

| Concept | Technical Implication |
| :--- | :--- |
| **Repo as System of Record** | If a decision or spec isn't in a versioned file, it is invisible to the agent [README.md:35-39](). |
| **Map Not Manual** | Use small entry files (~100 lines) to guide agents; avoid context-crowding giant prompts [README.md:42-48](). |
| **Mechanical Enforcement** | Use custom linters and structural tests to provide immediate, actionable feedback to agents [README.md:50-56](). |
| **Agent Readability** | Select "boring" technologies with stable APIs and high training data representation [README.md:58-64](). |
| **Entropy Management** | Treat technical debt as a high-interest loan; use "garbage collection" agents to refactor bad patterns [README.md:74-80](). |
| **Humans Steer, Agents Execute** | Shift from manual coding to designing the "Harness" (Guides and Sensors) [README.md:13-17](). |

**The Cybernetic Harness Framework**
```mermaid
graph LR
    subgraph "The Harness (Environment)"
        G["Guides (Intent/Constraints)"]
        S["Sensors (Feedback/Tests)"]
    end

    subgraph "The Agent"
        M["Model (LLM/Reasoning)"]
        EX["Execution (Code Generation)"]
    end

    G --> M
    M --> EX
    EX --> S
    S -->| "Feedback Loop" | M
```
Sources: [README.md:32-81](), [README.md:180-189]()

For a deeper dive into these principles and the supporting data points (e.g., 3.5 PRs per engineer per day), see **[Getting Started: Key Concepts at a Glance](#1.2)**.

Sources: [README.md:23-31](), [README.md:82-92]()

---


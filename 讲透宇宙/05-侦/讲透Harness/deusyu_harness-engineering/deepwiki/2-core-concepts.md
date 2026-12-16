<!-- source: DeepWiki mcp.deepwiki.com · repo deusyu/harness-engineering · page 2 Core Concepts · fetched 2026-11-13 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [concepts/00-overview.md](concepts/00-overview.md)
- [concepts/06-harness-definition.md](concepts/06-harness-definition.md)
- [concepts/AGENTS.md](concepts/AGENTS.md)

</details>



This page provides a high-level overview of the six foundational pillars of Harness Engineering. These concepts shift the role of the engineer from a "writer of code" to a "designer of environments" where AI agents can operate with high autonomy and reliability.

The central thesis of this methodology is defined by the equation:
**Agent = Model + Harness** [concepts/06-harness-definition.md:7-9]().

While the **Model** provides reasoning capabilities, the **Harness** consists of all code, configurations, and execution logic—such as sandboxes, tools, and feedback loops—that constrain and enable the agent [concepts/06-harness-definition.md:9-11]().

## 1. Repo as System of Record
For an agent to act on information, that information must exist within the repository. Knowledge stored in Slack threads, Google Docs, or human memory is invisible to the agent and therefore non-existent for the purpose of automated engineering [concepts/00-overview.md:14-16](). All decisions, specifications, and plans must be versioned artifacts [concepts/00-overview.md:17-17]().

## 2. Map, Not Manual
Agents struggle with "instruction bloat." Instead of giant, monolithic instruction files that consume context and become unmaintainable, Harness Engineering uses a **Progressive Disclosure** pattern [concepts/00-overview.md:20-22]().

The primary entry point is an `AGENTS.md` file (typically limited to ~100 lines), which acts as a directory or "map" pointing to deeper, more specific documentation and sub-agents [concepts/00-overview.md:20-21]().

For details on these first two pillars, see [Repo as System of Record and Map-Not-Manual](#2.1).

## 3. Mechanical Enforcement & Entropy Management
Human-written documentation "rots," but mechanical constraints do not. This concept focuses on using **Custom Linters** and **Structural Tests** as the guardians of system invariants [concepts/00-overview.md:26-27]().

*   **Self-Correction:** Error messages from these linters should include fix instructions, allowing agents to enter a self-correction loop [concepts/00-overview.md:28-28]().
*   **Garbage Collection:** Automated agents are used to scan the codebase for deviations from "Golden Rules," treating technical debt as a high-interest loan that must be continuously repaid [concepts/00-overview.md:38-40]().

For details, see [Mechanical Enforcement and Entropy Management](#2.2).

## 4. Agent Readability & Throughput
The codebase must be optimized for machine consumption. This involves selecting "boring" technologies with stable APIs and high training-set density [concepts/00-overview.md:32-32]().

*   **Isolation:** Applications should support per-git-worktree launches, allowing agents to run isolated instances for validation [concepts/00-overview.md:34-34]().
*   **Throughput:** The goal is a high-volume PR lifecycle where humans focus on steering and intent, while agents handle the execution [concepts/00-overview.md:46-46]().

For details, see [Agent Readability, Throughput, and the Human Role](#2.3).

## 5. The Harness Framework: Guides and Sensors
A robust harness functions as a cybernetic control system, categorized into a 2x2 matrix of **Guides** (feed-forward) and **Sensors** (feedback) [concepts/06-harness-definition.md:60-62]().

### Harness Control Matrix
| | Computational (Deterministic) | Inferential (Probabilistic) |
|---|---|---|
| **Guides (Feed-forward)** | Bootstrap scripts, LSP, OpenRewrite | `AGENTS.md`, `architecture.md` |
| **Sensors (Feedback)** | Linters, Type checks, `ArchUnit` | AI Code Review, LLM-as-judge |

[concepts/06-harness-definition.md:64-67]()

For a detailed breakdown of the components and the three regulation dimensions (Maintainability, Architecture Fitness, and Behavior), see [The Harness Definition: Agent = Model + Harness](#2.4).

## System Mapping: From Concept to Code
The following diagram illustrates how high-level Harness Engineering concepts map to specific file patterns and architectural layers within the repository.

### Conceptual to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space (Concepts)"
        [C1_Repo_Record] --> [C2_Map_Not_Manual]
        [C3_Mechanical_Enforcement]
        [C5_Entropy_Mgmt]
    end

    subgraph "Code Entity Space (Implementation)"
        [C1_Repo_Record] -.-> [VERSIONED_DOCS]
        [C2_Map_Not_Manual] -.-> AGENTS.md["AGENTS.md (Entry Point)"]
        [C2_Map_Not_Manual] -.-> CLAUDE.md["CLAUDE.md (Context)"]
        
        [C3_Mechanical_Enforcement] -.-> LINTERS["Custom Linters / ArchUnit"]
        [C3_Mechanical_Enforcement] -.-> BACKPRESSURE["Back-pressure Hooks"]
        
        [C5_Entropy_Mgmt] -.-> GC_AGENTS["Garbage Collection Agents"]
        [C5_Entropy_Mgmt] -.-> GOLDEN_RULES["Golden Rules Config"]
    end

    AGENTS.md --> |"Links to"| LINTERS
    BACKPRESSURE --> |"Triggers"| GC_AGENTS
```
Sources: [concepts/00-overview.md:12-47](), [concepts/06-harness-definition.md:17-47]()

### The Harness Component Model
This diagram shows the relationship between the Model and the various Harness components as defined in the LangChain and HumanLayer frameworks.

```mermaid
graph LR
    subgraph "Agent_System"
        [Model_Reasoning_Core]
        
        subgraph "Harness_Infrastructure"
            [System_Prompts] --- AGENTS_MD["AGENTS.md"]
            [Tools_MCP] --- SANDBOX["Sandbox / FileSystem"]
            [Hooks_Middleware] --- LINT_CHECK["Lint / Type Check"]
            [Back_Pressure] --- TEST_SUITE["Pytest / Unit Tests"]
        end
    end

    [Model_Reasoning_Core] <--> [Harness_Infrastructure]
    [Harness_Infrastructure] --> |"Self-Correction"| [Model_Reasoning_Core]
```
Sources: [concepts/06-harness-definition.md:7-35]()

---
**Child Pages:**
*   [Repo as System of Record and Map-Not-Manual](#2.1)
*   [Mechanical Enforcement and Entropy Management](#2.2)
*   [Agent Readability, Throughput, and the Human Role](#2.3)
*   [The Harness Definition: Agent = Model + Harness](#2.4)

---


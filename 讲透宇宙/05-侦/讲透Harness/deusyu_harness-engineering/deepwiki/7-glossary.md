<!-- source: DeepWiki mcp.deepwiki.com · repo deusyu/harness-engineering · page 7 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [concepts/06-harness-definition.md](concepts/06-harness-definition.md)
- [practice/01-ralph-demo/README.md](practice/01-ralph-demo/README.md)
- [references/articles.md](references/articles.md)
- [thinking/AGENTS.md](thinking/AGENTS.md)
- [thinking/cross-article-insights.md](thinking/cross-article-insights.md)
- [thinking/harnessability-and-java.md](thinking/harnessability-and-java.md)
- [thinking/meta-harness-tensions.md](thinking/meta-harness-tensions.md)
- [works/AGENTS.md](works/AGENTS.md)
- [works/anthropic-managed-agents-translation.md](works/anthropic-managed-agents-translation.md)
- [works/fowler-harness-engineering-full-translation.md](works/fowler-harness-engineering-full-translation.md)
- [works/harness-engineering-chinese-interpretation.md](works/harness-engineering-chinese-interpretation.md)

</details>



This page provides technical definitions for terms, jargon, and domain-specific concepts used within the Harness Engineering repository. It serves as the authoritative reference for understanding the shift from manual coding to the design of constraint-based environments for AI agents.

## Core Definition

The foundational formula for this repository, as defined by LangChain and synthesized in the theoretical foundations, is:

**Agent = Model + Harness**
[concepts/06-harness-definition.md:7-9]()

*   **Model**: The Large Language Model (LLM) which acts as the "Brain." It provides reasoning, text generation, and pattern recognition but lacks state, tools, or environmental awareness [works/anthropic-managed-agents-translation.md:37-38]().
*   **Harness**: Everything outside the model—code, configuration, and execution logic—that provides the "Hands" and "Sensors" required for the model to function reliably as an agent [concepts/06-harness-definition.md:9-11]().

---

## Technical Terms & Concepts

### A
*   **AGENTS.md**: A repository-level entry point file (usually <100 lines) that serves as a "Map, Not a Manual" for AI agents. It directs agents to deeper documentation rather than overwhelming the context window [README.md:43-48]().
*   **Ambient Affordances**: Structural properties of a codebase (e.g., strong typing, clear boundaries) that make it naturally easier for an agent to read, navigate, and manipulate [works/fowler-harness-engineering-full-translation.md:132-133]().
*   **Ashby’s Law of Requisite Variety**: A cybernetic principle stating that a regulator must have at least as much variety as the system it regulates. In Harness Engineering, reducing the agent's "action space" (variety) through templates makes regulation feasible [concepts/06-harness-definition.md:92-97]().

### B
*   **Backpressure**: A mechanism where the harness rejects low-quality output from an agent through automated gates (linters, tests, type-checks), forcing the agent into a self-correction loop [concepts/02-mechanical-enforcement.md:53-56]().
*   **Behavioral Harness**: The most difficult layer of regulation, focused on verifying if the application actually performs its intended function. Currently considered the "Elephant in the Room" due to the unreliability of AI-generated tests [works/fowler-harness-engineering-full-translation.md:112-122]().

### C
*   **Compaction**: A harness-level process of summarizing or truncating a conversation history to prevent performance degradation as the context window fills up [references/articles.md:107-109]().
*   **Computational Controls**: Deterministic, fast, and cheap checks (CPU-bound) like linters or compilers that should run on every agent iteration [works/fowler-harness-engineering-full-translation.md:42-43]().
*   **Context Anxiety**: A phenomenon where a model prematurely ends a task or provides lower-quality output as it perceives its context window limit approaching [works/anthropic-managed-agents-translation.md:16-17]().

### E
*   **Entropy Management**: The practice of using agents to perform "Garbage Collection" on a codebase—scanning for architectural drift, dead code, or pattern violations and issuing refactoring PRs [README.md:75-80]().

### F
*   **Feedback Flywheel**: A continuous improvement loop for the harness: Observe failure → Diagnose root cause → Fix systemically → Measure improvement [works/harness-engineering-chinese-interpretation.md:104-105]().

### G
*   **Guides (Forward Control)**: Harness components that provide instructions *before* an agent acts to increase the probability of a "correct-by-construction" result (e.g., `AGENTS.md`, boilerplate templates) [works/fowler-harness-engineering-full-translation.md:32-33]().

### H
*   **Harnessability**: A measure of how suitable a codebase or technology stack is for agent-driven development. Java/Spring is cited as having high harnessability due to its strong typing and "Convention over Configuration" [thinking/harnessability-and-java.md:8-17]().
*   **Hat System**: A multi-agent coordination pattern (used in the Ralph Orchestrator) where the agent assumes distinct roles—Planner, Builder, Critic, Finalizer—to maintain focus and prevent self-evaluation bias [practice/01-ralph-demo/README.md:68-76]().

### I
*   **Inferential Controls**: Probabilistic and expensive checks (GPU-bound) like LLM-as-judge or AI code reviews that provide semantic analysis but are non-deterministic [works/fowler-harness-engineering-full-translation.md:44-46]().

### M
*   **Managed Agents**: An architectural shift that decouples the **Session** (event log), **Harness** (logic loop), and **Sandbox** (execution environment) to treat them as replaceable "cattle" rather than "pets" [works/anthropic-managed-agents-translation.md:22-25]().
*   **Mechanical Enforcement**: The use of automated, non-negotiable tools (custom linters, structural tests) to guard system invariants [README.md:51-56]().

### R
*   **Ralph Wiggum Loop**: The core execution pattern of Harness Engineering: an agent works in a loop, self-correcting via backpressure, until a human-defined intent is met [README.md:171-172]().

### S
*   **Sensors (Feedback Control)**: Harness components that observe the agent's output *after* action to provide error signals for correction (e.g., unit tests, linters) [works/fowler-harness-engineering-full-translation.md:34-35]().
*   **System of Record**: The principle that the Git repository must contain all plans, decisions, and constraints. If it isn't in the repo, it doesn't exist to the agent [README.md:35-40]().

---

## Architectural Diagrams

### Mapping Natural Language Intent to Code Entities
The following diagram bridges the gap between high-level Harness Engineering concepts and the specific code entities/files that implement them.

**Title: Conceptual-to-Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Map, Not Manual'"]
        B["'Mechanical Enforcement'"]
        C["'Agent Readability'"]
        D["'Entropy Management'"]
    end

    subgraph "Code Entity Space"
        A1["AGENTS.md (Progressive Disclosure)"]
        B1["custom-linters/ (Invariant Guardians)"]
        B2["pytest / ArchUnit (Backpressure Gates)"]
        C1["'Boring' Tech (Stable API selection)"]
        D1["GC_AGENT.md (Refactoring Instructions)"]
    end

    A -.-> A1
    B -.-> B1
    B -.-> B2
    C -.-> C1
    D -.-> D1
```
**Sources**: [README.md:32-80](), [concepts/00-overview.md:43-48](), [concepts/02-mechanical-enforcement.md:53-56]().

---

### The Ralph Orchestrator Execution Flow
This diagram shows the data flow and role transitions within the `ralph-orchestrator` practice experiment.

**Title: Ralph Orchestrator Hat Cycle**
```mermaid
sequenceDiagram
    participant H as Human (PROMPT.md)
    participant P as "Planner Hat"
    participant B as "Builder Hat"
    participant C as "Critic Hat"
    participant F as "Finalizer Hat"
    participant S as "scratchpad.md (Disk State)"

    H->>P: Provides intent via PROMPT.md
    P->>S: Writes task decomposition
    S->>B: Reads plan
    B->>B: Executes TDD Loop (Write tests -> Write code)
    B-->>B: Self-corrects via Backpressure (pytest)
    B->>S: Logs completion of implementation
    S->>C: Reads implementation
    C->>C: Independent Verification (Fresh-Eyes)
    C->>S: Logs Verdict (PASSED/FAILED)
    S->>F: Final check
    F->>H: Emits LOOP_COMPLETE
```
**Sources**: [practice/01-ralph-demo/README.md:68-76](), [practice/01-ralph-demo/README.md:149-172]().

---

## Harness Component Matrix
This table synthesizes the "Guides vs Sensors" framework with specific implementation examples found in the repository.

| Category | Computational (Deterministic/CPU) | Inferential (Semantic/LLM) |
| :--- | :--- | :--- |
| **Guides (Pre-action)** | `bootstrap` scripts, OpenRewrite, LSP, Maven/Gradle configs | `AGENTS.md`, `Skills`, `architecture.md`, `PROMPT.md` |
| **Sensors (Post-action)** | `linter`, `ArchUnit`, `pytest`, `coverage` | AI Code Review, `Evaluator` agent, `LLM-as-judge` |

**Sources**: [works/fowler-harness-engineering-full-translation.md:50-57](), [concepts/06-harness-definition.md:62-73]().
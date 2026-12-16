<!-- source: DeepWiki mcp.deepwiki.com · repo humanlayer/12-factor-agents · page 2 Core Concepts · fetched 2026-11-13 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [content/appendix-13-pre-fetch.md](content/appendix-13-pre-fetch.md)
- [content/brief-history-of-software.md](content/brief-history-of-software.md)
- [content/factor-1-natural-language-to-tool-calls.md](content/factor-1-natural-language-to-tool-calls.md)
- [content/factor-10-small-focused-agents.md](content/factor-10-small-focused-agents.md)
- [content/factor-11-trigger-from-anywhere.md](content/factor-11-trigger-from-anywhere.md)
- [content/factor-12-stateless-reducer.md](content/factor-12-stateless-reducer.md)
- [content/factor-2-own-your-prompts.md](content/factor-2-own-your-prompts.md)
- [content/factor-3-own-your-context-window.md](content/factor-3-own-your-context-window.md)
- [content/factor-4-tools-are-structured-outputs.md](content/factor-4-tools-are-structured-outputs.md)
- [content/factor-5-unify-execution-state.md](content/factor-5-unify-execution-state.md)
- [content/factor-6-launch-pause-resume.md](content/factor-6-launch-pause-resume.md)
- [content/factor-7-contact-humans-with-tools.md](content/factor-7-contact-humans-with-tools.md)
- [content/factor-8-own-your-control-flow.md](content/factor-8-own-your-control-flow.md)
- [content/factor-9-compact-errors.md](content/factor-9-compact-errors.md)

</details>



This document provides a high-level overview of the fundamental concepts underlying the 12-Factor Agents approach. These principles bridge the gap between traditional deterministic software and modern LLM capabilities, focusing on building reliable, production-ready agentic systems.

For detailed explorations of these concepts, see the child pages:
*   [The Agentic Loop](#2.1) — Detailed explanation of the core execution pattern.
*   [Evolution from Traditional Software to Agents](#2.2) — Historical context from DAGs to micro-agents.
*   [Micro-Agent Architecture](#2.3) — Design philosophy for focused, reliable agent components.

## The Agentic Loop

At its core, an agent is a simple while-loop that alternates between LLM decision-making and deterministic code execution. This pattern replaces complex hard-coded branching with a dynamic "next step" determination.

```mermaid
graph TD
    subgraph "Agentic Loop"
        A["Initial Event"] --> B["Thread Context"]
        B --> C["llm.determine_next_step"]
        C --> D{"Intent Check"}
        D -- "tool_call" --> E["execute_step"]
        E --> F["Append Result to Thread"]
        F --> B
        D -- "done" --> G["Return final_answer"]
    end
```
**Figure: The Basic Agent Execution Pattern**

The loop consists of four essential steps:
1.  **Determine Next Step**: The LLM examines the `Thread` history and selects a tool or intent [content/brief-history-of-software.md:58-60]().
2.  **Intent Classification**: The system parses the structured JSON output (often using BAML) to route the execution [content/brief-history-of-software.md:62-63]().
3.  **Execute Step**: Deterministic code runs the requested tool (e.g., a database query or API call) [content/brief-history-of-software.md:65]().
4.  **Update Context**: The result is appended to the `Thread` and the loop repeats until a terminal "done" state is reached [content/brief-history-of-software.md:66-67]().

For details, see [The Agentic Loop](#2.1).

**Sources:** [content/brief-history-of-software.md:46-71](), [README.md:111-135]()

## Evolution from Traditional Software

The 12-Factor Agents approach views agents as an evolution of software architecture rather than a complete replacement of engineering discipline.

| Era | Architecture | Role of LLM |
| :--- | :--- | :--- |
| **20 Years Ago** | DAG Orchestrators (Airflow/Prefect) | None (Purely Deterministic) |
| **10 Years Ago** | ML-Enhanced DAGs | Feature extraction/classification nodes |
| **Early Agents** | "Loop until goal" | Black-box controller (prone to "spinning") |
| **12-Factor** | **Micro-Agents** | Small, focused loops inside deterministic DAGs |

The primary shift is moving from static Directed Acyclic Graphs (DAGs) to "materialized" DAGs where the LLM decides the transitions in real-time [content/brief-history-of-software.md:34-45](). However, 12-Factor Agents rejects the "black-box" framework approach, advocating for developers to "own the loop" and the control flow [README.md:39-45]().

For details, see [Evolution from Traditional Software to Agents](#2.2).

**Sources:** [content/brief-history-of-software.md:10-45](), [README.md:36-51]()

## Micro-Agent Architecture

A central tenet of the 12-factor approach is the use of **Micro-Agents**. Instead of one monolithic agent trying to solve an entire business problem, we build small, focused agents that handle specific sub-tasks.

```mermaid
graph LR
    subgraph "Deterministic System DAG"
        Step1["Step 1: Setup"] --> AgentNode["Micro-Agent: Approval Loop"]
        AgentNode --> Step3["Step 3: Cleanup"]
    end

    subgraph "Micro-Agent Detail"
        AgentNode -.-> L["determine_next_step"]
        L -.-> E["execute_tool"]
        E -.-> L
    end
```
**Figure: Micro-Agent Integration into Deterministic Workflows**

Key insights of this architecture include:
*   **Scope Limits**: Agents perform best when limited to 3-20 steps [content/factor-10-small-focused-agents.md:9-12]().
*   **Context Management**: Smaller agents prevent the "lost in context" problem where LLMs spin out on long conversation histories [content/brief-history-of-software.md:91-100]().
*   **Hybrid Control**: Use deterministic code for what is known (e.g., `fetch_git_tags`) and agents for what is fuzzy (e.g., "ask the human if this looks okay") [content/appendix-13-pre-fetch.md:145-149]().

For details, see [Micro-Agent Architecture](#2.3).

**Sources:** [content/factor-10-small-focused-agents.md:3-20](), [content/brief-history-of-software.md:106-115](), [content/appendix-13-pre-fetch.md:1-152]()

---


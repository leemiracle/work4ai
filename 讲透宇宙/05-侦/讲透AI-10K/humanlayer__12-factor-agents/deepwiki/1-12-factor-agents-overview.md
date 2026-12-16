<!-- source: DeepWiki mcp.deepwiki.com · repo humanlayer/12-factor-agents · page 1 12-Factor Agents Overview · fetched 2026-11-19 -->

# 12-Factor Agents Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [content/appendix-13-pre-fetch.md](content/appendix-13-pre-fetch.md)
- [content/brief-history-of-software.md](content/brief-history-of-software.md)
- [content/factor-10-small-focused-agents.md](content/factor-10-small-focused-agents.md)
- [content/factor-11-trigger-from-anywhere.md](content/factor-11-trigger-from-anywhere.md)
- [img/010-software-dag.png](img/010-software-dag.png)
- [img/015-dag-orchestrators.png](img/015-dag-orchestrators.png)
- [img/020-dags-with-ml.png](img/020-dags-with-ml.png)
- [img/025-agent-dag.png](img/025-agent-dag.png)
- [img/026-agent-dag-lines.png](img/026-agent-dag-lines.png)
- [img/027-agent-loop-animation.mp4](img/027-agent-loop-animation.mp4)
- [img/027-agent-loop.png](img/027-agent-loop.png)
- [img/030-deploybot-animation.gif](img/030-deploybot-animation.gif)
- [img/033-deploybot.gif](img/033-deploybot.gif)
- [img/110-natural-language-tool-calls.png](img/110-natural-language-tool-calls.png)
- [img/120-own-your-prompts.png](img/120-own-your-prompts.png)
- [img/1a0-small-focused-agents.png](img/1a0-small-focused-agents.png)
- [img/1b0-trigger-from-anywhere.png](img/1b0-trigger-from-anywhere.png)
- [img/1c0-stateless-reducer.png](img/1c0-stateless-reducer.png)
- [img/1c5-agent-foldl.png](img/1c5-agent-foldl.png)

</details>



## Purpose and Scope

This document introduces the 12-Factor Agents methodology, a set of principles for building reliable, maintainable, and scalable LLM-powered applications. These principles are derived from practical experience working with various agent architectures and observing patterns that lead to production-quality AI systems. Like the original [12 Factor App](https://12factor.net/) methodology for web applications, these factors provide a framework for thinking about architectural decisions when building LLM agents.

The 12-Factor Agents methodology focuses on the intersection between deterministic code and LLM capabilities, emphasizing clean architecture, clear responsibility boundaries, and effective context management. It is especially relevant for developers who need to build robust AI systems that can be deployed to real users in production environments.

Sources: [README.md:1-21](), [README.md:49-51]()

## Background and Motivation

Traditional approaches to building LLM agents often follow a pattern of "here's your prompt, here's a bag of tools, loop until you hit the goal." While this approach is quick to implement, it often struggles to reach production quality. Most projects hit a ceiling at around 70-80% reliability, and improving beyond that point becomes increasingly difficult.

The 12-Factor Agents approach emerged from observing that effective LLM applications are not purely agentic. Instead, they are hybrid systems with deterministic code providing structure and guardrails, while LLMs provide flexibility and natural language understanding at strategic points.

### Evolution of Software to Agent Architecture

```mermaid
flowchart TD
    subgraph "60 Years Ago: Flow Charts"
        A1["Code"] --> A2["Fixed Logic"]
        A2 --> A3["Deterministic Output"]
    end
    
    subgraph "20 Years Ago: DAG Orchestrators"
        B1["Airflow/Prefect"] --> B2["Managed Nodes"]
        B2 --> B3["Observability/Retries"]
    end
    
    subgraph "10 Years Ago: ML Pipelines"
        C1["DAG Step"] --> C2["ML Model (Classify/Summarize)"]
        C2 --> C3["Next DAG Step"]
    end
    
    subgraph "12-Factor Agents: Micro-Agents"
        D1["Deterministic DAG"] --> D2["Micro-Agent Loop"]
        D2 --> D3["Human-in-the-Loop"]
        D3 --> D4["Deterministic Recovery"]
    end
    
    A1 -.-> B1
    B1 -.-> C1
    C1 -.-> D1
```

Sources: [content/brief-history-of-software.md:14-32](), [content/brief-history-of-software.md:106-112]()

## The Core Agentic Loop

At the heart of the 12-Factor Agents methodology is the concept of the agentic loop. This pattern represents the fundamental interaction between the LLM and deterministic code. Unlike black-box frameworks, 12-factor agents advocate for "owning the loop" using a standard `while` loop.

### Natural Language Space to Code Entity Space: The Loop

```mermaid
flowchart LR
    subgraph "Natural Language Space (Intent)"
        UserMsg["'Add 5 and 3'"]
        Plan["LLM decides to call 'add'"]
    end

    subgraph "Code Entity Space (Implementation)"
        Thread["Thread (Event Log)"]
        DNS["determine_next_step()"]
        Exec["execute_step()"]
        Tool["Calculator.add(a, b)"]
    end

    UserMsg --> Thread
    Thread --> DNS
    DNS --> Plan
    Plan --> Exec
    Exec --> Tool
    Tool --> Thread
```

This loop is implemented by treating the LLM as a "reducer" over an event history:

```python
initial_event = {"message": "..."}
context = [initial_event]
while True:
  # Factor 1 & 2: Structured call via owned prompt
  next_step = await llm.determine_next_step(context) 
  context.append(next_step)

  if (next_step.intent == "done"):
    return next_step.final_answer

  # Factor 4 & 8: Deterministic execution of tool calls
  result = await execute_step(next_step)
  context.append(result)
```

Sources: [content/brief-history-of-software.md:48-67](), [README.md:133-145]()

## The 12 Factors: A High-Level Overview

The 12 factors are organized into categories that address different aspects of building reliable LLM applications.

### The Twelve Factors List
1.  **Natural Language to Tool Calls**: Foundational interface for user intent.
2.  **Own your prompts**: Direct control via tools like BAML.
3.  **Own your context window**: Explicit token budgeting and pruning.
4.  **Tools are structured outputs**: LLMs output JSON, code executes it.
5.  **Unify execution state and business state**: Single source of truth in the `Thread`.
6.  **Launch/Pause/Resume with simple APIs**: Persistence and async lifecycle.
7.  **Contact humans with tool calls**: HITL as just another async tool.
8.  **Own your control flow**: Explicit `while` loops, no black-box frameworks.
9.  **Compact Errors into Context Window**: Self-healing via error injection.
10. **Small, Focused Agents**: Scope limited to 3-20 turns.
11. **Trigger from anywhere**: Decoupling triggers from agent logic.
12. **Make your agent a stateless reducer**: `foldl` over the event history.
13. **Factor 13 (Appendix): Pre-fetch Context**: Optimization to reduce round-trips.

Sources: [README.md:60-71](), [content/appendix-13-pre-fetch.md:1-3]()

## System Architecture: Micro-Agents in Deterministic DAGs

A core philosophy is that agents should not be monolithic. Instead, they should be "Micro-Agents" embedded within a larger, mostly deterministic system.

### Micro-Agent Implementation: DeployBot Example

```mermaid
flowchart TD
    Start["Human Merges PR"] --> Staging["Deploy to Staging (Deterministic)"]
    Staging --> E2E["Run E2E Tests (Deterministic)"]
    E2E --> AgentLoop["Micro-Agent: Handle Approvals"]
    
    subgraph "Micro-Agent Loop"
        DNS["determine_next_step()"]
        DNS -->|intent: contact_human| HITL["HumanLayer.contact_human()"]
        HITL -->|response| Thread["Update Thread"]
        Thread --> DNS
    end
    
    AgentLoop -->|intent: done| Prod["Deploy to Prod (Deterministic)"]
```

Sources: [content/brief-history-of-software.md:106-125](), [content/factor-10-small-focused-agents.md:3-9]()

## Pre-fetch and Context Management (Factor 13)

One key optimization pattern is pre-fetching data that the LLM is likely to need. If you know a model will likely need Git tags to perform a deployment, fetch them deterministically before calling the LLM.

### Context Engineering: Pre-fetch Pattern

```mermaid
sequenceDiagram
    participant App as "execute_step() / Main Loop"
    participant API as "External API (e.g. GitHub)"
    participant LLM as "determine_next_step()"
    
    Note over App,API: Factor 13: Pre-fetch
    App->>API: fetch_git_tags()
    API-->>App: [v1.0, v1.1]
    App->>LLM: Call with { thread, git_tags }
    Note right of LLM: LLM has data immediately.<br/>No tool-call round-trip needed.
    LLM-->>App: { intent: 'deploy', tag: 'v1.1' }
```

Sources: [content/appendix-13-pre-fetch.md:3-26](), [content/appendix-13-pre-fetch.md:146-148]()

## Why Use the 12-Factor Agents Approach?

The 12-Factor Agents methodology addresses the "context spinning" problem where agents get lost in long conversations. By keeping agents small (Factor 10) and making them stateless reducers (Factor 12), you gain:

1.  **Reliability**: Small contexts (3-20 steps) prevent LLM focus loss.
2.  **Observability**: The `Thread` event log provides a perfect audit trail.
3.  **Human-in-the-loop**: Factors 6 & 7 allow agents to wait for days for a human response without consuming resources.
4.  **Flexibility**: Factor 11 allows the same agent logic to be triggered via Slack, SMS, or Webhooks.

Sources: [content/brief-history-of-software.md:89-100](), [content/factor-10-small-focused-agents.md:9-19](), [content/factor-11-trigger-from-anywhere.md:9-15]()

---


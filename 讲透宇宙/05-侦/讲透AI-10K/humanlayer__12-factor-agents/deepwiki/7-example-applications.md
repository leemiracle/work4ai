<!-- source: DeepWiki mcp.deepwiki.com · repo humanlayer/12-factor-agents · page 7 Example Applications · fetched 2026-11-19 -->

# Example Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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

</details>



This document provides a high-level overview of real-world example applications demonstrating the 12-factor agent principles in practice. These examples serve as practical references for implementing agents that follow the methodology's core patterns and architectural guidelines.

## Overview

The 12-factor agents repository includes several example applications that demonstrate different aspects of the methodology:

- **DeployBot**: Automated deployment agent with human approval workflows — demonstrates Factor 7 (contact humans with tools), Factor 6 (pause/resume), and the outer-loop agent pattern for production deployments.
- **Calculator Agent**: Simple calculator agent demonstrating the basic agent loop and tool calling — used throughout workshops to illustrate add/subtract/multiply/divide intents, clarification requests, and `done_for_now` terminal states.
- **Workshop Tutorials**: Step-by-step tutorial implementations in both Python and TypeScript that build up to these complex examples.

For information about the core agent execution patterns, see [The Agentic Loop](#2.1). For implementation guidance and tools, see [Implementation Guide](#5).

## DeployBot: Production Deployment Agent

DeployBot is a comprehensive example of a "micro-agent" embedded within a broader deterministic DAG. It handles the high-stakes orchestration of production deployments where human intervention is required for safety.

### DeployBot System Mapping

This diagram bridges the natural language intent of a deployment to the specific code entities and deterministic steps involved in the `DeployBot` workflow.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["'Deploy SHA 4af9ec0 to production'"]
    end

    subgraph "Code Entity Space (Deterministic DAG)"
        Start["GitHub Merge Trigger"] --> Staging["deploy_to_staging()"]
        Staging --> E2E["run_e2e_tests()"]
        E2E --> AgentEntry["hand_to_deploybot()"]
    end

    subgraph "DeployBot Micro-Agent (Factor 10)"
        AgentEntry --> Loop["while True: determine_next_step()"]
        Loop --> Tool1["deploy_backend_to_prod()"]
        Loop --> Tool2["deploy_frontend_to_prod()"]
        Tool1 --> HITL["contact_human() Factor 7"]
        Tool2 --> HITL
    end

    subgraph "HumanLayer Integration"
        HITL --> Slack["Slack/Email Notification"]
        Slack --> Resume["POST /thread/:id/response"]
        Resume --> Loop
    end

    User -.-> Start
```

For details, see [DeployBot](#7.1).

Sources: [README.md:117-152](), [content/brief-history-of-software.md:117-128](), [img/029-deploybot-high-level.png](), [img/033-deploybot.gif]()

## Calculator Agent: Basic Tool Calling

The Calculator Agent serves as the "Hello World" of 12-factor agents. it demonstrates the core `while True` loop and how natural language is mapped to structured tool outputs using BAML.

### Calculator Execution Flow

This diagram shows how the `Calculator Agent` processes a request by mapping system names to specific logic used in the workshops.

```mermaid
graph LR
    subgraph "Input Processing"
        Raw["'Add 5 and 10'"] --> Thread["Thread.events"]
        Thread --> BAML["BAML: DetermineNextStep"]
    end

    subgraph "Intent Logic (Factor 4)"
        BAML --> Add["intent: 'add'"]
        BAML --> Sub["intent: 'subtract'"]
        BAML --> Done["intent: 'done_for_now'"]
    end

    subgraph "Execution (Factor 8)"
        Add --> ExecAdd["execute_step()"]
        Sub --> ExecSub["execute_step()"]
        ExecAdd --> Res["tool_response event"]
        Res --> BAML
    end

    Done --> Final["Final Answer"]
```

For details, see [Calculator Agent](#7.2).

Sources: [README.md:122-134](), [content/brief-history-of-software.md:55-67](), [img/027-agent-loop-animation.gif]()

## Key Implementation Patterns

All example applications in this repository adhere to the following architectural standards:

### 1. The Stateless Reducer (Factor 12)
Agents are designed as pure functions over an event history. The `Thread` object acts as the single source of truth, containing both business state and execution state.
*   **Code Pattern**: `next_step = await determine_next_step(thread.events)` [content/brief-history-of-software.md:58-60]()

### 2. Context Engineering (Factor 3 & 13)
Examples demonstrate how to manage the context window by pre-fetching data. Instead of letting the LLM ask for data, the system deterministically injects it into the prompt.
*   **Example**: Fetching git tags before calling the LLM to avoid an unnecessary round-trip [content/appendix-13-pre-fetch.md:88-92]()

### 3. Small, Focused Scope (Factor 10)
Rather than monolithic "do-everything" bots, these examples focus on 3-20 steps max to prevent the LLM from "spinning" or losing focus as the context window grows.
*   **Principle**: "Even as models support longer and longer context windows, you'll ALWAYS get better results with a small, focused prompt and context" [content/brief-history-of-software.md:98-99]()

Sources: [content/brief-history-of-software.md:48-112](), [content/factor-10-small-focused-agents.md:3-25](), [content/appendix-13-pre-fetch.md:1-152]()

---


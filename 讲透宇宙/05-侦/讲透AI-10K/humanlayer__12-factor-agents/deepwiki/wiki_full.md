# Page: 12-Factor Agents Overview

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

# Page: Core Concepts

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

# Page: The Agentic Loop

# The Agentic Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [content/appendix-13-pre-fetch.md](content/appendix-13-pre-fetch.md)
- [content/brief-history-of-software.md](content/brief-history-of-software.md)
- [content/factor-01-natural-language-to-tool-calls.md](content/factor-01-natural-language-to-tool-calls.md)
- [content/factor-02-own-your-prompts.md](content/factor-02-own-your-prompts.md)
- [content/factor-03-own-your-context-window.md](content/factor-03-own-your-context-window.md)
- [content/factor-04-tools-are-structured-outputs.md](content/factor-04-tools-are-structured-outputs.md)
- [content/factor-05-unify-execution-state.md](content/factor-05-unify-execution-state.md)
- [content/factor-06-launch-pause-resume.md](content/factor-06-launch-pause-resume.md)
- [content/factor-07-contact-humans-with-tools.md](content/factor-07-contact-humans-with-tools.md)
- [content/factor-08-own-your-control-flow.md](content/factor-08-own-your-control-flow.md)
- [content/factor-09-compact-errors.md](content/factor-09-compact-errors.md)
- [content/factor-10-small-focused-agents.md](content/factor-10-small-focused-agents.md)
- [content/factor-11-trigger-from-anywhere.md](content/factor-11-trigger-from-anywhere.md)
- [img/027-agent-loop-animation.gif](img/027-agent-loop-animation.gif)
- [img/027-agent-loop-dag.png](img/027-agent-loop-dag.png)
- [img/029-deploybot-high-level.png](img/029-deploybot-high-level.png)
- [img/035-deploybot-conversation.png](img/035-deploybot-conversation.png)
- [img/040-4-components.png](img/040-4-components.png)

</details>



The Agentic Loop is the fundamental execution pattern where an LLM determines the next step, deterministic code executes that step, and the result is appended to context. This cycle repeats until the LLM determines the task is complete.

This pattern is the core execution model underlying all 12-Factor Agents and represents the primary interface between non-deterministic LLM decision-making and deterministic code execution.

Sources: [README.md:115-134](), [content/brief-history-of-software.md:46-67]()

## Core Loop Structure

The Agentic Loop consists of three steps that repeat until completion:

**Agent Loop Execution Flow**

```mermaid
flowchart TD
    A["initial_event"] --> B["Thread.events = [initial_event]"]
    B --> C["baml_client.DetermineNextStep(thread_str)"]
    C --> D["result"]
    D --> E["thread.events.append(result)"]
    F{result.intent}
    E --> F
    F -->|"done_for_now"| G["return result.message"]
    F -->|"execute_tool"| H["result_value = execute_step(result)"]
    F -->|"request_clarification"| I["send_message_to_human(result)"]
    H --> J["thread.events.append(tool_result_event)"]
    I --> K["db.save_thread(thread)"]
    J --> C
    K --> L["break_loop (wait for webhook)"]
```

**Basic Agent Loop Implementation**

1.  **LLM determines next step**: A structured call like `baml_client.DetermineNextStep()` processes the `Thread` context and returns a discriminated union of possible intents [content/factor-02-own-your-prompts.md:36-67]().
2.  **Deterministic code executes**: A switch statement or `if/elif` block on `result.intent` executes the requested tool or action [content/factor-08-own-your-control-flow.md:30-69]().
3.  **Result appended to context**: Tool outputs or human responses are added to `Thread.events` for the next iteration [content/factor-03-own-your-context-window.md:131-140]().

The loop terminates when the LLM outputs a terminal intent (e.g., `done_for_now`) or when the control flow requires an asynchronous pause (e.g., waiting for human approval) [content/factor-08-own-your-control-flow.md:42-44]().

Sources: [README.md:115-134](), [content/brief-history-of-software.md:55-67](), [content/factor-08-own-your-control-flow.md:27-69]()

## Implementation Pattern

The standard implementation follows the "stateless reducer" philosophy: the agent's state is simply the history of events.

### Code Entity Mapping

**Natural Language to Agent Loop Components**

```mermaid
flowchart TD
    A["User: 'Deploy the backend v1.2.3'"] --> B["Thread.events[]"]
    B --> C["baml_client.DetermineNextStep(thread_to_prompt)"]
    C --> D["result.intent"]
    D -->|"deploy_backend"| E["stripe.deploy(...) or shell.run(...)"]
    D -->|"request_more_information"| F["notify_human(result.question)"]
    D -->|"done_for_now"| G["return result.message"]
    E --> H["thread.events.append(deploy_result)"]
    F --> I["db.save_thread(thread)"]
    H --> B
    I --> J["Wait for Webhook"]
```

**Agent Loop Code Entity Bridge**

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        A1["'list the git tags'"]
        A2["'ask Alex for approval'"]
        A3["'I am finished'"]
    end
    
    subgraph "Code Entity Space" 
        B1["result.intent = 'list_git_tags'"]
        B2["result.intent = 'request_human_input'"]
        B3["result.intent = 'done_for_now'"]
        B4["Thread.events"]
        B5["handle_next_step()"]
        B6["baml_client.DetermineNextStep()"]
    end
    
    A1 --> B1
    A2 --> B2  
    A3 --> B3
    B1 --> B4
    B2 --> B4
    B3 --> B5
    B4 --> B6
```

**Key Code Entities:**
*   `Thread.events[]`: A list of `Event` objects representing the source of truth for the agent [content/factor-03-own-your-context-window.md:122-130]().
*   `baml_client.DetermineNextStep()`: The LLM interface that maps the thread history to a structured tool call [content/factor-02-own-your-prompts.md:36-67]().
*   `result.intent`: The discriminator used in the control flow to route execution [content/factor-04-tools-are-structured-outputs.md:19-27]().
*   `thread_to_prompt()`: A utility that transforms the event list into a format optimized for LLM consumption (e.g., XML or YAML blocks) [content/factor-03-own-your-context-window.md:131-140]().

Sources: [content/factor-03-own-your-context-window.md:122-140](), [content/factor-04-tools-are-structured-outputs.md:11-34](), [content/factor-08-own-your-control-flow.md:27-69]()

## Thread and Event Management

### Thread Structure
The `Thread` class unifies "execution state" (where we are) and "business state" (what happened). By looking at the sequence of events, the system can infer if it is waiting for a human or ready for the next LLM turn [content/factor-05-unify-execution-state.md:11-28]().

**Event Types in Implementation:**
*   `user_input`: Initial request (e.g., from Slack or CLI).
*   `tool_call`: The LLM's decision to perform an action [content/factor-04-tools-are-structured-outputs.md:3-7]().
*   `tool_result`: The output of the deterministic code execution.
*   `error`: Captured exceptions formatted for the context window [content/factor-03-own-your-context-window.md:197-199]().
*   `human_response`: Data received from an external human interaction [content/factor-07-contact-humans-with-tools.md:94-99]().

### Context Engineering
Instead of standard message roles (System/User/Assistant), 12-Factor agents often use custom serialization to maximize token efficiency [content/factor-03-own-your-context-window.md:69-74]().

```python
def event_to_prompt(event: Event) -> str:
    return f"<{event.type}>\n{event.data}\n</{event.type}>"
```
Sources: [content/factor-03-own-your-context-window.md:131-140](), [content/factor-05-unify-execution-state.md:3-28]()

## Integration with 12-Factor Principles

The Agentic Loop is the execution foundation for multiple principles:

| Factor | Loop Integration |
| :--- | :--- |
| **Factor 3: Own your context window** | Manages the `thread_to_prompt` transformation [content/factor-03-own-your-context-window.md:138-140](). |
| **Factor 5: Unify state** | Uses the `Thread` as the single source of truth for execution [content/factor-05-unify-execution-state.md:14-15](). |
| **Factor 6: Launch/Pause/Resume** | Breaks the `while` loop to save state to a DB and resumes via webhooks [content/factor-06-launch-pause-resume.md:17-21](). |
| **Factor 8: Own your control flow** | Uses an explicit `while True` loop instead of framework abstractions [content/factor-08-own-your-control-flow.md:30-32](). |
| **Factor 10: Small focused agents** | Limits the loop to 3-20 steps to prevent context "spinning" [content/factor-10-small-focused-agents.md:9-12](). |
| **Factor 13: Pre-fetch context** | Injects data *before* the loop starts to save round trips [content/appendix-13-pre-fetch.md:147-148](). |

## Multi-Step Example: Deployment Agent

Concrete example of a deployment workflow with human intervention:

**Deployment Agent Loop Execution**

```mermaid
sequenceDiagram
    participant Human
    participant AppServer
    participant LLM
    participant GitHub
    
    Human->>AppServer: "Deploy backend v1.2.3"
    AppServer->>LLM: DetermineNextStep(Thread)
    LLM->>AppServer: {intent: "list_git_tags"}
    AppServer->>GitHub: Fetch tags
    GitHub->>AppServer: [v1.2.2, v1.2.3]
    AppServer->>LLM: DetermineNextStep(Updated Thread)
    LLM->>AppServer: {intent: "request_human_input", question: "Confirm deploy v1.2.3?"}
    AppServer->>Human: Slack Message
    note over AppServer: Loop Breaks (Factor 6)
    Human->>AppServer: "Yes, proceed" (Webhook)
    AppServer->>LLM: DetermineNextStep(Thread + Response)
    LLM->>AppServer: {intent: "deploy_backend", tag: "v1.2.3"}
    AppServer->>GitHub: Trigger Workflow
    AppServer->>LLM: DetermineNextStep(Final State)
    LLM->>AppServer: {intent: "done_for_now", message: "Deployed!"}
    AppServer->>Human: "Deployment complete"
```

Sources: [content/factor-07-contact-humans-with-tools.md:73-112](), [content/factor-08-own-your-control-flow.md:27-69](), [content/brief-history-of-software.md:72-85]()

## Implementation Considerations

### Pause and Resume
The most critical feature of a production agent is the ability to stop the loop. By owning the control flow, developers can implement `break` statements when a `request_human_input` intent is received, saving the `Thread` to a database and terminating the execution thread [content/factor-08-own-your-control-flow.md:41-44](). When a webhook returns, the `Thread` is reloaded, the human response is appended, and the loop is restarted [content/factor-07-contact-humans-with-tools.md:52-67]().

### Micro-Agent Boundaries
To maintain reliability, agents should be "small and focused." If a task exceeds 20 steps, the context window often becomes too noisy, leading to "spinning" where the agent repeats the same error [content/factor-10-small-focused-agents.md:9-12](). Complex workflows should be broken into a DAG of smaller agents [content/brief-history-of-software.md:108-112]().

Sources: [content/factor-06-launch-pause-resume.md:3-21](), [content/factor-10-small-focused-agents.md:3-12](), [content/brief-history-of-software.md:89-100]()

---

# Page: Evolution from Traditional Software to Agents

# Evolution from Traditional Software to Agents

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



This document traces the historical evolution of software architecture patterns from traditional flowcharts to modern agent-based systems. It covers the progression from deterministic directed acyclic graphs (DAGs) through ML-enhanced workflows to the emergence of LLM-powered agents, explaining why the 12-factor approach favors micro-agents over monolithic black-box frameworks.

## The Historical Progression

### Traditional Software as Directed Graphs

Software has always been fundamentally structured as directed graphs. Early programming represented execution flow through flowcharts, explicitly showing the decision points and execution paths that define program behavior.

**Traditional Software Flow**
```mermaid
graph TD
    A["Start"] --> B["Initialize Data"]
    B --> C["Process Input"]
    C --> D{"Validation Check"}
    D -->|Valid| E["Execute Business Logic"]
    D -->|Invalid| F["Handle Error"]
    E --> G["Update Database"]
    F --> H["Log Error"]
    G --> I["Generate Response"]
    H --> I
    I --> J["End"]
```

This deterministic approach provided predictable execution paths where every decision point was explicitly coded by developers. Each node represented a discrete operation, and edges represented the flow of control and data.

Sources: [content/brief-history-of-software.md:14-18](), [img/010-software-dag.png]()

### The Rise of DAG Orchestrators

Around 20 years ago, workflow orchestration platforms became popular for managing complex data pipelines and batch processing. These systems formalized the directed graph pattern with added benefits like observability, modularity, and retries.

**DAG Orchestrator Architecture**
```mermaid
graph TB
    subgraph "Workflow Definition"
        W1["task_extract_data"]
        W2["task_transform_data"] 
        W3["task_validate_data"]
        W4["task_load_to_db"]
        W5["task_generate_report"]
    end
    
    subgraph "Orchestrator Features"
        S1["Scheduler"]
        S2["State Management"]
        S3["Retry Logic"]
        S4["Monitoring"]
        S5["Dependency Resolution"]
    end
    
    W1 --> W2
    W2 --> W3
    W3 --> W4
    W4 --> W5
    
    S1 --> W1
    S2 --> W1
    S3 --> W2
    S4 --> W3
    S5 --> W4
```

Popular platforms included **Airflow**, **Prefect**, and more recently, **Dagster**, **Inngest**, and **Windmill**. These systems maintained the deterministic nature of software while providing the infrastructure to manage execution at scale.

Sources: [content/brief-history-of-software.md:20-25](), [img/015-dag-orchestrators.png]()

### ML Integration into DAGs

As machine learning models became useful, they were integrated into existing DAG architectures as specialized nodes. This approach treated ML models as deterministic functions—for example, a node might summarize a column or classify a support ticket by severity.

**ML-Enhanced DAG Pattern**
```mermaid
graph TD
    A["data_ingestion_task"] --> B["data_preprocessing_task"]
    B --> C["feature_engineering_task"]
    C --> D["ml_inference_task"]
    D --> E["postprocessing_task"]
    E --> F["results_storage_task"]
    
    subgraph "ML Components"
        M1["sentiment_classifier_model"]
        M2["text_summarizer_model"]
        M3["entity_extractor_model"]
    end
    
    D --> M1
    D --> M2
    D --> M3
```

Despite the inclusion of probabilistic models, the overall architecture remained "good old deterministic software."

Sources: [content/brief-history-of-software.md:26-33](), [img/020-dags-with-ml.png]()

## The Promise of Agents

### Throwing Away the DAG

The core promise of agents is the ability to "throw the DAG away." Instead of a developer coding every edge and node, the agent is given a goal and a set of transitions (tools). The LLM makes decisions in real time to determine the path.

**Agent-Driven Execution Model**
```mermaid
graph TD
    A["User Input"] --> B["LLM Decision Engine"]
    B --> C{"Tool Selection"}
    
    subgraph "Available Tools"
        T1["database_query_tool"]
        T2["email_send_tool"]
        T3["api_call_tool"]
        T4["file_process_tool"]
        T5["calculation_tool"]
    end
    
    C --> T1
    C --> T2
    C --> T3
    C --> T4
    C --> T5
    
    T1 --> D["Result Evaluation"]
    T2 --> D
    T3 --> D
    T4 --> D
    T5 --> D
    
    D --> E{"Continue?"}
    E -->|Yes| B
    E -->|No| F["Final Response"]
```

The theoretical benefit is writing less code while gaining the ability to recover from errors and find novel solutions to problems.

Sources: [content/brief-history-of-software.md:34-45](), [img/025-agent-dag.png](), [img/026-agent-dag-lines.png]()

### The Agent Loop Pattern

The agentic loop is typically implemented as a three-step cycle:
1. LLM determines the next step (outputting structured JSON/tool calls).
2. Deterministic code executes the tool call.
3. The result is appended to the context window.
4. Repeat until the goal is met.

**Agent Loop Logic**
```python
initial_event = {"message": "..."}
context = [initial_event]
while True:
  next_step = await llm.determine_next_step(context)
  context.append(next_step)

  if (next_step.intent == "done"):
    return next_step.final_answer

  result = await execute_step(next_step)
  context.append(result)
```

Sources: [content/brief-history-of-software.md:46-67](), [img/027-agent-loop-animation.gif]()

## Problems with Monolithic Agents

The "loop until you solve it" pattern suffers from a critical failure: **Context Window Saturation**. As the context window grows, LLMs are more likely to get lost, lose focus, or enter "infinite loops" where they try the same broken approach repeatedly.

Even with models supporting massive context windows, builders have found that anything more than 10-20 turns often becomes a "big mess." This lack of reliability makes monolithic agents difficult to put in front of production customers.

Sources: [content/brief-history-of-software.md:87-101](), [content/factor-10-small-focused-agents.md:9-12]()

## The 12-Factor Solution: Micro-Agents

### Agents Within Deterministic Workflows

The 12-factor approach advocates for taking the agent pattern and "sprinkling" it into a broader, deterministic DAG. These are referred to as **Micro-Agents**.

**Micro-Agent Integration Pattern**
```mermaid
graph TD
    A["github_webhook"] --> B["deploy_to_staging"]
    B --> C["run_e2e_tests"]
    C --> D["micro_agent_approval"]
    
    subgraph "Micro-Agent: deploy_bot"
        D1["serialize_context"]
        D2["determine_next_step"]
        D3{"decision"}
        D3 -->|"request_human"| D4["contact_human"]
        D3 -->|"retry_tests"| D5["execute_tool"]
        D3 -->|"done"| D6["exit_agent"]
    end
    
    D --> D1
    D6 --> E["deploy_to_prod"]
```

By keeping agents focused on specific domains with 3-10 (max 20) steps, builders can maintain high LLM performance and manageable context windows.

Sources: [content/brief-history-of-software.md:106-115](), [content/factor-10-small-focused-agents.md:3-9](), [img/028-micro-agent-dag.png]()

### Case Study: DeployBot

DeployBot is an example of a micro-agent that manages human-in-the-loop steps for deployments. Deterministic code handles the staging deployment and tests, while the micro-agent handles the communication and approval logic.

**DeployBot High-Level Flow**
```mermaid
graph TD
    subgraph "Code Entity Space"
        H1["Human Merges PR"]
        D1["Deterministic: deploy_staging"]
        D2["Deterministic: run_e2e_tests"]
        A1["Micro-Agent: deploy_bot"]
        H2["Human Approval via Slack"]
        D3["Deterministic: deploy_prod"]
    end

    H1 --> D1
    D1 --> D2
    D2 --> A1
    A1 --> H2
    H2 --> D3
```

Sources: [content/brief-history-of-software.md:116-125](), [img/029-deploybot-high-level.png](), [img/033-deploybot.gif]()

### Optimization: Factor 13 Pre-fetching

To avoid unnecessary token round-trips, the 12-factor approach suggests pre-fetching context that the agent is likely to need. Instead of the agent calling a tool like `list_git_tags`, the system deterministically fetches the tags and injects them into the initial prompt.

**Pre-fetch Transformation**
```mermaid
graph LR
    subgraph "Traditional Loop"
        L1["LLM: I need tags"] --> L2["Tool: Fetch Tags"]
        L2 --> L3["LLM: Use Tag X"]
    end

    subgraph "Factor 13: Pre-fetch"
        P1["Deterministic: Fetch Tags"] --> P2["LLM Context Injection"]
        P2 --> P3["LLM: Use Tag X"]
    end
```

Sources: [content/appendix-13-pre-fetch.md:1-148]()

## Summary of Architectural Evolution

| Era | Architecture | Role of LLM/ML | Control Flow |
| :--- | :--- | :--- | :--- |
| **Traditional** | Flowcharts / Scripts | None | Explicitly Coded |
| **Orchestration** | DAGs (Airflow) | None | Dependency-based |
| **ML-Enhanced** | DAGs + ML Nodes | Passive Transformation | Explicitly Coded |
| **Early Agentic** | "Loop until done" | Central Decision Engine | Dynamic / Black-box |
| **12-Factor** | Micro-Agents in DAGs | Scoped Decision Making | Hybrid / Deterministic |

Sources: [content/brief-history-of-software.md:10-115](), [content/factor-10-small-focused-agents.md:3-9]()

---

# Page: Micro-Agent Architecture

# Micro-Agent Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [content/appendix-13-pre-fetch.md](content/appendix-13-pre-fetch.md)
- [content/brief-history-of-software.md](content/brief-history-of-software.md)
- [content/factor-10-small-focused-agents.md](content/factor-10-small-focused-agents.md)
- [content/factor-11-trigger-from-anywhere.md](content/factor-11-trigger-from-anywhere.md)
- [img/028-micro-agent-dag.png](img/028-micro-agent-dag.png)
- [img/1a5-agent-scope-grow.gif](img/1a5-agent-scope-grow.gif)

</details>



## Purpose and Scope

This document describes the design philosophy and implementation patterns for micro-agents within the 12-Factor Agents methodology. Micro-agent architecture is the practice of embedding small, focused LLM-driven loops within larger deterministic workflows. This approach rejects monolithic "black-box" agents in favor of systems that are mostly software, with LLM steps sprinkled in at specific points to handle natural language reasoning and tool selection.

For details on the core execution pattern, see **2.1 The Agentic Loop**. For the underlying principle of limiting agent scope, see **3.10 Factor 10: Small, Focused Agents**.

## The Evolution to Micro-Agents

The industry has transitioned from pure deterministic code to DAG (Directed Acyclic Graph) orchestrators like Airflow or Prefect, and eventually to "ML-sprinkled" DAGs. While the "promise of agents" suggested we could throw away the DAG and let an LLM figure out every step, the reality is that agents "spin out" and get lost when context windows become too large or workflows exceed 10-20 turns.

Micro-agents represent the successful middle ground: taking the agentic "loop" pattern and inserting it as a node within a broader, deterministic DAG.

```mermaid
graph TD
    subgraph "Deterministic DAG Space"
        NodeA["[Code] Fetch Data"] --> NodeB["[Code] Run Validation"]
        NodeB --> MA["[Micro-Agent] Handle Exceptions"]
        MA --> NodeC["[Code] Finalize Transaction"]
    end

    subgraph "Micro-Agent Entity Space (Code)"
        MA --> Loop["while True: determine_next_step()"]
        Loop --> BAML["BAML Function: DetermineNextStep"]
        BAML --> Exec["execute_step()"]
        Exec --> Loop
        Loop --> Exit["intent == 'done'"]
    end

    Exit --> NodeC
```

**Sources:** [content/brief-history-of-software.md:16-54](), [content/brief-history-of-software.md:87-112]()

## Design Philosophy: Bounding the Context

The core constraint of any LLM-powered system is the context window. As the window grows, performance degrades. Micro-agents solve this by maintaining a "small, focused prompt and context" for a specific domain.

### Comparison of Architectures

| Feature | Monolithic Agent | Micro-Agent Architecture |
| :--- | :--- | :--- |
| **Control Flow** | LLM-driven "black box" | Developer-owned `while` loop |
| **Context Window** | Large, ever-growing, noisy | Small, purged, and focused |
| **Reliability** | High risk of "spinning" (loops) | Bounded to 3-10 steps |
| **Testing** | Non-deterministic E2E | Unit-testable BAML functions |
| **Human Interaction** | Difficult to resume | Native Factor 6/7 support |

**Sources:** [content/brief-history-of-software.md:98-105](), [content/factor-10-small-focused-agents.md:3-20]()

## Implementation: Bridging Code and Natural Language

Micro-agents bridge the "Natural Language Space" (where users provide intent) and the "Code Entity Space" (where deterministic tools reside) using structured outputs.

### Data Flow and Entity Mapping

```mermaid
graph LR
    subgraph "Natural Language Space"
        User["'Deploy the backend first'"]
    end

    subgraph "Code Entity Space"
        BAML["BAML: DetermineNextStep"]
        Thread["Class: Thread (events[])"]
        Tools["Function: execute_step()"]
    end

    User -->|Factor 1| BAML
    BAML -->|Factor 4: Structured Output| Tools
    Tools -->|Factor 5: Event Log| Thread
    Thread -->|Factor 3: serializeForLLM| BAML
```

In this architecture, the `Thread` object acts as the stateless reducer (Factor 12), and the BAML functions define the boundary of what the agent is allowed to do.

**Sources:** [content/brief-history-of-software.md:55-67](), [content/factor-12-stateless-reducer.md:71-71]()

## Integration Patterns

### 1. Deterministic Pre-fetching (Factor 13)
Instead of letting the agent "discover" it needs data, the micro-agent architecture encourages pre-fetching likely context. This reduces token round-trips and keeps the micro-agent's "turn count" low.

**Sources:** [content/appendix-13-pre-fetch.md:1-50](), [content/appendix-13-pre-fetch.md:147-149]()

### 2. The "Outer Loop" Pattern
Micro-agents are often "Outer Loop" agents. They may be triggered by a non-human event (like a failed cron or a deployment trigger) and run for a duration before reaching a point where they must contact a human via a tool call (Factor 7).

```mermaid
sequenceDiagram
    participant System as "Deterministic System"
    participant Agent as "Micro-Agent (Loop)"
    participant Human as "Human (Slack/SMS)"

    System->>Agent: Trigger: Deployment Failed
    loop Agentic Loop
        Agent->>Agent: determine_next_step()
        Agent->>System: Tool: fetch_logs()
    end
    Agent->>Human: Factor 7: contact_human("Logs show DB timeout. Retry?")
    Note over Agent, Human: Factor 6: Agent Pauses (Stateless)
    Human->>Agent: "Yes, retry with higher timeout"
    Agent->>System: Tool: retry_deploy(timeout=600)
    Agent->>System: intent: done
```

**Sources:** [content/brief-history-of-software.md:117-152](), [content/factor-11-trigger-from-anywhere.md:14-15]()

## Scaling Agent Scope

The micro-agent approach is "future-proof." As models become smarter and context windows more reliable, the "micro" boundary can be expanded. A developer can refactor a system by moving nodes from the deterministic DAG into the agentic loop without changing the underlying architecture of `Thread` and `Event` management.

**Sources:** [content/factor-10-small-focused-agents.md:21-39]()

---

# Page: The 12 Factors

# The 12 Factors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/factor-01-natural-language-to-tool-calls.md](content/factor-01-natural-language-to-tool-calls.md)
- [content/factor-02-own-your-prompts.md](content/factor-02-own-your-prompts.md)
- [content/factor-03-own-your-context-window.md](content/factor-03-own-your-context-window.md)
- [content/factor-04-tools-are-structured-outputs.md](content/factor-04-tools-are-structured-outputs.md)
- [content/factor-05-unify-execution-state.md](content/factor-05-unify-execution-state.md)
- [content/factor-06-launch-pause-resume.md](content/factor-06-launch-pause-resume.md)
- [content/factor-07-contact-humans-with-tools.md](content/factor-07-contact-humans-with-tools.md)
- [content/factor-08-own-your-control-flow.md](content/factor-08-own-your-control-flow.md)
- [content/factor-09-compact-errors.md](content/factor-09-compact-errors.md)
- [content/factor-1-natural-language-to-tool-calls.md](content/factor-1-natural-language-to-tool-calls.md)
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



This document provides a comprehensive overview of the 12-Factor Agents methodology—a set of principles for building reliable, production-ready LLM applications. These factors represent core engineering techniques that make LLM-powered software more reliable, scalable, and maintainable.

For detailed implementation guidance, see [Implementation Guide](#5). For specific factor deep-dives, see the individual factor pages ([Factor 1: Natural Language to Tool Calls](#3.1) through [Factor 13: Pre-fetch Context](#3.13)).

## Methodology Overview

The 12-Factor Agents methodology addresses the fundamental challenge of building LLM applications that are reliable enough for production use. Rather than treating agents as autonomous black boxes, this approach treats them as stateless reducers over an event log.

### The Agentic Loop: Natural Language to Code Entity Space

The following diagram bridges the gap between user intent and the underlying code structures that manage state and execution.

**Agent Loop Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space (User/LLM)"
        NL1["User: 'Deploy the backend'"]
        NL2["LLM: 'I need to list tags first'"]
        NL3["Human: 'Approved'"]
    end
    
    subgraph "Code Entity Space (System)"
        CE1["Thread.events: Event[]"]
        CE2["determine_next_step()"]
        CE3["execute_step()"]
        CE4["ThreadStore.save()"]
        CE5["thread_to_prompt()"]
    end
    
    NL1 --> CE1
    CE1 --> CE5
    CE5 --> CE2
    CE2 --> CE3
    CE3 --> CE1
    NL2 --> CE1
    NL3 --> CE1
    CE1 --> CE4
```
Sources: [content/factor-03-own-your-context-window.md:122-140](), [content/factor-02-own-your-prompts.md:36-66]()

## The 12 Factors (+1)

### Foundation Factors: Core Mechanics
These factors define how the LLM interacts with your application logic.

*   **[Factor 1: Natural Language to Tool Calls](#3.1)**: The foundational interface where unstructured intent is converted into structured `ToolCall` events.
*   **[Factor 2: Own your prompts](#3.2)**: Avoid "black box" frameworks. Treat prompts as first-class code using tools like BAML to maintain full control over the tokens sent to the model. [content/factor-02-own-your-prompts.md:5-33]()
*   **[Factor 3: Own your context window](#3.3)**: Move beyond standard message arrays. Use custom serialization (like XML or YAML) via `thread_to_prompt()` to maximize token efficiency and model attention. [content/factor-03-own-your-context-window.md:35-74]()
*   **[Factor 4: Tools are structured outputs](#3.4)**: Define tools as the return type of your LLM function (e.g., a Union of schemas) rather than side-effecting SDK registrations. [content/factor-02-own-your-prompts.md:73-75]()

### State & Control Factors: Lifecycle Management
These factors govern how an agent persists and moves through a workflow.

*   **[Factor 5: Unify execution state and business state](#3.5)**: Use a single `Thread` event log as the source of truth for both what the agent is doing and the data it has gathered.
*   **[Factor 6: Launch/Pause/Resume with simple APIs](#3.6)**: Agents should be able to stop execution (e.g., waiting for a human) and resume exactly where they left off by reloading the `Thread` from a `ThreadStore`.
*   **[Factor 7: Contact humans with tool calls](#3.7)**: Treat humans as high-latency tools. Use `ask_human` or `request_approval` as structured tool outputs that trigger a pause in the loop.
*   **[Factor 8: Own your control flow](#3.8)**: You should own the `while` loop. Don't let a framework hide the logic of when an agent retries, pauses, or terminates.

### Reliability Factors: Production Readiness
Techniques to ensure the agent remains robust under failure and scale.

*   **[Factor 9: Compact Errors into Context Window](#3.9)**: When tools fail, catch exceptions and feed a compact version back into the `Thread` as an `Error` event so the LLM can self-heal. [content/factor-03-own-your-context-window.md:197-199]()
*   **[Factor 10: Small, Focused Agents](#3.10)**: Limit agents to 3-20 steps. For complex tasks, chain multiple "Micro-Agents" together in a deterministic DAG.
*   **[Factor 11: Trigger from anywhere](#3.11)**: Decouple the agent logic from the entry point (Slack, API, Cron) so the same stateless logic can handle any trigger.
*   **[Factor 12: Make your agent a stateless reducer](#3.12)**: The agent should be a pure function: `f(events) -> next_action`. This makes testing, replaying, and debugging deterministic. [content/factor-12-stateless-reducer.md:10-11]()

### Appendix
*   **[Factor 13: Pre-fetch Context](#3.13)**: Optimization to reduce round-trips by injecting likely-needed data into the initial prompt before the LLM even asks for it.

## System Architecture

The 12-factor approach transforms the agent from a "black box" into a transparent data pipeline.

**Stateless Reducer Architecture**
```mermaid
graph TD
    subgraph "External Triggers"
        T1["Slack Webhook"]
        T2["Cron Job"]
        T3["REST API"]
    end

    T1 & T2 & T3 --> Load["ThreadStore.load(id)"]
    
    subgraph "The Stateless Agent (The Reducer)"
        Load --> Ser["serialize_for_llm(thread)"]
        Ser --> LLM["LLM: determine_next_step()"]
        LLM --> Exec["execute_step(tool_call)"]
    end

    Exec --> Save["ThreadStore.save(updated_thread)"]
    Save --> Response["Return/Wait"]
```
Sources: [content/factor-12-stateless-reducer.md:7-10](), [content/factor-03-own-your-context-window.md:131-140]()

## Benefits of the 12-Factor Approach

1.  **Observability**: Since every action is an event in the `Thread`, you have a perfect audit log of why an agent made a decision.
2.  **Resilience**: By owning the control flow and error handling, you prevent infinite loops and context window overflows.
3.  **Human-in-the-Loop**: Native support for pausing and resuming allows for safe, governed deployments and actions.
4.  **No Framework Lock-in**: By focusing on the underlying patterns (Stateless Reducers, Unified State), you can swap LLM providers or libraries without rewriting your business logic.

The 12-factor methodology enables engineers to build sophisticated AI capabilities that meet the reliability standards of production software.

---

# Page: Factor 1: Natural Language to Tool Calls

# Factor 1: Natural Language to Tool Calls

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/factor-01-natural-language-to-tool-calls.md](content/factor-01-natural-language-to-tool-calls.md)
- [content/factor-02-own-your-prompts.md](content/factor-02-own-your-prompts.md)
- [content/factor-03-own-your-context-window.md](content/factor-03-own-your-context-window.md)
- [content/factor-04-tools-are-structured-outputs.md](content/factor-04-tools-are-structured-outputs.md)
- [content/factor-05-unify-execution-state.md](content/factor-05-unify-execution-state.md)
- [content/factor-06-launch-pause-resume.md](content/factor-06-launch-pause-resume.md)
- [content/factor-07-contact-humans-with-tools.md](content/factor-07-contact-humans-with-tools.md)
- [content/factor-08-own-your-control-flow.md](content/factor-08-own-your-control-flow.md)
- [content/factor-09-compact-errors.md](content/factor-09-compact-errors.md)
- [content/factor-1-natural-language-to-tool-calls.md](content/factor-1-natural-language-to-tool-calls.md)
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



## Purpose and Scope

Factor 1 establishes the foundational pattern for converting unstructured natural language inputs into structured, machine-readable tool invocations. This factor covers the translation mechanism from human intent expressed in natural language to deterministic code execution through structured JSON outputs.

The 12-factor approach treats the LLM as a stateless function that maps a history of events (the `Thread`) to a specific "next step" object. This object represents the agent's intent, whether it is to call a local function, request human intervention, or signal completion.

## Core Translation Pattern

The fundamental operation of Factor 1 involves taking natural language expressions of intent and converting them into structured data. This creates a bridge between the probabilistic nature of LLM outputs and the deterministic requirements of software systems.

### Natural Language to Structured Output Flow

```mermaid
graph TD
    A["Natural Language Input"] --> B["LLM Processing"]
    B --> C["Structured JSON Output"]
    C --> D["Deterministic Code Execution"]
    D --> E["API/Tool Invocation"]
    
    subgraph "Input Examples"
        F["'Can you deploy the backend?'"]
        G["'List the latest git tags'"]
    end
    
    subgraph "Structured Outputs"
        I["DeployBackend object"]
        J["ListGitTags object"]
    end
    
    subgraph "Code Execution"
        L["deployment_service.deploy()"]
        M["git.list_tags()"]
    end
    
    F --> A
    G --> A
    
    C --> I
    C --> J
    
    I --> L
    J --> M
```

Sources: [content/factor-03-own-your-context-window.md:46-67](), [content/factor-03-own-your-context-window.md:146-180]()

## Implementation Architecture

### Agent Processing Loop

The implementation follows a pattern where the entire history of a conversation is serialized into a prompt. The LLM then returns a union type representing the next action.

```mermaid
graph TD
    A["thread_to_prompt(thread)"] --> B["determine_next_step()"]
    B --> C["nextStep object"]
    C --> D{"Switch on nextStep.intent"}
    
    D -->|"deploy_backend"| E["deploy_backend()"]
    D -->|"list_git_tags"| F["list_git_tags()"]
    D -->|"request_more_information"| G["request_human_input()"]
    D -->|"done_for_now"| H["Terminate Loop"]
    
    E --> I["Append Event to Thread"]
    F --> I
    G --> I
    
    I --> A
    
    subgraph "Data Structures"
        J["class Thread"]
        K["class Event"]
        L["type Literal"]
    end
```

Sources: [content/factor-03-own-your-context-window.md:122-140](), [content/factor-03-own-your-context-window.md:215-223]()

### Structured Output Definitions

The system defines the available "intents" as a union of structured classes. In BAML, this is represented as a function return type.

| Intent / Class Name | Purpose | Key Fields |
|------------|---------|------------|
| `ListGitTags` | Retrieve version history | `intent` |
| `DeployBackend` | Trigger deployment | `intent`, `tag`, `environment` |
| `RequestMoreInformation` | Ask user for missing data | `intent`, `question` |
| `DoneForNow` | Signal task completion | `intent` |

Sources: [content/factor-02-own-your-prompts.md:36-36](), [content/factor-03-own-your-context-window.md:122-130](), [content/factor-03-own-your-context-window.md:191-204]()

## Code Entity Mapping

### BAML to Implementation Bridge

The codebase uses [BAML](https://github.com/boundaryml/baml) to define the schema of the tool calls. This ensures that the LLM output matches the internal TypeScript or Python types exactly.

```mermaid
graph LR
    subgraph "BAML (Prompt/Schema Space)"
        A["function DetermineNextStep"]
        B["union DoneForNow | ListGitTags | DeployBackend"]
    end
    
    subgraph "Application Code (Execution Space)"
        C["thread_to_prompt()"]
        D["determine_next_step()"]
        E["event_to_prompt()"]
    end
    
    subgraph "State Management"
        F["class Thread"]
        G["class Event"]
    end
    
    C --> A
    A --> B
    D --> C
    F --> G
    G --> E
    E --> C
```

Sources: [content/factor-02-own-your-prompts.md:35-67](), [content/factor-03-own-your-context-window.md:122-140]()

## Contextual Translation

Factor 1 relies heavily on the "Thread" as the source of truth. Instead of standard message roles (User/Assistant/System), 12-factor agents often pack the entire history into a single structured prompt to maximize the LLM's understanding of the sequence of events.

### Example Context Transformation

When a user asks "Can you deploy the latest backend?", the system performs the following transformation:

1.  **Input**: User message in Slack.
2.  **Serialization**: `thread_to_prompt(thread)` wraps the message in XML-like tags (e.g., `<slack_message>`).
3.  **Inference**: `determine_next_step()` is called with the serialized string.
4.  **Output**: The LLM returns a structured object, such as `{ "intent": "list_git_tags" }`.

Sources: [content/factor-03-own-your-context-window.md:86-112](), [content/factor-03-own-your-context-window.md:138-140](), [content/factor-03-own-your-context-window.md:146-166]()

## Benefits of Structured Tool Calls

-   **Deterministic Routing**: By forcing the LLM to choose from a predefined union of types, the application developer maintains full control over what code can actually be executed.
-   **Type Safety**: Using BAML or Pydantic ensures that if the LLM attempts to call a tool with missing arguments, the validation layer catches it before execution.
-   **Observability**: Every tool call is an `Event` in the `Thread`, making it easy to replay or debug the agent's decision-making process.

Sources: [content/factor-02-own-your-prompts.md:77-87](), [content/factor-03-own-your-context-window.md:122-130]()

---

# Page: Factor 2: Own your prompts

# Factor 2: Own your prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/factor-01-natural-language-to-tool-calls.md](content/factor-01-natural-language-to-tool-calls.md)
- [content/factor-02-own-your-prompts.md](content/factor-02-own-your-prompts.md)
- [content/factor-03-own-your-context-window.md](content/factor-03-own-your-context-window.md)
- [content/factor-04-tools-are-structured-outputs.md](content/factor-04-tools-are-structured-outputs.md)
- [content/factor-05-unify-execution-state.md](content/factor-05-unify-execution-state.md)
- [content/factor-06-launch-pause-resume.md](content/factor-06-launch-pause-resume.md)
- [content/factor-07-contact-humans-with-tools.md](content/factor-07-contact-humans-with-tools.md)
- [content/factor-08-own-your-control-flow.md](content/factor-08-own-your-control-flow.md)
- [content/factor-09-compact-errors.md](content/factor-09-compact-errors.md)
- [content/factor-1-natural-language-to-tool-calls.md](content/factor-1-natural-language-to-tool-calls.md)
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



## Purpose and Scope

This document explains the second factor of the 12-Factor Agents methodology: maintaining direct control over prompts sent to language models rather than relying on hidden framework abstractions. This factor emphasizes treating prompts as first-class code that can be explicitly defined, tested, and versioned.

Directly owning your prompts ensures that the interface between your application logic and the LLM remains transparent and tunable.

Sources: [content/factor-02-own-your-prompts.md:3-5](), [content/factor-02-own-your-prompts.md:85-87]()

## The Problem: Black Box Frameworks

Many agent frameworks provide a "black box" approach where the developer provides high-level goals, and the framework generates the underlying prompt logic internally.

**Data Flow in Black Box Frameworks:**
```mermaid
flowchart TD
    AppCode["Application Code"] --> BBAgent["Black Box Agent Framework"]
    subgraph FrameworkInternal ["Framework Internal (Hidden)"]
        BBAgent --> HiddenPrompt["Hidden Prompt Engineering"]
        HiddenPrompt --> Template["Internal Template Logic"]
    end
    Template --> LLM["Language Model"]
    LLM --> BBAgent
    BBAgent --> AppCode
```

A typical implementation in such frameworks might look like this:
[content/factor-02-own-your-prompts.md:15-29]()

```python
agent = Agent(
  role="...",
  goal="...",
  personality="...",
  tools=[tool1, tool2, tool3]
)

task = Task(
  instructions="...",
  expected_output=OutputModel
)

result = agent.run(task)
```

While useful for prototyping, this approach makes it difficult to tune specific tokens or reverse-engineer exactly what is being sent to the model [content/factor-02-own-your-prompts.md:31-32]().

Sources: [content/factor-02-own-your-prompts.md:13-32]()

## The Solution: Own Your Prompts

Instead of delegating prompt engineering to a framework, treat prompts as first-class code. This is often achieved using tools like **BAML** (Boundary Markup Language) which allow for type-safe, schema-driven prompting.

**Data Flow with Owned Prompts:**
```mermaid
flowchart TD
    AppCode["Application Code"] --> PromptFunc["DetermineNextStep Function"]
    subgraph PromptEntity ["Explicit Prompt Definition"]
        PromptFunc --> ExplicitPrompt["BAML Prompt Template"]
        ContextData["Thread Data"] --> ExplicitPrompt
    end
    ExplicitPrompt --> LLM["Language Model"]
    LLM --> StructuredOutput["Structured Tool Call Output"]
    StructuredOutput --> AppCode
    VersionControl["Version Control"] --> ExplicitPrompt
    Testing["Testing/Evals"] --> ExplicitPrompt
```

By using a structured approach, the prompt becomes a clear function mapping inputs to specific allowed outputs.

Sources: [content/factor-02-own-your-prompts.md:33-35](), [content/factor-02-own-your-prompts.md:69-70]()

## Bridging Natural Language to Code

The `DetermineNextStep` function serves as the bridge between "Natural Language Space" (the conversation history) and "Code Entity Space" (the structured tools).

**Natural Language to Code Entity Mapping:**
```mermaid
flowchart LR
    subgraph NLSpace ["Natural Language Space"]
        Thread["thread: string (Event History)"]
        Instructions["System Instructions"]
    end

    NLSpace --- PromptFunc["DetermineNextStep()"]

    subgraph CodeSpace ["Code Entity Space"]
        PromptFunc --- DoneForNow["class DoneForNow"]
        PromptFunc --- ListGitTags["class ListGitTags"]
        PromptFunc --- DeployBackend["class DeployBackend"]
        PromptFunc --- DeployFrontend["class DeployFrontend"]
        PromptFunc --- RequestMoreInfo["class RequestMoreInformation"]
    end
```

The function signature explicitly defines the union of possible return types, ensuring the LLM only attempts to call valid tools:
[content/factor-02-own-your-prompts.md:36-36]()

```rust
function DetermineNextStep(thread: string) -> DoneForNow | ListGitTags | DeployBackend | DeployFrontend | RequestMoreInformation
```

Sources: [content/factor-02-own-your-prompts.md:36-36](), [content/factor-02-own-your-prompts.md:73-75]()

## Implementation Example: BAML Prompting

The following example shows how a prompt is defined using BAML. It explicitly manages roles and injects the conversation thread:

[content/factor-02-own-your-prompts.md:36-66]()

```rust
function DetermineNextStep(thread: string) -> DoneForNow | ListGitTags | DeployBackend | DeployFrontend | RequestMoreInformation {
  prompt #"
    {{ _.role("system") }}
    
    You are a helpful assistant that manages deployments for frontend and backend systems.
    ...
    Before deploying any system, you should check:
    - The deployment environment (staging vs production)
    - The correct tag/version to deploy
    
    {{ _.role("user") }}

    {{ thread }}
    
    What should the next step be?
  "#
}
```

This implementation allows the developer to see exactly how the `thread` (the state of the agent) is presented to the LLM.

Sources: [content/factor-02-own-your-prompts.md:36-67]()

## Key Benefits of Owned Prompts

| Benefit | Description |
| :--- | :--- |
| **Full Control** | Write exactly the instructions your agent needs, no black box abstractions [content/factor-02-own-your-prompts.md:79]() |
| **Testing and Evals** | Build tests and evals for prompts just like standard code [content/factor-02-own-your-prompts.md:80]() |
| **Iteration** | Quickly modify prompts based on real-world performance [content/factor-02-own-your-prompts.md:81]() |
| **Transparency** | Know exactly what instructions your agent is working with [content/factor-02-own-your-prompts.md:82]() |
| **Role Hacking** | Take advantage of APIs that support nonstandard usage of user/assistant roles (e.g., "model gaslighting") [content/factor-02-own-your-prompts.md:83]() |

Sources: [content/factor-02-own-your-prompts.md:77-84]()

## Integration with Context Engineering

Owning your prompts is the first step toward **Factor 3: Own your context window**. Once you control the prompt template, you can decide exactly how to serialize the conversation history.

For example, instead of standard message arrays, you can use custom XML-style tags within your owned prompt:
[content/factor-03-own-your-context-window.md:131-140]()

```python
def event_to_prompt(event: Event) -> str:
    return f"<{event.type}>\n{event.data}\n</{event.type}>"

def thread_to_prompt(thread: Thread) -> str:
    return '\n\n'.join(event_to_prompt(event) for event in thread.events)
```

This custom string is then passed directly into the `thread` variable of the `DetermineNextStep` function [content/factor-03-own-your-context-window.md:215-215]().

Sources: [content/factor-03-own-your-context-window.md:73-112](), [content/factor-03-own-your-context-window.md:131-140]()

## Conclusion

Owning your prompts provides the flexibility required for production-grade agents. By treating prompts as first-class code and avoiding framework abstractions, developers can optimize for token efficiency, accuracy, and maintainability.

Sources: [content/factor-02-own-your-prompts.md:85-89]()

---

# Page: Factor 3: Own your context window

# Factor 3: Own your context window

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/factor-01-natural-language-to-tool-calls.md](content/factor-01-natural-language-to-tool-calls.md)
- [content/factor-02-own-your-prompts.md](content/factor-02-own-your-prompts.md)
- [content/factor-03-own-your-context-window.md](content/factor-03-own-your-context-window.md)
- [content/factor-04-tools-are-structured-outputs.md](content/factor-04-tools-are-structured-outputs.md)
- [content/factor-05-unify-execution-state.md](content/factor-05-unify-execution-state.md)
- [content/factor-06-launch-pause-resume.md](content/factor-06-launch-pause-resume.md)
- [content/factor-07-contact-humans-with-tools.md](content/factor-07-contact-humans-with-tools.md)
- [content/factor-08-own-your-control-flow.md](content/factor-08-own-your-control-flow.md)
- [content/factor-09-compact-errors.md](content/factor-09-compact-errors.md)
- [content/factor-1-natural-language-to-tool-calls.md](content/factor-1-natural-language-to-tool-calls.md)
- [content/factor-12-stateless-reducer.md](content/factor-12-stateless-reducer.md)
- [content/factor-2-own-your-prompts.md](content/factor-2-own-your-prompts.md)
- [content/factor-3-own-your-context-window.md](content/factor-3-own-your-context-window.md)
- [content/factor-4-tools-are-structured-outputs.md](content/factor-4-tools-are-structured-outputs.md)
- [content/factor-5-unify-execution-state.md](content/factor-5-unify-execution-state.md)
- [content/factor-6-launch-pause-resume.md](content/factor-6-launch-pause-resume.md)
- [content/factor-7-contact-humans-with-tools.md](content/factor-7-contact-humans-with-tools.md)
- [content/factor-8-own-your-control-flow.md](content/factor-8-own-your-control-flow.md)
- [content/factor-9-compact-errors.md](content/factor-9-compact-errors.md)
- [img/130-own-your-context-building.png](img/130-own-your-context-building.png)

</details>



## Purpose and Scope

This document covers the principles and implementation patterns for taking direct control over how context is structured and passed to LLMs in 12-factor agents. Factor 3 focuses on optimizing the context window for maximum effectiveness rather than relying on standard message-based formats. By managing token budgeting, pruning, and serialization formats (like JSON vs XML), developers can ensure predictable and efficient agent behavior.

For information about controlling the specific prompts and instructions within the context, see [Factor 2: Own your prompts [content/factor-02-own-your-prompts.md:3-85]](). For details on managing context across multiple agent interactions, see [Factor 5: Unify execution state and business state [content/factor-05-unify-execution-state.md:1]]().

## Core Concept: Context Engineering

At any given point in an agent's execution, the input to an LLM is fundamentally: "here's what's happened so far, what's the next step?" [content/factor-03-own-your-context-window.md:7-8](). LLMs are stateless functions that transform inputs into outputs, making context engineering the primary lever for improving agent performance [content/factor-03-own-your-context-window.md:12]().

Context engineering encompasses multiple components:

| Component | Description |
|-----------|-------------|
| **Prompts & Instructions** | The core prompt and behavioral instructions [content/factor-03-own-your-context-window.md:16]() |
| **External Data** | Retrieved documents, RAG results, API responses [content/factor-03-own-your-context-window.md:17]() |
| **Execution History** | Past tool calls, results, and state transitions [content/factor-03-own-your-context-window.md:18]() |
| **Memory** | Events from related conversations or workflows [content/factor-03-own-your-context-window.md:19]() |
| **Output Structure** | Instructions for structured data formatting [content/factor-03-own-your-context-window.md:20]() |

**Context Engineering vs LLM Selection**
```mermaid
graph TB
    NL["Natural Language Input<br/>'Deploy the backend'"]
    
    subgraph "Context_Engineering_Space"
        Prompt["System Prompt<br/>Instructions"]
        History["Thread History<br/>Past Events"]
        Tools["Tool Definitions<br/>Available Actions"]
        Format["Output Format<br/>Structured Schema"]
    end
    
    subgraph "LLM_Processing"
        LLM["LLM Function<br/>stateless transformation"]
        Output["Structured Output<br/>tool calls or actions"]
    end
    
    NL --> Prompt
    NL --> History
    NL --> Tools
    NL --> Format
    
    Prompt --> LLM
    History --> LLM
    Tools --> LLM
    Format --> LLM
    
    LLM --> Output
```
Sources: [content/factor-03-own-your-context-window.md:12-21]()

## Standard vs Custom Context Formats

Most LLM clients use a standard message-based format with `system`, `user`, `assistant`, and `tool` roles [content/factor-03-own-your-context-window.md:37-42](). While functional, these formats may not provide optimal token efficiency or attention patterns for specialized use cases.

### Standard Message Format

The conventional approach structures context as an array of role-based messages [content/factor-03-own-your-context-window.md:40-67]():

```json
[
  {
    "role": "system",
    "content": "You are a helpful assistant..."
  },
  {
    "role": "user", 
    "content": "Can you deploy the backend?"
  },
  {
    "role": "assistant",
    "content": null,
    "tool_calls": [{"id": "1", "name": "list_git_tags", "arguments": "{}"}]
  },
  {
    "role": "tool",
    "name": "list_git_tags",
    "content": "{\"tags\": [...]}",
    "tool_call_id": "1"
  }
]
```

### Custom Context Format

Alternative approaches pack the entire history into optimized structures within a single message to maximize token and attention efficiency [content/factor-03-own-your-context-window.md:69-73](). For example, using XML-style tags to delimit events [content/factor-03-own-your-context-window.md:83-112]():

```yaml
[
  {
    "role": "system",
    "content": "You are a helpful assistant..."
  },
  {
    "role": "user",
    "content": |
      Here's everything that happened so far:
      
      <slack_message>
        From: @alex
        Text: Can you deploy the backend?
      </slack_message>
      
      <list_git_tags_result>
        tags:
          - name: "v1.2.3"
            commit: "abc123" 
      </list_git_tags_result>
      
      what's the next step?
  }
]
```
Sources: [content/factor-03-own-your-context-window.md:37-112]()

## Thread and Event Architecture

The core data structures for managing context are the `Thread` and `Event` classes. These capture the complete history of an agent's execution as a sequence of discrete occurrences [content/factor-03-own-your-context-window.md:122-130]().

### Thread/Event Data Model

**Thread and Event Code Entities**
```mermaid
graph TB
    subgraph "Code_Entity_Space"
        Thread["class Thread<br/>events: List[Event]"]
        Event["class Event<br/>type: Literal<br/>data: structured"]
    end
    
    subgraph "Transformation_Logic"
        ToPrompt["event_to_prompt(event)<br/>Event -> XML string"]
        ThreadPrompt["thread_to_prompt(thread)<br/>Thread -> full context"]
    end
    
    subgraph "Execution_Interface"
        DetermineStep["determine_next_step(prompt)<br/>context -> NextStep"]
        NextStep["NextStep (JSON)<br/>structured action"]
    end
    
    Thread --> Event
    Event --> ToPrompt
    Thread --> ThreadPrompt
    ThreadPrompt --> DetermineStep
    DetermineStep --> NextStep
```

The implementation uses strongly-typed event structures to represent both intent and results [content/factor-03-own-your-context-window.md:122-130]():

```python
class Thread:
  events: List[Event]

class Event:
  # Represents both tool calls and their results
  type: Literal["list_git_tags", "list_git_tags_result", "error", ...]
  data: Union[ListGitTags, ListGitTagsResult, str]
```

### Context Transformation Functions

Transformation functions like `thread_to_prompt` convert structured execution history into an LLM-consumable string. This allows for specific serialization choices, such as YAML for data density and XML tags for structural clarity [content/factor-03-own-your-context-window.md:131-140]().

```python
def event_to_prompt(event: Event) -> str:
    # Convert structured data to YAML and wrap in XML tags
    data = event.data if isinstance(event.data, str) \
           else stringifyToYaml(event.data)

    return f"<{event.type}>\n{data}\n</{event.type}>"

def thread_to_prompt(thread: Thread) -> str:
  # Join all events into a single context string
  return '\n\n'.join(event_to_prompt(event) for event in thread.events)
```
Sources: [content/factor-03-own-your-context-window.md:122-140]()

## Context Format Examples

### Deployment Workflow Context

As an agent progresses, the `Thread` accumulates events, and the resulting prompt grows.

**After Error and Recovery:**
The context window explicitly includes errors, allowing the LLM to see the failure and the subsequent human intervention [content/factor-03-own-your-context-window.md:191-210]().

```xml
<deploy_backend>
    intent: "deploy_backend"
    tag: "v1.2.3"
    environment: "production"
</deploy_backend>

<error>
    error running deploy_backend: Failed to connect to deployment service
</error>

<request_more_information>
    intent: "request_more_information_from_human"
    question: "I had trouble connecting... can you check on the status?"
</request_more_information>

<human_response>
    data:
      response: "I'm not sure, check the latest workflow"
</human_response>
```

**Agent Processing Flow**
```mermaid
graph LR
    subgraph "Context_Building"
        Events["Thread.events<br/>structured history"]
        Transform["thread_to_prompt()<br/>events -> XML context"]
        Context["Context Window<br/>XML formatted"]
    end
    
    subgraph "LLM_Inference"
        LLM["determine_next_step()<br/>BAML/LLM call"]
        Action["NextStep (JSON)<br/>get_workflow_status"]
    end
    
    Events --> Transform
    Transform --> Context
    Context --> LLM
    LLM --> Action
```
Sources: [content/factor-03-own-your-context-window.md:183-223]()

## Benefits and Implementation Considerations

### Key Benefits

| Benefit | Description |
|---------|-------------|
| **Information Density** | YAML/XML often uses fewer tokens than JSON for the same data [content/factor-03-own-your-context-window.md:69-71]() |
| **Error Handling** | Compact error events enable self-healing without saturating the window [content/factor-03-own-your-context-window.md:197-199]() |
| **Flexibility** | Ability to try non-standard usage of user/assistant roles (e.g., model gaslighting) [content/factor-02-own-your-prompts.md:83-84]() |
| **Transparency** | Knowing exactly what tokens are sent to the model [content/factor-02-own-your-prompts.md:82]() |

### Implementation Patterns

1.  **Token Budgeting**: Monitor the size of `thread_to_prompt(thread)` and implement pruning or compaction if it exceeds model limits.
2.  **Information Density**: Prefer YAML over JSON inside XML tags for better readability and token efficiency [content/factor-03-own-your-context-window.md:131-135]().
3.  **Stateless Reducer**: Treat the agent as a pure function that takes the `Thread` (context) and produces the next action [content/factor-12-stateless-reducer.md:3-11]().

**Context Management Integration**
```mermaid
graph TB
    subgraph "12-Factor_Integration"
        F2["Factor 2<br/>Own Prompts"]
        F3["Factor 3<br/>Own Context"]
        F4["Factor 4<br/>Structured Outputs"]
        F5["Factor 5<br/>Unified State"]
    end
    
    subgraph "Context_Assembly"
        Prompt["System Prompt<br/>(BAML Template)"]
        History["Thread History<br/>(thread_to_prompt)"]
        Tools["Tool Schemas<br/>(BAML Function)"]
    end
    
    F2 --> Prompt
    F3 --> History
    F4 --> Tools
    F5 --> History
    
    Prompt --> Context["Final LLM Payload"]
    History --> Context
    Tools --> Context
```
Sources: [content/factor-03-own-your-context-window.md:12-33](), [content/factor-02-own-your-prompts.md:33-67](), [content/factor-12-stateless-reducer.md:10]()

---

# Page: Factor 4: Tools are structured outputs

# Factor 4: Tools are structured outputs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/factor-1-natural-language-to-tool-calls.md](content/factor-1-natural-language-to-tool-calls.md)
- [content/factor-12-stateless-reducer.md](content/factor-12-stateless-reducer.md)
- [content/factor-2-own-your-prompts.md](content/factor-2-own-your-prompts.md)
- [content/factor-3-own-your-context-window.md](content/factor-3-own-your-context-window.md)
- [content/factor-4-tools-are-structured-outputs.md](content/factor-4-tools-are-structured-outputs.md)
- [content/factor-5-unify-execution-state.md](content/factor-5-unify-execution-state.md)
- [content/factor-6-launch-pause-resume.md](content/factor-6-launch-pause-resume.md)
- [content/factor-7-contact-humans-with-tools.md](content/factor-7-contact-humans-with-tools.md)
- [content/factor-8-own-your-control-flow.md](content/factor-8-own-your-control-flow.md)
- [content/factor-9-compact-errors.md](content/factor-9-compact-errors.md)
- [img/140-tools-are-just-structured-outputs.png](img/140-tools-are-just-structured-outputs.png)

</details>



This document defines the 12-Factor approach to tool integration: treating tools as structured, machine-readable JSON outputs from LLMs rather than opaque, framework-registered SDK functions. This decoupling enables flexible execution mapping, where the LLM's "intent" is separated from the code's "implementation."

For information about converting natural language to these calls, see [Factor 1: Natural Language to Tool Calls](3.1). For details on managing the context that informs tool selection, see [Factor 3: Own your context window](3.3).

## Core Principle

In many agent frameworks, tools are "registered" as Python or TypeScript functions that the framework calls automatically. Factor 4 rejects this hidden abstraction. Instead, tools are defined as **Structured Outputs** (usually via BAML or JSON schema). The LLM's job is solely to produce a valid JSON object representing an **Intent**. The application code then "reduces" this intent into an action.

## Structured Output to Code Execution Pattern

The fundamental pattern consists of three steps:

1.  **LLM Decision**: The model outputs structured JSON (an "Intent") describing an intended action.
2.  **Code Dispatch**: Deterministic application logic (the "Agent Loop") interprets the JSON and executes the corresponding function.
3.  **Result Integration**: Execution results are captured as `tool_response` events and appended to the `Thread`.

### From Intent to Execution

The following diagram bridges the **Natural Language Space** (LLM reasoning) to the **Code Entity Space** (specific functions and classes).

```mermaid
graph TD
    subgraph "Natural Language Space (LLM)"
        A["User: 'Deploy the backend'"] --> B["BAML: DetermineNextStep"]
        B --> C["JSON Output: { 'intent': 'deploy_backend', 'tag': 'v1.0' }"]
    end

    subgraph "Code Entity Space (Application)"
        C --> D["Agent Loop (execute_step)"]
        D --> E{ "Match Intent" }
        E -- "deploy_backend" --> F["deploy_backend_fn(tag)"]
        E -- "search_issues" --> G["search_issues_fn(query)"]
        
        F --> H["Thread.add_event()"]
        G --> H
    end

    subgraph "Execution Results"
        H --> I["Event: tool_response"]
        I --> J["Updated Thread Context"]
    end
```
*Bridging LLM Intent to Deterministic Function Execution*

Sources: [content/factor-04-tools-are-structured-outputs.md:1-2]() (Note: This file is a pointer to the main content), [content/factor-01-natural-language-to-tool-calls.md:1-2](), [content/factor-08-own-your-control-flow.md:3-18]()

## Tool Definition Patterns

Tools are defined as structured data classes (or BAML types) with explicit `intent` fields. This allows the LLM to choose between multiple tools or a "terminal" state (like `done_for_now`).

```mermaid
classDiagram
    class ToolIntent {
        <<interface>>
        +string intent
    }
    
    class CreateIssue {
        +string intent = "create_issue"
        +string title
        +string body
    }
    
    class SearchIssues {
        +string intent = "search_issues"
        +string query
    }
    
    class DoneForNow {
        +string intent = "done_for_now"
        +string message
    }
    
    ToolIntent <|-- CreateIssue
    ToolIntent <|-- SearchIssues
    ToolIntent <|-- DoneForNow
```
*Class Hierarchy for Structured Tool Intents*

Sources: [content/factor-04-tools-are-structured-outputs.md:1-2](), [content/factor-12-stateless-reducer.md:3-11]()

## Implementation Architecture: The Reducer Pattern

By treating tools as structured outputs, the agent becomes a **Stateless Reducer**. It takes the current `Thread` (history of events) and "reduces" it to the next `Event`.

```mermaid
graph LR
    subgraph "Stateless Reducer (Factor 12)"
        State["Thread (Event Log)"] --> Reducer["LLM + Dispatcher"]
        Reducer --> NextEvent["New Event (Tool Call/Response)"]
    end
    
    NextEvent --> DB[("ThreadStore")]
    DB --> State
```
*The Agent as a Stateless Reducer*

Sources: [content/factor-12-stateless-reducer.md:3-11](), [content/factor-05-unify-execution-state.md:1-2]()

## JSON Mode vs. Function Calling

While many providers offer "Function Calling" APIs, the 12-Factor approach prefers treating these as a subset of **Structured Outputs**.

| Feature | Framework "Tool" | 12-Factor "Structured Output" |
| :--- | :--- | :--- |
| **Visibility** | Hidden inside framework | Explicit in code/BAML |
| **Validation** | Framework-dependent | Type-safe (BAML/Pydantic) |
| **Execution** | Automatic/Implicit | Explicit `switch` or `match` statement |
| **Human-in-the-loop** | Difficult to intercept | Simple (Tool Call is just an event) |

Sources: [content/factor-04-tools-are-structured-outputs.md:1-2](), [content/factor-02-own-your-prompts.md:1-2]()

## Integration Benefits

### 1. Unified Execution and Business State
Because tool calls and responses are just events in a log, the execution state (what the LLM decided) and business state (the result of the API call) are unified. This enables **Factor 5: Unify execution state and business state**.

### 2. Async and Human-in-the-Loop
When a tool is just a structured output, the application can decide *not* to execute it immediately. It can save the "Intent" to a database, wait for a human to approve it via a webhook, and then resume. This is the foundation for **Factor 6: Launch/Pause/Resume**.

### 3. Compact Error Handling
If a tool execution fails, the error is caught by the application and appended to the `Thread` as a `tool_response` containing error details. This allows the LLM to see the failure in its context window and attempt a "self-healing" retry (see **Factor 9: Compact Errors into Context Window**).

```mermaid
sequenceDiagram
    participant LLM
    participant App as App Dispatcher
    participant API as External Tool/API
    
    LLM->>App: { "intent": "search", "query": "..." }
    App->>API: call_search_api()
    API-->>App: 500 Internal Server Error
    App->>App: format_error_compactly()
    App->>LLM: Tool Response: "Error: Service unavailable. Try again?"
    LLM->>App: { "intent": "search", "query": "..." } (Retry)
```
*Error Recovery Flow using Structured Outputs*

Sources: [content/factor-09-compact-errors.md:1-2](), [content/factor-08-own-your-control-flow.md:1-2]()

## Implementation Flexibility

The structured output pattern provides maximum flexibility for experimenting with different LLM interfaces and prompt strategies while maintaining consistent application logic.

Key implementation considerations:
- **Schema Evolution**: Easy to add new tool types without changing core dispatch logic.
- **Prompt Engineering**: Can optimize prompts for better intent classification without touching business logic.
- **Model Switching**: Different LLMs can generate the same structured outputs.

Sources: [content/factor-04-tools-are-structured-outputs.md:1-2](), [content/factor-02-own-your-prompts.md:1-2]()

---

# Page: Factor 5: Unify execution state and business state

# Factor 5: Unify execution state and business state

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/factor-1-natural-language-to-tool-calls.md](content/factor-1-natural-language-to-tool-calls.md)
- [content/factor-12-stateless-reducer.md](content/factor-12-stateless-reducer.md)
- [content/factor-2-own-your-prompts.md](content/factor-2-own-your-prompts.md)
- [content/factor-3-own-your-context-window.md](content/factor-3-own-your-context-window.md)
- [content/factor-4-tools-are-structured-outputs.md](content/factor-4-tools-are-structured-outputs.md)
- [content/factor-5-unify-execution-state.md](content/factor-5-unify-execution-state.md)
- [content/factor-6-launch-pause-resume.md](content/factor-6-launch-pause-resume.md)
- [content/factor-7-contact-humans-with-tools.md](content/factor-7-contact-humans-with-tools.md)
- [content/factor-8-own-your-control-flow.md](content/factor-8-own-your-control-flow.md)
- [content/factor-9-compact-errors.md](content/factor-9-compact-errors.md)
- [img/150-all-state-in-context-window.png](img/150-all-state-in-context-window.png)
- [img/155-unify-state-animation.gif](img/155-unify-state-animation.gif)

</details>



## Purpose and Scope

This document explains how to unify execution state and business state in 12-factor agents, creating a single source of truth for both agent progress tracking and domain-specific workflow data. This approach simplifies state management by eliminating the need for separate tracking systems for agent execution metadata versus actual business workflow information. By treating the agent as a stateless reducer (Factor 12), the system can derive its current status entirely from the historical event log.

## Core Concept

Traditional agent systems often maintain separate tracking for:
- **Execution state**: Current step, next step, waiting status, retry counts, error states.
- **Business state**: Domain-specific workflow progress, tool call results, user interactions, external API responses.

Factor 5 advocates for unifying these into a single event-driven state model—the `Thread`—where execution state is inferred from the business state history. This enables the **Launch/Pause/Resume** capabilities (Factor 6) because the entire context needed to continue is contained within the serialized event log.

## Unified State Architecture

The following diagram bridges the conceptual "Natural Language Space" (the conversation) with the "Code Entity Space" (the `Thread` and `Event` classes).

### Diagram: Unified State Mapping
```mermaid
graph TD
    subgraph "Natural Language Space (User Perspective)"
        NL_REQ["'Deploy the latest version'"]
        NL_PROG["'Listing tags...'"]
        NL_ERR["'Error: Permission Denied'"]
        NL_WAIT["'Waiting for approval'"]
    end

    subgraph "Code Entity Space (Thread/Event Model)"
        T["Thread (thread.ts)"]
        E1["Event: user_input"]
        E2["Event: tool_call (list_git_tags)"]
        E3["Event: tool_response (error)"]
        E4["Event: call_human (approval)"]
        
        T --> E1
        T --> E2
        T --> E3
        T --> E4
    end

    NL_REQ -.-> E1
    NL_PROG -.-> E2
    NL_ERR -.-> E3
    NL_WAIT -.-> E4

    subgraph "Execution Logic"
        LOOP["Agent Loop (index.ts)"]
        DET["determine_next_step (baml_client)"]
        REDUCE["thread_to_prompt (prompt_utils.ts)"]
    end

    T --> REDUCE
    REDUCE --> DET
    DET --> LOOP
```
Sources: [content/factor-05-unify-execution-state.md:1-41](), [content/factor-12-stateless-reducer.md:3-12]()

## Thread and Event Implementation

The core implementation relies on a `Thread` structure that acts as a ledger. Every interaction, whether it is a tool execution, a human response, or an LLM decision, is appended as an `Event`.

| Component | Code Entity | Purpose |
|-----------|-------------|---------|
| **Thread** | `Thread` class | The root container for the entire execution history. |
| **Event Log** | `thread.events` | An array of `Event` objects representing the timeline. |
| **Tool Call** | `tool_call` | Records the intent to execute a business logic function. |
| **Tool Result** | `tool_response` | Records the outcome (success/error) of a business logic function. |
| **Human State** | `human_response` | Captures asynchronous business state injected by a person. |

By unifying these, the agent doesn't need a `status` column in a database (e.g., `status='WAITING'`). Instead, it checks if the last event in the `Thread` is a `call_human` without a corresponding `human_response`.

Sources: [content/factor-05-unify-execution-state.md:26-39](), [img/155-unify-state-animation.gif:1-10]()

## State Derivation Patterns

In a 12-factor agent, the "Execution State" is a derivative of the "Business State". The system uses a "foldl" (reduce) pattern to determine what to do next.

### Diagram: The Stateless Reducer Pattern
```mermaid
graph LR
    subgraph "Event Log (Business State)"
        E1["User: 'Deploy'"]
        E2["Tool: 'check_perms'"]
        E3["Result: 'Success'"]
    end

    subgraph "Reducer (Execution Logic)"
        F["thread_to_prompt()"]
        LLM["LLM (Next Step)"]
    end

    subgraph "Action"
        NEXT["Tool: 'run_deploy'"]
    end

    E1 --> F
    E2 --> F
    E3 --> F
    F --> LLM
    LLM --> NEXT
```
Sources: [content/factor-12-stateless-reducer.md:3-10](), [content/factor-08-own-your-control-flow.md:28-69]()

## State Persistence and Recovery

Because state is unified in the `Thread`, persistence becomes a trivial serialization task. This is the foundation for **Factor 6: Launch/Pause/Resume**.

| Operation | Implementation Detail | Code Reference |
|-----------|-----------------------|----------------|
| **Pause** | The loop terminates because a tool requires human intervention. The `Thread` is saved to the `ThreadStore`. | [content/factor-06-launch-pause-resume.md:23-24]() |
| **Resume** | A webhook (e.g., from HumanLayer) triggers a reload of the `Thread`. The loop restarts from the beginning of `determine_next_step`. | [content/factor-07-contact-humans-with-tools.md:53-66]() |
| **Self-Healing** | If a tool returns an error, it is appended as a `tool_response`. The LLM sees this in the unified state and attempts a fix. | [content/factor-09-compact-errors.md:1-2]() |

Sources: [content/factor-05-unify-execution-state.md:32-39](), [content/factor-06-launch-pause-resume.md:23-24]()

## Benefits of Unified State

1.  **Durable Execution**: Since the execution state is just the event log, the agent can crash, the server can restart, or the process can be migrated, and the agent resumes exactly where it left off by re-processing the `Thread`.
2.  **Auditability**: The "Business State" (what happened in the real world) and "Execution State" (why the agent did it) are interleaved in the same log.
3.  **Simplified Debugging**: To reproduce a bug, a developer only needs the JSON serialization of the `Thread`. Feeding this into the `determine_next_step` function will deterministically recreate the agent's decision-making process.
4.  **Context Management**: By owning the serialization of this unified state (Factor 3), developers can prune old events or compact errors to fit within the LLM's context window without losing the "Business" progress.

Sources: [content/factor-05-unify-execution-state.md:30-39](), [content/factor-03-own-your-context-window.md:122-140]()

---

# Page: Factor 6: Launch/Pause/Resume with simple APIs

# Factor 6: Launch/Pause/Resume with simple APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/factor-1-natural-language-to-tool-calls.md](content/factor-1-natural-language-to-tool-calls.md)
- [content/factor-12-stateless-reducer.md](content/factor-12-stateless-reducer.md)
- [content/factor-2-own-your-prompts.md](content/factor-2-own-your-prompts.md)
- [content/factor-3-own-your-context-window.md](content/factor-3-own-your-context-window.md)
- [content/factor-4-tools-are-structured-outputs.md](content/factor-4-tools-are-structured-outputs.md)
- [content/factor-5-unify-execution-state.md](content/factor-5-unify-execution-state.md)
- [content/factor-6-launch-pause-resume.md](content/factor-6-launch-pause-resume.md)
- [content/factor-7-contact-humans-with-tools.md](content/factor-7-contact-humans-with-tools.md)
- [content/factor-8-own-your-control-flow.md](content/factor-8-own-your-control-flow.md)
- [content/factor-9-compact-errors.md](content/factor-9-compact-errors.md)
- [img/150-unify-state.png](img/150-unify-state.png)
- [img/160-pause-resume-with-simple-apis.png](img/160-pause-resume-with-simple-apis.png)
- [img/165-pause-resume-animation.gif](img/165-pause-resume-animation.gif)

</details>



This document covers the design and implementation of simple, standardized APIs for managing agent lifecycle: launching agents, pausing execution when needed, and resuming from where agents left off. This factor enables agents to handle long-running operations, human interactions, and external integrations while maintaining clean separation between execution control and business logic.

For information about state management patterns that enable resumption, see [Factor 5: Unify execution state and business state](#3.5). For control flow patterns that determine when to pause, see [Factor 8: Own your control flow](#3.8). For human interaction patterns that commonly trigger pauses, see [Factor 7: Contact humans with tool calls](#3.7).

## Core Agent Lifecycle Operations

Agents require standardized lifecycle management similar to any other program or service. The fundamental operations are launch, pause, and resume, with clear APIs for each stage.

### Agent Lifecycle Flow

The lifecycle transitions between active execution and persisted dormancy, managed by the state of the `Thread`.

![Pause/Resume Animation](https://github.com/humanlayer/12-factor-agents/blob/main/img/165-pause-resume-animation.gif)

```mermaid
stateDiagram-v2
    [*] --> Launched: "POST /thread (UserInput)"
    Launched --> Running: "Agent Loop (determine_next_step)"
    Running --> Paused: "break loop (Wait for Human/Tool)"
    Paused --> Running: "POST /thread/:id/response (Webhook)"
    Running --> Completed: "done_for_now / final_answer"
    Paused --> Completed: "Timeout / External Cancel"
    Completed --> [*]
    
    Running --> Running: "Synchronous Tool Execution"
    Paused --> Paused: "Idle in ThreadStore"
```

Sources: [content/factor-06-launch-pause-resume.md:1-2]()

### Launch API Pattern

The launch operation initializes a new agent instance. In the 12-factor model, this is typically a `POST` request that creates a new `Thread` and starts the first iteration of the agentic loop.

```mermaid
graph LR
    Client["Client/Trigger"] --> LaunchAPI["POST /thread"]
    LaunchAPI --> ThreadCreation["new Thread()"]
    ThreadCreation --> StateStore["ThreadStore.save(thread)"]
    StateStore --> AgentLoop["while(true) { run_loop }"]
    AgentLoop --> Response["{ thread_id, status: 'running' }"]
    Response --> Client
```

Key characteristics of the launch API:
- Accept initial natural language input (e.g., `user_query`).
- Generate a unique `thread_id`.
- Initialize the `Event` log with the first `user_input` event.
- Return the ID immediately or after the first turn.

Sources: [content/factor-06-launch-pause-resume.md:1-2](), [content/factor-08-own-your-control-flow.md:27-45]()

### Pause Operation Patterns

Agents pause execution by breaking out of the `while` loop and persisting the current state to a `ThreadStore`. This occurs when the agent determines it cannot proceed without external input (e.g., a human approval or a long-running async tool).

```mermaid
graph TD
    AgentLoop["Agent Loop (Factor 8)"] --> NextStep["determine_next_step()"]
    NextStep --> Evaluate{"Evaluate Intent"}
    Evaluate -->|"Sync Tool"| Execute["execute_tool() & continue"]
    Evaluate -->|"Async/Human Tool"| SaveState["thread.add_event(tool_call)"]
    SaveState --> PersistState["ThreadStore.save(thread)"]
    PersistState --> BreakLoop["return (Break Loop)"]
    Execute --> NextStep
    BreakLoop --> ExternalTrigger["Wait for Webhook/User"]
```

Sources: [content/factor-08-own-your-control-flow.md:27-69]()

## State Persistence for Resumption

Effective pause/resume requires the agent's complete state to be captured. The `Thread` class acts as a stateless reducer (Factor 12), allowing it to be re-inflated from an event log.

### Thread State Structure

The `Thread` stores all events needed to rebuild the LLM context window.

| Field | Type | Description |
|-------|------|-------------|
| `thread_id` | `string` | Unique identifier for the conversation. |
| `events` | `Event[]` | Chronological log of `user_input`, `tool_call`, `tool_response`. |
| `metadata` | `Record` | Business state (e.g., `user_id`, `org_id`). |

Sources: [content/factor-05-unify-execution-state.md:1-2](), [content/factor-12-stateless-reducer.md:3-12]()

### Resume API Implementation

Resumption is triggered by an external event (like a human clicking "Approve" in Slack). The API handler loads the `Thread`, appends the new information, and restarts the loop.

```mermaid
graph LR
    Webhook["POST /thread/:id/response"] --> Load["ThreadStore.load(id)"]
    Load --> Append["thread.add_event(human_response)"]
    Append --> Restart["AgentLoop.run(thread)"]
    Restart --> Reducer["thread_to_prompt(thread)"]
    Reducer --> LLM["LLM.generate()"]
```

Sources: [content/factor-07-contact-humans-with-tools.md:1-2]()

## Webhook Integration Architecture

External systems communicate back to the agent via webhooks. This decouples the agent's execution from the platform where the human resides (Slack, Email, SMS).

### Webhook to Agent Resume Flow

```mermaid
sequenceDiagram
    participant Human as "Human (Slack/UI)"
    participant WH as "Express Server (Webhook)"
    participant TS as "ThreadStore (SQLite/Postgres)"
    participant AL as "Agent Loop"
    
    Human->>WH: Clicks 'Approve'
    WH->>TS: load_thread(thread_id)
    TS-->>WH: Thread Object
    WH->>WH: thread.add_event(HumanResponse)
    WH->>AL: run_agent_loop(thread)
    AL->>AL: determine_next_step()
    AL-->>Human: "Action Completed" (via Tool)
```

Sources: [content/factor-07-contact-humans-with-tools.md:1-2](), [content/factor-08-own-your-control-flow.md:47-69]()

## Critical Pause Points: Tool Approval

The most common use for Pause/Resume is the "Human-in-the-Loop" (HITL) pattern for sensitive tool calls.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Intent["'I want to delete the database'"]
    end

    subgraph "Code Entity Space"
        DNS["determine_next_step()"]
        TC["ToolCall: delete_db"]
        Check["requires_approval(tool)"]
        Pause["ThreadStore.save()"]
        Resume["POST /webhook"]
    end

    Intent --> DNS
    DNS --> TC
    TC --> Check
    Check -->|Yes| Pause
    Pause -.->|External Delay| Resume
    Resume --> DNS
```

Sources: [content/factor-08-own-your-control-flow.md:73-84](), [content/factor-06-launch-pause-resume.md:1-2]()

## API Design Patterns

### Standard Agent Management Endpoints

| Operation | Method | Endpoint | Purpose |
|-----------|--------|----------|---------|
| **Launch** | `POST` | `/thread` | Starts a new agent conversation. |
| **Status** | `GET` | `/thread/:id` | Returns the current event log. |
| **Resume** | `POST` | `/thread/:id/response` | Injects an external response and resumes the loop. |

### Resume API Integration (Webhook Example)

When a human responds to a `contact_human` tool call, the payload sent to the resume endpoint typically looks like this:

```json
{
  "thread_id": "thread_123", 
  "event_type": "human_response",
  "data": {
    "output": "Approved. Please proceed with the deployment.",
    "metadata": { "user": "ops-manager" }
  }
}
```

Sources: [content/factor-07-contact-humans-with-tools.md:1-2]()

## Benefits of Simple Lifecycle APIs

1.  **Stateless Scalability**: The server doesn't need to keep a process running while waiting for a human. The state is in the DB.
2.  **Durability**: If the server restarts while an agent is "Running," the next `Resume` call simply re-inflates the state from the last successful event.
3.  **Observability**: Because every pause saves state, you can inspect exactly what the agent was thinking before it asked for help.
4.  **Multi-Channel**: The same `Launch` API can be triggered by a Cron job, a Slack message, or a UI button.

Sources: [content/factor-06-launch-pause-resume.md:1-2](), [content/factor-12-stateless-reducer.md:3-12]()

---

# Page: Factor 7: Contact humans with tool calls

# Factor 7: Contact humans with tool calls

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/factor-1-natural-language-to-tool-calls.md](content/factor-1-natural-language-to-tool-calls.md)
- [content/factor-12-stateless-reducer.md](content/factor-12-stateless-reducer.md)
- [content/factor-2-own-your-prompts.md](content/factor-2-own-your-prompts.md)
- [content/factor-3-own-your-context-window.md](content/factor-3-own-your-context-window.md)
- [content/factor-4-tools-are-structured-outputs.md](content/factor-4-tools-are-structured-outputs.md)
- [content/factor-5-unify-execution-state.md](content/factor-5-unify-execution-state.md)
- [content/factor-6-launch-pause-resume.md](content/factor-6-launch-pause-resume.md)
- [content/factor-7-contact-humans-with-tools.md](content/factor-7-contact-humans-with-tools.md)
- [content/factor-8-own-your-control-flow.md](content/factor-8-own-your-control-flow.md)
- [content/factor-9-compact-errors.md](content/factor-9-compact-errors.md)
- [img/170-contact-humans-with-tools.png](img/170-contact-humans-with-tools.png)
- [img/175-outer-loop-agents.png](img/175-outer-loop-agents.png)
- [img/180-control-flow.png](img/180-control-flow.png)
- [img/220-context-engineering.png](img/220-context-engineering.png)

</details>



This document covers the seventh factor of the 12-Factor Agents methodology: treating human interaction as structured tool calls rather than special-case handling. This factor enables durable, resumable workflows where agents can pause execution to gather human input and resume from where they left off using the same interface they use for software tools.

## Core Principle

Rather than treating human interaction as a special case that breaks the agent loop, Factor 7 treats human communication as another type of structured tool call. This approach eliminates the "high-stakes token" choice—where an LLM must decide at the first token whether to return plaintext to a user or a JSON tool call to the system—by having the LLM always output structured JSON with explicit intent declarations, including intents to contact a human.

## The High-Stakes Token Problem

LLM APIs traditionally force a fundamental choice with the first token: return plaintext content (for the user) or structured data (for a tool). This creates uncertainty in agent execution flow and makes it difficult to maintain a consistent state machine.

**High-Stakes Token Choice**
```mermaid
graph TD
    A["LLM Processing"] --> B{"First Token Choice"}
    B -->|"the"| C["[Natural Language Space]<br/>Plaintext Response"]
    B -->|"{"| D["[Code Entity Space]<br/>Structured Tool Call"]
    C --> E["Direct User Response"]
    D --> F["Agent Action"]
    
    G["Example: 'the weather in tokyo'"] --> C
    H["Example: 'fetch_weather'"] --> D
```

Sources: [content/factor-07-contact-humans-with-tools.md:5-16]()

## Human Interaction as Tool Calls

By defining human interaction as a structured tool (e.g., `contact_human` or `ask_human`), agents maintain a consistent execution pattern. The agent doesn't "talk" to the human; it "calls a tool" that results in a human being notified.

**RequestHumanInput Tool Structure**
```mermaid
graph LR
    A["[Code Entity Space]<br/>RequestHumanInput"] --> B["intent: 'request_human_input'"]
    A --> C["question: string"]
    A --> D["context: string"] 
    A --> E["options: Options"]
    
    E --> F["urgency: 'low'|'medium'|'high'"]
    E --> G["format: 'free_text'|'yes_no'|'multiple_choice'"]
    E --> H["choices: List[str]"]
```

Sources: [content/factor-07-contact-humans-with-tools.md:22-35]()

## Implementation Pattern: The Agent Loop

The implementation follows the standard agent loop pattern (Factor 8) but includes a specialized terminal state for human interaction tools that pause execution and wait for an external trigger (Factor 6).

**Agent Loop with Human Interaction**
```mermaid
graph TD
    subgraph "Agentic Loop (Factor 2.1)"
        A["determine_next_step()"] --> B{"nextStep.intent"}
    end

    subgraph "Human Interaction Branch"
        B -->|"request_human_input"| C["ThreadStore.save(thread)"]
        C --> D["HumanLayer.notify_human()"]
        D --> E["BREAK LOOP<br/>(Wait for Webhook)"]
    end
    
    subgraph "Standard Tool Branch"
        B -->|"other_tool"| F["execute_step()"]
        F --> G["CONTINUE LOOP"]
    end
    
    subgraph "Resume Flow (Factor 3.6)"
        H["POST /webhook"] --> I["ThreadStore.load(id)"]
        I --> J["thread.events.push(human_response)"]
        J --> K["Resume Loop"]
    end
    
    E -.-> H
```

Sources: [content/factor-07-contact-humans-with-tools.md:36-46](), [content/factor-06-launch-pause-resume.md:1-10]()

## Webhook Resume Pattern

When humans respond through external channels like Slack or Email, the system uses webhooks to inject the response back into the `Thread` event log. This triggers a re-evaluation of the `determine_next_step` function.

| Code Entity | Role in Factor 7 |
| :--- | :--- |
| `Thread` | Holds the `Event` log including `human_response`. |
| `ThreadStore` | Persists the agent state while waiting for the human. |
| `determine_next_step` | BAML function that decides to call the human interaction tool. |
| `HumanLayer SDK` | Handles the asynchronous delivery to Slack/Email. |

Sources: [content/factor-07-contact-humans-with-tools.md:48-67](), [content/factor-05-unify-execution-state.md:1-15]()

## Context Window Integration

Human interactions are serialized into the context window just like any other tool call and response. This maintains a complete audit trail and allows the LLM to understand the history of its requests to the human.

**Context Serialization Example**
```mermaid
graph TD
    subgraph "Thread Event Log (Factor 5)"
        E1["[Event] user_input: 'Deploy v1.2'"]
        E2["[Event] tool_call: 'request_human_approval'"]
        E3["[Event] human_response: 'Approved'"]
        E4["[Event] tool_call: 'execute_deploy'"]
    end

    subgraph "LLM Context Window (Factor 3)"
        C1["<user_input>Deploy v1.2</user_input>"]
        C2["<tool_call intent='request_human_approval'>...</tool_call>"]
        C3["<human_response>Approved</human_response>"]
    end

    E1 --> C1
    E2 --> C2
    E3 --> C3
```

Sources: [content/factor-07-contact-humans-with-tools.md:71-113](), [content/factor-03-own-your-context-window.md:1-10]()

## Inner vs Outer Loop Agents

Factor 7 enables "outer loop" agent workflows where the agent initiates the interaction.

*   **Inner Loop (Traditional):** Human -> Agent -> Human. The human is the driver.
*   **Outer Loop (Factor 7):** Agent -> Human -> Agent. The agent is the driver, treating the human as an asynchronous resource for edge cases or approvals.

**Loop Comparison**
```mermaid
graph LR
    subgraph "Inner Loop (ChatGPT Style)"
        H1["Human"] -- "Prompt" --> A1["Agent"]
        A1 -- "Response" --> H1
    end
    
    subgraph "Outer Loop (Factor 7)"
        Trigger["Cron / Webhook"] --> A2["Agent"]
        A2 -- "Tool Call: ask_human" --> H2["Human"]
        H2 -- "Webhook Response" --> A2
    end
```

Sources: [content/factor-07-contact-humans-with-tools.md:118-125]()

## Key Benefits

1.  **Clear Instructions**: Structured tools allow more specific communication patterns (e.g., providing a list of choices) rather than open-ended chat.
2.  **Durable Workflows**: Agents can wait days for a human response without consuming compute resources or losing state.
3.  **Auditability**: Every interaction is a discrete event in the `Thread` log, making it easy to see why an agent paused and what the human decided.
4.  **Multi-channel**: The same `ask_human` tool call can be routed to Slack, SMS, or a custom UI without changing the agent logic.

Sources: [content/factor-07-contact-humans-with-tools.md:115-122](), [content/factor-11-trigger-from-anywhere.md:1-5]()

---

# Page: Factor 8: Own your control flow

# Factor 8: Own your control flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/factor-01-natural-language-to-tool-calls.md](content/factor-01-natural-language-to-tool-calls.md)
- [content/factor-02-own-your-prompts.md](content/factor-02-own-your-prompts.md)
- [content/factor-03-own-your-context-window.md](content/factor-03-own-your-context-window.md)
- [content/factor-04-tools-are-structured-outputs.md](content/factor-04-tools-are-structured-outputs.md)
- [content/factor-05-unify-execution-state.md](content/factor-05-unify-execution-state.md)
- [content/factor-06-launch-pause-resume.md](content/factor-06-launch-pause-resume.md)
- [content/factor-07-contact-humans-with-tools.md](content/factor-07-contact-humans-with-tools.md)
- [content/factor-08-own-your-control-flow.md](content/factor-08-own-your-control-flow.md)
- [content/factor-09-compact-errors.md](content/factor-09-compact-errors.md)
- [content/factor-1-natural-language-to-tool-calls.md](content/factor-1-natural-language-to-tool-calls.md)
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



## Purpose and Scope

Factor 8 addresses the explicit management of agent decision-making and execution paths. Instead of relying on "black-box" framework abstractions that hide the inner workings of the agentic loop, developers should maintain direct control over the `while-loop`, retry logic, and branching paths. This ensures that every transition—from tool selection to execution to human intervention—is observable and customizable.

This factor emphasizes that the developer, not a library, should define how the agent handles different intents, when it should pause for human input, and how it recovers from errors.

## The Agentic Control Loop

The core of a 12-factor agent is a visible loop that orchestrates the transition between "Natural Language Space" (LLM reasoning) and "Code Entity Space" (tool execution).

### Control Flow Logic Diagram

This diagram bridges the gap between the conceptual loop and the specific code entities used to manage it.

```mermaid
graph TD
    subgraph "Natural Language Space (LLM)"
        A["BAML: DetermineNextStep()"]
    end

    subgraph "Code Entity Space (Application Logic)"
        B["while (true) loop"]
        C["handle_next_step()"]
        D{"Match Intent"}
        E["execute_tool()"]
        F["contact_human()"]
        G["Thread.events.push()"]
    end

    B --> A
    A -- "Returns Intent" --> C
    C --> D
    D -- "Low Risk / Sync" --> E
    D -- "High Risk / Async" --> F
    E --> G
    F --> G
    G -- "continue" --> B
    G -- "break / pause" --> H["Exit Loop"]
```

Sources: [content/factor-02-own-your-prompts.md:36-67](), [content/factor-03-own-your-context-window.md:122-140]()

## Implementation: The Reducer Pattern

By owning the control flow, you treat the agent as a stateless reducer (Factor 12). The loop's job is to take the current `Thread` history, determine the next action, execute it, and update the history.

### Tool Execution Flow

The following sequence demonstrates how the application logic (the "Owner") manages the flow between the LLM and external tools.

```mermaid
sequenceDiagram
    participant Owner as "Agent Loop (while true)"
    participant LLM as "BAML: DetermineNextStep"
    participant State as "Thread (Event Log)"
    participant Tool as "External Tool / API"

    Note over Owner: Start Iteration
    Owner->>State: get_events()
    State-->>Owner: List[Event]
    Owner->>LLM: thread_to_prompt(events)
    LLM-->>Owner: NextStep (e.g., ListGitTags)
    
    Owner->>State: push(ToolCallEvent)
    
    rect rgb(240, 240, 240)
    Note over Owner: Custom Control Flow Logic
    Owner->>Tool: execute(ListGitTags)
    Tool-->>Owner: Result Data
    end

    Owner->>State: push(ToolResultEvent)
    Note over Owner: Continue Loop
```

Sources: [content/factor-03-own-your-context-window.md:122-140](), [content/factor-03-own-your-context-window.md:215-224]()

## Branching Logic and Human-in-the-Loop

Owning the control flow is critical when an agent needs to "break" the loop to wait for a human. Instead of the framework managing the wait state, the developer explicitly handles the `break` and `save` operations.

| Scenario | Control Flow Action | State Change |
| :--- | :--- | :--- |
| **Simple Tool** | Execute immediately and `continue` | Append `tool_result` to `Thread` |
| **Sensitive Action** | `break` loop and notify human | Append `human_approval_required` |
| **Ambiguous Intent** | `break` loop and ask question | Append `request_more_information` |
| **Task Complete** | `break` loop and return result | Append `done_for_now` |

### Code Entity Mapping

| Concept | Code Entity / Function | File Reference |
| :--- | :--- | :--- |
| **State Container** | `class Thread` | [content/factor-03-own-your-context-window.md:122-123]() |
| **History Item** | `class Event` | [content/factor-03-own-your-context-window.md:125-130]() |
| **Context Prep** | `thread_to_prompt()` | [content/factor-03-own-your-context-window.md:138-140]() |
| **Decision Point** | `determine_next_step()` | [content/factor-03-own-your-context-window.md:215-215]() |

Sources: [content/factor-03-own-your-context-window.md:122-140](), [content/factor-02-own-your-prompts.md:73-75]()

## Why Avoid Framework Abstractions?

Traditional agent frameworks often provide a `result = agent.run(task)` method [content/factor-02-own-your-prompts.md:15-29](). While convenient, this "black box" approach makes it difficult to:

1.  **Inject Custom Retries:** Implementing exponential backoff for specific tool failures.
2.  **Modify Context Mid-Stream:** Pruning or summarizing the `Thread` history if it grows too large (Factor 3) [content/factor-03-own-your-context-window.md:69-72]().
3.  **Handle Partial Failures:** If a tool fails, the developer can choose to catch the error, simplify it, and feed it back to the LLM (Factor 9) [content/factor-03-own-your-context-window.md:197-200]().
4.  **Auditability:** Logging every transition in the loop to a database for debugging or compliance.

By writing the loop explicitly, the developer ensures that the agent's behavior is predictable and that the "Natural Language Space" is always grounded in the "Code Entity Space" managed by the application.

Sources: [content/factor-02-own-your-prompts.md:5-32](), [content/factor-03-own-your-context-window.md:12-21]()

---

# Page: Factor 9: Compact Errors into Context Window

# Factor 9: Compact Errors into Context Window

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/factor-1-natural-language-to-tool-calls.md](content/factor-1-natural-language-to-tool-calls.md)
- [content/factor-12-stateless-reducer.md](content/factor-12-stateless-reducer.md)
- [content/factor-2-own-your-prompts.md](content/factor-2-own-your-prompts.md)
- [content/factor-3-own-your-context-window.md](content/factor-3-own-your-context-window.md)
- [content/factor-4-tools-are-structured-outputs.md](content/factor-4-tools-are-structured-outputs.md)
- [content/factor-5-unify-execution-state.md](content/factor-5-unify-execution-state.md)
- [content/factor-6-launch-pause-resume.md](content/factor-6-launch-pause-resume.md)
- [content/factor-7-contact-humans-with-tools.md](content/factor-7-contact-humans-with-tools.md)
- [content/factor-8-own-your-control-flow.md](content/factor-8-own-your-control-flow.md)
- [content/factor-9-compact-errors.md](content/factor-9-compact-errors.md)
- [img/190-factor-9-errors-static.png](img/190-factor-9-errors-static.png)
- [img/195-factor-9-errors.gif](img/195-factor-9-errors.gif)

</details>



## Purpose and Scope

Factor 9 focuses on efficient error reporting and recovery within the strict token constraints of an LLM's context window. Instead of failing silently or providing verbose, token-heavy stack traces, 12-Factor Agents catch exceptions, strip away non-essential debugging information, and inject compact "error events" back into the `Thread` history. This enables "self-healing" behavior where the LLM can analyze the failure and attempt a corrected tool call in the next iteration of the agentic loop.

## Self-Healing Agent Pattern

The core mechanism of self-healing involves treating a tool execution failure not as a program termination, but as a state transition. When a tool call fails, the error is formatted into a concise string and appended to the `events` list.

```mermaid
graph TD
    subgraph "Agentic Loop (Factor 8)"
        A["determine_next_step()"] --> B["Tool Intent"]
        B --> C["execute_step()"]
    end

    subgraph "Error Handling (Factor 9)"
        C --> D{"Try/Except Block"}
        D -->|"Success"| E["Result Event"]
        D -->|"Exception"| F["format_error()"]
        F --> G["Error Event"]
    end

    G --> H{"Consecutive Error Count"}
    H -->|"< Threshold"| A
    H -->|">= Threshold"| I["Escalate to Human (Factor 7)"]
    E --> A
```
**Figure 1: Error Recovery and Self-Healing Flow**

Sources: [content/factor-09-compact-errors.md:11-29](), [content/factor-08-own-your-control-flow.md:27-69]()

## Implementation: The Try-Catch Wrapper

In a 12-Factor Agent, the `while` loop responsible for execution must wrap tool calls in a way that captures the error and feeds it back to the `Thread`. This prevents the "black box" failure mode common in traditional frameworks.

| Code Entity | Role in Error Handling |
|:---|:---|
| `Thread.events` | The append-only log where `ErrorEvent` is stored. [content/factor-03-own-your-context-window.md:122-140]() |
| `format_error()` | Utility to strip stack traces and return only the message/type. [content/factor-09-compact-errors.md:79-83]() |
| `consecutive_errors` | A counter in the execution state to prevent infinite loops. [content/factor-09-compact-errors.md:33-62]() |

### Data Flow: Natural Language to Error State
This diagram shows how a code exception is transformed into a natural language context that the LLM can understand.

```mermaid
sequenceDiagram
    participant LLM as "LLM (determine_next_step)"
    participant Loop as "Agent Loop (execute_step)"
    participant Tool as "External Tool/API"
    participant Thread as "Thread Event Log"

    LLM->>Loop: "Call add_to_calendar(date='invalid')"
    Loop->>Tool: invoke("invalid")
    Tool-->>Loop: raise ValueError("Invalid Date Format")
    Note over Loop: Factor 9: Catch & Compact
    Loop->>Thread: append(Event(type="error", content="ValueError: Invalid Date Format"))
    Thread-->>LLM: "History: ... [Error] ValueError: Invalid Date Format"
    LLM->>Loop: "Call add_to_calendar(date='2025-05-20')"
```
**Figure 2: Transforming Code Exceptions to LLM Context**

Sources: [content/factor-09-compact-errors.md:11-29](), [content/factor-01-natural-language-to-tool-calls.md:1-2]()

## Consecutive Error Management

To prevent the agent from "spinning" (repeatedly making the same failing tool call), the loop tracks `consecutive_errors`. If the agent fails $N$ times in a row (typically 3), the loop breaks and escalates to a human.

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Running: "start_agent()"
    
    state Running {
        direction TB
        Execute --> CheckError: "Exception caught"
        CheckError --> IncrementCount: "consecutive_errors++"
        IncrementCount --> Retry: "count < 3"
        Retry --> Execute
        IncrementCount --> Escalate: "count >= 3"
        
        Execute --> ResetCount: "Success"
        ResetCount --> Execute: "consecutive_errors = 0"
    }

    Escalate --> HumanIntervention: "Factor 7: contact_human"
```
**Figure 3: Consecutive Error State Machine**

Sources: [content/factor-09-compact-errors.md:33-62](), [content/factor-07-contact-humans-with-tools.md:29-46]()

## Context Window Optimization

A standard Python or Node.js stack trace can easily consume 500-1000 tokens. Including this in the context window is inefficient and often confuses the LLM with irrelevant internal library paths.

### Compaction Strategies
1.  **Strip Stack Traces:** Only provide the Exception class name and the message.
2.  **Truncate Tool Output:** If a tool returns a massive error (e.g., a 404 HTML page), truncate it to the first 200 characters.
3.  **Event Pruning:** (Factor 3) If multiple errors occur, only the most recent error might be kept in the prompt, while the older ones are moved to summary or removed.

```mermaid
graph LR
    subgraph "Raw Error Space"
        R["Raw Exception + Stack Trace (1024 tokens)"]
    end

    subgraph "Compact Context Space"
        C["ErrorEvent: 'DatabaseTimeout: Connection refused' (15 tokens)"]
    end

    R -- "format_error()" --> C
    C -- "serializeForLLM()" --> P["LLM Prompt"]
```
**Figure 4: Token Optimization via Error Compaction**

Sources: [content/factor-09-compact-errors.md:79-83](), [content/factor-03-own-your-context-window.md:228-234]()

## Integration with Factor 7 (Human-in-the-Loop)

When the error threshold is reached, the agent uses the `contact_human` tool. The compact error message is passed as context to the human, ensuring they know exactly why the agent stopped.

```typescript
// Conceptual implementation of Factor 9 escalation
try {
  const result = await executeTool(intent);
  consecutiveErrors = 0; // Reset on success
} catch (e) {
  const compactError = format_error(e);
  thread.appendEvent({ type: "error", message: compactError });
  consecutiveErrors++;

  if (consecutiveErrors >= 3) {
    return await contact_human({
      reason: `Tool failed 3 times: ${compactError}`,
      thread_id: thread.id
    });
  }
}
```

Sources: [content/factor-09-compact-errors.md:62-63](), [content/factor-07-contact-humans-with-tools.md:29-46](), [content/factor-06-launch-pause-resume.md:1-2]()

---

# Page: Factor 10: Small, Focused Agents

# Factor 10: Small, Focused Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [content/appendix-13-pre-fetch.md](content/appendix-13-pre-fetch.md)
- [content/brief-history-of-software.md](content/brief-history-of-software.md)
- [content/factor-10-small-focused-agents.md](content/factor-10-small-focused-agents.md)
- [content/factor-11-trigger-from-anywhere.md](content/factor-11-trigger-from-anywhere.md)
- [img/1a5-agent-scope-grow.gif](img/1a5-agent-scope-grow.gif)

</details>



## Purpose and Scope

This document covers the principle of building small, focused agents that perform specific, well-defined tasks rather than monolithic agents attempting to solve complex multi-domain problems. This factor addresses architectural patterns for decomposing agent functionality into manageable, reliable components within larger deterministic systems.

The primary goal is to limit agent scope to 3-20 steps to prevent context saturation and "spinning" (repeatedly attempting failed strategies), ensuring that agents remain high-performing even as conversation history grows.

Sources: [content/factor-10-small-focused-agents.md:1-9](), [content/brief-history-of-software.md:106-115]()

## Core Principle

Small, focused agents operate on the principle that **agents should be just one building block in a larger, mostly deterministic system**. 

The fundamental insight is that as context windows grow longer, LLMs become more likely to lose focus or make errors. By keeping agents focused on specific domains with 3-10 (max 20) steps, we maintain high LLM performance. This approach rejects the "loop until you solve it" pattern in favor of micro-agents integrated into deterministic Directed Acyclic Graphs (DAGs).

| Feature | Monolithic Agent | Small, Focused Agent |
| :--- | :--- | :--- |
| **Context Window** | Large, noisy, prone to saturation | Small, high information density |
| **Step Count** | Unlimited (often >20) | 3 - 20 steps max |
| **Reliability** | Degrades over time | Consistently high |
| **Control Flow** | LLM-driven "black box" | Deterministic code with LLM "sprinkles" |

Sources: [content/factor-10-small-focused-agents.md:9-12](), [content/brief-history-of-software.md:98-110]()

## Micro-Agent Architecture Pattern

The architecture bridges "Natural Language Space" (user intent) to "Code Entity Space" (deterministic functions) by wrapping LLM steps in structured code.

### DeployBot Micro-Agent DAG
This diagram illustrates how a micro-agent (DeployBot) is embedded within a larger deterministic pipeline.

```mermaid
graph TD
    subgraph "Deterministic_System" ["Deterministic Pipeline (Code Space)"]
        A["GitHub_Webhook"] --> B["deploy_to_staging()"]
        B --> C["run_e2e_tests()"]
        C --> D["Hand_to_Agent"]
    end
    
    subgraph "Micro_Agent_Scope" ["Micro-Agent (LLM Space)"]
        D --> E["determine_next_step()"]
        E --> E1["request_human_approval"]
        E1 --> E2["Human_Response_Event"]
        E2 --> E3["deploy_to_prod"]
        E3 --> E4["is_done = true"]
    end

    subgraph "Post_Agent_Deterministic" ["Post-Agent Logic"]
        E4 --> F["notify_slack_success()"]
    end
```

Sources: [content/brief-history-of-software.md:117-149](), [content/factor-10-small-focused-agents.md:13-20]()

## Implementation: The Agentic Loop

The small agent pattern is implemented by a `while` loop that calls a structured LLM function (like `determine_next_step`) and executes the resulting tool call.

### Agent Loop Logic
```mermaid
graph LR
    subgraph "Loop_Execution" ["Agentic Loop (agentLoop.ts)"]
        Start["Thread_Start"] --> Next["determine_next_step()"]
        Next --> Choice{"Intent?"}
        Choice -- "Tool_Call" --> Exec["execute_step()"]
        Exec --> Log["Thread.add_event()"]
        Log --> Next
        Choice -- "done" --> End["Return_Result"]
    end
```

The loop is typically constrained by a maximum number of turns to prevent infinite loops if the LLM fails to reach a "done" state.

Sources: [content/brief-history-of-software.md:55-67](), [content/factor-10-small-focused-agents.md:9-10]()

## Context Engineering and Pre-fetching

To keep agents small and focused, Factor 13 suggests "pre-fetching" context. If you know an agent will likely need specific data (e.g., git tags), inject it into the context immediately rather than making the agent "ask" for it via a tool call. This reduces the number of turns and keeps the context window lean.

### Pre-fetch Data Flow
```mermaid
graph TD
    subgraph "Code_Space" ["Deterministic Preparation"]
        Start["Trigger"] --> Fetch["fetch_git_tags()"]
        Fetch --> Context["Inject tags into Thread"]
    end

    subgraph "LLM_Space" ["Focused LLM Execution"]
        Context --> Prompt["BAML: DetermineNextStep"]
        Prompt --> Decision["deploy_backend_to_prod(tag)"]
    end
```

Sources: [content/appendix-13-pre-fetch.md:1-54](), [content/appendix-13-pre-fetch.md:147-149]()

## Benefits of Focus

1.  **Manageable Context**: Smaller windows mean better "needle in a haystack" performance for the LLM.
2.  **Clear Responsibilities**: Each agent has a narrow BAML schema, reducing the chance of tool confusion.
3.  **Better Reliability**: Prevents the 10-20 turn "big mess" where LLMs lose the original goal.
4.  **Easier Testing**: You can test the `DetermineNextStep` BAML function with specific mock thread histories.

Sources: [content/factor-10-small-focused-agents.md:13-20](), [content/brief-history-of-software.md:100-102]()

## Future-Proofing: What if LLMs get smarter?

As models support longer contexts and better reasoning, the "focused" boundary may expand. However, the engineering rigor of modularity remains. Building with small agents today allows you to slowly expand agent scope as reliability improves, similar to refactoring a large codebase into microservices and then selectively consolidating them.

Sources: [content/factor-10-small-focused-agents.md:21-39]()

---

# Page: Factor 11: Trigger from anywhere

# Factor 11: Trigger from anywhere

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [content/appendix-13-pre-fetch.md](content/appendix-13-pre-fetch.md)
- [content/brief-history-of-software.md](content/brief-history-of-software.md)
- [content/factor-10-small-focused-agents.md](content/factor-10-small-focused-agents.md)
- [content/factor-11-trigger-from-anywhere.md](content/factor-11-trigger-from-anywhere.md)
- [img/170-contact-humans-with-tools.png](img/170-contact-humans-with-tools.png)
- [img/175-outer-loop-agents.png](img/175-outer-loop-agents.png)
- [img/180-control-flow.png](img/180-control-flow.png)
- [img/220-context-engineering.png](img/220-context-engineering.png)

</details>



## Core Principle

Factor 11 establishes that agents should be accessible through diverse communication channels—webhooks, crons, Slack, SMS, or email—by decoupling the agent logic from the specific trigger mechanism. This "meet users where they are" approach ensures that agents function as digital coworkers integrated into existing workflows rather than isolated silos requiring new interfaces.

By treating the initial trigger (a user message, a scheduled cron, or an external webhook) as the first event in a `Thread`, the agent's core logic remains agnostic to the delivery medium.

Sources: [content/factor-11-trigger-from-anywhere.md:3-10](), [content/brief-history-of-software.md:69-71]()

## Natural Language Space to Code Entity Space

The following diagram illustrates how various external triggers map to the core code entities that drive the agentic loop.

### Trigger Mapping Architecture
```mermaid
graph TD
    subgraph "Natural Language Space (Triggers)"
        S1["'Deploy the app' (Slack/SMS)"]
        S2["'Is the database up?' (Email)"]
        S3["Scheduled Health Check (Cron)"]
        S4["GitHub PR Merged (Webhook)"]
    end

    subgraph "Code Entity Space (Implementation)"
        SERVER["Express Server<br/>src/server.ts"]
        CLI["CLI Entrypoint<br/>src/cli.ts"]
        THREAD["Thread Object<br/>Event History"]
        LOOP["agentLoop() / determine_next_step()"]
        STORE["ThreadStore<br/>Persistence"]
    end

    S1 --> SERVER
    S2 --> SERVER
    S4 --> SERVER
    S3 --> LOOP
    
    SERVER --> THREAD
    CLI --> THREAD
    THREAD --> STORE
    THREAD --> LOOP
    LOOP --> BAML["BAML Functions<br/>(Factor 2)"]
```
Sources: [content/factor-11-trigger-from-anywhere.md:7-9](), [content/brief-history-of-software.md:55-67](), [README.md:88-94]()

## Implementation Patterns

### 1. Decoupled Entrypoints
The codebase supports multiple entrypoints that all converge on the same execution logic. Whether initiated via a terminal or a REST API, the state is unified.

| Entrypoint | File Reference | Primary Use Case |
| :--- | :--- | :--- |
| **CLI** | `src/cli.ts` | Local development and direct human testing. |
| **Server** | `src/server.ts` | Production API, Webhook ingestion, and Slack/SMS integration. |
| **Automated** | `agentic loop` | Cron jobs or "Outer Loop" triggers from other services. |

Sources: [README.md:88-94](), [content/factor-11-trigger-from-anywhere.md:14-15]()

### 2. The Outer Loop Pattern
Unlike "Inner Loop" agents that wait for a user to type a message, "Outer Loop" agents are triggered by non-human events. They may run autonomously for 5 to 90 minutes before reaching a critical point that requires human intervention.

```mermaid
sequenceDiagram
    participant System as External System (Cron/Webhook)
    participant Agent as Agent Core (agentLoop)
    participant Human as Human (Email/Slack)
    participant Webhook as Webhook Handler (src/server.ts)

    System->>Agent: Trigger Event (e.g., Outage detected)
    Note over Agent: Agent works autonomously<br/>(Factor 10: Small Focused Steps)
    Agent->>Human: contact_human (Factor 7)
    Note right of Human: Human receives Email/Slack<br/>via HumanLayer
    Human->>Webhook: Human Response (Approve/Reject)
    Webhook->>Agent: resume_thread (Factor 6)
    Agent->>System: Execute Final Action
```
Sources: [content/factor-11-trigger-from-anywhere.md:14-15](), [content/brief-history-of-software.md:118-125]()

## Technical Data Flow

When an agent is triggered from "anywhere," the data must be normalized into a `Thread` event log. This allows the LLM to process the context regardless of origin.

1.  **Ingestion**: An external event (e.g., a POST request to `/thread`) is received by the `Express` server in `src/server.ts`.
2.  **Normalization**: The payload is converted into an initial `user_input` event and appended to a `Thread`.
3.  **Execution**: The `agentLoop` calls `determine_next_step` (a BAML function).
4.  **Asynchronous Response**: If the agent needs to wait (e.g., for a human or a long-running process), it uses **Factor 6 (Launch/Pause/Resume)** to save state to the `ThreadStore`.
5.  **Multi-Channel Output**: The response is sent back through the appropriate channel (Console for CLI, JSON for API, or HumanLayer for Email/Slack).

Sources: [content/brief-history-of-software.md:55-67](), [content/factor-11-trigger-from-anywhere.md:5-9](), [README.md:88-94]()

## Benefits of Universal Triggering

*   **Meet users where they are**: Agents feel like coworkers when they can be reached via Slack or Email.
*   **High Stakes Tools**: By making it easy to loop in humans across channels, agents can safely perform higher-stakes operations like production data updates.
*   **Auditability**: Because every trigger source eventually hits the same `ThreadStore`, there is a single source of truth for all agent actions, regardless of how they started.

Sources: [content/factor-11-trigger-from-anywhere.md:11-15](), [content/factor-10-small-focused-agents.md:5-9]()

---

# Page: Factor 12: Make your agent a stateless reducer

# Factor 12: Make your agent a stateless reducer.

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/factor-01-natural-language-to-tool-calls.md](content/factor-01-natural-language-to-tool-calls.md)
- [content/factor-02-own-your-prompts.md](content/factor-02-own-your-prompts.md)
- [content/factor-03-own-your-context-window.md](content/factor-03-own-your-context-window.md)
- [content/factor-04-tools-are-structured-outputs.md](content/factor-04-tools-are-structured-outputs.md)
- [content/factor-05-unify-execution-state.md](content/factor-05-unify-execution-state.md)
- [content/factor-06-launch-pause-resume.md](content/factor-06-launch-pause-resume.md)
- [content/factor-07-contact-humans-with-tools.md](content/factor-07-contact-humans-with-tools.md)
- [content/factor-08-own-your-control-flow.md](content/factor-08-own-your-control-flow.md)
- [content/factor-09-compact-errors.md](content/factor-09-compact-errors.md)
- [content/factor-1-natural-language-to-tool-calls.md](content/factor-1-natural-language-to-tool-calls.md)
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



This page describes the design of agents as pure functions over event history. By adopting a "reducer" or "foldl" pattern, agents become deterministic, easier to debug, and capable of being triggered from any environment without local state dependencies.

## Purpose and Scope

In a 12-factor agent architecture, the agent is not a long-running process with internal mutable variables. Instead, it is a stateless transformation: it takes a history of events (the `Thread`) and returns the next action to take. This approach ensures that if you provide the same history, you get the same decision, enabling deterministic replay and seamless "Launch/Pause/Resume" capabilities.

Sources: [content/factor-12-stateless-reducer.md:3-10]()

## The Agent as a Reducer (`foldl`)

The "reducer" pattern (famously used in Redux or functional programming's `foldl`) treats the current state of the world as the result of "folding" a list of events into a single context. 

### Conceptual Data Flow
In this model, the LLM acts as the reduction logic. It consumes the entire event log to decide the current "state" and the immediate next step.

```mermaid
graph LR
    subgraph "Stateless Reducer Logic"
        direction TB
        E["[Event_1, Event_2, ... Event_N]"] --> S["thread_to_prompt()"]
        S --> B["BAML: DetermineNextStep"]
        B --> O["Next Action / Tool Call"]
    end

    subgraph "Data Entities"
        E
        O
    end

    style B stroke-width:2px
```

Sources: [content/factor-12-stateless-reducer.md:10-10](), [content/factor-03-own-your-context-window.md:138-140]()

## Implementation: History to Prompt

The core of the stateless reducer is the transformation of the `Thread` (a collection of events) into a format the LLM can process. This is typically done via a `thread_to_prompt` function.

### Code Entity Mapping
The following diagram bridges the high-level concept of "Event History" to the specific classes and functions used in the implementation.

```mermaid
graph TD
    subgraph "Code Entity Space"
        T["class Thread"]
        EV["class Event"]
        TP["thread_to_prompt()"]
        EP["event_to_prompt()"]
        DNS["DetermineNextStep()"]
    end

    subgraph "Natural Language Space"
        H["Event History"]
        CF["Context Format"]
        D["Decision"]
    end

    T -- "contains" --> EV
    EV -- "passed to" --> EP
    EP -- "aggregated by" --> TP
    TP -- "input for" --> DNS
    
    H -- "represented by" --> T
    CF -- "generated by" --> TP
    D -- "output of" --> DNS
```

Sources: [content/factor-03-own-your-context-window.md:122-140]()

### Example: The `Thread` Reducer
The `Thread` object stores the sequence of events. When the agent needs to act, it "reduces" these events into a single string for the LLM.

| Component | Responsibility | Code Reference |
| :--- | :--- | :--- |
| **Thread** | Holds the ordered list of `Event` objects. | [content/factor-03-own-your-context-window.md:122-123]() |
| **Event** | Represents a single discrete occurrence (tool call, result, error). | [content/factor-03-own-your-context-window.md:125-130]() |
| **event_to_prompt** | Converts a single event into a structured string (e.g., XML tags). | [content/factor-03-own-your-context-window.md:131-136]() |
| **thread_to_prompt** | Joins all event strings to create the full LLM context. | [content/factor-03-own-your-context-window.md:138-140]() |

## Statelessness Enables Triggering from Anywhere

Because the agent logic is a stateless reducer, the execution environment does not need to persist memory. This decoupling allows the agent to be triggered by various external sources (Factor 11) while maintaining a consistent logical flow.

### Trigger and Resume Flow
When a tool requires a human response (Factor 7), the agent "pauses" by simply terminating the current execution. When the human responds, the agent "resumes" by re-running the reducer over the updated event history.

```mermaid
sequenceDiagram
    participant TS as ThreadStore (Database)
    participant A as Agent Reducer (Stateless)
    participant H as Human/External Trigger

    H->>TS: Post User Message
    TS->>A: Trigger with Full Event History
    A->>A: thread_to_prompt()
    A->>TS: Output Tool Call (Pause)
    Note over A: Process Terminates
    
    H->>TS: Post Tool Result / Human Response
    TS->>A: Trigger with Updated History
    A->>A: thread_to_prompt() (Includes New Event)
    A->>TS: Output Next Action
```

Sources: [content/factor-03-own-your-context-window.md:183-210](), [content/factor-02-own-your-prompts.md:36-67]()

## Debugging and Deterministic Replay

Statelessness is the foundation of robust debugging. If an agent makes a "bad" decision in production, developers can:
1. Extract the `Thread` (event log) from the database.
2. Pass that exact history into the `DetermineNextStep` function locally.
3. Observe the LLM's reasoning and the `thread_to_prompt` output.

This eliminates "heisenbugs" where agent behavior changes based on hidden internal state or previous runs in the same process memory.

### Key Benefits
- **Full Control**: You see exactly what the LLM sees [content/factor-02-own-your-prompts.md:79]().
- **Testing and Evals**: You can build unit tests for specific `Thread` states [content/factor-02-own-your-prompts.md:80]().
- **Transparency**: There are no "black box" abstractions hiding the prompt [content/factor-02-own-your-prompts.md:82]().

Sources: [content/factor-02-own-your-prompts.md:77-83](), [content/factor-03-own-your-context-window.md:12-22]()

---

# Page: Factor 13: Pre-fetch Context

# Factor 13: Pre-fetch Context

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [content/appendix-13-pre-fetch.md](content/appendix-13-pre-fetch.md)
- [content/brief-history-of-software.md](content/brief-history-of-software.md)
- [content/factor-10-small-focused-agents.md](content/factor-10-small-focused-agents.md)
- [content/factor-11-trigger-from-anywhere.md](content/factor-11-trigger-from-anywhere.md)

</details>



Factor 13 is an optimization technique focused on reducing token round-trips and improving agent reliability by deterministically fetching likely-needed data before the LLM requests it. By injecting this data into the initial prompt or thread history, developers can bypass predictable tool-calling cycles, allowing the model to focus on higher-level decision-making rather than data retrieval boilerplate.

## Overview

In a standard agentic loop, an LLM often spends its first few turns calling "getter" tools to understand the environment (e.g., listing files, checking status, or fetching logs). Factor 13 argues that if there is a high probability the model will need specific data, the system should fetch that data programmatically and include it in the context window immediately.

### Traditional vs. Pre-fetch Data Flow

The following diagram illustrates how pre-fetching collapses multiple LLM round-trips into a single informed decision.

**Data Flow Comparison**
```mermaid
sequenceDiagram
    participant "AgentLoop" as [index.ts]
    participant "LLM" as [determine_next_step]
    participant "Tools" as [execute_step]
    participant "ExternalAPI" as [fetch_git_tags]
    
    Note over AgentLoop,ExternalAPI: Traditional Approach (2 Round Trips)
    AgentLoop->>LLM: "determine_next_step(thread)"
    LLM-->>AgentLoop: "{'intent': 'list_git_tags'}"
    AgentLoop->>Tools: "execute_step(list_git_tags)"
    Tools->>ExternalAPI: "fetch_git_tags()"
    ExternalAPI-->>Tools: "tags: ['v1.0', 'v1.1']"
    Tools-->>AgentLoop: "Updated Thread"
    AgentLoop->>LLM: "determine_next_step(updated_thread)"
    LLM-->>AgentLoop: "{'intent': 'deploy', 'tag': 'v1.1'}"
    
    Note over AgentLoop,ExternalAPI: Pre-fetch Approach (1 Round Trip)
    AgentLoop->>ExternalAPI: "fetch_git_tags()"
    ExternalAPI-->>AgentLoop: "tags: ['v1.0', 'v1.1']"
    AgentLoop->>LLM: "determine_next_step(thread + tags)"
    LLM-->>AgentLoop: "{'intent': 'deploy', 'tag': 'v1.1'}"
```
Sources: [content/appendix-13-pre-fetch.md:1-53](), [content/brief-history-of-software.md:48-67]()

## Implementation Patterns

There are two primary ways to implement pre-fetching within the 12-factor framework: Direct Prompt Injection and Thread Event Simulation.

### Pattern 1: Direct Prompt Injection
This pattern involves modifying the BAML prompt template to accept the pre-fetched data as a top-level variable. This is most effective for static or global context that doesn't necessarily belong in the conversation history.

**Code Entity Association**
```mermaid
graph TD
    subgraph "Natural Language Space"
        P["Prompt: 'The current git tags are...'"]
    end

    subgraph "Code Entity Space"
        B["BAML Template: determine_next_step.baml"]
        F["Function: fetch_git_tags()"]
        C["Call Site: index.ts"]
    end

    F -->|Result| C
    C -->|Variable Injection| B
    B --> P
```

**Implementation Logic:**
```diff
- next_step = await determine_next_step(thread)
+ git_tags = await fetch_git_tags()
+ next_step = await determine_next_step(thread, git_tags)
```
Sources: [content/appendix-13-pre-fetch.md:54-93](), [content/factor-02-own-your-prompts.md:1-10]()

### Pattern 2: Thread Event Simulation
In this pattern, the developer appends a "fake" tool call and its corresponding response to the `Thread` object before calling the LLM. This makes the LLM believe it has already performed the retrieval, maintaining a clean `foldl` history (Factor 12).

**Simulated History Logic:**
```python
thread = {"events": [initial_message]}

# Deterministically add the "request"
thread["events"].append({
    "type": 'tool_call',
    "tool": 'list_git_tags'
})

# Deterministically add the "result"
git_tags = await fetch_git_tags()
thread["events"].append({
    "type": 'tool_response',
    "data": git_tags
})

# The LLM now starts with the data already in history
next_step = await determine_next_step(thread)
```
Sources: [content/appendix-13-pre-fetch.md:114-143](), [content/factor-12-stateless-reducer.md:1-15]()

## Key Benefits and Trade-offs

| Benefit | Description |
| :--- | :--- |
| **Reduced Latency** | Eliminates the 500ms-2000ms delay of an extra LLM inference call. |
| **Cost Efficiency** | Saves tokens by avoiding the generation of intermediate tool-call JSON. |
| **Reliability** | Prevents the agent from "spinning" or failing to call the getter tool correctly. |
| **Context Density** | Allows developers to use Factor 3 techniques to prune pre-fetched data if it becomes irrelevant. |

> **Core Principle:** If you already know what tools you'll want the model to call, just call them DETERMINISTICALLY and let the model do the hard part of figuring out how to use their outputs.

Sources: [content/appendix-13-pre-fetch.md:145-149](), [content/factor-03-own-your-context-window.md:1-20]()

## Application in Micro-Agents

Pre-fetching is critical when using **Micro-Agents** (Factor 10). Because micro-agents are designed to handle 3-20 steps max, wasting 2-3 steps on data retrieval significantly reduces their effective operational range. 

For example, in a `DeployBot` implementation:
1. **Trigger:** A PR is merged to `main`.
2. **Deterministic Code:** Deploys to staging and runs e2e tests.
3. **Pre-fetch:** Fetches current production tags and staging test logs.
4. **Agent Start:** The agent begins with the logs and tags already in context, ready to ask for human approval or proceed to production.

Sources: [content/brief-history-of-software.md:116-125](), [content/factor-10-small-focused-agents.md:1-10]()

## Best Practices

1. **High Probability Only:** Only pre-fetch data that is required for >80% of the agent's possible paths. Over-fetching leads to context saturation.
2. **Clean Serialization:** Use compact formats for pre-fetched data. If fetching a large JSON blob, summarize it or pick only the necessary fields before injection.
3. **Factor 9 Alignment:** If a pre-fetch fails (e.g., an API timeout), inject a compact error message into the context instead of the data, allowing the agent to decide if it can proceed without it.

Sources: [content/appendix-13-pre-fetch.md:145-148](), [content/factor-09-compact-errors.md:1-10]()

---

# Page: Development Tools

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/create-12-factor-agent/template/.gitignore](packages/create-12-factor-agent/template/.gitignore)
- [packages/create-12-factor-agent/template/baml_src/agent.baml](packages/create-12-factor-agent/template/baml_src/agent.baml)
- [packages/create-12-factor-agent/template/baml_src/tool_calculator.baml](packages/create-12-factor-agent/template/baml_src/tool_calculator.baml)
- [packages/create-12-factor-agent/template/package-lock.json](packages/create-12-factor-agent/template/package-lock.json)
- [packages/create-12-factor-agent/template/package.json](packages/create-12-factor-agent/template/package.json)
- [packages/create-12-factor-agent/template/src/agent.ts](packages/create-12-factor-agent/template/src/agent.ts)
- [packages/create-12-factor-agent/template/src/cli.ts](packages/create-12-factor-agent/template/src/cli.ts)
- [packages/create-12-factor-agent/template/src/index.ts](packages/create-12-factor-agent/template/src/index.ts)
- [packages/create-12-factor-agent/template/src/server.ts](packages/create-12-factor-agent/template/src/server.ts)
- [packages/create-12-factor-agent/template/src/state.ts](packages/create-12-factor-agent/template/src/state.ts)
- [packages/walkthroughgen/readme.md](packages/walkthroughgen/readme.md)
- [packages/walkthroughgen/src/cli.ts](packages/walkthroughgen/src/cli.ts)
- [packages/walkthroughgen/test/e2e/test-e2e.ts](packages/walkthroughgen/test/e2e/test-e2e.ts)
- [packages/walkthroughgen/test/utils/console-mock.ts](packages/walkthroughgen/test/utils/console-mock.ts)

</details>



This section covers the tools and utilities provided for building, testing, and documenting 12-factor agents. These development tools streamline the creation of reliable agent systems by providing scaffolding, documentation generation, and testing frameworks.

For information about implementing agents using these tools, see [Implementation Guide](#5). For workshop tutorials that demonstrate these tools in action, see [Workshop Tutorials](#6).

## Overview

The 12-factor agents project includes several development tools designed to support the complete agent development lifecycle:

```mermaid
graph TB
    subgraph "Development Tools Ecosystem"
        A["walkthroughgen CLI"]
        B["create-12-factor-agent Template"]
        C["Testing Frameworks"]
        D["BAML Integration"]
    end
    
    subgraph "Input Sources"
        E["walkthrough.yaml"]
        F["Template Files"]
        G["BAML Definitions"]
    end
    
    subgraph "Generated Outputs"
        H["Markdown Documentation"]
        I["Working Directories"]
        J["Agent Projects"]
        K["Test Suites"]
    end
    
    E --> A
    F --> B
    G --> D
    
    A --> H
    A --> I
    B --> J
    C --> K
    D --> J
```

**Development Tools Architecture**

Sources: [packages/walkthroughgen/src/cli.ts:1-594](), [packages/create-12-factor-agent/template/package.json:1-25](), [packages/walkthroughgen/test/e2e/test-e2e.ts:1-216]()

## Walkthroughgen Documentation System

The `walkthroughgen` tool generates comprehensive documentation and working project directories from YAML configuration files. It serves as the primary documentation generation system for the 12-factor agents methodology. For details, see [Walkthroughgen Tool](#4.1).

### Core Architecture

```mermaid
graph LR
    subgraph "CLI Interface"
        cli["cli()"]
        generate["generate command"]
    end
    
    subgraph "Data Processing"
        WalkthroughData["WalkthroughData interface"]
        Section["Section interface"]
        parseYAML["yaml.load()"]
    end
    
    subgraph "Content Generation"
        generateSectionMarkdown["generateSectionMarkdown()"]
        generateRichSectionMarkdown["generateRichSectionMarkdown()"]
        applyStepsToWorkingDir["applyStepsToWorkingDir()"]
        formatMinimalDiff["formatMinimalDiff()"]
    end
    
    subgraph "Output Targets"
        markdown["Markdown Files"]
        folders["Section Folders"]
        final["Final Project State"]
    end
    
    cli --> generate
    generate --> parseYAML
    parseYAML --> WalkthroughData
    WalkthroughData --> Section
    Section --> generateSectionMarkdown
    Section --> generateRichSectionMarkdown
    Section --> applyStepsToWorkingDir
    generateRichSectionMarkdown --> formatMinimalDiff
    generateSectionMarkdown --> markdown
    generateRichSectionMarkdown --> folders
    applyStepsToWorkingDir --> final
```

**Walkthroughgen Processing Pipeline**

Sources: [packages/walkthroughgen/src/cli.ts:7-37](), [packages/walkthroughgen/src/cli.ts:115-146](), [packages/walkthroughgen/src/cli.ts:148-207]()

### Key Data Structures

| Interface | Purpose | Key Fields |
|-----------|---------|------------|
| `WalkthroughData` | Top-level configuration | `title`, `text`, `sections`, `targets` |
| `Section` | Tutorial sections | `title`, `text`, `name`, `steps` |
| `Step` | Individual actions | `text`, `file`, `command`, `dir`, `results` |

The `targets` array supports multiple output formats, including `markdown` files and `folders` for section-by-section code states [packages/walkthroughgen/src/cli.ts:25-36]().

## Agent Templates and Scaffolding

The `create-12-factor-agent` template provides a complete starter project implementing the 12-factor agent patterns. For details, see [Agent Templates and Scaffolding](#4.2).

### Template Structure

```mermaid
graph TB
    subgraph "Template Project Layout"
        pkg["package.json"]
        git[".gitignore"] 
        src_dir["src/"]
        baml_dir["baml_src/"]
    end
    
    subgraph "Source Files"
        agent["src/agent.ts"]
        cli["src/cli.ts"]
        server["src/server.ts"]
        state["src/state.ts"]
        index["src/index.ts"]
    end
    
    subgraph "BAML Definitions"
        agent_baml["baml_src/agent.baml"]
        tools_baml["baml_src/tool_calculator.baml"]
    end
    
    subgraph "Core Classes"
        Thread["Thread class"]
        FileSystemThreadStore["FileSystemThreadStore class"]
        Event["Event interface"]
    end
    
    src_dir --> agent
    src_dir --> cli
    src_dir --> server
    src_dir --> state
    src_dir --> index
    
    baml_dir --> agent_baml
    baml_dir --> tools_baml
    
    agent --> Thread
    state --> FileSystemThreadStore
    agent --> Event
```

**Agent Template Architecture**

Sources: [packages/create-12-factor-agent/template/src/agent.ts:1-114](), [packages/create-12-factor-agent/template/src/state.ts:1-49](), [packages/create-12-factor-agent/template/baml_src/agent.baml:1-167]()

### Core Agent Components

The template implements key 12-factor agent patterns:

| Component | File | Key Functions | Purpose |
|-----------|------|---------------|---------|
| `Thread` | `src/agent.ts` | `serializeForLLM()`, `awaitingHumanResponse()` | Event sequence management [packages/create-12-factor-agent/template/src/agent.ts:8-47]() |
| `agentLoop()` | `src/agent.ts` | Main processing loop | Factor 8: Control flow [packages/create-12-factor-agent/template/src/agent.ts:89-114]() |
| `handleNextStep()` | `src/agent.ts` | Tool execution | Factor 1: Tool calls [packages/create-12-factor-agent/template/src/agent.ts:51-87]() |
| `FileSystemThreadStore` | `src/state.ts` | `create()`, `get()`, `update()` | Factor 5: State management [packages/create-12-factor-agent/template/src/state.ts:15-49]() |

## Testing and Validation

The development tools include comprehensive testing frameworks for both the tools themselves and generated agent projects. For details, see [Testing and Validation](#4.3).

### End-to-End Testing Framework

The `walkthroughgen` package includes a suite of E2E tests in `test-e2e.ts` that validate CLI behavior, markdown generation, and directory scaffolding [packages/walkthroughgen/test/e2e/test-e2e.ts:7-216]().

### BAML Testing Integration

The template includes BAML tests for validating LLM function behavior, ensuring the agent correctly identifies intents like `multiply` or `request_more_information` [packages/create-12-factor-agent/template/baml_src/agent.baml:61-166]().

```mermaid
graph TD
    subgraph "BAML Validation"
        HelloWorld["test HelloWorld"]
        MathOp["test MathOperation"]
        LongMath["test LongMath"]
    end
    
    subgraph "Assertions"
        intent_check["@@assert(intent, ...)"]
        msg_check["@@assert(answer, ...)"]
    end
    
    HelloWorld --> intent_check
    MathOp --> intent_check
    LongMath --> intent_check
    LongMath --> msg_check
```

**BAML Test Structure**

Sources: [packages/create-12-factor-agent/template/baml_src/agent.baml:61-130]()

---

# Page: Walkthroughgen Tool

# Walkthroughgen Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/walkthroughgen/.gitignore](packages/walkthroughgen/.gitignore)
- [packages/walkthroughgen/examples/typescript/walkthrough.yaml](packages/walkthroughgen/examples/typescript/walkthrough.yaml)
- [packages/walkthroughgen/examples/typescript/walkthrough/00-package-lock.json](packages/walkthroughgen/examples/typescript/walkthrough/00-package-lock.json)
- [packages/walkthroughgen/examples/typescript/walkthrough/00-package.json](packages/walkthroughgen/examples/typescript/walkthrough/00-package.json)
- [packages/walkthroughgen/examples/typescript/walkthrough/00-tsconfig.json](packages/walkthroughgen/examples/typescript/walkthrough/00-tsconfig.json)
- [packages/walkthroughgen/examples/typescript/walkthrough/01-index.ts](packages/walkthroughgen/examples/typescript/walkthrough/01-index.ts)
- [packages/walkthroughgen/examples/typescript/walkthrough/02-cli.ts](packages/walkthroughgen/examples/typescript/walkthrough/02-cli.ts)
- [packages/walkthroughgen/examples/typescript/walkthrough/02-index.ts](packages/walkthroughgen/examples/typescript/walkthrough/02-index.ts)
- [packages/walkthroughgen/examples/walkthroughgen/walkthrough.yaml](packages/walkthroughgen/examples/walkthroughgen/walkthrough.yaml)
- [packages/walkthroughgen/jest.config.js](packages/walkthroughgen/jest.config.js)
- [packages/walkthroughgen/package-lock.json](packages/walkthroughgen/package-lock.json)
- [packages/walkthroughgen/package.json](packages/walkthroughgen/package.json)
- [packages/walkthroughgen/prompt.md](packages/walkthroughgen/prompt.md)
- [packages/walkthroughgen/readme.md](packages/walkthroughgen/readme.md)
- [packages/walkthroughgen/src/cli.ts](packages/walkthroughgen/src/cli.ts)
- [packages/walkthroughgen/src/index.ts](packages/walkthroughgen/src/index.ts)
- [packages/walkthroughgen/test/e2e/test-e2e.ts](packages/walkthroughgen/test/e2e/test-e2e.ts)
- [packages/walkthroughgen/test/utils/console-mock.ts](packages/walkthroughgen/test/utils/console-mock.ts)
- [packages/walkthroughgen/test/utils/temp-dir.ts](packages/walkthroughgen/test/utils/temp-dir.ts)
- [packages/walkthroughgen/tsconfig.json](packages/walkthroughgen/tsconfig.json)

</details>



The Walkthroughgen tool is a documentation generation system that creates interactive tutorials and walkthroughs from YAML configuration files. It generates multiple output formats including markdown documentation, section-by-section working directories, and final project states with automatic diff generation and file management capabilities.

This document covers the internal architecture, configuration format, and processing pipeline of the walkthroughgen tool.

## Architecture Overview

The walkthroughgen tool follows a pipeline architecture that processes YAML configurations through multiple stages to generate various output formats.

### Core Architecture

```mermaid
graph TD
    YamlInput["walkthrough.yaml"] --> YamlParser["yaml.load()"]
    YamlParser --> DataValidation["WalkthroughData validation"]
    DataValidation --> TargetProcessor["Target Processor"]
    
    TargetProcessor --> MarkdownTarget["Markdown Generation"]
    TargetProcessor --> FoldersTarget["Folders Generation"]
    
    subgraph "File Management"
        FileOps["File Operations"]
        DirOps["Directory Operations"]
        CommandExec["Command Execution"]
    end
    
    subgraph "Output Generation"
        MarkdownTarget --> MarkdownWriter["fs.writeFileSync()"]
        FoldersTarget --> SectionFolders["Section Directories"]
        FoldersTarget --> FinalFolder["Final Directory"]
    end
    
    subgraph "State Management"
        VirtualFileState["virtualFileState Map"]
        DiffGenerator["formatMinimalDiff()"]
        SectionWorkingDir["Working Directory"]
    end
    
    MarkdownTarget --> VirtualFileState
    VirtualFileState --> DiffGenerator
    FoldersTarget --> SectionWorkingDir
    
    FileOps --> MarkdownTarget
    FileOps --> FoldersTarget
    DirOps --> FoldersTarget
    CommandExec --> FoldersTarget
```

Sources: [packages/walkthroughgen/src/cli.ts:1-37](), [packages/walkthroughgen/src/cli.ts:345-594]()

### Main CLI Interface

The `cli` function serves as the primary entry point, handling command-line arguments and orchestrating the generation process. It supports a `generate` command which requires a path to a YAML configuration file.

```mermaid
graph LR
    CLIEntry["cli(argv)"] --> HelpCheck["--help check"]
    CLIEntry --> GenerateCommand["generate command"]
    
    GenerateCommand --> YamlRead["fs.readFileSync(yamlPath)"]
    YamlRead --> YamlParse["yaml.load(yamlContent)"]
    YamlParse --> DataValidate["validate WalkthroughData"]
    
    DataValidate --> ProcessTargets["Process targets array"]
    ProcessTargets --> FoldersProcessor["Folders target processing"]
    ProcessTargets --> MarkdownProcessor["Markdown generation"]
    
    FoldersProcessor --> ApplySteps["applyStepsToWorkingDir()"]
    MarkdownProcessor --> VirtualState["virtualFileState tracking"]
    
    ApplySteps --> OutputFolders["Section folders + final"]
    VirtualState --> OutputMarkdown["walkthrough.md"]
```

Sources: [packages/walkthroughgen/src/cli.ts:345-356](), [packages/walkthroughgen/src/cli.ts:358-394](), [packages/walkthroughgen/test/e2e/test-e2e.ts:7-83]()

## Configuration Structure

The walkthroughgen tool uses a structured YAML configuration format defined by the `WalkthroughData` interface.

### Core Data Types

| Component | Type | Purpose |
|-----------|------|---------|
| `WalkthroughData` | Interface | Root configuration structure |
| `Section` | Interface | Individual tutorial sections |
| `targets` | Array | Output format specifications (markdown, folders, final) |
| `steps` | Array | Action definitions within sections (file, command, dir) |

```mermaid
graph TD
    WalkthroughData["WalkthroughData"] --> Title["title: string"]
    WalkthroughData --> Text["text: string"]
    WalkthroughData --> Targets["targets?: Array"]
    WalkthroughData --> Sections["sections?: Section[]"]
    
    Targets --> MarkdownTarget["markdown?: string"]
    Targets --> FoldersTarget["folders?: object"]
    Targets --> OnChange["onChange?: object"]
    
    FoldersTarget --> FoldersPath["path: string"]
    FoldersTarget --> FoldersSkip["skip?: string[]"]
    FoldersTarget --> FoldersFinal["final?: object"]
    
    Sections --> SectionTitle["title: string"]
    Sections --> SectionName["name?: string"]
    Sections --> SectionText["text?: string"]
    Sections --> SectionSteps["steps?: Array"]
    
    SectionSteps --> StepFile["file?: {src, dest}"]
    SectionSteps --> StepCommand["command?: string"]
    SectionSteps --> StepDir["dir?: {create, path}"]
    SectionSteps --> StepIncremental["incremental?: boolean"]
    SectionSteps --> StepResults["results?: Array"]
```

Sources: [packages/walkthroughgen/src/cli.ts:7-37](), [packages/walkthroughgen/src/cli.ts:21-37]()

### Step Processing Logic

The `applyStepsToWorkingDir` function handles three types of step operations. Crucially, the `command` execution only triggers if the `incremental` flag is set to `true`.

```mermaid
graph TD
    StepInput["Step"] --> DirCheck["step.dir?.create"]
    StepInput --> FileCheck["step.file?.src"]
    StepInput --> CommandCheck["step.command"]
    
    DirCheck -->|true| DirCreate["fs.mkdirSync(dirToCreate)"]
    
    FileCheck -->|true| FileCopy["fs.copyFileSync(srcPath, destPath)"]
    FileCopy --> SourceCopy["copySourceFiles() if sectionPath"]
    
    CommandCheck -->|incremental === true| CommandExec["execSync(command, {cwd: workingDir})"]
    CommandCheck -->|otherwise| CommandSkip["Skip execution"]
```

Sources: [packages/walkthroughgen/src/cli.ts:75-114](), [packages/walkthroughgen/src/cli.ts:84-112]()

## Output Generation

The tool generates multiple output formats based on the target configuration.

### Markdown Generation Pipeline

The generator maintains a `virtualFileState` map to track the content of files as they evolve through steps, enabling the calculation of diffs.

```mermaid
graph TD
    VirtualFileState["virtualFileState Map<string, string>"] --> StepProcessor["Process each step"]
    
    StepProcessor --> FileStep["File step processing"]
    StepProcessor --> CommandStep["Command step processing"]
    StepProcessor --> DirStep["Directory step processing"]
    
    FileStep --> ExistingFile["File exists in virtual state?"]
    ExistingFile -->|Yes| DiffGeneration["formatMinimalDiff()"]
    ExistingFile -->|No| NewFileHandling["New file handling"]
    
    DiffGeneration --> DiffOutput["```diff output"]
    DiffGeneration --> CpDetails["<details> cp command"]
    
    NewFileHandling --> ShowFile["<details> show file"]
    ShowFile --> CodeBlock["```lang code block"]
    
    CommandStep --> CommandOutput["    command"]
    DirStep --> MkdirOutput["    mkdir -p path"]
```

Sources: [packages/walkthroughgen/src/cli.ts:209-343](), [packages/walkthroughgen/src/cli.ts:148-207]()

### Folders Target Processing

The folders target creates section-by-section working directories with cumulative state. Each folder represents the project state at that specific tutorial milestone.

```mermaid
graph TD
    FoldersTarget["folders target"] --> WorkingDir["Create .tmp-working-{timestamp}"]
    WorkingDir --> ProcessSections["Iterate through sections"]
    
    ProcessSections --> SkipCheck["Check skip array"]
    SkipCheck -->|Skip| NextSection["Continue to next section"]
    SkipCheck -->|Process| CreateSectionDir["Create {index}-{name} folder"]
    
    CreateSectionDir --> CopyState["copyDirectory(workingDir, sectionPath)"]
    CopyState --> GenerateReadme["generateRichSectionMarkdown()"]
    GenerateReadme --> ApplyStepsToWorking["applyStepsToWorkingDir()"]
    
    ApplyStepsToWorking --> UpdateWorkingState["Update working directory state"]
    UpdateWorkingState --> NextSection
    
    NextSection --> FinalCheck["final.dirName specified?"]
    FinalCheck -->|Yes| CreateFinal["Create final directory"]
    CreateFinal --> CopyFinalState["Copy final working state"]
```

Sources: [packages/walkthroughgen/src/cli.ts:394-470](), [packages/walkthroughgen/src/cli.ts:410-461]()

## File Management System

The tool implements sophisticated file state tracking and management.

### File Operations

| Function | Purpose | Parameters |
|----------|---------|------------|
| `copySourceFiles` | Copy source files to section directories | `srcFile`, `projectRoot`, `sectionDir` |
| `copyWorkingFile` | Copy files within working directory | `srcFile`, `destFile`, `sectionDir` |
| `copyDirectory` | Recursive directory copying | `src`, `dest` |
| `applyStepsToWorkingDir` | Apply step operations to working state | `steps`, `projectRoot`, `workingDir` |

Sources: [packages/walkthroughgen/src/cli.ts:43-73](), [packages/walkthroughgen/src/cli.ts:75-114]()

### Diff Generation

The `formatMinimalDiff` function creates clean, readable diffs for file changes by filtering out standard patch headers and identical remove/add pairs.

```mermaid
graph TD
    DiffInput["oldContent, newContent"] --> Normalize["normalize line endings"]
    Normalize --> ContentCheck["contents equal?"]
    ContentCheck -->|Yes| NoDiff["return null"]
    ContentCheck -->|No| CreatePatch["Diff.createPatch()"]
    
    CreatePatch --> ParsePatch["Parse patch lines"]
    ParsePatch --> FilterLines["Filter effective changes"]
    
    FilterLines --> SkipHeaders["Skip --- +++ @@ headers"]
    FilterLines --> IdenticalPairs["Skip identical -/+ pairs"]
    FilterLines --> KeepChanges["Keep real changes"]
    
    KeepChanges --> FormatOutput["```diff output"]
```

Sources: [packages/walkthroughgen/src/cli.ts:148-207](), [packages/walkthroughgen/src/cli.ts:159-206]()

## Examples and Testing

The tool includes comprehensive testing and example configurations.

### Test Coverage

The test suite in `packages/walkthroughgen/test/e2e/test-e2e.ts` covers:

- CLI argument handling and help display [packages/walkthroughgen/test/e2e/test-e2e.ts:7-26]()
- YAML file validation and error handling [packages/walkthroughgen/test/e2e/test-e2e.ts:28-83]()
- Basic markdown generation from simple configurations [packages/walkthroughgen/test/e2e/test-e2e.ts:86-104]()
- Section and step processing [packages/walkthroughgen/test/e2e/test-e2e.ts:106-129]()
- Complex multi-section workflows with file copies and command results [packages/walkthroughgen/test/e2e/test-e2e.ts:131-216]()

### Example Configuration

The TypeScript CLI example demonstrates a complete walkthrough configuration:

```mermaid
graph TD
    ExampleYaml["walkthrough.yaml"] --> SetupSection["setup section"]
    ExampleYaml --> InitSection["initialize section"]  
    ExampleYaml --> CliSection["add-cli section"]
    
    SetupSection --> CopyFiles["Copy package.json, tsconfig.json"]
    InitSection --> NpmInstall["npm install command"]
    InitSection --> AddIndex["Add index.ts file"]
    CliSection --> AddCli["Add cli.ts file"]
    CliSection --> UpdateIndex["Update index.ts"]
    
    subgraph "Generated Outputs"
        MarkdownOut["build/walkthrough.md"]
        SectionFolders["build/by-section/"]
        FinalProject["build/final/"]
    end
```

Sources: [packages/walkthroughgen/examples/typescript/walkthrough.yaml:1-41](), [packages/walkthroughgen/test/e2e/test-e2e.ts:218-250]()

---

# Page: Agent Templates and Scaffolding

# Agent Templates and Scaffolding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/create-12-factor-agent/template/.gitignore](packages/create-12-factor-agent/template/.gitignore)
- [packages/create-12-factor-agent/template/README.md](packages/create-12-factor-agent/template/README.md)
- [packages/create-12-factor-agent/template/baml_src/agent.baml](packages/create-12-factor-agent/template/baml_src/agent.baml)
- [packages/create-12-factor-agent/template/baml_src/clients.baml](packages/create-12-factor-agent/template/baml_src/clients.baml)
- [packages/create-12-factor-agent/template/baml_src/generators.baml](packages/create-12-factor-agent/template/baml_src/generators.baml)
- [packages/create-12-factor-agent/template/baml_src/tool_calculator.baml](packages/create-12-factor-agent/template/baml_src/tool_calculator.baml)
- [packages/create-12-factor-agent/template/package-lock.json](packages/create-12-factor-agent/template/package-lock.json)
- [packages/create-12-factor-agent/template/package.json](packages/create-12-factor-agent/template/package.json)
- [packages/create-12-factor-agent/template/src/agent.ts](packages/create-12-factor-agent/template/src/agent.ts)
- [packages/create-12-factor-agent/template/src/cli.ts](packages/create-12-factor-agent/template/src/cli.ts)
- [packages/create-12-factor-agent/template/src/index.ts](packages/create-12-factor-agent/template/src/index.ts)
- [packages/create-12-factor-agent/template/src/server.ts](packages/create-12-factor-agent/template/src/server.ts)
- [packages/create-12-factor-agent/template/src/state.ts](packages/create-12-factor-agent/template/src/state.ts)

</details>



This document covers the **Agent Templates and Scaffolding** system, specifically the `create-12-factor-agent` package. This system provides a standardized, pre-configured project structure that implements the 12-factor principles out of the box, including BAML integration, thread management, and dual entrypoints (CLI and Server).

## Purpose and Architecture

The scaffolding system bridges abstract principles and concrete code by providing a `template/` directory that serves as the "Gold Standard" for a 12-factor agent.

### Template Structure and Data Flow

The template is designed around a **stateless reducer** pattern where the `agentLoop` acts as the core logic, and the `ThreadStore` handles persistence.

```mermaid
graph TD
    subgraph "Entrypoints (Factor 11)"
        CLI["src/cli.ts<br/>Interactive Terminal"]
        SERVER["src/server.ts<br/>Express Webhooks"]
    end

    subgraph "Core Logic (Factor 8 & 12)"
        LOOP["src/agent.ts<br/>agentLoop()"]
        BAML["baml_src/agent.baml<br/>DetermineNextStep()"]
    end

    subgraph "State Management (Factor 5 & 6)"
        STORE["src/state.ts<br/>FileSystemThreadStore"]
        DISK[".threads/*.json"]
    end

    CLI --> LOOP
    SERVER --> LOOP
    LOOP <--> BAML
    LOOP <--> STORE
    STORE <--> DISK
```

**System Data Flow**
The `agentLoop` [packages/create-12-factor-agent/template/src/agent.ts:89-114]() is the central orchestrator, invoked by either a CLI [packages/create-12-factor-agent/template/src/cli.ts:10-37]() or an Express server [packages/create-12-factor-agent/template/src/server.ts:59-154]().

Sources: [packages/create-12-factor-agent/template/src/agent.ts:89-114](), [packages/create-12-factor-agent/template/src/cli.ts:10-37](), [packages/create-12-factor-agent/template/src/server.ts:59-154]()

## Core Template Components

### 1. BAML Schemas (Factors 1, 2, & 4)
The template uses BAML to define structured tool outputs and the primary decision function.

*   **`DetermineNextStep`**: The core LLM function that takes a serialized thread and returns a union of possible tools [packages/create-12-factor-agent/template/baml_src/agent.baml:30-32]().
*   **Tool Definitions**: Tools are defined as BAML classes (e.g., `AddTool`, `DivideTool`) with an `intent` field [packages/create-12-factor-agent/template/baml_src/tool_calculator.baml:3-25]().
*   **Human Tools**: Specialized intents like `request_more_information` and `done_for_now` signal the agent needs to pause for human input [packages/create-12-factor-agent/template/baml_src/agent.baml:1-12]().

### 2. Thread and Event Model (Factor 5)
The `Thread` class manages a sequence of `Event` objects. It includes a custom serializer that formats the history into an XML-like structure for the LLM [packages/create-12-factor-agent/template/src/agent.ts:16-32]().

```mermaid
classDiagram
    class Thread {
        +events: Event[]
        +serializeForLLM() string
        +awaitingHumanResponse() boolean
        +lastEvent() Event
    }
    class Event {
        +type: string
        +data: any
    }
    Thread "1" *-- "many" Event
```

Sources: [packages/create-12-factor-agent/template/src/agent.ts:3-47]()

### 3. ThreadStore Persistence (Factor 6)
The `ThreadStore` interface defines how agents save and resume state. The template provides a `FileSystemThreadStore` that writes both JSON (for code) and `.txt` (for easy prompt debugging) to a `.threads/` directory [packages/create-12-factor-agent/template/src/state.ts:15-49]().

Sources: [packages/create-12-factor-agent/template/src/state.ts:7-11](), [packages/create-12-factor-agent/template/src/state.ts:15-49]()

## Entrypoints and Triggers (Factor 11)

The template provides two primary ways to run the agent, demonstrating how the same logic can be triggered from anywhere.

### CLI Entrypoint
The CLI uses an "outer loop" that handles local terminal I/O. When the agent emits a `request_more_information` intent, the CLI prompts the user via `readline` and appends the response to the thread [packages/create-12-factor-agent/template/src/cli.ts:67-93]().

Sources: [packages/create-12-factor-agent/template/src/cli.ts:10-37](), [packages/create-12-factor-agent/template/src/cli.ts:101-113]()

### Server Entrypoint (HumanLayer Integration)
The server uses Express to handle webhooks from the `humanlayer` SDK. It maps incoming events (like `conversation.created` or `human_contact.completed`) to thread state updates [packages/create-12-factor-agent/template/src/server.ts:72-110]().

| Event Type | Action |
| :--- | :--- |
| `conversation.created` | Initializes a new `Thread` [packages/create-12-factor-agent/template/src/server.ts:73-75]() |
| `human_contact.completed` | Appends user response to existing `Thread` [packages/create-12-factor-agent/template/src/server.ts:102-110]() |
| `function_call.completed` | Appends approval/denial to the `Thread` [packages/create-12-factor-agent/template/src/server.ts:93-101]() |

Sources: [packages/create-12-factor-agent/template/src/server.ts:59-154]()

## Project Scaffolding Structure

The `create-12-factor-agent` package generates the following structure:

```text
my-agent/
├── baml_src/              # BAML prompts and schemas
│   ├── agent.baml         # Main logic & tests
│   ├── clients.baml       # LLM configurations (GPT-4o, Sonnet, etc.)
│   └── tool_calculator.baml # Structured tool definitions
├── src/
│   ├── agent.ts           # Core agentLoop and tool handlers
│   ├── cli.ts             # CLI entrypoint
│   ├── server.ts          # Express/HumanLayer entrypoint
│   ├── state.ts           # FileSystemThreadStore implementation
│   └── index.ts           # Main entry (defaults to CLI)
├── package.json           # Deps: @boundaryml/baml, humanlayer, express
└── tsconfig.json          # TypeScript configuration
```

Sources: [packages/create-12-factor-agent/template/package.json:1-25](), [packages/create-12-factor-agent/template/src/index.ts:1-7]()

## Implementation Details: The Agent Loop

The `agentLoop` in `src/agent.ts` is a `while(true)` loop that repeatedly calls BAML's `DetermineNextStep`. It handles deterministic tool execution (like `add` or `subtract`) internally, but returns control to the caller (the "Outer Loop") for any step requiring human intervention [packages/create-12-factor-agent/template/src/agent.ts:89-114]().

```mermaid
graph TD
    START["agentLoop(thread)"] --> BAML["baml.DetermineNextStep()"]
    BAML --> APPEND["Push tool_call to thread"]
    APPEND --> CHECK{Intent?}
    
    CHECK -- "add/subtract/multiply" --> EXEC["handleNextStep()"]
    EXEC --> APPEND_RES["Push tool_response to thread"]
    APPEND_RES --> BAML
    
    CHECK -- "divide (scary)" --> RETURN["Return thread (Human Approval)"]
    CHECK -- "done_for_now" --> RETURN
    CHECK -- "request_info" --> RETURN
```

Sources: [packages/create-12-factor-agent/template/src/agent.ts:89-114](), [packages/create-12-factor-agent/template/src/agent.ts:105-107]()

---

# Page: Testing and Validation

# Testing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hack/contributors_markdown/.python-version](hack/contributors_markdown/.python-version)
- [hack/contributors_markdown/README.md](hack/contributors_markdown/README.md)
- [hack/contributors_markdown/contributors_markdown.py](hack/contributors_markdown/contributors_markdown.py)
- [hack/contributors_markdown/pyproject.toml](hack/contributors_markdown/pyproject.toml)
- [hack/contributors_markdown/uv.lock](hack/contributors_markdown/uv.lock)
- [packages/walkthroughgen/readme.md](packages/walkthroughgen/readme.md)
- [packages/walkthroughgen/src/cli.ts](packages/walkthroughgen/src/cli.ts)
- [packages/walkthroughgen/test/e2e/test-e2e.ts](packages/walkthroughgen/test/e2e/test-e2e.ts)
- [packages/walkthroughgen/test/utils/console-mock.ts](packages/walkthroughgen/test/utils/console-mock.ts)
- [workshops/2025-05/sections/05-human-tools/baml_src/generators.baml](workshops/2025-05/sections/05-human-tools/baml_src/generators.baml)
- [workshops/2025-05/sections/05-human-tools/package-lock.json](workshops/2025-05/sections/05-human-tools/package-lock.json)
- [workshops/2025-05/sections/05-human-tools/package.json](workshops/2025-05/sections/05-human-tools/package.json)
- [workshops/2025-07-16/CLAUDE.md](workshops/2025-07-16/CLAUDE.md)
- [workshops/2025-07-16/hack/analyze_log_capture.py](workshops/2025-07-16/hack/analyze_log_capture.py)
- [workshops/2025-07-16/hack/inspect_notebook.py](workshops/2025-07-16/hack/inspect_notebook.py)
- [workshops/2025-07-16/hack/minimal_test.ipynb](workshops/2025-07-16/hack/minimal_test.ipynb)
- [workshops/2025-07-16/hack/test_log_capture.sh](workshops/2025-07-16/hack/test_log_capture.sh)
- [workshops/2025-07-16/hack/testing.md](workshops/2025-07-16/hack/testing.md)

</details>



This document covers the testing and validation infrastructure for 12-factor agents, including frameworks for testing educational workshops, BAML function validation, agent behavior verification, and CLI tool correctness. The testing system spans Python Jupyter notebook environments, TypeScript/JavaScript implementations, and the `walkthroughgen` documentation engine.

## Testing Architecture Overview

The testing infrastructure consists of multiple layers designed to validate different aspects of the 12-factor agent system:

```mermaid
graph TB
    subgraph "Test_Types"
        A["Notebook Testing"]
        B["BAML Function Testing"] 
        C["CLI & E2E Testing"]
        D["Integration Testing"]
    end
    
    subgraph "Testing_Tools"
        E["test_notebook_colab_sim.sh"]
        F["inspect_notebook.py"]
        G["analyze_log_capture.py"]
        H["baml-cli test"]
        I["Jest / withMockedConsole"]
    end
    
    subgraph "Code_Entities"
        J["walkthroughgen_py.py"]
        K["DetermineNextStep (BAML)"]
        L["cli.ts (walkthroughgen)"]
        M["walkthrough.yaml"]
    end
    
    A --> E
    A --> F
    A --> G
    B --> H
    C --> I
    
    E --> J
    F --> J
    G --> J
    H --> K
    I --> L
    
    J --> M
    L --> M
```

**Testing Workflow Architecture**

Sources: [workshops/2025-07-16/hack/testing.md:1-426](), [workshops/2025-07-16/CLAUDE.md:54-59](), [packages/walkthroughgen/test/e2e/test-e2e.ts:7-16]()

## CLI and E2E Testing (`walkthroughgen`)

The `walkthroughgen` package utilizes an E2E testing suite to ensure that the CLI correctly parses configurations and generates the expected output formats (Markdown and directory structures).

### Implementation Details
The tests use a combination of temporary directories (`withTmpDir`) and console mocking (`withMockedConsole`) to verify CLI behavior without polluting the local filesystem or terminal output.

| Test Case | Code Entity | Validation Logic |
|-----------|-------------|------------------|
| **Argument Parsing** | `cli(["--help"])` | Verifies `USAGE:` and `OPTIONS:` strings in output [packages/walkthroughgen/test/e2e/test-e2e.ts:8-16]() |
| **Validation** | `cli(["generate", "invalid.yaml"])` | Checks for "Could not parse YAML content" error [packages/walkthroughgen/test/e2e/test-e2e.ts:51-56]() |
| **Markdown Gen** | `cli(["generate", path])` | Verifies `fs.existsSync` for `.md` file and content matching [packages/walkthroughgen/test/e2e/test-e2e.ts:94-103]() |
| **Step Execution** | `applyStepsToWorkingDir` | Tests if `cp` and `mkdir` commands are correctly reflected in generated MD [packages/walkthroughgen/test/e2e/test-e2e.ts:171-215]() |

### Data Flow: YAML to Markdown
```mermaid
graph LR
    subgraph "Code_Entity_Space"
        A["walkthrough.yaml"] -- "parse" --> B["js-yaml"]
        B -- "WalkthroughData" --> C["cli.ts:cli()"]
        C -- "generateSectionMarkdown()" --> D["walkthrough.md"]
        C -- "applyStepsToWorkingDir()" --> E["/build/by-section/"]
    end
    
    subgraph "Natural_Language_Space"
        F["Tutorial Steps"]
        G["File Diffs"]
    end
    
    D --> F
    D --> G
```

Sources: [packages/walkthroughgen/src/cli.ts:7-37](), [packages/walkthroughgen/test/e2e/test-e2e.ts:85-130]()

## Notebook Testing Framework

The notebook testing framework provides end-to-end validation of educational workshop content in simulated Google Colab environments.

### Core Components

| Component | Purpose | File Location |
|-----------|---------|---------------|
| `test_notebook_colab_sim.sh` | Simulates Google Colab execution environment | workshops/2025-07-16/ |
| `inspect_notebook.py` | Debug utility for examining cell outputs | workshops/2025-07-16/hack/ |
| `analyze_log_capture.py` | Validates BAML log capture functionality | workshops/2025-07-16/hack/ |
| `walkthroughgen_py.py` | Generates testable notebooks from YAML configs | workshops/2025-07-16/ |

The simulator creates timestamped test directories following the pattern `./tmp/test_YYYYMMDD_HHMMSS/` and executes notebooks in isolated environments with proper dependency management.

Sources: [workshops/2025-07-16/hack/testing.md:17-43](), [workshops/2025-07-16/hack/test_log_capture.sh:1-35]()

### Environment Simulation
The `test_notebook_colab_sim.sh` script replicates Google Colab execution conditions by:
1. Creating a fresh Python virtual environment.
2. Installing Jupyter dependencies (`nbconvert`, `ipykernel`).
3. Using `ExecutePreprocessor` to run all cells. [workshops/2025-07-16/hack/testing.md:27-32]()

## BAML Testing and Log Validation

BAML functions require specialized testing due to their LLM integration. The project validates both the logic and the observability (logging).

### BAML CLI Testing
The `baml-cli test` command is the primary tool for validating BAML function definitions, syntax, and type-safety. It is used in both Python and TypeScript environments. [workshops/2025-07-16/CLAUDE.md:58]()

### Log Capture Validation
BAML logs are emitted via FFI to `stderr`. In notebook environments, special handling is required to capture these for students. The `analyze_log_capture.py` script validates this by searching for specific markers:

```python
# Look for the specific BAML log pattern in notebook outputs
if '---Parsed Response (class DoneForNow)---' in text:
    found_log_pattern = True
```
Sources: [workshops/2025-07-16/hack/analyze_log_capture.py:32-37]()

### Log Capture Flow
```mermaid
graph TD
    subgraph "Code_Entity_Space"
        A["run_with_baml_logs()"] --> B["IPython.utils.capture_output"]
        B --> C["BAML Rust FFI"]
        C --> D["stderr"]
        D --> E["Cell Output JSON"]
    end
    
    subgraph "Validation_Space"
        E --> F["analyze_log_capture.py"]
        F --> G["Test Pass/Fail"]
    end
```
Sources: [workshops/2025-07-16/hack/testing.md:252-258](), [workshops/2025-07-16/hack/analyze_log_capture.py:9-48]()

## TypeScript/JavaScript Validation

TypeScript implementations use standard Node.js testing infrastructure with type checking and linting.

### Development Dependencies
Workshop TypeScript projects include comprehensive development tooling to ensure code quality:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| `@typescript-eslint/eslint-plugin` | TypeScript-specific linting rules | ESLint integration |
| `@typescript-eslint/parser` | TypeScript parsing for ESLint | AST analysis |
| `tsx` | TypeScript execution | Development runtime |

Sources: [workshops/2025-05/sections/05-human-tools/package.json:14-18]()

### BAML TypeScript Integration
BAML TypeScript bindings are included via `@boundaryml/baml` with platform-specific native binaries (e.g., `baml-darwin-arm64`, `baml-linux-x64-gnu`). These are validated during the build process to ensure the correct binary is available for the host OS. [workshops/2025-05/sections/05-human-tools/package-lock.json:22-44]()

## Contributor Validation
The project includes a `contributors_markdown.py` tool located in `hack/contributors_markdown/`. This script automates the generation of contributor lists from git history, ensuring that the documentation accurately reflects project contributions.

Sources: [hack/contributors_markdown/README.md:1-5]()

---

# Page: Implementation Guide

# Implementation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/factor-01-natural-language-to-tool-calls.md](content/factor-01-natural-language-to-tool-calls.md)
- [content/factor-02-own-your-prompts.md](content/factor-02-own-your-prompts.md)
- [content/factor-03-own-your-context-window.md](content/factor-03-own-your-context-window.md)
- [content/factor-04-tools-are-structured-outputs.md](content/factor-04-tools-are-structured-outputs.md)
- [content/factor-05-unify-execution-state.md](content/factor-05-unify-execution-state.md)
- [content/factor-06-launch-pause-resume.md](content/factor-06-launch-pause-resume.md)
- [content/factor-07-contact-humans-with-tools.md](content/factor-07-contact-humans-with-tools.md)
- [content/factor-08-own-your-control-flow.md](content/factor-08-own-your-control-flow.md)
- [content/factor-09-compact-errors.md](content/factor-09-compact-errors.md)
- [packages/create-12-factor-agent/template/.gitignore](packages/create-12-factor-agent/template/.gitignore)
- [packages/create-12-factor-agent/template/baml_src/agent.baml](packages/create-12-factor-agent/template/baml_src/agent.baml)
- [packages/create-12-factor-agent/template/baml_src/tool_calculator.baml](packages/create-12-factor-agent/template/baml_src/tool_calculator.baml)
- [packages/create-12-factor-agent/template/package-lock.json](packages/create-12-factor-agent/template/package-lock.json)
- [packages/create-12-factor-agent/template/package.json](packages/create-12-factor-agent/template/package.json)
- [packages/create-12-factor-agent/template/src/agent.ts](packages/create-12-factor-agent/template/src/agent.ts)
- [packages/create-12-factor-agent/template/src/cli.ts](packages/create-12-factor-agent/template/src/cli.ts)
- [packages/create-12-factor-agent/template/src/index.ts](packages/create-12-factor-agent/template/src/index.ts)
- [packages/create-12-factor-agent/template/src/server.ts](packages/create-12-factor-agent/template/src/server.ts)
- [packages/create-12-factor-agent/template/src/state.ts](packages/create-12-factor-agent/template/src/state.ts)

</details>



This guide provides practical implementation patterns for building 12-factor agents in production environments. It covers core architectural patterns, code structures, and integration techniques demonstrated in the project scaffolding and core principles.

For conceptual understanding of the 12-factor methodology, see [12-Factor Agents Overview](#1). For specific factor implementations, see [The 12 Factors](#3). For step-by-step tutorials, see [Workshop Tutorials](#6).

## Core Implementation Architecture

The 12-factor agent system is built around three fundamental components that work together to create a reliable, stateful agent execution environment.

### Thread-Based State Management

The `Thread` class serves as the central state container for all agent interactions, implementing Factor 5 (Unify Execution State) by storing both business logic state and execution history in a single event stream.

```mermaid
graph TD
    A["User Input"] --> B["Thread.events"]
    B --> C["Thread.serializeForLLM()"]
    C --> D["BAML DetermineNextStep"]
    D --> E["tool_call Event"]
    E --> F["handleNextStep()"]
    F --> G["tool_response Event"]
    G --> B
    D --> H["done_for_now Event"]
```

**Thread State Management Architecture**

The `Thread` class maintains an event log where each interaction is stored as a structured event. In the provided template, this appears as `Thread.events: Event[]` where each event has a `type` and `data` field [packages/create-12-factor-agent/template/src/agent.ts:3-10]().

The serialization method `Thread.serializeForLLM()` converts the event stream into a format suitable for LLM consumption, often using XML-style tags to wrap event data for optimal attention efficiency (Factor 3: Own Your Context Window) [packages/create-12-factor-agent/template/src/agent.ts:16-32]().

Sources: [packages/create-12-factor-agent/template/src/agent.ts:3-47](), [content/factor-03-own-your-context-window.md:120-140]()

### BAML Integration Pattern

BAML (Boundary Markup Language) serves as the primary interface between natural language processing and structured tool execution, implementing Factor 1 (Natural Language to Tool Calls) and Factor 4 (Tools are Structured Outputs).

```mermaid
graph LR
    A["Natural Language Input"] --> B["BAML DetermineNextStep"]
    B --> C["Structured Tool Call (Union)"]
    C --> D["handleNextStep()"]
    D --> E["Structured Response"]
    E --> F["Thread Update"]
    F --> B
```

**BAML Function Flow**

BAML functions like `DetermineNextStep` take serialized thread context and return strongly-typed tool calls or completion signals. The function signature typically returns a union of possible tool classes [packages/create-12-factor-agent/template/baml_src/agent.baml:30-32]().

For details, see [BAML Integration](#5.1).

Sources: [packages/create-12-factor-agent/template/baml_src/agent.baml:30-58](), [content/factor-02-own-your-prompts.md:36-67]()

### Agent Loop Execution

The `agentLoop` function implements the core execution pattern, continuously processing tool calls until reaching a terminal state.

```mermaid
stateDiagram-v2
    [*] --> SerializeThread
    SerializeThread --> CallBAML : b.DetermineNextStep()
    CallBAML --> CheckIntent
    CheckIntent --> ExecuteTool : Calculator Intent
    CheckIntent --> PauseForHuman : Human/Scary Intent  
    CheckIntent --> Terminate : done_for_now
    ExecuteTool --> UpdateThread
    UpdateThread --> SerializeThread
    PauseForHuman --> [*] : Return Thread
    Terminate --> [*] : Return Thread
```

**Agent Loop State Machine**

The execution follows a deterministic state machine where the `while(true)` loop:
1. Calls BAML `DetermineNextStep` with `thread.serializeForLLM()` [packages/create-12-factor-agent/template/src/agent.ts:90-91]().
2. Pushes the `tool_call` to the thread [packages/create-12-factor-agent/template/src/agent.ts:94-97]().
3. Routes based on `nextStep.intent`. Terminal or high-stakes intents (like `divide`) cause the loop to return, effectively pausing for external intervention [packages/create-12-factor-agent/template/src/agent.ts:99-112]().

Sources: [packages/create-12-factor-agent/template/src/agent.ts:89-114](), [content/factor-08-own-your-control-flow.md:27-69]()

## Tool System Implementation

Tools are implemented as structured outputs from LLMs. This approach provides type safety and enables sophisticated routing logic without hidden framework abstractions.

### Tool Definition Pattern

Tools are defined as BAML classes with intent discriminators:

```mermaid
classDiagram
    class CalculatorTools {
        <<union>>
    }
    class AddTool {
        +string intent = "add"
        +int a
        +int b
    }
    class HumanTools {
        <<union>>
    }
    class ClarificationRequest {
        +string intent = "request_more_information"
        +string message
    }
    
    CalculatorTools --|> AddTool
    HumanTools --|> ClarificationRequest
```

**Tool Type Hierarchy**

Tool execution is handled through intent-based routing. In the implementation, `handleNextStep` uses a switch statement on `nextStep.intent` to perform the actual logic (e.g., math) and push a `tool_response` [packages/create-12-factor-agent/template/src/agent.ts:51-87]().

Sources: [packages/create-12-factor-agent/template/baml_src/agent.baml:1-29](), [packages/create-12-factor-agent/template/src/agent.ts:49-87]()

## Human-in-the-Loop Integration

Human integration is implemented as a special class of tools, following Factor 7 (Contact Humans with Tools).

### Human Interaction Patterns

The system supports multiple human interface channels. In the `cli.ts` implementation, `askHumanCLI` routes terminal intents to either an approval prompt or a message prompt [packages/create-12-factor-agent/template/src/cli.ts:67-93]().

For details, see [Human-in-the-Loop Integration](#5.3).

Sources: [packages/create-12-factor-agent/template/src/cli.ts:67-133](), [packages/create-12-factor-agent/template/src/server.ts:120-151]()

## Context Window Management

Context window management implements Factor 3 (Own Your Context Window) through configurable serialization strategies.

### Serialization Strategies

The `Thread` class in the template uses an XML-style format where event types wrap the data [packages/create-12-factor-agent/template/src/agent.ts:24-32](). This allows the LLM to easily distinguish between different turns in the conversation [content/factor-03-own-your-context-window.md:146-210]().

For details, see [Context Window Management](#5.4).

Sources: [packages/create-12-factor-agent/template/src/agent.ts:16-32](), [content/factor-03-own-your-context-window.md:73-112]()

## Server and API Implementation

Production deployments require HTTP API interfaces that support the Launch/Pause/Resume lifecycle (Factor 6).

### Server Architecture

The `server.ts` implementation uses Express to handle incoming events (like webhooks from HumanLayer). It follows an "outer loop" pattern:
1. Receive webhook event (e.g., `conversation.created` or `human_contact.completed`) [packages/create-12-factor-agent/template/src/server.ts:72-89]().
2. Retrieve or create the `Thread` from the `ThreadStore` [packages/create-12-factor-agent/template/src/server.ts:70-89]().
3. Update thread with the human's response [packages/create-12-factor-agent/template/src/server.ts:92-110]().
4. Re-run the `innerLoop` (the agent loop) [packages/create-12-factor-agent/template/src/server.ts:114]().
5. Save state and trigger new human contacts if the agent pauses again [packages/create-12-factor-agent/template/src/server.ts:115-151]().

For details, see [Server and API Implementation](#5.5).

Sources: [packages/create-12-factor-agent/template/src/server.ts:59-154](), [packages/create-12-factor-agent/template/src/state.ts:15-49]()

## Testing and Validation

BAML provides built-in testing capabilities that enable validation of agent behavior across different conversation flows.

### BAML Test Structure

Tests define a specific thread state and assert that the LLM returns the correct intent or data [packages/create-12-factor-agent/template/baml_src/agent.baml:61-83](). This ensures that changes to prompts or schemas do not break expected agent logic.

Sources: [packages/create-12-factor-agent/template/baml_src/agent.baml:61-166]()

---

# Page: BAML Integration

# BAML Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/create-12-factor-agent/template/.gitignore](packages/create-12-factor-agent/template/.gitignore)
- [packages/create-12-factor-agent/template/baml_src/agent.baml](packages/create-12-factor-agent/template/baml_src/agent.baml)
- [packages/create-12-factor-agent/template/baml_src/tool_calculator.baml](packages/create-12-factor-agent/template/baml_src/tool_calculator.baml)
- [packages/create-12-factor-agent/template/package-lock.json](packages/create-12-factor-agent/template/package-lock.json)
- [packages/create-12-factor-agent/template/package.json](packages/create-12-factor-agent/template/package.json)
- [packages/create-12-factor-agent/template/src/agent.ts](packages/create-12-factor-agent/template/src/agent.ts)
- [packages/create-12-factor-agent/template/src/cli.ts](packages/create-12-factor-agent/template/src/cli.ts)
- [packages/create-12-factor-agent/template/src/index.ts](packages/create-12-factor-agent/template/src/index.ts)
- [packages/create-12-factor-agent/template/src/server.ts](packages/create-12-factor-agent/template/src/server.ts)
- [packages/create-12-factor-agent/template/src/state.ts](packages/create-12-factor-agent/template/src/state.ts)
- [workshops/2025-05-17/walkthrough/01-agent.baml](workshops/2025-05-17/walkthrough/01-agent.baml)
- [workshops/2025-05-17/walkthrough/02-agent.baml](workshops/2025-05-17/walkthrough/02-agent.baml)
- [workshops/2025-05-17/walkthrough/04-agent.baml](workshops/2025-05-17/walkthrough/04-agent.baml)
- [workshops/2025-05-17/walkthrough/04b-agent.baml](workshops/2025-05-17/walkthrough/04b-agent.baml)
- [workshops/2025-05-17/walkthrough/04c-agent.baml](workshops/2025-05-17/walkthrough/04c-agent.baml)
- [workshops/2025-05-17/walkthrough/05-agent.baml](workshops/2025-05-17/walkthrough/05-agent.baml)
- [workshops/2025-05-17/walkthrough/05b-agent.baml](workshops/2025-05-17/walkthrough/05b-agent.baml)
- [workshops/2025-05-17/walkthrough/05c-agent.baml](workshops/2025-05-17/walkthrough/05c-agent.baml)
- [workshops/2025-05-17/walkthrough/06-agent.baml](workshops/2025-05-17/walkthrough/06-agent.baml)
- [workshops/2025-05-17/walkthrough/07c-agent.baml](workshops/2025-05-17/walkthrough/07c-agent.baml)

</details>



This document covers the integration of BAML (Boundary Markup Language) for structured LLM interactions within 12-factor agents. BAML provides type-safe LLM function definitions, structured output parsing, and prompt management that enables reliable agent behavior.

BAML integration is a core implementation pattern for 12-Factor Agents, particularly supporting Factor 1 (Natural Language to Tool Calls), Factor 2 (Own your prompts), and Factor 4 (Tools are structured outputs).

## Overview

BAML integration serves as the foundation for implementing multiple 12-Factor Agent principles by providing:

- **Structured Output Definitions**: Type-safe classes that define tool calls and responses [packages/create-12-factor-agent/template/baml_src/agent.baml:1-24]().
- **LLM Client Management**: Configurable clients for different LLM providers [workshops/2025-05-17/walkthrough/01-agent.baml:6-12]().
- **Function Definitions**: Prompt templates with structured input/output contracts [packages/create-12-factor-agent/template/baml_src/agent.baml:30-58]().
- **Testing Framework**: Built-in test cases with assertions for validation [packages/create-12-factor-agent/template/baml_src/agent.baml:61-166]().
- **Context Window Management**: Optimized representations of conversation history via the `ctx.output_format` macro [workshops/2025-05-17/walkthrough/01-agent.baml:36]().

**BAML Integration in 12-Factor Agent Architecture**
```mermaid
graph TB
    subgraph "Agent_Components" ["12-Factor Agent Components"]
        Thread["Thread Management<br/>(Factor 3)"]
        Prompts["Prompt Management<br/>(Factor 2)"]
        Tools["Tool Definitions<br/>(Factor 4)"]
        HumanInteraction["Human Interaction<br/>(Factor 7)"]
        ContextWindow["Context Window<br/>(Factor 3)"]
    end
    
    subgraph "BAML_Components" ["BAML Implementation"]
        BAMLClasses["BAML Classes<br/>(DoneForNow, CalculatorTools)"]
        BAMLFunctions["BAML Functions<br/>(DetermineNextStep)"]
        BAMLClients["BAML Clients<br/>(Qwen3, OpenAI/gpt-4o)"]
        BAMLTests["BAML Tests<br/>(HelloWorld, MathOperation)"]
    end
    
    Tools --> BAMLClasses
    Prompts --> BAMLFunctions
    ContextWindow --> BAMLFunctions
    HumanInteraction --> BAMLClasses
    
    BAMLClasses --> AgentLoop["Agent Loop<br/>(src/agent.ts)"]
    BAMLFunctions --> AgentLoop
    BAMLClients --> BAMLFunctions
    BAMLTests --> BAMLFunctions
    
    Thread --> AgentLoop
```
Sources: [packages/create-12-factor-agent/template/src/agent.ts:89-114](), [packages/create-12-factor-agent/template/baml_src/agent.baml:1-58]()

## BAML Architecture

The integration bridges the "Natural Language Space" (prompts) to the "Code Entity Space" (TypeScript classes and functions).

**BAML Component Architecture in 12-Factor Agents**
```mermaid
graph TB
    subgraph "BAML_Core" ["BAML Core Components"]
        Classes["Classes<br/>• DoneForNow<br/>• ClarificationRequest<br/>• CalculatorTools"]
        Clients["LLM Clients<br/>• Qwen3<br/>• OpenAI/gpt-4o"]
        Functions["Functions<br/>• DetermineNextStep"]
        Tests["Test Cases<br/>• HelloWorld<br/>• MathOperation<br/>• LongMath"]
    end
    
    subgraph "LLM_Providers" ["LLM Provider Layer"]
        OpenAIGeneric["openai-generic provider"]
        BasetenAPI["Baseten API"]
        OpenAIAPI["OpenAI API"]
    end
    
    subgraph "Agent_Runtime" ["Agent Runtime"]
        ThreadState["Thread State<br/>(src/agent.ts:Thread)"]
        AgentLoop["Agent Loop<br/>(src/agent.ts:agentLoop)"]
        ToolExecution["Tool Execution<br/>(src/agent.ts:handleNextStep)"]
    end
    
    Classes --> Functions
    Clients --> Functions
    Functions --> Tests
    
    Clients --> OpenAIGeneric
    OpenAIGeneric --> BasetenAPI
    OpenAIGeneric --> OpenAIAPI
    
    Functions --> AgentLoop
    ThreadState --> Functions
    Functions --> ToolExecution
    
    AgentLoop --> ThreadState
```
Sources: [packages/create-12-factor-agent/template/src/agent.ts:8-114](), [workshops/2025-05-17/walkthrough/01-agent.baml:6-38]()

**BAML Integration in Request-Response Flow**
```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLI Interface<br/>(src/cli.ts)"
    participant Agent as "Agent Loop<br/>(src/agent.ts:agentLoop)"
    participant Thread as "Thread Object<br/>(src/agent.ts:Thread)"
    participant BAML as "BAML Client<br/>(DetermineNextStep)"
    participant LLM as "LLM Provider"
    participant Tools as "Tool Handlers"
    
    User->>CLI: Input message
    CLI->>Agent: Process input
    Agent->>Thread: Add user_input event
    
    loop Until done_for_now
        Agent->>BAML: Call DetermineNextStep
        BAML->>Thread: Format thread context
        BAML->>LLM: Send prompt
        LLM-->>BAML: Structured response
        BAML-->>Agent: Return tool call
        
        alt Tool Call
            Agent->>Tools: Execute tool
            Tools-->>Agent: Tool result
            Agent->>Thread: Add tool_response event
        else Human Request
            Agent->>CLI: Request clarification
            CLI->>User: Display request
            User-->>CLI: Provide clarification
            CLI->>Agent: Forward response
            Agent->>Thread: Add human_response event
        else Done
            Agent->>CLI: Return final message
            CLI->>User: Display result
        end
    end
```
Sources: [packages/create-12-factor-agent/template/src/agent.ts:89-114](), [packages/create-12-factor-agent/template/src/cli.ts:10-37]()

## Structured Output Classes

BAML classes define the structured outputs that LLMs can return, implementing Factor 4 (Tools are structured outputs). Each class represents a specific tool or action the agent can take.

**Structured Output Class Hierarchy**
```mermaid
classDiagram
    class CalculatorTools {
        <<union type>>
    }
    class HumanTools {
        <<union type>>
    }
    class Add {
        intent: "add"
        a: number
        b: number
    }
    class Subtract {
        intent: "subtract"
        a: number
        b: number
    }
    class Multiply {
        intent: "multiply"
        a: number
        b: number
    }
    class Divide {
        intent: "divide"
        a: number
        b: number
    }
    class ClarificationRequest {
        intent: "request_more_information"
        message: string
    }
    class DoneForNow {
        intent: "done_for_now"
        message: string
    }
    
    CalculatorTools <|-- Add
    CalculatorTools <|-- Subtract
    CalculatorTools <|-- Multiply
    CalculatorTools <|-- Divide
    
    HumanTools <|-- ClarificationRequest
    HumanTools <|-- DoneForNow
```
Sources: [packages/create-12-factor-agent/template/baml_src/agent.baml:1-29](), [packages/create-12-factor-agent/template/baml_src/tool_calculator.baml]()

### Basic Output Classes

The foundational output class provides completion signaling:

| Class | Intent | Purpose |
|-------|---------|---------|
| `DoneForNow` | `"done_for_now"` | Signals task completion with user message |

Example from [workshops/2025-05-17/walkthrough/01-agent.baml:1-4]():
```baml
class DoneForNow {
  intent "done_for_now"
  message string 
}
```

### Human Interaction Classes

Human tools enable asynchronous human-in-the-loop workflows [packages/create-12-factor-agent/template/baml_src/agent.baml:1-17]():

| Class | Intent | Purpose |
|-------|---------|---------|
| `ClarificationRequest` | `"request_more_information"` | Requests human clarification |
| `RequestApprovalFromManager` | `"request_approval_from_manager"` | Escalates for manager approval |

The union type pattern allows flexible tool selection as shown in [packages/create-12-factor-agent/template/baml_src/agent.baml:26]():
```baml
type HumanTools = ClarificationRequest | DoneForNow | RequestApprovalFromManager
```

## LLM Client Configuration

BAML clients abstract LLM provider differences and enable easy switching between models. The configuration supports Factor 2 (Own your prompts) by providing direct control over model selection and parameters.

### Client Definition Pattern

All workshop examples use a consistent client pattern as seen in [workshops/2025-05-17/walkthrough/01-agent.baml:6-12]():

```baml
client<llm> Qwen3 {
  provider "openai-generic"
  options {
    base_url env.BASETEN_BASE_URL
    api_key env.BASETEN_API_KEY 
  }
}
```

### Provider Flexibility

The codebase demonstrates provider switching capabilities with commented alternatives in [packages/create-12-factor-agent/template/baml_src/agent.baml:33]():
```baml
client "openai/gpt-4o"
```

## Function Definitions

BAML functions define the core agent decision-making logic, implementing the primary agentic loop where the LLM determines the next action based on thread context.

### Core Function Pattern

The `DetermineNextStep` function represents the heart of the agentic loop, as defined in [packages/create-12-factor-agent/template/baml_src/agent.baml:30-58]():

```baml
function DetermineNextStep(
    thread: string 
) -> HumanTools | CalculatorTools | CustomerSupportTools {
    client "openai/gpt-4o"

    prompt #"
        {{ _.role("system") }}

        You are a helpful assistant that can help with tasks.

        {{ _.role("user") }}

        You are working on the following thread:

        {{ thread }}

        What should the next step be?

        {{ ctx.output_format }}
        ...
    "#
}
```

This function is called from the agent loop implementation in [packages/create-12-factor-agent/template/src/agent.ts:91]():
`const nextStep = await b.DetermineNextStep(thread.serializeForLLM());`

## Testing and Validation

BAML's integrated testing framework ensures reliable agent behavior through comprehensive test cases with assertions. This testing approach is critical for implementing Factor 1 (Natural Language to Tool Calls) reliably.

### Key Test Patterns

1. **Intent Validation**: Ensures correct tool selection as in [packages/create-12-factor-agent/template/baml_src/agent.baml:70]():
   ```baml
   @@assert(intent, {{this.intent == "request_more_information"}})
   ```

2. **Parameter Validation**: Verifies correct parameter extraction as in [packages/create-12-factor-agent/template/baml_src/agent.baml:164-165]():
   ```baml
   @@assert(b, {{this.a == 3}})
   @@assert(a, {{this.b == 12}})
   ```

3. **Context Format Evolution**: The codebase demonstrates moving from JSON to XML-like tagging for thread serialization [packages/create-12-factor-agent/template/src/agent.ts:24-32]().

XML representation from [packages/create-12-factor-agent/template/baml_src/agent.baml:149-161]():
```baml
thread #"
    <user_input>
    can you multiply 3 and FD*(#F&& ?
    </user_input>

    <request_more_information>
    message: ...
    </request_more_information>

    <human_response>
    lets try 12 instead
    </human_response>
  "#
```

Sources: [packages/create-12-factor-agent/template/baml_src/agent.baml:61-166](), [packages/create-12-factor-agent/template/src/agent.ts:24-32](), [workshops/2025-05-17/walkthrough/07c-agent.baml:59-164]()

---

# Page: Thread and Event Management

# Thread and Event Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/factor-01-natural-language-to-tool-calls.md](content/factor-01-natural-language-to-tool-calls.md)
- [content/factor-02-own-your-prompts.md](content/factor-02-own-your-prompts.md)
- [content/factor-03-own-your-context-window.md](content/factor-03-own-your-context-window.md)
- [content/factor-04-tools-are-structured-outputs.md](content/factor-04-tools-are-structured-outputs.md)
- [content/factor-05-unify-execution-state.md](content/factor-05-unify-execution-state.md)
- [content/factor-06-launch-pause-resume.md](content/factor-06-launch-pause-resume.md)
- [content/factor-07-contact-humans-with-tools.md](content/factor-07-contact-humans-with-tools.md)
- [content/factor-08-own-your-control-flow.md](content/factor-08-own-your-control-flow.md)
- [content/factor-09-compact-errors.md](content/factor-09-compact-errors.md)
- [packages/create-12-factor-agent/template/.gitignore](packages/create-12-factor-agent/template/.gitignore)
- [packages/create-12-factor-agent/template/baml_src/agent.baml](packages/create-12-factor-agent/template/baml_src/agent.baml)
- [packages/create-12-factor-agent/template/baml_src/tool_calculator.baml](packages/create-12-factor-agent/template/baml_src/tool_calculator.baml)
- [packages/create-12-factor-agent/template/package-lock.json](packages/create-12-factor-agent/template/package-lock.json)
- [packages/create-12-factor-agent/template/package.json](packages/create-12-factor-agent/template/package.json)
- [packages/create-12-factor-agent/template/src/agent.ts](packages/create-12-factor-agent/template/src/agent.ts)
- [packages/create-12-factor-agent/template/src/cli.ts](packages/create-12-factor-agent/template/src/cli.ts)
- [packages/create-12-factor-agent/template/src/index.ts](packages/create-12-factor-agent/template/src/index.ts)
- [packages/create-12-factor-agent/template/src/server.ts](packages/create-12-factor-agent/template/src/server.ts)
- [packages/create-12-factor-agent/template/src/state.ts](packages/create-12-factor-agent/template/src/state.ts)
- [workshops/2025-05-17/.gitignore](workshops/2025-05-17/.gitignore)
- [workshops/2025-05-17/walkthrough.md](workshops/2025-05-17/walkthrough.md)
- [workshops/2025-05-17/walkthrough.yaml](workshops/2025-05-17/walkthrough.yaml)
- [workshops/2025-05/sections/01-cli-and-agent/README.md](workshops/2025-05/sections/01-cli-and-agent/README.md)
- [workshops/2025-05/sections/11-humanlayer-approval/README.md](workshops/2025-05/sections/11-humanlayer-approval/README.md)
- [workshops/2025-05/sections/final/README.md](workshops/2025-05/sections/final/README.md)
- [workshops/2025-05/walkthrough.md](workshops/2025-05/walkthrough.md)
- [workshops/2025-05/walkthrough.yaml](workshops/2025-05/walkthrough.yaml)
- [workshops/2025-05/walkthrough/06-agent.baml](workshops/2025-05/walkthrough/06-agent.baml)

</details>



This document covers the thread and event management system that implements conversation state tracking and context window management in 12-factor agents. The system provides a unified approach to storing both execution state and business state as a sequence of events, implementing [Factor 5: Unify execution state and business state](https://github.com/humanlayer/12-factor-agents/blob/main/content/factor-05-unify-execution-state.md) and supporting [Factor 3: Own your context window](https://github.com/humanlayer/12-factor-agents/blob/main/content/factor-03-own-your-context-window.md).

## Core Architecture

The thread and event management system centers around two primary abstractions: the `Thread` class for managing conversation state and the `Event` interface for representing discrete actions and responses within a conversation.

### Thread Class Structure

The `Thread` class serves as the primary container for conversation state, maintaining an ordered sequence of events that represent the complete interaction history.

```mermaid
classDiagram
    class Thread {
        +Event[] events
        +constructor(events)
        +serializeForLLM() string
        +serializeOneEvent(event) string
        +awaitingHumanResponse() boolean
        +awaitingHumanApproval() boolean
        +lastEvent() Event
    }
    
    class Event {
        +string type
        +any data
    }
    
    class ThreadStore {
        <<interface>>
        +create(thread) Promise~string~
        +get(id) Promise~Thread~
        +update(id, thread) Promise~void~
    }
    
    class FileSystemThreadStore {
        -string threadsDir
        +create(thread) Promise~string~
        +get(id) Promise~Thread~
        +update(id, thread) Promise~void~
    }
    
    Thread "1" *-- "*" Event : contains
    ThreadStore <|.. FileSystemThreadStore : implements
    ThreadStore ..> Thread : manages
```

**Thread Lifecycle and State Management**
```mermaid
stateDiagram-v2
    [*] --> "Created" : "new Thread(events)"
    "Created" --> "Processing" : "agentLoop(thread)"
    "Processing" --> "AwaitingHuman" : "request_more_information"
    "Processing" --> "AwaitingApproval" : "scary_tool (e.g. divide)"
    "Processing" --> "Completed" : "done_for_now"
    "AwaitingHuman" --> "Processing" : "human_response event"
    "AwaitingApproval" --> "Processing" : "approval/rejection event"
    "Completed" --> [*]
    
    note right of "Processing" : "Events continuously appended to thread.events"
    note right of "AwaitingHuman" : "Thread paused, waiting for external trigger"
```

Sources: [packages/create-12-factor-agent/template/src/agent.ts:8-47](), [packages/create-12-factor-agent/template/src/state.ts:7-11]()

## Event Types and Structure

Events represent discrete actions, responses, and state transitions. In the 12-factor model, "execution state" (what the agent is doing) and "business state" (what has happened in the real world) are unified into this single event log [content/factor-05-unify-execution-state.md:3-10]().

### Standard Event Types

| Event Type | Purpose | Implementation Detail |
|------------|---------|-----------------------|
| `user_input` | Initial message from the user | Set in `cliOuterLoop` [packages/create-12-factor-agent/template/src/cli.ts:12-12]() |
| `tool_call` | LLM requesting a tool execution | Pushed in `agentLoop` [packages/create-12-factor-agent/template/src/agent.ts:94-97]() |
| `tool_response` | Result of a tool execution | Result of `handleNextStep` [packages/create-12-factor-agent/template/src/agent.ts:57-60]() |
| `human_response` | Feedback or data from a human | Injected via server/CLI [packages/create-12-factor-agent/template/src/server.ts:104-110]() |
| `conversation.created` | Webhook trigger for new chat | Handled in `outerLoop` [packages/create-12-factor-agent/template/src/server.ts:73-75]() |

### Event Flow in Agent Execution

```mermaid
sequenceDiagram
    participant U as "User/Trigger"
    participant T as "Thread (src/agent.ts)"
    participant AL as "agentLoop (src/agent.ts)"
    participant B as "BAML (DetermineNextStep)"
    participant Tool as "Tool Execution"

    U->>T: "new Thread([{type: 'user_input', data: msg}])"
    T->>AL: "agentLoop(thread)"
    loop "While Next Step is Tool"
        AL->>T: "serializeForLLM()"
        T-->>AL: "Serialized XML/String"
        AL->>B: "b.DetermineNextStep(serialized)"
        B-->>AL: "ToolCall (e.g. AddTool)"
        AL->>T: "push({type: 'tool_call', data: nextStep})"
        AL->>Tool: "handleNextStep(nextStep, thread)"
        Tool->>T: "push({type: 'tool_response', data: result})"
    end
    AL-->>U: "Thread (Paused/Done)"
```

Sources: [packages/create-12-factor-agent/template/src/agent.ts:89-114](), [packages/create-12-factor-agent/template/src/cli.ts:10-21]()

## Context Window Serialization

The `Thread` class implements `serializeForLLM()` to transform the internal event log into a prompt-friendly format. This allows developers to "own their context window" by defining exactly how history is presented to the LLM [content/factor-03-own-your-context-window.md:3-8]().

### XML Serialization Implementation

The template implementation uses a pseudo-XML format where event types or tool intents become tags. This format is highly effective for modern LLMs to distinguish between different turns and data types.

```typescript
// packages/create-12-factor-agent/template/src/agent.ts:24-32
serializeOneEvent(e: Event) {
    return this.trimLeadingWhitespace(`
        <${e.data?.intent || e.type}>
        ${
        typeof e.data !== 'object' ? e.data :
        Object.keys(e.data).filter(k => k !== 'intent').map(k => `${k}: ${e.data[k]}`).join("\n")}
        </${e.data?.intent || e.type}>
    `)
}
```

### Example Context Window Output
```xml
<user_input>
Can you multiply 3 and 4?
</user_input>

<multiply>
a: 3
b: 4
</multiply>

<tool_response>
12
</tool_response>
```
Sources: [packages/create-12-factor-agent/template/src/agent.ts:16-32](), [content/factor-03-own-your-context-window.md:143-180]()

## State Persistence: ThreadStore

The `ThreadStore` interface enables the "Launch/Pause/Resume" pattern [content/factor-06-launch-pause-resume.md:3-5](). Because the agent is a stateless reducer of its event history, we can save the thread to disk/DB and resume it later from any trigger.

### FileSystemThreadStore Implementation

The `FileSystemThreadStore` saves two files for every thread: a `.json` file for machine-readable state and a `.txt` file containing the `serializeForLLM()` output for easy debugging.

```mermaid
graph LR
    subgraph "ThreadStore (src/state.ts)"
        Create["create(thread)"]
        Update["update(id, thread)"]
        Get["get(id)"]
    end

    subgraph "File System (.threads/)"
        JSON[".json (Full Event Log)"]
        TXT[".txt (LLM View)"]
    end

    Create --> JSON
    Create --> TXT
    Update --> JSON
    Update --> TXT
    Get <--> JSON
```

Sources: [packages/create-12-factor-agent/template/src/state.ts:15-49]()

## Integration with Server and CLI

Thread management is the bridge between the "Inner Loop" (agent logic) and the "Outer Loop" (IO/Persistence).

### Server-Side Persistence Pattern
In a production server environment, the thread ID is passed through metadata (e.g., in HumanLayer `state` objects) so that the agent can be resumed when a webhook arrives.

```typescript
// packages/create-12-factor-agent/template/src/server.ts:76-88
case "human_contact.completed":
case "function_call.completed":
    threadId = body.event.spec.state?.thread_id;
    if (!threadId) { notFound(res); return; }
    thread = store.get(threadId); // Resume state from store
```

### CLI Loop Pattern
The CLI implementation demonstrates a continuous loop where the thread is updated in the store after every agent turn.

```typescript
// packages/create-12-factor-agent/template/src/cli.ts:21-22
let newThread = await agentLoop(thread);
await threadStore.update(threadId, newThread);
```

Sources: [packages/create-12-factor-agent/template/src/server.ts:59-110](), [packages/create-12-factor-agent/template/src/cli.ts:10-37]()

---

# Page: Human-in-the-Loop Integration

# Human-in-the-Loop Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [Makefile](Makefile)
- [drafts/a2h-spec.md](drafts/a2h-spec.md)
- [drafts/ah2-openapi.json](drafts/ah2-openapi.json)
- [workshops/2025-05-17/.gitignore](workshops/2025-05-17/.gitignore)
- [workshops/2025-05-17/walkthrough.md](workshops/2025-05-17/walkthrough.md)
- [workshops/2025-05-17/walkthrough.yaml](workshops/2025-05-17/walkthrough.yaml)
- [workshops/2025-05/sections/01-cli-and-agent/README.md](workshops/2025-05/sections/01-cli-and-agent/README.md)
- [workshops/2025-05/sections/11-humanlayer-approval/README.md](workshops/2025-05/sections/11-humanlayer-approval/README.md)
- [workshops/2025-05/sections/final/README.md](workshops/2025-05/sections/final/README.md)
- [workshops/2025-05/walkthrough.md](workshops/2025-05/walkthrough.md)
- [workshops/2025-05/walkthrough.yaml](workshops/2025-05/walkthrough.yaml)
- [workshops/2025-05/walkthrough/06-agent.baml](workshops/2025-05/walkthrough/06-agent.baml)
- [workshops/2025-05/walkthrough/08-server.ts](workshops/2025-05/walkthrough/08-server.ts)
- [workshops/2025-05/walkthrough/09-server.ts](workshops/2025-05/walkthrough/09-server.ts)
- [workshops/2025-05/walkthrough/10-server.ts](workshops/2025-05/walkthrough/10-server.ts)
- [workshops/2025-05/walkthrough/11-cli.ts](workshops/2025-05/walkthrough/11-cli.ts)
- [workshops/2025-05/walkthrough/11-email-custom.png](workshops/2025-05/walkthrough/11-email-custom.png)
- [workshops/2025-05/walkthrough/11b-cli.ts](workshops/2025-05/walkthrough/11b-cli.ts)
- [workshops/2025-05/walkthrough/11c-cli.ts](workshops/2025-05/walkthrough/11c-cli.ts)
- [workshops/2025-05/walkthrough/12-1-server-init.ts](workshops/2025-05/walkthrough/12-1-server-init.ts)
- [workshops/2025-05/walkthrough/12-server.ts](workshops/2025-05/walkthrough/12-server.ts)
- [workshops/2025-05/walkthrough/12a-server.ts](workshops/2025-05/walkthrough/12a-server.ts)
- [workshops/2025-05/walkthrough/12aa-server.ts](workshops/2025-05/walkthrough/12aa-server.ts)
- [workshops/2025-05/walkthrough/12b-server.ts](workshops/2025-05/walkthrough/12b-server.ts)

</details>



This document covers the implementation patterns and code structures for integrating human interaction into 12-factor agents. It focuses on the technical mechanics of how agents request, receive, and process human input through various channels including CLI, HTTP APIs, and external services like HumanLayer.

For information about the theoretical foundations of human integration as a design principle, see [Factor 7: Contact humans with tool calls](#3.7). For broader context on agent state management, see [Thread and Event Management](#5.2).

## Integration Patterns Overview

The 12-factor agents framework supports three primary patterns for human-in-the-loop integration, each suited to different deployment scenarios and user experience requirements.

```mermaid
graph TB
    subgraph "Human Integration Patterns"
        [A_CLI_Integration] --> [A1_askHumanCLI]
        [A_CLI_Integration] --> [A2_readline_interface]
        
        [B_Server_Integration] --> [B1_POST_thread_id_response]
        [B_Server_Integration] --> [B2_ThreadStore_persistence]
        
        [C_HumanLayer_Integration] --> [C1_humanlayer_SDK]
        [C_HumanLayer_Integration] --> [C2_email_Slack_channels]
        [C_HumanLayer_Integration] --> [C3_webhook_callbacks]
    end
    
    subgraph "Core Components"
        [D_Thread_awaitingHumanResponse]
        [E_Thread_awaitingHumanApproval]
        [F_agentLoop]
    end
    
    [A1_askHumanCLI] --> [D_Thread_awaitingHumanResponse]
    [B1_POST_thread_id_response] --> [D_Thread_awaitingHumanResponse]
    [C1_humanlayer_SDK] --> [D_Thread_awaitingHumanResponse]
    [D_Thread_awaitingHumanResponse] --> [F_agentLoop]
    [E_Thread_awaitingHumanApproval] --> [F_agentLoop]
```

**Diagram: Human Integration Architecture Overview**

Sources: [workshops/2025-05/walkthrough/11-cli.ts:38-44](), [workshops/2025-05/walkthrough/10-server.ts:60-91](), [workshops/2025-05/walkthrough/12-server.ts:12-28]()

## Thread State Management for Human Interaction

All human interaction in 12-factor agents is mediated through the `Thread` class, which provides methods to track when human input is required and what type of input is expected.

```mermaid
graph LR
    subgraph "Thread State Methods"
        [A_Thread_awaitingHumanResponse] --> [A1_Checks_for_request_more_information]
        [B_Thread_awaitingHumanApproval] --> [B1_Checks_for_pending_tool_approval]
    end
    
    subgraph "Event Types"
        [C_human_response] --> [C1_User_clarification_answer]
        [D_tool_response] --> [D1_Approval_denial_feedback]
    end
    
    [A1_Checks_for_request_more_information] --> [C_human_response]
    [B1_Checks_for_pending_tool_approval] --> [D_tool_response]
```

**Diagram: Thread State Management for Human Interaction**

The `Thread` class exposes two key methods for determining human interaction requirements:

| Method | Purpose | Event Trigger |
|--------|---------|---------------|
| `awaitingHumanResponse()` | Detects when agent needs clarification | `request_more_information` intent |
| `awaitingHumanApproval()` | Detects when agent needs approval | Tool execution requiring approval |

Sources: [workshops/2025-05/walkthrough/10-server.ts:70-91](), [workshops/2025-05/walkthrough/12-server.ts:45-57]()

## CLI Integration Pattern

The CLI integration pattern provides immediate, synchronous human interaction through terminal input/output. This pattern is implemented through the `cli()` function and `askHuman()` routing logic.

```mermaid
graph TD
    [A_cli_func] --> [B_agentLoop_thread]
    [B_agentLoop_thread] --> [C_lastEvent_intent_check]
    [C_lastEvent_intent_check] -->|true| [D_askHuman_lastEvent]
    [D_askHuman_lastEvent] --> [E_HUMANLAYER_API_KEY_env_check]
    [E_HUMANLAYER_API_KEY_env_check] -->|false| [F_askHumanCLI_func]
    [E_HUMANLAYER_API_KEY_env_check] -->|true| [G_askHumanEmail_func]
    [F_askHumanCLI_func] --> [H_readline_question]
    [G_askHumanEmail_func] --> [I_hl_fetchHumanApproval]
    [H_readline_question] --> [J_Return_human_response_event]
    [I_hl_fetchHumanApproval] --> [J_Return_human_response_event]
    [J_Return_human_response_event] --> [B_agentLoop_thread]
    [C_lastEvent_intent_check] -->|false| [K_console_log_result]
```

**Diagram: CLI Integration Flow**

### CLI Implementation Details

The CLI pattern uses Node.js `readline` interface for synchronous user input:

```typescript
// CLI synchronous input pattern
const readline = require('readline').createInterface({
    input: process.stdin,
    output: process.stdout
});

return new Promise((resolve) => {
    readline.question(`${message}\n> `, (answer: string) => {
        resolve({ type: "human_response", data: answer });
    });
});
```

Sources: [workshops/2025-05/walkthrough/11-cli.ts:6-36](), [workshops/2025-05/walkthrough/11-cli.ts:46-56]()

## Server Integration Pattern

The server integration pattern supports asynchronous human interaction through HTTP APIs with persistent state management via `ThreadStore`.

```mermaid
graph TB
    subgraph "HTTP Endpoints"
        [A_POST_thread] --> [A1_Create_thread_agentLoop]
        [B_GET_thread_id] --> [B1_Retrieve_thread_state]
        [C_POST_thread_id_response] --> [C1_Process_human_input]
    end
    
    subgraph "State Management"
        [D_ThreadStore_create]
        [E_ThreadStore_get]
        [F_ThreadStore_update]
    end
    
    subgraph "Request Processing"
        [G_ApprovalPayload]
        [H_ResponsePayload]
    end
    
    [A1_Create_thread_agentLoop] --> [D_ThreadStore_create]
    [B1_Retrieve_thread_state] --> [E_ThreadStore_get]
    [C1_Process_human_input] --> [E_ThreadStore_get]
    [C1_Process_human_input] --> [F_ThreadStore_update]
    [C1_Process_human_input] --> [G_ApprovalPayload]
    [C1_Process_human_input] --> [H_ResponsePayload]
```

**Diagram: Server Integration Architecture**

### Payload Types for Human Input

The server pattern defines structured payload types for different kinds of human input:

| Payload Type | Purpose | Fields |
|--------------|---------|---------|
| `ApprovalPayload` | Tool execution approval | `approved: boolean`, `comment?: string` |
| `ResponsePayload` | General human response | `response: string` |

### Server Implementation Flow

1. **Thread Creation**: `POST /thread` creates new thread and runs `agentLoop()` [workshops/2025-05/walkthrough/10-server.ts:11-34]()
2. **State Persistence**: `ThreadStore` manages thread state across requests [workshops/2025-05/walkthrough/10-server.ts:9]()
3. **Human Response**: `POST /thread/:id/response` processes human input based on payload type [workshops/2025-05/walkthrough/10-server.ts:60-105]()
4. **State Updates**: Thread state updated and `agentLoop()` continues execution [workshops/2025-05/walkthrough/10-server.ts:95-97]()

Sources: [workshops/2025-05/walkthrough/10-server.ts:11-34](), [workshops/2025-05/walkthrough/10-server.ts:46-58](), [workshops/2025-05/walkthrough/10-server.ts:60-105]()

## HumanLayer Integration Pattern

The HumanLayer integration pattern enables human interaction through external communication channels (email, Slack) with webhook-based asynchronous processing.

```mermaid
graph TB
    subgraph "HumanLayer Setup"
        [A_getHumanlayer_func] --> [A1_HUMANLAYER_EMAIL_env]
        [A_getHumanlayer_func] --> [A2_HUMANLAYER_API_KEY_env]
        [A_getHumanlayer_func] --> [A3_humanlayer_client]
    end
    
    subgraph "Contact Creation"
        [B_thread_awaitingHumanResponse] --> [C_hl_createHumanContact]
        [C_hl_createHumanContact] --> [C1_spec_msg]
        [C_hl_createHumanContact] --> [C2_spec_state_thread_id]
    end
    
    subgraph "Webhook Processing"
        [D_POST_webhook] --> [D1_V1Beta2HumanContactCompleted]
        [D1_V1Beta2HumanContactCompleted] --> [D2_Extract_humanResponse]
        [D1_V1Beta2HumanContactCompleted] --> [D3_Extract_threadId]
        [D2_Extract_humanResponse] --> [E_Update_thread_with_response]
    end
    
    [A3_humanlayer_client] --> [C_hl_createHumanContact]
    [C2_spec_state_thread_id] --> [D3_Extract_threadId]
```

**Diagram: HumanLayer Integration Flow**

### HumanLayer Configuration

The HumanLayer client requires environment variables and contact channel configuration:

```typescript
const getHumanlayer = () => {
    const HUMANLAYER_EMAIL = process.env.HUMANLAYER_EMAIL;
    const HUMANLAYER_API_KEY = process.env.HUMANLAYER_API_KEY;
    
    return humanlayer({
        runId: `12fa-agent`,
        contactChannel: {
            email: { address: HUMANLAYER_EMAIL }
        }
    });
}
```

### Asynchronous Processing Pattern

HumanLayer integration supports fully asynchronous agent execution:

1. **Immediate Response**: `POST /thread` returns `{ status: "processing" }` immediately [workshops/2025-05/walkthrough/12-server.ts:60]()
2. **Background Processing**: Agent loop runs asynchronously in Promise [workshops/2025-05/walkthrough/12-server.ts:38]()
3. **Human Contact**: If human input needed, `createHumanContact()` triggers external notification [workshops/2025-05/walkthrough/12-server.ts:49]()
4. **Webhook Response**: Human response received via `POST /webhook` endpoint [workshops/2025-05/walkthrough/12-server.ts:78]()
5. **State Update**: Thread updated with human response and processing continues [workshops/2025-05/walkthrough/12b-server.ts:131-134]()

Sources: [workshops/2025-05/walkthrough/12-server.ts:12-28](), [workshops/2025-05/walkthrough/12-server.ts:30-61](), [workshops/2025-05/walkthrough/12-server.ts:77-98]()

## Event-Driven Human Interaction

All human interaction follows the event-driven architecture where human input is represented as specific event types in the thread event stream.

```mermaid
graph LR
    subgraph "Agent Events"
        [A_tool_call_attempted] --> [A1_intent_request_more_information]
        [A_tool_call_attempted] --> [B1_intent_divide_approval_needed]
    end
    
    subgraph "Human Events"
        [C_human_response_event] --> [C1_User_clarification_text]
        [D_tool_response_event] --> [D1_Approval_denial_result]
    end
    
    subgraph "Event Processing"
        [E_agentLoop_func] --> [F_Process_event_stream]
        [F_Process_event_stream] --> [G_Generate_next_agent_action]
    end
    
    [A1_intent_request_more_information] --> [C_human_response_event]
    [B1_intent_divide_approval_needed] --> [D_tool_response_event]
    [C_human_response_event] --> [E_agentLoop_func]
    [D_tool_response_event] --> [E_agentLoop_func]
```

**Diagram: Event-Driven Human Interaction Model**

### Human Response Event Creation

Different integration patterns create human response events using the same event structure:

| Integration Pattern | Event Creation Method |
|-------------------|---------------------|
| CLI | `{ type: "human_response", data: answer }` |
| Server API | `{ type: "human_response", data: body.response }` |
| HumanLayer | `{ type: "human_response", data: response.event.status?.response }` |

### Approval vs Response Events

The framework distinguishes between two types of human interaction:

- **Response Events**: For clarification or additional information (`human_response`) [workshops/2025-05/walkthrough/10-server.ts:71]()
- **Approval Events**: For approving/denying tool execution (`tool_response` with approval status) [workshops/2025-05/walkthrough/10-server.ts:78]()

Sources: [workshops/2025-05/walkthrough/11-cli.ts:54](), [workshops/2025-05/walkthrough/10-server.ts:71-74](), [workshops/2025-05/walkthrough/12-server.ts:83]()

## Webhook Integration for Asynchronous Processing

The webhook pattern enables fully asynchronous human interaction where the agent can be paused and resumed based on external human responses.

```mermaid
graph TB
    subgraph "Webhook Flow"
        [A_Agent_creates_human_contact] --> [B_External_notification_sent]
        [B_External_notification_sent] --> [C_Human_responds_via_email_Slack]
        [C_Human_responds_via_email_Slack] --> [D_POST_webhook_called]
        [D_POST_webhook_called] --> [E_Extract_response_from_V1Beta2HumanContactCompleted]
        [E_Extract_response_from_V1Beta2HumanContactCompleted] --> [F_Update_thread_with_human_response_event]
        [F_Update_thread_with_human_response_event] --> [G_Continue_agentLoop]
    end
    
    subgraph "State Validation"
        [H_Validate_threadId_exists]
        [I_Check_thread_awaitingHumanResponse]
        [J_Verify_response_data]
    end
    
    [D_POST_webhook_called] --> [H_Validate_threadId_exists]
    [H_Validate_threadId_exists] --> [I_Check_thread_awaitingHumanResponse]
    [I_Check_thread_awaitingHumanResponse] --> [J_Verify_response_data]
    [J_Verify_response_data] --> [E_Extract_response_from_V1Beta2HumanContactCompleted]
```

**Diagram: Webhook Processing Architecture**

### Webhook Response Structure

HumanLayer webhooks deliver responses using the `V1Beta2HumanContactCompleted` interface [workshops/2025-05/walkthrough/12b-server.ts:108]():

```typescript
type WebhookResponse = V1Beta2HumanContactCompleted;

const humanResponse: string = response.event.status?.response as string;
const threadId = response.event.spec.state?.thread_id;
```

### Webhook Validation Pattern

Webhook handlers implement validation to ensure response integrity:

1. **Thread ID Validation**: Verify `threadId` exists in webhook payload [workshops/2025-05/walkthrough/12-server.ts:85-88]()
2. **Thread State Validation**: Confirm thread is actually awaiting human response [workshops/2025-05/walkthrough/12-server.ts:95-97]()
3. **Response Data Validation**: Ensure response content is present [workshops/2025-05/walkthrough/12-server.ts:83]()

Sources: [workshops/2025-05/walkthrough/12-server.ts:77-98](), [workshops/2025-05/walkthrough/12b-server.ts:110-135]()

---

# Page: Context Window Management

# Context Window Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content/factor-01-natural-language-to-tool-calls.md](content/factor-01-natural-language-to-tool-calls.md)
- [content/factor-02-own-your-prompts.md](content/factor-02-own-your-prompts.md)
- [content/factor-03-own-your-context-window.md](content/factor-03-own-your-context-window.md)
- [content/factor-04-tools-are-structured-outputs.md](content/factor-04-tools-are-structured-outputs.md)
- [content/factor-05-unify-execution-state.md](content/factor-05-unify-execution-state.md)
- [content/factor-06-launch-pause-resume.md](content/factor-06-launch-pause-resume.md)
- [content/factor-07-contact-humans-with-tools.md](content/factor-07-contact-humans-with-tools.md)
- [content/factor-08-own-your-control-flow.md](content/factor-08-own-your-control-flow.md)
- [content/factor-09-compact-errors.md](content/factor-09-compact-errors.md)
- [content/factor-1-natural-language-to-tool-calls.md](content/factor-1-natural-language-to-tool-calls.md)
- [content/factor-12-stateless-reducer.md](content/factor-12-stateless-reducer.md)
- [content/factor-2-own-your-prompts.md](content/factor-2-own-your-prompts.md)
- [content/factor-3-own-your-context-window.md](content/factor-3-own-your-context-window.md)
- [content/factor-4-tools-are-structured-outputs.md](content/factor-4-tools-are-structured-outputs.md)
- [content/factor-5-unify-execution-state.md](content/factor-5-unify-execution-state.md)
- [content/factor-6-launch-pause-resume.md](content/factor-6-launch-pause-resume.md)
- [content/factor-7-contact-humans-with-tools.md](content/factor-7-contact-humans-with-tools.md)
- [content/factor-8-own-your-control-flow.md](content/factor-8-own-your-control-flow.md)
- [content/factor-9-compact-errors.md](content/factor-9-compact-errors.md)
- [img/130-own-your-context-building.png](img/130-own-your-context-building.png)

</details>



This page covers implementation strategies and techniques for optimizing context window usage in 12-factor agents. It focuses on the technical aspects of managing LLM context efficiently and predictably, emphasizing that everything—from instructions to tool results—is context engineering.

For the methodology and principles behind context window ownership, see [Factor 3: Own Your Context Window](3.3). For error handling patterns within context constraints, see [Factor 9: Compact Errors into Context Window](3.9).

## Context Window Architecture

The context window serves as the primary interface between your application state and the LLM. In the 12-factor approach, LLMs are treated as stateless functions that turn inputs into outputs. To get the best results, you must give them the best inputs by managing the "Thread" of events.

```mermaid
graph TD
    subgraph "Application State"
        A["Thread"] --> B["List[Event]"]
        B --> C["Event.type"]
        B --> D["Event.data"]
    end
    
    subgraph "Context Serialization"
        E["thread_to_prompt()"] --> F["event_to_prompt()"]
        F --> G["Custom XML Format"]
        F --> H["Standard Message Format"]
    end
    
    subgraph "LLM Interface"
        I["System Message"] 
        J["User Message"]
        K["Assistant Message"]
        L["Tool Message"]
    end
    
    subgraph "Context Optimization"
        M["Token Counting"]
        N["Context Compaction"]
        O["Memory Management"]
        P["Error Filtering"]
    end
    
    A --> E
    E --> M
    G --> J
    H --> I
    H --> J
    H --> K
    H --> L
    
    M --> N
    N --> O
    O --> P
```

**Context Flow Architecture**

Sources: [content/factor-03-own-your-context-window.md:12-21](), [content/factor-03-own-your-context-window.md:122-140]()

## Thread and Event Management

The core abstraction for context management revolves around the `Thread` and `Event` classes. This model unifies execution state and business state into a single chronological log.

```mermaid
classDiagram
    class Thread {
        +List~Event~ events
        +serialize_for_llm() string
    }
    
    class Event {
        +string type
        +Union data
    }
    
    class EventTypes {
        <<enumeration>>
        list_git_tags
        deploy_backend
        deploy_frontend
        request_more_information
        done_for_now
        error
        human_response
        slack_message
    }
    
    Thread "1" --> "*" Event
    Event --> EventTypes
    
    class ContextSerialization {
        +event_to_prompt(Event) string
        +thread_to_prompt(Thread) string
        +stringifyToYaml(data) string
    }
    
    Thread --> ContextSerialization
```

**Thread and Event Class Structure**

The `Thread` class maintains a list of events representing the history of the interaction. The `event_to_prompt` function transforms these events into strings, often wrapping the data in XML-style tags to help the LLM distinguish between different types of information.

Sources: [content/factor-03-own-your-context-window.md:122-140]()

## Context Serialization Strategies

Choosing the right serialization format is critical for token efficiency and "attention" alignment. While standard message-based formats are common, custom formats often yield better performance for complex agents.

### Standard vs. Custom Formats

| Format | Structure | Pros | Cons |
| :--- | :--- | :--- | :--- |
| **Standard Message** | Array of `{"role": "...", "content": "..."}` | Native support, easy to implement | Verbose, consumes more tokens with overhead |
| **Custom XML/YAML** | Packed into a single `user` message with `<tag>` wrappers | High density, clear boundaries, token efficient | Requires manual templating, may need prompt tuning |

### Custom XML-Style Pipeline

The custom format packs the entire history into a single prompt. This is often implemented by mapping event types to XML tags and serializing the internal data as YAML.

```mermaid
graph LR
    subgraph "Event Serialization"
        A["Event.type"] --> B["XML Tag Name"]
        C["Event.data"] --> D["YAML Content"]
        B --> E["<tag_name>"]
        D --> F["YAML Data"]
        E --> G["XML Block"]
        F --> G
        G --> H["</tag_name>"]
    end
    
    subgraph "Thread Serialization"
        I["Thread.events"] --> J["Join with \\n\\n"]
        J --> K["Single User Message"]
    end
    
    G --> I
```

**Context Serialization Pipeline**

Sources: [content/factor-03-own-your-context-window.md:37-71](), [content/factor-03-own-your-context-window.md:131-140]()

## Context Compaction and Error Handling

Managing the context window requires strategic decisions about information density, especially when dealing with errors. Factor 9 suggests that errors should be caught, stripped of verbose stack traces, and injected back into the context as compact events to allow the LLM to self-heal.

### Information Density Tradeoffs

| Technique | Implementation | Benefit |
| :--- | :--- | :--- |
| **Error Compaction** | Catch exceptions and return a clean `<error>` tag | Prevents context pollution while enabling recovery |
| **Selective Inclusion** | Filter out redundant intermediate steps | Saves tokens for long-running tasks |
| **Summarization** | Replace long tool outputs with a summary | Keeps the "gist" without the bulk |
| **Pre-fetching** | Deterministically fetch data before the LLM asks | Reduces round-trips (Factor 13) |

### Error Handling Flow

```mermaid
flowchart TD
    A["Tool Execution"] --> B{"Success?"}
    B -->|Yes| C["Add Result Event"]
    B -->|No| D["format_error()"]
    D --> E["Add Error Event"]
    E --> F["Check Consecutive Errors"]
    F --> G{"< Threshold?"}
    G -->|Yes| H["Continue Loop"]
    G -->|No| I["Context Compaction"]
    I --> J["Human Escalation"]
    
    C --> K["Reset Error Counter"]
    H --> L["determine_next_step()"]
    L --> A
```

**Error Handling in Context**

Sources: [content/factor-03-own-your-context-window.md:197-200](), [content/factor-12-stateless-reducer.md:12]() (refers to Appendix 13)

## Performance Optimization: Pre-fetching

Factor 13 (Pre-fetch Context) is an optimization technique where the system anticipates the data an LLM might need. Instead of waiting for the LLM to call a tool like `list_git_tags`, the system injects that data into the initial context.

```mermaid
graph TB
    subgraph "Context Size Management"
        A["Token Counter"] --> B["Current Context Size"]
        B --> C{"Size Check"}
        C -->|"< 80% Limit"| D["Continue Normal"]
        C -->|"80-95% Limit"| E["Selective Compaction"]
        C -->|"> 95% Limit"| F["Emergency Compaction"]
    end
    
    subgraph "Optimization Strategies"
        K["Pre-fetch Context"] --> L["Inject into Initial Prompt"]
        M["Context Caching"] --> N["Reuse Serialized Context"]
    end
    
    D --> K
    E --> M
```

**Context Size and Performance Management**

Sources: [content/factor-12-stateless-reducer.md:12](), [content/factor-03-own-your-context-window.md:12-21]()

---

# Page: Server and API Implementation

# Server and API Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/create-12-factor-agent/template/.gitignore](packages/create-12-factor-agent/template/.gitignore)
- [packages/create-12-factor-agent/template/baml_src/agent.baml](packages/create-12-factor-agent/template/baml_src/agent.baml)
- [packages/create-12-factor-agent/template/baml_src/tool_calculator.baml](packages/create-12-factor-agent/template/baml_src/tool_calculator.baml)
- [packages/create-12-factor-agent/template/package-lock.json](packages/create-12-factor-agent/template/package-lock.json)
- [packages/create-12-factor-agent/template/package.json](packages/create-12-factor-agent/template/package.json)
- [packages/create-12-factor-agent/template/src/agent.ts](packages/create-12-factor-agent/template/src/agent.ts)
- [packages/create-12-factor-agent/template/src/cli.ts](packages/create-12-factor-agent/template/src/cli.ts)
- [packages/create-12-factor-agent/template/src/index.ts](packages/create-12-factor-agent/template/src/index.ts)
- [packages/create-12-factor-agent/template/src/server.ts](packages/create-12-factor-agent/template/src/server.ts)
- [packages/create-12-factor-agent/template/src/state.ts](packages/create-12-factor-agent/template/src/state.ts)
- [workshops/2025-05-17/.gitignore](workshops/2025-05-17/.gitignore)
- [workshops/2025-05-17/walkthrough.md](workshops/2025-05-17/walkthrough.md)
- [workshops/2025-05-17/walkthrough.yaml](workshops/2025-05-17/walkthrough.yaml)
- [workshops/2025-05/sections/01-cli-and-agent/README.md](workshops/2025-05/sections/01-cli-and-agent/README.md)
- [workshops/2025-05/sections/11-humanlayer-approval/README.md](workshops/2025-05/sections/11-humanlayer-approval/README.md)
- [workshops/2025-05/sections/final/README.md](workshops/2025-05/sections/final/README.md)
- [workshops/2025-05/walkthrough.md](workshops/2025-05/walkthrough.md)
- [workshops/2025-05/walkthrough.yaml](workshops/2025-05/walkthrough.yaml)
- [workshops/2025-05/walkthrough/06-agent.baml](workshops/2025-05/walkthrough/06-agent.baml)
- [workshops/2025-05/walkthrough/08-server.ts](workshops/2025-05/walkthrough/08-server.ts)
- [workshops/2025-05/walkthrough/09-server.ts](workshops/2025-05/walkthrough/09-server.ts)
- [workshops/2025-05/walkthrough/10-server.ts](workshops/2025-05/walkthrough/10-server.ts)
- [workshops/2025-05/walkthrough/12-1-server-init.ts](workshops/2025-05/walkthrough/12-1-server-init.ts)
- [workshops/2025-05/walkthrough/12-server.ts](workshops/2025-05/walkthrough/12-server.ts)
- [workshops/2025-05/walkthrough/12aa-server.ts](workshops/2025-05/walkthrough/12aa-server.ts)
- [workshops/2025-05/walkthrough/12b-server.ts](workshops/2025-05/walkthrough/12b-server.ts)

</details>



This document covers the server and API infrastructure patterns for building production-ready 12-factor agents. It focuses on HTTP server implementation, state management, webhook handling, and integration with external services like HumanLayer for human-in-the-loop workflows.

For information about the core agent loop and thread management, see [Thread and Event Management](#5.2). For human interaction patterns, see [Human-in-the-Loop Integration](#5.3).

## Server Architecture Overview

12-factor agents use Express.js-based HTTP servers that implement both synchronous and asynchronous interaction patterns. The architecture supports immediate API responses while handling long-running agent operations in the background.

```mermaid
graph TB
    subgraph "HTTP Server Layer [src/server.ts]"
        Express["Express App"]
        Middleware["JSON Middleware"]
        Routes["API Routes"]
        ErrorHandler["Error Handler"]
    end
    
    subgraph "Agent Integration [src/agent.ts]"
        AgentLoop["agentLoop()"]
        HandleStep["handleNextStep()"]
        ThreadMgmt["Thread Class"]
    end
    
    subgraph "State Management [src/state.ts]"
        ThreadStore["ThreadStore Interface"]
        FileStore["FileSystemThreadStore"]
        StateFiles[".threads/ directory"]
    end
    
    subgraph "External Services"
        HumanLayer["HumanLayer SDK"]
        EmailService["Email Integration"]
        WebhookReceiver["outerLoop() Webhook"]
    end
    
    Express --> Middleware
    Middleware --> Routes
    Routes --> AgentLoop
    AgentLoop --> ThreadMgmt
    ThreadMgmt --> ThreadStore
    ThreadStore --> FileStore
    FileStore --> StateFiles
    
    Routes --> HumanLayer
    HumanLayer --> EmailService
    EmailService --> WebhookReceiver
    WebhookReceiver --> Routes
```

**Sources:** [packages/create-12-factor-agent/template/src/server.ts:1-183](), [packages/create-12-factor-agent/template/src/agent.ts:8-114](), [packages/create-12-factor-agent/template/src/state.ts:15-49]()

## Core Server Implementation

### Express Server Setup

The foundational server setup uses Express.js with JSON middleware and proper error handling:

```mermaid
graph LR
    ServerStart["startServer()"] --> ExpressApp["express()"]
    ExpressApp --> JsonMiddleware["app.use(express.json())"]
    JsonMiddleware --> RouteSetup["app.post('/api/v1/conversations', outerLoop)"]
    RouteSetup --> ErrorHandling["404 Middleware"]
    ErrorHandling --> Listen["app.listen(port)"]
```

The server configuration includes JSON spacing for readable responses and comprehensive error handling for undefined routes.

**Sources:** [packages/create-12-factor-agent/template/src/server.ts:6-11](), [packages/create-12-factor-agent/template/src/server.ts:156-183]()

### State Management Integration

Thread state persistence uses the `ThreadStore` interface with filesystem implementation:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `ThreadStore` | Abstract state interface | `create()`, `get()`, `update()` methods [src/state.ts:7-11]() |
| `FileSystemThreadStore` | Concrete filesystem storage | Stores JSON + serialized text files [src/state.ts:15-49]() |
| `.threads/` directory | Persistent storage location | Contains `{id}.json` and `{id}.txt` files [src/state.ts:23-30]() |

**Sources:** [packages/create-12-factor-agent/template/src/state.ts:7-49](), [packages/create-12-factor-agent/template/src/server.ts:10]()

## API Endpoint Patterns

### Synchronous Thread Management

Basic thread operations provide immediate responses for thread creation and status retrieval. In the template, the primary entry point is the `/api/v1/conversations` webhook which handles the lifecycle.

```mermaid
sequenceDiagram
    participant Client
    participant Server as server.ts:outerLoop
    participant ThreadStore as state.ts:FileSystemThreadStore
    participant AgentLoop as agent.ts:agentLoop
    
    Client->>Server: POST /api/v1/conversations
    Note over Server: Type: conversation.created
    Server->>ThreadStore: create(new Thread)
    Server->>AgentLoop: agentLoop(thread)
    AgentLoop-->>Server: updated thread
    Server->>ThreadStore: update(threadId, thread)
    Server-->>Client: { status: "ok" }
```

**Sources:** [packages/create-12-factor-agent/template/src/server.ts:59-154](), [packages/create-12-factor-agent/template/src/server.ts:157]()

### Human Response Handling

The `outerLoop` function handles both clarification responses and approval workflows by branching on the incoming `body.type`:

```mermaid
graph TD
    Request["POST /api/v1/conversations"] --> BodyType{"body.type?"}
    
    BodyType -->|human_contact.completed| AddResponse["thread.events.push(human_response)"]
    BodyType -->|function_call.completed + approved| RunTool["handleNextStep()"]
    BodyType -->|function_call.completed + rejected| AddFeedback["Add denial feedback"]
    
    AddResponse --> ContinueLoop["agentLoop(thread)"]
    RunTool --> ContinueLoop
    AddFeedback --> ContinueLoop
    ContinueLoop --> UpdateState["store.update()"]
```

**Sources:** [packages/create-12-factor-agent/template/src/server.ts:93-110](), [packages/create-12-factor-agent/template/src/server.ts:114-119]()

## Asynchronous Webhook Integration

### HumanLayer Event Processing

The production server implements a unified webhook endpoint handling multiple HumanLayer event types defined in the `V1Beta3Event` union:

| Event Type | Purpose | Key Fields |
|------------|---------|------------|
| `conversation.created` | New conversation initiation | `user_message`, `contact_channel_id` [src/server.ts:12-20]() |
| `human_contact.completed` | Human response received | `status.response` [src/server.ts:28-34]() |
| `function_call.completed` | Function approval result | `status.approved`, `status.comment` [src/server.ts:41-47]() |

**Sources:** [packages/create-12-factor-agent/template/src/server.ts:12-49]()

### Webhook Flow Detail

1.  **Identify Context**: The server extracts the `thread_id` from the `event.spec.state` object for completed contacts [packages/create-12-factor-agent/template/src/server.ts:78-88]().
2.  **Update Local State**: The incoming human input or approval is appended to the thread [packages/create-12-factor-agent/template/src/server.ts:93-110]().
3.  **Resume Execution**: The `innerLoop` (imported as `agentLoop`) is called to process the new state [packages/create-12-factor-agent/template/src/server.ts:114]().
4.  **Dispatch Next Action**: If the agent requires further human input, it calls `hl.createHumanContact` or `hl.createFunctionCall` before the webhook returns [packages/create-12-factor-agent/template/src/server.ts:122-151]().

**Sources:** [packages/create-12-factor-agent/template/src/server.ts:59-154]()

## HumanLayer Integration

### SDK Configuration

HumanLayer integration uses contact channels for routing human interactions. The `humanlayer` client is instantiated per-request to ensure the correct `contactChannel` and `runId` are used:

```typescript
const hl = humanlayer({
    runId: process.env.HUMANLAYER_RUN_ID || `12fa-agent`,
    contactChannel: {
        channel_id: body.event.contact_channel_id,
    } as ContactChannel
});
```

**Sources:** [packages/create-12-factor-agent/template/src/server.ts:62-67]()

### Asynchronous Operation Dispatch

Different agent intents trigger different HumanLayer operations based on the `lastEvent()` in the thread:

| Intent Pattern | HumanLayer Operation | Purpose |
|----------------|---------------------|---------|
| `request_more_information`, `done_for_now` | `hl.createHumanContact()` | Free-form human response [src/server.ts:125-132]() |
| `divide`, `other_scary_tools` | `hl.createFunctionCall()` | Structured approval workflow [src/server.ts:140-148]() |

**Sources:** [packages/create-12-factor-agent/template/src/server.ts:121-151]()

## Error Handling and Validation

### Thread Validation

The server implements validation for thread retrieval:

```mermaid
graph TD
    ThreadAccess["store.get(threadId)"] --> ThreadExists{"Thread exists?"}
    ThreadExists -->|No| NotFound["notFound(res)"]
    ThreadExists -->|Yes| Process["Continue execution"]
    
    NotFound --> ErrorResponse["404 JSON response"]
```

**Sources:** [packages/create-12-factor-agent/template/src/server.ts:51-57](), [packages/create-12-factor-agent/template/src/server.ts:79-88]()

### Server Error Handling

The server includes both route-level error handling and global error listeners:

-   **404 Handler**: A catch-all middleware for undefined routes [packages/create-12-factor-agent/template/src/server.ts:160-166]().
-   **Error Listener**: Captures server-level errors (e.g., EADDRINUSE) [packages/create-12-factor-agent/template/src/server.ts:173-175]().

**Sources:** [packages/create-12-factor-agent/template/src/server.ts:160-175]()

---

# Page: Workshop Tutorials

# Workshop Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [workshops/2025-05-17/.gitignore](workshops/2025-05-17/.gitignore)
- [workshops/2025-05-17/walkthrough.md](workshops/2025-05-17/walkthrough.md)
- [workshops/2025-05-17/walkthrough.yaml](workshops/2025-05-17/walkthrough.yaml)
- [workshops/2025-05/sections/01-cli-and-agent/README.md](workshops/2025-05/sections/01-cli-and-agent/README.md)
- [workshops/2025-05/sections/11-humanlayer-approval/README.md](workshops/2025-05/sections/11-humanlayer-approval/README.md)
- [workshops/2025-05/sections/final/README.md](workshops/2025-05/sections/final/README.md)
- [workshops/2025-05/walkthrough.md](workshops/2025-05/walkthrough.md)
- [workshops/2025-05/walkthrough.yaml](workshops/2025-05/walkthrough.yaml)
- [workshops/2025-05/walkthrough/06-agent.baml](workshops/2025-05/walkthrough/06-agent.baml)
- [workshops/2025-07-16/walkthrough/05-agent.py](workshops/2025-07-16/walkthrough/05-agent.py)
- [workshops/2025-07-16/walkthrough/07-agent.py](workshops/2025-07-16/walkthrough/07-agent.py)
- [workshops/2025-07-16/walkthrough_python_enhanced.yaml](workshops/2025-07-16/walkthrough_python_enhanced.yaml)

</details>



The Workshop Tutorials system provides hands-on, step-by-step tutorials for learning 12-factor agent development through interactive coding experiences. This system generates educational content in multiple formats (Jupyter notebooks, TypeScript projects) from declarative YAML configurations, enabling learners to build agents from scratch while following best practices.

For implementation details of specific agent patterns, see [Implementation Guide](#5). For development tooling beyond tutorials, see [Development Tools](#4).

## Purpose and Scope

The workshop system transforms educational content from high-level specifications into executable, interactive tutorials. It supports both Python (via Jupyter notebooks for Google Colab) and TypeScript (via project scaffolding) implementations, ensuring learners can follow the 12-factor methodology in their preferred environment.

Key capabilities:
- **Multi-format generation**: From single YAML specifications to multiple output formats like Markdown and IPYNB [workshops/2025-05/walkthrough.yaml:4-18](), [workshops/2025-07-16/walkthrough_python_enhanced.yaml:3-4]().
- **Interactive execution**: Notebooks and projects that learners can run and modify.
- **Progressive complexity**: Structured learning path from "Hello World" to full agents with human-in-the-loop integration [workshops/2025-05/walkthrough.yaml:28-293]().
- **Environment simulation**: Testing infrastructure that mimics production deployment environments.

## Workshop System Architecture

The architecture bridges high-level tutorial definitions with executable code entities, ensuring that every step in the natural language guide corresponds to a valid state in the code entity space.

```mermaid
graph TB
    subgraph "Natural Language Space (Tutorials)"
        A["walkthrough.yaml"] --> B["Chapter 0: Setup"]
        B --> C["Chapter 1: Loop"]
        C --> D["Chapter 2: Tools"]
    end
    
    subgraph "Code Entity Space (Implementation)"
        B --> B1["package.json / main.py"]
        C --> C1["agent_loop() / DetermineNextStep"]
        D --> D1["CalculatorTools / DoneForNow"]
    end

    subgraph "Generation & Delivery"
        B1 --> G["walkthroughgen_py.py"]
        C1 --> H["walkthrough.md / IPYNB"]
        G --> H
    end

    style A stroke-dasharray: 5 5
    style B1 font-family:monospace
    style C1 font-family:monospace
    style D1 font-family:monospace
```

**Sources:** [workshops/2025-05/walkthrough.yaml:1-19](), [workshops/2025-07-16/walkthrough_python_enhanced.yaml:1-5](), [workshops/2025-07-16/walkthrough/05-agent.py:4-75]()

## Content Configuration System

The workshop system uses YAML-driven configuration to define tutorial structure and progression. It maps conceptual "Steps" to specific file operations and shell commands.

```mermaid
graph LR
    subgraph "Tutorial Definition"
        S["sections[]"] -- "contains" --> ST["steps[]"]
    end
    
    subgraph "Code Actions"
        ST -- "file/fetch_file" --> F["src/index.ts / baml_src/agent.baml"]
        ST -- "command" --> CMD["npx baml-cli generate"]
        ST -- "run_main" --> EXE["agent_loop() execution"]
    end

    subgraph "Entity Mapping"
        F -- "defines" --> CL["class DoneForNow"]
        CMD -- "produces" --> BC["baml_client/"]
    end
```

**Sources:** [workshops/2025-05/walkthrough.yaml:19-133](), [workshops/2025-07-16/walkthrough_python_enhanced.yaml:5-132]()

## Python Workshop Tutorial

The Python workshop provides a complete Jupyter-based experience, optimized for Google Colab. It guides users through building a calculator agent that demonstrates the core 12-factor principles.

- **Structure**: A 7-chapter walkthrough defined in `walkthrough_python_enhanced.yaml` [workshops/2025-07-16/walkthrough_python_enhanced.yaml:6-136]().
- **Key Patterns**: Uses `agent_loop` with configurable serialization (JSON vs XML) [workshops/2025-07-16/walkthrough/07-agent.py:4-53]().
- **BAML Integration**: Demonstrates defining `DetermineNextStep` functions and `CalculatorTools` classes in `.baml` files [workshops/2025-05/walkthrough/06-agent.baml:1-19]().

For details, see [Python Workshop Tutorial](#6.1).

**Sources:** [workshops/2025-07-16/walkthrough/05-agent.py:4-77](), [workshops/2025-07-16/walkthrough/07-agent.py:4-104]()

## TypeScript Workshop Tutorial

The TypeScript workshop series (May 2025) covers the evolution from a bare repository to a production-ready agent with Express servers and HumanLayer integration.

- **CLI Interface**: Implements a `cli.ts` entry point to interact with the `agentLoop` [workshops/2025-05/walkthrough/01-cli.ts:255-274]().
- **Human-in-the-Loop**: Integrates the `humanlayer` SDK to handle approvals for sensitive operations like `divide` via email [workshops/2025-05/sections/11-humanlayer-approval/README.md:84-124]().
- **Tool Logic**: Moves from simple message responses to structured `tool_call` and `tool_response` events [workshops/2025-05/walkthrough/06-agent.baml:83-118]().

For details, see [TypeScript Workshop Tutorial](#6.2).

**Sources:** [workshops/2025-05/walkthrough.yaml:28-165](), [workshops/2025-05/walkthrough/01-agent.ts:303-326](), [workshops/2025-05/sections/11-humanlayer-approval/README.md:1-125]()

## Related Workshop Content

For specific tutorial implementations:
- Python/Jupyter tutorial details: [Python Workshop Tutorial](#6.1)
- TypeScript project tutorials: [TypeScript Workshop Tutorial](#6.2)

For underlying development infrastructure:
- BAML integration patterns: [BAML Integration](#5.1)
- Testing methodologies: [Testing and Validation](#4.3)
- Agent scaffolding: [Agent Templates and Scaffolding](#4.2)

---

# Page: Python Workshop Tutorial

# Python Workshop Tutorial

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [workshops/2025-05/sections/05-human-tools/baml_src/generators.baml](workshops/2025-05/sections/05-human-tools/baml_src/generators.baml)
- [workshops/2025-05/sections/05-human-tools/package-lock.json](workshops/2025-05/sections/05-human-tools/package-lock.json)
- [workshops/2025-05/sections/05-human-tools/package.json](workshops/2025-05/sections/05-human-tools/package.json)
- [workshops/2025-07-16/.gitignore](workshops/2025-07-16/.gitignore)
- [workshops/2025-07-16/CLAUDE.md](workshops/2025-07-16/CLAUDE.md)
- [workshops/2025-07-16/hack/analyze_log_capture.py](workshops/2025-07-16/hack/analyze_log_capture.py)
- [workshops/2025-07-16/hack/inspect_notebook.py](workshops/2025-07-16/hack/inspect_notebook.py)
- [workshops/2025-07-16/hack/minimal_test.ipynb](workshops/2025-07-16/hack/minimal_test.ipynb)
- [workshops/2025-07-16/hack/test_log_capture.sh](workshops/2025-07-16/hack/test_log_capture.sh)
- [workshops/2025-07-16/hack/testing.md](workshops/2025-07-16/hack/testing.md)
- [workshops/2025-07-16/test_notebook_colab_sim.sh](workshops/2025-07-16/test_notebook_colab_sim.sh)
- [workshops/2025-07-16/walkthrough.yaml](workshops/2025-07-16/walkthrough.yaml)
- [workshops/2025-07-16/walkthrough/01-main.py](workshops/2025-07-16/walkthrough/01-main.py)
- [workshops/2025-07-16/walkthrough/05-agent.py](workshops/2025-07-16/walkthrough/05-agent.py)
- [workshops/2025-07-16/walkthrough/07-agent.py](workshops/2025-07-16/walkthrough/07-agent.py)
- [workshops/2025-07-16/walkthrough_python_enhanced.yaml](workshops/2025-07-16/walkthrough_python_enhanced.yaml)
- [workshops/2025-07-16/walkthroughgen_py.py](workshops/2025-07-16/walkthroughgen_py.py)
- [workshops/2025-07-16/workshop_final.ipynb](workshops/2025-07-16/workshop_final.ipynb)

</details>



## Purpose and Scope

The Python Workshop Tutorial provides a comprehensive, hands-on tutorial for building 12-factor agents using Python and BAML (Boundary Markup Language). This tutorial takes developers from a basic "hello world" Python program through building a fully functional agent that implements core 12-factor principles including natural language to tool calls, human-in-the-loop workflows, and context window management.

The tutorial is delivered as an interactive Jupyter notebook optimized for Google Colab, complete with progressive code examples, BAML integration, and hands-on exercises. For the TypeScript equivalent, see [6.2 TypeScript Workshop Tutorial](). For implementation details of the underlying principles, see [5.1 BAML Integration]() and [5.2 Thread and Event Management]().

## Tutorial Architecture Overview

The Python workshop follows a structured progression through seven chapters, each building upon the previous to demonstrate key 12-factor agent concepts:

**Chapter Progression**

```mermaid
graph TD
    A["Chapter 0: Hello World"] --> B["Chapter 1: CLI and Agent Loop"]
    B --> C["Chapter 2: Calculator Tools"]
    C --> D["Chapter 3: Tool Execution Loop"]
    D --> E["Chapter 4: BAML Testing"]
    E --> F["Chapter 5: Human-in-the-Loop"]
    F --> G["Chapter 6: Prompt Customization"]
    G --> H["Chapter 7: Context Window"]
    
    B --> I["Factor 1: Natural Language to Tool Calls"]
    C --> J["Factor 4: Tools as Structured Outputs"]
    D --> K["Factor 5: Unify Execution State"]
    E --> L["Factor 2: Own Your Prompts"]
    F --> M["Factor 7: Contact Humans with Tools"]
    G --> N["Factor 2: Own Your Prompts (Advanced)"]
    H --> O["Factor 3: Own Your Context Window"]
```

**Tutorial Generation System Architecture**

```mermaid
graph LR
    A["walkthrough.yaml"] --> B["walkthroughgen_py.py"]
    B --> C["workshop_final.ipynb"]
    
    D["walkthrough/*.py"] --> B
    E["walkthrough/*.baml"] --> B
    
    F["baml_setup"] --> G["get_baml_client()"]
    F --> H["baml_generate()"]
    
    C --> I["Google Colab Execution"]
    C --> J["test_notebook_colab_sim.sh"]
```

Sources: [workshops/2025-07-16/walkthrough.yaml:1-133](), [workshops/2025-07-16/walkthroughgen_py.py:1-11](), [workshops/2025-07-16/workshop_final.ipynb:1-100](), [workshops/2025-07-16/CLAUDE.md:1-42]()

## Tutorial Generation System

The tutorial uses a generator script `walkthroughgen_py.py` that converts a declarative YAML configuration into an executable Jupyter notebook. This tool is specifically designed to handle the constraints of notebook environments, such as the lack of `async/await` support and global namespace persistence [workshops/2025-07-16/CLAUDE.md:10-12]().

**Core Generation Components**

| Component | Purpose | File Reference |
|-----------|---------|----------------|
| `walkthrough.yaml` | Tutorial structure and content definition | [workshops/2025-07-16/walkthrough.yaml:1-133]() |
| `walkthroughgen_py.py` | Python script for notebook generation | [workshops/2025-07-16/walkthroughgen_py.py:1-10]() |
| `create_baml_setup_cells()` | BAML environment setup for Colab | [workshops/2025-07-16/walkthroughgen_py.py:12-85]() |
| `process_step()` | Step-by-step content processing | [workshops/2025-07-16/walkthroughgen_py.py:87-169]() |

**Generation Workflow**

```mermaid
graph TD
    A["walkthrough.yaml"] --> B["convert_walkthrough_to_notebook()"]
    B --> C["process_step() for each section"]
    C --> D{"Step Type?"}
    
    D -->|"text"| E["new_markdown_cell()"]
    D -->|"file"| F["new_code_cell() with Python code"]
    D -->|"fetch_file"| G["curl command for BAML files"]
    D -->|"baml_setup"| H["create_baml_setup_cells()"]
    D -->|"run_main"| I["main() function execution"]
    
    E --> J["Final Jupyter Notebook"]
    F --> J
    G --> J
    H --> J
    I --> J
```

Sources: [workshops/2025-07-16/walkthroughgen_py.py:170-205](), [workshops/2025-07-16/walkthroughgen_py.py:12-85](), [workshops/2025-07-16/walkthroughgen_py.py:87-169]()

## Agent Implementation Pattern

The tutorial demonstrates a consistent agent implementation pattern that evolves through the chapters. In notebooks, the `get_baml_client()` pattern is used to bypass Google Colab's import cache issues [workshops/2025-07-16/CLAUDE.md:14-17]().

**Core Agent Loop Logic**

The `agent_loop` function manages the state transitions by calling `DetermineNextStep` and processing the returned `intent` [workshops/2025-07-16/walkthrough/05-agent.py:4-21]().

```mermaid
graph TD
    A["Thread"] --> B["agent_loop()"]
    B --> C["get_baml_client()"]
    C --> D["DetermineNextStep()"]
    D --> E{"result.intent"}
    
    E -->|"done_for_now"| F["Return message"]
    E -->|"add/subtract/multiply/divide"| G["Execute calculator tool"]
    E -->|"request_more_information"| H["clarification_handler()"]
    
    G --> I["Update Thread.events"]
    H --> I
    I --> B
    
    J["serialize_as_json()"] --> C
    K["serialize_as_xml()"] --> C
```

**Thread Class Evolution**

The `Thread` class evolves to support sophisticated context management via different serialization formats [workshops/2025-07-16/walkthrough/07-agent.py:4-36]().

| Chapter | Thread Capabilities | File Reference |
|---------|-------------------|----------------|
| 1-3 | Basic event storage, JSON serialization | [workshops/2025-07-16/walkthrough/05-agent.py:74-77]() |
| 7 | XML and JSON serialization for token efficiency | [workshops/2025-07-16/walkthrough/07-agent.py:4-36]() |

Sources: [workshops/2025-07-16/walkthrough/05-agent.py:4-67](), [workshops/2025-07-16/walkthrough/07-agent.py:4-53](), [workshops/2025-07-16/CLAUDE.md:10-20]()

## Chapter-by-Chapter Progression

### Chapter 0-1: Foundation and BAML Integration
Introduces the basic Python setup and the BAML domain-specific language for type-safe outputs [workshops/2025-07-16/walkthrough.yaml:8-74]().

### Chapter 2-3: Tool Implementation
Implements calculator tools (add, subtract, multiply, divide) as structured outputs [workshops/2025-07-16/walkthrough.yaml:111-135](). The `agent_loop` captures `tool_call` and `tool_response` events in the thread [workshops/2025-07-16/walkthrough/05-agent.py:59-67]().

### Chapter 4-5: Testing and Human Interaction
Introduces BAML tests for validation and `clarification_request` patterns for human interaction [workshops/2025-07-16/CLAUDE.md:38-39](). In Colab, `get_human_input()` uses standard `input()`, while local tests use auto-responses [workshops/2025-07-16/CLAUDE.md:19]().

### Chapter 6-7: Context Window Optimization
Demonstrates Factor 3 (Own your context window) by comparing JSON vs. XML serialization [workshops/2025-07-16/walkthrough/07-agent.py:13-36](). XML is highlighted as more token-efficient for LLMs [workshops/2025-07-16/CLAUDE.md:29]().

## Testing and Validation

The tutorial includes a simulation framework to ensure the generated notebooks work in a "clean" environment similar to Google Colab.

**Simulation Workflow (`test_notebook_colab_sim.sh`)**

```mermaid
graph TD
    A["test_notebook_colab_sim.sh"] --> B["Create fresh VENV"]
    B --> C["Install notebook/nbconvert"]
    C --> D["ExecutePreprocessor.preprocess()"]
    D --> E["Save executed notebook"]
    E --> F["Inspect results with inspect_notebook.py"]
```

Sources: [workshops/2025-07-16/test_notebook_colab_sim.sh:28-69](), [workshops/2025-07-16/hack/testing.md:18-32](), [workshops/2025-07-16/hack/inspect_notebook.py:9-15]()

## Key Code Entities

| Code Entity | Purpose | Definition |
|-------------|---------|------------|
| `get_baml_client` | Workaround for Colab import cache; forces fresh BAML generation | [workshops/2025-07-16/walkthroughgen_py.py:58-78]() |
| `agent_loop` | Core while-loop driving the agent state machine | [workshops/2025-07-16/walkthrough/05-agent.py:4-72]() |
| `Thread` | Stateless container for conversation history | [workshops/2025-07-16/walkthrough/07-agent.py:4-36]() |
| `baml_generate` | Invokes `baml-cli generate` to create Python bindings | [workshops/2025-07-16/walkthroughgen_py.py:38-56]() |

Sources: [workshops/2025-07-16/walkthroughgen_py.py:12-85](), [workshops/2025-07-16/walkthrough/05-agent.py:4-77](), [workshops/2025-07-16/walkthrough/07-agent.py:4-36]()

---

# Page: TypeScript Workshop Tutorial

# TypeScript Workshop Tutorial

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [workshops/2025-05-17/.gitignore](workshops/2025-05-17/.gitignore)
- [workshops/2025-05-17/walkthrough.md](workshops/2025-05-17/walkthrough.md)
- [workshops/2025-05-17/walkthrough.yaml](workshops/2025-05-17/walkthrough.yaml)
- [workshops/2025-05-17/walkthrough/01-agent.baml](workshops/2025-05-17/walkthrough/01-agent.baml)
- [workshops/2025-05-17/walkthrough/02-agent.baml](workshops/2025-05-17/walkthrough/02-agent.baml)
- [workshops/2025-05-17/walkthrough/04-agent.baml](workshops/2025-05-17/walkthrough/04-agent.baml)
- [workshops/2025-05-17/walkthrough/04b-agent.baml](workshops/2025-05-17/walkthrough/04b-agent.baml)
- [workshops/2025-05-17/walkthrough/04c-agent.baml](workshops/2025-05-17/walkthrough/04c-agent.baml)
- [workshops/2025-05-17/walkthrough/05-agent.baml](workshops/2025-05-17/walkthrough/05-agent.baml)
- [workshops/2025-05-17/walkthrough/05b-agent.baml](workshops/2025-05-17/walkthrough/05b-agent.baml)
- [workshops/2025-05-17/walkthrough/05c-agent.baml](workshops/2025-05-17/walkthrough/05c-agent.baml)
- [workshops/2025-05-17/walkthrough/06-agent.baml](workshops/2025-05-17/walkthrough/06-agent.baml)
- [workshops/2025-05-17/walkthrough/07c-agent.baml](workshops/2025-05-17/walkthrough/07c-agent.baml)
- [workshops/2025-05/sections/01-cli-and-agent/README.md](workshops/2025-05/sections/01-cli-and-agent/README.md)
- [workshops/2025-05/sections/11-humanlayer-approval/README.md](workshops/2025-05/sections/11-humanlayer-approval/README.md)
- [workshops/2025-05/sections/final/README.md](workshops/2025-05/sections/final/README.md)
- [workshops/2025-05/walkthrough.md](workshops/2025-05/walkthrough.md)
- [workshops/2025-05/walkthrough.yaml](workshops/2025-05/walkthrough.yaml)
- [workshops/2025-05/walkthrough/06-agent.baml](workshops/2025-05/walkthrough/06-agent.baml)
- [workshops/2025-05/walkthrough/08-server.ts](workshops/2025-05/walkthrough/08-server.ts)
- [workshops/2025-05/walkthrough/09-server.ts](workshops/2025-05/walkthrough/09-server.ts)
- [workshops/2025-05/walkthrough/10-server.ts](workshops/2025-05/walkthrough/10-server.ts)
- [workshops/2025-05/walkthrough/12-1-server-init.ts](workshops/2025-05/walkthrough/12-1-server-init.ts)
- [workshops/2025-05/walkthrough/12-server.ts](workshops/2025-05/walkthrough/12-server.ts)
- [workshops/2025-05/walkthrough/12aa-server.ts](workshops/2025-05/walkthrough/12aa-server.ts)
- [workshops/2025-05/walkthrough/12b-server.ts](workshops/2025-05/walkthrough/12b-server.ts)

</details>



This document covers the TypeScript-based workshop tutorial for building 12-factor agents from scratch. The workshop provides a comprehensive, step-by-step guide to implementing agents using BAML, Express servers, and human-in-the-loop (HITL) workflows.

## Workshop Structure and Progression

The TypeScript workshop is organized as a progressive tutorial with 12 sections, each building upon the previous one. The workshop is defined primarily through `walkthrough.yaml` configuration files that generate both documentation and working code sections.

```mermaid
graph TD
    A["walkthrough.yaml"] --> B["walkthroughgen CLI"]
    B --> C["Generated Sections"]
    B --> D["walkthrough.md"]
    C --> E["00-hello-world/"]
    C --> F["01-cli-and-agent/"]
    C --> G["02-calculator-tools/"]
    C --> H["03-tool-loop/"]
    C --> I["...chapters 4-12"]
    
    J["Individual Chapter Files"] --> K["package.json"]
    J --> L["src/agent.ts"]
    J --> M["baml_src/agent.baml"]
    J --> N["src/cli.ts"]
    J --> O["src/server.ts"]
```

**Workshop Progression Flow**

Sources: [workshops/2025-05/walkthrough.yaml:1-672](), [workshops/2025-05-17/walkthrough.yaml:1-684]()

### Chapter Breakdown

| Chapter | Title | Focus | Key Files |
|---------|-------|-------|-----------|
| 0 | Hello World | Basic TypeScript setup | `package.json`, `tsconfig.json`, `src/index.ts` |
| 1 | CLI and Agent Loop | BAML integration, basic agent | `src/agent.ts`, `baml_src/agent.baml` |
| 2 | Calculator Tools | Tool definitions | `baml_src/tool_calculator.baml` |
| 3 | Tool Loop | Agent execution loop | Updated `src/agent.ts` |
| 4 | BAML Tests | Testing framework | Test cases in BAML files |
| 5 | Human Tools | Human interaction | `ClarificationRequest` tools |
| 6 | Prompt Customization | Reasoning steps | Enhanced BAML prompts |
| 7 | Context Window | Serialization formats | JSON/XML context handling |
| 8 | API Endpoints | Express server | `src/server.ts` |
| 9 | State Management | Async processing | `src/state.ts`, `ThreadStore` |
| 10 | Human Approval | Approval workflows | Enhanced server endpoints |
| 11 | HumanLayer Email | Email integration | HumanLayer SDK integration |
| 12 | Webhooks | Async Resume | `/webhook` endpoint |

Sources: [workshops/2025-05/walkthrough.yaml:19-671](), [workshops/2025-05/walkthrough/12-server.ts:1-106]()

## Core Technical Architecture

The workshop builds toward a complete agent system where the LLM acts as a "next step" decider over a stateful thread of events.

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL_IN["'can you add 3 and 4'"]
        NL_OUT["'The sum is 7'"]
    end

    subgraph "Code Entity Space"
        direction TB
        T["Thread Class"]
        E["Event Interface"]
        AL["agentLoop()"]
        DNS["b.DetermineNextStep()"]
        TS["ThreadStore"]
        HNS["handleNextStep()"]
    end

    NL_IN --> T
    T -- "serializeForLLM()" --> DNS
    DNS -- "returns AgentResponse" --> AL
    AL -- "calls" --> HNS
    HNS -- "updates" --> T
    T -- "stored in" --> TS
    T -- "final message" --> NL_OUT
```

**Bridging Natural Language to Code Entities**

Sources: [workshops/2025-05/walkthrough/01-agent.ts:303-320](), [workshops/2025-05/walkthrough/03-agent.ts:1-171](), [workshops/2025-05/walkthrough/09-server.ts:1-75]()

### Key Implementation Patterns

#### Thread and Event Management
The `Thread` class is the central state object. It maintains an array of `Event` objects, which are the single source of truth for both business state and execution history.
- `Thread.events: Event[]`: Stores `user_input`, `tool_call`, `tool_response`, and `human_response`.
- `Thread.serializeForLLM()`: Converts the event log into a string format (JSON or XML) for the LLM.

Sources: [workshops/2025-05/walkthrough/01-agent.ts:308-320]()

#### Agent Loop and Tool Execution
The `agentLoop` function runs a `while` loop that calls `DetermineNextStep`. If the LLM returns a tool call (e.g., `add`, `subtract`), the loop calls `handleNextStep` to execute the logic and appends a `tool_response` to the thread.

Sources: [workshops/2025-05/walkthrough/03-agent.ts:35-60]()

## BAML Integration and Testing

### BAML Configuration
BAML allows defining structured output schemas and prompt templates. The workshop demonstrates configuring clients for different providers:
- **OpenAI**: `client "openai/gpt-4o"` [workshops/2025-05/walkthrough/01-agent.baml:111]()
- **Baseten (Qwen3)**: Used in the May 17th variant [workshops/2025-05-17/walkthrough/01-agent.baml:6-12]()

### Testing Framework
BAML's built-in testing is used to verify agent logic without running the full TypeScript loop.
- **Assertions**: `@@assert(intent, {{this.intent == "multiply"}})` ensures the LLM selects the correct tool. [workshops/2025-05-17/walkthrough/06-agent.baml:82]()
- **Scenario Replay**: Tests can simulate multi-step threads by passing a JSON array of events to the `thread` argument. [workshops/2025-05-17/walkthrough/06-agent.baml:85-135]()

## Server Implementation and APIs

The workshop transitions from a CLI to an Express server to demonstrate Factor 6 (Launch/Pause/Resume).

```mermaid
sequenceDiagram
    participant U as User
    participant S as Express Server
    participant TS as ThreadStore
    participant AL as agentLoop
    participant HL as HumanLayer

    U->>S: POST /thread {message: "..."}
    S->>TS: create(thread)
    S->>AL: run(thread)
    AL-->>S: returns (Human Approval Required)
    S->>HL: createHumanContact()
    S-->>U: 200 OK {status: "processing"}
    
    HL->>S: POST /webhook (Human Response)
    S->>TS: get(threadId)
    S->>AL: resume(thread)
    AL-->>S: returns (Done)
    S->>TS: update(thread)
```

**Asynchronous Human-in-the-Loop Flow**

Sources: [workshops/2025-05/walkthrough/12-server.ts:31-99]()

### Endpoints and State
- `POST /thread`: Initializes a `Thread`, stores it in `ThreadStore`, and starts `agentLoop`. [workshops/2025-05/walkthrough/09-server.ts:12-34]()
- `GET /thread/:id`: Retrieves the current event log for a specific thread. [workshops/2025-05/walkthrough/09-server.ts:37-43]()
- `POST /webhook`: Handles incoming responses from the HumanLayer SDK to resume a paused agent. [workshops/2025-05/walkthrough/12-server.ts:78-99]()

## Human-in-the-Loop Integration

### HumanLayer SDK
The tutorial integrates the `humanlayer` package to handle asynchronous human contact via email or Slack.
- `createHumanContact()`: Dispatches a request to a human. [workshops/2025-05/walkthrough/12-server.ts:49-57]()
- `V1Beta2HumanContactCompleted`: Type definition for the webhook payload received when a human responds. [workshops/2025-05/walkthrough/12-server.ts:72]()

### Approval Workflows
In Chapter 10, the server is updated to handle specific `ApprovalPayload` types, allowing humans to explicitly approve or deny a `tool_call` before it is executed by `handleNextStep`. [workshops/2025-05/walkthrough/10-server.ts:46-57]()

Sources: [workshops/2025-05/walkthrough/12-server.ts:1-106](), [workshops/2025-05/walkthrough/10-server.ts:60-105]()

---

# Page: Example Applications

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

# Page: DeployBot

# DeployBot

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



DeployBot is a production deployment agent that demonstrates the practical application of 12-factor agent principles within a larger deterministic workflow. It serves as a concrete example of how micro-agents can handle human-in-the-loop approval processes while maintaining reliability and auditability in critical deployment scenarios.

## Overview

DeployBot operates as a focused micro-agent responsible for managing production deployments that require human approval. Rather than attempting to handle the entire deployment pipeline autonomously, it focuses specifically on the human interaction and decision-making portions of the deployment process, while deterministic code handles the actual infrastructure operations.

The system exemplifies several key 12-factor agent principles:
- **Factor 7**: Human interaction through structured tool calls [content/brief-history-of-software.md:112-114]().
- **Factor 10**: Small, focused scope (typically 3-10 steps) to prevent context saturation [content/factor-10-small-focused-agents.md:9-12]().
- **Factor 1**: Natural language input converted to specific deployment actions [content/brief-history-of-software.md:112]().
- **Factor 6**: Launch/Pause/Resume capabilities for asynchronous human feedback [content/brief-history-of-software.md:112]().

Sources: [README.md:118-140](), [content/brief-history-of-software.md:106-120]()

## System Architecture

DeployBot operates within a broader deterministic Directed Acyclic Graph (DAG). The agent is triggered only when human judgment is required, such as approving a promotion from staging to production.

### Deployment Pipeline Integration

```mermaid
graph TB
    subgraph "Deterministic_Infrastructure_Code"
        [PR_Merge] --> [Deploy_Staging]
        [Deploy_Staging] --> [Run_E2E_Tests]
        [Run_E2E_Tests] --> [Trigger_DeployBot_Agent]
        
        [Execute_Backend_Deploy] --> [Execute_Frontend_Deploy]
        [Execute_Frontend_Deploy] --> [Run_Prod_E2E_Tests]
    end
    
    subgraph "DeployBot_Micro_Agent"
        [Trigger_DeployBot_Agent] --> [determine_next_step]
        [determine_next_step] --> [Tool_Call_Contact_Human]
        [Human_Response_Webhook] --> [determine_next_step]
        [determine_next_step] --> [Tool_Call_Deploy_Action]
    end
    
    [Tool_Call_Deploy_Action] --> [Execute_Backend_Deploy]
```

Sources: [content/brief-history-of-software.md:106-120](), [content/brief-history-of-software.md:122-140]()

## Agent Decision Loop

DeployBot follows the standard agentic loop pattern but is constrained to a specific set of deployment tools. It uses a `determine_next_step` function to decide between deploying components or asking for clarification.

### Logic Flow

```mermaid
graph TD
    [Start_Event] --> [Agent_determine_next_step]
    [Agent_determine_next_step] --> [Decision_Switch]
    
    [Decision_Switch] -->|intent_deploy_backend_to_prod| [Execute_Backend_Tool]
    [Decision_Switch] -->|intent_list_git_tags| [Execute_Git_Tags_Tool]
    [Decision_Switch] -->|intent_done_for_now| [Notify_Human_and_Pause]
    
    [Execute_Backend_Tool] --> [Append_Result_to_Thread]
    [Execute_Git_Tags_Tool] --> [Append_Result_to_Thread]
    [Append_Result_to_Thread] --> [Agent_determine_next_step]
    
    [Notify_Human_and_Pause] --> [Wait_for_Resume_Webhook]
    [Wait_for_Resume_Webhook] --> [Append_Human_Input_to_Thread]
    [Append_Human_Input_to_Thread] --> [Agent_determine_next_step]
```

Sources: [content/brief-history-of-software.md:55-67](), [content/appendix-13-pre-fetch.md:30-52]()

## Key Implementation Patterns

### Factor 13: Pre-fetching Context
To reduce latency and token round-trips, DeployBot often pre-fetches environment state (like git tags) before the LLM even asks for it. This allows the model to immediately propose a deployment tag rather than calling a "list tags" tool first.

```python
# Deterministic pre-fetch before agent loop
git_tags = await fetch_git_tags()
# Inject tags directly into the initial prompt context
next_step = await determine_next_step(thread, git_tags)
```
Sources: [content/appendix-13-pre-fetch.md:88-92](), [content/appendix-13-pre-fetch.md:147-148]()

### Factor 7: Human Interaction as a Tool
DeployBot treats the human as an asynchronous resource. When the agent reaches a state requiring approval, it uses a `contact_human` or `done_for_now` intent to pause execution and send a notification (e.g., via Slack or Email).

| Input Intent | Agent Output (Tool Call) | Human Action |
|--------------|--------------------------|--------------|
| "Deploy SHA 4af9" | `deploy_frontend_to_prod(sha="4af9")` | Human: "Deploy backend first" |
| Feedback Received | `deploy_backend_to_prod(sha="4af9")` | Human: "Approved" |
| Approval Received | `execute_deploy` | Deployment proceeds |

Sources: [content/brief-history-of-software.md:112-114](), [content/factor-11-trigger-from-anywhere.md:14-15]()

## Production Considerations

### Context Management
DeployBot is strictly limited to 3-20 steps. If a deployment process becomes more complex, it is broken down into multiple micro-agents within the deterministic DAG to prevent the LLM from "spinning" or losing focus as the context window grows.

### Triggering and Accessibility
Following Factor 11, DeployBot is designed to be triggered from anywhere—Slack, webhooks, or CLI—and meets the human where they are to provide approvals, enabling "High Stakes Tools" to be used safely with audit trails.

Sources: [content/factor-10-small-focused-agents.md:9](), [content/factor-11-trigger-from-anywhere.md:9-15]()

---

# Page: Calculator Agent

# Calculator Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/create-12-factor-agent/template/.gitignore](packages/create-12-factor-agent/template/.gitignore)
- [packages/create-12-factor-agent/template/baml_src/agent.baml](packages/create-12-factor-agent/template/baml_src/agent.baml)
- [packages/create-12-factor-agent/template/baml_src/tool_calculator.baml](packages/create-12-factor-agent/template/baml_src/tool_calculator.baml)
- [packages/create-12-factor-agent/template/package-lock.json](packages/create-12-factor-agent/template/package-lock.json)
- [packages/create-12-factor-agent/template/package.json](packages/create-12-factor-agent/template/package.json)
- [packages/create-12-factor-agent/template/src/agent.ts](packages/create-12-factor-agent/template/src/agent.ts)
- [packages/create-12-factor-agent/template/src/cli.ts](packages/create-12-factor-agent/template/src/cli.ts)
- [packages/create-12-factor-agent/template/src/index.ts](packages/create-12-factor-agent/template/src/index.ts)
- [packages/create-12-factor-agent/template/src/server.ts](packages/create-12-factor-agent/template/src/server.ts)
- [packages/create-12-factor-agent/template/src/state.ts](packages/create-12-factor-agent/template/src/state.ts)
- [workshops/2025-05-17/.gitignore](workshops/2025-05-17/.gitignore)
- [workshops/2025-05-17/walkthrough.md](workshops/2025-05-17/walkthrough.md)
- [workshops/2025-05-17/walkthrough.yaml](workshops/2025-05-17/walkthrough.yaml)
- [workshops/2025-05/sections/01-cli-and-agent/README.md](workshops/2025-05/sections/01-cli-and-agent/README.md)
- [workshops/2025-05/sections/11-humanlayer-approval/README.md](workshops/2025-05/sections/11-humanlayer-approval/README.md)
- [workshops/2025-05/sections/final/README.md](workshops/2025-05/sections/final/README.md)
- [workshops/2025-05/walkthrough.md](workshops/2025-05/walkthrough.md)
- [workshops/2025-05/walkthrough.yaml](workshops/2025-05/walkthrough.yaml)
- [workshops/2025-05/walkthrough/06-agent.baml](workshops/2025-05/walkthrough/06-agent.baml)
- [workshops/2025-07-16/walkthrough/05-agent.py](workshops/2025-07-16/walkthrough/05-agent.py)
- [workshops/2025-07-16/walkthrough/07-agent.py](workshops/2025-07-16/walkthrough/07-agent.py)
- [workshops/2025-07-16/walkthrough_python_enhanced.yaml](workshops/2025-07-16/walkthrough_python_enhanced.yaml)

</details>



The Calculator Agent is a reference implementation that demonstrates the core principles of 12-factor agents through a simple arithmetic calculator interface. It serves as an educational example showing how to build agents that convert natural language requests into structured tool calls, manage conversation state, and integrate human-in-the-loop workflows.

This document covers the Calculator Agent's architecture, implementation patterns, and progression from basic tool calling to advanced features like human approval workflows. For information about the broader 12-factor methodology, see [12-Factor Agents Overview](#1).

## Core Architecture

The Calculator Agent implements several key 12-factor principles through a layered architecture that separates natural language processing, tool execution, and state management.

### Agent Loop Pattern

The core execution logic resides in `agentLoop`, which iteratively calls `DetermineNextStep` until a terminal state (`done_for_now`) or a state requiring external intervention is reached.

```mermaid
graph TD
    A["User Input"] --> B["Thread.events"]
    B --> C["DetermineNextStep()"]
    C --> D{"Intent Classification"}
    D -->|"add"| E["AddTool"]
    D -->|"subtract"| F["SubtractTool"] 
    D -->|"multiply"| G["MultiplyTool"]
    D -->|"divide"| H["DivideTool"]
    D -->|"request_more_information"| I["ClarificationRequest"]
    D -->|"done_for_now"| J["DoneForNow"]
    E --> K["handleNextStep()"]
    F --> K
    G --> K
    H --> K
    K --> L["tool_response event"]
    L --> B
    I --> M["Human Input"]
    M --> N["human_response event"]
    N --> B
    J --> O["Final Response"]
```

Sources: [packages/create-12-factor-agent/template/src/agent.ts:89-114](), [workshops/2025-07-16/walkthrough/05-agent.py:4-72](), [workshops/2025-05/walkthrough.yaml:166-182]()

### BAML Integration Architecture

BAML (Boundary Markup Language) is used to define the schema for tool calls and the prompt logic for the LLM. The `DetermineNextStep` function is the primary entry point for the agent's decision-making.

```mermaid
graph TB
    subgraph "BAML Layer (baml_src/)"
        A["DetermineNextStep function"]
        B["CalculatorTools union type"]
        C["HumanTools union type"]
        D["baml_client generated code"]
    end
    
    subgraph "Agent Layer (src/agent.ts)"  
        E["agentLoop()"]
        F["Thread class"]
        G["handleNextStep()"]
    end
    
    subgraph "Tool Implementation"
        H["AddTool logic"]
        I["SubtractTool logic"] 
        J["MultiplyTool logic"]
        K["DivideTool logic"]
    end
    
    A --> D
    B --> A
    C --> A
    D --> E
    E --> F
    E --> G
    G --> H
    G --> I
    G --> J
    G --> K
    F --> A
```

Sources: [packages/create-12-factor-agent/template/baml_src/agent.baml:30-58](), [packages/create-12-factor-agent/template/baml_src/tool_calculator.baml:1-25](), [packages/create-12-factor-agent/template/src/agent.ts:51-87]()

## State Management

The Calculator Agent uses an event-based state management system through the `Thread` class, which implements Factor 5 (Unify Execution State) by storing both business logic and execution state in a single event stream.

### Thread Event Schema

| Event Type | Data Structure | Purpose |
|------------|---------------|---------|
| `user_input` | `string` | Initial user request |
| `tool_call` | `{intent, ...args}` | LLM's structured tool invocation |
| `tool_response` | `number \| string` | Result of a calculator operation |
| `human_response` | `string` | Feedback or input from a human |
| `conversation.created`| `string` | Trigger event for server-side flows |

### Thread Serialization

The `Thread` class provides serialization logic to transform the event history into a format suitable for the LLM's context window.

```mermaid
graph LR
    A["Thread.events[]"] --> B["serializeForLLM()"]
    B --> C["serializeOneEvent()"]
    C --> D["XML-like Tagged Format"]
    D --> E["BAML DetermineNextStep(thread: string)"]
```

Sources: [packages/create-12-factor-agent/template/src/agent.ts:16-32](), [workshops/2025-07-16/walkthrough/07-agent.py:4-36]()

## Tool Definitions

Tools are defined as BAML classes. This allows the LLM to return structured objects that map directly to code execution.

### BAML Tool Schema

```mermaid
classDiagram
    class CalculatorTools {
        <<union>>
    }
    
    class AddTool {
        +string intent "add"
        +int a
        +int b
    }
    
    class DivideTool {
        +string intent "divide"
        +int a
        +int b
    }
    
    CalculatorTools <|-- AddTool
    CalculatorTools <|-- DivideTool
```

Sources: [packages/create-12-factor-agent/template/baml_src/tool_calculator.baml:1-25](), [packages/create-12-factor-agent/template/baml_src/agent.baml:26-28]()

## Human-in-the-Loop Integration

The Calculator Agent demonstrates Factor 7 (Contact Humans with Tool Calls) through both CLI prompts and automated SDK integrations.

### Human Approval Workflow

For "scary" operations like division (or refunds in extended examples), the agent pauses execution to wait for human approval. In the `agentLoop`, certain intents trigger a return from the loop before execution occurs.

```mermaid
sequenceDiagram
    participant User
    participant Agent as "agentLoop()"
    participant Outer as "cliOuterLoop / server.ts"
    participant Human as "Human Approver"
    
    User->>Agent: "divide 10 by 2"
    Agent->>Agent: DetermineNextStep -> DivideTool
    Agent-->>Outer: Return Thread (lastEvent: divide)
    Outer->>Human: approveCLI() / createFunctionCall()
    Human->>Outer: Approved
    Outer->>Agent: resume with handleNextStep()
    Agent->>User: "Result is 5"
```

Sources: [packages/create-12-factor-agent/template/src/agent.ts:105-107](), [packages/create-12-factor-agent/template/src/cli.ts:67-81](), [packages/create-12-factor-agent/template/src/server.ts:136-150]()

## CLI and API Interfaces

The agent can be run locally via a CLI or deployed as a web server that responds to webhooks.

### CLI Interface

The CLI uses `readline` to facilitate a synchronous-feeling conversation while maintaining the stateless nature of the underlying agent.

Sources: [packages/create-12-factor-agent/template/src/cli.ts:10-37](), [packages/create-12-factor-agent/template/src/cli.ts:101-133]()

### HTTP API Endpoints

The `server.ts` implementation provides a production-ready pattern for handling asynchronous human interactions via the HumanLayer SDK.

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/v1/conversations` | POST | Webhook endpoint for HumanLayer events (created, completed) |

Sources: [packages/create-12-factor-agent/template/src/server.ts:157-157](), [packages/create-12-factor-agent/template/src/server.ts:59-154]()

## Testing Framework

BAML tests allow for deterministic validation of the agent's intent classification and parameter extraction.

### Assertion Patterns

The agent uses `@@assert` to ensure the LLM correctly interprets complex math requests and handles clarification scenarios.

```rust
test LongMath {
  functions [DetermineNextStep]
  args {
    thread #"..."
  }
  @@assert(intent, {{this.intent == "done_for_now"}})
  @@assert(answer, {{"18" in this.message}})
}
```

Sources: [packages/create-12-factor-agent/template/baml_src/agent.baml:85-130](), [packages/create-12-factor-agent/template/baml_src/agent.baml:146-166]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [hack/contributors_markdown/.python-version](hack/contributors_markdown/.python-version)
- [hack/contributors_markdown/README.md](hack/contributors_markdown/README.md)
- [hack/contributors_markdown/contributors_markdown.py](hack/contributors_markdown/contributors_markdown.py)
- [hack/contributors_markdown/pyproject.toml](hack/contributors_markdown/pyproject.toml)
- [hack/contributors_markdown/uv.lock](hack/contributors_markdown/uv.lock)
- [img/1a0-small-focused-agents.png](img/1a0-small-focused-agents.png)
- [img/1b0-trigger-from-anywhere.png](img/1b0-trigger-from-anywhere.png)
- [img/1c0-stateless-reducer.png](img/1c0-stateless-reducer.png)
- [img/1c5-agent-foldl.png](img/1c5-agent-foldl.png)

</details>



This page provides information about contributing to the 12-Factor Agents project, including methodology development, documentation improvements, workshop content, and development tooling enhancements. For information about the project's license terms, see [License](#8.2). For recognition of current contributors, see [Contributors](#8.1).

## Contribution Types

The 12-Factor Agents project welcomes several types of contributions across different areas of the methodology, educational content, and tooling ecosystem.

### Core Methodology Contributions
Contributions to the fundamental 12-factor principles and their documentation, including refinements to factor definitions and theoretical foundations.

### Development Tooling Contributions
Enhancements to the development tools that support building 12-factor agents, including the `walkthroughgen` CLI system and specialized scripts like the `contributors_markdown.py` tool [hack/contributors_markdown/contributors_markdown.py:1-18]().

### Workshop and Educational Content
Improvements to workshop materials and tutorials that help developers learn and apply the 12-factor methodology.

### Implementation Example Contributions
Code contributions to reference implementations demonstrating 12-factor agent patterns, including BAML integrations, Thread management systems, and human-in-the-loop workflows.

## Contribution Architecture

The diagram below shows the key contribution areas and their relationship to the codebase structure:

```mermaid
graph TB
    subgraph "Contribution Areas"
        DOC["Documentation<br/>README.md"]
        TOOLS["Development Tools<br/>walkthroughgen/"]
        HACK["Utility Scripts<br/>hack/contributors_markdown/"]
        WORKSHOPS["Workshop Content<br/>workshops/"]
        BAML["BAML Definitions<br/>baml_src/"]
    end
    
    subgraph "Contribution Process"
        FORK["Fork Repository"]
        BRANCH["Create Feature Branch"]
        DEVELOP["Make Changes"]
        TEST["Test Changes"]
        PR["Submit Pull Request"]
    end
    
    subgraph "Core System Components"
        CONTRIB_TOOL["contributors_markdown.py<br/>hack/contributors_markdown/"]
        BAML_SRC["BAML Functions<br/>baml_src/"]
        WORKSHOP_PY["Python Workshops<br/>workshops/2025-07-16/"]
        WORKSHOP_TS["TypeScript Workshops<br/>workshops/2025-05/"]
    end
    
    FORK --> BRANCH
    BRANCH --> DEVELOP
    DEVELOP --> TEST
    TEST --> PR
    
    DOC --> DEVELOP
    TOOLS --> DEVELOP
    HACK --> DEVELOP
    WORKSHOPS --> DEVELOP
    BAML --> DEVELOP
    
    HACK --> CONTRIB_TOOL
    BAML --> BAML_SRC
    WORKSHOPS --> WORKSHOP_PY
    WORKSHOPS --> WORKSHOP_TS
```

Sources: [hack/contributors_markdown/contributors_markdown.py:1-18](), [hack/contributors_markdown/pyproject.toml:1-9]()

## Development Environment Setup

Setting up a development environment requires Node.js for the development tooling and Python for utility scripts and workshop implementations.

### Prerequisites
- Node.js 18+ and npm/yarn/bun for tooling.
- Python 3.13+ for utility scripts [hack/contributors_markdown/.python-version:1-1]().
- `uv` or `pip` for Python dependency management [hack/contributors_markdown/uv.lock:1-5]().

### Project Setup
Clone the repository and set up dependencies:

```bash
git clone https://github.com/humanlayer/12-factor-agents.git
cd 12-factor-agents
```

### Utility Script Development
To work with the contributor grid generator:
```bash
cd hack/contributors_markdown
# Install dependencies (requests)
pip install -r requirements.txt 
```

Sources: [hack/contributors_markdown/pyproject.toml:6-9](), [hack/contributors_markdown/contributors_markdown.py:27-28]()

## Contributor Recognition

Contributors are recognized through an automated process using the `contributors_markdown.py` script. This tool fetches data from the GitHub REST API [hack/contributors_markdown/contributors_markdown.py:29-30]() and generates a Markdown grid of linked avatar images [hack/contributors_markdown/contributors_markdown.py:54-72]().

### Contributor Tool Execution
The script requires a GitHub repository in `owner/name` format and a Personal Access Token [hack/contributors_markdown/contributors_markdown.py:76-80]().

```bash
python contributors_markdown.py --repo humanlayer/12-factor-agents --token YOUR_TOKEN --output CONTRIBUTORS.md
```

For details, see [Contributors](#8.1).

## License and Legal Information

All contributions to the 12-Factor Agents project are subject to the **Apache License 2.0** [LICENSE:1-3](). By submitting contributions, you agree to license your work under these terms.

### Key License Points
- **Contribution Definition**: Any work of authorship intentionally submitted for inclusion [LICENSE:49-61]().
- **Grant of Rights**: Each contributor grants a perpetual, worldwide, royalty-free copyright and patent license [LICENSE:63-88]().
- **Redistribution**: You must provide a copy of the license and retain all attribution notices [LICENSE:90-112]().

For the full legal text, see [License](#8.2).

## Contribution Mapping

The following diagram bridges the natural language contribution tasks to the specific code entities responsible for them.

```mermaid
graph LR
    subgraph "Natural Language Task"
        T1["Update Contributor List"]
        T2["Change License Terms"]
        T3["Update Dependencies"]
    end

    subgraph "Code Entity Space"
        E1["hack/contributors_markdown/contributors_markdown.py"]
        E2["LICENSE"]
        E3["hack/contributors_markdown/pyproject.toml"]
        E4["fetch_contributors()"]
        E5["build_markdown()"]
    end

    T1 -- "Executed by" --> E1
    E1 -- "Uses function" --> E4
    E1 -- "Uses function" --> E5
    T2 -- "Defined in" --> E2
    T3 -- "Configured in" --> E3
```

Sources: [LICENSE:1-5](), [hack/contributors_markdown/contributors_markdown.py:32-34](), [hack/contributors_markdown/contributors_markdown.py:54-55](), [hack/contributors_markdown/pyproject.toml:1-9]()

---

# Page: Contributors

# Contributors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [hack/contributors_markdown/.python-version](hack/contributors_markdown/.python-version)
- [hack/contributors_markdown/README.md](hack/contributors_markdown/README.md)
- [hack/contributors_markdown/contributors_markdown.py](hack/contributors_markdown/contributors_markdown.py)
- [hack/contributors_markdown/pyproject.toml](hack/contributors_markdown/pyproject.toml)
- [hack/contributors_markdown/uv.lock](hack/contributors_markdown/uv.lock)
- [img/1a0-small-focused-agents.png](img/1a0-small-focused-agents.png)
- [img/1b0-trigger-from-anywhere.png](img/1b0-trigger-from-anywhere.png)
- [img/1c0-stateless-reducer.png](img/1c0-stateless-reducer.png)
- [img/1c5-agent-foldl.png](img/1c5-agent-foldl.png)

</details>



This document covers the contributor recognition system for the 12-factor-agents project, including the automated tooling for generating contributor documentation from GitHub API data. The system provides both recognition of project contributors and technical utilities for maintaining contributor documentation.

## Overview

The contributors system serves two primary functions: recognizing individuals who have contributed to the project and providing automated tooling to maintain up-to-date contributor documentation. The system leverages the GitHub Contributors API to fetch contribution data and generates visual contributor grids in Markdown format.

## Contributor Generation Tool

The project includes a dedicated Python tool, `contributors_markdown.py`, for automatically generating contributor documentation. This tool fetches contributor data from GitHub and formats it into visual grids suitable for embedding in documentation.

### Tool Architecture

The following diagram maps the high-level data flow to specific code entities within the `contributors_markdown` package.

```mermaid
graph TB
    CLI["contributors_markdown.py"] --> |"fetch_contributors()"| API["GitHub Contributors API"]
    API --> |"JSON response"| PARSER["Response Parser (batch = response.json())"]
    PARSER --> |"contributor objects"| BUILDER["build_markdown()"]
    BUILDER --> |"formatted markdown"| OUTPUT["Output Handler (sys.stdout or open(args.output))"]
    
    subgraph "Configuration"
        ARGS["argparse.ArgumentParser"]
        ENV["os.getenv('GITHUB_TOKEN')"]
        TOKEN["Bearer token"]
    end
    
    subgraph "Output Formats"
        STDOUT["Standard Output (sys.stdout)"]
        FILE["Markdown File (fh.write)"]
    end
    
    ARGS --> CLI
    ENV --> CLI
    TOKEN --> API
    OUTPUT --> STDOUT
    OUTPUT --> FILE
```

Sources: [hack/contributors_markdown/contributors_markdown.py:1-121]()

### Core Functions

The contributor generation system is built around several key functions:

| Function | Purpose | Input | Output |
|----------|---------|-------|--------|
| `fetch_contributors()` | Retrieve contributor data from GitHub API | `owner`, `repo`, `token` | `List[Dict]` of contributor objects |
| `build_markdown()` | Generate visual grid from contributor data | `contributors` list, `cols`, `image_size` | Markdown string |
| `main()` | CLI entry point and argument processing | `sys.argv` via `argparse` | Formatted output |

Sources: [hack/contributors_markdown/contributors_markdown.py:32-32](), [hack/contributors_markdown/contributors_markdown.py:54-54](), [hack/contributors_markdown/contributors_markdown.py:75-75]()

### API Integration

The tool integrates with the GitHub Contributors API through a paginated request system using the `requests` library.

```mermaid
graph LR
    START["Start Request"] --> |"page=1"| REQUEST["requests.get(url, headers)"]
    REQUEST --> |"response.json()"| CHECK{"batch empty?"}
    CHECK --> |"No"| BATCH["contributors.extend(batch)"]
    CHECK --> |"Yes"| END["Complete"]
    BATCH --> |"len(batch) < per_page"| END
    BATCH --> |"len(batch) == per_page"| NEXT["page++"]
    NEXT --> REQUEST
    
    subgraph "API_URL_TEMPLATE"
        URL["https://api.github.com/repos/{owner}/{repo}/contributors"]
    end
    
    REQUEST -.-> URL
```

The API integration handles authentication through Bearer tokens and implements proper error handling with `response.raise_for_status()`.

Sources: [hack/contributors_markdown/contributors_markdown.py:29-51]()

### Output Generation

The system generates Markdown grids by processing contributor data into linked avatar images. It uses the `login`, `avatar_url`, and `html_url` fields from the GitHub API response.

```mermaid
graph TD
    CONTRIBUTORS["List[Dict]"] --> |"for contributor in contributors"| EXTRACT["Extract login, avatar_url, html_url"]
    EXTRACT --> |"f-string formatting"| FORMAT["Format Cell"]
    FORMAT --> |"HTML img + Markdown link"| ROW["row.append(cell)"]
    ROW --> |"len(row) == cols"| LINE["lines.append(' '.join(row))"]
    ROW --> |"continue"| FORMAT
    LINE --> |"'\n\n'.join(lines)"| GRID["Markdown Grid"]
    
    subgraph "Cell Format String"
        CELL["'[<img src={avatar} width={image_size}px alt={login} />]({profile})'"]
    end
    
    FORMAT -.-> CELL
```

The output format creates a table-less grid where each contributor is represented by a linked avatar image that redirects to their GitHub profile.

Sources: [hack/contributors_markdown/contributors_markdown.py:54-72]()

### Configuration Options

The tool supports various configuration parameters via `argparse`:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--repo` | string | required | GitHub repository in "owner/name" format |
| `--token` | string | `GITHUB_TOKEN` env | GitHub Personal Access Token with `public_repo` scope |
| `--cols` | integer | 7 | Number of avatars per row in the generated grid |
| `--image_size` | integer | 80 | Pixel width for avatars |
| `--output`, `-o` | string | "-" | File to write into (defaults to `stdout`) |

Sources: [hack/contributors_markdown/contributors_markdown.py:76-81]()

### Project Structure and Dependencies

The contributor tool is organized as a standalone Python package using the `uv` package manager.

```mermaid
graph TB
    ROOT["hack/contributors_markdown/"] --> PY["contributors_markdown.py"]
    ROOT --> PROJ["pyproject.toml"]
    ROOT --> LOCK["uv.lock"]
    ROOT --> VER[".python-version"]
    
    subgraph "Package Dependencies"
        REQ["requests>=2.32.3"]
        CERT["certifi"]
        CHARSET["charset-normalizer"]
        IDNA["idna"]
        URLLIB["urllib3"]
    end
    
    PROJ --> REQ
    LOCK --> CERT
    LOCK --> CHARSET
    LOCK --> IDNA
    LOCK --> URLLIB
```

The project requires Python 3.13+ and relies on the `requests` library for all network operations.

Sources: [hack/contributors_markdown/pyproject.toml:1-9](), [hack/contributors_markdown/.python-version:1-1](), [hack/contributors_markdown/uv.lock:1-78]()

### Usage Integration

The contributor generation tool integrates into the project's documentation workflow by providing a command-line interface. The generated output includes a standard header: `<!-- AUTO-GENERATED BY generate_contributors_grid.py -->`.

```bash
# Example usage
python contributors_markdown.py --repo humanlayer/12-factor-agents --token $GITHUB_TOKEN --output CONTRIBUTORS.md
```

Sources: [hack/contributors_markdown/contributors_markdown.py:98-104](), [hack/contributors_markdown/contributors_markdown.py:111-114]()

---

# Page: License

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [img/1a0-small-focused-agents.png](img/1a0-small-focused-agents.png)
- [img/1b0-trigger-from-anywhere.png](img/1b0-trigger-from-anywhere.png)
- [img/1c0-stateless-reducer.png](img/1c0-stateless-reducer.png)
- [img/1c5-agent-foldl.png](img/1c5-agent-foldl.png)

</details>



This document covers the licensing terms and legal framework governing the use, modification, and distribution of the 12-Factor Agents project codebase and associated materials.

## Purpose and Scope

This page documents the Apache License 2.0 terms that apply to all code, documentation, and resources within the 12-Factor Agents project. The license defines the legal permissions, obligations, and restrictions for contributors and users of the project.

For information about contributing to the project, see [8.1 Contributors]().

## License Overview

The 12-Factor Agents project is licensed under the Apache License, Version 2.0, dated January 2004 [LICENSE:1-3](). This is a permissive open-source license that allows for broad use while providing patent protection and clear attribution requirements.

### License Structure

The license is organized into nine primary sections defining the relationship between the Licensor and the user ("You").

```mermaid
graph TB
    subgraph "Apache_License_2.0_Structure"
        [Section_1_Definitions] --> [Section_2_Copyright_Grant]
        [Section_2_Copyright_Grant] --> [Section_3_Patent_Grant]
        [Section_3_Patent_Grant] --> [Section_4_Redistribution]
        [Section_4_Redistribution] --> [Section_5_Submission_of_Contributions]
        [Section_5_Submission_of_Contributions] --> [Section_6_Trademarks]
        [Section_6_Trademarks] --> [Section_7_Disclaimer_of_Warranty]
        [Section_7_Disclaimer_of_Warranty] --> [Section_8_Limitation_of_Liability]
        [Section_8_Limitation_of_Liability] --> [Section_9_Accepting_Warranty_or_Support]
    end
```

**Sources:** [LICENSE:1-176]()

## Key Terms and Definitions

The license defines several important terms that govern its application [LICENSE:7-61]():

| Term | Definition |
|------|------------|
| **License** | The terms and conditions for use, reproduction, and distribution [LICENSE:9-10]() |
| **Licensor** | The copyright owner or entity granting the License [LICENSE:12]() |
| **You** | An individual or Legal Entity exercising permissions under the License [LICENSE:23-24]() |
| **Source** | The preferred form for making modifications (source code, documentation, configuration files) [LICENSE:26-28]() |
| **Object** | Any form resulting from mechanical transformation of Source form [LICENSE:30-33]() |
| **Work** | The work of authorship made available under the License [LICENSE:35-39]() |
| **Derivative Works** | Works based upon the Work that represent original authorship [LICENSE:41-47]() |
| **Contribution** | Any work intentionally submitted for inclusion in the Work [LICENSE:49-61]() |

**Sources:** [LICENSE:7-61]()

## Permissions Granted

### Copyright License Grant

The license grants users a perpetual, worldwide, non-exclusive, no-charge, royalty-free, irrevocable copyright license to [LICENSE:63-69]():

- Use and reproduce the Work.
- Modify and create Derivative Works.
- Publicly display and perform the Work.
- Distribute and sublicense the Work.

```mermaid
graph LR
    subgraph "Copyright_Permissions_Flow"
        [Use] --> [Reproduce]
        [Reproduce] --> [Modify]
        [Modify] --> [Distribute]
        [Distribute] --> [Sublicense]
        [Sublicense] --> [Sell]
    end
```

**Sources:** [LICENSE:63-72]()

### Patent License Grant

Contributors grant users a perpetual, worldwide, non-exclusive, no-charge, royalty-free, irrevocable patent license to make, use, offer to sell, sell, import, and transfer the Work [LICENSE:74-82](). This license is subject to termination if the user institutes patent litigation against any entity alleging the Work constitutes patent infringement [LICENSE:83-88]().

**Sources:** [LICENSE:74-88]()

## Obligations and Requirements

### Redistribution Requirements

When redistributing the Work or Derivative Works, you must meet specific conditions [LICENSE:90-93]():

1. **Include License Copy**: Provide recipients with a copy of the Apache License [LICENSE:95-96]().
2. **Mark Modified Files**: Cause any modified files to carry prominent notices stating that you changed the files [LICENSE:98-99]().
3. **Preserve Notices**: Retain all copyright, trademark, patent, and attribution notices from the Source form [LICENSE:101-105]().
4. **Include NOTICE File**: If the Work includes a "NOTICE" text file, you must include a readable copy of the attribution notices contained within it [LICENSE:107-112]().

```mermaid
graph TD
    subgraph "Redistribution_Checklist"
        [Start_Redistribution] --> [Include_LICENSE_File]
        [Include_LICENSE_File] --> [Mark_Changed_Files]
        [Mark_Changed_Files] --> [Retain_Copyright_Notices]
        [Retain_Copyright_Notices] --> [Check_for_NOTICE_File]
        [Check_for_NOTICE_File] -->|Exists| [Include_NOTICE_Content]
        [Check_for_NOTICE_File] -->|Absent| [Finalize_Distribution]
        [Include_NOTICE_Content] --> [Finalize_Distribution]
    end
```

**Sources:** [LICENSE:90-122]()

## Limitations and Disclaimers

### Trademark Restrictions

The license does not grant permission to use trade names, trademarks, service marks, or product names of the Licensor, except for reasonable and customary use in describing the origin of the Work [LICENSE:139-142]().

### Warranty Disclaimer

The Work is provided on an "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied, including but not limited to warranties of title, non-infringement, merchantability, or fitness for a particular purpose [LICENSE:144-152]().

### Liability Limitation

Contributors shall not be liable for damages including direct, indirect, special, incidental, or consequential damages arising from use of the Work, except as required by applicable law [LICENSE:154-164]().

**Sources:** [LICENSE:139-164]()

## License Application to Codebase

The Apache License 2.0 applies to all assets within the repository, including source code, documentation, and graphical assets used to illustrate the 12-factor principles.

```mermaid
graph TB
    subgraph "Codebase_Entity_Coverage"
        [LICENSE_File] --- [Python_Source_Code]
        [LICENSE_File] --- [TypeScript_Source_Code]
        [LICENSE_File] --- [BAML_Schemas]
        [LICENSE_File] --- [Documentation_Markdown]
        [LICENSE_File] --- [Diagram_Assets]
    end

    subgraph "Specific_Files"
        [Python_Source_Code] --> [walkthroughgen_py_py]
        [TypeScript_Source_Code] --> [Thread_ts]
        [BAML_Schemas] --> [DetermineNextStep_baml]
        [Diagram_Assets] --> [1c0-stateless-reducer_png]
        [Diagram_Assets] --> [1c5-agent-foldl_png]
    end
```

**Sources:** [LICENSE:1-200](), [img/1c0-stateless-reducer.png:1-4](), [img/1c5-agent-foldl.png:1-10]()

## License Appendix

The license includes guidance for applying the Apache License to new work, recommending the inclusion of a boilerplate notice with copyright information and license reference [LICENSE:178-185]().

The standard notice format is:
```text
Copyright [yyyy] [name of copyright owner]

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
```

**Sources:** [LICENSE:187-200]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [content/appendix-13-pre-fetch.md](content/appendix-13-pre-fetch.md)
- [content/brief-history-of-software.md](content/brief-history-of-software.md)
- [content/factor-01-natural-language-to-tool-calls.md](content/factor-01-natural-language-to-tool-calls.md)
- [content/factor-02-own-your-prompts.md](content/factor-02-own-your-prompts.md)
- [content/factor-03-own-your-context-window.md](content/factor-03-own-your-context-window.md)
- [content/factor-04-tools-are-structured-outputs.md](content/factor-04-tools-are-structured-outputs.md)
- [content/factor-05-unify-execution-state.md](content/factor-05-unify-execution-state.md)
- [content/factor-06-launch-pause-resume.md](content/factor-06-launch-pause-resume.md)
- [content/factor-07-contact-humans-with-tools.md](content/factor-07-contact-humans-with-tools.md)
- [content/factor-08-own-your-control-flow.md](content/factor-08-own-your-control-flow.md)
- [content/factor-09-compact-errors.md](content/factor-09-compact-errors.md)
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
- [packages/create-12-factor-agent/template/.gitignore](packages/create-12-factor-agent/template/.gitignore)
- [packages/create-12-factor-agent/template/baml_src/agent.baml](packages/create-12-factor-agent/template/baml_src/agent.baml)
- [packages/create-12-factor-agent/template/baml_src/tool_calculator.baml](packages/create-12-factor-agent/template/baml_src/tool_calculator.baml)
- [packages/create-12-factor-agent/template/package-lock.json](packages/create-12-factor-agent/template/package-lock.json)
- [packages/create-12-factor-agent/template/package.json](packages/create-12-factor-agent/template/package.json)
- [packages/create-12-factor-agent/template/src/agent.ts](packages/create-12-factor-agent/template/src/agent.ts)
- [packages/create-12-factor-agent/template/src/cli.ts](packages/create-12-factor-agent/template/src/cli.ts)
- [packages/create-12-factor-agent/template/src/index.ts](packages/create-12-factor-agent/template/src/index.ts)
- [packages/create-12-factor-agent/template/src/server.ts](packages/create-12-factor-agent/template/src/server.ts)
- [packages/create-12-factor-agent/template/src/state.ts](packages/create-12-factor-agent/template/src/state.ts)
- [workshops/2025-05-17/.gitignore](workshops/2025-05-17/.gitignore)
- [workshops/2025-05-17/walkthrough.md](workshops/2025-05-17/walkthrough.md)
- [workshops/2025-05-17/walkthrough.yaml](workshops/2025-05-17/walkthrough.yaml)
- [workshops/2025-05/sections/01-cli-and-agent/README.md](workshops/2025-05/sections/01-cli-and-agent/README.md)
- [workshops/2025-05/sections/11-humanlayer-approval/README.md](workshops/2025-05/sections/11-humanlayer-approval/README.md)
- [workshops/2025-05/sections/final/README.md](workshops/2025-05/sections/final/README.md)
- [workshops/2025-05/walkthrough.md](workshops/2025-05/walkthrough.md)
- [workshops/2025-05/walkthrough.yaml](workshops/2025-05/walkthrough.yaml)
- [workshops/2025-05/walkthrough/06-agent.baml](workshops/2025-05/walkthrough/06-agent.baml)
- [workshops/2025-07-16/walkthrough/05-agent.py](workshops/2025-07-16/walkthrough/05-agent.py)
- [workshops/2025-07-16/walkthrough/07-agent.py](workshops/2025-07-16/walkthrough/07-agent.py)
- [workshops/2025-07-16/walkthrough_python_enhanced.yaml](workshops/2025-07-16/walkthrough_python_enhanced.yaml)

</details>



This glossary defines the technical terms, architectural patterns, and domain-specific jargon used throughout the 12-Factor Agents codebase. It serves as a reference for onboarding engineers to understand how natural language concepts map to specific code implementations.

## Core Agent Loop Terms

### Agentic Loop
The fundamental execution cycle of an agent. Unlike traditional software that follows a fixed DAG (Directed Acyclic Graph), an agent uses an LLM to determine transitions dynamically based on the current state and goal [content/brief-history-of-software.md:46-54]().

**The loop consists of three main phases:**
1. **DetermineNextStep**: The LLM evaluates the `Thread` history and selects a tool to call or concludes the task [content/brief-history-of-software.md:55-67]().
2. **ExecuteStep**: Deterministic code runs the logic associated with the selected tool [content/brief-history-of-software.md:55-67]().
3. **Append**: The result is added to the `Thread` and the loop repeats [content/brief-history-of-software.md:55-67]().

### Micro-Agent
A design pattern where agents are restricted to small, well-defined scopes (typically 3-20 steps) and integrated into larger deterministic workflows [content/factor-10-small-focused-agents.md:5-9](). This prevents "spinning"—where an agent gets lost in a long context window and repeats failing actions [content/brief-history-of-software.md:89-94]().

### DetermineNextStep
The primary BAML function that acts as the agent's brain. It takes the serialized `Thread` as input and returns a structured union of possible tool calls or a terminal state [workshops/2025-05/walkthrough.yaml:145-148]().

**Code Mapping: Agent Loop to Implementation**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Intent"]
        B["Decision Making"]
        C["Action"]
    end

    subgraph "Code Entity Space"
        A --> D["Thread.events (Event[])"]
        B --> E["BAML: DetermineNextStep()"]
        C --> F["src/agent.ts: runAgent()"]
    end

    D -- "input" --> E
    E -- "returns Intent" --> F
    F -- "appends result" --> D
```

**Sources:** [content/brief-history-of-software.md:46-85](), [content/factor-10-small-focused-agents.md:3-9](), [workshops/2025-05/walkthrough.yaml:145-163]()

---

## State & Context Management

### Thread
A collection of `Events` representing the entire history of an agent's execution. It serves as the single source of truth for both business state and execution state [content/factor-03-own-your-context-window.md:122-124]().

### Event
The building block of a `Thread`. Events represent discrete occurrences: `user_input`, `tool_call`, `tool_response`, or `error` [content/factor-03-own-your-context-window.md:125-130]().

### Context Engineering
The practice of optimizing the data sent to the LLM. This includes prompt design, RAG, and custom serialization (like XML or YAML) to maximize token efficiency and model attention [content/factor-03-own-your-context-window.md:12-22]().

### Stateless Reducer
A pattern where the agent's state is not stored in memory but is "reduced" or re-calculated by folding over the event log (the `Thread`). This allows an agent to be resumed on any server by simply providing the event history [content/factor-12-stateless-reducer.md:1-10]().

**Data Flow: Thread to LLM Context**

```mermaid
graph LR
    subgraph "ThreadStore (Persistence)"
        TS["JSON/SQLite"]
    end

    subgraph "Stateless Reducer Logic"
        T["Thread Class"]
        EP["event_to_prompt()"]
        TP["thread_to_prompt()"]
    end

    subgraph "LLM Input"
        XML["XML/YAML Context"]
    end

    TS -- "Load" --> T
    T -- "Iterate Events" --> EP
    EP -- "Format" --> TP
    TP -- "Inject" --> XML
```

**Sources:** [content/factor-03-own-your-context-window.md:122-140](), [content/factor-12-stateless-reducer.md:1-10]()

---

## Tooling & Interaction

### BAML (Boundary Markup Language)
A domain-specific language used to define LLM functions and structured output schemas. It replaces traditional "tool registration" with type-safe function calls [workshops/2025-05/walkthrough.yaml:77-81]().

### Human-in-the-Loop (HITL)
A pattern where the agent treats a human as an asynchronous tool. When the agent needs approval or information, it outputs a `human_contact` intent and pauses execution until a response is received via a webhook [content/factor-07-contact-humans-with-tools.md:1-5]().

### Pre-fetching
An optimization technique (Factor 13) where data likely needed by the agent is fetched deterministically and injected into the context before the LLM even asks for it, saving a round-trip [content/appendix-13-pre-fetch.md:1-10]().

### Walkthroughgen
A tool used within this repository to generate interactive documentation and workshop code from YAML manifests [workshops/2025-05/walkthrough.yaml:1-18]().

| Term | Code Pointer | Description |
| :--- | :--- | :--- |
| `Thread` | [content/factor-03-own-your-context-window.md:122]() | Class managing the list of events. |
| `Event` | [content/factor-03-own-your-context-window.md:125]() | Interface for individual history items. |
| `DetermineNextStep` | [workshops/2025-05/walkthrough.yaml:145]() | BAML function for LLM decision logic. |
| `runAgent` | [workshops/2025-05/walkthrough.yaml:171]() | The `while(true)` loop implementation. |
| `thread_to_prompt` | [content/factor-03-own-your-context-window.md:138]() | Function that serializes history for LLM. |

**Sources:** [workshops/2025-05/walkthrough.yaml:77-104](), [content/appendix-13-pre-fetch.md:1-150](), [content/factor-03-own-your-context-window.md:122-140]()
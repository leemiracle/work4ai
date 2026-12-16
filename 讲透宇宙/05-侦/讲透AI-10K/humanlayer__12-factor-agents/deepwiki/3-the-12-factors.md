<!-- source: DeepWiki mcp.deepwiki.com · repo humanlayer/12-factor-agents · page 3 The 12 Factors · fetched 2026-11-19 -->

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


<!-- source: DeepWiki mcp.deepwiki.com · repo humanlayer/12-factor-agents · page 9 Glossary · fetched 2026-11-19 -->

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
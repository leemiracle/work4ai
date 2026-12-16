<!-- source: DeepWiki mcp.deepwiki.com · repo humanlayer/12-factor-agents · page 5 Implementation Guide · fetched 2026-11-19 -->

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


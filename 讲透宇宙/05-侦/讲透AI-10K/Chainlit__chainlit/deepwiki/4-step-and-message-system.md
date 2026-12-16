<!-- source: DeepWiki mcp.deepwiki.com · repo Chainlit/chainlit · page 4 Step and Message System · fetched 2026-11-19 -->

# Step and Message System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chainlit/data/__init__.py](backend/chainlit/data/__init__.py)
- [backend/chainlit/langchain/callbacks.py](backend/chainlit/langchain/callbacks.py)
- [backend/chainlit/llama_index/callbacks.py](backend/chainlit/llama_index/callbacks.py)
- [backend/chainlit/message.py](backend/chainlit/message.py)
- [backend/chainlit/step.py](backend/chainlit/step.py)
- [frontend/src/components/chat/Messages/Message/Step.tsx](frontend/src/components/chat/Messages/Message/Step.tsx)
- [libs/react-client/src/types/index.ts](libs/react-client/src/types/index.ts)
- [libs/react-client/src/types/step.ts](libs/react-client/src/types/step.ts)

</details>



## Purpose and Scope

This document describes the core Step and Message abstractions that form the foundation of Chainlit's execution tracking and UI display system. Steps represent individual units of execution (LLM calls, tool usage, chains, etc.), while Messages are specialized Steps for user-facing communication.

As a parent page, this section provides a high-level overview. For deep technical details, see the following child pages:
- [Step Lifecycle](#4.1) — Detailed documentation on Step creation, `send()`, `update()`, `remove()`, streaming, `auto_collapse`, and the `@step` decorator.
- [Message Types](#4.2) — Reference for `Message`, Ask-style interactive messages (`AskUserMessage`, `AskFileMessage`, `AskActionMessage`, `AskElementMessage`), and `ErrorMessage`.
- [Element System](#4.3) — Explanation of element types, attachment mechanisms, rendering, `ElementSidebar`, and scoped vs global elements.

---

## Overview: Step and Message Abstractions

Steps and Messages form a tree structure representing the execution flow of a Chainlit application. Each node in this tree can contain input/output data, timing information, LLM generation metadata, and attached elements like images or files.

### Code Entity Space to Natural Language Space

Title: Code and UI Abstraction Mapping

```mermaid
graph TB
    subgraph "Backend Code Entities (Code Space)"
        StepClass["Step class<br/>[backend/chainlit/step.py:173-200]"]
        MessageClass["Message class<br/>[backend/chainlit/message.py:202-225]"]
        StepDecorator["@step decorator<br/>[backend/chainlit/step.py:79-170]"]
        Emitter["ChainlitEmitter<br/>[backend/chainlit/emitter.py]"]
    end

    subgraph "Frontend Components (UI Space)"
        StepComponent["Step component<br/>[frontend/src/components/chat/Messages/Message/Step.tsx:19-108]"]
        MessageDisplay["Message display<br/>Markdown/Elements"]
        Loader["Task Loader<br/>stream_start / send_token"]
    end

    StepClass -- "serialized to StepDict" --> StepComponent
    MessageClass -- "renders as" --> MessageDisplay
    StepDecorator -- "wraps function as" --> StepClass
    Emitter -- "sends stream events" --> Loader
```
Sources: [backend/chainlit/step.py:173-200](), [backend/chainlit/message.py:202-225](), [frontend/src/components/chat/Messages/Message/Step.tsx:19-108](), [backend/chainlit/message.py:192-199]()

---

## Step Class Architecture

The `Step` class is the fundamental building block for tracking execution units. Each step represents a discrete operation with timing, input/output, and metadata.

### Core Properties

| Property | Type | Description |
|-----------|------|-------------|
| `id` | `str` | Unique identifier (UUID v4) [backend/chainlit/step.py:173-200]() |
| `name` | `str` | Display name in the UI [backend/chainlit/step.py:173-200]() |
| `type` | `TrueStepType` | Category: `llm`, `tool`, `run`, `assistant_message`, etc. [backend/chainlit/step.py:173-200]() |
| `parent_id` | `Optional[str]` | ID of the parent step for nested display [backend/chainlit/step.py:173-200]() |
| `input` | `str` | Input data, automatically serialized [backend/chainlit/step.py:173-200]() |
| `output` | `str` | Output data, automatically serialized [backend/chainlit/step.py:173-200]() |
| `generation` | `BaseGeneration` | LLM-specific metadata (tokens, model, etc.) [backend/chainlit/step.py:173-200]() |
| `auto_collapse` | `bool` | If true, the step collapses in UI after execution [backend/chainlit/step.py:173-200]() |

For details on step states and lifecycle management, see [Step Lifecycle](#4.1).

Sources: [backend/chainlit/step.py:173-200](), [libs/react-client/src/types/step.ts:15-40]()

---

## Step Usage Patterns

Chainlit provides multiple ways to instrument code to create steps.

### 1. Decorator Pattern
The `@step` decorator wraps functions to automatically capture inputs (via `inspect.signature`), outputs, and execution time [backend/chainlit/step.py:79-170]().
```python
@cl.step(type="tool", name="Search")
async def search_tool(query: str):
    return "Results for " + query
```

### 2. Context Manager Pattern
Used for manual instrumentation within a block of code, supporting both `async with` and `with` syntax [backend/chainlit/step.py:79-170]().

For comprehensive usage examples, see [Step Lifecycle](#4.1).

Sources: [backend/chainlit/step.py:79-170](), [backend/chainlit/step.py:72-76]()

---

## Message System

Messages extend the `Step` abstraction but are specialized for user-assistant interaction. They include support for interactive "Ask" patterns that pause execution for user feedback.

### Interaction Flow: Code to Socket

Title: Ask Message Interaction Flow

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Msg as "AskUserMessage [backend/chainlit/message.py]"
    participant Emit as "ChainlitEmitter [backend/chainlit/context.py]"
    participant SIO as "Socket.IO Handler"
    participant UI as "Frontend UI"

    App->>Msg: "send()"
    Msg->>Emit: "send_ask_user(step_dict, spec)"
    Emit->>SIO: "emit_call('ask', data)"
    SIO-->>UI: "WebSocket Event: 'ask'"
    UI-->>SIO: "User Response"
    SIO-->>Emit: "Return Response"
    Emit-->>Msg: "Return Dict"
    Msg-->>App: "Return User Input"
```
Sources: [backend/chainlit/message.py:159-175]()

For details on all message classes and interactive prompts, see [Message Types](#4.2).

---

## Element System

Elements are non-textual attachments (Images, Files, PDF, Plotly, etc.) that can be associated with any Step or Message via attachment mechanisms.

**Key Features:**
- **Inferred Types:** The system can infer element types from MIME types.
- **Pluggable Storage:** Elements are persisted via the data layer abstractions [backend/chainlit/data/__init__.py:14-111]().
- **Display Modes:** Supports inline, side sidebar, and page display modes.

For implementation details and supported types, see [Element System](#4.3).

Sources: [backend/chainlit/data/__init__.py:14-111](), [libs/react-client/src/types/element.ts:1-13]()

---

## Performance and Observability

Steps with `type="llm"` capture generation objects which track critical metrics for LLM monitoring.

- **Token Counts:** Tracked via `token_count` in generation objects.
- **Time to First Token (TTFT):** Captured to measure streaming latency.
- **Generation Metadata:** Includes model name and provider-specific details.

Sources: [backend/chainlit/langchain/callbacks.py:94-106](), [backend/chainlit/llama_index/callbacks.py:146-193]()

---

## Chain of Thought (CoT) Control

The visibility of intermediate steps (non-messages) is controlled by the `config.ui.cot` parameter [backend/chainlit/step.py:22-31](). Intermediate steps are filtered out if CoT is hidden unless they are explicit run steps.

Sources: [backend/chainlit/step.py:22-31](), [frontend/src/components/chat/Messages/Message/Step.tsx:24-68]()

---


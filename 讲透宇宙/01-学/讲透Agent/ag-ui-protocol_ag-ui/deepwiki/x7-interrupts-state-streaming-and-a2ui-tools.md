<!-- source: DeepWiki mcp.deepwiki.com · repo ag-ui-protocol/ag-ui · extra page Interrupts, State Streaming, and A2UI Tools · fetched 2026-11-13 -->

# Interrupts, State Streaming, and A2UI Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/dojo/e2e/tests/langgraphPythonTests/a2uiAdvanced.spec.ts](apps/dojo/e2e/tests/langgraphPythonTests/a2uiAdvanced.spec.ts)
- [apps/dojo/e2e/tests/langgraphPythonTests/a2uiDynamicSchema.spec.ts](apps/dojo/e2e/tests/langgraphPythonTests/a2uiDynamicSchema.spec.ts)
- [apps/dojo/e2e/tests/langgraphPythonTests/a2uiFixedSchema.spec.ts](apps/dojo/e2e/tests/langgraphPythonTests/a2uiFixedSchema.spec.ts)
- [apps/dojo/e2e/tests/langgraphTypescriptTests/a2uiAdvanced.spec.ts](apps/dojo/e2e/tests/langgraphTypescriptTests/a2uiAdvanced.spec.ts)
- [apps/dojo/e2e/tests/langgraphTypescriptTests/a2uiDynamicSchema.spec.ts](apps/dojo/e2e/tests/langgraphTypescriptTests/a2uiDynamicSchema.spec.ts)
- [apps/dojo/e2e/tests/langgraphTypescriptTests/a2uiFixedSchema.spec.ts](apps/dojo/e2e/tests/langgraphTypescriptTests/a2uiFixedSchema.spec.ts)
- [integrations/langgraph/python/README.md](integrations/langgraph/python/README.md)
- [integrations/langgraph/python/ag_ui_langgraph/__init__.py](integrations/langgraph/python/ag_ui_langgraph/__init__.py)
- [integrations/langgraph/python/ag_ui_langgraph/interrupts.py](integrations/langgraph/python/ag_ui_langgraph/interrupts.py)
- [integrations/langgraph/python/ag_ui_langgraph/middlewares/__init__.py](integrations/langgraph/python/ag_ui_langgraph/middlewares/__init__.py)
- [integrations/langgraph/python/ag_ui_langgraph/middlewares/state_streaming.py](integrations/langgraph/python/ag_ui_langgraph/middlewares/state_streaming.py)
- [integrations/langgraph/python/tests/test_clone.py](integrations/langgraph/python/tests/test_clone.py)
- [integrations/langgraph/python/tests/test_dump_json_safe.py](integrations/langgraph/python/tests/test_dump_json_safe.py)
- [integrations/langgraph/python/tests/test_interrupt_handling.py](integrations/langgraph/python/tests/test_interrupt_handling.py)
- [integrations/langgraph/python/tests/test_make_json_safe.py](integrations/langgraph/python/tests/test_make_json_safe.py)
- [integrations/langgraph/python/tests/test_native_interrupt_response_schema.py](integrations/langgraph/python/tests/test_native_interrupt_response_schema.py)
- [integrations/langgraph/python/tests/test_orphan_tool_message_merge.py](integrations/langgraph/python/tests/test_orphan_tool_message_merge.py)
- [integrations/langgraph/python/tests/test_prepare_stream_interrupt_resume.py](integrations/langgraph/python/tests/test_prepare_stream_interrupt_resume.py)
- [integrations/langgraph/python/tests/test_raw_event_optout.py](integrations/langgraph/python/tests/test_raw_event_optout.py)
- [integrations/langgraph/python/tests/test_raw_event_payload_size.py](integrations/langgraph/python/tests/test_raw_event_payload_size.py)
- [integrations/langgraph/python/tests/test_resume_input.py](integrations/langgraph/python/tests/test_resume_input.py)
- [integrations/langgraph/python/tests/test_state_streaming_middleware.py](integrations/langgraph/python/tests/test_state_streaming_middleware.py)
- [integrations/langgraph/python/tests/test_subclass_hooks.py](integrations/langgraph/python/tests/test_subclass_hooks.py)
- [integrations/langgraph/typescript/README.md](integrations/langgraph/typescript/README.md)
- [integrations/langgraph/typescript/examples/langgraph.json](integrations/langgraph/typescript/examples/langgraph.json)
- [integrations/langgraph/typescript/examples/src/agents/a2ui_dynamic_schema/agent.ts](integrations/langgraph/typescript/examples/src/agents/a2ui_dynamic_schema/agent.ts)
- [integrations/langgraph/typescript/examples/src/agents/a2ui_fixed_schema/agent.ts](integrations/langgraph/typescript/examples/src/agents/a2ui_fixed_schema/agent.ts)
- [integrations/langgraph/typescript/examples/src/agents/agentic_chat/agent.ts](integrations/langgraph/typescript/examples/src/agents/agentic_chat/agent.ts)
- [integrations/langgraph/typescript/src/__tests__/agent.test.ts](integrations/langgraph/typescript/src/__tests__/agent.test.ts)
- [integrations/langgraph/typescript/src/index.ts](integrations/langgraph/typescript/src/index.ts)
- [integrations/langgraph/typescript/src/interrupt-outcome-resume-roundtrip.test.ts](integrations/langgraph/typescript/src/interrupt-outcome-resume-roundtrip.test.ts)
- [integrations/langgraph/typescript/src/interrupts.test.ts](integrations/langgraph/typescript/src/interrupts.test.ts)
- [integrations/langgraph/typescript/src/interrupts.ts](integrations/langgraph/typescript/src/interrupts.ts)
- [integrations/langgraph/typescript/src/middlewares/index.ts](integrations/langgraph/typescript/src/middlewares/index.ts)
- [integrations/langgraph/typescript/src/middlewares/state-streaming.test.ts](integrations/langgraph/typescript/src/middlewares/state-streaming.test.ts)
- [integrations/langgraph/typescript/src/middlewares/state-streaming.ts](integrations/langgraph/typescript/src/middlewares/state-streaming.ts)

</details>



This page documents the detailed technical implementation of interrupt and resume handling, state-streaming middleware, predictive state propagation, and the LangGraph A2UI (Agent-to-UI) tool system within the AG-UI Protocol integration for LangGraph agents [integrations/langgraph/python/ag_ui_langgraph/__init__.py:1-65](). It covers the interplay between protocol-level events and middleware, strategies for preserving agent state on interruption, and the architecture of the dynamic visual UI tooling that leverages A2UI components.

---

## 1. Interrupt and Resume Handling in LangGraph Agents

### Overview

The AG-UI LangGraph integration supports structured handling of interrupts and resumption of computation/workflows. Interrupts represent user or system-triggered pauses that may require approval, confirmation, or input before continuing. The protocol defines clear semantics for halting execution and resuming from a checkpoint using a `resume` command embedded inside messages or forwarded properties [integrations/langgraph/typescript/README.md:71-150]().

### Key Behavior

- **Legacy and Modern Resume Detection:**  
  The system accepts `resume` instructions from two places: a modern explicit `input.resume` array (list of `ResumeEntry` objects), and a deprecated legacy path via `forwardedProps.command.resume`. The modern path takes precedence but fallback is supported. Warnings are emitted on conflict to aid deprecation transition [integrations/langgraph/typescript/README.md:125-150]().

- **Interrupt Checkpoint Signaling:**  
  When the agent is resumed after an interrupt, the `Command` event carries the `resume` payload, which represents user approval or a cancellation sentinel [integrations/langgraph/typescript/README.md:72-88]().

- **Short-Circuiting on Active Interrupts:**  
  If an active interrupt exists but no explicit resume command is given, the system enters a short-circuit path to emit an interrupt outcome without entering regenerate logic, preventing state destruction or inconsistent step events [integrations/langgraph/python/tests/test_prepare_stream_interrupt_resume.py:94-162]().

- **Bug Fix in Prepare Stream:**  
  The regenerate heuristic is bypassed if a resume key is explicitly provided, addressing a bug where premature regen disrupted the recovery flow (`#1743`) [integrations/langgraph/python/tests/test_prepare_stream_interrupt_resume.py:1-195]().

### Important Code Elements

- `prepare_stream()` handles input examination to determine whether to perform regeneration or resume execution based on `resume` presence [integrations/langgraph/python/tests/test_prepare_stream_interrupt_resume.py:1-195]().  
- `Command` objects can carry `resume` fields representing resolved or cancelled resumes [integrations/langgraph/typescript/README.md:72-88]().  
- Interrupt tasks hold a list of `FakeInterrupt` or task-level interrupt instances symbolizing outstanding steps to address [integrations/langgraph/python/tests/test_prepare_stream_interrupt_resume.py:28-47]().

### Sequence Diagram: Interrupts and Resume Flow in `prepare_stream`

```mermaid
sequenceDiagram
  participant Agent as "LangGraphAgent"
  participant Input as "RunAgentInput"
  participant State as "CheckpointState"
  participant Stream as "EventStream"

  Input->>Agent: "invoke prepare_stream()"
  Agent->>State: "fetch checkpoint messages & tasks"
  alt "Input.resume is set"
    Agent->>Stream: "emit Command(resume=payload)"
  else "active interrupts & no resume"
    Agent->>Stream: "emit outcome.interrupt (short-circuit)"
  else "no resume"
    Agent->>Agent: "enter regenerate logic"
    Agent->>Stream: "stream regenerated events"
  end
```
Sources: [integrations/langgraph/python/tests/test_prepare_stream_interrupt_resume.py:1-195](), [integrations/langgraph/python/ag_ui_langgraph/__init__.py:1-65]()

---

## 2. State-Streaming Middleware and Predictive State

### Purpose

The state-streaming middleware for LangGraph agents injects metadata into model invocations called `predict_state`. This instructs the LangGraph runtime to emit intermediate state updates along with streaming outputs, enabling downstream consumers to maintain synchronized state views [integrations/langgraph/typescript/src/middlewares/state-streaming.ts:1-87]().

### Implementation Details

- The middleware is implemented in TypeScript as `stateStreamingMiddleware` inside `integrations/langgraph/typescript/src/middlewares/state-streaming.ts` and in Python inside `integrations/langgraph/python/ag_ui_langgraph/middlewares/state_streaming.py` [integrations/langgraph/typescript/src/middlewares/state-streaming.ts:1-87]().  
- It accepts a list of `StateItem` objects each specifying:  
  - `stateKey`: the name of the tracked state field [integrations/langgraph/typescript/src/middlewares/state-streaming.ts:8-12]().  
  - `tool`: the tool name whose outputs correspond to this state [integrations/langgraph/typescript/src/middlewares/state-streaming.ts:8-12]().  
  - `toolArgument`: expected tool argument used for filtering [integrations/langgraph/typescript/src/middlewares/state-streaming.ts:8-12]().  
- Before each model call, middleware inspects the message array; it injects `predict_state` metadata via `model.withConfig({metadata:{predict_state}})` but suppresses this injection if the last message is a `ToolMessage` from a tracked tool, avoiding duplicate streaming events for that tool's outputs [integrations/langgraph/typescript/src/middlewares/state-streaming.ts:30-54]().  
- The wrapped model adjusts the `_combineCallOptions` method prototype hook to ensure that `predict_state` metadata persists through calls bound with additional config during execution [integrations/langgraph/typescript/src/middlewares/state-streaming.ts:66-85]().  

### Runtime Behavior

- When the middleware intercepts a message stream without a trailing `ToolMessage` of a known tracked tool, it enriches the model’s config to include `predict_state` [integrations/langgraph/typescript/src/middlewares/state-streaming.ts:58-85]().  
- The LangGraph execution pipeline then generates streaming events that carry state snapshots keyed by the `stateKey`.  
- This allows agent UIs or orchestrators to apply incremental UI updates or cache state precisely based on tool outputs.

### Middleware Flow Diagram

```mermaid
flowchart TD
  A[IncomingModelRequest] --> B{"Is last message ToolMessage with tracked tool?"}
  B -- Yes --> C[Pass-through unmodified]
  B -- No --> D["Wrap model with .withConfig(metadata:{predict_state})"]
  D --> E["Call handler(request with wrapped model)"]
  E --> F["Model triggers streaming events with predict_state"]
```
Sources: [integrations/langgraph/typescript/src/middlewares/state-streaming.ts:1-87](), [integrations/langgraph/python/tests/test_state_streaming_middleware.py:1-169]()

### Data Contract for `predict_state` Metadata

| Field         | Type   | Description                            |
|---------------|--------|------------------------------------|
| `state_key`   | string | State key identifying state domain |
| `tool`        | string | Tool name responsible for state    |
| `tool_argument`| string | Argument key to filter tool call   |

### Example Usage in TypeScript

```typescript
import { stateStreamingMiddleware, stateItem } from "./middlewares/state-streaming";

const middleware = stateStreamingMiddleware(
  stateItem({
    stateKey: "recipe",
    tool: "write_recipe",
    toolArgument: "draft",
  }),
);
```
Sources: [integrations/langgraph/typescript/src/middlewares/state-streaming.ts:1-87]()

---

## 3. LangGraph A2UI Tools and Dynamic Agents

### A2UI Tool Overview

The A2UI (Agent-to-UI) tools allow LangGraph agents to generate declarative UI representations that frontends can render dynamically. This facilitates flexible and rich visual interfaces for agents, such as cards, rows, dashboards, and interactive elements [integrations/langgraph/typescript/examples/src/agents/a2ui_dynamic_schema/agent.ts:1-80]().

### Factory and Guidelines

- `getA2UITools()` is a factory function that creates an A2UI tool supporting dynamic schemas, configurable catalogs, and composition guidelines [integrations/langgraph/typescript/examples/src/agents/a2ui_dynamic_schema/agent.ts:13-62]().  
- Parameters include a language model instance and catalog URIs defining reusable UI components (e.g., HotelCard, ProductCard) [integrations/langgraph/typescript/examples/src/agents/a2ui_dynamic_schema/agent.ts:58-62]().  
- Guidelines instruct the subagent on how to compose these components structurally [integrations/langgraph/typescript/examples/src/agents/a2ui_dynamic_schema/agent.ts:20-56]().

### Example Dynamic Agent with A2UI

The TypeScript example agent presented in `integrations/langgraph/typescript/examples/src/agents/a2ui_dynamic_schema/agent.ts` demonstrates:

- Creation of an agent using LangChain's `createAgent` combined with the `getA2UITools` tool factory [integrations/langgraph/typescript/examples/src/agents/a2ui_dynamic_schema/agent.ts:10-68]().  
- Usage of a secondary LLM subagent internally, which designs and populates the UI responses based on domain-specific rules and user instructions [integrations/langgraph/typescript/examples/src/agents/a2ui_dynamic_schema/agent.ts:1-8]().  
- Middleware integration via `copilotkitMiddleware` to handle event processing and state [integrations/langgraph/typescript/examples/src/agents/a2ui_dynamic_schema/agent.ts:11]().  
- A system prompt that directs the agent to call the A2UI tool to produce visual UI components only, avoiding redundant text output duplication [integrations/langgraph/typescript/examples/src/agents/a2ui_dynamic_schema/agent.ts:70-75]().

### Agent Composition Rules Highlights

```
- Root is ALWAYS a Row component with structural children for iteration
- Template children must use relative paths for data bindings
- Provide data as {"items":[...]} array
- Select card types appropriate for user requests (HotelCard, ProductCard, etc.)
```
Sources: [integrations/langgraph/typescript/examples/src/agents/a2ui_dynamic_schema/agent.ts:1-80]()

---

### Component Summary Table

| Component      | Props                                                       | Description                                |
|----------------|-------------------------------------------------------------|--------------------------------------------|
| Row            | Children references with data repetition                     | Layout container for lists/cards            |
| HotelCard      | name, location, rating, pricePerNight, amenities, action    | Displays hotel info with booking action     |
| ProductCard    | name, price, rating, description, badge, action             | Displays product details for selection      |
| TeamMemberCard | name, role, department, email, avatarUrl, action            | Displays team contact cards                  |

---

### A2UI Tool Process Flow

```mermaid
flowchart TD
  UserInput[UserInputTextRequest] --> AgentProcess[LangGraphAgent]
  AgentProcess -->|Calls| A2UITool[getA2UIToolsTool]
  A2UITool -->|Produces| A2UIPayload[a2ui_operationsJSONPayload]
  Frontend[A2UIFrontendMiddleware] -->|Renders| UI[DynamicVisualComponents]
  AgentProcess -->|TextConfirmationOnly| UserInput
```
Sources: [integrations/langgraph/typescript/examples/src/agents/a2ui_dynamic_schema/agent.ts:1-80]()

---

## 4. Integration of Interrupt Handling, State Streaming, and A2UI in LangGraphAgent

### LangGraphAgent Class (Python & TypeScript)

The `LangGraphAgent` merges interrupt resume logic, state streaming middleware, and A2UI tooling support:

- Resumes interrupts by inspecting the input `resume` array and emits appropriate `Command` events with resume payloads [integrations/langgraph/typescript/README.md:71-88]().  
- Uses `StateStreamingMiddleware` to track intermediate state updates and inject predictive state metadata [integrations/langgraph/typescript/src/middlewares/state-streaming.ts:30-87]().  
- Provides or consumes A2UI tools obtained via `get_a2ui_tools` / `getA2UITools` to enable dynamic UI generation based on A2UI operations keys [integrations/langgraph/python/ag_ui_langgraph/__init__.py:27-33]().  
- Supports various visibility flags for subagents, event emission toggles, and compatibility with legacy interrupt event flows [integrations/langgraph/python/tests/test_clone.py:9-19]().

### Middleware Registration and Usage

- `StateStreamingMiddleware` is instantiated with `StateItem` entries to track desired state keys [integrations/langgraph/typescript/src/middlewares/state-streaming.ts:30-35]().  
- Middleware hooks into model calls and enriches them with predictive state metadata ensuring up-to-date UI streaming data [integrations/langgraph/typescript/src/middlewares/state-streaming.ts:58-85]().  
- The `LangGraphHttpAgent` subclass in TypeScript overrides `onInitialize` and calls `reconcileLegacyResumeInterrupts` to smoothly bridge interrupt information across legacy and new resume fields [integrations/langgraph/typescript/src/index.ts:31-43]().

### Bridge Diagram: Natural Language Concepts to Code Entities

```mermaid
graph LR
  NL_Interrupts[InterruptsAndResumeCommands] -->|Mapped to| Command[CommandEventlanggraphTypesCommand]
  NL_StateStreaming[StateStreamingPredictiveUpdates] -->|Implemented as| StateStreamingMiddleware[StateStreamingMiddlewareTSAndPython]
  NL_A2UI[AgentToUIDynamicTooling] -->|Provided by| getA2UITools[getA2UIToolsFactoryTSAndPython]
  LangGraphAgent[LangGraphAgent] ---|Uses| Command
  LangGraphAgent ---|Installs| StateStreamingMiddleware
  LangGraphAgent ---|Invokes| getA2UITools
  LangGraphHttpAgent[LangGraphHttpAgentTS] -.->|Overrides onInitialize| reconcileLegacyResumeInterrupts[reconcileLegacyResumeInterrupts]
```
Sources: [integrations/langgraph/python/ag_ui_langgraph/__init__.py:1-65](), [integrations/langgraph/typescript/src/middlewares/state-streaming.ts:1-87](), [integrations/langgraph/typescript/examples/src/agents/a2ui_dynamic_schema/agent.ts:1-80](), [integrations/langgraph/typescript/src/index.ts:1-43]()

---

### Summary of Key Files and Classes

| System Name           | Code Entity                             | Description                                   |
|-----------------------|---------------------------------------|-----------------------------------------------|
| Interrupts & Resume   | `agent.py` in Python `LangGraphAgent` | Contains `prepare_stream` and resume event logic   |
| State Streaming       | `middlewares/state_streaming.ts` (TS) <br> `middlewares/state_streaming.py` (Python) | Middleware to inject `predict_state` and manage streaming state updates|
| A2UI Tooling          | `a2ui_tool.ts` (TS) <br> `a2ui_tool.py` (Python) | Factories and constants for dynamic UI operations key and catalogs |
| LangGraphAgent (TS)   | `agent.ts` (TS) / `agent.py` (Python) | The main agent class integrating all aspects  |
| Interrupt Bridge (TS) | `interrupts.ts` (TS)                   | Functions for mapping LangGraph interrupts to AG-UI events and vice versa |
| HTTP Agent (TS)       | `index.ts` exports `LangGraphHttpAgent` | Handles agent initialization with legacy resume reconciliation |

Sources:  
- [integrations/langgraph/python/ag_ui_langgraph/__init__.py:1-65]()  
- [integrations/langgraph/typescript/src/middlewares/state-streaming.ts:1-87]()  
- [integrations/langgraph/typescript/examples/src/agents/a2ui_dynamic_schema/agent.ts:1-80]()  
- [integrations/langgraph/typescript/src/index.ts:1-43]()  
- [integrations/langgraph/python/tests/test_prepare_stream_interrupt_resume.py:1-195]()  
- [integrations/langgraph/python/tests/test_resume_input.py:1-190]()

---

## 5. Concluding Remarks

The LangGraph integration in AG-UI protocol carefully orchestrates interrupts and resumes to provide robust user-driven control over agent execution. It supports advanced state streaming with predictive state metadata to enable granular UI updates during agent reasoning. The A2UI tool framework empowers agents to build rich, composable UI surfaces dynamically, supported by subagent middleware patterns.

This combination of interrupt management, state propagation, and dynamic UI tooling forms a comprehensive toolkit for building interactive, visual agent applications in the AG-UI ecosystem with LangGraph [integrations/langgraph/typescript/README.md:1-163]().

# End of Section 7.2.3: Interrupts, State Streaming, and A2UI Tools

---


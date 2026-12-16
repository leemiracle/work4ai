<!-- source: DeepWiki mcp.deepwiki.com · repo Chainlit/chainlit · page 13 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chainlit/data/__init__.py](backend/chainlit/data/__init__.py)
- [backend/chainlit/langchain/callbacks.py](backend/chainlit/langchain/callbacks.py)
- [backend/chainlit/llama_index/callbacks.py](backend/chainlit/llama_index/callbacks.py)
- [backend/chainlit/message.py](backend/chainlit/message.py)
- [backend/chainlit/session.py](backend/chainlit/session.py)
- [backend/chainlit/socket.py](backend/chainlit/socket.py)
- [backend/chainlit/step.py](backend/chainlit/step.py)
- [backend/chainlit/types.py](backend/chainlit/types.py)
- [backend/tests/test_socket.py](backend/tests/test_socket.py)
- [cypress/e2e/header_auth/spec.cy.ts](cypress/e2e/header_auth/spec.cy.ts)
- [frontend/src/components/ButtonLink.tsx](frontend/src/components/ButtonLink.tsx)
- [frontend/src/components/chat/Messages/Message/Step.tsx](frontend/src/components/chat/Messages/Message/Step.tsx)
- [frontend/src/components/header/index.tsx](frontend/src/components/header/index.tsx)
- [frontend/src/pages/Page.tsx](frontend/src/pages/Page.tsx)
- [libs/react-client/README.md](libs/react-client/README.md)
- [libs/react-client/src/types/config.ts](libs/react-client/src/types/config.ts)
- [libs/react-client/src/types/index.ts](libs/react-client/src/types/index.ts)
- [libs/react-client/src/types/step.ts](libs/react-client/src/types/step.ts)

</details>





This glossary defines the core entities, abstractions, and technical jargon used within the Chainlit codebase. It serves as a reference for onboarding engineers to understand how high-level conversational concepts map to specific Python classes and TypeScript types.

## Core Message Abstractions

### Step
The fundamental unit of execution and display in Chainlit. A `Step` represents a single action taken by the system, which could be a tool call, a sub-process, or a final response. Steps can be nested to create a hierarchy (e.g., a "Reasoning" step containing multiple "Tool" steps).
- **Implementation**: Defined as `Step` class in `backend/chainlit/step.py:173-200]().
- **Data Flow**: Sent to the UI via `context.emitter.send_step` `[backend/chainlit/message.py:173-175]()`.
- **Key Attribute**: `auto_collapse` allows hiding the step content in the UI by default `[backend/chainlit/step.py:212]()`.

### Message
A specialized `Step` intended for human-readable communication. In the UI, these are rendered with avatars and distinct styling.
- **Implementation**: `Message` class in `backend/chainlit/message.py:202-221]()` inherits from `MessageBase`.
- **Types**: Includes `AskUserMessage`, `ErrorMessage`, and standard assistant messages `[backend/chainlit/message.py:31-48]()`.

### CoT (Chain of Thought)
A UI pattern where intermediate steps (thought processes) are displayed. Chainlit allows global control over CoT visibility via the `cot` configuration. If `config.ui.cot` is set to `hidden`, intermediate steps that are not messages or specific runs are filtered out `[backend/chainlit/step.py:22-30]()`.

Sources: `backend/chainlit/step.py`, `backend/chainlit/message.py`.

---

## Interactivity & UI Elements

### Element
Non-textual content attached to messages or steps, such as `Image`, `PDF`, `Video`, `Audio`, `Dataframe`, or `Plotly` charts.
- **Implementation**: `Element` class in `backend/chainlit/element.py:70-99]().
- **Persistence**: Stored via the `DataLayer.create_element` method `[backend/chainlit/element.py:210-213]()`.

### ElementSidebar
A UI component that displays elements in a dedicated sidebar. In the frontend, this is managed via the `sideViewState` Recoil atom `[frontend/src/pages/Page.tsx:24]()`. Elements with `display="side"` are rendered here `[backend/chainlit/element.py:45]()`.

### Action
Interactive buttons that users can click to trigger server-side logic.
- **Implementation**: `Action` class in `backend/chainlit/action.py`.
- **Callback**: Handled via the `@cl.action_callback` decorator.

### AskSpec
A specification object sent from the backend to the frontend to request specific user input (text, file, action, or element).
- **Classes**: `AskFileSpec`, `AskActionSpec`, `AskElementSpec` `[backend/chainlit/types.py:144-159]()`.

### InputWidget
A UI component used in the chat settings panel to allow users to configure parameters.
- **Types**: `switch`, `slider`, `select`, `textinput`, `tags`, `numberinput`, `multiselect`, `checkbox`, `radio`, `datepicker` `[backend/chainlit/types.py:27-38]()`.

### TaskList
A UI component that displays the progress of long-running tasks.
- **Implementation**: Frontend component `TaskList` `[frontend/src/pages/Page.tsx:9]()`.

Sources: `backend/chainlit/element.py`, `frontend/src/pages/Page.tsx`, `backend/chainlit/action.py`, `backend/chainlit/types.py`.

---

## Session & Context Management

### WebsocketSession
A class representing a single active connection between a client and the server. It stores the user's environment, chat profile, and the specific socket emitter.
- **Implementation**: `WebsocketSession` in `backend/chainlit/session.py`.
- **Persistence**: Managed in `user_sessions` and supports restoration `[backend/chainlit/socket.py:91-99]()`.

### Emitter
The `ChainlitEmitter` is responsible for pushing events and data over the WebSocket connection to the React frontend.
- **Key Methods**: `send_step`, `update_step`, `stream_start`, `send_token`, `send_audio_chunk` `[backend/chainlit/emitter.py:163-210]()`.

### UserEnv
A dictionary of environment variables provided by the user (e.g., API keys entered via the UI). These are passed during the WebSocket connection handshake `[libs/react-client/src/types/config.ts:96]()`. The frontend checks if all required `userEnv` variables are set before navigating to the main chat page `[frontend/src/pages/Page.tsx:26-30]()`.

Sources: `backend/chainlit/session.py`, `backend/chainlit/emitter.py`, `libs/react-client/src/types/config.ts`, `frontend/src/pages/Page.tsx`, `backend/chainlit/socket.py`.

---

## Data & Persistence

### DataLayer
The abstraction layer for persisting threads, steps, elements, and feedback.
- **Interface**: `BaseDataLayer` in `backend/chainlit/data/base.py`.
- **Implementations**: `ChainlitDataLayer` (PostgreSQL/SQLAlchemy) or `LiteralDataLayer` `[backend/chainlit/data/__init__.py:96-107]()`.

### StorageClient
A client used by the `DataLayer` to upload and retrieve large binary files.
- **Implementations**: `S3StorageClient`, `GCSStorageClient`, `AzureBlobStorageClient` `[backend/chainlit/data/__init__.py:60-94]()`.

### Thread
A collection of steps and messages representing a single conversation session.
- **Schema**: Represented by `ThreadDict` containing steps, elements, and metadata `[backend/chainlit/types.py:42-52]()`.

Sources: `backend/chainlit/data/__init__.py`, `backend/chainlit/types.py`.

---

## Configuration & Discovery

### ChatProfile
Allows users to choose between different AI configurations at the start of a chat. Profiles can now vary their `starters` based on the selected profile `[libs/react-client/src/types/config.ts:20]()`.

### Starter & StarterCategory
Starters are clickable prompt suggestions. `StarterCategory` allows grouping these into sections in the UI `[libs/react-client/src/types/config.ts:1-12]()`.

### Mode & ModeOption
A feature allowing users to select an LLM model or approach (e.g., "Planning", "Reasoning") in the chat composer.
- **Implementation**: `Mode` class in `backend/chainlit/mode.py`.
- **Frontend**: Managed via `modesState` and `ModePicker` `[libs/react-client/src/types/config.ts:43]()`.

Sources: `libs/react-client/src/types/config.ts`, `backend/chainlit/mode.py`.

---

## Integrations

### MCP (Model Context Protocol)
A protocol for connecting AI models to external data and tools. Chainlit supports `stdio`, `sse`, and `streamable-http` transports `[libs/react-client/src/types/config.ts:87-89]()`.

### SemanticKernelFilter
An integration for Microsoft's Semantic Kernel that wraps kernel function invocations as Chainlit Steps.
- **Location**: `backend/chainlit/semantic_kernel/callbacks.py`.

### Copilot
An embeddable version of the Chainlit UI. It supports bidirectional communication via `send_window_message` and `on_window_message` `[backend/chainlit/emitter.py:150-152]()`.

Sources: `libs/react-client/src/types/config.ts`, `backend/chainlit/semantic_kernel/callbacks.py`, `backend/chainlit/emitter.py`.

---

## LLM Observability

### ChatGeneration
A data structure used to store metadata about a chat-based LLM generation, including messages, model, and token counts.
- **Implementation**: `literalai.ChatGeneration` `[backend/chainlit/langchain/callbacks.py:11]()`.
- **Usage**: Populated by LLM callback handlers like `LangchainTracer` `[backend/chainlit/langchain/callbacks.py:177]()` and `LlamaIndexCallbackHandler` `[backend/chainlit/llama_index/callbacks.py:178]()`.

### CompletionGeneration
A data structure used to store metadata about a completion-based LLM generation, including prompt, model, and token counts.
- **Implementation**: `literalai.CompletionGeneration` `[backend/chainlit/langchain/callbacks.py:11]()`.
- **Usage**: Populated by LLM callback handlers like `LangchainTracer` `[backend/chainlit/langchain/callbacks.py:180]()`.

Sources: `backend/chainlit/langchain/callbacks.py`, `backend/chainlit/llama_index/callbacks.py`.

---

## System Diagrams

### Natural Language to Code Entity Mapping
This diagram shows how user-facing concepts map to specific backend classes and frontend state.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        NL_Message["User/AI Message"]
        NL_Image["Image Attachment"]
        NL_Action["Interactive Button"]
        NL_Thought["LLM Thought Process"]
        NL_PromptSuggestion["Prompt Suggestion"]
        NL_SettingsInput["Chat Settings Input"]
        NL_TaskProgress["Long-running Task Progress"]
    end

    subgraph "Backend Entities (Python)"
        BE_Message["cl.Message (backend/chainlit/message.py)"]
        BE_Element["cl.Element (backend/chainlit/element.py)"]
        BE_Action["cl.Action (backend/chainlit/action.py)"]
        BE_Step["cl.Step (backend/chainlit/step.py)"]
        BE_Starter["IStarter (libs/react-client/src/types/config.ts)"]
        BE_InputWidget["InputWidgetType (backend/chainlit/types.py)"]
        BE_TaskList["cl.TaskList (backend/chainlit/tasklist.py)"]
    end

    subgraph "Frontend Entities (TypeScript/Recoil)"
        FE_MessagesState["messagesState (recoil atom)"]
        FE_ElementState["elementState (recoil atom)"]
        FE_ActionState["actionState (recoil atom)"]
        FE_IStep["IStep (libs/react-client/src/types/step.ts)"]
        FE_Starters["starters (config)"]
        FE_ChatSettingsInputs["chatSettingsInputs (useChatData)"]
        FE_TaskListComponent["TaskList (frontend/src/components/Tasklist.tsx)"]
    end

    NL_Message --> BE_Message
    BE_Message --> FE_MessagesState

    NL_Image --> BE_Element
    BE_Element --> FE_ElementState

    NL_Action --> BE_Action
    BE_Action --> FE_ActionState

    NL_Thought --> BE_Step
    BE_Step --> FE_IStep

    NL_PromptSuggestion --> BE_Starter
    BE_Starter --> FE_Starters

    NL_SettingsInput --> BE_InputWidget
    BE_InputWidget --> FE_ChatSettingsInputs

    NL_TaskProgress --> BE_TaskList
    BE_TaskList --> FE_TaskListComponent
```

Sources: `backend/chainlit/message.py`, `backend/chainlit/element.py`, `backend/chainlit/action.py`, `backend/chainlit/step.py`, `libs/react-client/src/types/config.ts`, `backend/chainlit/types.py`, `libs/react-client/src/types/step.ts`, `frontend/src/components/Tasklist.tsx`.

### WebSocket Connection & MCP Lifecycle
Shows the transition from HTTP handshake to an established session with MCP tool discovery.

```mermaid
sequenceDiagram
    participant C as Client (useChatSession)
    participant S as Socket.IO Server (backend/chainlit/socket.py)
    participant M as MCP Client (react-client)
    participant E as Emitter (backend/chainlit/emitter.py)

    C->>S: "connect" event (auth: {sessionId, userEnv, chatProfile})
    S->>S: _authenticate_connection(environ)
    S->>S: restore_existing_session(sid, sessionId, emit_fn, emit_call_fn, environ, user)
    S->>S: WebsocketSession(id, socket_id, emit, emit_call, ...)
    S-->>C: "connect" (acknowledgement)
    C->>S: "connection_successful" event

    rect loop [MCP Discovery]
        C->>M: connectSseMCP / connectStdioMCP
        M-->>C: {success, tools}
        C->>C: update mcpState
    end

    C->>S: "fetch_favorites" event
    S->>E: set_favorites(steps)
    E-->>C: "favorites" event
```

Sources: `backend/chainlit/socket.py:145-205](), `backend/chainlit/socket.py:208](), `backend/chainlit/socket.py:134-142](), `backend/chainlit/socket.py:61-72](), `libs/react-client/src/useChatSession.ts:101-196](), `backend/chainlit/emitter.py:163-175]().
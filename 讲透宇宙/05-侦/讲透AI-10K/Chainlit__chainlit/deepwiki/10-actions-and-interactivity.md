<!-- source: DeepWiki mcp.deepwiki.com · repo Chainlit/chainlit · page 10 Actions and Interactivity · fetched 2026-11-19 -->

# Actions and Interactivity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cypress/e2e/action/main.py](cypress/e2e/action/main.py)
- [cypress/e2e/action/spec.cy.ts](cypress/e2e/action/spec.cy.ts)
- [cypress/e2e/ask_user/spec.cy.ts](cypress/e2e/ask_user/spec.cy.ts)
- [cypress/e2e/pyplot/spec.cy.ts](cypress/e2e/pyplot/spec.cy.ts)
- [cypress/support/e2e.ts](cypress/support/e2e.ts)

</details>



This document provides a high-level overview of the systems in Chainlit that enable interactive user experiences beyond simple message exchanges. It covers interactive buttons, file uploads, window messaging, and task list reporting.

For deep technical details, please refer to the following child pages:
- **[Action Callbacks](#10.1)**: Documenting `cl.Action` and the `@cl.action_callback` decorator for button handling.
- **[File Upload System](#10.2)**: Explaining `AskFileSpec`, `@cl.on_file_upload`, and MIME validation.
- **[Window Messaging](#10.3)**: Documenting `@cl.on_window_message` and `cl.send_window_message` for host window communication.
- **[Task Lists and Progress](#10.4)**: Documenting `cl.TaskList`, Task statuses, and the Tasklist UI components for reporting long-running progress.

---

## System Architecture

Chainlit's interactivity is built on a multi-layered architecture that bridges the Python execution environment with the React-based frontend.

1.  **Python API Layer**: Decorators and classes like `@cl.action_callback` [cypress/e2e/action/main.py:4-6](), `cl.Action` [cypress/e2e/action/main.py:31-57](), and specialized message types like `AskActionMessage` [cypress/e2e/action/main.py:63-79]().
2.  **Transport Layer**: A combination of WebSocket (Socket.IO) events for real-time signaling and FastAPI HTTP endpoints for data-heavy operations.
3.  **Frontend Layer**: React components that render buttons, file pickers, and handle user events.

### Bridge: Natural Language to Code Entity Space

The following diagram maps high-level interactive concepts to their specific code implementations and handlers within the Chainlit ecosystem.

```mermaid
graph TB
    subgraph "Natural Language / UI Space"
        Btn["'Click a Button'"]
        Upl["'Upload a PDF'"]
        Ask["'Pick an Option'"]
        Progress["'See Task Progress'"]
    end

    subgraph "Code Entity Space (Backend)"
        ActionCls["cl.Action Class<br/>[cypress/e2e/action/main.py:31-57]"]
        ActionCB["@cl.action_callback<br/>[cypress/e2e/action/main.py:4-6]"]
        AskAction["cl.AskActionMessage<br/>[cypress/e2e/action/main.py:63-79]"]
        TaskListCls["cl.TaskList Class"]
        TaskStatus["Task Status Enum"]
    end

    subgraph "Code Entity Space (Frontend)"
        UI_Btn["DOM Element #id-action<br/>[cypress/e2e/action/spec.cy.ts:4-5]"]
        UI_Upl["File Input Component"]
        UI_Task["Task List UI Component"]
    end

    Btn --> UI_Btn
    UI_Btn --> ActionCB
    ActionCB --> ActionCls
    Ask --> AskAction
    AskAction --> UI_Btn
    Upl --> UI_Upl
    Progress --> TaskListCls
    TaskListCls --> TaskStatus
    TaskStatus --> UI_Task
```

**Sources:**
[cypress/e2e/action/main.py:4-79]()
[cypress/e2e/action/spec.cy.ts:4-5]()

---

## Interaction Flow

When a user interacts with the UI, the system follows a specific sequence to resolve the interaction in the Python backend.

### Action Callback and Removal Lifecycle

```mermaid
sequenceDiagram
    participant App as "Python App (@cl.on_chat_start)"
    participant UI as "React Frontend"
    
    Note over App,UI: Action Creation
    App->>UI: cl.Message(actions=[cl.Action(id='test-action')]).send()
    UI->>UI: Render button with id='test-action'
    
    Note over App,UI: Execution & Removal
    UI->>App: User clicks button (e.g., #test-action)
    App->>App: @cl.action_callback("test action") is triggered
    App->>App: on_test_action() logic executes
    App->>App: await action.remove() (if applicable)
    UI->>UI: Button removed from DOM (if action.remove() was called)
```

**Sources:**
[cypress/e2e/action/main.py:4-6]()
[cypress/e2e/action/main.py:10-13]()
[cypress/e2e/action/main.py:31-57]()
[cypress/e2e/action/spec.cy.ts:12-13]()

---

## Core Interactivity Features

### 1. Action System
Actions are interactive buttons attached to messages. They allow users to trigger specific Python functions without typing text.
- **Implementation**: Defined via `cl.Action` [cypress/e2e/action/main.py:31-57]() and handled by `@cl.action_callback` [cypress/e2e/action/main.py:4-6]().
- **Functionality**: Actions can carry a `payload` [cypress/e2e/action/main.py:31-57](), be removed after use via `action.remove()` [cypress/e2e/action/main.py:12-13]().
- **For details, see [Action Callbacks](#10.1)**.

### 2. File Upload System
Chainlit supports both prompted file uploads (using `AskFileMessage`) and spontaneous uploads.
- **Validation**: The backend ensures files meet specific criteria before processing.
- **Integration**: Works alongside the message system to allow users to provide context to the LLM.
- **For details, see [File Upload System](#10.2)**.

### 3. Window Messaging
For integrations where Chainlit is embedded (e.g., Copilot), bidirectional communication with the host website is possible via `postMessage`.
- **Events**: Use `cl.send_window_message` to send data to the host and `@cl.on_window_message` to listen for incoming events.
- **For details, see [Window Messaging](#10.3)**.

### 4. Task Lists and Progress
The `cl.TaskList` component allows developers to report the progress of long-running operations to the user.
- **Functionality**: Tasks can have various statuses (e.g., `RUNNING`, `SUCCESS`, `FAILED`) and provide real-time updates in the UI.
- **For details, see [Task Lists and Progress](#10.4)**.

---

## Interactive Message Types

Chainlit provides specialized message classes that pause execution until the user provides input.

| Message Type | Purpose | Return Value |
| :--- | :--- | :--- |
| `AskUserMessage` | Requests text input from the user | `str` |
| `AskFileMessage` | Requests one or more files | `List[File]` |
| `AskActionMessage` | Requests a choice from a set of buttons | `Dict` (containing action payload) |

**Sources:**
[cypress/e2e/action/main.py:63-79]()
[cypress/e2e/ask_user/spec.cy.ts:4-11]()

---

## Configuration Reference

Interactive features are governed by settings in `config.toml`, specifically under the `[features]` and `[ui]` sections.

| Setting | Purpose |
| :--- | :--- |
| `spontaneous_file_upload` | Enables/disables drag-and-drop uploads |
| `max_size_mb` | Global limit for file uploads |
| `icon` | The Lucide icon name for an action button |

**Sources:**
[cypress/e2e/action/main.py:31-57]()

---

**Summary:**
The interactivity system transforms Chainlit from a passive chat interface into an an active application framework. By leveraging WebSockets for real-time actions, structured `Ask` messages, and progress reporting, developers can create complex, multi-modal workflows where the user is an active participant in the process.

**Sources:**
[cypress/e2e/action/main.py]()
[cypress/e2e/action/spec.cy.ts]()
[cypress/e2e/ask_user/spec.cy.ts]()

---


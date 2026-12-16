<!-- source: DeepWiki mcp.deepwiki.com · repo buzzer-re/Rikugan · page 4 User Interface Guide · fetched 2026-11-16 -->

# User Interface Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rikugan/agent/loop.py](rikugan/agent/loop.py)
- [rikugan/agent/subagent.py](rikugan/agent/subagent.py)
- [rikugan/ui/chat_view.py](rikugan/ui/chat_view.py)
- [rikugan/ui/message_widgets.py](rikugan/ui/message_widgets.py)
- [rikugan/ui/panel_core.py](rikugan/ui/panel_core.py)

</details>



This page documents Rikugan's Qt-based user interface components and their interactions. It covers the main panel structure, chat display, message rendering, tool execution feedback, and session management UI.

For the underlying architecture that drives UI updates, see [Core Architecture](#3). For specific UI-driven features like exploration mode and plan execution, see [Advanced Features](#7).

---

## Overview

Rikugan's UI is built using Qt and follows a **strict thread separation model**: all UI components run on the main Qt thread, while agent execution runs on a background thread. Communication occurs via a bounded event queue that the main thread polls every 50ms.

The UI hierarchy consists of:

- **`RikuganPanelCore`**: Top-level widget managing tabs, input, and controls
- **`ChatView`**: Scrollable message display area with streaming support
- **Message Widgets**: User, assistant, tool, and error message components
- **Tool Widgets**: Visual feedback for tool execution and approval
- **Settings Dialog**: LLM provider and configuration management
- **Mutation Log Panel**: Reversible operation history

**Sources:** [rikugan/ui/panel_core.py:1-999](), [rikugan/ui/chat_view.py:1-457]()

---

## Panel Architecture

### Component Hierarchy

```mermaid
graph TB
    Panel["RikuganPanelCore<br/>(QWidget)"]
    TabWidget["QTabWidget<br/>(Multi-session tabs)"]
    TabBar["_AddButtonTabBar<br/>(Custom tab bar)"]
    Splitter["QSplitter<br/>(Horizontal split)"]
    InputContainer["Input Container<br/>(QWidget)"]
    InputArea["InputArea<br/>(Text input + autocomplete)"]
    ContextBar["ContextBar<br/>(Token display)"]
    MutationPanel["MutationLogPanel<br/>(Undo history)"]
    
    ChatView["ChatView<br/>(per tab)"]
    Buttons["Action Buttons<br/>(Send/Stop/Settings)"]
    
    Panel --> TabWidget
    Panel --> InputContainer
    Panel --> ContextBar
    TabWidget --> TabBar
    TabWidget --> Splitter
    Splitter --> ChatView
    Splitter --> MutationPanel
    InputContainer --> InputArea
    InputContainer --> Buttons
```

**Sources:** [rikugan/ui/panel_core.py:221-419]()

### RikuganPanelCore Responsibilities

The `RikuganPanelCore` class ([panel_core.py:221-999]()) serves as the main UI coordinator:

| Responsibility | Implementation |
|---|---|
| **Tab Management** | Creates/closes/switches between independent chat sessions via `_create_tab()`, `_on_close_tab()`, `_on_tab_changed()` |
| **Agent Lifecycle** | Starts agent runs with `_start_agent()`, polls events via `_poll_events()`, handles completion with `_on_agent_finished()` |
| **User Input Routing** | Distinguishes between new messages, queued messages, and answers to agent questions via `_on_submit()` |
| **Event Processing** | Receives `TurnEvent` objects from background thread, routes to active `ChatView` |
| **State Synchronization** | Updates token display, tab labels, and mutation log as events arrive |

**Sources:** [rikugan/ui/panel_core.py:221-419](), [rikugan/ui/panel_core.py:712-924]()

### Event Polling and Thread Communication

```mermaid
sequenceDiagram
    participant User
    participant Panel as "RikuganPanelCore<br/>(Main Thread)"
    participant Timer as "QTimer<br/>(50ms interval)"
    participant Queue as "Event Queue<br/>(maxsize=500)"
    participant Runner as "BackgroundAgentRunner<br/>(Background Thread)"
    participant AgentLoop as "AgentLoop"
    
    User->>Panel: Submit message
    Panel->>Runner: start(message)
    Runner->>AgentLoop: run() generator
    Panel->>Timer: start()
    
    loop Every 50ms
        Timer->>Panel: timeout signal
        Panel->>Queue: get_event(timeout=0)
        alt Event available
            Queue-->>Panel: TurnEvent
            Panel->>Panel: _on_event()
            Panel->>Panel: route to ChatView
        else No event
            Queue-->>Panel: None
            alt Agent finished
                Panel->>Panel: _on_agent_finished()
                Panel->>Timer: stop()
            end
        end
    end
    
    loop Streaming
        AgentLoop->>Queue: put(TurnEvent)
        Note over Queue: Coalesces TEXT_DELTA<br/>if queue is full
    end
```

The polling mechanism ([panel_core.py:837-850]()) processes up to 20 events per cycle to prevent UI stalls during high-frequency streaming. When the queue reaches capacity, consecutive `TEXT_DELTA` events are coalesced to avoid data loss.

**Sources:** [rikugan/ui/panel_core.py:821-850](), [rikugan/agent/turn.py:1-200]()

---

## Chat Interface

### ChatView Component

The `ChatView` class ([chat_view.py:46-457]()) is a `QScrollArea` that renders conversation history by creating and managing widget instances dynamically based on incoming `TurnEvent` objects.

**Key Features:**

- **Streaming Text Rendering**: Accumulates text deltas and batches DOM updates every 40 characters to balance responsiveness with performance
- **Tool Call Grouping**: Collapses consecutive tool runs (≥2 calls) into a collapsible `ToolGroupWidget` to reduce visual clutter
- **Session Restoration**: Replays saved `Message` objects into widgets via `restore_from_messages()`
- **Auto-scroll**: Maintains scroll position at bottom unless user has manually scrolled up

**Sources:** [rikugan/ui/chat_view.py:46-457]()

### Message Widget Types

```mermaid
graph LR
    TurnEvent["TurnEvent<br/>(from AgentLoop)"]
    
    subgraph "ChatView Event Handlers"
        HandleText["_handle_text_event()"]
        HandleTool["_handle_tool_event()"]
        HandlePlan["_handle_plan_event()"]
        HandleExplore["_handle_exploration_event()"]
        HandleQuestion["_handle_question_event()"]
    end
    
    subgraph "Message Widgets"
        UserMsg["UserMessageWidget"]
        AssistMsg["AssistantMessageWidget<br/>(streaming + Markdown)"]
        ToolCall["ToolCallWidget"]
        ToolGroup["ToolGroupWidget"]
        ToolApproval["ToolApprovalWidget"]
        ErrorMsg["ErrorMessageWidget"]
        Question["UserQuestionWidget"]
        Plan["PlanView"]
        ExplorePhase["ExplorationPhaseWidget"]
        Finding["ExplorationFindingWidget"]
        Thinking["ThinkingWidget"]
    end
    
    TurnEvent --> HandleText
    TurnEvent --> HandleTool
    TurnEvent --> HandlePlan
    TurnEvent --> HandleExplore
    TurnEvent --> HandleQuestion
    
    HandleText --> AssistMsg
    HandleText --> Thinking
    HandleTool --> ToolCall
    HandleTool --> ToolGroup
    HandleTool --> ToolApproval
    HandlePlan --> Plan
    HandleExplore --> ExplorePhase
    HandleExplore --> Finding
    HandleQuestion --> Question
```

**Sources:** [rikugan/ui/chat_view.py:192-367](), [rikugan/ui/message_widgets.py:1-535]()

### Message Rendering Pipeline

The `AssistantMessageWidget` ([message_widgets.py:223-278]()) implements a two-stage rendering system:

1. **Streaming Phase**: Accumulates text deltas, re-renders every 40 characters
2. **Thinking Block Extraction**: Parses `` tags and displays them in a collapsible section

```mermaid
graph LR
    Delta["TEXT_DELTA event"]
    Accumulate["append_text()<br/>_full_text += delta"]
    CheckBatch["_pending_delta >= 40?"]
    Render["_render()"]
    
    subgraph "Rendering Logic"
        Split["_split_thinking()<br/>Extract ` pairs and incomplete opening tags during streaming.

**Sources:** [rikugan/ui/message_widgets.py:223-278](), [rikugan/ui/message_widgets.py:131-158]()

---

## Tool Execution Display

### Tool Widget Hierarchy

Tool execution feedback is rendered through a family of specialized widgets:

| Widget | Purpose | Created By |
|---|---|---|
| `ToolCallWidget` | Individual tool call with args/result display | `ChatView._handle_tool_event()` on `TOOL_CALL_START` |
| `ToolGroupWidget` | Collapsible container for consecutive tool runs | `ChatView._register_tool_widget()` at threshold |
| `ToolApprovalWidget` | Interactive approval gate for `execute_python` | `ChatView._handle_tool_event()` on `TOOL_APPROVAL_REQUEST` |

**Sources:** [rikugan/ui/tool_widgets.py:1-500](), [rikugan/ui/chat_view.py:158-191]()

### Tool Grouping Mechanism

When consecutive tool calls reach the threshold (`_TOOL_GROUP_MIN_CALLS = 2`), the `ChatView` automatically collapses them:

```mermaid
graph TB
    Start["Tool Call #1"]
    Add1["_register_tool_widget()<br/>run_len=1"]
    Show1["Insert widget directly<br/>into chat layout"]
    
    Call2["Tool Call #2"]
    Add2["_register_tool_widget()<br/>run_len=2"]
    Threshold["Threshold reached"]
    
    CreateGroup["Create ToolGroupWidget"]
    RemoveOld["Remove widget #1 from layout"]
    Hide1["widget #1: hide_preview()"]
    Hide2["widget #2: hide_preview()"]
    AddToGroup["Add both to group container"]
    
    Call3["Tool Call #3+"]
    DirectAdd["Add directly to existing group<br/>hide_preview()"]
    
    Start --> Add1
    Add1 --> Show1
    Show1 --> Call2
    Call2 --> Add2
    Add2 --> Threshold
    Threshold --> CreateGroup
    CreateGroup --> RemoveOld
    RemoveOld --> Hide1
    Hide1 --> Hide2
    Hide2 --> AddToGroup
    AddToGroup --> Call3
    Call3 --> DirectAdd
```

The grouping state is tracked via:
- `_tool_run_ids`: List of tool call IDs in current run
- `_tool_run_widgets`: Corresponding `ToolCallWidget` instances
- `_tool_group`: Active `ToolGroupWidget` (if threshold reached)
- `_group_map`: Maps tool call ID → group for result routing

**Sources:** [rikugan/ui/chat_view.py:151-191](), [rikugan/ui/chat_view.py:73-80]()

### Tool Approval Flow

The `execute_python` tool requires explicit user approval before execution:

```mermaid
sequenceDiagram
    participant Loop as "AgentLoop"
    participant Event as "TurnEvent<br/>TOOL_APPROVAL_REQUEST"
    participant ChatView as "ChatView"
    participant Widget as "ToolApprovalWidget"
    participant User as "User"
    participant Panel as "RikuganPanelCore"
    
    Loop->>Event: Emit approval request
    Event->>ChatView: handle_event()
    ChatView->>Widget: Create widget<br/>(code, description)
    Widget->>User: Display code with<br/>syntax highlighting
    User->>Widget: Click "Allow" /<br/>"Allow All" / "Deny"
    Widget->>ChatView: approved signal<br/>(decision)
    ChatView->>Panel: tool_approval_submitted<br/>signal
    Panel->>Loop: submit_tool_approval()<br/>via queue
    Note over Loop: Proceed or skip<br/>based on decision
```

The approval widget ([tool_widgets.py:200-350]()) displays Python code with syntax highlighting and provides three options:
- **Allow**: Execute this script once
- **Allow All**: Execute this and all future scripts in the session
- **Deny**: Skip this script and return an error

**Sources:** [rikugan/ui/tool_widgets.py:200-350](), [rikugan/ui/chat_view.py:272-283](), [rikugan/ui/panel_core.py:888-893]()

---

## Settings and Configuration

### SettingsDialog Structure

The `SettingsDialog` ([settings_dialog.py:1-500]()) provides a tabbed interface for configuring:

1. **Provider Tab**: LLM provider selection, API keys, OAuth
2. **Model Tab**: Model selection, temperature, max_tokens, context_window
3. **Behavior Tab**: Auto-context, silent retry mode, max retries
4. **MCP Tab**: External tool server configuration
5. **Profiles Tab**: Analysis profile selection and data filtering

**Key Classes:**

- `SettingsDialog`: Main dialog coordinator
- `ProviderRegistry`: Factory for creating provider instances
- `RikuganConfig`: Persistent configuration storage (JSON)

**Sources:** [rikugan/ui/settings_dialog.py:1-500](), [rikugan/core/config.py:1-400]()

### Configuration Flow

```mermaid
graph LR
    User["User clicks<br/>Settings button"]
    Dialog["SettingsDialog<br/>(modal dialog)"]
    Config["RikuganConfig<br/>(in-memory)"]
    Registry["ProviderRegistry"]
    
    Save["User clicks OK"]
    Persist["config.save()<br/>Write to disk"]
    Update["panel._config.save()<br/>ctrl.update_settings()"]
    
    User --> Dialog
    Dialog --> Config
    Dialog --> Registry
    Save --> Persist
    Persist --> Update
    Update --> Dialog
```

Changes are not applied until the user clicks "OK". The configuration is immediately saved to `config.json` and the active provider is recreated.

**Sources:** [rikugan/ui/panel_core.py:754-771](), [rikugan/core/config.py:1-400]()

---

## Session Management UI

### Multi-Tab Interface

The custom `_AddButtonTabBar` ([panel_core.py:164-219]()) extends `QTabBar` with:

- **Integrated '+' button** positioned after the last tab
- **Context menu** on right-click: "Export Chat", "Fork Session"
- **Tab visibility logic**: Hidden when only 1 tab exists

**Tab Operations:**

| Operation | Trigger | Implementation |
|---|---|---|
| **New Tab** | Click '+' button or "New" button | `_on_new_tab()` → `_ctrl.create_tab()` |
| **Fork Tab** | Right-click → "Fork Session" | `_on_fork_tab()` → `_ctrl.fork_session()` |
| **Close Tab** | Click 'x' on tab | `_on_close_tab()` → `_ctrl.close_tab()` |
| **Export Tab** | Right-click → "Export Chat" | `_on_export_tab()` → Save to Markdown |

**Sources:** [rikugan/ui/panel_core.py:164-219](), [rikugan/ui/panel_core.py:421-658]()

### Session Export Format

The export mechanism ([panel_core.py:549-598]()) generates Markdown with:

- **Metadata header**: Model, timestamp, file name
- **Message sections**: User messages as `## You`, assistant responses as `## Rikugan`
- **Tool calls**: Formatted with syntax-highlighted code blocks
- **Subagent logs** (optional): Collapsible `<details>` sections

Export heuristics automatically detect language for syntax highlighting:

```python
# From panel_core.py:86-116
_TOOL_LANG_MAP = {
    "execute_python": "python",
    "decompile_function": "c",
    "fetch_disassembly": "x86asm",
    # ...
}
```

**Sources:** [rikugan/ui/panel_core.py:549-598](), [rikugan/ui/panel_core.py:86-161]()

### Session Restoration

```mermaid
sequenceDiagram
    participant Panel as "RikuganPanelCore"
    participant Ctrl as "SessionController"
    participant History as "SessionHistory"
    participant ChatView as "ChatView"
    
    Panel->>Ctrl: restore_sessions()
    Ctrl->>History: load_sessions_for_db()
    History-->>Ctrl: list[(tab_id, SessionState)]
    
    loop For each restored session
        Ctrl-->>Panel: (tab_id, session)
        Panel->>Panel: _create_tab(tab_id)
        Panel->>ChatView: restore_from_messages()
        ChatView->>ChatView: Replay Message objects
    end
    
    Panel->>Panel: Activate last tab
    Panel->>Panel: _update_token_display()
```

Session restoration ([panel_core.py:926-963]()) occurs on:
1. **Plugin initialization** (if saved sessions exist for current file)
2. **Database change** (when user opens a different file)

Sessions are matched to the current database via a **UUID stored in the database metadata** (IDA netnode or BN metadata), ensuring robust tracking even when files are moved or renamed.

**Sources:** [rikugan/ui/panel_core.py:926-963](), [rikugan/state/history.py:1-300]()

---

## Mutation Log Panel

### MutationLogPanel Component

The `MutationLogPanel` ([mutation_log_view.py:1-200]()) displays a chronological list of reversible operations performed by the agent:

```mermaid
graph TB
    Panel["MutationLogPanel"]
    List["QListWidget<br/>(mutation items)"]
    Toolbar["Toolbar<br/>(undo controls)"]
    
    subgraph "Per Mutation"
        Item["QListWidgetItem"]
        Widget["Mutation display<br/>(description + metadata)"]
    end
    
    Panel --> List
    Panel --> Toolbar
    List --> Item
    Item --> Widget
```

**Features:**

- **Real-time updates**: Receives `MUTATION_RECORDED` events from agent
- **Multi-select undo**: User can select N items and undo them in batch
- **Reversibility indicators**: Grayed out if mutation is non-reversible
- **Description formatting**: Tool name, arguments, and target address

**Sources:** [rikugan/ui/mutation_log_view.py:1-200]()

### Mutation Recording Flow

```mermaid
sequenceDiagram
    participant Tool as "Mutating Tool"
    participant AgentLoop as "AgentLoop"
    participant Event as "TurnEvent<br/>MUTATION_RECORDED"
    participant Panel as "RikuganPanelCore"
    participant MutLog as "MutationLogPanel"
    participant User as "User"
    
    Tool->>Tool: Execute mutation
    Tool->>Tool: build_reverse_record()
    Tool->>AgentLoop: Return MutationRecord
    AgentLoop->>Event: Yield MUTATION_RECORDED
    Event->>Panel: _on_event()
    Panel->>MutLog: add_mutation(record)
    MutLog->>MutLog: Create list item
    Panel->>Panel: Show "Mutations" button
    
    User->>MutLog: Click item + "Undo"
    MutLog->>Panel: undo_requested signal
    Panel->>AgentLoop: _start_agent("/undo N")
    AgentLoop->>Tool: Execute reverse_tool<br/>with reverse_args
```

The mutation system tracks:
- **Forward operation**: Tool name + arguments that performed the change
- **Reverse operation**: Tool name + arguments to undo it
- **Description**: Human-readable summary ("Patched bytes at 0x401000")
- **Reversibility**: Whether undo is possible

**Sources:** [rikugan/ui/panel_core.py:967-997](), [rikugan/agent/mutation.py:1-200]()

---

## Context Bar and Token Display

The `ContextBar` ([context_bar.py:1-100]()) displays real-time token usage as a horizontal bar with percentage indicator:

```
┌─────────────────────────────────────┐
│ GPT-4o     [████████░░░░] 65% (130K)│
└─────────────────────────────────────┘
```

**Display Logic:**

- **Prompt tokens only**: Shows current context size, not cumulative total
- **Color coding**: Green < 70%, yellow < 85%, red ≥ 85%
- **Update source**: `TurnEvent.usage.context_tokens` during streaming

The token count is sourced from the **most recent LLM call's prompt**, not the running session total, to accurately reflect context window pressure.

**Sources:** [rikugan/ui/context_bar.py:1-100](), [rikugan/ui/panel_core.py:634-647](), [rikugan/ui/panel_core.py:859-865]()

---

## Input Area and Autocomplete

The `InputArea` ([input_area.py:1-200]()) is a multi-line text field with:

1. **Skill autocomplete**: Triggers on `/` prefix, shows available skill slugs
2. **Enter-to-submit**: Sends message (Shift+Enter for newline)
3. **Cancel callback**: Switches to "Stop" mode during agent runs

**Autocomplete Mechanism:**

```mermaid
graph LR
    User["User types '/'"]
    Detect["keyPressEvent()<br/>Detect '/' prefix"]
    Show["Show QCompleter<br/>popup"]
    Skills["skill_slugs list<br/>(from SkillRegistry)"]
    Select["User selects<br/>/deobfuscate"]
    Insert["Insert full slug"]
    
    User --> Detect
    Detect --> Show
    Show --> Skills
    Skills --> Select
    Select --> Insert
```

The skill list is refreshed via a timer ([panel_core.py:259-290]()) until the controller's runtime initialization completes.

**Sources:** [rikugan/ui/input_area.py:1-200](), [rikugan/ui/panel_core.py:259-290]()

---

## User Interaction Patterns

### Message Submission States

The input area and submit button adapt to agent state:

| Agent State | Input Behavior | Button |
|---|---|---|
| **Idle** | Accept new message | "Send" (enabled) |
| **Running** | Queue message (shown with `[queued]` badge) | "Stop" (cancels agent) |
| **Awaiting answer** (ask_user) | Accept typed answer | "Send" (submits answer) |
| **Awaiting button approval** (plan/save) | Block free-text, buttons only | "Send" (disabled) |

**Sources:** [rikugan/ui/panel_core.py:712-753](), [rikugan/ui/panel_core.py:869-906]()

### Question and Approval Widgets

User questions and approvals use specialized widgets that emit signals when clicked:

```mermaid
graph LR
    Event["TurnEvent<br/>USER_QUESTION"]
    Widget["UserQuestionWidget"]
    Buttons["Option buttons<br/>(e.g., 'Yes'/'No')"]
    Signal["option_selected<br/>signal"]
    Panel["RikuganPanelCore"]
    Loop["AgentLoop"]
    
    Event --> Widget
    Widget --> Buttons
    Buttons --> Signal
    Signal --> Panel
    Panel --> Loop
    
    Note["Buttons disabled<br/>after selection"]
    Buttons -.-> Note
```

The panel distinguishes between button-only approvals (plan execution, save prompts) and text-allowed questions (general ask_user) via metadata flags.

**Sources:** [rikugan/ui/message_widgets.py:374-428](), [rikugan/ui/panel_core.py:866-906]()

---

## Diagram: Event Flow (Natural Language to Code)

This diagram maps UI interactions to specific code entities:

```mermaid
graph TB
    UserClick["User clicks 'Send'"]
    OnSendClicked["_on_send_clicked()<br/>panel_core.py:737"]
    OnSubmit["_on_submit()<br/>panel_core.py:712"]
    
    CheckState{"Agent state?"}
    StartAgent["_start_agent()<br/>panel_core.py:801"]
    QueueMsg["_ctrl.queue_message()<br/>Add [queued] widget"]
    
    CtrlStart["controller.start_agent()<br/>session_controller.py"]
    RunnerStart["BackgroundAgentRunner.start()<br/>runner.py"]
    
    EnsureTimer["_ensure_poll_timer()<br/>panel_core.py:821"]
    TimerStart["QTimer.start(50)<br/>Poll every 50ms"]
    
    PollEvents["_poll_events()<br/>panel_core.py:837"]
    GetEvent["controller.get_event()<br/>From queue"]
    OnEvent["_on_event()<br/>panel_core.py:852"]
    
    ChatViewHandle["chat_view.handle_event()<br/>chat_view.py:192"]
    CreateWidget["Create message widget<br/>based on event.type"]
    
    UserClick --> OnSendClicked
    OnSendClicked --> OnSubmit
    OnSubmit --> CheckState
    CheckState -->|Idle| StartAgent
    CheckState -->|Running| QueueMsg
    
    StartAgent --> CtrlStart
    CtrlStart --> RunnerStart
    StartAgent --> EnsureTimer
    EnsureTimer --> TimerStart
    
    TimerStart --> PollEvents
    PollEvents --> GetEvent
    GetEvent --> OnEvent
    OnEvent --> ChatViewHandle
    ChatViewHandle --> CreateWidget
```

**Sources:** [rikugan/ui/panel_core.py:712-850](), [rikugan/ui/chat_view.py:192-231]()

---

## Diagram: Widget Instantiation (Event Type to Widget Class)

```mermaid
graph TB
    TurnEvent["TurnEvent object"]
    
    subgraph "Event Types (TurnEventType enum)"
        TextDelta["TEXT_DELTA"]
        ToolStart["TOOL_CALL_START"]
        ToolResult["TOOL_RESULT"]
        ToolApproval["TOOL_APPROVAL_REQUEST"]
        Question["USER_QUESTION"]
        PlanGen["PLAN_GENERATED"]
        ExplorePhase["EXPLORATION_PHASE_CHANGE"]
        Finding["EXPLORATION_FINDING"]
        Error["ERROR"]
    end
    
    subgraph "Widget Classes (ui/message_widgets.py, ui/tool_widgets.py)"
        AssistWidget["AssistantMessageWidget<br/>message_widgets.py:223"]
        ToolCallWidget["ToolCallWidget<br/>tool_widgets.py:50"]
        ApprovalWidget["ToolApprovalWidget<br/>tool_widgets.py:200"]
        QuestionWidget["UserQuestionWidget<br/>message_widgets.py:374"]
        PlanWidget["PlanView<br/>plan_view.py:1"]
        PhaseWidget["ExplorationPhaseWidget<br/>message_widgets.py:430"]
        FindingWidget["ExplorationFindingWidget<br/>message_widgets.py:461"]
        ErrorWidget["ErrorMessageWidget<br/>message_widgets.py:513"]
    end
    
    TurnEvent --> TextDelta
    TurnEvent --> ToolStart
    TurnEvent --> ToolResult
    TurnEvent --> ToolApproval
    TurnEvent --> Question
    TurnEvent --> PlanGen
    TurnEvent --> ExplorePhase
    TurnEvent --> Finding
    TurnEvent --> Error
    
    TextDelta --> AssistWidget
    ToolStart --> ToolCallWidget
    ToolApproval --> ApprovalWidget
    Question --> QuestionWidget
    PlanGen --> PlanWidget
    ExplorePhase --> PhaseWidget
    Finding --> FindingWidget
    Error --> ErrorWidget
```

**Sources:** [rikugan/ui/chat_view.py:192-367](), [rikugan/ui/message_widgets.py:1-535](), [rikugan/ui/tool_widgets.py:1-500]()

---


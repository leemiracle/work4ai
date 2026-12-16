<!-- source: DeepWiki mcp.deepwiki.com · repo virattt/dexter · page 6 User Interface · fetched 2026-11-13 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli.ts](src/cli.ts)
- [src/components/chat-log.ts](src/components/chat-log.ts)
- [src/components/custom-editor.ts](src/components/custom-editor.ts)
- [src/controllers/input-history.ts](src/controllers/input-history.ts)
- [src/index.tsx](src/index.tsx)
- [src/theme.ts](src/theme.ts)

</details>



The User Interface subsystem provides Dexter's terminal-based user experience through a rich set of interactive components built on the `@mariozechner/pi-tui` framework. This system renders real-time agent events, handles user input, and provides visual feedback during agent execution.

This page covers the terminal UI (TUI) component architecture, theming system, and how agent events are rendered visually. For information about the CLI application entry point and execution flow, see [CLI Application](#4.6). For details about the agent's event streaming mechanism, see [Event System & Observability](#3.10).

## Component Architecture

Dexter's UI is built using a modular component system where each component handles a specific aspect of the user interface. Components are rendered using the `pi-tui` library, which provides terminal UI primitives. The `runCli` function initializes the `TUI` and coordinates high-level state through various controllers.

```mermaid
graph TB
    subgraph "Entry & Control"
        RunCli["runCli()<br/>src/cli.ts"]
        AgentRunner["AgentRunnerController<br/>src/controllers/index.ts"]
        InputHistory["InputHistoryController<br/>src/controllers/input-history.ts"]
    end
    
    subgraph "Display Components"
        ChatLog["ChatLogComponent<br/>src/components/chat-log.ts"]
        ToolEvent["ToolEventComponent<br/>src/components/tool-event.ts"]
        AnswerBox["AnswerBoxComponent<br/>src/components/answer-box.ts"]
        WorkingIndicator["WorkingIndicatorComponent<br/>src/components/working-indicator.ts"]
        BrowserSession["BrowserSessionComponent<br/>src/components/chat-log.ts"]
    end
    
    subgraph "Interactive Components"
        CustomEditor["CustomEditor<br/>src/components/custom-editor.ts"]
        HintBar["HintBarComponent<br/>src/components/hint-bar.ts"]
        Selectors["Select List Factories<br/>src/components/index.ts"]
    end
    
    RunCli --> AgentRunner
    RunCli --> ChatLog
    RunCli --> CustomEditor
    
    ChatLog --> ToolEvent
    ChatLog --> AnswerBox
    ChatLog --> BrowserSession
    
    CustomEditor --> HintBar
    RunCli --> Selectors
```

**Sources:** [src/cli.ts:185-212](), [src/components/chat-log.ts:137-149](), [src/components/custom-editor.ts:3-10](), [src/controllers/input-history.ts:5-13]()

### Component Categories

Components are organized into three primary categories:

| Category | Components | Purpose |
|----------|-----------|---------|
| **Display Components** | `ChatLogComponent`, `ToolEventComponent`, `AnswerBoxComponent`, `WorkingIndicatorComponent` | Render agent events, tool executions, and final answers in real-time. |
| **Interactive Components** | `CustomEditor`, `ApprovalPromptComponent`, `ApiKeyInputComponent`, `HintBarComponent` | Handle multi-line text input, slash commands, and tool approval decisions. |
| **Controller Layer** | `AgentRunnerController`, `InputHistoryController`, `ModelSelectionController` | Manage the state transition between the UI and the underlying Agent logic. |

**Sources:** [src/cli.ts:18-38](), [src/components/chat-log.ts:137-145](), [src/controllers/input-history.ts:5-13]()

## Theme System

Dexter uses a centralized theming system defined in `src/theme.ts` that provides consistent colors and styling. It utilizes the `chalk` library for terminal colors and defines specialized themes for markdown, selection lists, and the text editor.

### Core Theme Properties

The `theme` object provides styling functions mapped to a specific hex palette.

| Function | Hex Color | Usage |
|----------|-----------|-------|
| `theme.primary` | `#258bff` | Headings, titles, and primary emphasis. |
| `theme.success` | `#00cc00` | Active tool indicators (pulsing circle) and success states. |
| `theme.error` | `#ff3333` | Error messages and failed tool calls. |
| `theme.warning` | `#ffcc00` | Denied permissions and limit warnings. |
| `theme.muted` | `#a6a6a6` | Secondary text, tool arguments, and durations. |
| `theme.queryBg` | `#3D3D3D` | Background highlight for user queries. |

**Sources:** [src/theme.ts:4-37](), [src/components/chat-log.ts:86-125]()

For details on extending or modifying styles, see [Theming & Styling](#6.5).

## Event Rendering Flow

As the `Agent` runs, it emits events like `tool_start` or `thinking`. The `AgentRunnerController` captures these, and the `runCli` loop renders them incrementally into the `ChatLogComponent` to avoid full-screen flickers. Specialized tools like the `browser` trigger dedicated UI handlers like `BrowserSessionComponent`.

```mermaid
sequenceDiagram
    participant A as "Agent (src/agent/index.ts)"
    participant ARC as "AgentRunnerController"
    participant CLI as "runCli (src/cli.ts)"
    participant CLC as "ChatLogComponent"
    participant BSC as "BrowserSessionComponent"

    A->>ARC: Emit ToolStartEvent (tool='browser')
    ARC->>CLI: Trigger onChange callback
    CLI->>CLC: startTool(id, 'browser', args)
    CLC->>BSC: setStep(args)
    Note over BSC: Renders "⏺ Browser" header
    
    A->>ARC: Emit ToolEndEvent
    ARC->>CLI: Trigger onChange callback
    CLI->>CLI: renderEvent() with completed status
    CLI->>CLC: startTool(...)
    CLC->>BSC: setComplete(summary, duration)
```

**Sources:** [src/cli.ts:116-183](), [src/components/chat-log.ts:64-135](), [src/components/chat-log.ts:179-214]()

### Event-to-Component Mapping

| Agent Event | UI Action | Component |
|-------------|-----------|-----------|
| `thinking` | Adds truncated text message to log | `ChatLogComponent` |
| `tool_start` | Creates tool entry with pulsing indicator | `ToolEventComponent` or `BrowserSessionComponent` |
| `tool_approval` | Displays approval status (Approved/Denied) | `ToolEventComponent` |
| `context_cleared` | Adds system notification for token management | `ChatLogComponent` |
| `microcompact` | Renders token savings from micro-compaction | `ChatLogComponent` |
| `done` | Renders the final markdown answer | `AnswerBoxComponent` |

**Sources:** [src/cli.ts:123-183](), [src/components/chat-log.ts:171-182](), [src/components/chat-log.ts:5-8]()

## Sub-Pages

For more detailed technical information on specific UI areas, refer to the following child pages:

### [CLI Components Overview](#6.1)
Deep dive into the `pi-tui` integration, the `runCli` loop, and the architecture of high-level controllers like `AgentRunnerController`.

### [Event Display System](#6.2)
Detailed breakdown of how real-time events (thinking, tool calls, and progress) are rendered and summarized in the terminal using `summarizeToolResult`.

### [Model Selection UI](#6.3)
Documentation of the interactive provider and model selection screens, including API key validation and confirmation flows via `createModelSelector`.

### [Answer Display & Formatting](#6.4)
How the agent's final response is transformed from raw markdown into a formatted terminal view using the `markdownTheme`.

### [Theming & Styling](#6.5)
The complete color palette, utility functions in `src/theme.ts`, and the specific themes for markdown, editors, and selection lists.

---


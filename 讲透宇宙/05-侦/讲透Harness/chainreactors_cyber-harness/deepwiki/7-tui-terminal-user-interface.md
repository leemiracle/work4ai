<!-- source: DeepWiki mcp.deepwiki.com · repo chainreactors/cyber-harness · page 7 TUI — Terminal User Interface · fetched 2026-11-13 -->

# TUI — Terminal User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/console/format.go](pkg/console/format.go)
- [pkg/console/model_picker.go](pkg/console/model_picker.go)
- [pkg/console/model_picker_test.go](pkg/console/model_picker_test.go)
- [pkg/console/output_test.go](pkg/console/output_test.go)

</details>



The Terminal User Interface (TUI) provides an interactive console experience for `aiscan`, enabling users to interact with the agent, view output, and control execution directly from their terminal. This page offers a high-level overview of the TUI's components, including the interactive console, output rendering mechanisms, and the run controller. Detailed explanations of each component are provided in linked child pages.

The TUI is designed to offer a rich, interactive experience, displaying agent activity, tool calls, and LLM responses in real-time, along with live status updates and prompt management features.

## AgentConsole and REPL

The `AgentConsole` [pkg/console/console.go:49-76]() is the core component responsible for handling user input and managing the Read-Eval-Print Loop (REPL). It supports various input modes, including a full `readline`-based interactive mode and a fast input mode for non-interactive scenarios. The console integrates with Cobra commands, allowing users to execute slash commands (e.g., `/status`, `/model`, `/provider`, `/compact`, `/eval`) to control the agent's behavior and query its state. Prompt submissions are managed by an `interactiveRunController` [pkg/console/controller.go:30-47](), which handles asynchronous execution and maintains a queue of pending prompts. The console also monitors context usage and implements a 3-stage Ctrl+C signal handling mechanism for graceful interruption.

For details, see [AgentConsole and REPL](#7.1).

Sources:
- [pkg/console/console.go:49-76]()
- [pkg/console/controller.go:30-47]()

## AgentOutput, Rendering, and Live Status

The `AgentOutput` [pkg/console/output.go:99-114]() component is responsible for processing and rendering all agent-generated events to the terminal. It handles AOP (Agent Operations Protocol) events, including tool calls, message deltas, token usage, and turn boundaries. `AgentOutput` supports different output presets (quiet, default, thinking, full) to control the verbosity of the displayed information. It also manages live terminal status animations, stream rendering of LLM responses, and accumulation of message deltas. A prompt inbox preview feature shows upcoming queued prompts. For web-connected sessions, a remote console adapter ensures consistent output rendering.

For details, see [AgentOutput, Rendering, and Live Status](#7.2).

Sources:
- [pkg/console/output.go:99-114]()

## Interactive Run Controller

The `interactiveRunController` [pkg/console/controller.go:30-47]() is a crucial part of the TUI, managing the asynchronous execution of agent runs. It allows for submitting prompts and continuing agent execution, handling the queuing of multiple prompts if the agent is already busy. This controller ensures that agent runs are executed in a FIFO (First-In, First-Out) order and provides mechanisms to stop ongoing runs and clear pending queues. It also integrates with the `AgentOutput` to provide live status updates and manage the display of pending prompts.

The controller's primary responsibilities include:
- **Prompt Submission**: Accepting user prompts and initiating agent runs.
- **Asynchronous Execution**: Running agent tasks in the background without blocking the TUI.
- **Pending Prompt Queue**: Managing a queue of prompts submitted while an agent run is in progress.
- **Run Lifecycle**: Starting, stopping, and signaling the completion of agent runs.
- **Context Usage Monitoring**: Checking the agent's context window usage and signaling when it's nearing capacity.

The following diagram illustrates the high-level interaction between the `AgentConsole`, `interactiveRunController`, and `AgentOutput`.

```mermaid
graph TD
    User["User Input (AgentConsole)"] --> A[/"SubmitPrompt" or "Continue"/]
    A --> B{interactiveRunController}
    B -- "Queues or Starts Run" --> C[Agent.Run()]
    C -- "AOP Events" --> D[AgentOutput]
    D -- "Renders to Terminal" --> Terminal[Terminal Display]
    B -- "Updates Live Status" --> D
    D -- "Live Status Updates" --> Terminal
    B -- "Pending Prompts" --> D
    D -- "Inbox Preview" --> Terminal
```
Sources:
- [pkg/console/controller.go:30-47]()
- [pkg/console/console.go:153-154]()
- [pkg/console/controller.go:56-64]()
- [pkg/console/controller.go:81-99]()
- [pkg/console/controller.go:115-134]()
- [pkg/console/controller.go:153]()
- [pkg/console/controller.go:153]()

## Output Formatting and Live Status Animations

The TUI employs sophisticated output formatting to present information clearly and concisely. This includes:
- **Markdown Rendering**: Agent responses are rendered with markdown support for improved readability [pkg/console/format.go:234-246](). The `renderAgentMarkdown` function [pkg/console/format.go:234-246]() uses `glamour.TermRenderer` to convert markdown to ANSI escape codes for terminal display.
- **Colorization**: Output is colorized to distinguish different types of information, such as agent responses, tool calls, and errors [pkg/console/output.go:101]().
- **Live Status**: A `LiveStatus` [pkg/console/output.go:111]() component provides real-time feedback on the agent's activity, including a "thinking" spinner, "tooling" status during tool execution, and "talking" when the agent is generating a response. It also displays token usage and context window information, formatted by `formatTokenUsage` [pkg/console/format.go:186-197]().
- **Tool Call Previews**: When tools are executed, the TUI provides a preview of the tool's arguments and results, often truncating long outputs for brevity. The `buildToolResultPreview` function [pkg/console/format.go:31-57]() handles this formatting, with specific logic for tools like `fetch`, `read`, `write`, and `bash`.

The `LiveView` [pkg/console/render.go:70-101]() component is responsible for managing the transient status output, including the animated spinner and dynamic status lines. It can render directly to the terminal or delegate to an external inline-composer footer (e.g., for `readline` integration) [pkg/console/render.go:108-116]().

```mermaid
graph TD
    subgraph "AgentOutput (pkg/console/output.go)"
        AO[AgentOutput] --> H[HandleEvent]
        H --> DA{deltaAccumulator}
        H --> LS[LiveStatus]
        H --> SW[StreamWriter]
    end

    subgraph "LiveStatus (pkg/console/live.go)"
        LS --> LV[LiveView]
        LS -- "Status (thinking, tooling, talking)" --> LV
        LS -- "Tool Events" --> LV
        LS -- "Inbox Preview" --> LV
        LS -- "Token Usage (formatTokenUsage)" --> LV
    end

    subgraph "StreamWriter (pkg/console/stream.go)"
        SW -- "Content Deltas" --> Markdown[Markdown Rendering (renderAgentMarkdown)]
        SW -- "Reasoning Deltas" --> Stderr[Stderr (Dimmed)]
        Markdown --> Stdout[Stdout]
    end

    subgraph "LiveView (pkg/console/render.go)"
        LV -- "Animated Frames" --> Terminal[Terminal Display]
        LV -- "Status Sink (Readline)" --> Readline[Readline Composer]
    end

    Terminal --> User
    Readline --> User
```
Sources:
- [pkg/console/format.go:234-246]()
- [pkg/console/output.go:101]()
- [pkg/console/output.go:111]()
- [pkg/console/format.go:186-197]()
- [pkg/console/format.go:31-57]()
- [pkg/console/render.go:70-101]()
- [pkg/console/render.go:108-116]()

---


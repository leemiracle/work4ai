<!-- source: DeepWiki mcp.deepwiki.com · repo amruth-sn/kong · page 6 User Interfaces · fetched 2026-11-16 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kong/__main__.py](kong/__main__.py)
- [kong/tui/__init__.py](kong/tui/__init__.py)
- [kong/tui/app.py](kong/tui/app.py)
- [kong/tui/widgets.py](kong/tui/widgets.py)
- [tests/test_tui.py](tests/test_tui.py)

</details>



Kong provides two distinct user interfaces to accommodate different workflow requirements: a command-line interface (CLI) for automated and scripted environments, and an interactive text-based user interface (TUI) for real-time monitoring. Both interfaces share a common backend pipeline orchestrated by the `Supervisor` but present analysis progress and results in different formats optimized for their respective use cases.

This page provides an architectural overview of how Kong's user interfaces operate and interact with the analysis pipeline. For detailed command-line reference including all flags and options, see [Command Line Interface](#6.1). For comprehensive TUI documentation including widgets and keybindings, see [Text User Interface (TUI)](#6.2).

## Interface Architecture

Kong's interface layer sits above the orchestration layer and consumes events emitted by the `Supervisor` during analysis. The choice between CLI and TUI modes is made at application startup via the `--headless` flag. Both modes share the same underlying event-driven communication pattern.

### Interface Selection and Data Flow
The diagram below illustrates how the entry point resolves the UI mode and bridges the "Natural Language Space" of user commands to the "Code Entity Space" of the UI implementation.

```mermaid
graph TB
    Main["kong/__main__.py<br/>CLI Entry Point"]
    
    subgraph "CLI Commands (Click)"
        AnalyzeCmd["analyze command"]
        InfoCmd["info command"]
        SetupCmd["setup command"]
        EvalCmd["eval command"]
    end
    
    subgraph "Interface Selection Logic"
        HeadlessCheck{"--headless flag?"}
        HeadlessMode["Headless Mode<br/>print_event callback"]
        TUIMode["TUI Mode<br/>KongApp instance"]
    end
    
    subgraph "Analysis Backend"
        Supervisor["Supervisor<br/>kong/agent/supervisor.py"]
        EventEmitter["Event Emission<br/>EventType enum"]
    end
    
    subgraph "TUI Entities (Textual)"
        KongApp["KongApp<br/>kong/tui/app.py"]
        BinaryHeader["BinaryHeader widget"]
        ProgressWidget["ProgressWidget"]
        AgentLog["AgentLog"]
        StatusBar["StatusBar"]
    end
    
    Main --> AnalyzeCmd
    Main --> InfoCmd
    Main --> SetupCmd
    Main --> EvalCmd
    
    AnalyzeCmd --> HeadlessCheck
    HeadlessCheck -->|"Yes"| HeadlessMode
    HeadlessCheck -->|"No"| TUIMode
    
    HeadlessMode --> Supervisor
    TUIMode --> KongApp
    KongApp --> Supervisor
    
    Supervisor --> EventEmitter
    EventEmitter -->|"Events"| HeadlessMode
    EventEmitter -->|"Events via AgentEvent"| KongApp
    
    KongApp --> BinaryHeader
    KongApp --> ProgressWidget
    KongApp --> AgentLog
    KongApp --> StatusBar
```
**Sources:** [kong/__main__.py:129-151](), [kong/__main__.py:191-223](), [kong/tui/app.py:38-67]()

## CLI Command Structure

The CLI is built with the Click framework and provides four primary commands, each serving a distinct purpose in the Kong workflow:

| Command | Purpose | Key Options |
|---------|---------|-------------|
| `analyze` | Execute full analysis pipeline | `--headless`, `--output`, `--format`, `--provider`, `--model` |
| `info` | Display binary metadata without analysis | `--ghidra-dir` |
| `setup` | Guided configuration of providers and keys | None |
| `eval` | Score analysis against ground truth | Positional args for binary and truth |

The `analyze` command is the primary entry point. It resolves the `LLMProvider` (Anthropic, OpenAI, or Custom) based on CLI overrides, database defaults, or available environment variables [kong/__main__.py:94-126]().

**Sources:** [kong/__main__.py:191-223](), [kong/__main__.py:225-274](), [kong/__main__.py:276-305](), [kong/__main__.py:94-126]()

## Event-Driven Communication Model

Both interface modes consume events from the `Supervisor` using a callback-based architecture. The `Supervisor` maintains a list of event callbacks and invokes them whenever significant analysis milestones occur.

### Event Processing Pipeline
This diagram shows the sequence of event handling between the threaded backend and the UI frontends.

```mermaid
sequenceDiagram
    participant Supervisor
    participant EventSystem as "Event System"
    participant HeadlessCallback as "print_event<br/>(headless)"
    participant TUICallback as "_on_supervisor_event<br/>(TUI)"
    participant KongApp
    participant Widgets

    Supervisor->>EventSystem: Emit Event (e.g., FUNCTION_COMPLETE)
    
    alt Headless Mode
        EventSystem->>HeadlessCallback: invoke callback
        HeadlessCallback->>HeadlessCallback: Determine style from EVENT_STYLES
        HeadlessCallback->>Console: Print styled message
    else TUI Mode
        EventSystem->>TUICallback: invoke callback
        TUICallback->>TUICallback: call_from_thread
        TUICallback->>KongApp: post_message(AgentEvent)
        KongApp->>KongApp: on_agent_event handler
        KongApp->>Widgets: Update widget reactive state
        Widgets->>Widgets: Re-render
    end
```
**Sources:** [kong/__main__.py:145-170](), [kong/tui/app.py:75-76](), [kong/tui/app.py:81-118]()

### Headless Mode Event Handling
In headless mode, the `print_event` callback function maps `EventType` to Rich console styles and immediately prints formatted messages. This provides a real-time stream suitable for logging and CI. The style mapping is defined at [kong/__main__.py:146-154]().

### TUI Mode Event Handling
The TUI mode uses a message-passing system to bridge threads. The `Supervisor` runs in a worker thread while the Textual UI runs in the main thread. Events are bridged using the `AgentEvent` message class [kong/tui/app.py:30-36]() and Textual's `call_from_thread` mechanism.

## Interface Component Mapping

The following table shows how different aspects of the analysis pipeline are represented in each interface mode:

| Analysis Aspect | Headless Mode | TUI Mode Widget |
|-----------------|---------------|-----------------|
| Binary metadata | Printed at startup | `BinaryHeader` [kong/tui/widgets.py:13-30]() |
| Current phase | Printed on `PHASE_START` | `ProgressWidget.phase_name` [kong/tui/widgets.py:49-50]() |
| Function progress | Printed on `FUNCTION_COMPLETE` | `ProgressWidget.update_progress` [kong/tui/widgets.py:52-54]() |
| Confidence | Printed in final stats | `ProgressWidget.update_confidence` [kong/tui/widgets.py:56-60]() |
| Event stream | Styled console print | `AgentLog` [kong/tui/widgets.py:83-99]() |
| LLM usage / cost | Printed in final stats | `StatusBar` [kong/tui/widgets.py:101-155]() |

## Analysis Statistics Display

At the conclusion of an analysis run, both interfaces display a summary via `_print_final_stats` [kong/__main__.py:152-189](). This includes:
- **Function Stats**: Named, renamed, and confirmed counts [kong/__main__.py:157-159]().
- **Confidence Breakdown**: High, medium, and low confidence counts [kong/__main__.py:161-163]().
- **Token Usage**: Input, output, and total tokens, broken down by model [kong/__main__.py:166-182]().
- **Cost**: Total USD cost (disabled for custom providers) [kong/__main__.py:183-187]().

**Sources:** [kong/__main__.py:152-189](), [kong/llm/usage.py:1-50]()

## Interactive Controls (TUI)

The TUI provides interactive control over the analysis pipeline via keyboard bindings [kong/tui/app.py:48-52]():
- **`p` (Pause/Resume)**: Toggles the `Supervisor` pause state. The TUI tracks `_paused_total` to ensure the elapsed time clock remains accurate [kong/tui/app.py:137-145]().
- **`q` (Quit)**: Safely pauses the supervisor and exits the app [kong/tui/app.py:147-149]().
- **`e` (Export Now)**: Triggers an immediate `supervisor.export()` in a background worker thread [kong/tui/app.py:151-155]().

**Sources:** [kong/tui/app.py:48-52](), [kong/tui/app.py:137-155](), [tests/test_tui.py:22-37]()

## Configuration and Setup

The `setup` command [kong/__main__.py:225-274]() provides an interactive wizard for:
- **API Key Configuration**: Validating and saving keys for Anthropic or OpenAI [kong/__main__.py:22-25]().
- **Provider Resolution**: Picking the best available provider based on environment or user preference [kong/__main__.py:94-126]().
- **Ghidra Detection**: Verifying the presence of the Ghidra installation required for analysis [kong/config.py:1-50]().

**Sources:** [kong/__main__.py:225-274](), [kong/db.py:27-28]()

---


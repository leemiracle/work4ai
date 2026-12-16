<!-- source: DeepWiki mcp.deepwiki.com · repo openai/codex · extra page Status Line and Footer Rendering · fetched 2026-11-13 -->

# Status Line and Footer Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codex-rs/tui/src/bottom_pane/snapshots/codex_tui__bottom_pane__status_line_setup__tests__setup_view_snapshot_uses_runtime_preview_values.snap](codex-rs/tui/src/bottom_pane/snapshots/codex_tui__bottom_pane__status_line_setup__tests__setup_view_snapshot_uses_runtime_preview_values.snap)
- [codex-rs/tui/src/bottom_pane/snapshots/codex_tui__bottom_pane__title_setup__tests__terminal_title_setup_basic.snap](codex-rs/tui/src/bottom_pane/snapshots/codex_tui__bottom_pane__title_setup__tests__terminal_title_setup_basic.snap)
- [codex-rs/tui/src/bottom_pane/status_line_setup.rs](codex-rs/tui/src/bottom_pane/status_line_setup.rs)
- [codex-rs/tui/src/bottom_pane/status_line_style.rs](codex-rs/tui/src/bottom_pane/status_line_style.rs)
- [codex-rs/tui/src/bottom_pane/status_surface_preview.rs](codex-rs/tui/src/bottom_pane/status_surface_preview.rs)
- [codex-rs/tui/src/bottom_pane/title_setup.rs](codex-rs/tui/src/bottom_pane/title_setup.rs)
- [codex-rs/tui/src/chatwidget/model_popups.rs](codex-rs/tui/src/chatwidget/model_popups.rs)
- [codex-rs/tui/src/chatwidget/reasoning_shortcuts.rs](codex-rs/tui/src/chatwidget/reasoning_shortcuts.rs)
- [codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__model_reasoning_selection_popup.snap](codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__model_reasoning_selection_popup.snap)
- [codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__reasoning_shortcut_max_footer.snap](codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__reasoning_shortcut_max_footer.snap)
- [codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__reasoning_shortcut_max_plan_footer.snap](codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__reasoning_shortcut_max_plan_footer.snap)
- [codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__status_line_setup_popup_hardcoded_only.snap](codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__status_line_setup_popup_hardcoded_only.snap)
- [codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__status_line_setup_popup_live_only.snap](codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__status_line_setup_popup_live_only.snap)
- [codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__status_line_setup_popup_mixed.snap](codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__status_line_setup_popup_mixed.snap)
- [codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__terminal_title_setup_popup_hardcoded_only.snap](codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__terminal_title_setup_popup_hardcoded_only.snap)
- [codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__terminal_title_setup_popup_live_only.snap](codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__terminal_title_setup_popup_live_only.snap)
- [codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__terminal_title_setup_popup_mixed.snap](codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__terminal_title_setup_popup_mixed.snap)
- [codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__ultra_reasoning_selection_high_multi_agent_concurrency_warning.snap](codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__ultra_reasoning_selection_high_multi_agent_concurrency_warning.snap)
- [codex-rs/tui/src/chatwidget/status_controls.rs](codex-rs/tui/src/chatwidget/status_controls.rs)
- [codex-rs/tui/src/chatwidget/status_surfaces.rs](codex-rs/tui/src/chatwidget/status_surfaces.rs)
- [codex-rs/tui/src/chatwidget/tests/helpers.rs](codex-rs/tui/src/chatwidget/tests/helpers.rs)
- [codex-rs/tui/src/chatwidget/tests/plan_mode.rs](codex-rs/tui/src/chatwidget/tests/plan_mode.rs)
- [codex-rs/tui/src/chatwidget/tests/popups_and_settings.rs](codex-rs/tui/src/chatwidget/tests/popups_and_settings.rs)
- [codex-rs/tui/src/chatwidget/tests/status_and_layout.rs](codex-rs/tui/src/chatwidget/tests/status_and_layout.rs)
- [codex-rs/tui/src/chatwidget/tests/status_command_tests.rs](codex-rs/tui/src/chatwidget/tests/status_command_tests.rs)
- [codex-rs/tui/src/chatwidget/tests/status_surface_previews.rs](codex-rs/tui/src/chatwidget/tests/status_surface_previews.rs)
- [codex-rs/tui/src/status/card.rs](codex-rs/tui/src/status/card.rs)
- [codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_local_background_server.snap](codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_local_background_server.snap)
- [codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_remote_server.snap](codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_remote_server.snap)
- [codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_uses_default_reasoning_when_config_empty.snap](codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_uses_default_reasoning_when_config_empty.snap)
- [codex-rs/tui/src/status/tests.rs](codex-rs/tui/src/status/tests.rs)

</details>



This page documents how the Codex terminal user interface (TUI) handles rendering of the status line—a configurable information strip at the terminal bottom—and the footer area showing contextual hints, shortcuts, and live status updates. It covers core elements such as the `StatusIndicatorWidget` for ephemeral running task status, the `/status` command multi-line output rendered via the `StatusHistoryCell`, the rate limits display and its staleness handling, interactive tooltips, theme-derived styling (`StatusLineAccent`), and snapshot tests used for visual regression.

---

## Component Architecture

Several primary components collaborate to realize the status line and footer rendering in the TUI:

```mermaid
graph TB
    App["App"]
    ChatWidget["ChatWidget"]
    BottomPane["BottomPane"]
    StatusIndicator["StatusIndicatorWidget"]
    StatusCard["StatusHistoryCell"]
    ChatComposer["ChatComposer"]
    Footer["Footer Rendering"]

    App --> ChatWidget
    App --> BottomPane

    ChatWidget -- "Renders /status output" --> StatusCard
    BottomPane -- "Renders live task progress" --> StatusIndicator
    BottomPane -- "Manages user input area" --> ChatComposer
    ChatComposer -- "Renders contextual footer hints" --> Footer

    StatusIndicator --> SpinnerState["elapsed_running<br/>last_resume_at<br/>is_paused"]
    StatusIndicator --> InterruptHint["show_interrupt_hint flag"]

    ChatComposer --> FooterProps["FooterProps"]
```
Sources: `[codex-rs/tui/src/app.rs]()`, `[codex-rs/tui/src/chatwidget.rs]()`, `[codex-rs/tui/src/bottom_pane/mod.rs]()`, `[codex-rs/tui/src/status_indicator_widget.rs]()`, `[codex-rs/tui/src/status/card.rs]()`, `[codex-rs/tui/src/bottom_pane/chat_composer.rs]()`

- **App** orchestrates the TUI main event loop and delegates UI rendering responsibilities `[codex-rs/tui/src/app.rs]()`.
- **ChatWidget** handles chat transcript including injecting multi-line `/status` outputs via the `StatusHistoryCell`, manages agent tasks state that influence status display `[codex-rs/tui/src/chatwidget.rs]()`.
- **BottomPane** contains widgets such as the `StatusIndicatorWidget` and user input components, controlling footer layout `[codex-rs/tui/src/bottom_pane/mod.rs]()`.
- **StatusIndicatorWidget** displays a live one-line status indicator showing running task state with animated spinner, interrupt hint, and elapsed time `[codex-rs/tui/src/status_indicator_widget.rs]()`.
- **ChatComposer** provides message input UI and manages rendering of footer hints and overlays `[codex-rs/tui/src/bottom_pane/chat_composer.rs]()`.
- **Footer** renders hints, keymaps, and tooltips in the footer area `[codex-rs/tui/src/bottom_pane/footer.rs]()`. 

---

## StatusIndicatorWidget

The `StatusIndicatorWidget` is the live ephemeral one-line status indicator displayed above the chat input. It renders an animated spinner, a compact elapsed timer string, optional inline messages, and an interrupt hint when user intervention is appropriate `[codex-rs/tui/src/status_indicator_widget.rs]()`.

### Key Fields and Internal State

| Field                    | Description                                                                                   |
|--------------------------|-----------------------------------------------------------------------------------------------|
| `header: String`           | Main left-side header text, often `"Working"` with spinner animation                          |
| `details: Option<String>`  | Optional multiline indented detail lines shown beneath the header line                        |
| `inline_message: Option<String>` | Optional inline message appended on the right side after the timer and interrupt hint            |
| `show_interrupt_hint: bool`| Controls display of intervention hints (e.g., cancel keybindings)                             |
| `elapsed_running: Duration`| Accumulator tracking total elapsed time while timer is running                              |
| `last_resume_at: Instant`  | Timestamp when timer was last resumed                                                       |
| `is_paused: bool`          | Whether the timer is currently paused                                                      |
| `app_event_tx: AppEventSender` | Channel to send interrupt events back to app event loop                                  |
| `frame_requester: FrameRequester` | Allows widget to request periodic UI redraws for spinner animation                      |
| `animations_enabled: bool` | Flag indicating animation is enabled                                                      |

This structure maintains a timer model tracking elapsed time that only accumulates while unpaused, and it coordinates spinner animation frame cycling `[codex-rs/tui/src/status_indicator_widget.rs]()`.

### Elapsed Time Formatting

The helper function `fmt_elapsed_compact` formats elapsed durations compactly for the status line:
- Seconds only if under 1 minute: e.g., `"47s"`
- Minutes and seconds if under 1 hour: e.g., `"4m 07s"`
- Hours, minutes, and seconds for 1 hour or more: e.g., `"1h 02m 09s"`

### Timer State Transitions

```mermaid
stateDiagram-v2
    [*] --> Running
    Running --> Paused: "pause_timer_at(now)"
    Paused --> Running: "resume_timer_at(now)"
    Running --> [*]: "Task Complete"

    note right of Running
        is_paused = false
        Elapsed = elapsed_running + (now - last_resume_at)
    end note

    note right of Paused
        is_paused = true
        Elapsed frozen at elapsed_running
    end note
```
Sources: `[codex-rs/tui/src/status_indicator_widget.rs]()`

- `pause_timer_at(now)` updates the `elapsed_running` by adding time since last resume and marks paused `[codex-rs/tui/src/status_indicator_widget.rs]()`.
- `resume_timer_at(now)` stores new `last_resume_at` and marks running, triggering an animation frame redraw to update spinner and timer `[codex-rs/tui/src/status_indicator_widget.rs]()`.

---

## The `/status` Command Output (`StatusHistoryCell`)

The `/status` command generates a multi-line block rendered inside the chat history area using the `StatusHistoryCell` composite type. This cell collates complex session data including model details, directory context, token usage, permission profiles, collaboration states, and rate limits `[codex-rs/tui/src/status/card.rs:128-146]()`.

### Data Aggregation in the StatusHistoryCell

- **Model Information:** model name, reasoning effort level, and model provider identification `[codex-rs/tui/src/status/card.rs:128-136]()`.
- **Directory and Permissions:** current workspace directory or project root path, plus a high-level summary of the active permissions/sandbox profile `[codex-rs/tui/src/status/card.rs:131-133]()`.
- **Token Usage:** aggregates token counts for input, output, and total context window usage along with remaining context percentages `[codex-rs/tui/src/status/card.rs:141-144]()`.
- **Rate Limits:** renders progress bars, textual reset times or stale data notices, and optional credit balances or spend controls `[codex-rs/tui/src/status/card.rs:142-147]()`.

A `StatusHistoryHandle` provides methods for update tasks to asynchronously refresh rate limit state `[codex-rs/tui/src/status/card.rs:81-124]()`.

### Rate Limit Rendering Pipeline

```mermaid
graph LR
    Protocol["RateLimitSnapshot"]
    Snapshot["RateLimitSnapshotDisplay"]
    Rows["StatusRateLimitData"]
    UI["Rendered StatusHistoryCell"]

    Protocol -- "rate_limit_snapshot_display_for_limit()" --> Snapshot
    Snapshot -- "compose_rate_limit_data_many()" --> Rows
    Rows -- "render_status_limit_progress_bar()" --> UI
```
Sources: `[codex-rs/tui/src/status/card.rs:81-147]`, `[codex-rs/tui/src/status/rate_limits.rs]()`, `[codex-rs/tui/src/status/tests.rs:60-90]()`

---

## Status Line Configuration and Styling

Users can customize the status line via an interactive picker using the `StatusLineItem` enum. Items are serialized to kebab-case strings in user local settings `[codex-rs/tui/src/bottom_pane/status_line_setup.rs:55-169]()`.

### StatusLineItem Enum Key Variants

| Variant             | Description                                                      |
|---------------------|------------------------------------------------------------------|
| `ModelName`         | Current model name `[codex-rs/tui/src/bottom_pane/status_line_setup.rs:59-60]()` |
| `ModelWithReasoning`| Model name with reasoning level suffix `[codex-rs/tui/src/bottom_pane/status_line_setup.rs:63]()` |
| `Reasoning`         | Current reasoning effort level `[codex-rs/tui/src/bottom_pane/status_line_setup.rs:66]()` |
| `CurrentDir`        | Current working directory `[codex-rs/tui/src/bottom_pane/status_line_setup.rs:69]()` |
| `ProjectRoot`       | Project root directory folder name `[codex-rs/tui/src/bottom_pane/status_line_setup.rs:72-76]()` |
| `GitBranch`         | Current Git branch `[codex-rs/tui/src/bottom_pane/status_line_setup.rs:83]()` |
| `Status`            | Compact textual run-state `[codex-rs/tui/src/bottom_pane/status_line_setup.rs:92-94]()` |
| `Permissions`       | Active permission or sandbox mode summary `[codex-rs/tui/src/bottom_pane/status_line_setup.rs:97]()` |
| `ContextRemaining`  | Percentage of context window remaining `[codex-rs/tui/src/bottom_pane/status_line_setup.rs:103]()` |
| `FiveHourLimit`     | Remaining primary rate limit usage `[codex-rs/tui/src/bottom_pane/status_line_setup.rs:112]()` |

### Theme-Derived Styling (`StatusLineAccent`)

The `status_line_style` module maps status line items to semantic display accents using `StatusLineAccent` and applies text styling via `status_line_from_segments` `[codex-rs/tui/src/bottom_pane/status_line_style.rs:23-44]()`.
- Accents include `Model`, `Path`, `Branch`, `State`, `Usage`, `Limit`, `Metadata`, `Mode`, `Thread`, and `Progress` `[codex-rs/tui/src/bottom_pane/status_line_style.rs:23-44]()`.
- Each accent links to theme scopes (e.g. `entity.name.type`, `string`, `constant.numeric`) and falls back to designated theme colors `[codex-rs/tui/src/bottom_pane/status_line_style.rs:83-104]()`.

Sources: `[codex-rs/tui/src/bottom_pane/status_line_style.rs]()`, `[codex-rs/tui/src/bottom_pane/status_line_setup.rs:55-169]()`

---

## Token Usage and Context Rendering in Status Line

Token usage display dynamically adapts based on available data:
- When context window size is unknown, the status line falls back to showing raw total tokens used instead of percentages `[codex-rs/tui/src/chatwidget/tests/status_and_layout.rs:78-121]()`.
- If token usage updates are `None`, context usage indicators are cleared `[codex-rs/tui/src/chatwidget/tests/status_and_layout.rs:60-75]()`.
- Compact formatting with suffixes is used for efficient layout `[codex-rs/tui/src/status/card.rs:39]()`.

Sources: `[codex-rs/tui/src/chatwidget/tests/status_and_layout.rs:60-121]`, `[codex-rs/tui/src/status/card.rs:39]()`

---

## Tooltip Management

Tooltip hints are managed in the footer UI to provide helpful information or onboarding guidance during startup or idle times.
- Static tips include information about enabling Fast Mode, usage of API keys, and keyboard shortcuts `[codex-rs/tui/src/tooltips.rs:29-45]()`.
- Conditional display logic picks relevant tips based on user plan type and UI state `[codex-rs/tui/src/tooltips.rs:55-70]()`.

Sources: `[codex-rs/tui/src/tooltips.rs:1-188]()`

---

## Snapshot Testing

Snapshot tests cover the status line, `/status` output, and footer rendering:
- Tests verify voice transcript overlay and status line renderings against expected snapshots `[codex-rs/tui/src/chatwidget/tests/status_and_layout.rs:15-41]()`.
- `/status` output tests check reasoning levels, token usage, permissions, and rate limit progress bars `[codex-rs/tui/src/status/tests.rs:1-90]()`.
- Popup configurations are snapshot-tested for correctness `[codex-rs/tui/src/chatwidget/tests/status_surface_previews.rs:158-191]()`.

Sources: `[codex-rs/tui/src/chatwidget/tests/status_and_layout.rs:15-41]`, `[codex-rs/tui/src/status/tests.rs:1-90]`, `[codex-rs/tui/src/chatwidget/tests/status_surface_previews.rs:158-191]()`

---

## Diagrams Bridging Natural Language Concepts to Code Entities

### Task Status Rendering to Code Entities

```mermaid
graph LR
    NL1["Live Task Status Display"] --> Code1["StatusIndicatorWidget [status_indicator_widget.rs]"]
    NL2["Spinner Animation State"] --> Code2["StatusIndicatorWidget::elapsed_running,last_resume_at,is_paused [status_indicator_widget.rs]"]
    NL3["Interrupt Hint"] --> Code3["StatusIndicatorWidget::show_interrupt_hint [status_indicator_widget.rs]"]
    NL4["Elapsed Time Formatting"] --> Code4["fmt_elapsed_compact() [status_indicator_widget.rs]"]

    NL5["Multi-line /status Command Output"] --> Code5["StatusHistoryCell [status/card.rs]"]
    NL6["Rate Limit Status Bars"] --> Code6["StatusRateLimitData & compose_rate_limit_data_many() [status/card.rs]"]
    NL7["Theme-Derived Styling Accents"] --> Code7["StatusLineAccent & status_line_from_segments() [bottom_pane/status_line_style.rs]"]
```
Sources: `[codex-rs/tui/src/status_indicator_widget.rs]()`, `[codex-rs/tui/src/status/card.rs]()`, `[codex-rs/tui/src/bottom_pane/status_line_style.rs]()`

### User Interface Flow for Status and Footer Rendering

```mermaid
flowchart TD
    App["App [app.rs]"] --> ChatWidget["ChatWidget [chatwidget.rs]"]
    App --> BottomPane["BottomPane [bottom_pane/mod.rs]"]
    BottomPane --> StatusIndicatorWidget["StatusIndicatorWidget [status_indicator_widget.rs]"]
    BottomPane --> ChatComposer["ChatComposer [bottom_pane/chat_composer.rs]"]
    ChatWidget --> StatusHistoryCell["StatusHistoryCell (/status) [status/card.rs]"]

    StatusIndicatorWidget --> SpinnerState["Timer State (elapsed_running, last_resume_at, is_paused)"]
    StatusIndicatorWidget --> InterruptHintFlag["Interrupt Hint Flag [status_indicator_widget.rs]"]

    ChatWidget -- "Updates task running state" --> update_task_running_state["ChatWidget::set_status() [chatwidget/status_controls.rs]"]
    update_task_running_state -- "Modifies BottomPane status" --> BottomPane
```
Sources: `[codex-rs/tui/src/status_indicator_widget.rs]()`, `[codex-rs/tui/src/status/card.rs]()`, `[codex-rs/tui/src/chatwidget/status_controls.rs]()`, `[codex-rs/tui/src/bottom_pane/mod.rs]()`

---

# Summary

The Codex TUI status line and footer subsystem provides flexible, user-configurable, and richly informative session status feedback via `StatusIndicatorWidget`, `StatusHistoryCell`, `StatusLineItem`, and `StatusLineAccent` styling integrations.

**Sources:**  
- `[codex-rs/tui/src/status_indicator_widget.rs]()`  
- `[codex-rs/tui/src/status/card.rs]()`  
- `[codex-rs/tui/src/status/rate_limits.rs]()`  
- `[codex-rs/tui/src/status/tests.rs]()`  
- `[codex-rs/tui/src/chatwidget/status_surfaces.rs]()`  
- `[codex-rs/tui/src/bottom_pane/status_line_setup.rs]()`  
- `[codex-rs/tui/src/bottom_pane/status_line_style.rs]()`  
- `[codex-rs/tui/src/chatwidget/status_controls.rs]()`  
- `[codex-rs/tui/src/tooltips.rs]()`

---


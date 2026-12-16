<!-- source: DeepWiki mcp.deepwiki.com · repo openai/codex · extra page ChatWidget and Conversation Display · fetched 2026-11-13 -->

# ChatWidget and Conversation Display

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codex-rs/tui/src/app/agent_message_consolidation.rs](codex-rs/tui/src/app/agent_message_consolidation.rs)
- [codex-rs/tui/src/app/config_persistence.rs](codex-rs/tui/src/app/config_persistence.rs)
- [codex-rs/tui/src/app/empty_state_animation_tests.rs](codex-rs/tui/src/app/empty_state_animation_tests.rs)
- [codex-rs/tui/src/app/platform_actions.rs](codex-rs/tui/src/app/platform_actions.rs)
- [codex-rs/tui/src/app/snapshots/codex_tui__app__owned_transcript__empty_state_animation_tests__fresh_thread_header.snap](codex-rs/tui/src/app/snapshots/codex_tui__app__owned_transcript__empty_state_animation_tests__fresh_thread_header.snap)
- [codex-rs/tui/src/app/snapshots/codex_tui__app__tests__required_stream_reflow_during_capped_initial_replay.snap](codex-rs/tui/src/app/snapshots/codex_tui__app__tests__required_stream_reflow_during_capped_initial_replay.snap)
- [codex-rs/tui/src/app/tests/history_hydration_tests.rs](codex-rs/tui/src/app/tests/history_hydration_tests.rs)
- [codex-rs/tui/src/app/tests/permission_selection_tests.rs](codex-rs/tui/src/app/tests/permission_selection_tests.rs)
- [codex-rs/tui/src/app/tests/streaming_interleave_e2e.rs](codex-rs/tui/src/app/tests/streaming_interleave_e2e.rs)
- [codex-rs/tui/src/app/tests/user_verification_routes_tests.rs](codex-rs/tui/src/app/tests/user_verification_routes_tests.rs)
- [codex-rs/tui/src/app_server_session/history.rs](codex-rs/tui/src/app_server_session/history.rs)
- [codex-rs/tui/src/assistant_directives.rs](codex-rs/tui/src/assistant_directives.rs)
- [codex-rs/tui/src/assistant_directives_tests.rs](codex-rs/tui/src/assistant_directives_tests.rs)
- [codex-rs/tui/src/chatwidget/constructor.rs](codex-rs/tui/src/chatwidget/constructor.rs)
- [codex-rs/tui/src/chatwidget/permission_discovery.rs](codex-rs/tui/src/chatwidget/permission_discovery.rs)
- [codex-rs/tui/src/chatwidget/permission_popups.rs](codex-rs/tui/src/chatwidget/permission_popups.rs)
- [codex-rs/tui/src/chatwidget/permissions_menu.rs](codex-rs/tui/src/chatwidget/permissions_menu.rs)
- [codex-rs/tui/src/chatwidget/protocol.rs](codex-rs/tui/src/chatwidget/protocol.rs)
- [codex-rs/tui/src/chatwidget/replay.rs](codex-rs/tui/src/chatwidget/replay.rs)
- [codex-rs/tui/src/chatwidget/session_flow.rs](codex-rs/tui/src/chatwidget/session_flow.rs)
- [codex-rs/tui/src/chatwidget/settings.rs](codex-rs/tui/src/chatwidget/settings.rs)
- [codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__catalog_model_session_header_startup.snap](codex-rs/tui/src/chatwidget/snapshots/codex_tui__chatwidget__tests__catalog_model_session_header_startup.snap)
- [codex-rs/tui/src/chatwidget/streaming.rs](codex-rs/tui/src/chatwidget/streaming.rs)
- [codex-rs/tui/src/chatwidget/tests/app_server.rs](codex-rs/tui/src/chatwidget/tests/app_server.rs)
- [codex-rs/tui/src/chatwidget/tests/copy_export_picker_tests.rs](codex-rs/tui/src/chatwidget/tests/copy_export_picker_tests.rs)
- [codex-rs/tui/src/chatwidget/tests/history_replay.rs](codex-rs/tui/src/chatwidget/tests/history_replay.rs)
- [codex-rs/tui/src/chatwidget/tests/permissions.rs](codex-rs/tui/src/chatwidget/tests/permissions.rs)
- [codex-rs/tui/src/chatwidget/tests/replay_render_tests.rs](codex-rs/tui/src/chatwidget/tests/replay_render_tests.rs)
- [codex-rs/tui/src/chatwidget/transcript.rs](codex-rs/tui/src/chatwidget/transcript.rs)
- [codex-rs/tui/src/chatwidget/turn_runtime.rs](codex-rs/tui/src/chatwidget/turn_runtime.rs)
- [codex-rs/tui/src/chatwidget/windows_sandbox_prompts.rs](codex-rs/tui/src/chatwidget/windows_sandbox_prompts.rs)
- [codex-rs/tui/src/empty_state_animation.rs](codex-rs/tui/src/empty_state_animation.rs)
- [codex-rs/tui/src/empty_state_animation_tests.rs](codex-rs/tui/src/empty_state_animation_tests.rs)
- [codex-rs/tui/src/history_cell/mcp.rs](codex-rs/tui/src/history_cell/mcp.rs)
- [codex-rs/tui/src/history_cell/mcp_result.rs](codex-rs/tui/src/history_cell/mcp_result.rs)
- [codex-rs/tui/src/history_cell/mcp_tests.rs](codex-rs/tui/src/history_cell/mcp_tests.rs)
- [codex-rs/tui/src/history_cell/messages.rs](codex-rs/tui/src/history_cell/messages.rs)
- [codex-rs/tui/src/history_cell/messages_tests.rs](codex-rs/tui/src/history_cell/messages_tests.rs)
- [codex-rs/tui/src/history_cell/mod.rs](codex-rs/tui/src/history_cell/mod.rs)
- [codex-rs/tui/src/history_cell/session.rs](codex-rs/tui/src/history_cell/session.rs)
- [codex-rs/tui/src/history_cell/snapshots/codex_tui__history_cell__mcp__tests__mcp_preview_shares_one_limit_across_blocks_and_preserves_transcript.snap](codex-rs/tui/src/history_cell/snapshots/codex_tui__history_cell__mcp__tests__mcp_preview_shares_one_limit_across_blocks_and_preserves_transcript.snap)
- [codex-rs/tui/src/history_cell/snapshots/codex_tui__history_cell__messages__tests__mixed_image_labels_preserve_existing_placeholders_without_duplicates.snap](codex-rs/tui/src/history_cell/snapshots/codex_tui__history_cell__messages__tests__mixed_image_labels_preserve_existing_placeholders_without_duplicates.snap)
- [codex-rs/tui/src/history_cell/snapshots/codex_tui__history_cell__messages__tests__typed_prompt_markdown_keeps_the_prompt_gutter_and_links.snap](codex-rs/tui/src/history_cell/snapshots/codex_tui__history_cell__messages__tests__typed_prompt_markdown_keeps_the_prompt_gutter_and_links.snap)
- [codex-rs/tui/src/history_cell/snapshots/codex_tui__history_cell__tests__completed_mcp_tool_call_wrapped_outputs_snapshot.snap](codex-rs/tui/src/history_cell/snapshots/codex_tui__history_cell__tests__completed_mcp_tool_call_wrapped_outputs_snapshot.snap)
- [codex-rs/tui/src/history_cell/snapshots/codex_tui__history_cell__tests__mcp_tools_output_from_statuses_renders_status_only_servers.snap](codex-rs/tui/src/history_cell/snapshots/codex_tui__history_cell__tests__mcp_tools_output_from_statuses_renders_status_only_servers.snap)
- [codex-rs/tui/src/history_cell/snapshots/codex_tui__history_cell__tests__mcp_tools_output_from_statuses_renders_verbose_inventory.snap](codex-rs/tui/src/history_cell/snapshots/codex_tui__history_cell__tests__mcp_tools_output_from_statuses_renders_verbose_inventory.snap)
- [codex-rs/tui/src/history_cell/snapshots/codex_tui__history_cell__tests__ran_cell_multiline_with_stderr_snapshot.snap](codex-rs/tui/src/history_cell/snapshots/codex_tui__history_cell__tests__ran_cell_multiline_with_stderr_snapshot.snap)
- [codex-rs/tui/src/history_cell/snapshots/codex_tui__history_cell__tests__raw_mode_toggle_transcript.snap](codex-rs/tui/src/history_cell/snapshots/codex_tui__history_cell__tests__raw_mode_toggle_transcript.snap)
- [codex-rs/tui/src/history_cell/snapshots/codex_tui__history_cell__tests__stderr_tail_more_than_five_lines_snapshot.snap](codex-rs/tui/src/history_cell/snapshots/codex_tui__history_cell__tests__stderr_tail_more_than_five_lines_snapshot.snap)
- [codex-rs/tui/src/history_cell/tests.rs](codex-rs/tui/src/history_cell/tests.rs)
- [codex-rs/tui/src/markdown.rs](codex-rs/tui/src/markdown.rs)
- [codex-rs/tui/src/markdown_render.rs](codex-rs/tui/src/markdown_render.rs)
- [codex-rs/tui/src/markdown_render/followups_tests.rs](codex-rs/tui/src/markdown_render/followups_tests.rs)
- [codex-rs/tui/src/markdown_render/streaming.rs](codex-rs/tui/src/markdown_render/streaming.rs)
- [codex-rs/tui/src/markdown_render_tests.rs](codex-rs/tui/src/markdown_render_tests.rs)
- [codex-rs/tui/src/markdown_stream.rs](codex-rs/tui/src/markdown_stream.rs)
- [codex-rs/tui/src/permission_discovery.rs](codex-rs/tui/src/permission_discovery.rs)
- [codex-rs/tui/src/permission_discovery_tests.rs](codex-rs/tui/src/permission_discovery_tests.rs)
- [codex-rs/tui/src/snapshots/codex_tui__empty_state_animation__tests__first_screen_replay_fade.snap](codex-rs/tui/src/snapshots/codex_tui__empty_state_animation__tests__first_screen_replay_fade.snap)
- [codex-rs/tui/src/snapshots/codex_tui__inline_visualization__tests__agent_code_blocks_preserve_visualization_directive_literals.snap](codex-rs/tui/src/snapshots/codex_tui__inline_visualization__tests__agent_code_blocks_preserve_visualization_directive_literals.snap)
- [codex-rs/tui/src/snapshots/codex_tui__inline_visualization__tests__finalized_agent_cell_visualization_link.snap](codex-rs/tui/src/snapshots/codex_tui__inline_visualization__tests__finalized_agent_cell_visualization_link.snap)
- [codex-rs/tui/src/snapshots/codex_tui__markdown_render__markdown_render_tests__markdown_render_complex_snapshot.snap](codex-rs/tui/src/snapshots/codex_tui__markdown_render__markdown_render_tests__markdown_render_complex_snapshot.snap)
- [codex-rs/tui/src/startup_draft_layout.rs](codex-rs/tui/src/startup_draft_layout.rs)
- [codex-rs/tui/src/streaming/controller.rs](codex-rs/tui/src/streaming/controller.rs)
- [codex-rs/tui/src/streaming/controller_preview_tests.rs](codex-rs/tui/src/streaming/controller_preview_tests.rs)
- [codex-rs/tui/src/streaming/mod.rs](codex-rs/tui/src/streaming/mod.rs)
- [codex-rs/tui/src/streaming/prose_preview.rs](codex-rs/tui/src/streaming/prose_preview.rs)
- [codex-rs/tui/src/streaming/render.rs](codex-rs/tui/src/streaming/render.rs)
- [codex-rs/tui/src/streaming/render_tests.rs](codex-rs/tui/src/streaming/render_tests.rs)
- [codex-rs/tui/src/streaming/snapshots/codex_tui__streaming__controller__tests__completed_table_reference.snap](codex-rs/tui/src/streaming/snapshots/codex_tui__streaming__controller__tests__completed_table_reference.snap)
- [codex-rs/tui/src/streaming/snapshots/codex_tui__streaming__controller__tests__completed_table_scrollback.snap](codex-rs/tui/src/streaming/snapshots/codex_tui__streaming__controller__tests__completed_table_scrollback.snap)
- [codex-rs/tui/src/streaming/table_holdback.rs](codex-rs/tui/src/streaming/table_holdback.rs)
- [codex-rs/tui/src/thread_transcript.rs](codex-rs/tui/src/thread_transcript.rs)
- [codex-rs/tui/src/windows_sandbox.rs](codex-rs/tui/src/windows_sandbox.rs)

</details>



## Purpose and Scope

This page documents the `ChatWidget` component in the Codex Terminal User Interface (TUI). `ChatWidget` is responsible for rendering the conversation history and managing the display of both committed and active transcript cells. It coordinates streaming outputs from the conversation, such as agent responses and tool executions, and supports markdown and unified diff rendering with syntax highlighting. It also integrates with the streaming controller for incremental updates.

Input handling and prompt editing are managed separately in the Bottom Pane component ([4.1.3 BottomPane and Input System]()). Core app event loop and initialization are covered in ([4.1.1 App Event Loop and Initialization]()).

Sources: `[codex-rs/tui/src/chatwidget.rs:1-33]()`, `[codex-rs/tui/src/chatwidget/streaming.rs:1-10]()`

---

## ChatWidget Architecture

### Core Structure

At its core, `ChatWidget` encapsulates the UI state and logic for the conversation viewport. It handles user interaction events, server notifications, and manages an active streaming cell along with a list of committed transcript cells.

Key data members include:
- **Active Cell**: Optionally holds a boxed dynamic `HistoryCell` representing the currently streaming or active content (e.g., in-progress agent message or tool output). It is mutable to allow updates during streaming `[codex-rs/tui/src/chatwidget/tests/app_server.rs:21-24]()`.
- **Committed Transcript Cells**: The finalized history of conversation turns stored as an immutable vector of `Arc<dyn HistoryCell>` instances `[codex-rs/tui/src/chatwidget/constructor.rs:122-125]()`.
- **Synchronization Fields**: Tracks flags such as `agent_turn_running` and `mcp_startup_status` to indicate whether an agent turn or MCP startup is in progress `[codex-rs/tui/src/chatwidget/turn_runtime.rs:34-47]()`.

```mermaid
graph TB
    subgraph ChatWidget ["codex-rs/tui/src/chatwidget.rs"]
        ACell["active_cell: Option<Box<dyn HistoryCell>>"]
        ARev["active_cell_revision: u64"]
        BPane["bottom_pane: BottomPane"]
        AgentRunning["turn_lifecycle.agent_turn_running: bool"]
        McpStatus["mcp_startup_status: Option<McpServerStartupState>"]
    end

    subgraph App ["codex-rs/tui/src/app.rs"]
        Transcript["transcript_cells: Vec<Arc<dyn HistoryCell>>"]
        Overlay["overlay_forward_event()"]
    end

    subgraph EventSources
        ServerNotify["codex_app_server_protocol::ServerNotification"]
        ServerRequest["codex_app_server_protocol::ServerRequest"]
        KeyEvents["crossterm::event::KeyEvent"]
        AppEvents["AppEvent channel"]
    end

    ServerNotify -->|handle_server_notification| ChatWidget
    ServerRequest -->|handle_server_request| ChatWidget
    KeyEvents -->|handle_key_event| ChatWidget

    ChatWidget -->|updates| ACell
    ChatWidget -->|updates| Transcript
    ChatWidget -->|updates| BPane
    ChatWidget -->|syncs| AgentRunning
    ChatWidget -->|syncs| McpStatus

    ChatWidget -->|transcript_lines| Overlay
```
Sources: `[codex-rs/tui/src/chatwidget.rs:1-33]`, `[codex-rs/tui/src/chatwidget/constructor.rs:122-125]`, `[codex-rs/tui/src/chatwidget/turn_runtime.rs:34-47]`, `[codex-rs/tui/src/chatwidget/tests/app_server.rs:21-24]()`

### State Management Overview

| Category | Fields | Description |
|---|---|---|
| **Active Cell State** | `active_cell`, `active_cell_revision` | The currently active streaming cell and its revision counter |
| **Committed History** | `transcript_cells` | Vector holding committed conversation cells |
| **Input & View State** | `bottom_pane` | Manages prompt input, slash commands, and modal views |
| **Turn Lifecycle** | `turn_lifecycle.agent_turn_running`, `mcp_startup_status` | UI indicators for agent turn and MCP server startup |

Sources: `[codex-rs/tui/src/chatwidget.rs:6-23]`, `[codex-rs/tui/src/chatwidget/turn_runtime.rs:34-47]()`

---

## HistoryCell Trait and Implementation

### Overview

`HistoryCell` is a key abstraction representing any renderable unit within the conversation transcript `[codex-rs/tui/src/history_cell/mod.rs:1-5]`. Each `HistoryCell` implements methods to produce display lines adapted to terminal width and supports animation ticks for transient visuals.

### Key Methods and Implementations

| Method | Purpose |
|---|---|
| `display_lines(width)` | Returns wrapped, styled lines for rendering in the main chat view |
| `raw_lines()` | Returns plain lines suitable for copy/paste or scrollback |
| `desired_height(width)` | Returns height in rows needed at given width |
| `transcript_lines(width)` | Lines for the transcript overlay, potentially with animation effects |

Concrete implementations include `UserHistoryCell` `[codex-rs/tui/src/history_cell/messages.rs:16-22]`, `ExecCell` `[codex-rs/tui/src/history_cell/tests.rs:5-6]`, and `McpToolCallCell` `[codex-rs/tui/src/history_cell/mcp.rs:51-58]()`.

```mermaid
classDiagram
    class HistoryCell {
        <<trait>>
        +display_lines(u16) Vec~Line~
        +raw_lines() Vec~Line~
        +desired_height(u16) u16
        +is_stream_continuation() bool
        +transcript_animation_tick() Option~u64~
        +transcript_lines(u16) Vec~HyperlinkLine~
    }

    class UserHistoryCell {
        +message: String
        +text_elements: Vec~TextElement~
    }

    class ExecCell {
        +call: ExecCall
    }

    class McpToolCallCell {
        +call_id: String
        +invocation: McpInvocation
    }

    HistoryCell <|.. UserHistoryCell
    HistoryCell <|.. ExecCell
    HistoryCell <|.. McpToolCallCell
```
Sources: `[codex-rs/tui/src/history_cell/mod.rs:1-196]`, `[codex-rs/tui/src/history_cell/messages.rs:16-22]`, `[codex-rs/tui/src/history_cell/tests.rs:5-6]`, `[codex-rs/tui/src/history_cell/mcp.rs:51-58]()`

---

## Exec Cells: Command Execution Display

`ExecCell` is a specialized `HistoryCell` representing tool or shell command execution with rich output and streaming support `[codex-rs/tui/src/history_cell/tests.rs:5-6]()`.

- Displays command previews, outputs, and exit statuses `[codex-rs/tui/src/chatwidget/tests/app_server.rs:126-128]()`.
- Interprets ANSI escape sequences for terminal coloring and styling `[codex-rs/tui/src/exec_cell/render.rs:186-192]()`.
- Handles truncation and omitted line summaries for large output payloads `[codex-rs/tui/src/exec_cell/render.rs:118-184]()`.

Sources: `[codex-rs/tui/src/exec_cell/render.rs:1-212]`, `[codex-rs/tui/src/history_cell/tests.rs:5-6]`, `[codex-rs/tui/src/chatwidget/tests/app_server.rs:126-128]()`

---

## Streaming Controller and Active Cell Updates

The streaming model uses `active_cell` to hold currently in-flight content. The `StreamingController` manages incremental text deltas, plan updates, and reasoning streams `[codex-rs/tui/src/chatwidget/streaming.rs:1-158]()`.

- **Deltas & Buffering**: Incremental updates append text to the stream buffer without triggering full re-parsing until a commit tick or finalization `[codex-rs/tui/src/chatwidget/streaming.rs:82-144]()`.
- **Stream Finalization**: `flush_answer_stream` and `flush_answer_and_plan_streams` convert active stream controllers into committed history cells or push them into consolidation queues `[codex-rs/tui/src/chatwidget/streaming.rs:65-152]()`.

Sources: `[codex-rs/tui/src/chatwidget/streaming.rs:1-158]`, `[codex-rs/tui/src/chatwidget/turn_runtime.rs:1-160]()`

---

## Markdown and Diff Rendering with Syntax Highlighting

### Markdown Rendering

The markdown renderer consumes `pulldown-cmark` events and emits styled `ratatui` lines `[codex-rs/tui/src/markdown_render.rs:1-42]()`.
- Supports table normalization, task lists, Mermaid previews, math blocks, and local file links `[codex-rs/tui/src/markdown_render.rs:11-42]()`.
- Syntax highlighting integrates with `syntect` and the active theme configuration `[codex-rs/tui/src/markdown_render.rs:43-50]()`.

### Diff Rendering and Syntax Highlighting

- Renders unified diffs with gutter indicators (`+`, `-`) and syntax-highlighted hunks `[codex-rs/tui/src/history_cell/mod.rs:16-17]()`.
- Uses `highlight_code_to_lines` or general syntect wrappers to color code blocks and diff contents `[codex-rs/tui/src/markdown_render.rs:49-50]()`.

Sources: `[codex-rs/tui/src/markdown_render.rs:1-188]`, `[codex-rs/tui/src/history_cell/mod.rs:16-17]()`

---

## Event Processing in ChatWidget

`ChatWidget` processes server notifications via `handle_server_notification` to synchronize conversation state `[codex-rs/tui/src/chatwidget/protocol.rs:4-151]()`.

| Notification Variant | Handler Behavior |
|---|---|
| `TurnStarted` | Initializes turn timing, clears error states, and calls `on_task_started()` `[codex-rs/tui/src/chatwidget/protocol.rs:89-107]()` |
| `TurnCompleted` | Restores transcripts and finalizes turn items `[codex-rs/tui/src/chatwidget/protocol.rs:125-128]()` |
| `AgentMessageDelta` | Updates the active streaming agent message content `[codex-rs/tui/src/chatwidget/protocol.rs:135-151]()` |
| `PlanDelta` | Updates the current proposed plan stream `[codex-rs/tui/src/chatwidget/protocol.rs:152-160]()` |

Sources: `[codex-rs/tui/src/chatwidget/protocol.rs:1-151]()`

---

## Natural Language to Code Entity Mappings

### Bridge Diagram 1: User Message Flow to Code Entities

```mermaid
graph LR
    UserPrompt["User Input Prompt"] -->|submit_user_message codex-rs/tui/src/chatwidget/input_submission.rs| ChatWidgetCode["ChatWidget::submit_user_message()"]
    ChatWidgetCode -->|creates| UserCell["UserHistoryCell codex-rs/tui/src/history_cell/messages.rs"]
    UserCell -->|implements| HistoryCellTrait["HistoryCell trait codex-rs/tui/src/history_cell/mod.rs"]
    HistoryCellTrait -->|display_hyperlink_lines| TranscriptView["Transcript Display Buffer"]
```
Sources: `[codex-rs/tui/src/chatwidget/tests/app_server.rs:150-160]`, `[codex-rs/tui/src/history_cell/messages.rs:16-22]`, `[codex-rs/tui/src/history_cell/mod.rs:1-196]()`

### Bridge Diagram 2: Assistant Streaming to Code Entities

```mermaid
graph LR
    ServerStream["ServerNotification::AgentMessageDelta codex-rs/tui/src/chatwidget/protocol.rs"] -->|on_agent_message_delta codex-rs/tui/src/chatwidget/protocol.rs| ChatWidgetStream["ChatWidget::on_agent_message_delta()"]
    ChatWidgetStream -->|updates| StreamCtrl["StreamingMarkdownRender codex-rs/tui/src/markdown_render/streaming.rs"]
    StreamCtrl -->|flush_answer_stream codex-rs/tui/src/chatwidget/streaming.rs| ConsolidateEvt["AppEvent::ConsolidateAgentMessage"]
    ConsolidateEvt -->|renders via| MarkdownEngine["pulldown-cmark parser"]
```
Sources: `[codex-rs/tui/src/chatwidget/protocol.rs:135-151]`, `[codex-rs/tui/src/chatwidget/streaming.rs:65-152]`, `[codex-rs/tui/src/markdown_render.rs:1-65]`, `[codex-rs/tui/src/markdown_render/streaming.rs:1-10]()`

---

